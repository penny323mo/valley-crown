"""Keep actual bounded browser evidence with hashes of full receipts; no image fabrication."""
import json,hashlib,sys
from pathlib import Path
out=Path(sys.argv[1]);dest=Path(sys.argv[2])
d=json.loads((out/'receipt.json').read_text())
def pin(p):return {'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def pick(r,keys):return {k:r[k] for k in keys if isinstance(r,dict) and k in r}
def small(r,depth=0):
 if depth>9:return None
 if isinstance(r,dict):return {k:small(v,depth+1) for k,v in r.items() if k not in ('current_b64','explored_b64','known_b64','known_terrain_b64','base64','encoded','terrain_height_b64')}
 if isinstance(r,list):return [small(v,depth+1) for v in (r if len(r)<=16 else r[:8]+r[-8:])]
 if isinstance(r,str) and len(r)>1800:return {'text_bytes':len(r.encode()),'sha256':hashlib.sha256(r.encode()).hexdigest(),'preview':r[:220]}
 return r
keys=['scope','startup_recovery_initial_checkpoint','startup_failure_native_observation','startup_recovery_pending','initial_startup_observation','startup_first_result','title_capture_error','title_capture','title_capture_checkpoint','private','webgpu_admission','host','quick_start','result','tap_to_battle','opening_pass','match_budget_seconds','recovery_observation','runtime_pre_capture','opening','runtime_post_opening','runtime_on_failure','final_runtime','worker_stationary_aim','selection_pass','arm_command','actual_deck_layout','native_deck_text','natural_economy_observed','preview_pass','placement_reply','payment','construction_site_pass','exact_debit_pass','paid_pass','completed','completed_pass','completed_same_site_mesh','construction_observation','production_observation','trained_selection_pass','normal_production_pass','same_session_recovery_pass','movement_pass','movement_observation','trained_selection_pass','complete_slice_pass','pass','error','failure','errors','actual_capture_checkpoints']
res=small(pick(d,keys))
res['steps']=[small(q) if 'observed' not in q else {'target':q.get('target'),'reply':small(pick(q.get('reply',{}),['request_id','session','accepted','reason','tick','selected','currentBuildEvidence'])),'observed':small(pick(q.get('observed',{}).get('native',{}),['tick','bank','selected','facility','status','pending']))} for q in d.get('steps',[])]
res['actual_candidate']=json.loads((dest/'apply-result.json').read_text())
res['source_only_not_deployed']=True
res['full_actual_receipt']=pin(out/'receipt.json')
if (out/'run.log').exists():res['raw_log']=pin(out/'run.log')
res['actual_smoke_script']=pin(dest/'smoke.py')
res['all_images']={f.name:pin(f) for f in out.glob('*.png')}
if 'frame_trace' in d:
 # Full fixed-size scalar telemetry dump, not a synthetic timeline.
 trace=d['frame_trace'];data=json.dumps(trace,ensure_ascii=False,separators=(',',':'))+'\n'
 (dest/'actual-frame-trace.json').write_text(data)
 res['actual_frame_trace']=pin(dest/'actual-frame-trace.json')
if 'frame_trace_read_error' in d:res['frame_trace_read_error']=d['frame_trace_read_error']
for f in sorted(out.glob('*observation.json')):res[f.name]=pin(f)
(dest/'smoke-evidence.json').write_text(json.dumps(res,ensure_ascii=False,separators=(',',':'))+'\n')
print('evidence',pin(dest/'smoke-evidence.json'))
