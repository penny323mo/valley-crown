#!/usr/bin/env python3
from pathlib import Path
from PIL import Image
import hashlib,json,argparse
D=Path(__file__).resolve().parent;W=D.parent
p=argparse.ArgumentParser();p.add_argument('after',type=Path);a=p.parse_args()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
before=W/'vc-r315-six-title-paid-native-dispatch-browser-proof';records=[json.loads((d/'receipt.json').read_text()) for d in (before,a.after)];assert sha(before/'receipt.json')=='6238ab1cedef58a5af39f66ec7d64b7f4ae5c83a2b69f5d996646dd1de89f85b'
assert all(r['actual_title_screenshot_pass'] and r['title_screenshot']['raster']==[1280,720] for r in records)
rows=[]
for d,r,k in zip((before,a.after),records,('prior-r315','current-r322')):
 src=d/r['title_screenshot']['path'];assert sha(src)==r['title_screenshot']['sha256'];out=a.after/f'actual-{k}-title-modes-original-pixels.png';xy=(65,330,1210,670);assert not out.exists()
 with Image.open(src) as im:assert im.size==(1280,720);im.crop(xy).save(out)
 with Image.open(src) as im,Image.open(out) as crop:assert im.crop(xy).tobytes()==crop.tobytes()
 rows.append({'actual_image_sha256':sha(src),'path':out.name,'sha256':sha(out),'xyxy':xy,'actual_original_pixels_exact':True})
o={'schema':'vc-r322-actual-native-title-font-raster-comparison/1','actual_prior_r315_receipt_sha256':sha(before/'receipt.json'),'actual_current_receipt_sha256':sha(a.after/'receipt.json'),'actual_same_backing_and_screen_dimensions':[1280,720],'actual_separate_layouts_not_exact_glyph_registration':True,'manual_actual_glyph_and_clip_review_pending':True,'rows':rows};f=a.after/'title-font-original-pixel-comparison-receipt.json';f.write_text(json.dumps(o,indent=2,sort_keys=True)+'\n');print(sha(f))
