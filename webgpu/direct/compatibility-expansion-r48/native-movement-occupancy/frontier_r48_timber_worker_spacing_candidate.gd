extends "res://frontier_v17_civic_crossroads_timber_match.gd"
## R48 source-only private 4P Timber model. Never replace the existing V17
## script: its exact identity is part of legacy saves and route admission.
const SPACING_ID:="vc-r48-timber-home-worker-spacing/1"
const MAX_REJOIN_STEPS:=4
var spacing_requested:=false

func setup_candidate()->bool:
	# Separate explicit constructor entry; no old title or slot calls this.
	spacing_requested=true
	var ready:bool=super.setup(4,"grand_estates_realm","stronghold","belt","plain",VALLEY_COMPACT_HALL_COMBAT,0,OPEN_MODEL_PROFILE,OPEN_MODEL_IDS[4])
	if not ready:spacing_requested=false
	return ready

func spacing_scope()->bool:
	return spacing_requested and open_ready and open_identity==OPEN_MODEL_IDS[4] and players.size()==4 and not map.hex and roster_enabled()

func _spacing_home_seek(a:Dictionary,node:int)->bool:
	return spacing_requested and not map.hex and a.kind=="worker" and _home_gather_route_seat(a,node)>=0 and not stock[node].has("farm_site") and not stock[node].has("woodlot_site")

func _friendly_taken(a:Dictionary,include_goals:bool)->Dictionary:
	var result:Dictionary={}
	for other:Dictionary in people.values():
		# No unseen enemy location probing or enemy influence on routing.
		if other.id==a.id or other.hp<=0.0 or other.seat!=a.seat:continue
		result[other.pos]=true
		if include_goals and other.mode=="gather" and other.phase=="seek":result[other.goal]=true
	return result

func gather(seat:int,id:int,node:int)->bool:
	# The existing native route checks, payment/cargo restrictions and
	# initial job assignment execute first, unchanged.
	if not super.gather(seat,id,node):return false
	var a:Dictionary=people[id]
	if not _spacing_home_seek(a,node):return true
	var taken:Dictionary=_friendly_taken(a,true)
	if not taken.has(a.goal):return true
	# Choose another native legal harvest contact of the SAME source using
	# the existing rotated BFS; no cost, resource or work-clock mutation.
	var contacts:Array=map.area(stock[node].pos,3).filter(func(c):return not taken.has(c))
	var found:Dictionary=_search(a.pos,contacts,_home_gather_route_seat(a,node))
	if not found.is_empty():
		_keep_path(a,found,false)
	# No hard occupancy barrier: saturated geometry retains old route.
	return true

func _spacing_detour(a:Dictionary,taken:Dictionary)->Array[Vector2i]:
	var original:Array=a.path
	var cursor:int=a.cursor
	var dirs:Array[Vector2i]=[]
	for d:Vector2i in Layout.SQUARE_DIRS:dirs.append(map.seat_local(d,a.seat))
	# Only a same-length splice into the next ≤4 cells is allowed. Therefore
	# each successful movement consumes original route distance: no wait
	# counters, no cycles, no increase of path length, no global replanning.
	var max_steps:int=mini(MAX_REJOIN_STEPS,original.size()-cursor)
	for steps:int in range(2,max_steps+1):
		var rejoin:Vector2i=original[cursor+steps-1]
		if taken.has(rejoin) or not _free(rejoin):continue
		var queue:Array=[{"at":a.pos,"path":[]}]
		var seen:Dictionary={a.pos:true}
		var head:=0
		while head<queue.size():
			var row:Dictionary=queue[head];head+=1
			if row.path.size()>=steps:continue
			for d:Vector2i in dirs:
				var next:Vector2i=row.at+d
				if seen.has(next) or taken.has(next) or not _free(next):continue
				var path:Array=row.path.duplicate();path.append(next)
				if map.distance(next-rejoin)>steps-path.size():continue
				if next==rejoin and path.size()==steps:
					var replacement:Array[Vector2i]=[]
					replacement.assign(path)
					return replacement
				seen[next]=true
				queue.append({"at":next,"path":path})
	return []

func _walk(a:Dictionary,speed:float)->bool:
	# Limit this experiment strictly to native home-stock seeking.
	# Delivery (single exact entry), military formation, attack, building,
	# repair, neutral logistics and all other modes retain exact legacy rules.
	if spacing_scope() and a.mode=="gather" and a.phase=="seek" and _spacing_home_seek(a,a.job) and a.pos!=a.goal and a.cursor<a.path.size() and a.pace+speed*DT>=1.0-0.00001:
		var taken:Dictionary=_friendly_taken(a,false)
		if taken.has(a.path[a.cursor]):
			# The last occupied contact may be shared across distinct home
			# stock circles. Prefer the current cell if it is already a
			# legal contact of this very stock and no other owned actor is
			# on it. Do not invent adjacent delivery or remote harvesting.
			if a.cursor==a.path.size()-1 and not taken.has(a.pos) and _free(a.pos) and a.pos in map.area(stock[a.job].pos,3):
				_keep_path(a,{"goal":a.pos,"cells":[]},false)
				return super._walk(a,speed)
			var replacement:Array[Vector2i]=_spacing_detour(a,taken)
			if not replacement.is_empty():
				# Same path count, unchanged cursor, pace, goal and legal
				# orthogonal native movement. Never shift rendered coordinates.
				for i:int in replacement.size():a.path[a.cursor+i]=replacement[i]
	return super._walk(a,speed)
