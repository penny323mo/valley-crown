#!/usr/bin/env python3
"""Genuine original pixel terrain/road comparison; no camera pose claim, no resize."""
from pathlib import Path
import argparse,hashlib,json
from PIL import Image
D=Path(__file__).resolve().parent;W=D.parent
p=argparse.ArgumentParser();p.add_argument('after',type=Path);p.add_argument('--later-art',action='store_true');a=p.parse_args()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
before=W/'vc-r303-six-native-hud-woodland-browser-proof';r=[json.loads((x/'receipt.json').read_text()) for x in (before,a.after)]
assert sha(before/'receipt.json')=='f695e6144ccaff5b5a41b1f4158cefbe9997996c50e8754b9dee1d9a45ea6eb1'
assert r[0]['actual_screenshot_pass'] and r[0]['screenshot']['qualified'] and r[0]['screenshot']['raster']==[1280,720]
if a.later_art:
 current=r[1]['actual_later_art_screenshot'];assert current['actual_post_draw_bracket_qualified'] and current['actual_same_r303_opening_ground_projection'] and current['raster']==[1280,720]
else:
 current=r[1]['screenshot'];assert r[1]['actual_screenshot_pass'] and current['qualified'] and r[1]['actual_same_r303_opening_ground_projection'] and current['raster']==[1280,720]
tag='later-art' if a.later_art else 'opening'
screens=[r[0]['screenshot'],current]
rows=[]
for xy,name in (((760,245,1040,480),'castle-coping-arch'),((660,440,820,620),'tree-grove'),((0,0,1280,125),'field-hud')):
 for d,j,k in zip((before,a.after),screens,('before-r303-'+tag,'after-r330-'+tag)):
  src=d/j['path'];assert sha(src)==j['sha256'];out=a.after/f'actual-{k}-{name}-original-pixels.png';assert not out.exists()
  with Image.open(src) as im:
   assert im.size==(1280,720);im.crop(xy).save(out)
  with Image.open(src) as orig,Image.open(out) as crop:assert orig.crop(xy).tobytes()==crop.tobytes()
  rows.append({'path':out.name,'sha256':sha(out),'original_source_sha256':sha(src),'xyxy':xy,'original_pixels_exact':True})
o={'schema':'vc-r330-six-genuine-original-pixel-visual-comparison/1','actual_prior_r303_receipt':sha(before/'receipt.json'),'actual_current_receipt':sha(a.after/'receipt.json'),'actual_current_capture_scope':tag,'actual_same_native_ground_projection':True,'actual_full_3d_camera_pose_not_observed':True,'actual_separate_runs_not_same_tick':True,'actual_later_art_bindings_are_not_opening_claim':True,'actual_later_art_bracket_gates':{k:v for k,v in r[1].items() if a.later_art and k.startswith('actual_') and 'bracket_qualified' in k},'manual_visual_review_pending':True,'rows':rows}
p=a.after/f'{tag}-original-pixel-comparison-receipt.json';assert not p.exists();p.write_text(json.dumps(o,indent=2,sort_keys=True)+'\n');print(sha(p))
