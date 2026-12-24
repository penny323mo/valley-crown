extends "res://frontier_realm_ai.gd"
## Private compact city sustainable timber candidate, not title/UI/save integrated.
## Normal controller remains byte-identical; actual model commands only.
const CompactLayout=preload("res://frontier_realm_compact_v2_layout.gd")
var recovery_orders:Array=[]
var recovery_paid:Array=[]
func _selected(seat:int)->bool:
	# Only exact typed compact normal model, never used by the old v2 controller.
	return super._enabled() and CompactLayout.valid_model(match_state) and match_state.valley_compact_hall_combat_enabled() and seat!=human_seat
func _ordinary_goal(seat:int,p:Dictionary)->Dictionary:
	var own:=_current_force(seat,p);var enemy:=_visible_force(seat)
	var kind:String="spear" if own.spear<=own.bow else "bow"
	if enemy.horse*2>own.spear:kind="spear"
	elif enemy.spear*2>own.bow:kind="bow"
	return {"kind":kind,"goal":_sum(MatchState.UNIT[kind].cost,MatchState.CLAIM_PRICE),"field":own.spear+own.bow+own.horse+own.armour}
func _timber(seat:int)->Dictionary:
	var g=match_state
	var finite:=0;var managed:=0;var cargo:=0;var unknown:=false
	for s:Dictionary in g.stock:
		if s.owner!=seat or s.kind!=1:continue
		if not g._visible(seat,s.pos):unknown=true;continue
		if s.has("woodlot_site"):managed+=s.left
		else:finite+=s.left
	for id:int in g.players[seat].worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0:continue
		if not g._visible(seat,a.pos):unknown=true;continue
		if a.cargo>0 and a.material==1:cargo+=a.cargo
	return {"finite":finite,"managed":managed,"cargo":cargo,"unknown":unknown}
func _idle(seat:int,p:Dictionary)->Array:
	var g=match_state;var ids:Array=[]
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp>0 and a.mode=="idle" and a.cargo==0 and g._visible(seat,a.pos) and g.home_survey[seat].has(a.pos):ids.append(id)
	return ids
func _safe_plot(seat:int,p:Dictionary,ids:Array)->int:
	var g=match_state
	for c:Vector2i in g.map.area(p.keep,18):
		if g.map.distance(c-p.keep)<6:continue
		if not g.site_footprint("woodlot",c).all(func(q):return g.home_survey[seat].has(q) and g._visible(seat,q)):continue
		for id:int in ids:
			if g.build_open(seat,id,"woodlot",c):return g.sites.size()-1
	return -1
func _note(seat:int,kind:String,site:int,id:int):
	_civic(seat,kind,site);recovery_orders.append({"tick":match_state.ticks,"seat":seat,"kind":kind,"site":site,"worker":id})
func _paid(seat:int,kind:String,site:int,before:Array,cost:Array,goal:Array,supply:Dictionary):
	var g=match_state
	var s:Dictionary=g.sites[site]
	_paid_civic(seat,kind,site,before,cost)
	recovery_orders.append({"tick":g.ticks,"seat":seat,"kind":kind,"site":site,"worker":s.builder})
	recovery_paid.append({"tick":g.ticks,"seat":seat,"kind":kind,"site":site,"worker":s.builder,"before":before,"after":g.bank(seat),"cost":cost,"goal":goal.duplicate(),"supply":supply.duplicate(),"empty_worker":g.people[s.builder].cargo==0,"visible_home":g.site_footprint("woodlot",s.pos).all(func(q):return g.home_survey[seat].has(q) and g._visible(seat,q))})
func _economy(seat:int,p:Dictionary)->void:
	var g=match_state;var before:Array=g.bank(seat)
	super._economy(seat,p)
	if not _selected(seat) or p.age!=3 or _home_enemy(seat,p) or not g.realm_forestry_enabled():return
	var ids:=_idle(seat,p)
	if ids.is_empty():return
	var supply_now:=_timber(seat)
	var site:int=g.woodlot_site(seat)
	# Finish a prior real investment with an otherwise idle worker; do
	# not retask an active collector or interrupt any payable troop.
	if site>=0:
		var plot:Dictionary=g.sites[site]
		if plot.owner!=seat or not g._visible(seat,plot.pos) or not g.site_footprint("woodlot",plot.pos).all(func(q):return g.home_survey[seat].has(q) and g._visible(seat,q)):return
		if not plot.done:
			var b:Dictionary=g.people.get(plot.builder,{})
			if not b.is_empty() and b.hp>0 and b.mode=="build" and b.job==site:return
			for id:int in ids:
				if g.resume_construction(seat,id,site):_note(seat,"compact_woodlot_resume",site,id);return
			return
		var timber:int=plot.timber
		if g.stock[timber].left>0:
			if p.worker_ids.any(func(id):return g.people[id].hp>0 and g.people[id].mode=="gather" and g.people[id].job==timber):return
			for id:int in ids:
				if g.gather(seat,id,timber):_note(seat,"compact_woodlot_work",site,id);return
			return
	# New cost only after the original economy paid nothing this tick,
	# actual total finite/managed timber and wood cargo are zero and
	# every ordinary affordable-with-claim recruit option is exhausted.
	if supply_now.unknown or before!=g.bank(seat) or supply_now.finite!=0 or supply_now.managed!=0 or supply_now.cargo!=0:return
	var ordinary:=_ordinary_goal(seat,p)
	if ordinary.field>=9 or p.bank[1]>=ordinary.goal[1]:return
	if _afford(p,_sum(MatchState.UNIT.spear.cost,MatchState.CLAIM_PRICE)) or _afford(p,_sum(MatchState.UNIT.bow.cost,MatchState.CLAIM_PRICE)):return
	var market:=_owned_facility(seat,"market")
	if market>=0:
		var m:Dictionary=g.sites[market]
		if m.done and g._visible(seat,m.pos):
			if not m.market_order.is_empty() and m.market_order.to==1:return
			if m.market_order.is_empty():
				for from:int in [0,2]:
					var quote:Dictionary=g.market_quote(from,1)
					if not quote.is_empty() and p.bank[from]>=ordinary.goal[from]+quote.paid and p.bank[1]+quote.amount>=ordinary.goal[1]:return
	var barracks:=_owned_facility(seat,"barracks")
	if barracks<0 or not g.sites[barracks].done or not g.sites[barracks].queue.is_empty():return
	var plan:=_reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat))
	if plan.kind!="":return
	if site<0:
		var cost:Array=MatchState.WOODLOT_SPEC.cost
		if not g.woodlot_available(seat) or not _afford(p,cost,[ordinary.goal[0],0,ordinary.goal[2]]):return
		var f:=_safe_plot(seat,p,ids)
		if f>=0:_paid(seat,"compact_woodlot_plant",f,before,cost,ordinary.goal,supply_now)
		return
	if not g.woodlot_replant_available(seat,site):return
	var cost:Array=MatchState.WOODLOT_REPLANT_COST
	if not _afford(p,cost,[ordinary.goal[0],0,ordinary.goal[2]]):return
	for id:int in ids:
		if g.replant_woodlot(seat,id,site):_paid(seat,"compact_woodlot_reseed",site,before,cost,ordinary.goal,supply_now);return
