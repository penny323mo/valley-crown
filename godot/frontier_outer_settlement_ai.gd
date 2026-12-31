extends "res://opening_frontier_hold_ai.gd"
## Explicit successor only. Same paid economy and opening doctrine. The
## optional forward economy is a real investment after an actual own flag,
## current-visible local stock, physical worker and guard, and reserves.
const SettlementModel=preload("frontier_outer_settlement_match.gd")
const SETTLEMENT_AI_POLICY:="openlands_forward_growth_v1"
var settlement_ai_events:Array=[] # observation only, never input.
func _lab_model(g)->bool:
	return g.get_script()==SettlementModel and g.settlement_enabled() and g.roster_enabled() and g.satellite_enabled()
func _local_stock(seat:int,j:int)->Array:
	var g=match_state;var rows:Array=[]
	if not g.frontier_flag_secure(seat,j):return rows
	for id:int in g.outposts[j].stocks:
		if not g._visible(seat,g.stock[id].pos):continue
		var s:Dictionary=g.stock[id]
		if s.owner==seat and s.left>=g.GRAND_BUNDLE and g.satellite_fields.has(id):rows.append(id)
	return rows
func _current_local_workers(seat:int,p:Dictionary,j:int,prior:Dictionary)->Array:
	var g=match_state;var a_list:Array=[]
	if satellite_expeditions.has(seat):return a_list
	for id:int in p.worker_ids:
		if not prior.has(id):continue
		var a:Dictionary=g.people[id]
		if a.hp<=0. or a.cargo>0 or not g._visible(seat,a.pos) or g.map.distance(a.pos-g.outposts[j].pos)>g.SETTLEMENT_FOUNDER_RADIUS:continue
		if a.mode!="idle" and not(a.mode=="gather" and a.phase=="seek" and a.work<=0. and a.job>=0 and g.satellite_fields.has(a.job)):continue
		if prior[id]!=[a.mode,a.job,a.goal,a.cargo,a.work]:continue
		a_list.append(id)
	return a_list
func _settlement_plot(seat:int,flag:int,id:int)->int:
	var g=match_state;var f:Dictionary=g.outposts[flag]
	var cells:Array=g.map.area(f.pos,g.SETTLEMENT_MAX_RADIUS).filter(func(c):return g.map.distance(c-f.pos)>=g.SETTLEMENT_MIN_RADIUS and g._visible(seat,c))
	cells.sort_custom(func(a,b):var x:int=g.map.distance(a-g.people[id].pos);var y:int=g.map.distance(b-g.people[id].pos);return x<y if x!=y else _canonical_less(seat,a,b,g.players[seat].entry))
	# Cheap current sight/occupancy rejection before ordinary authoritative
	# build check (which includes all old footprint and reachability rules).
	for c:Vector2i in cells:
		var mask:Array=g.site_footprint(g.SETTLEMENT_KIND,c)
		if not mask.all(func(q):return g._visible(seat,q) and g._free(q) and not g.map.artery_cells.has(q) and not g.live_flag_stock_at(q)):continue
		if g.people.values().any(func(a):return a.hp>0. and g._visible(seat,a.pos) and a.pos in mask):continue
		if g.found_settlement(seat,id,flag,c):return g.sites.size()-1
	return -1
func _settlement_tick(seat:int,p:Dictionary,prior:Dictionary)->bool:
	var g=match_state
	if not _selected(seat) or p.age<2 or _home_enemy(seat,p):return false
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field<4 or g.worker_population(seat)<6:return false
	var farm:int=_farm(p);var reserve:Dictionary=_reserve_need(seat,p,ordinary.field,farm,g.siege_workshop(seat))
	# Preserve existing civic/maintenance priorities as well as actual
	# ordinary military + claim reserve, without lowering any real fee.
	if reserve.kind!="":return false
	var current:Dictionary=g.settlement_own_state(seat)
	if current.get("status","")=="unobserved":return false
	var idx:int=current.get("site",-1)
	if idx>=0 and current.get("status","") not in ["ruined","unobserved"]:
		var s:Dictionary=g.sites[idx];var j:int=s.frontier_flag
		if not g.frontier_flag_secure(seat,j) or not _guarded_flag(seat,j) or _visible_military(seat,g.outposts[j].pos,LOCAL_ALERT)>0 or _local_stock(seat,j).is_empty():return false
		if not s.done:
			for id:int in _current_local_workers(seat,p,j,prior):
				if g.resume_construction(seat,id,idx):settlement_ai_events.append({"tick":g.ticks,"seat":seat,"kind":"resume","site":idx,"worker":id});return true
			return false
		if s.local_pending or not _afford(p,g.WORKER_COST,ordinary.goal):return false
		# No speculative local queue when actual workers already saturate
		# the remaining visible finite gathering opportunity.
		var nearby:int=p.worker_ids.filter(func(id):var a:Dictionary=g.people[id];return a.hp>0. and g.map.distance(a.pos-g.outposts[j].pos)<=g.SETTLEMENT_FOUNDER_RADIUS).size()
		if nearby>=3 or g.worker_population(seat)>=g.worker_cap(seat):return false
		var before:Array=g.bank(seat)
		if g.hire_local_worker(seat,idx):
			_paid_civic(seat,"frontier_local_hire",idx,before,g.WORKER_COST)
			settlement_ai_events.append({"tick":g.ticks,"seat":seat,"kind":"paid_local_worker","site":idx,"before":before,"after":g.bank(seat),"reserve":ordinary.goal.duplicate()});return true
		return false
	if not _afford(p,_sum(g.SETTLEMENT_SPEC.cost,g.WORKER_COST),ordinary.goal):return false
	# No distant arbitrary founding: choose only an actually secured flag
	# with a real guard + real visible finite stock + existing local spare.
	for j:int in range(1,g.outposts.size()):
		if not g.frontier_flag_secure(seat,j) or not _guarded_flag(seat,j) or _visible_military(seat,g.outposts[j].pos,LOCAL_ALERT)>0:continue
		var stocks:Array=_local_stock(seat,j)
		if stocks.size()<2:continue
		var visible_amount:int=0
		for id:int in stocks:visible_amount+=g.stock[id].left
		if visible_amount<4*g.GRAND_BUNDLE:continue
		for id:int in _current_local_workers(seat,p,j,prior):
			var before:Array=g.bank(seat);var site:=_settlement_plot(seat,j,id)
			if site<0:continue
			_paid_civic(seat,"frontier_settlement",site,before,g.SETTLEMENT_SPEC.cost)
			settlement_ai_events.append({"tick":g.ticks,"seat":seat,"kind":"paid_foundation","site":site,"flag":j,"worker":id,"before":before,"after":g.bank(seat),"reserve":ordinary.goal.duplicate(),"visible_stock":visible_amount});return true
	return false
func _economy(seat:int,p:Dictionary)->void:
	if not _selected(seat):return
	var g=match_state;var prior:Dictionary={}
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id];prior[id]=[a.mode,a.job,a.goal,a.cargo,a.work]
	var before:Array=g.bank(seat)
	super._economy(seat,p)
	if before!=g.bank(seat):return
	_settlement_tick(seat,p,prior)
