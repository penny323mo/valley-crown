#!/usr/bin/env python3
"""Original pixels only. R330 same ground projection versus current phase, no full pose or hidden data."""
from pathlib import Path
from PIL import Image
import argparse,hashlib,json
D=Path(__file__).resolve().parent;W=D.parent
p=argparse.ArgumentParser();p.add_argument('after',type=Path);p.add_argument('--later-art',action='store_true');a=p.parse_args()
def sha(f):
 with f.open('rb') as x:return hashlib.file_digest(x,'sha256').hexdigest()
before=W/'vc-r330-six-gameplay-first-browser-proof';old=json.loads((before/'receipt.json').read_text());new=json.loads((a.after/'receipt.json').read_text());assert sha(before/'receipt.json')=='49d28f20158e4fbaa06db097164301bd0d5709ebce08a0cc8db23f0ccceb8050'
if a.later_art:
 current=new['actual_later_art_screenshot'];assert current['actual_post_draw_bracket_qualified'] and current['actual_same_R330_opening_ground_projection'];scope='later-art';road_gate=new.get('actual_later_cartway_bracket_qualified',False);pine_gate=new.get('actual_later_pine_fallback_bracket_qualified',False)
else:
 current=new['screenshot'];assert new['actual_screenshot_pass'] and current['qualified'] and new['actual_same_R330_opening_ground_projection'];scope='opening';road_gate=new.get('actual_opening_cartway_bracket_qualified',False);pine_gate=new.get('actual_opening_pine_fallback_bracket_qualified',False)
assert old['screenshot']['raster']==current['raster']==[1280,720];rows=[]
for xy,label in [((350,465,675,625),'road-near-home'),((760,100,1100,245),'road-upper-field'),((675,470,825,620),'tree-fallback')]:
 for root,k,tag in ((before,old['screenshot'],'before-r330'),(a.after,current,'after-current')):
  src=root/k['path'];assert sha(src)==k['sha256'];out=a.after/f'actual-{tag}-{scope}-{label}-original-pixels.png';assert not out.exists()
  with Image.open(src) as im:assert im.size==(1280,720);im.crop(xy).save(out)
  with Image.open(src) as im,Image.open(out) as c:assert im.crop(xy).tobytes()==c.tobytes()
  rows.append({'path':out.name,'sha256':sha(out),'source_sha256':sha(src),'xyxy':xy,'original_pixels_exact':True})
o={'schema':'vc-next-six-r330-direct-original-pixel-road-pine-comparison/1','prior_receipt_sha256':sha(before/'receipt.json'),'current_receipt_sha256':sha(a.after/'receipt.json'),'actual_capture_scope':scope,'actual_same_native_ground_projection':True,'actual_same_full_3d_camera_pose_not_measured':True,'actual_separate_ticks_and_runs':True,'actual_current_road_native_binding_bracket_qualified':road_gate,'actual_current_pine_fallback_native_binding_bracket_qualified':pine_gate,'actual_pine_fallback_not_2k_and_not_authored_beech':True,'actual_manual_visible_tree_and_ui_occlusion_review_required':True,'rows':rows};f=a.after/f'{scope}-r330-direct-road-pine-original-pixel-comparison.json';f.write_text(json.dumps(o,indent=2,sort_keys=True)+'\n');print(sha(f))
