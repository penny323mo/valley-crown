from pathlib import Path
import json,hashlib,sys
from PIL import Image,ImageDraw,ImageFont
out=Path(sys.argv[1]);dest=Path(sys.argv[2]);d=json.loads((out/'receipt.json').read_text());old=json.loads(Path('/tmp/vc-r26-smoke/receipt.json').read_text())
digest=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def pick(q,keys):return {k:q[k] for k in keys if k in q} if isinstance(q,dict) else {'non_record_value':q}
def compare(p1,p2,box,title,destination):
 a=Image.open(p1).convert('RGB').crop(box);b=Image.open(p2).convert('RGB').crop(box)
 w,h=a.size;board=Image.new('RGB',(w,2*h+80),'#151c1c');dr=ImageDraw.Draw(board)
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
 dr.text((12,9),'R26 BEFORE: '+title,font=f,fill='#f0dfb0');board.paste(a,(0,40))
 dr.text((12,h+49),'R29 AFTER: '+title,font=f,fill='#f0dfb0');board.paste(b,(0,h+80));board.save(destination)
if (out/'actual-new-game-menu.png').exists():
 compare('/tmp/vc-r26-smoke/actual-main-menu.png',out/'actual-new-game-menu.png',(0,0,844,390),'ACTUAL GAME ENTRY',out/'actual-entry-comparison.png')
def nested(q,needle="R29"):
 if isinstance(q,dict):return {k:(v if needle in k else nested(v,needle)) for k,v in q.items() if needle in k or isinstance(v,(dict,list)) and nested(v,needle)}
 if isinstance(q,list):return [x for v in q if (x:=nested(v,needle))]
 return {}
a=d.get('opening') or {};b=old.get('opening') or {}
con=d.get('construction_observation') or {};prod=d.get('production_observation') or {}
steps=[]
for q in d.get('steps',[]):
 if 'observed' in q:steps.append({'target':q.get('target'),'reply':pick(q.get('reply',{}),['request_id','session','accepted','reason','tick','selected','currentBuildEvidence']),'observed':pick(q.get('observed',{}).get('native',{}),['tick','bank','selected','facility','status','pending'])})
 else:steps.append(q)
for item in [con,prod]:
 if 'samples' in item:
  item['samples']=[{k:v for k,v in s.items() if k not in ('recentEvents','render','displayed','actual_evidence')} for s in item['samples']]
# Cap sample families by deduplication, preserving first and last real samples.
if len(con.get('samples',[]))>10:con['samples']=con['samples'][:5]+con['samples'][-5:]
if len(prod.get('samples',[]))>10:prod['samples']=prod['samples'][:5]+prod['samples'][-5:]
res={'candidate':json.loads(Path('/tmp/vc-r29-work/apply-result.json').read_text()),'actual_smoke_script_sha256':digest(dest/'smoke_match.py'),'source_only_not_deployed':True,'full_actual_receipt_sha256':digest(out/'receipt.json'),'same_opening_camera':bool(a.get('camera') and a.get('camera')==b.get('camera')),'opening_samples':{'R26':b.get('tick'),'R29':a.get('tick')},'timing_not_controlled':True,**pick(d,['host','result','tap_to_battle','quick_start','opening_pass','pass','failure','errors','runtime_pre_capture','runtime_post_capture','runtime_post_opening','last_capture_hold','first_runtime_hold','runtime_stop','final_runtime','natural_economy_observed','worker_stationary_aim','selection_pass','preview_pass','payment','paid_pass','completed','completed_pass','completed_same_site_mesh','complete_slice_pass','actual_capture_checkpoints','button_diagnostic','native_deck_text']),'opening':pick(a,['tick','camera','bank','backend','missing','draws','actualR28Evidence']),'actual_R29_art':nested(a),'steps':steps,'construction':con,'production':prod,'images':{f.name:digest(f) for f in sorted(out.glob('*.png'))}}
(dest/'smoke-evidence.json').write_text(json.dumps(res,ensure_ascii=False,separators=(',',':'))+'\n')
print('size',(dest/'smoke-evidence.json').stat().st_size,'images',list(res['images']))
