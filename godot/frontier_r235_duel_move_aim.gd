extends RefCounted
## Passive current native visible ground aim. No action or path search invoked.
## Conservative blank target only; ordinary native input/point/order_move
## retain all authority and may reject if live conditions change.
const Scope=preload("res://frontier_r62_duel_art_scope.gd")
const Layout=preload("res://frontier_map_layout.gd")
const FieldArt=preload("res://frontier_satellite_field_art.gd")
const AGE_MS:=1500
const VERSION="vc-r247-duel-current-selection-loaded-move-aim/1"
var sequence:int=0
var model:String=""
var latest:Dictionary={}
var internal_camera:Array=[]
var events:Array[Dictionary]=[]
var down_by_index:Dictionary={}
var selection_down_by_index:Dictionary={}
var first_candidate_actor:int=-1
var first_candidate_retired_ms:int=-9999999
var active_move:Dictionary={}
var observed_model_ref:WeakRef

func reset():
	var old=observed_model_ref.get_ref() if observed_model_ref!=null else null
	if is_instance_valid(old) and old.resource_deposited.is_connected(_observed_deposit):old.resource_deposited.disconnect(_observed_deposit)
	if is_instance_valid(old) and old.has_signal("r243_loaded_waypoint_stopped") and old.r243_loaded_waypoint_stopped.is_connected(_observed_loaded_stop):old.r243_loaded_waypoint_stopped.disconnect(_observed_loaded_stop)
	observed_model_ref=null
	latest.clear();internal_camera.clear();events.clear();down_by_index.clear();selection_down_by_index.clear();active_move.clear();first_candidate_actor=-1;first_candidate_retired_ms=-9999999;model=""

func _bind_model(v):
	if observed_model_ref!=null and observed_model_ref.get_ref()==v.sim:return
	var old=observed_model_ref.get_ref() if observed_model_ref!=null else null
	if is_instance_valid(old) and old.resource_deposited.is_connected(_observed_deposit):old.resource_deposited.disconnect(_observed_deposit)
	if is_instance_valid(old) and old.has_signal("r243_loaded_waypoint_stopped") and old.r243_loaded_waypoint_stopped.is_connected(_observed_loaded_stop):old.r243_loaded_waypoint_stopped.disconnect(_observed_loaded_stop)
	observed_model_ref=weakref(v.sim)
	if not v.sim.resource_deposited.is_connected(_observed_deposit):v.sim.resource_deposited.connect(_observed_deposit)
	if v.sim.has_signal("r243_loaded_waypoint_stopped") and not v.sim.r243_loaded_waypoint_stopped.is_connected(_observed_loaded_stop):v.sim.r243_loaded_waypoint_stopped.connect(_observed_loaded_stop)

func _observed_loaded_stop(actor_id:int,cell:Vector2i,cargo:int,material:int,job:int,native_tick:int):
	# Actual source stop occurs before _go_home and can also represent a
	# blocked manual leg. Only exact accepted target cell qualifies arrival.
	if active_move.is_empty() or active_move.get("move_kind","")!="loaded_manual" or actor_id!=active_move.get("actor",-1):return
	var g=observed_model_ref.get_ref() if observed_model_ref!=null else null
	if not is_instance_valid(g) or str(g.get_instance_id())!=active_move.get("model_instance","") or not g._visible(0,cell):return
	if active_move.has("actual_native_waypoint_stop"):return
	var actual_cell:Array=[cell.x,cell.y]
	var matched:bool=actual_cell==active_move.get("target_cell",[])
	var preserved:bool=cargo==active_move.get("cargo",-1) and material==active_move.get("cargo_material",-1) and job==active_move.get("_private_job",-2)
	var row:Dictionary={"actor":actor_id,"cell":actual_cell,"cargo":cargo,"cargo_material":material,"native_tick":native_tick,"actual_native_waypoint_stopped_signal":true,"actual_exact_accepted_target_cell":matched,"actual_loaded_cargo_provenance_preserved":preserved,"actual_mode_transition_to_delivery_not_arrival_assumption":true}
	active_move["actual_native_waypoint_stop"]=row
	if matched and preserved:active_move["actual_target_arrival"]=row.duplicate(true)

func _observed_deposit(owner:int,worker:int,kind:int,amount:int,_crop_origin:int):
	# Existing real native deposit signal only. Never credit resources.
	if active_move.is_empty() or active_move.get("move_kind","")!="loaded_manual" or owner!=0 or worker!=active_move.get("actor",-1) or kind!=active_move.get("cargo_material",-1) or amount!=active_move.get("cargo",-1):return
	var g=observed_model_ref.get_ref() if observed_model_ref!=null else null
	if not is_instance_valid(g) or str(g.get_instance_id())!=active_move.get("model_instance",""):return
	if not active_move.has("actual_deposit_signal"):
		var a:Dictionary=g._actor(owner,worker,true)
		var pos:Variant=[a.pos.x,a.pos.y] if not a.is_empty() and g._visible(owner,a.pos) else null
		active_move["actual_deposit_signal"]={"actor":worker,"owner":owner,"kind":kind,"amount":amount,"native_tick":g.ticks,"actual_current_visible_cell":pos,"actual_native_resource_deposited_signal":true,"actual_target_arrival_inferred":false}

func _observe_progress(v):
	if active_move.is_empty() or str(v.sim.get_instance_id())!=active_move.get("model_instance",""):return
	var a:Dictionary=v.sim._actor(v.seat,active_move.get("actor",-1),true)
	if a.is_empty() or not _known(v,a.pos):return
	var cell:Array=[a.pos.x,a.pos.y]
	var current:Dictionary={"tick":v.sim.ticks,"cell":cell,"mode":a.mode,"cargo":a.cargo,"cargo_material":a.material if a.cargo>0 else -1}
	active_move["last_actual_current"]=current
	if cell!=active_move.start_cell and not active_move.has("actual_cell_changed"):active_move["actual_cell_changed"]=current.duplicate(true)
	if cell==active_move.target_cell and not active_move.has("actual_target_arrival"):
		var exact_preserved:bool=active_move.move_kind!="loaded_manual" or (a.cargo==active_move.cargo and a.material==active_move.cargo_material and a.job==active_move.get("_private_job",-1))
		active_move["actual_target_arrival"]=current.duplicate(true)
		active_move["actual_target_arrival"].merge({"actual_target_cell_observed":true,"actual_loaded_cargo_provenance_preserved":exact_preserved,"actual_mode_may_already_be_delivery":a.mode=="gather"},true)

func observe_actual_refresh(v):
	if not active_move.is_empty() and Scope.active_view(v):_observe_progress(v)

func _public_progress()->Dictionary:
	var out:Dictionary=active_move.duplicate(true)
	out.erase("_private_job")
	return out

func _scope(v)->bool:
	return Scope.active_view(v) and not v.staff_overview and not v.orientation_suspended and not v.title_active and not v.transition_pending and not v.match_paused and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and v.sim.winner<0 and v.pending.is_empty() and not v.rally_mode and v.construction_retreat_actor<0 and v.selected_facility<0 and v.selected_resource<0

func _selected(v)->Dictionary:
	if not _scope(v):return {}
	var ids:Array=v.picked_units()
	if ids.size()!=1:return {}
	var a:Dictionary=v.sim._actor(v.seat,ids[0],true)
	if a.is_empty() or not v.r84_own_worker(a.id):return {}
	return a

func _move_kind(v,a:Dictionary)->String:
	if a.is_empty() or a.mode=="build":return ""
	if a.cargo==0:return "ordinary_empty"
	# Exact R242 native model eligibility is the only loaded move authority.
	# Never call the native command itself or infer eligibility from cargo.
	if v.sim.has_method("r242_loaded_worker_eligible") and v.sim.r242_loaded_worker_eligible(v.seat,a.id):return "loaded_manual"
	return ""

func _own(v)->Dictionary:
	var a:Dictionary=_selected(v)
	return a if not _move_kind(v,a).is_empty() else {}

func _first_selection(v)->Dictionary:
	# Compact first selection observation only. The existing native direct
	# actor/structure classifier and stationary actual pose are authoritative.
	if not v.preview_first_worker_tap_active():return {}
	var candidates:Array[Dictionary]=[]
	var exclusions:Array=v._web72_exclusions()
	var now:int=Time.get_ticks_msec()
	for id:int in v.sim.players[v.seat].worker_ids:
		var a:Dictionary=v.sim._actor(v.seat,id,true)
		if a.is_empty() or _move_kind(v,a).is_empty() or not v.r84_own_worker(id):continue
		var recent:Dictionary=v.r84_pose.get(id,{})
		if recent.is_empty() or recent.tick!=v.sim.ticks or now-int(recent.sample_ms)<0 or now-int(recent.sample_ms)>AGE_MS or int(recent.sample_ms)-int(recent.since)<900:continue
		var world:Vector3=v.units[id].position+Vector3.UP*.52
		if v.camera.is_position_behind(world):continue
		var at:Vector2=v.camera.unproject_position(world)
		if recent.at.distance_to(at)>.5 or not v.get_viewport().get_visible_rect().grow(-18.).has_point(at):continue
		var over_gui:bool=false
		for b:Variant in exclusions:
			if Rect2(b[0],b[1],b[2],b[3]).grow(8.).has_point(at):over_gui=true;break
		if over_gui or not v.preview_worker_tap_clear_ground(at):continue
		var hit:Dictionary=v.r247_first_pick(at)
		if hit.actor!=id:continue
		candidates.append({"actor":id,"point":[at.x,at.y],"actual_model_tick":v.sim.ticks,"actual_render_pose_stable_ms":int(recent.sample_ms)-int(recent.since),"actual_current_visible_own_empty_handed":a.cargo==0,"actual_current_native_move_eligible":true,"actual_native_move_kind":_move_kind(v,a),"actual_current_cargo":a.cargo,"actual_native_direct_classifier":true,"actual_native_hit_kind":hit.hit_kind,"actual_current_body_projection":hit.actual_body,"actual_native_clear_structure":true})
	# Keep a single genuine current candidate identity while valid. When
	# it retires, publish no replacement during the same freshness window;
	# never make an in-flight old coordinate mean a newly selected actor.
	if first_candidate_actor>=0:
		for row:Dictionary in candidates:
			if row.actor==first_candidate_actor:return row
		first_candidate_actor=-1
		first_candidate_retired_ms=now
	if now-first_candidate_retired_ms<AGE_MS:return {}
	candidates.sort_custom(func(a:Dictionary,b:Dictionary):return a.actual_render_pose_stable_ms>b.actual_render_pose_stable_ms or (a.actual_render_pose_stable_ms==b.actual_render_pose_stable_ms and a.actor<b.actor))
	if candidates.is_empty():return {}
	first_candidate_actor=candidates[0].actor
	return candidates[0]

func _public_actor(v,a:Dictionary)->Dictionary:
	if a.is_empty():return {}
	var goal:Variant=null
	if v.visible_now(a.goal) and v.sim._visible(v.seat,a.goal):goal=[a.goal.x,a.goal.y]
	return {"id":a.id,"cell":[a.pos.x,a.pos.y],"goal":goal,"mode":a.mode,"cargo":a.cargo,"cargo_material":a.material if a.cargo>0 else -1}

func _camera(v)->Array:
	return [v.camera.global_transform,v.camera.size,v.get_viewport().get_visible_rect(),v.get_viewport().get_stretch_transform()]

func _known(v,p:Vector2i)->bool:
	return v.visible_now(p) and v.sim._visible(v.seat,p)

func _clear_scope(v,a:Dictionary,cell:Vector2i,screen:Vector2,exclusions:Array)->String:
	if a.is_empty() or cell==a.pos or cell==a.goal:return "worker_or_distinct_cell"
	if not _known(v,cell) or not v.sim._free(cell):return "not_current_visible_free"
	if v.cell_at(v.ground_on_screen(screen))!=cell:return "inverse_projection_mismatch"
	if not v.get_viewport().get_visible_rect().grow(-18.).has_point(screen):return "outside_clear_viewport"
	for b:Variant in exclusions:
		if Rect2(b[0],b[1],b[2],b[3]).grow(8.).has_point(screen):return "native_gui_exclusion"
	# Do not infer hidden occupancy in the immediate original gather halo.
	for q:Vector2i in v.sim.map.area(cell,2):
		if not _known(v,q):return "ground_halo_not_current_visible"
	# Ordinary _point_original selects nearby owned stock before moving.
	# Canopy can extend up to seven cells; conservatively reject its entire
	# currently visible wood proximity rather than run expensive ray loops.
	for pile:Dictionary in v.sim.stock:
		if pile.left<=0 or pile.owner!=v.seat or not _known(v,pile.pos):continue
		var dist:int=v.sim.map.distance(cell-pile.pos)
		if dist<3 or (pile.kind==1 and dist<=7):return "owned_stock_or_canopy_priority"
	if FieldArt.pick(v,cell)>=0:return "satellite_priority"
	for site:Dictionary in v.sim.sites:
		if not _known(v,site.pos) or site.get("hp",1.)<=0.:continue
		if not site.done and site.owner==v.seat and v.sim.map.distance(cell-site.pos)<=2:return "resume_construction_priority"
	for i:int in v.sim.outposts.size():
		var outpost:Dictionary=v.sim.outposts[i]
		if not _known(v,outpost.pos):continue
		if v.sim.map.distance(cell-outpost.pos)<=2:return "flag_priority"
		if v.flags.has(i) and screen.distance_to(v.camera.unproject_position(v.flags[i].position))<=16.:return "flag_projection_priority"
	# Actual existing native structure picker and footprint checks, sampled
	# independently of first-worker selection eligibility.
	if not v.preview_worker_tap_clear_ground(screen):return "existing_building_or_footprint_priority"
	# Conservative exclusion of every currently visible actor in prior
	# 22-pixel ordinary dispatch halo, regardless of faction/type.
	for other:Dictionary in v.sim.people.values():
		if other.hp<=0. or not _known(v,other.pos) or not v.units.has(other.id):continue
		var n:Node3D=v.units[other.id]
		if not is_instance_valid(n) or not n.visible:continue
		var world:Vector3=n.position+Vector3.UP*.52
		if not v.camera.is_position_behind(world) and v.camera.unproject_position(world).distance_to(screen)<24.:return "actor_priority"
	return ""

func _local_reachable(v,a:Dictionary)->Dictionary:
	# A bounded current-visible free-cell flood; never native _search,
	# never hidden topology, no modification of native path scratch buffers.
	var reached:Dictionary={}
	reached[a.pos]=0
	var queue:Array[Vector2i]=[a.pos]
	var cursor:int=0
	while cursor<queue.size() and cursor<400:
		var p:Vector2i=queue[cursor];cursor+=1
		var steps:int=reached[p]
		if steps>=12:continue
		for d:Vector2i in Layout.SQUARE_DIRS:
			var q:Vector2i=p+d
			if reached.has(q) or v.sim.map.distance(q-a.pos)>9 or not _known(v,q) or not v.sim._free(q):continue
			reached[q]=steps+1;queue.append(q)
	return reached

func snapshot(v)->Dictionary:
	var id:String=str(v.sim.get_instance_id()) if Scope.active_view(v) else ""
	if id!=model:reset();model=id
	if not id.is_empty():_bind_model(v);_observe_progress(v)
	sequence+=1
	var now:int=Time.get_ticks_msec()
	var row:Dictionary={"schema":VERSION,"sequence":sequence,"native_ms":now,"model_instance":id,"route_epoch":-1,"tick":v.sim.ticks if not id.is_empty() else -1,"actual_current_scope":_scope(v),"candidate":{},"selection_candidate":{},"actual_readonly_no_dispatch":true,"actual_hidden_data_disclosed":false,"actual_authority_path_search_called":false,"events":events.duplicate(true),"actual_move_progress":_public_progress()}
	var router:Node=v.get_node_or_null("/root/R121NativeMatchRouter")
	if is_instance_valid(router):row.route_epoch=router.r122_route_epoch
	var selected:Dictionary=_selected(v)
	row["actual_selected_worker"]=_public_actor(v,selected)
	var a:Dictionary=_own(v)
	row["actual_selected_move_eligible"]=not a.is_empty()
	row["actual_selected_move_kind"]=_move_kind(v,a)
	row["actual_loaded_manual_move_eligible"]=_move_kind(v,a)=="loaded_manual"
	if a.is_empty():
		if not selected.is_empty():
			row["held_reason"]="current_selected_worker_cargo_native_manual_ineligible" if selected.cargo>0 else "current_selected_worker_building"
		else:
			row.selection_candidate=_first_selection(v)
			row["held_reason"]="current_first_selection_candidate" if not row.selection_candidate.is_empty() else "no_current_single_worker_or_accurate_first_selection"
		latest=row
		internal_camera=_camera(v) if row.actual_current_scope else []
		return row

	var exclusions:Array=v._web72_exclusions()
	var reachable:Dictionary=_local_reachable(v,a)
	# Static candidate preference: keep existing current valid target to
	# prevent observer jitter. Otherwise inspect at most 24 reachable cells.
	var candidates:Array[Vector2i]=[]
	var old:Dictionary=latest.get("candidate",{})
	if not old.is_empty() and old.get("actor",-1)==a.id:
		candidates.append(Vector2i(old.cell[0],old.cell[1]))
	# Spread candidate rays across all directions before local fallback.
	for distance:int in [6,9,4]:
		for d:Vector2i in [Vector2i(1,0),Vector2i(-1,0),Vector2i(0,1),Vector2i(0,-1),Vector2i(1,1),Vector2i(-1,1),Vector2i(1,-1),Vector2i(-1,-1)]:
			var p:Vector2i=a.pos+d*distance
			if reachable.has(p) and p not in candidates and v.sim.map.distance(p-a.pos)<=9:candidates.append(p)
	var others:Array[Vector2i]=[]
	for p:Vector2i in reachable:
		var dist:int=v.sim.map.distance(p-a.pos)
		if dist>=4 and dist<=9 and p not in candidates:others.append(p)
	others.sort_custom(func(x:Vector2i,y:Vector2i):return reached_rank(v,a,x)<reached_rank(v,a,y))
	candidates.append_array(others.slice(0,maxi(0,24-candidates.size())))
	var reasons:Dictionary={}
	for p:Vector2i in candidates:
		if not reachable.has(p):continue
		var point:Vector2=v.camera.unproject_position(v.where(p))
		var why:String=_clear_scope(v,a,p,point,exclusions)
		if not why.is_empty():reasons[why]=int(reasons.get(why,0))+1;continue
		row.candidate={"actor":a.id,"cell":[p.x,p.y],"point":[point.x,point.y],"actual_visible_free":true,"actual_visible_local_path_steps":reachable[p],"actual_exact_inverse_projection":true,"actual_native_context_clear":true,"actual_native_move_order_not_attempted":true,"actual_native_move_kind":_move_kind(v,a),"actual_loaded_manual_move_eligible":_move_kind(v,a)=="loaded_manual","actual_current_cargo":a.cargo}
		break
	row["actual_candidate_rejection_counts"]=reasons
	if row.candidate.is_empty():row["held_reason"]="no_current_blank_reachable_projected_candidate"
	internal_camera=_camera(v)
	latest=row
	return row

func reached_rank(v,a:Dictionary,p:Vector2i)->int:
	# Prefer medium displacement around six cells; deterministic cell tie.
	return absi(v.sim.map.distance(p-a.pos)-6)*100000+v.sim.map.index(p)

func _before_selection(v,event:InputEventScreenTouch,token:Dictionary,age:int,epoch:int,current_model:String)->Dictionary:
	var screen:Vector2=event.position
	var current_id:int=-1
	var native_first_eligible:bool=v.preview_first_worker_tap_active()
	var hit:Dictionary={}
	if native_first_eligible and v.preview_worker_tap_clear_ground(screen):
		hit=v.r247_first_pick(screen)
		current_id=hit.actor
	var a:Dictionary=v.sim._actor(v.seat,current_id,true) if current_id>=0 else {}
	var exact:bool=not token.is_empty() and native_first_eligible and not a.is_empty() and v.r84_own_worker(current_id) and not _move_kind(v,a).is_empty() and current_id==token.actor and Vector2(token.point[0],token.point[1]).distance_to(screen)<=2.0 and latest.get("model_instance","")==current_model and latest.get("route_epoch",-2)==epoch and age>=0 and age<=AGE_MS and _camera(v)==internal_camera
	var expected_projection:Dictionary=v.r247_worker_body_projection(token.get("actor",-1)) if not token.is_empty() else {}
	var actual_current_point_offset:Variant=null
	if not expected_projection.is_empty():actual_current_point_offset=Vector2(expected_projection.point[0],expected_projection.point[1]).distance_to(screen)
	var hit_diagnostic:Dictionary={"prior_published_actor":token.get("actor",-1),"prior_published_point":token.get("point",[]),"prior_published_tick":token.get("actual_model_tick",-1),"actual_current_expected_actor_projection":expected_projection,"actual_current_expected_point_offset_px":actual_current_point_offset,"actual_live_hit_kind":hit.get("hit_kind","none"),"actual_live_rejection_reason":hit.get("reason","native_scope_or_structure"),"actual_current_hit_body":hit.get("actual_body",{}),"actual_no_prior_id_target_override":true}
	var result:Dictionary={"kind":"first_selection","actual_model_instance":current_model,"route_epoch":epoch,"candidate_sequence":latest.get("sequence",-1),"native_candidate_age_ms":age,"native_event_ms":Time.get_ticks_msec(),"native_tick":v.sim.ticks,"index":event.index,"down":event.pressed,"canceled":event.canceled,"actual_screen":[screen.x,screen.y],"actual_selection_candidate_matched":exact,"actual_native_first_worker_eligible":native_first_eligible,"actual_current_native_direct_own_actor":current_id if not a.is_empty() and v.r84_own_worker(current_id) else -1,"actual_candidate_actor":token.get("actor",-1),"actual_native_move_kind":_move_kind(v,a),"actual_current_hit_diagnostic":hit_diagnostic,"before":{},"hold_reason":"" if exact else "no_fresh_exact_current_first_selection"}
	if event.pressed:selection_down_by_index[event.index]=result.duplicate(true)
	else:
		var prior:Dictionary=selection_down_by_index.get(event.index,{})
		result["actual_same_selection_down_candidate"]=not prior.is_empty() and prior.get("actual_selection_candidate_matched",false) and exact and prior.get("actual_model_instance","")==current_model and prior.get("route_epoch",-2)==epoch and prior.get("actual_candidate_actor",-1)==current_id
		selection_down_by_index.erase(event.index)
	return result

func before_event(v,event:InputEventScreenTouch)->Dictionary:
	var a:Dictionary=_own(v)
	var token:Dictionary=latest.get("candidate",{})
	var p:Vector2=event.position
	var cell:Vector2i=v.cell_at(v.ground_on_screen(p))
	var current_model:String=str(v.sim.get_instance_id())
	var age:int=Time.get_ticks_msec()-int(latest.get("native_ms",-9999999))
	var router:Node=v.get_node_or_null("/root/R121NativeMatchRouter")
	var epoch:int=router.r122_route_epoch if is_instance_valid(router) else -1
	var selection_token:Dictionary=latest.get("selection_candidate",{})
	if not selection_token.is_empty() or selection_down_by_index.has(event.index):
		return _before_selection(v,event,selection_token,age,epoch,current_model)

	var exact:bool=not token.is_empty() and not a.is_empty() and token.actor==a.id and token.get("actual_native_move_kind","")==_move_kind(v,a) and token.cell==[cell.x,cell.y] and Vector2(token.point[0],token.point[1]).distance_to(p)<=2.0 and latest.get("model_instance","")==current_model and latest.get("route_epoch",-2)==epoch and age>=0 and age<=AGE_MS and _camera(v)==internal_camera
	var reason:String=_clear_scope(v,a,cell,p,v._web72_exclusions()) if exact else "no_fresh_exact_published_candidate"
	var result:Dictionary={"kind":"ground_move","actual_model_instance":current_model,"route_epoch":epoch,"candidate_sequence":latest.get("sequence",-1),"native_candidate_age_ms":age,"native_event_ms":Time.get_ticks_msec(),"native_tick":v.sim.ticks,"index":event.index,"down":event.pressed,"canceled":event.canceled,"actual_screen":[p.x,p.y],"actual_candidate_matched":exact,"actual_current_context_clear":exact and reason.is_empty(),"hold_reason":reason,"before":_public_actor(v,a),"actual_native_move_kind":_move_kind(v,a),"_private_job":a.get("job",-1)}
	if exact:result["actual_cell"]=[cell.x,cell.y]
	if event.pressed:down_by_index[event.index]=result.duplicate(true)
	else:
		var prior:Dictionary=down_by_index.get(event.index,{})
		result["actual_same_down_candidate"]=not prior.is_empty() and prior.get("actual_current_context_clear",false) and exact and prior.get("actual_model_instance","")==current_model and prior.get("actual_cell",[])==result.get("actual_cell",[]) and prior.get("before",{}).get("id",-1)==a.get("id",-2) and prior.get("actual_native_move_kind","")==_move_kind(v,a) and (_move_kind(v,a)!="loaded_manual" or prior.get("_private_job",-2)==a.get("job",-1) and prior.get("before",{}).get("cargo",-1)==a.get("cargo",-2) and prior.get("before",{}).get("cargo_material",-1)==a.get("material",-2))
		down_by_index.erase(event.index)
	return result

func after_event(v,before:Dictionary):
	var selected:Dictionary=_selected(v)
	before["after"]=_public_actor(v,selected)
	if before.get("kind","")=="first_selection":
		before["actual_native_selection_accepted"]=not before.down and not before.canceled and before.get("actual_same_selection_down_candidate",false) and before.get("actual_selection_candidate_matched",false) and not selected.is_empty() and selected.id==before.get("actual_candidate_actor",-1) and v.picked_units()==[selected.id]
		# A real exact DOWN capture may complete selection even though
		# the worker moved away from the original finger by release. Keep
		# the older direct-at-release proof separate and unchanged.
		var capture:Dictionary=v.r247_exact_press_release_receipt
		var captured:bool=not before.down and not before.canceled and not capture.is_empty() and capture.actual_exact_live_press_capture and capture.actual_native_selection_completed and capture.actual_same_native_press_owner and capture.actual_current_own_visible_at_release and capture.model_instance==before.actual_model_instance and capture.route_epoch==before.route_epoch and capture.index==before.index and capture.release_tick==v.sim.ticks and capture.actual_unchanged_actor and capture.actual_unchanged_bank and capture.actual_selection_only and not capture.actual_fresh_release_hit_claimed and not selected.is_empty() and selected.id==capture.actor and v.picked_units()==[capture.actor]
		before["actual_native_exact_press_capture_selection_accepted"]=captured
		if captured:before["actual_native_exact_press_capture_receipt"]=capture.duplicate(true)
		before["actual_native_order_accepted"]=false
	else:
		var a:Dictionary=_selected(v)
		var kind:String=before.get("actual_native_move_kind","")
		var loaded_preserved:bool=kind!="loaded_manual" or not a.is_empty() and a.cargo>0 and a.cargo==before.before.get("cargo",-1) and a.material==before.before.get("cargo_material",-2) and a.job==before.get("_private_job",-3) and _move_kind(v,a)=="loaded_manual"
		before["actual_loaded_cargo_provenance_preserved"]=loaded_preserved if kind=="loaded_manual" else null
		before["actual_native_order_accepted"]=not before.down and not before.canceled and before.get("actual_same_down_candidate",false) and before.actual_current_context_clear and not a.is_empty() and before.before.get("id",-1)==a.id and a.mode=="move" and [a.goal.x,a.goal.y]==before.get("actual_cell",[]) and before.before.get("goal",[])!=before.get("actual_cell",[]) and loaded_preserved
		if before.actual_native_order_accepted:
			active_move={"actor":a.id,"model_instance":before.actual_model_instance,"route_epoch":before.route_epoch,"move_kind":kind,"start_cell":before.before.cell,"target_cell":before.actual_cell,"cargo":a.cargo,"cargo_material":a.material if a.cargo>0 else -1,"_private_job":a.job,"actual_accepted_native_tick":v.sim.ticks,"actual_target_arrival_inferred":false}
	before.erase("_private_job")

	events.append(before)
	if events.size()>8:events.pop_front()
