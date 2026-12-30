#!/usr/bin/env python3
"""Source-only corrected dormant Phase4 precommit guard on exact R329."""
from pathlib import Path
import hashlib,json,difflib
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r329-integrated-private-source';P=B/'project'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 need(sha(p)==h,'pin '+str(p));return json.loads(p.read_text())
def dump(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
b=load(B/'source-receipt.json','6eecfb62cba0acbdc3b2964d72d3486f158af7a131ecd981dcbe10c4c7744bb8')
a=load(B/'actual-import-receipt.json','37d0eda661528b52407f02f1f501d13d9b1248d482e4c6c463f20ed2b9313b00')
need(a['source_receipt_sha256']==sha(B/'source-receipt.json') and a['actual_import_exit']==0 and a['changed_imports']=={} and b['actual_materialization'],'exact actual R329')
src=load(B/'actual-source-files.json',a['source_files_sha256'])
prior=W/'vc-r321-r218-save-dormant-codecs-prep'
dorm=load(prior/'source-receipt.json','907e214e6e0b1b4638933e72ecd1c145e533e831aef17c7814f1b142baf6546f')
prev_source=load(W/'vc-r321-integrated-private-source'/'actual-source-files.json',dorm['base_source_files_sha256'])
changed={k:{'old':prev_source.get(k),'new':src.get(k)} for k in sorted(set(prev_source)|set(src)) if prev_source.get(k)!=src.get(k)}
need(set(changed)=={'frontier_r121_native_match_router.gd','frontier_r142_six_detailed_keep.gd','frontier_r158_native_title_modes.gd','frontier_r301_six_field_skin.gd','frontier_r316_six_worker_wool.gd','frontier_r46_parallel_fronts_view.gd'},'exact reviewed R321 R329 source delta')
need(all(k in src and sha(P/k)==src[k] for k in changed),'exact current presentation source bytes')
critical={k:src[k] for k in dorm['critical_actual_source_pins']}
need(all(sha(P/k)==h for k,h in critical.items()),'all current exact critical bytes')
need(set(k for k,h in critical.items() if h!=dorm['critical_actual_source_pins'][k])==set(changed)-{'frontier_r142_six_detailed_keep.gd'},'only known critical presentation changes')
target='frontier_r218_full_session_stage.gd'
oldrow=dorm['new_source'][target];f=W/oldrow['source'];old=f.read_text()
need(sha(f)==oldrow['sha256']=='c797632f47e23d9e8d83203e6dd2a0b3dd13deec12a0c8777a8d828c8fda049f','exact prior dormant phase4')
model=(P/'frontier_team_match.gd').read_text();view=(P/'frontier_team_view.gd').read_text()
need('func _deployment_routes()->Dictionary:' in model and 'deployment_reachable.clear()' in model and 'deployment_reachable[next]=true' in model,'actual model ordered deployment cache')
need('sim.watchtower_fired.connect(on_tower_fired)' in view and 'func on_tower_fired(owner:int,site:int,target_id:int,amount:float):' in view,'actual view signal')
need('"expected_phase2_text":nested.phase2' in old and '"expected_ai_view_records_text":nested.ai_view_records' in old and 'expected_deployment_cache' not in old,'actual missing precommit cache pin')
new=old.replace('"expected_phase2_text":nested.phase2,"expected_ai_view_records_text":nested.ai_view_records,','"expected_phase2_text":nested.phase2,"expected_ai_view_records_text":nested.ai_view_records,"expected_deployment_cache":_cache_body(cache_again).duplicate(true),',1)
# No external callers can access this future guard until actual integration;
# never trust it as the only gate to an unvalidated external save.
before='''	var vp:Viewport=v.get_viewport()
'''
after='''	# R335: a distinct viewport alone does not prove a distinct native
	# model/controller. Require actual old authority still separately owned.
	if is_same(old_view.get("sim"),v.sim) or is_same(old_view.get("bots"),v.bots):return _fail("staged_old_native_authority_alias")
	# Capture full exact deployment cache from the *original validated
	# session*, not only Phase2's dirty flag. The renderer/native setup may
	# have touched the cache during staging; never certify a changed cache.
	var expected_cache:Variant=stage.get("expected_deployment_cache")
	if not _keys(expected_cache,["dirty","indices","sha256"]) or not expected_cache.dirty is bool or not _hex(expected_cache.indices,FOG_SIZE*8) or not expected_cache.sha256 is String or expected_cache.indices.sha256_text()!=expected_cache.sha256:return _fail("staged_original_cache_pin")
	var current_cache:Dictionary=_cache_capture(v.sim)
	if not current_cache.ok or _cache_body(current_cache)!=expected_cache:return _fail("staged_cache_changed_before_reencode")
	# The isolated renderer must own the new native tower signal exactly
	# once; the existing detached bot must remain its sole satellite
	# delivery listener. Wrong/duplicate/stale scene callbacks are a HOLD.
	var tower_callbacks:Array=v.sim.watchtower_fired.get_connections()
	var satellite_callbacks:Array=v.sim.satellite_delivered.get_connections()
	if tower_callbacks.size()!=1 or satellite_callbacks.size()!=1:return _fail("staged_native_signal_count")
	var tower:Callable=tower_callbacks[0].get("callable",Callable())
	var satellite:Callable=satellite_callbacks[0].get("callable",Callable())
	if not tower.is_valid() or tower.get_object()!=v or tower.get_method()!=&"on_tower_fired" or not tower.get_bound_arguments().is_empty():return _fail("staged_native_tower_callback")
	if not satellite.is_valid() or satellite.get_object()!=v.bots or satellite.get_method()!=&"_observe_satellite_delivery" or not satellite.get_bound_arguments().is_empty():return _fail("staged_native_satellite_callback")
	var vp:Viewport=v.get_viewport()
'''
need(new.count(before)==1,'single exact insert')
new=new.replace(before,after,1)
before='''	if is_instance_valid(v.web_readback_timer) and not v.web_readback_timer.is_stopped():return _fail("staged_web_observer_not_held")
'''
after=before+'''	# R321-R329 placement ink is a derived, model-instance-scoped preview.
	# A fresh staged paused view must not leak an old touch/candidate.
	if not v.r316_attempt_kind.is_empty() or not v.r316_cache_key.is_empty() or not v.r316_cached_preview.is_empty() or (is_instance_valid(v.r316_ink) and v.r316_ink.is_visible_in_tree()):return _fail("staged_transient_placement_not_clear")
'''
need(new.count(before)==1,'actual readback guard')
new=new.replace(before,after,1)
before='''	if not model.ok or model.text!=stage.expected_phase2_text:return _fail("staged_native_model_reencode")
'''
after=before+'''	var after_cache:Dictionary=_cache_capture(v.sim)
	if not after_cache.ok or _cache_body(after_cache)!=expected_cache:return _fail("staged_cache_changed_after_reencode")
'''
need(new.count(before)==1,'actual native model reencode gate')
new=new.replace(before,after,1)
new=new.replace('"native_model_ai_view_reencode_verified":true,"clock_and_input_held":true','"native_model_ai_view_reencode_verified":true,"actual_original_deployment_cache_reencode_verified":true,"actual_native_exact_signal_owners_verified":true,"clock_and_input_held":true',1)
need(new.count('expected_deployment_cache')==2 and new.count('func stage_session(')==1 and new.count('func verify_isolated_staged_view(')==1,'exact dormant guard closure')
out=D/target;out.write_text(new)
(D/'stage-precommit-guard.patch').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+target,tofile='b/'+target)))
rows={k:v.copy() for k,v in dorm['new_source'].items()};rows[target]={'sha256':sha(out),'bytes':out.stat().st_size,'source':str(out.relative_to(W)),'prior_source_sha256':oldrow['sha256']}
need(all(k not in src and k+'.uid' not in src and not (P/k).exists() for k in rows),'four candidate scripts remain dormant/unmounted')
receipt={'schema':'vc-r335-r218-save-stage-precommit-source-only/1','source_only':True,'candidate_not_integrated':True,'candidate_uid_not_created':True,'actual_import':False,'actual_runtime':False,'durable_save_qualified':False,'actual_restore_view':False,'actual_base_source_receipt_sha256':sha(B/'source-receipt.json'),'actual_base_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'actual_base_source_files_sha256':a['source_files_sha256'],'actual_base_import_files_sha256':a['import_files_sha256'],'actual_base_full_files_sha256':a['full_files_sha256'],'prior_dormant_receipt_sha256':sha(prior/'source-receipt.json'),'reviewed_actual_r321_to_r329_changes':changed,'reviewed_current_pin_chain':critical,'candidate_new_source_path':target,'candidate_new_source_sha256':sha(out),'prior_candidate_source_sha256':oldrow['sha256'],'candidate_four_dormant_sources':rows,'patch_sha256':sha(D/'stage-precommit-guard.patch'),'recipe_sha256':sha(Path(__file__)),'wire_format_and_version_unchanged':True,'actual_source_issue':'Original phase4 verified exact deployment cache during detached stage, but returned only phase2 text and phase3 AI/view records; phase2 captures deployment_dirty but not ordered deployment_reachable. Future isolated view verifier could approve a changed cached ordered cell set with same dirty bool/model records. Also checked separate viewport but not separate old model/bot identities or exact delivery/tower signal listener closure. These are safety precommit gaps, no actual mount yet.','fix':'Carry immutable duplicated expected cache tuple from already validated detached save; exact before/after isolated model reencode, check old model/controller not same objects, exact one actual staged native tower listener and one actual native bot satellite listener, no bound args. R329 transient preview state required clear, not serialized. Existing isolated view must still be paused with input/readback held and no save button. No external/cached user bytes, no UI/slot/route mount or swap. No claim working full save.','r329_presentation_review':'R328 route/aim publication tracks current model instance/epoch/times and uses unchanged fresh tick0 gate; do not serialize. R329 title atlas, keep/worker appearance, HUD glyph are derived presentation only. No new model/AI/fog decisions or serializable state. All authority pins verified exact; future genuine R330 growth changes require separate rebase.','qualification_next':'Future use 4 dormant source files only after independent safe clone and current disk recovery. Actual parser + four UID import, native 120 tick+39 detached canonical and distinct fresh process still pending after mandatory bwrap HOLD; no repeat. Then future actual isolated renderer mount proof with new guard, and separate authorized route commit and durable slot. Current ~204MiB workspace not enough for robust all-independent 600MiB threshold; do not execute. Existing old legacy saves remain fenced.','untouched':'All live R329 source bytes, no UI/route/persistence activation, all legacy V9 and R135 growth and R218 terrain files untouched. No source imports, engine or remote.'}
dump(D/'source-receipt.json',receipt);print(sha(D/'source-receipt.json'),sha(out),receipt['patch_sha256'])
