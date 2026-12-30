from pathlib import Path
import hashlib,json,difflib,subprocess
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r294-integrated-private-source';P=B/'project'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
k='frontier_r121_native_match_router.gd';orig=P/k
assert sha(B/'actual-import-receipt.json')=='97874b234a436e5bd4def83e13eadc613378664ec658cd13fe32acae89bf673f'
assert sha(B/'source-receipt.json')=='4dcf075e67f47e901a9f8f67d866d0e2c9bcbe690121301ddf0e13dd719c1d57'
assert sha(orig)=='b854d2a7d40a3efe47b0b71ddf90c57e04e50e444839a07a1e669f6daea47b83'
w=W/'vc-r297-six-native-dispatch-browser-proof/receipt.json';assert sha(w)=='def69645a246305d637127a44bec9f58b9cdbe6b99efbc842a32cacd3f949d6c'
r=json.loads(w.read_text());x=r['last_observation'];d=r['touches']['stable_actor_select']['actual_native_dispatch_pair']
assert len(d)==2 and d[0]['pressed'] and not d[1]['pressed'] and d[1]['before']['picked']==[] and d[1]['after']['picked']==[8] and d[1]['after']['tick']==106
assert x['n']['tick']==x['r']['tick']==128 and x['n']['picked']==[8] and x['r']['own_selected']==[]
assert d[1]['model']==x['n']['actual_model_instance']==x['r']['model_instance'] and d[1]['route_epoch']==x['n']['route_epoch']==x['r']['epoch']
t=orig.read_text();assert t.count('func _r209_current_selected(v)->Array:')==1
assert t.count('var a:Dictionary=model._actor(v.seat,id,true)')==1
t=t.replace('func _r209_current_selected(v)->Array:','''# Historical duel observer is worker-only. Private six observes the same
# genuine current owned selection for workers AND troops; no selection,
# order, input, visibility, command or model state is modified.
func _r209_current_selected(v,workers_only:bool=true)->Array:''')
t=t.replace('var a:Dictionary=model._actor(v.seat,id,true)','var a:Dictionary=model._actor(v.seat,id,workers_only)')
needle='"actual_route_release":v.r272_route_release.duplicate(true),"own_selected":_r209_current_selected(v)'
assert t.count(needle)==1;t=t.replace(needle,'"actual_route_release":v.r272_route_release.duplicate(true),"own_selected":_r209_current_selected(v,false),"actual_own_selected_observer_scope":"current_visible_owned_any_actor"')
assert t.count('"_r209_current_selected(v)"')==0 and t.count('"own_selected":_r209_current_selected(v),')==1 and t.count('"own_selected":_r209_current_selected(v,false)')==1
p=D/k;p.write_text(t);q=D/(k+'.patch');q.write_text(''.join(difflib.unified_diff(orig.read_text().splitlines(keepends=True),t.splitlines(keepends=True),fromfile='a/'+k,tofile='b/'+k)))
assert subprocess.check_output(['patch','--silent','--fuzz=0','-o','-','-i',str(q),str(orig)])==p.read_bytes()
assert subprocess.check_output(['patch','--silent','--fuzz=0','-R','-o','-','-i',str(q),str(p)])==orig.read_bytes()
m=P/'frontier_team_match.gd';base=P/'frontier_team_view.gd';v=P/'frontier_r46_parallel_fronts_view.gd'
assert 'or (worker_only and a.kind!="worker")' in m.read_text() and 'if event.device==InputEvent.DEVICE_ID_EMULATION:return' in base.read_text()
dump(D/'source-receipt.json',{'schema':'vc-r298-private-six-current-own-selection-readback-source-only/1','base_actual_r294_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_actual_r294_source_receipt_sha256':sha(B/'source-receipt.json'),'actual_prior_r297_receipt_sha256':sha(w),'actual_same_model_route_epoch':x['r']['epoch'],'actual_tick106_native_press_release':{'direct_actor_id':d[1]['native_direct_own_id'],'kind':d[1]['native_direct_own_actor']['kind'],'native_before_picked':[],'native_after_picked':[8]},'actual_tick128_native_six_picked':x['n']['picked'],'actual_tick128_router_own_selected':x['r']['own_selected'],'actual_native_selection_persisted':True,'proven_root_cause':'Router _r209_current_selected() calls native _actor(seat,id,true); true filters non-worker actor, so actual spear selection [8] is omitted. Matched native readback proves selection at tick128. This is not evidence of native selection loss.','source_change':{'path':k,'before':sha(orig),'after':sha(p),'patch_sha256':sha(q),'exact_forward_inverse':True},'base_untouched_input_and_model_pins':{'frontier_team_view.gd':sha(base),'frontier_team_match.gd':sha(m),'frontier_r46_parallel_fronts_view.gd':sha(v)},'only_private_six_router_call_uses_workers_only_false':True,'legacy_duel_worker_observer_unchanged':True,'native_authority_input_changed':False,'actual_actor_movement_verified':False,'actual_import':False,'actual_runtime':False,'actual_raster':False,'actual_export':False,'public':False,'new_assets':0,'new_uid':False,'new_imports':0})
print(sha(D/'source-receipt.json'),sha(p),sha(q))
