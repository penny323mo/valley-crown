extends RefCounted
## Passive current native visible ground aim. No action or path search invoked.
## Conservative blank target only; ordinary native input/point/order_move
## retain all authority and may reject if live conditions change.
const Scope=preload("res://frontier_r62_duel_art_scope.gd")
const Layout=preload("res://frontier_map_layout.gd")
const FieldArt=preload("res://frontier_satellite_field_art.gd")
const AGE_MS:=1500
const VERSION="vc-r235-duel-current-blank-move-aim/1"
var sequence:int=0
var model:String=""
var latest:Dictionary={}
var internal_camera:Array=[]
var events:Array[Dictionary]=[]
var down_by_index:Dictionary={}

func reset():
	latest.clear();internal_camera.clear();events.clear();down_by_index.clear();model=""

func _scope(v)->bool:
	return Scope.active_view(v) and not v.staff_overview and not v.orientation_suspended and not v.title_active and not v.transition_pending and not v.match_paused and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and v.sim.winner<0 and v.pending.is_empty() and not v.rally_mode and v.construction_retreat_actor<0 and v.selected_facility<0 and v.selected_resource<0

func _own(v)->Dictionary:
	if not _scope(v):return {}
	var ids:Array=v.picked_units()
	if ids.size()!=1:return {}
	var a:Dictionary=v.sim._actor(v.seat,ids[0],true)
	if a.is_empty() or not v.r84_own_worker(a.id) or a.cargo>0 or a.mode=="build":return {}
	return a

func _public_actor(v,a:Dictionary)->Dictionary:
	if a.is_empty():return {}
	var goal:Variant=null
	if v.visible_now(a.goal) and v.sim._visible(v.seat,a.goal):goal=[a.goal.x,a.goal.y]
	return {"id":a.id,"cell":[a.pos.x,a.pos.y],"goal":goal,"mode":a.mode,"cargo":a.cargo}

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
	sequence+=1
	var now:int=Time.get_ticks_msec()
	var row:Dictionary={"schema":VERSION,"sequence":sequence,"native_ms":now,"model_instance":id,"route_epoch":-1,"tick":v.sim.ticks if not id.is_empty() else -1,"actual_current_scope":_scope(v),"candidate":{},"actual_readonly_no_dispatch":true,"actual_hidden_data_disclosed":false,"actual_authority_path_search_called":false,"events":events.duplicate(true)}
	var router:Node=v.get_node_or_null("/root/R121NativeMatchRouter")
	if is_instance_valid(router):row.route_epoch=router.r122_route_epoch
	var a:Dictionary=_own(v)
	row["actual_selected_worker"]=_public_actor(v,a)
	if a.is_empty():row["held_reason"]="no_current_single_empty_handed_worker";latest=row;internal_camera.clear();return row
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
		row.candidate={"actor":a.id,"cell":[p.x,p.y],"point":[point.x,point.y],"actual_visible_free":true,"actual_visible_local_path_steps":reachable[p],"actual_exact_inverse_projection":true,"actual_native_context_clear":true,"actual_native_move_order_not_attempted":true}
		break
	row["actual_candidate_rejection_counts"]=reasons
	if row.candidate.is_empty():row["held_reason"]="no_current_blank_reachable_projected_candidate"
	internal_camera=_camera(v)
	latest=row
	return row

func reached_rank(v,a:Dictionary,p:Vector2i)->int:
	# Prefer medium displacement around six cells; deterministic cell tie.
	return absi(v.sim.map.distance(p-a.pos)-6)*100000+v.sim.map.index(p)

func before_event(v,event:InputEventScreenTouch)->Dictionary:
	var a:Dictionary=_own(v)
	var token:Dictionary=latest.get("candidate",{})
	var p:Vector2=event.position
	var cell:Vector2i=v.cell_at(v.ground_on_screen(p))
	var current_model:String=str(v.sim.get_instance_id())
	var age:int=Time.get_ticks_msec()-int(latest.get("native_ms",-9999999))
	var router:Node=v.get_node_or_null("/root/R121NativeMatchRouter")
	var epoch:int=router.r122_route_epoch if is_instance_valid(router) else -1
	var exact:bool=not token.is_empty() and not a.is_empty() and token.actor==a.id and token.cell==[cell.x,cell.y] and Vector2(token.point[0],token.point[1]).distance_to(p)<=2.0 and latest.get("model_instance","")==current_model and latest.get("route_epoch",-2)==epoch and age>=0 and age<=AGE_MS and _camera(v)==internal_camera
	var reason:String=_clear_scope(v,a,cell,p,v._web72_exclusions()) if exact else "no_fresh_exact_published_candidate"
	var result:Dictionary={"actual_model_instance":current_model,"route_epoch":epoch,"candidate_sequence":latest.get("sequence",-1),"native_candidate_age_ms":age,"native_event_ms":Time.get_ticks_msec(),"native_tick":v.sim.ticks,"index":event.index,"down":event.pressed,"canceled":event.canceled,"actual_screen":[p.x,p.y],"actual_candidate_matched":exact,"actual_current_context_clear":exact and reason.is_empty(),"hold_reason":reason,"before":_public_actor(v,a)}
	if exact:result["actual_cell"]=[cell.x,cell.y]
	if event.pressed:down_by_index[event.index]=result.duplicate(true)
	else:
		var prior:Dictionary=down_by_index.get(event.index,{})
		result["actual_same_down_candidate"]=not prior.is_empty() and prior.get("actual_current_context_clear",false) and exact and prior.get("actual_model_instance","")==current_model and prior.get("actual_cell",[])==result.get("actual_cell",[]) and prior.get("before",{}).get("id",-1)==a.get("id",-2)
		down_by_index.erase(event.index)
	return result

func after_event(v,before:Dictionary):
	var a:Dictionary=_own(v)
	before["after"]=_public_actor(v,a)
	before["actual_native_order_accepted"]=not before.down and not before.canceled and before.get("actual_same_down_candidate",false) and before.actual_current_context_clear and not a.is_empty() and before.before.get("id",-1)==a.id and a.mode=="move" and [a.goal.x,a.goal.y]==before.get("actual_cell",[]) and before.before.get("goal",[])!=before.get("actual_cell",[])
	events.append(before)
	if events.size()>8:events.pop_front()
