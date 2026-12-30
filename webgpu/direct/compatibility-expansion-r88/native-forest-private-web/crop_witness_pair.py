#!/usr/bin/env python3
"""Actual R87 A and R88 B receipts -> two localized matched pixel comparisons."""
import argparse,json,pathlib,sys
from PIL import Image
from capture_once import sha,need,acheck,static,one
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'vc-r88-native-forest-private-composition'))
from crop_pair import box
p=argparse.ArgumentParser(description=__doc__);p.add_argument('a',type=pathlib.Path);p.add_argument('b',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);p.add_argument('--a-sha',required=True);p.add_argument('--b-sha',required=True);p.add_argument('--stock',type=int,default=1);a=p.parse_args()
A,ar,aw=acheck(a.a,a.a_sha,a.stock)
need(sha(a.b)==a.b_sha,'exact B receipt');B=json.loads(a.b.read_text());br=B['forest_ab_B'];bw=br['actual_before'];end=br['actual_after']
need(B['actual_native_capture'] and B['actual_browser_run'] and B['actual_pack_transfer'] and B['exact_same_camera_current_stock'] and not B['quality_admitted'] and not B['failure'] and not B['public'] and B['A_receipt_sha256']==a.a_sha and B['pack_sha256']!=A['pack_sha256'],'actual private B same camera and current stock')
need(static(aw,a.stock)==static(bw,a.stock)==static(end,a.stock),'exact identical current stock/projection')
af=a.a.parent/ar['screenshot_path'];bf=a.b.parent/br['screenshot_path'];need(sha(bf)==br['screenshot_sha256'],'actual B screenshot')
images=[Image.open(af),Image.open(bf)];need(images[0].size==images[1].size==(960,540),'exact actual raster')
s={'view':aw['view'],'stock':one(aw['stocks'],a.stock),'mask':one(aw['stock_art_current']['rows'],a.stock),'canvas':aw['native_canvas']['rect']}
a.out.mkdir(exist_ok=False);rows=[]
for name,pad in [('canopy',0.),('ground_context',.85)]:
 b=box(s,pad);need(0<=b[0]<b[2]<=960 and 0<=b[1]<b[3]<=540,'current envelope fully visible')
 for tag,i in [('before',0),('after',1)]:
  f=a.out/f'{tag}-{name}.png';images[i].crop(b).save(f);rows.append({'path':f.name,'sha256':sha(f),'source_screenshot_sha256':sha([af,bf][i]),'box':b,'resampled':False})
r={'schema':'vc-r88-native-forest-actual-matched-local-crops/1','actual_A_receipt_sha256':a.a_sha,'actual_B_receipt_sha256':a.b_sha,'stock_id':a.stock,'view':aw['view'],'actual_static_stock':s['stock'],'actual_current_mask':s['mask'],'capture_ticks':[[ar['actual_before']['tick'],ar['actual_after']['tick']],[br['actual_before']['tick'],br['actual_after']['tick']]],'actual_camera_and_static_stock_matched':True,'quality_admitted':False,'scope':'actual identical crop boxes; transient actors may differ by tick. No raster upscaling; human visual assessment separate.','captures':rows}
(a.out/'receipt.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(a.out/'receipt.json'))
