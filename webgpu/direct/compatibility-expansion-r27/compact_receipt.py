from pathlib import Path
import json,hashlib,sys
from PIL import Image,ImageDraw,ImageFont
out=Path(sys.argv[1]);dest=Path(sys.argv[2]);d=json.loads((out/'receipt.json').read_text());old=json.loads(Path('/tmp/vc-r26-smoke/receipt.json').read_text())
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
if same and d.get('pass') and (out/'actual-opening.png').exists():
 compare('/tmp/vc-r26-smoke/actual-opening.png',out/'actual-opening.png',[('Keep: same native camera, cropped actual frames',(387,118,581,313)),('Forest edge, same camera',(645,76,835,260))],[('R26 BEFORE',f'Actual native tick {b.get("tick")}'),('R27 AFTER',f'Actual native tick {a.get("tick")}')],out/'actual-art-comparison.png')


group=d.get('group_observation') or {};atlas=d.get('atlas_observation') or {}
# Compare UI only, not synchronized simulation time. Both crops are real
# native selected state; record role count separately.
old_group=old.get('group_observation') or {}
if group.get('selection_pass') and old_group.get('selection_pass') and (out/'actual-selected-group.png').exists():
 compare('/tmp/vc-r26-smoke/actual-selected-group.png',out/'actual-selected-group.png',[('Native selection panel; actual screens, different ticks',(0,202,462,390))],[('R26 BEFORE',f"Native selected {old_group['routed']['reply']['selected']}"),('R27 AFTER',f"Native selected {group['routed']['reply']['selected']}")],out/'actual-hud-comparison.png')

def nested(q,needle="R27"):
 if isinstance(q,dict):
  return {k:(v if needle in k else nested(v,needle)) for k,v in q.items() if needle in k or isinstance(v,(dict,list)) and nested(v,needle)}
 if isinstance(q,list):return [x for v in q if (x:=nested(v,needle))]
 return {}
res={'candidate':json.loads(Path('/tmp/vc-r27-work/apply-result.json').read_text()),'actual_smoke_script_sha256':digest(dest/'smoke_atlas.py'),'source_only_not_deployed':True,'full_actual_receipt_sha256':digest(out/'receipt.json'),'same_opening_camera':same,'opening_capture_usable_for_art_comparison':bool(d.get('pass')),'opening_capture_showed_native_safe_recovery_dialog':not bool(d.get('pass')),'opening_samples':{'R26':b.get('tick'),'R27':a.get('tick')},'timing_not_controlled':True,**pick(d,['host','result','tap_to_battle','opening_pass','pass','failure','errors']),'opening':pick(a,['tick','camera','bank','backend','missing','draws','actualR27Evidence']),'actual_R27_art':nested(a),'group':pick(group,['aim','drag_preview','routed','squad_ui','actual_selected_instrument','selection_pass','error']),'atlas':atlas,'raw_observations':{f.name:digest(f) for f in out.glob('*-observation.json')},'images':{f.name:digest(f) for f in sorted(out.glob('*.png'))}}
(dest/'smoke-evidence.json').write_text(json.dumps(res,ensure_ascii=False,separators=(',',':'))+'\n')
print('same camera',same,'size',(dest/'smoke-evidence.json').stat().st_size,'images',list(res['images']))
