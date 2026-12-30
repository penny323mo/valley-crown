extends RefCounted
## Exact 2P fresh Timber house placement inspection (read-only).
## Neither proof nor UI uses this as payment/command authority; native build_open remains final.
const Scope=preload("res://frontier_r62_duel_art_scope.gd")
const ALLOWED:String="admitted"
static func _result(code:String,full:bool=false)->Dictionary:
	return {"ok":code==ALLOWED,"reason":code,"full_native_route_inspection":full}
static func inspect(v,worker:int,center:Vector2i,full:bool=true)->Dictionary:
	if not Scope.active_view(v) or v.match_paused or v.sim.winner>=0:return _result("scope")
	var g=v.sim
	var seat:int=v.seat
	var a:Dictionary=g._actor(seat,worker,true)
	if a.is_empty():return _result("no_owned_worker")
	if a.mode=="build":return _result("worker_busy")
	var spec:Dictionary=g._building_spec("housing")
	if spec.is_empty():return _result("unavailable")
	if g.housing_count(seat)>=g.GRAND_MAX_HOUSES:return _result("house_cap")
	# Exact proof only for real Realm allow_forward housing. A future
	# different model must not inherit a broadened home-plot rule.
	if g.economy_profile!="grand_estates_realm":return _result("scope")
	var fp:Array[Vector2i]=g.site_footprint("housing",center)
	if fp.size()!=9 or not v.visible_now(center) or not g._visible(seat,center):return _result("not_current")
	# No obstacle/unit/resource query before every cell is currently visible.
	for q:Vector2i in fp:
		if not v.visible_now(q) or not g._visible(seat,q):return _result("not_current")
	if fp.any(func(q):return g.map.artery_cells.has(q)):return _result("reserved_road")
	for i:int in g.outposts.size():
		var flag:Dictionary=g.outposts[i]
		if g.map.distance(center-flag.pos)>g.map.yard_radius+2:continue
		if i==0 or not g._visible(seat,flag.pos) or flag.owner!=seat or g._flag_contested(i):return _result("reserved_objective")
		if fp.any(func(q):return g.map.distance(q-flag.pos)<=1):return _result("reserved_objective")
	for p:Dictionary in g.players:
		if g.map.distance(center-p.entry)>g.map.yard_radius+1:continue
		if p.seat!=seat or not g._clears_home_drive(p,fp):return _result("reserved_drive")
	var extra:Dictionary={}
	for q:Vector2i in fp:
		if not g._free(q) or g.live_flag_stock_at(q):return _result("visible_obstruction")
		extra[q]=true
	for other:Dictionary in g.people.values():
		if other.pos not in fp or other.hp<=0.:continue
		# fp already verified every cell current. Distinguish only own
		# actor, not opposing identity, type, health, or unseen movement.
		return _result("own_unit_on_foundation" if other.seat==seat else "visible_obstruction")
	if a.cargo>0 and g.satellite_fields.has(a.get("satellite_origin",-1)):return _result("deliver_satellite_cargo")
	var bank:Array=g.bank(seat)
	for k:int in 3:
		if bank[k]<spec.cost[k]:return _result("insufficient_resources")
	if not full:return _result(ALLOWED)
	# Reuse the native read-only path preview. The typed satellite override
	# uses the same _satellite_placement_routes_survive as actual construction,
	# with hypothetical footprint cells rather than live map mutation.
	if not g._preview_barracks_routes_survive(g.players[seat].entry,seat,extra):return _result("route_unavailable",true)
	var start:Vector2i=a.pos
	if a.cargo>0:
		start=g._deposit_target(a)
		if not g._preview_barracks_path_exists(a.pos,[start],extra):return _result("route_unavailable",true)
	if not g._preview_barracks_path_exists(start,g.site_contact("housing",center),extra):return _result("route_unavailable",true)
	return _result(ALLOWED,true)
static func feedback(code:String)->Dictionary:
	# No hidden-state-specific details; generic routing denial remains
	# generic. Actual native command acceptance owns the paid message.
	match code:
		"not_current":return {"short":"未付款｜先探索地面","detail":"整個地基都要喺目前視野內，請先移動村民或揀另一處空地。"}
		"reserved_road","reserved_drive","reserved_objective":return {"short":"未付款｜保留通道","detail":"請避開公共通道、主城入口及據點保護範圍。其他合規空地仍可建造。"}
		"own_unit_on_foundation":return {"short":"未付款｜移開我方單位","detail":"我方單位企喺地基內。揀另一處空地，或取消建造後先移開單位。"}
		"visible_obstruction":return {"short":"未付款｜地基有阻礙","detail":"地基有可見阻礙，包括地形、資源、單位或建築。揀另一處完整空地。"}
		"house_cap":return {"short":"未付款｜民居已達上限","detail":"已達目前民居上限。"}
		"insufficient_resources":return {"short":"未付款｜資源不足","detail":"民居需要實際支付木材，資源不足時不扣款。"}
		"no_owned_worker","worker_busy":return {"short":"未付款｜揀可用村民","detail":"要有自己未被其他工程佔用嘅村民，先可以建造。"}
		"deliver_satellite_cargo":return {"short":"未付款｜先運回資源","detail":"村民正運送外圍資源，先完成交貨再建造。"}
		_:return {"short":"未付款｜地基或通路不符","detail":"地基或施工通路未能通過原生建造規則。揀另一處空地，未有扣款。"}
