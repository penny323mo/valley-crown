extends RefCounted
## Read-only, typed open-ground building preview. No order, payment, blocker,
## path scratch, actor, terrain, fog, save, or map identity changes.
## This module reuses existing hypothetical occupancy BFS/route helpers,
## including the actual satellite model override. Pay/placement remains
## independently authoritative through the unchanged native tap.
const SCHEMA:="vc-current-ground-preview/1"
const TIMBER_SCRIPT:="res://frontier_v17_civic_crossroads_timber_match.gd"
const SIX_SCRIPT:="res://frontier_v35_civic_crossroads_food_access_match.gd"

static func supported(model)->bool:
	if model==null or model.get_script()==null:return false
	var script_path:String=model.get_script().resource_path
	var count:int=model.players.size()
	if script_path==TIMBER_SCRIPT:
		if count not in [2,4] or model.map.hex or model.map.width!=(197 if count==2 else 257):return false
	elif script_path==SIX_SCRIPT:
		if count!=6 or not model.map.hex or model.map.width!=337:return false
	else:return false
	return model.roster_enabled() and model.satellite_enabled() and model.economy_profile=="grand_estates_realm" and model.map.profile_id=="stronghold" and not model.production_halls_enabled()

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
	if not supported(model) or kind not in ["housing","barracks"] or not view_visible.is_valid():return _result("unsupported","scope")
	if seat<0 or seat>=model.players.size() or not model._can_order(seat):return _result("unsupported","actor_scope")
	# Exact yard taps use a distinct legacy-pad then same-cell open fallback
	# in the existing view. Do not evaluate only the smaller open mask and
	# paint a misleading red/green preview. Housing always uses build_open.
	if kind=="barracks" and center in model.map.seats[seat].yards:return _result("unsupported","reserved_pad_route")
	var spec:Dictionary=model._building_spec(kind)
	if spec.is_empty() or not model.role_masks.has(kind):return _result("unsupported","kind_scope")
	var footprint:Array[Vector2i]=model.site_footprint(kind,center)
	if footprint.is_empty() or footprint.size()>64:return _result("unsupported","footprint_scope")
	# Do not inspect hidden occupancy before both native model and actual
	# human-view visibility authorize the *entire* proposed footprint.
	if not model._visible(seat,center) or not bool(view_visible.call(center)):return _result("unknown","not_current")
	for c:Vector2i in footprint:
		if not model._visible(seat,c) or not bool(view_visible.call(c)):return _result("unknown","not_current")
	var a:Dictionary=model._actor(seat,worker,true)
	if a.is_empty() or not bool(view_visible.call(a.pos)):return _result("unsupported","actor_scope")
	if a.mode=="build":return _result("blocked","worker_busy",footprint,worker,center)
	if kind=="housing" and model.housing_count(seat)>=model.GRAND_MAX_HOUSES:return _result("blocked","housing_cap",footprint,worker,center)
	# These exact grand-estates typed modes allow forward buildings. Neither
	# base paid housing nor ordinary barracks has an Age II gate.
	var cost:Array=spec.cost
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
