#!/usr/bin/env python3
"""Only assemble literal actual compositor crops from completed matching sites.
A nonmatching camera, cell, footprint, stage or viewport never gets a before/after label.
"""
import argparse,hashlib,json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(d,name):
    r=json.loads((d/'receipt.json').read_text())
    cp=r['actual_capture_checkpoints'][name]
    assert cp['actual_screenshot'] and cp['active_after']
    disp=cp['before']['displayed']
    assert cp['before']['render']['sequence']==disp['sequence'] and not cp['before']['render']['missing']
    assert cp['before']['render']['backend']=='webgl2'
    im=Image.open(d/name).convert('RGB')
    return r,cp,disp,im
def key(site):
    return (site['id'],site['kind'],site['owner'],site['done'],site['cell'],site['footprint'],site['world'],site['yaw'])
def main():
    p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('candidate',type=Path);p.add_argument('name');p.add_argument('out',type=Path);p.add_argument('meta',type=Path);p.add_argument('--site-id',type=int,default=3);p.add_argument('--box',type=int,nargs=4,default=None);a=p.parse_args()
    before_name='actual-r33-completed-barracks.png'
    b,bc,bd,bi=read(a.baseline,before_name);c,cc,cd,ci=read(a.candidate,a.name)
    bs=b['completed']['site'];cs=c['completed']['site']
    assert bs['id']==cs['id']==a.site_id and bs['done'] and cs['done']
    assert key(bs)[:6]==key(cs)[:6],('site mismatch',key(bs),key(cs))
    import math
    def close(x,y):
        if isinstance(x,list):return isinstance(y,list) and len(x)==len(y) and all(close(a,b) for a,b in zip(x,y))
        if isinstance(x,dict):return isinstance(y,dict) and x.keys()==y.keys() and all(close(x[k],y[k]) for k in x)
        return isinstance(x,(float,int)) and isinstance(y,(float,int)) and abs(x-y)<=1e-5
    assert close(bd['camera'],cd['camera']),('camera mismatch',bd['camera'],cd['camera'])
    assert cc['same_completed_live_model_bracket']['pass'] and c['baseline_comparison']['eligible_for_same_camera_completed_stage_comparison']
    assert bi.size==ci.size==(844,390)
    for snapshot in (bd,cd):
        ss=snapshot.get('sites') or [snapshot['site']]
        assert any(s['id']==a.site_id and s['kind']==bs['kind'] and s['done'] and s['cell']==bs['cell'] for s in ss)
    assert close(bs['world'],cs['world']) and close(bs['yaw'],cs['yaw'])
    box=tuple(a.box or cc.get('suggested_crop_xyxy') or (261,136,411,277));w,h=box[2]-box[0],box[3]-box[1]
    out=Image.new('RGB',(w*2+24,h+54),(15,26,25));draw=ImageDraw.Draw(out)
    bold=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
    small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10)
    frames=[]
    for i,(label,im,d,name,cp,disp) in enumerate([('R33 BEFORE',bi,a.baseline,before_name,bc,bd),('R38 AFTER',ci,a.candidate,a.name,cc,cd)]):
        x=8+i*(w+8);draw.text((x,8),label,fill=(235,219,177),font=bold);out.paste(im.crop(box),(x,29))
        draw.text((x,33+h),f'Cloud | tick {disp["tick"]}',fill=(215,221,208),font=small)
        frames.append({'file':name,'sha256':sha(d/name),'displayed_before':disp['tick'],'sequence_before':disp['sequence'],'native_after':cp['after']['native']['tick']})
    out.save(a.out)
    a.meta.write_text(json.dumps({'scope':'literal actual screenshot crops with identical completed native site identity/footprint, displayed camera and viewport; different timestamps, no upscale, not device or deployment proof','site':cs,'camera':cd['camera'],'box':box,'frames':frames,'comparison_sha256':sha(a.out)},ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
