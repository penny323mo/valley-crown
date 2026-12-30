#!/usr/bin/env python3
"""Optional original-pixel localized crops. Never runs Godot or a browser."""
import argparse, hashlib, json, math
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent; W=D.parent
BASELINES=[('R197',W/'vc-r197-native-high-output-opening-browser-proof/receipt.json','0eeadcbc5f5032232fc3883a206994c9d1ee1fbd31ebfa83b00546efa28bd65d'),('R206',W/'vc-r206-native-medium-close-browser-proof/receipt.json','d11359d57f7b53daf9cb75dd84e6e7b621f7803358b6167496fa96b15bd72525')]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text())
def extract(j):
 assert j['pass'] and j['screenshot']['qualified'] and j['screenshot']['raster']==[1280,720]
 a,b=[j[k] for k in ('opening_capture_pre','opening_capture_post')]
 va,vb=[q['readback']['native']['view'] for q in (a,b)]; assert va==vb
 ka,kb=[next(k for k in q['readback']['native']['keeps'] if k['id']==0 and k['alive']) for q in (a,b)]; assert ka==kb
 ma,mb=[q['title']['native_detailed_keep'] for q in (a,b)]
 keys=['actual_native_local_bounds','source_asset_sha256','source_triangles','uniform_fit_scale'];g=lambda m:{k:m[k] for k in keys}
 assert ma['actual_visible_detail'] and mb['actual_visible_detail'] and g(ma)==g(mb)
 return va,ka,g(ma)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('actual_r230_receipt',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();j=read(a.actual_r230_receipt);a.out.mkdir(exist_ok=False);r={'schema':'vc-r230-actual-matched-local-crop/1','actual_r230_receipt_sha256':sha(a.actual_r230_receipt),'compared':[],'held':[],'causal_lighting_claim':False,'no_resize_or_enhancement':True,'phone_verified':False}
 try:
  assert j['schema']=='vc-r230-actual-native-sky-ibl-raster/1' and j['actual_r230_ibl_scope']['actual_native_environment_and_same_cubemap_draw_bracket']; current=extract(j)
  cur=a.actual_r230_receipt.parent/j['screenshot']['path'];assert sha(cur)==j['screenshot']['sha256']
  v,k,g=current;lr=v['logical_rect']; assert lr==[0,0,960,540] and v['keep_aspect']==1
  pos=[k['world'][i]-v['focus'][i]+(1.8 if i==1 else 0) for i in range(3)];scale=lr[3]/v['orthographic_size'];dot=lambda x,y:sum(a*b for a,b in zip(x,y));cx=round((lr[2]/2+scale*dot(pos,v['basis'][0]))*1280/lr[2]);cy=round((lr[3]/2-scale*dot(pos,v['basis'][1]))*720/lr[3]);rect=[cx-120,cy-120,cx+120,cy+120];assert rect[0]>=0 and rect[1]>=0 and rect[2]<=1280 and rect[3]<=720
  for tag,p,pin in BASELINES:
   try:
    assert sha(p)==pin;old=read(p);assert extract(old)==current,'camera, same native keep geometry or actual bracket differs';op=p.parent/old['screenshot']['path'];assert sha(op)==old['screenshot']['sha256']
    imgs=[]
    for name,f in [('before-'+tag,op),('current-R230-'+tag,cur)]:
     o=a.out/(name+'-castle-context.png')
     with Image.open(f) as im:assert im.size==(1280,720);im.crop(rect).save(o)
     imgs.append({'file':o.name,'sha256':sha(o),'actual_parent_sha256':sha(f)})
    r['compared'].append({'prior':tag,'current_camera_keep_geometry_exact':True,'rect':rect,'original_pixel_dimensions':[240,240],'not_segmentation':'castle and surrounding fixed world context','images':imgs,'tick_brackets':[old['screenshot']['actual_native_tick_bracket'],j['screenshot']['actual_native_tick_bracket']]})
   except Exception as e:r['held'].append({'prior':tag,'reason':str(e) or 'exact prior raster/camera/geometry gate not met'})
 except Exception as e:r['held'].append({'current':'R230','reason':str(e) or 'actual current qualified raster/geometry gate not met'})
 (a.out/'receipt.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(json.dumps(r));return 0 if r['compared'] else 1
if __name__=='__main__':raise SystemExit(main())
