#!/usr/bin/env python3
"""Only crop genuine before/after native PNGs after exact camera+current stock match."""
import argparse, hashlib,json,math,pathlib
from PIL import Image
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def need(x,msg):
    if not x:raise SystemExit('HOLD: '+msg)
def byid(rows,n):
    a=[r for r in rows if r['id']==n];need(len(a)==1,'exact current stock ID');return a[0]
def qcheck(q,stock,pilot):
    b=q['readback'];n=b['native'];t=q['title'];e=t['native_environment'];c=q['nativeCanvas'];l=n['presentation_lease']
    need(b['booted'] and b['nativeFresh'] and n['active'] and l['state']=='native' and not l['actual_viewport_disable_3d'] and c['connected'] and c['visibility']=='visible' and c['display']!='none','fresh actual native canvas')
    need(n['startup_transition']['state']=='native' and not n['startup_transition'].get('native_changed_process',False),'native authority not frozen handoff')
    need(e['native_authored_forest_admitted'] is False,'private non-admitted forest only')
    if pilot:
        need(e['native_authored_forest_pilot_enabled'] is True and e['actual_leaf_mip_textures_bound'] and byid(e['actual_current_groves'],stock)['species']==['spruce','spruce','beech'],'actual current authored grove')
    else:need(e['actual_active_grove_count']==0 and byid(e['actual_prior_native_photo_groves'],stock)['actual_existing_native_photo_mesh'],'actual existing native photo grove')
    s=byid(n['stocks'],stock);mask=byid(n['stock_art_current']['rows'],stock)
    need(s['kind']==1 and s['left']>0 and s['owner']==0 and s['cell']==mask['cell'] and s['world']==mask['world'] and s['left']==mask['left'] and mask['cells'],'current complete owned finite native wood mask')
    need(c['rect'][2]>0 and c['rect'][3]>0,'actual native canvas CSS rect')
    return {'view':n['view'],'stock':s,'mask':mask,'canvas':c['rect'],'tick':n['tick'],'actors':n['actors'],'raster':[c['width'],c['height']]}
def point(v,w,c):
    x,y,W,H=v['logical_rect'];height=v['orthographic_size'] if v['keep_aspect']==1 else v['orthographic_size']*H/W; width=height*W/H
    d=[p-q for p,q in zip(w,v['position'])];dot=lambda a:sum(p*q for p,q in zip(d,a))
    need(v['near']<=-dot(v['basis'][2])<=v['far'],'stock envelope in camera depth')
    sx=W/2+dot(v['basis'][0])*W/width;sy=H/2-dot(v['basis'][1])*H/height
    return c[0]+sx*c[2]/W,c[1]+sy*c[3]/H
def box(s,padding):
    # Exact native cell width, projected actual wholly current stock square
    # envelope, fixed conservative 4.4m canopy ceiling—not claimed exact
    # mesh bounds. Both screenshots use identical crop without scaling.
    cells=s['mask']['cells'];world=s['stock']['world'];cell=s['stock']['cell'];step=.85
    x=[world[0]+step*(q[0]-cell[0]) for q in cells];z=[world[2]+step*(q[1]-cell[1]) for q in cells]
    pts=[point(s['view'],[a,world[1]+b,c],s['canvas']) for a in (min(x)-step/2-padding,max(x)+step/2+padding) for b in (0,4.4) for c in (min(z)-step/2-padding,max(z)+step/2+padding)]
    return [math.floor(min(p[0] for p in pts))-3,math.floor(min(p[1] for p in pts))-3,math.ceil(max(p[0] for p in pts))+3,math.ceil(max(p[1] for p in pts))+3]
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('before',type=pathlib.Path,help='raw captured screenshot metadata JSON');a.add_argument('after',type=pathlib.Path);a.add_argument('out',type=pathlib.Path);a.add_argument('--stock',type=int,default=1);a=a.parse_args()
    records=[];files=[]
    for p,pilot in [(a.before,False),(a.after,True)]:
        d=read(p);f=p.parent/d['screenshot'];need(f.resolve().parent==p.resolve().parent,'same capture folder');need(d['actual_browser_pixels'] is True and d['qualified'] is True and h(f)==d['sha256'],'actual capture receipt and screenshot hash')
        need(all(len(d[k])==64 and all(c in '0123456789abcdef' for c in d[k]) for k in ['stage_sha256','pack_sha256']),'exact stage/pack pins')
        prior=qcheck(d['before_capture_q'],a.stock,pilot);next_=qcheck(d['after_capture_q'],a.stock,pilot)
        for k in ['view','stock','mask','canvas','raster']:need(prior[k]==next_[k],f'capture {k} drift')
        files.append(f);records.append((d,prior,next_))
    A=records[0][1];B=records[1][1]
    for k in ['view','stock','mask','canvas','raster']:need(A[k]==B[k],f'before/after exact {k} mismatch')
    need(records[0][0]['pack_sha256']!=records[1][0]['pack_sha256'] and records[0][0]['stage_sha256']!=records[1][0]['stage_sha256'],'distinct real private candidates')
    images=[Image.open(f) for f in files];need(images[0].size==images[1].size and images[0].size==(960,540),'exact 960x540 raster')
    need(not a.out.exists(),'fresh crop destination');a.out.mkdir(); receipt={'schema':'vc-r88-native-forest-private-matched-crop/1','stock':a.stock,'actual_camera':A['view'],'actual_current_stock':A['stock'],'actual_mask':A['mask'],'capture_ticks':[[r[1]['tick'],r[2]['tick']] for r in records],'matched_static_stock_and_exact_camera':True,'identical_simulation_tick':len({r[1]['tick'] for r in records}|{r[2]['tick'] for r in records})==1,'scope':'same real screenshot pixels and exact current static grove envelope; other actor poses may differ unless ticks also equal; subjective quality not automatically admitted','actual_raster':list(images[0].size),'captures':[]}
    for label,pad in [('canopy',0.),('ground_context',.85)]:
        b=box(A,pad);need(0<=b[0]<b[2]<=960 and 0<=b[1]<b[3]<=540,'grove crop must be wholly visible')
        for tag,i in [('before',0),('after',1)]:
            dst=a.out/f'{tag}-{label}.png';images[i].crop(b).save(dst)
            receipt['captures'].append({'label':f'{tag}-{label}','box':b,'source_capture_metadata_sha256':h([a.before,a.after][i]),'source_screenshot_sha256':h(files[i]),'stage_sha256':records[i][0]['stage_sha256'],'pack_sha256':records[i][0]['pack_sha256'],'crop_sha256':h(dst),'path':dst.name,'resampled':False})
    (a.out/'receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
