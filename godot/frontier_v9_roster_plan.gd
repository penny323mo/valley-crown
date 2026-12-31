extends RefCounted
## Independent source plan from actual recovered V9 map and role masks.
## No actor, visibility, terrain or economy mutation.
const M=preload("res://frontier_map_layout.gd")
const Open=preload("res://frontier_v9_openlands_lab.gd")
const Foot=preload("res://frontier_team_role_occupancy.gd")
const Team=preload("res://frontier_team_match.gd")
const PLAN_ID:="v9_dispersed_roster_plan_v1"
const JOBS:=[0,0,1,4,2,5,3]
const MIN_SPACING:=2.75
const MAX_ENTRY_ROUTE_DELTA:=5
const SEARCH_BUDGET:=250000
const ORIGINAL:={2:M.VALLEY_ESTATES_LAYOUT,4:M.VALLEY_ESTATES_SQUARE_LAYOUT,6:M.VALLEY_ESTATES_HEX_LAYOUT}

static func _supported(m)->bool:
	return m.player_count in [2,4,6] and m.profile_id=="stronghold" and m.resource_profile=="belt" and m.landscape_profile=="plain" and m.resource_pattern==0 and ((m.get_script()==M and ORIGINAL.get(m.player_count,"")==m.mirror_layout_id) or (m.get_script()==Open and Open.OPENLANDS_IDS.get(m.player_count,"")==m.mirror_layout_id))

static func _contacts(m,seat:int,job:int)->Dictionary:
	# Reverse ordinary grid step metric, within the actual legal home domain.
	var district:Dictionary=m.district_cells[seat]
	var pivot:Vector2i=m.seats[seat].resources[job].cell
	var d:Dictionary={}
	var queue:Array[Vector2i]=[]
	for p:Vector2i in m.area(pivot,3):
		if district.has(p) and m.can_walk(p):d[p]=0;queue.append(p)
	var dirs:Array=M.HEX_DIRS if m.hex else M.SQUARE_DIRS
	var cur:=0
	while cur<queue.size():
		var p:Vector2i=queue[cur];cur+=1
		for offset:Vector2i in dirs:
			var q:=p+offset
			if d.has(q) or not district.has(q) or not m.can_walk(q):continue
			d[q]=d[p]+1;queue.append(q)
	return d

static func _reserved(m,seat:int)->Dictionary:
	var reserved:Dictionary={}
	for kind:String in ["barracks","stable"]:
		var cells:Array[Vector2i]=Foot.cells(m,kind,true,false,Team.VALLEY_COMPACT_HALL_COMBAT)
		for center:Vector2i in m.seats[seat].yards:
			for offset:Vector2i in cells:reserved[center+offset]=true
	# Preserve main and independent route centerline for immediate traffic.
	for lane:Array in m.artery_paths[seat]:
		for p:Vector2i in lane:reserved[p]=true
	return reserved

static func _valid(m,local:Vector2i,reserved:Array)->bool:
	for seat:int in m.player_count:
		var p:Vector2i=m.seats[seat].keep+m.seat_local(local,seat)
		if p==m.seats[seat].entry or not m.district_cells[seat].has(p) or not m.can_walk(p) or reserved[seat].has(p):return false
	return true

static func _score(m,local:Vector2i,role:int,baseline:int,contact:int)->float:
	var w:Vector2=m.world_position(local,1.)
	if role==7:return w.distance_squared_to(Vector2(-10.,-1.5))
	if role==8:return w.distance_squared_to(Vector2(-6.5,2.))
	return 6.*absf(float(contact-baseline))+.20*w.distance_squared_to(Vector2(-8.,0.))

static func _fill(m,order:Array,opts:Array,chosen:Dictionary,depth:int,budget:Array)->bool:
	if depth==order.size():return true
	if budget[0]<=0:return false
	var role:int=order[depth]
	for p:Vector2i in opts[role]:
		budget[0]-=1
		if budget[0]<=0:return false
		var w:Vector2=m.world_position(p,1.)
		var okay:=true
		for q:Vector2i in chosen.values():
			if w.distance_squared_to(m.world_position(q,1.))<MIN_SPACING*MIN_SPACING-.0001:okay=false;break
		if not okay:continue
		chosen[role]=p
		if _fill(m,order,opts,chosen,depth+1,budget):return true
		chosen.erase(role)
	return false

static func plan(m)->Dictionary:
	if not _supported(m):return {}
	var reserved:Array=[]
	for seat:int in m.player_count:reserved.append(_reserved(m,seat))
	var candidates:Array[Vector2i]=[]
	for y:int in range(-12,13):
		for x:int in range(-19,0):
			var local:=Vector2i(x,y)
			var w:Vector2=m.world_position(local,1.)
			if w.x< -16. or w.x> -4. or absf(w.y)>10.:continue
			if _valid(m,local,reserved):candidates.append(local)
	if candidates.size()<9:return {}
	var caches:Dictionary={};var baseline:Dictionary={}
	for job:int in JOBS:
		if caches.has(job):continue
		var rows:Array=[];var steps:Array=[]
		for seat:int in m.player_count:
			var d:=_contacts(m,seat,job)
			var entry:Vector2i=m.seats[seat].entry
			if not d.has(entry):return {}
			rows.append(d);steps.append(d[entry])
		if not steps.all(func(v):return v==steps[0]):return {}
		caches[job]=rows;baseline[job]=steps[0]
	var opts:Array=[]
	var scores:Array=[]
	for role:int in 9:
		var valid:Array[Vector2i]=[];var score:Dictionary={}
		for local:Vector2i in candidates:
			var distance_steps:int=0;var entry_steps:int=0
			if role<7:
				var job:int=JOBS[role]
				var all:Array=caches[job];entry_steps=baseline[job]
				var okay:=true
				var first:=-1
				for seat:int in m.player_count:
					var q:Vector2i=m.seats[seat].keep+m.seat_local(local,seat)
					if not all[seat].has(q):okay=false;break
					var d:int=all[seat][q]
					if absi(d-entry_steps)>MAX_ENTRY_ROUTE_DELTA or (first>=0 and d!=first):okay=false;break
					first=d
				if not okay:continue
				distance_steps=first
			valid.append(local);score[local]=_score(m,local,role,entry_steps,distance_steps)
		valid.sort_custom(func(a:Vector2i,b:Vector2i):return score[a]<score[b] if not is_equal_approx(score[a],score[b]) else (a.x<b.x if a.x!=b.x else a.y<b.y))
		if valid.is_empty():return {}
		opts.append(valid);scores.append(score)
	var order:Array=range(9)
	order.sort_custom(func(a,b):return opts[a].size()<opts[b].size() if opts[a].size()!=opts[b].size() else a<b)
	var chosen:Dictionary={}
	if not _fill(m,order,opts,chosen,0,[SEARCH_BUDGET]):return {}
	var local_positions:Array[Vector2i]=[]
	var by_seat:Array=[]
	var route_steps:Array=[]
	for role:int in 9:local_positions.append(chosen[role])
	for seat:int in m.player_count:
		var positions:Array[Vector2i]=[];var distances:Array=[]
		for role:int in 9:
			var p:Vector2i=m.seats[seat].keep+m.seat_local(local_positions[role],seat)
			positions.append(p)
			if role<7:distances.append(caches[JOBS[role]][seat][p])
		by_seat.append(positions);route_steps.append(distances)
	return {"plan_id":PLAN_ID,"local":local_positions,"seats":by_seat,"district_steps":route_steps,"entry_steps":JOBS.map(func(job):return baseline[job]),"eligible_candidates":candidates.size(),"role_candidates":opts.map(func(a):return a.size())}
