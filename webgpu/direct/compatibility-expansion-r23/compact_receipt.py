from pathlib import Path
import json,hashlib,sys
from PIL import Image,ImageDraw,ImageFont
out=Path(sys.argv[1]);dest=Path(sys.argv[2]);d=json.loads((out/'receipt.json').read_text());old=json.loads(Path('/tmp/vc-r22-smoke/receipt.json').read_text())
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
 compare('/tmp/vc-r22-smoke/actual-opening.png',out/'actual-opening.png',[('Royal keep: same exact native camera',(393,128,585,290)),('Road and riverbank ground',(207,120,477,356)),('Grove canopy and mineral position',(570,70,836,260)),('Battle instruments and map',(0,236,347,390))],[('R22 BEFORE',f'Actual native tick {b.get("tick")}'),('R23 AFTER',f'Actual native tick {a.get("tick")}')],out/'actual-art-comparison.png')

old_barracks=json.loads(Path('/tmp/vc-r22-smoke/receipt.json').read_text())
old_done=old_barracks.get('completed_render_evidence') or {}
new_done=d.get('completed_render_evidence') or {}
barracks_same=bool(old_done.get('camera') and old_done['camera']==new_done.get('camera') and old_barracks.get('completed',{}).get('site',{}).get('cell')==d.get('completed',{}).get('site',{}).get('cell'))
if barracks_same and (out/'actual-completed.png').exists():
 compare('/tmp/vc-r22-smoke/actual-completed.png',out/'actual-completed.png',[('Actual paid barracks, same camera/site; label partly covers roof',(267,146,396,268)),('Town and road, same camera after paid construction',(397,116,594,294))],[('R22 BEFORE',f'Actual observed tick {old_done.get("tick")}'),('R23 AFTER',f'Actual observed tick {new_done.get("tick")}')],out/'actual-barracks-comparison.png')

def nested(q,needle="R23"):
 if isinstance(q,dict):
  return {k:(v if needle in k else nested(v,needle)) for k,v in q.items() if needle in k or isinstance(v,(dict,list)) and nested(v,needle)}
 if isinstance(q,list):return [x for v in q if (x:=nested(v,needle))]
 return {}
eco=d.get("economic_progression") or {}
def short_sample(s):return pick(s,['label','tick','bank','age','selected','facility','status','pending'])
economic={**pick(eco,['keep_selection_pass','age_pass','market_complete_pass','trade_complete_pass','hold']),"samples":[short_sample(q) for q in eco.get("samples",[])]}
for key in ['age_command','market_arm','source_select','trade']:
 if key in eco:
  q=eco[key];economic[key]={'before':short_sample(q['before']),'after':short_sample(q['after']),'reply':pick(q['reply'],['request_id','session','accepted','reason','tick','currentBuildEvidence'])}
if 'market_placement' in eco:
 m=eco['market_placement'];economic['market_placement']={'before':short_sample(m['before']),'site':m['site'],'reply':pick(m['reply'],['request_id','session','accepted','reason','tick','currentBuildEvidence'])}
if 'market_render_evidence' in eco:economic['market_render_evidence']=eco['market_render_evidence']
res={'candidate':json.loads(Path('/tmp/vc-r23-work/apply-result.json').read_text()),'smoked_candidate_manifest':json.loads(Path('/tmp/vc-r23-work/apply-result.json').read_text())['manifest'],'actual_smoke_script_sha256':digest(dest/'smoke_paid.py'),'source_only_not_deployed':True,'full_actual_receipt_sha256':digest(out/'receipt.json'),'same_opening_camera':same,'same_completed_barracks_camera_and_site':barracks_same,'opening_samples':{'R22':b.get('tick'),'R23':a.get('tick')},'timing_not_controlled':True,**pick(d,['host','result','tap_to_battle','opening_pass','barracks_core_pass','pass','failure','errors','planning_panel_pass','planning_panel','planning_panel_hold','worker_stationary_aim','payment','completed','completed_pass','completed_same_site_mesh']),'opening':pick(a,['tick','camera','bank','backend','missing','draws','actualR23Evidence','topology','tufts']),'actual_R23_art':nested(a),'economy':economic,'raw_observations':{f.name:digest(f) for f in out.glob('*.json')},'images':{f.name:digest(f) for f in sorted(out.glob('*.png'))}}
(dest/'smoke-evidence.json').write_text(json.dumps(res,ensure_ascii=False,separators=(',',':'))+'\n')
print('same camera',same,'size',(dest/'smoke-evidence.json').stat().st_size,'images',list(res['images']))
