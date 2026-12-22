extends SceneTree
const Match=preload("res://frontier_team_match.gd")
const TEAM_SEATS=[4,6]
var failures:=0
var checks:=0

func _initialize():call_deferred("run")

func need(ok:bool,label:String)->bool:
	checks+=1
	if not ok:
		failures+=1
		printerr("FOOTPRINT_FOG_FAIL ",label)
	return ok

func clear_sector_candidate(g:RefCounted)->Dictionary:
	var base:Dictionary=g.players[0]
	@warning_ignore("integer_division")
	var rival:int=g.players.size()/2
	var foe:int=g.players[rival].troop_ids[0]
	# The old radius-10 shell is inside the rounded home survey. Search its
	# actual legal sight perimeter instead, never modifying the vision map.
	for p in g.map.area(base.keep,24):
		if g.map.distance(p-base.entry)<=10 or not g._visible(0,p):continue
		if g.players.any(func(s):return g.map.distance(p-s.entry)<=g.map.yard_radius+1):continue
		if g.outposts.any(func(s):return g.map.distance(p-s.pos)<=g.map.yard_radius+2):continue
		if g.map.seats[0].yards.any(func(y):return g.map.distance(p-y)<=g.map.yard_radius):continue
		var footprint:Array=g.site_footprint("barracks",p)
		if not footprint.all(func(c):return g._free(c)):continue
		var hidden:Array=footprint.filter(func(c):return not g._visible(0,c))
		if hidden.is_empty():continue
		var ring:Array=g.site_contact("barracks",p)
		# Test-only reversible preflight. No obstacle is present during any
		# tested movement, order, sight or actual construction operation.
		for c in footprint:g.blockers[c]=true
		var viable:bool=g._open_routes_survive(base.entry,0) and not g._search(base.entry,ring).is_empty()
		for c in footprint:g.blockers.erase(c)
		if not viable:continue
		var scout_rim:Array=ring.filter(func(q):
			return g._free(q) and footprint.all(func(c):return g.map.distance(q-c)<=8))
		var scout_path:Dictionary=g._search(base.entry,scout_rim)
		if scout_path.is_empty():continue
		for edge in hidden:
			if not g._search(g.people[foe].pos,[edge]).is_empty():
				return {"center":p,"edge":edge,"footprint":footprint,"rival":rival,"foe":foe,"scout_stop":scout_path.goal}
	return {}

func fixture(count:int)->RefCounted:
	var g:=Match.new()
	if not need(g.setup(count),"map setup"):return null
	# Stop allied foragers from accidentally revealing our fringe. Use only
	# normal movement orders, never insert an actor or modify a sight grid.
	for ally in g.players:
		if not g.allied(ally.seat,0):continue
		for id in ally.worker_ids:
			if not need(g.order_move(ally.seat,id,ally.entry),"park allied worker"):return null
	return g

func denied(g:RefCounted,spec:Dictionary,should_occupy:bool)->bool:
	var mask:Array=spec.footprint
	if not need(g._visible(0,spec.center),"actual center is currently visible"):return false
	if not need(not g._visible(0,spec.edge),"actual footprint edge is currently hidden"):return false
	if not need(g.people.values().any(func(a):return a.hp>0 and a.pos in mask)==should_occupy,"expected physical occupancy"):return false
	var bank:Array=g.bank(0).duplicate()
	var sites:int=g.sites.size()
	var blockers:Dictionary=g.blockers.duplicate()
	var worker:int=g.players[0].worker_ids[0]
	if not need(not g.build_open(0,worker,"barracks",spec.center),"must reject the partly hidden footprint"):return false
	if not need(g.bank(0)==bank and g.sites.size()==sites and g.blockers==blockers,"denial has no side effects"):return false
	print("FOOTPRINT_FOG_DENIAL ",JSON.stringify({"count":g.players.size(),"center":str(spec.center),"edge":str(spec.edge),"occupied":should_occupy,"bank":bank,"tick":g.ticks}))
	return true

func run_case(count:int):
	var empty:=fixture(count)
	var occupied:=fixture(count)
	if empty==null or occupied==null:return
	var spec:=clear_sector_candidate(empty)
	if not need(not spec.is_empty(),"real visible-center/hidden-edge plot for %d seats"%count):return
	if not need(occupied.order_move(spec.rival,spec.foe,spec.edge),"actual hostile movement order"):return
	for _i in 650:
		if occupied.people[spec.foe].pos==spec.edge:break
		empty.advance_ticks()
		occupied.advance_ticks()
	if not need(occupied.people[spec.foe].pos==spec.edge,"hostile arrives on hidden footprint edge"):return
	if not need(empty.bank(0)==occupied.bank(0) and empty.ticks==occupied.ticks,"both worlds match treasury and clock"):return
	# Evaluate both, even if one fails.
	var empty_rejected:=denied(empty,spec,false)
	var hidden_rejected:=denied(occupied,spec,true)
	if not empty_rejected or not hidden_rejected:return
	var scout:int=empty.players[0].troop_ids[0]
	if not need(empty.order_move(0,scout,spec.scout_stop),"own scout normal movement order"):return
	for _i in 160:
		if empty.people[scout].pos==spec.scout_stop:break
		empty.advance_ticks()
	if not need(empty.people[scout].pos==spec.scout_stop and spec.scout_stop not in spec.footprint,"scout reaches offset observation spot"):return
	if not need(spec.footprint.all(func(c):return empty._visible(0,c)),"scout genuinely reveals the whole plot"):return
	if not need(not empty.people.values().any(func(a):return a.hp>0 and a.pos in spec.footprint),"scout and all other actors still outside plot"):return
	var before:int=empty.bank(0)[1]
	var worker:int=empty.players[0].worker_ids[0]
	if not need(empty.build_open(0,worker,"barracks",spec.center),"same plot is now buildable"):return
	if not need(before-empty.bank(0)[1]==70 and empty.sites.size()==1,"actual exact payment, one foundation"):return
	var site:Dictionary=empty.sites[0]
	for _i in 500:
		if site.done:break
		empty.advance_ticks()
	if not need(site.done,"normal builder completes same plot"):return
	print("FOOTPRINT_FOG_SCOUT_POSITIVE ",JSON.stringify({"count":count,"center":str(spec.center),"scout":str(empty.people[scout].pos),"paid":70,"done":site.done,"tick":empty.ticks}))

func run():
	for count in TEAM_SEATS:run_case(count)
	print("FOOTPRINT_FOG ",checks-failures,"/",checks)
	if failures!=0:
		quit(1)
		return
	print("FOOTPRINT_FOG_CONTRACT_PASS")
	quit(0)
