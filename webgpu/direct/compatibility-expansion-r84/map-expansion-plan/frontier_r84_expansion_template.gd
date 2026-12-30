extends RefCounted
## Developer-only generation-time mixed estate layout candidate.
## Never binds to runtime, save, input, map identity or build approval.
## Consumes initialized exact native geometry without mutating it. Returns
## optional suggested plots, not a whitelist or placement restriction.
const PROGRAM=[["farm",Vector2i(-12,-19)],["farm",Vector2i(-10,20)],["housing",Vector2i(1,-20)],["stable",Vector2i(-19,-18)],["barracks",Vector2i(-21,15)],["market",Vector2i(6,20)],["housing",Vector2i(11,-17)],["housing",Vector2i(12,14)],["housing",Vector2i(19,-19)],["housing",Vector2i(22,-8)],["woodlot",Vector2i(22,2)]]
const PER_ROLE_TRIAL_LIMIT:=256
const MAX_LOCAL_RADIUS:=44
const LOCAL_MIN:=8
const LOCAL_MAX:=36
func _world(g,seat:int,local:Vector2i)->Vector2i:
	return g.players[seat].keep+g.map.seat_local(local,seat)
func _depth(g,entry:Vector2i,domain:Dictionary,excluded:Dictionary)->Dictionary:
	if not domain.has(entry) or excluded.has(entry):return {}
	var depth:Dictionary={entry:0}
	var queue:Array[Vector2i]=[entry]
	var next:=0
	var dirs:Array=g.map.HEX_DIRS if g.map.hex else g.map.SQUARE_DIRS
	while next<queue.size():
		var p:Vector2i=queue[next];next+=1
		for step:Vector2i in dirs:
			var q:Vector2i=p+step
			if domain.has(q) and not excluded.has(q) and not depth.has(q):
				depth[q]=depth[p]+1;queue.append(q)
	return depth
func _nearest(depth:Dictionary,points:Array)->int:
	var shortest:=2147483647
	for p:Vector2i in points:
		if depth.has(p):shortest=mini(shortest,int(depth[p]))
	return -1 if shortest==2147483647 else shortest
func _stock_steps(g,seat:int,depth:Dictionary)->Array:
	var results:Array=[]
	for id:int in g.players[seat].stocks:
		results.append(_nearest(depth,g.map.area(g.stock[id].pos,3)))
	return results
func _candidate(g,local:Vector2i,kind:String,base:Array,used:Array,buffer:Array,opening:Array,baseline:Array,planned:Array)->Array:
	var proposal:Array=[]
	for seat:int in g.players.size():
		var center:Vector2i=_world(g,seat,local)
		var e:Vector2i=g.players[seat].entry
		if g.map.distance(center-e)<LOCAL_MIN or g.map.distance(center-e)>LOCAL_MAX:return []
		if g.outposts.any(func(f):return g.map.distance(center-f.pos)<=g.map.yard_radius+2):return []
		var footprint:Array[Vector2i]=g.site_footprint(kind,center)
		if footprint.any(func(q):return not base[seat].has(q) or used[seat].has(q) or opening[seat].has(q) or g.map.artery_cells.has(q) or g.live_flag_stock_at(q)):return []
		if not g._clears_home_drive(g.players[seat],footprint):return []
		var halo:Dictionary={}
		for q:Vector2i in footprint:
			for p:Vector2i in g.map.area(q,1):
				if not base[seat].has(p) or used[seat].has(p) or buffer[seat].has(p):return []
				halo[p]=true
		var after:Dictionary=used[seat].duplicate()
		for p:Vector2i in footprint:after[p]=true
		var depth:=_depth(g,e,base[seat],after)
		if depth.size()!=base[seat].size()-after.size():return []
		var routes:=_stock_steps(g,seat,depth)
		for i:int in routes.size():
			if routes[i]<0 or routes[i]>int(baseline[seat][i])+2:return []
		var minimum:int=2 if kind=="farm" else 1
		if g.site_contact(kind,center).filter(func(c):return depth.has(c)).size()<minimum:return []
		for previous:Dictionary in planned:
			var old_center:Vector2i=_world(g,seat,previous.local)
			var old_min:int=2 if previous.kind=="farm" else 1
			if g.site_contact(previous.kind,old_center).filter(func(c):return depth.has(c)).size()<old_min:return []
		proposal.append({"used":after,"halo":halo,"center":center,"routes":routes,"remaining":depth.size()})
	return proposal
func plan(g)->Dictionary:
	# Generator only, exact initialized opening model, no ongoing matches.
	if g==null or g.players.size() not in [2,4,6] or g.ticks!=0 or not g.openlands_enabled() or not g.roster_enabled():return {"ok":false,"reason":"exact fresh native generator scope required"}
	var base:Array=[];var used:Array=[];var buffer:Array=[];var opening:Array=[];var baseline:Array=[]
	for seat:int in g.players.size():
		var domain:Dictionary={}
		var old_pad:Dictionary={}
		for c:Vector2i in g.map.seats[seat].yards:
			for p:Vector2i in g.map.area(c,g.map.yard_radius):old_pad[p]=true
		for q:Vector2i in g.map.district_cells[seat]:
			if g._free(q) and not old_pad.has(q):domain[q]=true
		var d:=_depth(g,g.players[seat].entry,domain,{})
		if d.size()!=domain.size():return {"ok":false,"reason":"original pad capacity disconnected","seat":seat}
		var stock_routes:=_stock_steps(g,seat,d)
		if stock_routes.any(func(x):return int(x)<0):return {"ok":false,"reason":"original stock service unavailable","seat":seat}
		var own_open:Dictionary={}
		for id:int in g.players[seat].worker_ids+g.players[seat].troop_ids:
			if g.people[id].hp>0.:own_open[g.people[id].pos]=true
		base.append(domain);used.append({});buffer.append({});opening.append(own_open);baseline.append(stock_routes)
	var planned:Array=[]
	for spec:Array in PROGRAM:
		var kind:String=spec[0]
		var target:Vector2i=spec[1]
		var options:Array[Vector2i]=[]
		for local:Vector2i in g.map.area(Vector2i.ZERO,MAX_LOCAL_RADIUS):
			var plausible:=true
			for seat:int in g.players.size():
				var c:Vector2i=_world(g,seat,local)
				if not base[seat].has(c) or used[seat].has(c) or buffer[seat].has(c):plausible=false;break
			if plausible:options.append(local)
		options.sort_custom(func(a:Vector2i,b:Vector2i):
			var x:int=g.map.distance(a-target);var y:int=g.map.distance(b-target)
			if x!=y:return x<y
			return a.x<b.x if a.x!=b.x else a.y<b.y)
		var found:=false
		for i:int in mini(PER_ROLE_TRIAL_LIMIT,options.size()):
			var p:Vector2i=options[i]
			var trial:=_candidate(g,p,kind,base,used,buffer,opening,baseline,planned)
			if trial.is_empty():continue
			for seat:int in g.players.size():
				used[seat]=trial[seat].used
				buffer[seat].merge(trial[seat].halo,true)
			planned.append({"kind":kind,"local":p,"seats":trial.map(func(r):return {"center":r.center,"routes":r.routes,"remaining":r.remaining})})
			found=true;break
		if not found:return {"ok":false,"reason":"no complete bounded symmetric mixed estate","failed_kind":kind,"partial":planned}
	# Whole-world physical flood once, in developer generator only.
	var all_domain:Dictionary={}
	for y:int in range(-g.map.radius+1,g.map.radius):
		for x:int in range(-g.map.radius+1,g.map.radius):
			var q:=Vector2i(x,y)
			if g._free(q):all_domain[q]=true
	var exclusions:Dictionary={}
	for seat:int in g.players.size():
		exclusions.merge(used[seat],true)
		for c:Vector2i in g.map.seats[seat].yards:
			for q:Vector2i in g.map.area(c,g.map.yard_radius):
				if all_domain.has(q):exclusions[q]=true
	if exclusions.keys().any(func(c):return g.map.artery_cells.has(c)):return {"ok":false,"reason":"artery mask conflict"}
	var world_depth:=_depth(g,g.players[0].entry,all_domain,exclusions)
	if world_depth.size()!=all_domain.size()-exclusions.size():return {"ok":false,"reason":"whole-world disconnected"}
	for f:Dictionary in g.outposts:
		if not world_depth.has(f.pos):return {"ok":false,"reason":"neutral objective disconnected"}
	for row:Dictionary in g.stock:
		if row.left<=0:continue
		if _nearest(world_depth,g.map.area(row.pos,3))<0:return {"ok":false,"reason":"live stock disconnected"}
	return {"ok":true,"scope":"suggested geometry only; no paid building legality","placements":planned,"baseline_supply":baseline,"world_connected":world_depth.size()}
