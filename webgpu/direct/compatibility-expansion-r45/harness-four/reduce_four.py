#!/usr/bin/env python3
"""Compact evidence from frozen R45 four actual receipt only. No runtime invocation."""
import json, pathlib, hashlib, sys
rpath=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]); raw=rpath.read_bytes(); r=json.loads(raw)
def pick(d, ks): return {k:d[k] for k in ks if k in d} if isinstance(d,dict) else d
def st(v):
 if not isinstance(v,dict): return v
 return pick(v,['session','sequence','tick','seat','active','paused','input_allowed','hold','view','bank','selected','facility','pending','category','status','sites'])
def sample(v):
 if not isinstance(v,dict):return v
 d=pick(v,['lease','belt','visible','canvas','viewport','fatal','nativeFallback','trustedEvents','touchDiagnostic','passive'])
 for k in ['native','displayed']:d[k]=st(v.get(k))
 d['render']=pick(v.get('render'),['session','sequence','tick','status','backend','missing','houses','raster'])
 return d
keys=['scope','private','webgpu_admission','runner_sha256','proof_sha256','quick_start','steps','match_budget_seconds','opening_pass','selected_scope','selection_aim','selection_pass','command_pass','belt_before_gate','training_receipt','native_enqueue_pass','belt_training_retained_pass','ranked_house_candidate','housing_payment','native_site_pass','exact_wood_delta_pass','house_gate','new_thatch_pass','native_completed_pass','suggested_house_crop_xyxy','functional_pass','pass','failure','errors','capture_pass','capture_error','runtime_capture_error','battle_capture_attempted','frame_trace_read_error','startup_wait_error','browser_close_error']
result=pick(r,keys); result['schema']='vc-r45-four-actual-compact-evidence/1';result['raw_receipt']={'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
result['absent_gate_keys']=[k for k in ['opening_pass','selection_pass','command_pass','functional_pass','pass','native_site_pass','exact_wood_delta_pass','native_completed_pass','new_thatch_pass','native_enqueue_pass','belt_training_retained_pass','capture_pass'] if k not in r]
if 'initial_startup_observation' in r:result['initial_startup_observation']=pick(r['initial_startup_observation'],['started','fatal','loading','message','startupRecoveryPending','errors','actualStartupStages','native','displayed','recoveryResume','evidence'])
for k in ['belt_before','failure_action_observation']: 
 if k in r:result[k]=sample(r[k])
result['trusted_actions']=[]
for action in r.get('physical_actions',[]):
 label=action['label']; info=r.get(label,{})
 result['trusted_actions'].append({'label':label,'aim':action.get('aim'),'request':info.get('request'),'reply':info.get('reply'),'trusted_gate':info.get('trusted_gate'),'passive':(info.get('live') or {}).get('passive'),'touch_diagnostic':(info.get('live') or {}).get('touchDiagnostic')})
if 'house_observations' in r:
 result['house_observations']=[{'native_tick':v.get('native_tick'),'native_site':v.get('native_site'),'proof':pick(v.get('proof'),['site_model_pass','thatch_pass','expected_thatch','retained_slate_observed','checks','thatch_checks','site_id'])} for v in r['house_observations']]
if 'training_observations' in r:result['training_observations']=[sample(v) for v in r['training_observations'][-2:]]
result['capture_boundaries']={}
for name, c in r.get('actual_capture_checkpoints',{}).items():
 f=rpath.parent/name; cap=c.get('capture') or {}; actual=f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest()==cap.get('sha256') and f.stat().st_size==cap.get('bytes')
 result['capture_boundaries'][name]={'reason':c.get('reason'),'capture':cap,'actual_screenshot':c.get('actual_screenshot'),'file_verified':actual,'current_same_camera_bracket':c.get('current_same_camera_bracket'),'feature_bracket':c.get('feature_bracket'),'before':sample(c.get('before')),'after':sample(c.get('after'))}
if 'capture_skipped' in r:result['capture_skipped']={'reason':r['capture_skipped'].get('reason'),'before':sample(r['capture_skipped'].get('before'))}
if 'runtime_stop' in r:result['runtime_stop']=pick(r['runtime_stop'],['started','fatal','message','errors','actualNativeFallback','safeRecoveryEvidence','heldRecoveryState','startupRecoveryPending','native','displayed','last'])
result['limits']='Only actual frozen cloud receipt data. Unrecorded gates absent; no phone hardware/pixel-admission inference. Native transport ACK not paid build unless exact new site and bank evidence. Screenshot scope from actual before/after evidence.'
out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
print(out, out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest())
