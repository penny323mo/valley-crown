extends "res://frontier_v17_civic_crossroads_timber_ai.gd"
## Exact Timber only. Restore one existing empty idle worker to actual home
## survey when standard forestry could otherwise legally invest. No fee,
## resource, visibility, model, army, or paid-forest proof changes.
const RECALL_POLICY:="timber_home_idle_forestry_recall_v1"
var home_recall_receipts:Array=[] # observational only; never a decision input
func _economy(seat:int,p:Dictionary)->void:
	var g=match_state
	var before:Array=g.bank(seat)
	var actors:Dictionary={}
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp>0. and a.mode=="idle" and a.cargo==0:
			actors[id]=[a.pos,a.mode,a.job,a.goal,a.cargo]
	super._economy(seat,p)
	if not _selected(seat) or p.age!=3 or before!=g.bank(seat) or _home_enemy(seat,p) or not g.realm_forestry_enabled():return
	if not _idle(seat,p).is_empty() or g.woodlot_site(seat)>=0 or not g.woodlot_available(seat):return
	if satellite_expeditions.has(seat) or _already_field_worker(seat,p):return
	# No second recall while an actual empty worker is already moving to
	# a visible own home cell by any legitimate previous order.
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp>0. and a.mode=="move" and a.cargo==0 and g.home_survey[seat].has(a.goal):return
	var supply_now:Dictionary=_timber(seat)
	if supply_now.unknown or supply_now.finite!=0 or supply_now.managed!=0 or supply_now.cargo!=0:return
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field>=3 or p.bank[1]>=ordinary.goal[1]:return
	if _afford(p,_sum(MatchState.UNIT.spear.cost,MatchState.CLAIM_PRICE)) or _afford(p,_sum(MatchState.UNIT.bow.cost,MatchState.CLAIM_PRICE)):return
	# Leave an existing market/expedition path to the inherited policy.
	if _owned_facility(seat,"market")>=0:return
	for j:int in range(1,g.outposts.size()):
		if _guarded_flag(seat,j):return
	var barracks:int=_owned_facility(seat,"barracks")
	if barracks<0 or not g.sites[barracks].done or not g.sites[barracks].queue.is_empty():return
	var reserve:Dictionary=_reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat))
	if reserve.kind!="" or not _afford(p,MatchState.WOODLOT_SPEC.cost,[ordinary.goal[0],0,ordinary.goal[2]]):return
	var workers:Array=[]
	for id:int in actors:
		var a:Dictionary=g.people[id]
		if a.hp<=0. or actors[id]!=[a.pos,a.mode,a.job,a.goal,a.cargo] or a.mode!="idle" or a.cargo!=0 or g.home_survey[seat].has(a.pos) or not g._visible(seat,a.pos):continue
		workers.append(id)
	workers.sort_custom(func(a,b):
		var da:int=g.map.distance(g.people[a].pos-p.entry)
		var db:int=g.map.distance(g.people[b].pos-p.entry)
		return a<b if da==db else da<db)
	var goals:Array=[p.entry]
	for q:Vector2i in g.map.area(p.entry,3):
		if q!=p.entry:goals.append(q)
	for id:int in workers:
		var a:Dictionary=g.people[id]
		for q:Vector2i in goals:
			if not g.home_survey[seat].has(q) or not g._visible(seat,q) or not g._free(q):continue
			var from:Vector2i=a.pos
			if not g.order_move(seat,id,q):continue
			if home_recall_receipts.size()>=256:home_recall_receipts.pop_front()
			home_recall_receipts.append({"tick":g.ticks,"seat":seat,"worker":id,"from":from,"goal":q,"bank_before":before.duplicate(),"bank_after":g.bank(seat),"field":ordinary.field,"supply":supply_now.duplicate(),"empty":a.cargo==0,"actual_move":a.mode=="move" and a.goal==q})
			return
