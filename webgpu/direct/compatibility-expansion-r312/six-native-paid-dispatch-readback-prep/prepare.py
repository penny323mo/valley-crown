from pathlib import Path
import hashlib,json,difflib,subprocess
W=Path('.'); D=W/'vc-r312-six-native-paid-dispatch-readback-prep'; A=W/'vc-r308-integrated-private-source'; P=A/'project'/'frontier_r46_parallel_fronts_view.gd'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(A/'actual-import-receipt.json')=='60b13b6bc0815a9a72f1819e944b3f71a26425b1e5c74c9da006f36a4d9dc6f0'
assert sha(P)=='71355969a565f5e02d4b811f493f4c60593e6984354feccfc71b7921798dca96'
old=P.read_text(); marker='func _r291_native_touch_state(ids:Array)->Dictionary:'
block='''# R312: read-only current own paid construction and production state,
# in the existing scoped native event-time observer. The native payment
# contract is a genuine appended owned site after _pay succeeds, not a
# bank-delta inference. Never expose the total (all-player) site count.
const R312_SITE_DETAIL_LIMIT:=4
func _r312_current_own_site(id:int)->Dictionary:
	if id<0 or id>=sim.sites.size():return {}
	var s:Dictionary=sim.sites[id]
	if s.owner!=seat or s.get("hp",1.)<=0. or not visible_now(s.pos) or not sim._visible(seat,s.pos):return {}
	var footprint:Array[Vector2i]=sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))
	if footprint.is_empty() or footprint.size()>128 or not footprint.all(func(c):return visible_now(c) and sim._visible(seat,c)):return {}
	var cells:Array=[]
	for c:Vector2i in footprint:cells.append([c.x,c.y])
	var spec:Dictionary=sim._building_spec(s.kind)
	var queue:Array=[]
	for q:Dictionary in s.queue:
		queue.append({"kind":q.kind,"remaining":q.left})
	var builder_id:int=int(s.get("builder",-1))
	var builder:Dictionary=_r291_owned_actor_row(builder_id) if builder_id>=0 else {}
	var assigned:bool=not builder.is_empty() and sim.people[builder_id].mode=="build" and sim.people[builder_id].job==id
	if not assigned:builder={}
	var rally_cell:Array=[]
	if s.has("rally") and visible_now(s.rally) and sim._visible(seat,s.rally):rally_cell=[s.rally.x,s.rally.y]
	return {"id":id,"owner":seat,"kind":s.kind,"cell":[s.pos.x,s.pos.y],"footprint":cells,"footprint_count":cells.size(),"legacy_pad":s.get("legacy_pad",false),"done":s.done,"work_remaining":s.remaining,"native_work_duration_spec":spec.get("seconds",null),"native_cost_spec":spec.get("cost",[]).duplicate(),"actual_current_visible_assigned_builder":builder,"queue":queue,"queue_count":queue.size(),"rally_set":s.has("rally"),"rally_current_visible_cell":rally_cell}

func _r312_native_paid_transition(prefix:Dictionary,prior_site_count:int)->Dictionary:
	# Original native handler was called exactly once. A real construction
	# acknowledgement is the native placement feedback's paid state AND
	# one genuinely new owned visible site appended by the original model
	# after its payment, not a guessed change in resources.
	if prefix.pressed or prefix.canceled or not prefix.same_native_tick or not placement_ui_kind(prefix.before.pending) or not prefix.after.pending.is_empty() or prefix.before.placement_state not in ["armed","rejected"] or prefix.after.placement_state!="paid" or prefix.after.placement_kind!=prefix.before.pending or sim.sites.size()!=prior_site_count+1:return {}
	var actual:Dictionary=_r312_current_own_site(prior_site_count)
	if actual.is_empty() or actual.kind!=prefix.before.pending or actual.done or actual.actual_current_visible_assigned_builder.is_empty() or actual.actual_current_visible_assigned_builder.id not in prefix.before.picked or actual.work_remaining!=actual.native_work_duration_spec:return {}
	var before_bank:Array=prefix.before.bank
	var after_bank:Array=prefix.after.bank
	var delta:Array=[]
	if before_bank.size()==after_bank.size() and before_bank.size()==3:
		for i:int in 3:delta.append(int(before_bank[i])-int(after_bank[i]))
	return {"native_paid_placement_ack":true,"actual_new_owned_site_append":true,"actual_placement_feedback_paid":true,"native_site":actual,"requested_current_visible_cell":prefix.native_current_visible_ground_cell,"requested_cell_equals_actual_site":prefix.native_current_visible_ground_cell==actual.cell,"observed_bank_before":before_bank,"observed_bank_after":after_bank,"observed_bank_delta":delta,"observed_bank_delta_matches_cost_spec":delta==actual.native_cost_spec,"payment_inferred_from_bank_delta":false,"actual_pay_function_traced":false,"native_payment_contract":"native _build_site appends this site only after _pay succeeds"}

'''
assert old.count(marker)==1; new=old.replace(marker,block+marker)
before='''	return {"tick":sim.ticks,"picked":actual_picked,"pending":pending,"actor_rows":rows,"requested_detail_count":requested.size(),"actor_detail_limit":R291_ACTOR_DETAIL_LIMIT,"touch_count":touch.positions.size(),"captured_worker_id":int(preview_worker_tap.get("worker",-1))}'''
after='''	var site_ids:Array=[]
	if selected_facility>=0:site_ids.append(selected_facility)
	for id:int in requested:
		var a:Dictionary=sim._actor(seat,id,true)
		if not a.is_empty() and a.mode=="build" and a.job not in site_ids:site_ids.append(a.job)
	var site_rows:Array=[]
	var visible_selected_facility:int=-1
	for id:int in site_ids:
		if site_rows.size()>=R312_SITE_DETAIL_LIMIT:break
		var site:Dictionary=_r312_current_own_site(id)
		if not site.is_empty():
			site_rows.append(site)
			if id==selected_facility:visible_selected_facility=id
	return {"tick":sim.ticks,"picked":actual_picked,"pending":pending,"actor_rows":rows,"requested_detail_count":requested.size(),"actor_detail_limit":R291_ACTOR_DETAIL_LIMIT,"touch_count":touch.positions.size(),"captured_worker_id":int(preview_worker_tap.get("worker",-1)),"bank":sim.bank(seat),"placement_state":placement_ui_feedback.get("state",""),"placement_kind":placement_ui_feedback.get("kind",""),"selected_facility":visible_selected_facility,"current_visible_own_sites":site_rows,"site_detail_limit":R312_SITE_DETAIL_LIMIT}'''
assert new.count(before)==1;new=new.replace(before,after)
before='\tvar before:Dictionary=_r291_native_touch_state(related)'
after='\tvar prior_site_count:int=sim.sites.size() # Private count, never sent.\n'+before
assert new.count(before)==1;new=new.replace(before,after)
before='\tprefix["same_native_tick"]=prefix.before.tick==prefix.after.tick\n'
after=before+'\tprefix["r312_native_paid_transition"]=_r312_native_paid_transition(prefix,prior_site_count)\n'
assert new.count(before)==1;new=new.replace(before,after)
out=D/P.name;out.write_text(new)
for tag,a,b,pre,post in [('forward',old,new,P,out),('inverse',new,old,out,P)]:
 q=D/f'r312-{tag}.patch';q.write_text(''.join(difflib.unified_diff(a.splitlines(keepends=True),b.splitlines(keepends=True),fromfile='a/rebuild/'+P.name,tofile='b/rebuild/'+P.name)))
 assert subprocess.check_output(['patch','--silent','-o','-','-i',str(q),str(pre)])==post.read_bytes()
pins={x:sha(A/'project'/x) for x in ['frontier_team_match.gd','frontier_compact_storehouse_match.gd','frontier_compact_satellite_match.gd','frontier_v9_pocket_console_restore_base.gd','frontier_r301_six_native_hud.gd']}
r={'schema':'vc-r312-native-six-paid-dispatch-observation-source-only/1','actual_r308_import_receipt_sha256':sha(A/'actual-import-receipt.json'),'path':'rebuild/'+P.name,'before_sha256':sha(P),'after_sha256':sha(out),'forward_sha256':sha(D/'r312-forward.patch'),'inverse_sha256':sha(D/'r312-inverse.patch'),'exact_forward_inverse':True,'unchanged_native_authority_sources':pins,'scope':'Existing exact private Web six R291 real native touch observer only. Before/after original own bank, pending/placement feedback, selected facility or associated visible owned builder sites, actual full visible footprint, native work state/spec, active worker, actual queue/rally current-visible state. Actual authoritative placement acknowledgement only after genuine noncanceled release, same tick, actual paid feedback, exactly one append and assigned matching owned worker, pending clears. Bank delta diagnostic only; no actual pay-function tracing claim. Global all-player site count kept private. GUI train button not intercepted or claimed; selected real queue merely observed on later actual map touch. Original input, commands, cost, site, route, model, hidden embargo, 2/4 untouched.','new_assets':0,'new_source_sidecars':0,'actual_parser':False,'actual_import':False,'actual_runtime':False,'actual_export':False,'actual_public':False}
(D/'receipt.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print('R312_SOURCE',sha(D/'receipt.json'),sha(out))
