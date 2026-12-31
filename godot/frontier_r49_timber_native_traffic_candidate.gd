extends "res://frontier_v17_civic_crossroads_timber_match.gd"
## Native same-seat traffic candidate, not active in any existing export.
const TRAFFIC_ID:="vc-r49-timber-native-traffic/1"
const REJOIN_LOOKAHEAD:=8
const REJOIN_EXTRA:=4
const CONTACT_SEARCH:=12
const MAX_REPLANS:=4
const RETRY_SPACING:=3
const HOLD_STREAK:=12
const IDLE_YIELD_COOLDOWN:=20
const TRACE_LIMIT:=1200
var traffic_requested:=false
var traffic_states:Dictionary={}
var traffic_idle_yields:Dictionary={}
var traffic_counts:Dictionary={}
var traffic_trace_enabled:=false
var traffic_events:Array=[]

func _reset_traffic():
	traffic_states.clear();traffic_idle_yields.clear();traffic_counts.clear();traffic_events.clear()

func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
	# Ordinary inherited API never silently enables the new policy.
	traffic_requested=false;_reset_traffic()
	return super.setup(count,profile,map_profile,resource_profile,landscape_profile,requested_settlement,map_pattern,requested_development,requested_layout_identity)

func setup_candidate()->bool:
	traffic_requested=true;_reset_traffic()
	var ready:bool=super.setup(4,"grand_estates_realm","stronghold","belt","plain",VALLEY_COMPACT_HALL_COMBAT,0,OPEN_MODEL_PROFILE,OPEN_MODEL_IDS[4])
	if not ready:traffic_requested=false
	return ready

func traffic_scope()->bool:
	return traffic_requested and open_ready and open_identity==OPEN_MODEL_IDS[4] and players.size()==4 and not map.hex and roster_enabled()

func _keep_path(a:Dictionary,found:Dictionary,new_command:bool=true)->bool:
	var accepted:bool=super._keep_path(a,found,new_command)
	if accepted and new_command:traffic_states.erase(a.id)
	return accepted

func _owned_traffic_ids(seat:int)->Array:
	if seat<0 or seat>=players.size():return []
	var ids:Array=players[seat].worker_ids+players[seat].troop_ids
	ids.sort()
	return ids

func _owned_traffic_cells(a:Dictionary,include_goals:bool=false)->Dictionary:
	# No scan or decision using an opponent (or any other seat), including
	# invisible opponent positions. IDs belong to the native own roster.
	var occupied:Dictionary={}
	for id:int in _owned_traffic_ids(a.seat):
		if id==a.id or not people.has(id):continue
		var other:Dictionary=people[id]
		if other.hp<=0.0 or other.seat!=a.seat:continue
		if not occupied.has(other.pos):occupied[other.pos]=id
		if include_goals and other.mode!="idle" and not occupied.has(other.goal):occupied[other.goal]=id
	return occupied

# Ordinary clear steps only need to know whether this one cell contains
# another living same-seat actor. The full occupancy map chooses the first
# lowest ID from the sorted own roster. Preserve that exact tie without
# sorting or allocating every other occupied cell. Re-read the actual roster
# and positions each call; no cross-step or cross-tick cache.
func _owned_traffic_blocker(a:Dictionary,cell:Vector2i)->Variant:
	var seat:int=a.seat
	if seat<0 or seat>=players.size():return null
	var best:Variant=null
	for ids:Array in [players[seat].worker_ids,players[seat].troop_ids]:
		for id:int in ids:
			if id==a.id or not people.has(id):continue
			var other:Dictionary=people[id]
			if other.hp<=0.0 or other.seat!=seat or other.pos!=cell:continue
			if best==null or id<int(best):best=id
	return best

func _traffic_dirs(seat:int)->Array[Vector2i]:
	var out:Array[Vector2i]=[]
	for d:Vector2i in Layout.SQUARE_DIRS:out.append(map.seat_local(d,seat))
	return out

func _traffic_cell_json(p:Vector2i)->Array:return [p.x,p.y]

func _traffic_note(a:Dictionary,event:String,to:Vector2i,blocker:int=-1,detail:Dictionary={}):
	var key:String=str(a.mode)+"/"+event
	traffic_counts[key]=int(traffic_counts.get(key,0))+1
	if not traffic_trace_enabled:return
	if traffic_events.size()>=TRACE_LIMIT:traffic_events.pop_front()
	var route:Array=[]
	for c:Vector2i in a.path:route.append(_traffic_cell_json(c))
	traffic_events.append({"tick":ticks,"id":a.id,"seat":a.seat,"event":event,"mode":a.mode,"phase":a.phase,"job":a.job,"pos":_traffic_cell_json(a.pos),"goal":_traffic_cell_json(a.goal),"to":_traffic_cell_json(to),"blocker":blocker,"cursor":a.cursor,"route":route,"pace":a.pace,"cargo":a.cargo,"detail":detail})

func _traffic_state(a:Dictionary)->Dictionary:
	var state:Dictionary=traffic_states.get(a.id,{})
	if state.is_empty() or state.mode!=a.mode or state.phase!=a.phase or state.job!=a.job or state.goal!=a.goal:
		state={"mode":a.mode,"phase":a.phase,"job":a.job,"goal":a.goal,"attempts":0,"wait":0,"hold":false,"pocket":false,"idle_yield":false}
		traffic_states[a.id]=state
	return state

func _traffic_find(a:Dictionary,occupied:Dictionary,limits:Dictionary,max_depth:int)->Dictionary:
	# Bounded BFS over currently visible legal cells only. Each target owns
	# its maximum path length; no global search or hidden enemy influence.
	if limits.is_empty():return {}
	var start:Vector2i=a.pos
	if limits.has(start):return {"goal":start,"cells":[]}
	var dirs:Array[Vector2i]=_traffic_dirs(a.seat)
	var queue:Array[Vector2i]=[start]
	var depth:Dictionary={start:0}
	var prev:Dictionary={start:start}
	var head:=0
	while head<queue.size():
		var at:Vector2i=queue[head];head+=1
		var length:int=int(depth[at])+1
		if length>max_depth:continue
		for d:Vector2i in dirs:
			var c:Vector2i=at+d
			if depth.has(c) or occupied.has(c):continue
			# Check visibility before static blockers; no unseen obstruction
			# may change this additional courtesy detour.
			if not _visible(a.seat,c) or not _free(c):continue
			depth[c]=length;prev[c]=at
			if limits.has(c) and length<=int(limits[c]):
				var route:Array[Vector2i]=[]
				var p:Vector2i=c
				while p!=start:route.append(p);p=prev[p]
				route.reverse()
				return {"goal":c,"cells":route}
			queue.append(c)
	return {}

func _ordinary_home_seek(a:Dictionary)->bool:
	return a.kind=="worker" and a.mode=="gather" and a.phase=="seek" and a.cargo==0 and _home_gather_route_seat(a,a.job)>=0 and not stock[a.job].has("farm_site") and not stock[a.job].has("woodlot_site")

func _traffic_retarget_contact(a:Dictionary,state:Dictionary,occupied:Dictionary)->bool:
	# Keep same physical stock, same job and work/load rules. This exception
	# never applies to delivery, neutral/farm/woodlot contact, build or attack.
	if not _ordinary_home_seek(a) or not occupied.has(a.goal):return false
	var reserved:Dictionary=_owned_traffic_cells(a,true)
	var limits:Dictionary={}
	var bound:int=mini(CONTACT_SEARCH,a.path.size()-a.cursor+REJOIN_EXTRA)
	for p:Vector2i in map.area(stock[a.job].pos,3):
		if reserved.has(p) or not _visible(a.seat,p) or not _free(p):continue
		limits[p]=bound
	var found:Dictionary=_traffic_find(a,reserved,limits,bound)
	if found.is_empty():return false
	var before:Vector2i=a.goal
	# Keep authoritative seek work, phase, cargo and currently earned pace.
	var pace:float=a.pace
	if not _keep_path(a,found,false):return false
	a.pace=pace
	state.goal=a.goal
	_traffic_note(a,"same_stock_contact",a.goal,-1,{"previous_goal":_traffic_cell_json(before)})
	return true

func _traffic_rejoin(a:Dictionary,occupied:Dictionary)->bool:
	# Preserve final path goal and untouched suffix. Allow +4 actual legal
	# steps per accepted splice, unlike R48 equal-length-only restriction.
	var limits:Dictionary={}
	var indices:Dictionary={}
	var segment:int=mini(REJOIN_LOOKAHEAD,a.path.size()-a.cursor)
	for step:int in range(1,segment+1):
		var p:Vector2i=a.path[a.cursor+step-1]
		if p==a.pos or occupied.has(p) or indices.has(p):continue
		limits[p]=step+REJOIN_EXTRA
		indices[p]=a.cursor+step-1
	var found:Dictionary=_traffic_find(a,occupied,limits,segment+REJOIN_EXTRA)
	if found.is_empty():return false
	var rejoin:int=indices[found.goal]
	var old_count:int=rejoin-a.cursor+1
	var replacement:Array[Vector2i]=[]
	replacement.assign(found.cells)
	for k:int in range(rejoin+1,a.path.size()):replacement.append(a.path[k])
	if replacement.is_empty() or replacement[0]==a.pos:return false
	var added:int=found.cells.size()-old_count
	# No teleport: native _walk follows this ordinary contiguous path.
	a.path=replacement;a.cursor=0
	_traffic_note(a,"rejoin",found.goal,-1,{"added_cells":added,"old_prefix_cells":old_count})
	return true

func _traffic_reciprocal_pocket(a:Dictionary,state:Dictionary,other:Dictionary,occupied:Dictionary)->bool:
	# Higher own ID volunteers once per order for a direct head-on swap.
	# Do not overwrite the task: route detours to a legal adjacent pocket,
	# returns to its own prior cell, then resumes the original path.
	if state.pocket or a.id<=other.id or other.mode=="idle" or other.cursor>=other.path.size() or other.path[other.cursor]!=a.pos:return false
	var reserved:Dictionary=_owned_traffic_cells(a,true)
	for d:Vector2i in _traffic_dirs(a.seat):
		var p:Vector2i=a.pos+d
		if occupied.has(p) or reserved.has(p) or not _visible(a.seat,p) or not _free(p):continue
		var route:Array[Vector2i]=[p,a.pos]
		for i:int in range(a.cursor,a.path.size()):route.append(a.path[i])
		a.path=route;a.cursor=0;state.pocket=true
		_traffic_note(a,"reciprocal_pocket",p,other.id)
		return true
	return false

func _traffic_idle_worker_yield(a:Dictionary,state:Dictionary,other:Dictionary)->bool:
	# Only an idle, unloaded OWN worker can step aside; a unit in attack,
	# formation, build, repair, active harvesting, or a stationary army is
	# never displaced. A native accepted one-cell order runs at normal pace
	# on that actor's normal turn; no forced coordinate or income change.
	if state.idle_yield or other.kind!="worker" or other.mode!="idle" or other.cargo!=0:return false
	if traffic_idle_yields.has(other.id) and ticks-int(traffic_idle_yields[other.id])<IDLE_YIELD_COOLDOWN:return false
	var occupied:Dictionary=_owned_traffic_cells(other,true)
	for d:Vector2i in _traffic_dirs(other.seat):
		var p:Vector2i=other.pos+d
		if occupied.has(p) or not _visible(other.seat,p) or not _free(p):continue
		# Do not park in the next four cells of the waiting route.
		if p in a.path.slice(a.cursor,mini(a.cursor+4,a.path.size())):continue
		if not order_move(other.seat,other.id,p):continue
		state.idle_yield=true;traffic_idle_yields[other.id]=ticks
		_traffic_note(a,"request_idle_worker_yield",p,other.id)
		return true
	return false

func _traffic_blocked(a:Dictionary,speed:float,to:Vector2i,blocker:int,occupied:Dictionary)->bool:
	var state:Dictionary=_traffic_state(a)
	state.wait+=1
	_traffic_note(a,"blocked",to,blocker,{"wait":state.wait,"attempts":state.attempts})
	# One bounded search burst per same order. A HOLD never reruns a search
	# merely because time passed. When the physical next step clears, normal
	# motion immediately resumes and the wait streak resets.
	if not state.hold and state.attempts<MAX_REPLANS and (state.wait-1)%RETRY_SPACING==0:
		state.attempts+=1
		if _traffic_retarget_contact(a,state,occupied):return true
		if _traffic_rejoin(a,occupied):return true
		var other:Dictionary=people.get(blocker,{})
		if not other.is_empty():
			if _traffic_reciprocal_pocket(a,state,other,occupied):return true
			_traffic_idle_worker_yield(a,state,other)
	if state.wait>=HOLD_STREAK and not state.hold:
		state.hold=true
		_traffic_note(a,"hold",to,blocker,{"reason":"owned_choke_no_legal_detour","attempts":state.attempts})
	# No burst catching up while congested. At most the ordinary movement
	# budget can be executed following the next tick.
	a.pace=minf(a.pace,maxf(0.0,1.0-speed*DT))
	return false

func _walk(a:Dictionary,speed:float)->bool:
	if not traffic_scope():return super._walk(a,speed)
	# Exact R32 ordinary fixed-tick walk structure; one additional native
	# occupancy fence applies to EVERY walking mode, not just gather seek.
	if a.pos==a.goal:return true
	if a.cursor>=a.path.size() or not _free(a.path[a.cursor]):
		var gather_seat:=_home_gather_route_seat(a,a.job) if a.mode=="gather" else -1
		if not _keep_path(a,_search(a.pos,[a.goal],gather_seat),false):return false
	a.pace+=speed*DT
	while a.pace>=1.0-0.00001 and a.cursor<a.path.size():
		var p:Vector2i=a.path[a.cursor]
		if not _free(p):break
		var blocker:Variant=_owned_traffic_blocker(a,p)
		if blocker!=null:
			# The exact existing bounded replan still receives the complete
			# current occupied map only when a real obstruction needs it.
			var occupied:Dictionary=_owned_traffic_cells(a)
			if not _traffic_blocked(a,speed,p,int(blocker),occupied):return false
			if a.pos==a.goal:return true
			if a.cursor>=a.path.size():return false
			p=a.path[a.cursor]
			# HARD fence even if replanning unexpectedly returns a blocked
			# step. No legacy pass-through fallback; no duplicate unit cell.
			blocker=_owned_traffic_blocker(a,p)
			if not _free(p) or blocker!=null:
				a.pace=minf(a.pace,maxf(0.0,1.0-speed*DT))
				_traffic_note(a,"replan_step_blocked",p,int(blocker) if blocker!=null else -1)
				return false
		var state:Dictionary=_traffic_state(a)
		state.wait=0;state.hold=false
		_traffic_note(a,"step",p)
		a.pace-=1.0
		a.pos=p
		a.cursor+=1
	return a.pos==a.goal
