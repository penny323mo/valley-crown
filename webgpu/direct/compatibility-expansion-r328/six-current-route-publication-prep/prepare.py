from pathlib import Path
import hashlib,json,difflib,subprocess
D=Path('vc-r328-six-current-route-publication-prep'); A=Path('vc-r326-integrated-private-source/project'); C=Path('vc-r326-semantic-uid-closure/actual-semantic-import-receipt.json'); R=Path('vc-r327-six-eligible-worker-paid-house-browser-proof/receipt.json');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(C)=='412831a9cfab323217a49388f539e42f30a202dc509cce4551784fbbfe2da7bb'
closure=json.loads(C.read_text()); assert closure['actual_uid_path_to_id_map_exact'] and closure['actual_import_exit']==0
s=json.loads((C.parent/'actual-source-files.json').read_text())
rbytes=R.read_bytes(); rs=hashlib.sha256(rbytes).hexdigest(); r=json.loads(rbytes); obs=r['last_observation']
assert r['blocked_phase']=='actual_current_six_base_after_terrain_hold' and obs['routeAge']>1500 and obs['sixAge']<1500 and obs['draw']['age']<1500 and obs['r']['model_instance']==obs['n']['actual_model_instance'] and obs['r']['epoch']==obs['n']['route_epoch']
P=A/'frontier_r121_native_match_router.gd'; old=P.read_text();assert sha(P)==s[P.name]
mark='func _r209_readonly():\n\tif not OS.has_feature("web"):return\n\tvar v:Node=get_tree().current_scene\n'
block='''# R328: a real currently running six frame may request the same native
# route observation before the optional art stages. The original timer
# remains the pause/title/transition reporter. Both use one six throttle;
# no republishing cached route timestamps or synthetic input/clock.
const R328_SIX_ROUTE_INTERVAL_MS:=350
var r328_route_last_ms:int=-1000
var r328_route_last_model:int=0
var r328_route_last_epoch:int=-1

func r328_publish_current_six(v:Node):
	if not r272_private_six_requested() or pending or current_count!=6 or not _exact_view(v,R272_BALANCED_WEB_ROW) or v.sim==null or v.staff_overview:return
	var now:int=Time.get_ticks_msec()
	if r328_route_last_model==v.sim.get_instance_id() and r328_route_last_epoch==r122_route_epoch and now-r328_route_last_ms<R328_SIX_ROUTE_INTERVAL_MS:return
	_r209_readonly(true)

func _r209_readonly(from_six_frame:bool=false):
	if not OS.has_feature("web"):return
	var v:Node=get_tree().current_scene
	var six_candidate:bool=not pending and current_count==6 and r272_private_six_requested() and _exact_view(v,R272_BALANCED_WEB_ROW) and v.sim!=null and not v.staff_overview
	var six_live:bool=six_candidate and _actual_match(v,_mode_row(6))
	if from_six_frame and not six_live:return
	if six_live:
		var now:int=Time.get_ticks_msec()
		var model_id:int=v.sim.get_instance_id()
		if r328_route_last_model==model_id and r328_route_last_epoch==r122_route_epoch and now-r328_route_last_ms<R328_SIX_ROUTE_INTERVAL_MS:return
		r328_route_last_model=model_id;r328_route_last_epoch=r122_route_epoch;r328_route_last_ms=now
'''
assert old.count(mark)==1;new=old.replace(mark,block)
mark='elif not pending and current_count==6 and r272_private_six_requested() and _actual_match(v,_mode_row(6)) and not v.staff_overview:'
assert new.count(mark)==1;new=new.replace(mark,'elif six_live:')
mark='and model.winner<0 and v.is_processing() and not v.get_viewport().gui_disable_input'
assert new.count(mark)==1;new=new.replace(mark,'and model.winner<0 and v.is_processing() and v.is_processing_unhandled_input() and not v.get_viewport().gui_disable_input')
mark='\tJavaScriptBridge.eval("window.ValleyCrownR222NativeRoute=Object.assign("+JSON.stringify(result)+",{published_browser_ms:performance.now()})",true)'
assert new.count(mark)==1
new=new.replace(mark,'''\tif six_live:
		result["r328_current_route_observation"]={"actual_exact_six_frame_callback":from_six_frame,"actual_native_sample_started_ms":result.native_observed_ms,"actual_native_sample_finished_ms":Time.get_ticks_msec(),"native_publication_minimum_interval_ms":R328_SIX_ROUTE_INTERVAL_MS,"actual_no_cached_timestamp_refresh":true}
'''+mark)
Q=A/'frontier_r46_parallel_fronts_view.gd'; oldq=Q.read_text();assert sha(Q)==s[Q.name]
mark='''func _process(delta:float):
	super._process(delta)
	r293_woodland.refresh(self)
	r316_worker.tick(self)
	if not _r289_current_aim_ready():'''
repl='''func _process(delta:float):
	super._process(delta)
	# Publish current native route/aim immediately after inherited native
	# simulation and refresh, before the two optional per-frame art stages.
	if _r289_current_aim_ready():
		var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
		if is_instance_valid(router):router.r328_publish_current_six(self)
	_r328_publish_current_aim()
	r293_woodland.refresh(self)
	r316_worker.tick(self)

func _r328_publish_current_aim():
	if not _r289_current_aim_ready():'''
assert oldq.count(mark)==1; newq=oldq.replace(mark,repl)
changes={}
for p,a,b in [(P,old,new),(Q,oldq,newq)]:
 out=D/p.name;out.write_text(b)
 for tag,x,y,pre,post in [('forward',a,b,p,out),('inverse',b,a,out,p)]:
  q=D/(p.name+'.'+tag+'.patch');q.write_text(''.join(difflib.unified_diff(x.splitlines(keepends=True),y.splitlines(keepends=True),fromfile='a/rebuild/'+p.name,tofile='b/rebuild/'+p.name)))
  assert subprocess.check_output(['patch','--silent','-o','-','-i',str(q),str(pre)])==post.read_bytes()
 changes[p.name]={'before':sha(p),'after':sha(out),'forward_sha256':sha(D/(p.name+'.forward.patch')),'inverse_sha256':sha(D/(p.name+'.inverse.patch'))}
receipt={'schema':'vc-r328-six-current-native-route-publication-source-only/1','actual_r326_semantic_import_receipt_sha256':sha(C),'actual_r327_receipt_sha256':rs,'r327_actual_route_age_ms':obs['routeAge'],'r327_actual_six_age_ms':obs['sixAge'],'r327_actual_draw_age_ms':obs['draw']['age'],'r327_route_tick':obs['r']['tick'],'r327_native_tick':obs['n']['tick'],'r327_actual_model_identity_matches':True,'r327_actual_user_gameplay_failure_established':False,'changed_source':changes,'exact_forward_inverse':True,'scope':'Exact private admitted Web R218 only, current scene and actual model/route gate checked. Native route observer published from actual current process after inherited simulation/refresh but before optional woodland/worker stage, same existing route schema and actual identity/selected/fog fields, one shared 350ms minimum interval with original timer, no cached timestamp refresh; track actual sample start/end. Compact native aim moved ahead of these same two art stages, no additional loop or input authority change, stages still run once. Original router timer retains pause/title/transition and 2/4. Existing keep tick in inherited refresh remains, no claim to eliminate all frame stalls or guarantee freshness. Existing witness thresholds unchanged.','actual_parser':False,'actual_import':False,'actual_runtime':False,'actual_export':False,'actual_public':False}
(D/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print('R328_SOURCE',sha(D/'receipt.json'),changes)
