from pathlib import Path
import json,hashlib,sys
from PIL import Image,ImageDraw,ImageFont
out=Path(sys.argv[1]);dest=Path(sys.argv[2]);d=json.loads((out/'receipt.json').read_text());old=json.loads(Path('/tmp/vc-r25-smoke/receipt.json').read_text())
digest=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def pick(q,keys):return {k:q[k] for k in keys if k in q}
a=d.get('opening') or {};b=old.get('opening') or {};same=bool(a.get('camera') and a['camera']==b.get('camera'))
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';f=ImageFont.truetype(font,19);sm=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
def compare(p1,p2,boxes,labels,destination):
 im1=Image.open(p1).convert('RGB');im2=Image.open(p2).convert('RGB')
 if im1.size!=im2.size:return
 board=Image.new('RGB',(900,60+len(boxes)*350),'#141a1b');dr=ImageDraw.Draw(board)
 for x,(tag,detail) in zip([16,460],labels):
  dr.text((x,12),tag,font=f,fill='#f5deb0');dr.text((x,37),detail,font=sm,fill='#d0d3d0')
 y=62
 for label,box in boxes:
  dr.text((16,y),label,font=sm,fill='#d0d3d0');y+=22
  for x,img in [(16,im1),(460,im2)]:
   cut=img.crop(box);scale=min(416/cut.width,300/cut.height);cut=cut.resize((round(cut.width*scale),round(cut.height*scale)),Image.Resampling.LANCZOS);board.paste(cut,(x,y))
  y+=328
 board.save(destination)
if same and (out/'actual-opening.png').exists():
 compare('/tmp/vc-r25-smoke/actual-opening.png',out/'actual-opening.png',[('Keep: same native camera, cropped actual frames',(387,118,581,313)),('Ground and starting army',(242,102,447,353))],[('R25 BEFORE',f'Actual native tick {b.get("tick")}'),('R26 AFTER',f'Actual native tick {a.get("tick")}')],out/'actual-art-comparison.png')

march=d.get('march_observation') or {};group=d.get('group_observation') or {}
def nested(q,needle="R26"):
 if isinstance(q,dict):
  return {k:(v if needle in k else nested(v,needle)) for k,v in q.items() if needle in k or isinstance(v,(dict,list)) and nested(v,needle)}
 if isinstance(q,list):return [x for v in q if (x:=nested(v,needle))]
 return {}
res={'candidate':json.loads(Path('/tmp/vc-r26-work/apply-result.json').read_text()),'actual_smoke_script_sha256':digest(dest/'smoke_group.py'),'source_only_not_deployed':True,'full_actual_receipt_sha256':digest(out/'receipt.json'),'same_opening_camera':same,'opening_samples':{'R25':b.get('tick'),'R26':a.get('tick')},'timing_not_controlled':True,**pick(d,['host','result','tap_to_battle','opening_pass','pass','failure','errors']),'opening':pick(a,['tick','camera','bank','backend','missing','draws','actualR26Evidence']),'actual_R26_art':nested(a),'group':pick(group,['aim','drag_preview','routed','squad_ui','actual_selected_instrument','selection_pass','error']),'march':{**{k:v for k,v in march.items() if k!='samples'},'samples':[{'seconds':s.get('seconds'),'native':s.get('native'),'shown':s.get('shown'),'feedback':s.get('feedback'),'muster':s.get('muster'),'fatal':s.get('fatal')} for s in march.get('samples',[])]},'raw_observations':{f.name:digest(f) for f in out.glob('*-observation.json')},'images':{f.name:digest(f) for f in sorted(out.glob('*.png'))}}
(dest/'smoke-evidence.json').write_text(json.dumps(res,ensure_ascii=False,separators=(',',':'))+'\n')
print('same camera',same,'size',(dest/'smoke-evidence.json').stat().st_size,'images',list(res['images']))
