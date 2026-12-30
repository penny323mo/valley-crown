from pathlib import Path
import json,hashlib
P=Path('../../vc-r189-integrated-portal-forestry-private-source/project');O=Path('overlay')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rep(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
f=P/'frontier_r130_native_armored_spear.gd';s=f.read_text()
s=rep(s,'var next_tick:=0','''var next_tick:=0
# R195: retain normal current actor recheck cadence when idle; while an
# eligible native actor awaits its source material chain, allow one exact
# source step per genuine distinct process frame instead of 13 sim ticks.
var r195_progress_live:=false
var r195_last_action_frame:=-1
var r195_last_scan_tick:=-1
var r195_last_eligible_count:=0
var r195_reason:="not_started"
func _r195_pending()->bool:
 return detail==null or (r133_leather.enabled() and not r133_leather.finalized) or (r140_chainmail.enabled() and not r140_chainmail.finalized) or (r145_woven.enabled() and not r145_woven.finalized) or (r170_helmet.enabled() and not r170_helmet.finalized)
func _r195_action(frame:int,reason:String):
 r195_last_action_frame=frame;r195_reason=reason
func _r195_receipt(v)->Dictionary:
 var live:bool=Scope.active_view(v) and model_id==v.sim.get_instance_id()
 return {"schema":"vc-r195-native-source-stage-cadence/1","same_current_model":live,"last_native_candidate_scan_tick":r195_last_scan_tick if live else -1,"last_native_eligible_actor_count":r195_last_eligible_count if live else 0,"pending_exact_source":_r195_pending() if live else false,"actual_distinct_process_frame_action":r195_last_action_frame if live else -1,"last_stage_reason":r195_reason if live else "unmounted","decoded_exact_source_texture_objects":{"leather":r133_leather.textures.size(),"mail":r140_chainmail.textures.size(),"woven":r145_woven.textures.size(),"helmet":r170_helmet.textures.size()} if live else {},"actual_gpu_completion_verified":false}''')
s=rep(s,'model_id=0;next_tick=0;error=""','model_id=0;next_tick=0;error=""\n r195_progress_live=false;r195_last_action_frame=-1;r195_last_scan_tick=-1;r195_last_eligible_count=0;r195_reason="not_started"')
old=''' if not error.is_empty() or v.sim.ticks<26 or v.sim.ticks<next_tick:return
 next_tick=v.sim.ticks+13'''
new=''' if not error.is_empty() or v.sim.ticks<26:return
 # A real currently eligible actor can keep its staged source advancing
 # even when native simulation ticks progress slowly on software/mobile.
 # No timer, forced redraw or inferred GPU completion.
 var frame:int=Engine.get_process_frames()
 if frame==r195_last_action_frame:return
 if not r195_progress_live and v.sim.ticks<next_tick:return
 r195_last_scan_tick=v.sim.ticks'''
s=rep(s,old,new)
old=''' if chosen.is_empty():return
 if detail==null:_load();return
 if r133_leather.enabled() and not r133_leather.finalized:
  detail=r133_leather.step(detail,raw_material,held_material)
  if not r133_leather.finalized:return
 if r140_chainmail.enabled() and not r140_chainmail.finalized:
  detail=r140_chainmail.step(detail,r133_leather)
  if not r140_chainmail.finalized:return
 if r145_woven.enabled() and not r145_woven.finalized:
  detail=r145_woven.step(detail,r133_leather,r140_chainmail)
  if not r145_woven.finalized:return
 if r170_helmet.enabled() and not r170_helmet.finalized:
  detail=r170_helmet.step(detail,r145_woven,r133_leather,r140_chainmail)
  if not r170_helmet.finalized:return
 for r:Dictionary in chosen:
  if not bound.has(r.id):_install(r);return'''
new=''' r195_last_eligible_count=chosen.size()
 if chosen.is_empty():
  r195_progress_live=false;next_tick=v.sim.ticks+13;r195_reason="waiting_actual_visible_actor"
  return
 r195_progress_live=true
 if detail==null:
  _r195_action(frame,"exact_authored_body_source");_load();return
 if r133_leather.enabled() and not r133_leather.finalized:
  _r195_action(frame,"exact_leather_stage")
  detail=r133_leather.step(detail,raw_material,held_material)
  return
 if r140_chainmail.enabled() and not r140_chainmail.finalized:
  _r195_action(frame,"exact_chainmail_stage")
  detail=r140_chainmail.step(detail,r133_leather)
  return
 if r145_woven.enabled() and not r145_woven.finalized:
  _r195_action(frame,"exact_woven_stage")
  detail=r145_woven.step(detail,r133_leather,r140_chainmail)
  return
 if r170_helmet.enabled() and not r170_helmet.finalized:
  _r195_action(frame,"exact_helmet_stage")
  detail=r170_helmet.step(detail,r145_woven,r133_leather,r140_chainmail)
  return
 # After each completed material chain, attach at most one exact current
 # actor on a fresh process frame. No primitive substitute or partial body.
 for r:Dictionary in chosen:
  if not bound.has(r.id):
   _r195_action(frame,"actual_current_actor_mount")
   if not _install(r) and error.is_empty():
    # An eligibility race must not reattempt every frame.
    r195_progress_live=false;next_tick=v.sim.ticks+13;r195_reason="current_mount_held"
   return
 r195_progress_live=false;next_tick=v.sim.ticks+13;r195_reason="current_actor_scan_settled"'''
s=rep(s,old,new)
s=rep(s,'"native_helmet_semantic_source":r170_helmet.receipt(detail,rows.size())}','"native_helmet_semantic_source":r170_helmet.receipt(detail,rows.size()),"r195_native_stage_cadence":_r195_receipt(v)}')
out=O/f.name;out.write_text(s)
d=json.loads(Path('../../vc-r188-native-mature-opening-browser-proof/receipt.json').read_text())
evidence={}
for name in ['opening_capture_pre','opening_capture_post','last_atomic_witness']:
 q=d[name];q=q.get('q',q);t=q['title'];a=t['native_armored_spear_private'];n=q['readback']['native']
 evidence[name]={'actual_readback_native_tick':n['tick'],'actual_title_art_tick':t['actual_art_tick'],'actual_current_rows':len(a['current_rows']),'all_armor_errors':{k:v.get('error') for k,v in a.items() if isinstance(v,dict)},'actual_prepared':{k:v.get('prepared_exact_mesh') for k,v in a.items() if isinstance(v,dict)},'actual_current_bound':{k:v.get('actual_current_bound') for k,v in a.items() if isinstance(v,dict)}}
r={'schema':'vc-r195-source-only-native-stage-cadence/1','base':str(P.resolve()),'source_before_sha256':sha(f),'source_after_sha256':sha(out),'actual_prior_r188_receipt_sha256':sha(Path('../../vc-r188-native-mature-opening-browser-proof/receipt.json')),'actual_prior_observations':evidence,'source_diagnosis':'Original next_tick=sim.ticks+13 set before each exact staged action: first authored body, then three original leather maps+build, three chainmail maps+build, three woven maps+build, four helmet maps+build, then first mount. Original code can perform build and next helper first map same invocation; still first mount naturally well beyond actual tick149. R188 actual tick133/149 native, exact leather/mail mesh prepared, woven/helmet not yet prepared, all source errors empty; active current actor rows zero. This is concrete pacing defect, no proof whether current actor remains eligible after t149 and no GPU/real phone performance claim.','new_policy':'Same native tick minimum26, current active model/fog/onscreen/current exact Warden-owned actor/rig/skin checks on every live stage, one staged source action or actor install per actual Engine process frame, no forced draw/timer/fake native tick or direct model changes. After no current candidate or all mounts settled, ordinary 13-native-tick rescan retained. Each source helper own exact texture/frame/cache gate retained; no fallback relaxation. R193 may share exact R145 source cache and its existing last_frame gate; no duplicate upload on same frame.','actual_runtime':False,'actual_raster':False,'actual_browser':False,'actual_query_tested':False,'overlay_files':{f.name:sha(out)}}
Path('receipt.json').write_text(json.dumps(r,indent=2)+'\n')
print(sha(Path('receipt.json')),sha(out))
