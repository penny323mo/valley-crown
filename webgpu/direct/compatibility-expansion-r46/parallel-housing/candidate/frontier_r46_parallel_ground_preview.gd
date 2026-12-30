extends RefCounted
## Read-only, exact opt-in V45 parallel housing preview only. No order, payment, blocker,
## path scratch, actor, terrain, fog, save, or map identity changes.
## This module reuses existing hypothetical occupancy BFS/route helpers,
## including the actual satellite model override. Pay/placement remains
## independently authoritative through the unchanged native tap.
const SCHEMA:="vc-parallel-current-housing-preview/1"
const MODEL_SCRIPT:="res://frontier_v45_civic_parallel_fronts_match_candidate.gd"
const MAP_SCRIPT:="res://frontier_v45_civic_parallel_fronts_geometry_candidate.gd"
const MODEL_ID:="v45_civic_parallel_fronts_6p_native_model_candidate_v1"
const MAP_ID:="v45_civic_parallel_fronts_6p_native_geometry_candidate_v1"
const DEVELOPMENT:="v45_civic_parallel_fronts_model_candidate_v1"
const PROFILE:="r46-parallel-ground-preview-v1"

# Exact script identities and already-admitted new native model/geometry only.
# V35, 2P/4P, unknown subclasses and old save/default identity stay unsupported.
static func supported(model)->bool:
	if model==null or model.get_script()==null or model.get_script().resource_path!=MODEL_SCRIPT:return false
	if model.map==null or model.map.get_script()==null or model.map.get_script().resource_path!=MAP_SCRIPT:return false
	if model.players.size()!=6 or model.map.player_count!=6 or not model.map.hex or model.map.width!=337 or model.map.radius!=168 or not model.map.candidate_ready:return false
	if model.open_identity!=MODEL_ID or model.map.mirror_layout_id!=MAP_ID or model.development_profile!=DEVELOPMENT:return false
	if model.map.team_symmetry_layout() or model.economy_profile!="grand_estates_realm" or model.victory_profile!="conquest" or model.map.profile_id!="stronghold" or model.map.resource_profile!="belt" or model.map.landscape_profile!="plain" or model.map.resource_pattern!=0:return false
	return model.openlands_enabled() and model.roster_enabled() and model.satellite_enabled() and model.doctrine_enabled() and model.storehouse_enabled() and model.valley_compact_hall_combat_enabled() and not model.production_halls_enabled() and model.satellite_fields.size()==48

static func _result(state:String,reason:String,footprint:Array=[],worker:int=-1,center:Vector2i=Vector2i.ZERO)->Dictionary:
	# Unknown/unsupported previews do not publish a footprint or worker.
	# The browser must show a neutral candidate, not a false red refusal.
	var row:Dictionary={"schema":SCHEMA,"state":state,"reason":reason,"advisory":true,"model_mutated":false,"payment":false}
	if state in ["allowed","blocked"] and not footprint.is_empty():
		row["worker"]=worker
		row["cell"]=[center.x,center.y]
		row["footprint"]=footprint.map(func(c):return [c.x,c.y])
	return row

static func capture(model,seat:int,worker:int,kind:String,center:Vector2i,view_visible:Callable)->Dictionary:
	if not supported(model) or kind!="housing" or not view_visible.is_valid():return _result("unsupported","scope")
	var result:=_capture_housing(model,seat,worker,kind,center,view_visible)
	result.merge({"profile":PROFILE,"model":MODEL_ID,"geometry":MAP_ID})
	return result

static func _capture_housing(model,seat:int,worker:int,kind:String,center:Vector2i,view_visible:Callable)->Dictionary:
	if seat<0 or seat>=model.players.size() or not model._can_order(seat):return _result("unsupported","actor_scope")
	# Housing always uses the native build_open route, including suggested pads.
	# Do not restrict it to home/pads; inherited current visibility and genuine
	# placement, footprint, resources and road integrity remain authoritative.
	var spec:Dictionary=model._building_spec(kind)
	if spec.is_empty() or not model.role_masks.has(kind):return _result("unsupported","kind_scope")
	var footprint:Array[Vector2i]=model.site_footprint(kind,center)
	if footprint.size()!=13 or not footprint.has(center):return _result("unsupported","footprint_scope")
	var unique:Dictionary={}
	for c:Vector2i in footprint:unique[c]=true
	if unique.size()!=13:return _result("unsupported","footprint_scope")
	# Do not inspect hidden occupancy before both native model and actual
	# human-view visibility authorize the *entire* proposed footprint.
	if not model._visible(seat,center) or not bool(view_visible.call(center)):return _result("unknown","not_current")
	for c:Vector2i in footprint:
		if not model._visible(seat,c) or not bool(view_visible.call(c)):return _result("unknown","not_current")
	var a:Dictionary=model._actor(seat,worker,true)
	if a.is_empty() or not bool(view_visible.call(a.pos)):return _result("unsupported","actor_scope")
	if a.mode=="build":return _result("blocked","worker_busy",footprint,worker,center)
	if model.housing_count(seat)>=model.GRAND_MAX_HOUSES:return _result("blocked","housing_cap",footprint,worker,center)
	# Exact grand-estates housing uses forward placement and has no Age II gate.
	var cost:Array=spec.cost
	if cost!=[0,45,0]:return _result("unsupported","cost_scope")
	for i:int in 3:
		if model.players[seat].bank[i]<cost[i]:return _result("blocked","resources",footprint,worker,center)
	# Typed satellite _build_site rejects loaded satellite-origin cargo.
	# Ordinary cargo still gets the original deposit + walk check below.
	if a.cargo>0 and model.satellite_fields.has(a.get("satellite_origin",-1)):return _result("blocked","worker_delivery",footprint,worker,center)
	if footprint.any(func(c):return model.map.artery_cells.has(c)):return _result("blocked","public_route",footprint,worker,center)
	# Same paid flag collar / entry exclusions. Collapse these and global
	# route/path failure into one generic native restriction, never reveal
	# flag identity, ownership, contesting unit or hidden path information.
	for i:int in model.outposts.size():
		var flag:Dictionary=model.outposts[i]
		if model.map.distance(center-flag.pos)>model.map.yard_radius+2:continue
		if i==0 or not model._visible(seat,flag.pos) or flag.owner!=seat or model._flag_contested(i):return _result("blocked","placement_restricted",footprint,worker,center)
		if footprint.any(func(c):return model.map.distance(c-flag.pos)<=1):return _result("blocked","placement_restricted",footprint,worker,center)
	for player:Dictionary in model.players:
		if model.map.distance(center-player.entry)>model.map.yard_radius+1:continue
		if player.seat!=seat or not model._clears_home_drive(player,footprint):return _result("blocked","placement_restricted",footprint,worker,center)
	var extra:Dictionary={}
	for c:Vector2i in footprint:
		if not model._free(c) or model.live_flag_stock_at(c):return _result("blocked","occupied",footprint,worker,center)
		extra[c]=true
	for b:Dictionary in model.people.values():
		if b.hp>0.0 and b.pos in footprint:return _result("blocked","occupied",footprint,worker,center)
	# Does not insert provisional blockers into the live model. Dynamic
	# dispatch hits the same typed satellite route requirements as paid.
	if not model._preview_barracks_routes_survive(model.players[seat].entry,seat,extra):return _result("blocked","placement_restricted",footprint,worker,center)
	var start:Vector2i=a.pos
	if a.cargo>0:
		start=model._deposit_target(a)
		if not model._preview_barracks_path_exists(a.pos,[start],extra):return _result("blocked","placement_restricted",footprint,worker,center)
	if not model._preview_barracks_path_exists(start,model.site_contact(kind,center),extra):return _result("blocked","placement_restricted",footprint,worker,center)
	return _result("allowed","clear_current_sample",footprint,worker,center)
