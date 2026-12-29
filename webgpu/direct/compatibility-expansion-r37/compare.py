"""Crop literal pixels at the exact same native camera; no resampling or generation."""
import hashlib, json, sys
from pathlib import Path
from PIL import Image, ImageDraw,ImageFont
prior=Path(sys.argv[1]);current=Path(sys.argv[2]);out=Path(sys.argv[3]);meta=Path(sys.argv[4])
def actual(dir,name):
 d=json.loads((dir/'receipt.json').read_text())
 rec=d['actual_capture_checkpoints'][name]
 assert rec['actual_screenshot'] and rec['active_after'],(dir,rec.get('actual_screenshot'),rec.get('active_after'))
 im=Image.open(dir/name).convert('RGB')
 return d,rec,im
def pin(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a,ar,ai=actual(prior,'actual-r36-opening.png')
b,br,bi=actual(current,'actual-r37-opening.png')
assert ai.size==bi.size==(844,390)
for key in ('basis','focus','position','logical_rect','orthographic_size'):
 assert a['opening']['camera'][key]==b['opening']['camera'][key],('camera mismatch',key)
box=(245,96,595,350)
w,h=box[2]-box[0],box[3]-box[1]
img=Image.new('RGB',(2*w+24,h+54),(15,26,25))
draw=ImageDraw.Draw(img)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
for i,(label,im,rec) in enumerate([('R36 BEFORE',ai,ar),('R37 AFTER',bi,br)]):
 x=8+i*(w+8)
 draw.text((x,8),label,fill=(235,219,177),font=font)
 img.paste(im.crop(box),(x,29))
 ticks=[rec[t]['displayed']['tick'] for t in ('before','after')]
 draw.text((x,33+h),f'Actual cloud capture | ticks {ticks[0]}–{ticks[1]}',fill=(215,221,208),font=small)
img.save(out)
meta.write_text(json.dumps({'scope':'literal pixel crops of actual cloud compositor, no upscale; same native camera, different ticks; not phone or hosted release','box':box,'camera':a['opening']['camera'],'images':[{'path':'actual-r36-opening.png','sha256':pin(prior/'actual-r36-opening.png'),'before_tick':ar['before']['displayed']['tick'],'after_tick':ar['after']['displayed']['tick']},{'path':'actual-r37-opening.png','sha256':pin(current/'actual-r37-opening.png'),'before_tick':br['before']['displayed']['tick'],'after_tick':br['after']['displayed']['tick']}],'comparison_sha':pin(out)},ensure_ascii=False,indent=2)+'\n')
