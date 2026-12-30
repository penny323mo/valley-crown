#!/usr/bin/env python3
"""Compose only actual matching opening screenshot pixel crops, no generated/upscaled imagery."""
import argparse,json,hashlib,sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,str(Path(__file__).parent/'four-harness'))
from proof import baseline_compare,bracket,same_view
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('prior',type=Path);p.add_argument('current',type=Path);p.add_argument('output',type=Path);p.add_argument('meta',type=Path);p.add_argument('--box',type=int,nargs=4,default=[340,100,620,320]);a=p.parse_args()
    br=json.loads((a.prior/'receipt.json').read_text());cr=json.loads((a.current/'receipt.json').read_text())
    bn='actual-r39-opening.png';cn='actual-r40-opening.png'
    bc=br['actual_capture_checkpoints'][bn];cc=cr['actual_capture_checkpoints'][cn]
    assert bc['actual_screenshot'] and bc['active_after'] and cc['actual_screenshot'] and cc['active_after']
    proof=baseline_compare(br,cc['before'],cc['after'])
    assert proof['eligible'] and cr['baseline_comparison']['eligible'] and bracket(cc['before'],cc['after'])['pass'],proof
    b=Image.open(a.prior/bn).convert('RGB');c=Image.open(a.current/cn).convert('RGB');assert b.size==c.size==(844,390)
    x,y,X,Y=a.box;assert 0<=x<X<=b.width and 0<=y<Y<=b.height
    w,h=X-x,Y-y
    im=Image.new('RGB',(2*w+24,h+53),(15,26,25));d=ImageDraw.Draw(im)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
    small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
    rows=[]
    for i,(label,png,source,cap) in enumerate([('R39 BEFORE',b,a.prior/bn,bc),('R40 AFTER',c,a.current/cn,cc)]):
        left=8+i*(w+8);d.text((left,8),label,fill=(235,219,177),font=font);im.paste(png.crop(tuple(a.box)),(left,28));t=cap['before']['displayed']['tick'];d.text((left,h+33),f'Actual cloud | tick {t}',fill=(215,221,208),font=small);rows.append({'file':source.name,'sha256':sha(source),'tick':t})
    im.save(a.output);a.meta.write_text(json.dumps({'scope':'actual cloud compositor crops, same native keep and camera, different live ticks, no generation or upscaling','box':a.box,'proof':proof,'frames':rows,'current_camera':cc['before']['displayed']['camera'],'comparison_sha256':sha(a.output)},ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
