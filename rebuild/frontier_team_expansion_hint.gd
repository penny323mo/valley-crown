extends RefCounted
## Optional fifth-barracks site for the Team view. This guide never reserves a
## cell, sets visibility or invokes the order API. The real tap still builds
## through the existing open-ground rules.
const MatchModel=preload("res://frontier_team_match.gd")
const KIND:="barracks"
const LOCAL_RADIUS:=14

func anchor(sim,seat:int)->Vector2i:
	return sim.map.rotate(Vector2i(49,-3) if sim.map.hex else Vector2i(29,-5),seat)

func show_for(sim,seat:int,picked:Array,can_see:Callable)->bool:
	if not sim._can_order(seat):return false
	var finished:=0
	for s in sim.sites:
		if s.owner==seat and s.done:finished+=1
	if finished<4:return false
	var costs:Array=MatchModel.BUILD[KIND].cost
	var bank:Array=sim.bank(seat)
	for i in costs.size():
		if bank[i]<costs[i]:return false
	var center:=anchor(sim,seat)
	# A touch at the center must use build_open, not be caught by the older
	# suggested-yard snap, even if the older yard was already built.
	for p in sim.map.seats[seat].yards:
		if sim.map.distance(p-center)<=sim.map.yard_radius:return false
	for flag in sim.outposts:
		if sim.map.distance(center-flag.pos)<=sim.map.yard_radius+2:return false
	for player in sim.players:
		if sim.map.distance(center-player.entry)<=sim.map.yard_radius+1:return false
	var foundation:Array=sim.site_footprint(KIND,center)
	for p in foundation:
		if not can_see.call(p) or not sim._free(p):return false
	for actor in sim.people.values():
		if actor.hp>0.0 and actor.pos in foundation:return false
	# Interior and boundary must both be known. Never look up an unseen
	# boundary tile, even if the map geometry might mark it permanently solid.
	var rim:Array=[]
	for p in sim.site_contact(KIND,center):
		if not can_see.call(p):return false
		if sim._free(p):rim.append(p)
	if rim.is_empty():return false
	# A fully visible bypass connecting every free boundary cell proves no
	# previously connected route can be severed by occupying the foundation.
	# No search, query or mutation of unseen dynamic blockers is needed.
	var known:=local_reach(sim,center,rim[0],foundation,can_see)
	if not rim.all(func(p):return known.has(p)):return false
	# If a fixed pile's collection ring touches this foundation, at least
	# one path-connected stock approach must survive. Ignore ownership and
	# exhaustion here, so a hidden opponent's stock state cannot affect it.
	for template in sim.map.seats:
		for stock in template.resources:
			if not foundation.any(func(p):return sim.map.distance(p-stock.cell)<=3):continue
			if not sim.map.area(stock.cell,3).any(func(p):return known.has(p)):return false
	for id in picked:
		var worker:Dictionary=sim._actor(seat,id,true)
		if not worker.is_empty() and worker.mode!="build" and known.has(worker.pos):
			if worker.cargo<=0 or known.has(sim._deposit_target(worker)):return true
	return false

func local_reach(sim,center:Vector2i,start:Vector2i,excluded:Array,can_see:Callable)->Dictionary:
	var known:Dictionary={start:true}
	var visited:Dictionary={start:true}
	for p in excluded:visited[p]=true
	var queue:Array[Vector2i]=[start]
	var dirs:Array=MatchModel.Layout.HEX_DIRS if sim.map.hex else MatchModel.Layout.SQUARE_DIRS
	var idx:=0
	while idx<queue.size():
		var at:=queue[idx]
		idx+=1
		for dir in dirs:
			var p:Vector2i=at+dir
			if visited.has(p):continue
			visited[p]=true
			if sim.map.distance(p-center)>LOCAL_RADIUS or not can_see.call(p) or not sim._free(p):continue
			known[p]=true
			queue.append(p)
	return known
