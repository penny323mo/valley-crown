#!/usr/bin/env python3
"""Actual R87 A and R88 B receipts -> two localized matched pixel comparisons."""
import argparse,json,pathlib,sys
from PIL import Image
from capture_once import sha,need,acheck,static,one
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'vc-r88-native-forest-private-composition'))
from crop_pair import box
import math
p=argparse.ArgumentParser(description=__doc__);p.add_argument('a',type=pathlib.Path);p.add_argument('b',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);p.add_argument('--a-sha',required=True);p.add_argument('--b-sha',required=True);p.add_argument('--stock',type=int,default=1);a=p.parse_args()
A,ar,aw=acheck(a.a,a.a_sha,a.stock)
need(sha(a.b)==a.b_sha,'exact B receipt');B=json.loads(a.b.read_text());br=B['forest_ab_B'];bw=br['actual_before'];end=br['actual_after']
need(B['actual_native_capture'] and B['actual_browser_run'] and B['actual_pack_transfer'] and B['exact_same_camera_current_stock'] and not B['quality_admitted'] and not B['failure'] and not B['public'] and B['A_receipt_sha256']==a.a_sha and B['pack_sha256']!=A['pack_sha256'],'actual private B same camera and current stock')
need(static(aw,a.stock)==static(bw,a.stock)==static(end,a.stock),'exact identical target current stock/projection')
need(one(bw['native_environment']['actual_current_groves'],a.stock)==one(end['native_environment']['actual_current_groves'],a.stock),'B exact target authored visual identity')
af=a.a.parent/ar['screenshot_path'];bf=a.b.parent/br['screenshot_path'];need(sha(bf)==br['screenshot_sha256'],'actual B screenshot')
images=[Image.open(af),Image.open(bf)];need(images[0].size==images[1].size==(960,540),'exact actual raster')
s={'view':aw['view'],'stock':one(aw['stocks'],a.stock),'mask':one(aw['stock_art_current']['rows'],a.stock),'canvas':aw['native_canvas']['rect']}
def projected_stock_envelope(w,row,pad=.85):
    v=w['view'];c=w['native_canvas']['rect'];x,y,W,H=v['logical_rect'];height=v['orthographic_size'] if v['keep_aspect']==1 else v['orthographic_size']*H/W;width=height*W/H
    world=row['world'];cell=row['cell'];step=.85
    xs=[world[0]+step*(p[0]-cell[0]) for p in row['cells']];zs=[world[2]+step*(p[1]-cell[1]) for p in row['cells']];pts=[]
    for X in (min(xs)-step/2-pad,max(xs)+step/2+pad):
      for Y in (0,4.4):
       for Z in (min(zs)-step/2-pad,max(zs)+step/2+pad):
        delta=[a-b for a,b in zip([X,world[1]+Y,Z],v['position'])];dot=lambda a:sum(p*q for p,q in zip(delta,a))
        pts.append([c[0]+(W/2+dot(v['basis'][0])*W/width)*c[2]/W,c[1]+(H/2-dot(v['basis'][1])*H/height)*c[3]/H,-dot(v['basis'][2])])
    bounds=[math.floor(min(q[0] for q in pts))-3,math.floor(min(q[1] for q in pts))-3,math.ceil(max(q[0] for q in pts))+3,math.ceil(max(q[1] for q in pts))+3]
    depth=[min(q[2] for q in pts),max(q[2] for q in pts)]
    return bounds,depth,depth[1]<v['near'] or depth[0]>v['far']
def changed_rows(a,b,id,target):
    amap={r['id']:r for r in a['stock_art_current']['rows']};bmap={r['id']:r for r in b['stock_art_current']['rows']};out=[]
    for k in sorted(set(amap)|set(bmap)):
      if k==id or amap.get(k)==bmap.get(k):continue
      envelopes=[]
      for frame,row in [(a,amap.get(k)),(b,bmap.get(k))]:
       if not row:continue
       bounds,depth,clip=projected_stock_envelope(frame,row)
       intersects=not clip and bounds[0]<target[2] and bounds[2]>target[0] and bounds[1]<target[3] and bounds[3]>target[1]
       envelopes.append({'projected_bounds':bounds,'depth':depth,'fully_depth_clipped':clip,'intersects_target_context':intersects})
      out.append({'id':k,'before_left':amap.get(k,{}).get('left'),'after_left':bmap.get(k,{}).get('left'),'actual_envelopes':envelopes,'possible_overlap':any(e['intersects_target_context'] for e in envelopes)})
    return out

a.out.mkdir(exist_ok=False);rows=[]
for name,pad in [('canopy',0.),('ground_context',.85)]:
 b=box(s,pad);need(0<=b[0]<b[2]<=960 and 0<=b[1]<b[3]<=540,'current envelope fully visible')
 for tag,i in [('before',0),('after',1)]:
  f=a.out/f'{tag}-{name}.png';images[i].crop(b).save(f);rows.append({'path':f.name,'sha256':sha(f),'source_screenshot_sha256':sha([af,bf][i]),'box':b,'resampled':False})
r={'schema':'vc-r88-native-forest-actual-matched-local-crops/1','actual_A_receipt_sha256':a.a_sha,'actual_B_receipt_sha256':a.b_sha,'stock_id':a.stock,'view':aw['view'],'actual_static_stock':s['stock'],'actual_current_mask':s['mask'],'comparison_scope':'exact target grove only, not whole scene','other_changed_stock_envelopes':{'A_bracket':changed_rows(aw,ar['actual_after'],a.stock,box(s,.85)),'B_bracket':changed_rows(bw,end,a.stock,box(s,.85)),'A_to_B':changed_rows(aw,bw,a.stock,box(s,.85))},'capture_ticks':[[ar['actual_before']['tick'],ar['actual_after']['tick']],[br['actual_before']['tick'],br['actual_after']['tick']]],'actual_camera_and_static_stock_matched':True,'quality_admitted':False,'scope':'actual identical crop boxes; transient actors may differ by tick. No raster upscaling; human visual assessment separate.','captures':rows}
(a.out/'receipt.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(a.out/'receipt.json'))
