extends SceneTree
const Match=preload("res://frontier_team_match.gd")

func _initialize():call_deferred("run")

func clear_sector_candidate(g:RefCounted)->Dictionary:
	var base:Dictionary=g.players[0]
	var rival:int=2 if g.players.size()==4 else 3
	var foe:int=g.players[rival].troop_ids[0]
	for p in g.map.area(base.entry,10):
		if g.map.distance(p-base.entry)!=10 or not g._visible(0,p):continue
		if g.players.any(func(s):return g.map.distance(p-s.entry)<=g.map.yard_radius+1):continue
		if g.outposts.any(func(s):return g.map.distance(p-s.pos)<=g.map.yard_radius+2):continue
		if g.map.seats[0].yards.any(func(y):return g.map.distance(p-y)<=g.map.yard_radius):continue
		var footprint:Array=g.site_footprint("barracks",p)
		if not footprint.all(func(c):return g._free(c)):continue
		var hidden:Array=footprint.filter(func(c):return not g._visible(0,c))
		if hidden.is_empty():continue
		var ring:Array=g.site_contact("barracks",p)
		# Test-only reversible analysis of neutral route; no change survives this
		# selection or stands in for any build/order under test.
		for c in footprint:g.blockers[c]=true
		var viable:bool=g._open_routes_survive(base.entry) and not g._search(base.entry,ring).is_empty()
		for c in footprint:g.blockers.erase(c)
		if not viable:continue
		for edge in hidden:
			if not g._search(g.people[foe].pos,[edge]).is_empty():
				return {"center":p,"edge":edge,"footprint":footprint,"rival":rival,"foe":foe}
	return {}

func fixture(count:int)->RefCounted:
	var g:=Match.new()
	assert(g.setup(count))
	# Park workers with real orders so default foraging doesn't unexpectedly
	# scout our chosen fringe while the rival walks across the map.
	for id in g.players[0].worker_ids:
		assert(g.order_move(0,id,g.players[0].entry))
	return g

func denied(g:RefCounted,case_data:Dictionary,should_occupy:bool):
	var mask:Array=case_data.footprint
	assert(g._visible(0,case_data.center))
	assert(not g._visible(0,case_data.edge))
	assert(g.people.values().any(func(a):return a.hp>0 and a.pos in mask)==should_occupy)
	var bank:Array=g.bank(0)
	var sites:int=g.sites.size()
	var blockers:Dictionary=g.blockers.duplicate()
	var builder:int=g.players[0].worker_ids[0]
	assert(not g.build_open(0,builder,"barracks",case_data.center))
	assert(g.bank(0)==bank and g.sites.size()==sites and g.blockers==blockers)
	print("FOOTPRINT_FOG_DENIAL ",JSON.stringify({"count":g.players.size(),"center":str(case_data.center),"hidden_edge":str(case_data.edge),"occupied":should_occupy,"bank":bank,"sites":sites,"blocked":blockers.size()}))

func run_case(count:int):
	var empty:=fixture(count)
	var occupied:=fixture(count)
	var spec:=clear_sector_candidate(empty)
	assert(not spec.is_empty(),"No actual center-visible, boundary-hidden plot")
	assert(occupied.order_move(spec.rival,spec.foe,spec.edge))
	for _i in 450:
		if occupied.people[spec.foe].pos==spec.edge:break
		empty.advance_ticks()
		occupied.advance_ticks()
	assert(occupied.people[spec.foe].pos==spec.edge)
	assert(empty.bank(0)==occupied.bank(0) and empty.ticks==occupied.ticks)
	denied(empty,spec,false)
	denied(occupied,spec,true)
	# Same real plot and state succeeds only after authentic own vision.
	var scout:int=empty.players[0].troop_ids[0]
	assert(empty.order_move(0,scout,spec.center))
	for _i in 100:
		if spec.footprint.all(func(c):return empty._visible(0,c)) and not empty.people[scout].pos in spec.footprint:break
		empty.advance_ticks()
	assert(spec.footprint.all(func(c):return empty._visible(0,c)))
	assert(not empty.people[scout].pos in spec.footprint)
	# Redirect the scout onto its current visible spot to keep him off the
	# future construction area; real move API only.
	assert(empty.order_move(0,scout,empty.people[scout].pos))
	var before:int=empty.bank(0)[1]
	var worker:int=empty.players[0].worker_ids[0]
	assert(empty.build_open(0,worker,"barracks",spec.center))
	assert(before-empty.bank(0)[1]==70)
	var site:Dictionary=empty.sites[empty.people[worker].job]
	for _i in 500:
		if site.done:break
		empty.advance_ticks()
	assert(site.done)
	print("FOOTPRINT_FOG_SCOUT_POSITIVE ",JSON.stringify({"count":count,"center":str(spec.center),"scout":str(empty.people[scout].pos),"paid":70,"done":site.done}))

func run():
	for count in [4,6]:run_case(count)
	print("FOOTPRINT_FOG_CONTRACT_PASS")
	quit()

