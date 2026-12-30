#!/usr/bin/env python3
"""Crop only genuine qualified before/after actual screenshot original pixels; no edits."""
import argparse,hashlib,json
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent;W=D.parent
p=argparse.ArgumentParser();p.add_argument('after',type=Path);a=p.parse_args()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
before=W/'vc-r274-native-web-safe-understory-browser-proof'
records=[json.loads((x/'receipt.json').read_text()) for x in (before,a.after)]
assert sha(before/'receipt.json')=='624ae0839210c91c3ee81aa027d9c6da5bcd10a28004e6bfc10a2509360c4501'
assert all(r['pass'] and r['screenshot']['qualified'] and r['screenshot']['raster']==[1280,720] for r in records)
views=[r[phase]['readback']['native']['view'] for r in records for phase in ('opening_capture_pre','opening_capture_post')]
assert all(x==views[0] for x in views)
xy=(620,155,940,445)
data=[]
for d,r,n in zip((before,a.after),records,('actual-before-r274-old-shape-castle-original-pixels.png','actual-after-r283-round-tower-castle-original-pixels.png')):
 src=d/r['screenshot']['path'];assert sha(src)==r['screenshot']['sha256'];out=a.after/n;assert not out.exists()
 with Image.open(src) as im:
  assert im.size==(1280,720)
  im.crop(xy).save(out)
 with Image.open(src) as orig,Image.open(out) as crop:
  assert orig.crop(xy).tobytes()==crop.tobytes() and crop.size==(320,290)
 data.append({'source_receipt_sha256':sha(d/'receipt.json'),'source_image_sha256':sha(src),'crop_path':n,'crop_sha256':sha(out),'crop_xyxy':list(xy),'crop_pixels':[320,290],'actual_original_pixels_exact':True})
j={'schema':'vc-r283-actual-same-camera-original-pixel-comparison/1','actual_before_after_separate_runs':True,'actual_same_camera_and_backing':True,'actual_source_changes_not_isolated_per_pixel':True,'manual_visual_inspection_pending':True,'actual_pairs':data}
out=a.after/'original-pixel-comparison-receipt.json';assert not out.exists();out.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n');print(sha(out))
