extends RefCounted
## Exact current R50/R51 four-player Timber squad. Native command/ownership only.
## Full pure military groups arrange distinct known reachable formation cells.
## Ordinary single/mixed/unknown exploration commands remain with caller.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const DuelScope=preload("res://frontier_r62_duel_art_scope.gd")
const Layout=preload("res://frontier_map_layout.gd")
const MAX_GROUP:=64
const MAX_RADIUS:=10
const MAX_VISITED:=18000
const KINDS=["spear","armour","horse","bow","siege_crew"]

static func _world(g,p:Vector2i)->Vector2:return g.map.world_position(p,1.0)
static func _canonical(g,seat:int,p:Vector2i)->Vector2i:
	var ex:Vector2i=g.map.seat_local(Vector2i.RIGHT,seat)
	var ey:Vector2i=g.map.seat_local(Vector2i.DOWN,seat)
	var d:int=ex.x*ey.y-ex.y*ey.x
	if d==0:return p
	return Vector2i(roundi(float(p.x*ey.y-p.y*ey.x)/d),roundi(float(ex.x*p.y-ex.y*p.x)/d))
static func _band(kind:String)->int:
	if kind in ["spear","armour"]:return 0
	if kind=="horse":return 1
	if kind=="bow":return 2
	return 3
static func _walkable(g,p:Vector2i,known:Dictionary,cache:Dictionary)->bool:
	# Never consult actual obstruction outside exact current sight.
	if not known.has(p):return false
	if not cache.has(p):cache[p]=g._free(p)
	return bool(cache[p])
# One board per synchronous formation. No authority/visibility cache across
# commands. State 0=unknown, 1=known unprobed, 2=known free, 3=known blocked.
class KnownBoard:
	var state:=PackedByteArray()
	var parents:=PackedInt32Array()
	var queue:=PackedInt32Array()
	var offsets:=PackedInt32Array()

	func _init(g,known:Dictionary,cache:Dictionary,dirs:Array):
		var width:int=g.map.width
		var size:int=width*width
		state.resize(size);state.fill(0)
		parents.resize(size);parents.fill(-1)
		queue.resize(size)
		for p:Vector2i in known:
			var at:int=g.map.index(p)
			state[at]=2 if cache.get(p,false) else (3 if cache.has(p) else 1)
		for d:Vector2i in dirs:offsets.append(d.y*width+d.x)

	func route(g,start:Vector2i,wanted:Array,known:Dictionary)->Dictionary:
		if wanted.is_empty() or not known.has(start):return {}
		var start_index:int=g.map.index(start)
		var preferred:int=g.map.index(wanted[0])
		parents[start_index]=start_index;queue[0]=start_index
		var cursor:=0;var tail:=1
		while cursor<tail and tail<MAX_VISITED and parents[preferred]<0:
			var at:int=queue[cursor];cursor+=1
			for offset:int in offsets:
				# Exact interior known mask excludes border cells. No wrap
				# or hidden actual solidity probe at the board perimeter.
				var land:int=at+offset
				if parents[land]>=0:continue
				var status:int=state[land]
				if status==0 or status==3:continue
				if status==1:
					status=2 if g._free(g.map.decode(land)) else 3
					state[land]=status
					if status==3:continue
				parents[land]=at;queue[tail]=land;tail+=1
				if land==preferred:break
		var result:Dictionary={}
		for p:Vector2i in wanted:
			var picked:int=g.map.index(p)
			if parents[picked]<0:continue
			var cells:Array[Vector2i]=[]
			var cur:=picked
			while cur!=start_index:
				cells.append(g.map.decode(cur));cur=parents[cur]
			cells.reverse()
			result={"goal":p,"cells":cells}
			break
		# Exact first discovery path, cap/overshoot behavior and fallback;
		# remove only visited scratch before the next actor.
		for i:int in tail:parents[queue[i]]=-1
		return result

static func plan(g,seat:int,ids:Array,anchor:Vector2i,shown:Callable,duel:bool=false)->Dictionary:
	# Explicit opt-in only from exact current Duel view. Default existing
	# R50/R51 scope and command behavior remain byte-for-byte old algorithm.
	if not (DuelScope.model(g) if duel else Scope.model(g)) or seat!=0 or ids.size()<2:return {}
	var actors:Array=[];var chosen:Dictionary={};var origin:=Vector2.ZERO
	for id:int in ids:
		var a:Dictionary=g._actor(seat,id)
		if chosen.has(id) or a.is_empty() or a.kind not in KINDS or a.cargo>0 or a.mode=="build":return {}
		if not bool(shown.call(a.pos)) or not g._visible(seat,a.pos):return {}
		chosen[id]=true;actors.append(a);origin+=_world(g,a.pos)
	# Unknown exploration remains the original ordinary scouting command.
	if g.map.distance(anchor)>=g.map.radius or not bool(shown.call(anchor)) or not g._visible(seat,anchor):return {}
	# Known ground formation is handled atomically; do not fall through to
	# legacy fixed-radius partial movement when a complete plan cannot fit.
	if ids.size()>MAX_GROUP:return {"mode":"known_formation","orders":[],"reason":"squad_capacity"}
	if not g._free(anchor):return {"mode":"known_formation","orders":[],"reason":"blocked_anchor"}
	origin/=actors.size()
	var center:=_world(g,anchor)
	var heading:=center-origin
	if heading.length_squared()<.01:heading=_world(g,g.players[seat].entry-g.players[seat].keep)
	if heading.length_squared()<.01:heading=Vector2.RIGHT
	heading=heading.normalized()
	var across:=Vector2(-heading.y,heading.x)
	if g.map.mirrored_local_seat(seat):across=-across
	var result={"mode":"known_formation","orders":[],"heading":heading,"across":across,"origin":origin,"reason":""}
	var known:Dictionary={}
	for p:Vector2i in g._repair_visible_cells(seat):
		if g.map.distance(p)<g.map.radius and bool(shown.call(p)):known[p]=true
	if not known.has(anchor):return {"mode":"known_formation","orders":[],"reason":"anchor_not_in_current_sight"}
	var cache:Dictionary={};var occupied:Dictionary={}
	for other:Dictionary in g.people.values():
		# Check authorized cell before live health and selected occupancy.
		if not known.has(other.pos):continue
		# Exact 4P historical actors from a defeated seat stay in the
		# checkpoint roster, but are no longer live occupancy. Preserve
		# the separately admitted Duel policy and every live blocker.
		if not duel and not g._live(other.seat):continue
		if other.hp>0. and not chosen.has(other.id):
			occupied[other.pos]=true
			# Exact Duel additionally reserves another owned moving actor's
			# current-visible destination. No hostile future goal is queried.
			if duel and other.seat==seat and other.mode=="move" and known.has(other.goal):occupied[other.goal]=true
	if occupied.has(anchor):return {"mode":"known_formation","orders":[],"reason":"occupied_anchor"}
	var radius:=clampi(ceili(sqrt(float(actors.size()))*1.05)+2,3,MAX_RADIUS)
	var choices:Array[Vector2i]=[]
	for p:Vector2i in g.map.area(anchor,radius):
		if not occupied.has(p) and _walkable(g,p,known,cache):choices.append(p)
	if choices.size()<actors.size():
		result.reason="insufficient visible cells";return result
	var bands:Array=[[],[],[],[]]
	for a:Dictionary in actors:bands[_band(a.kind)].append(a)
	var columns:=clampi(ceili(sqrt(float(actors.size()))),2,6)
	var rows:Array=[]
	for band:Array in bands:
		band.sort_custom(func(a:Dictionary,b:Dictionary):
			var av:=roundi(1000.*_world(g,a.pos).dot(across))
			var bv:=roundi(1000.*_world(g,b.pos).dot(across))
			return av<bv or (av==bv and a.id<b.id))
		# Balanced short ranks, not one very long role line. Preserve source
		# lateral order, and distribute equal roles evenly over their rows.
		var row_count:=ceili(float(band.size())/float(columns))
		var offset:=0
		for i:int in row_count:
			var amount:=ceili(float(band.size()-offset)/float(row_count-i))
			rows.append(band.slice(offset,offset+amount));offset+=amount
	var dirs:Array=[]
	for d:Vector2i in (Layout.HEX_DIRS if g.map.hex else Layout.SQUARE_DIRS):dirs.append(g.map.seat_local(d,seat))
	# Geometry cache covers only chosen current-visible free candidates.
	# Nothing persists beyond this exact synchronous plan call.
	var world_cache:Dictionary={};var canonical_cache:Dictionary={}
	for p:Vector2i in choices:
		world_cache[p]=_world(g,p);canonical_cache[p]=_canonical(g,seat,p-anchor)
	var board:=KnownBoard.new(g,known,cache,dirs)
	var used:Dictionary={};var orders:Array=[]
	for r:int in rows.size():
		var row:Array=rows[r]
		var depth:float=(float(rows.size()-1)*.5-float(r))*1.45
		for i:int in row.size():
			var a:Dictionary=row[i]
			var lane:float=(float(i)-float(row.size()-1)*.5)*1.25
			var desired:=center+heading*depth+across*lane
			# Identical quantized radial score, immutable seat-local tie order.
			# Compute once per currently authorized candidate, not each sort comparison.
			var ranked:Array=choices.filter(func(p):return not used.has(p))
			var scores:Dictionary={}
			for p:Vector2i in ranked:
				var w:Vector2=world_cache[p]
				scores[p]=roundi(1000.*w.distance_squared_to(desired))
			ranked.sort_custom(func(x:Vector2i,y:Vector2i):
				var xd:int=scores[x];var yd:int=scores[y]
				if xd!=yd:return xd<yd
				var xl:Vector2i=canonical_cache[x];var yl:Vector2i=canonical_cache[y]
				return xl.y<yl.y or (xl.y==yl.y and xl.x<yl.x))
			var route:=board.route(g,a.pos,ranked,known)
			if route.is_empty():
				# Atomic refusal: never cancel any selected actor's existing
				# move if the complete known formation cannot be assigned.
				result.reason="no complete visible route";return result
			used[route.goal]=true
			orders.append({"id":a.id,"kind":a.kind,"rank":r,"goal":route.goal,"cells":route.cells})
	result.orders=orders
	result.radius=radius
	result.reason="complete known plan"
	return result

static func issue(g,seat:int,ids:Array,anchor:Vector2i,shown:Callable,duel:bool=false)->Dictionary:
	var result:=plan(g,seat,ids,anchor,shown,duel)
	if result.is_empty():return {}
	result.ordered=[]
	if result.orders.is_empty():return result
	# No processing/yield between plan and commit. Validate entire squad before
	# changing any previous order; _keep_path is the native order_move installer.
	# Every row is a fully current-visible free path; never call unknown-route
	# search while constructing the formation.
	var speed:=INF
	for row:Dictionary in result.orders:
		var a:Dictionary=g._actor(seat,row.id)
		if a.is_empty() or a.kind!=row.kind or a.cargo>0 or a.mode=="build" or not g._visible(seat,a.pos):return result
		if not bool(shown.call(row.goal)) or not g._visible(seat,row.goal) or not g._free(row.goal):return result
		speed=minf(speed,float(g.unit_spec(a.kind).speed))
	var march:Dictionary={"valid":true}
	for row:Dictionary in result.orders:
		var a:Dictionary=g._actor(seat,row.id)
		g._keep_path(a,{"goal":row.goal,"cells":row.cells}) # preflight guarantees a nonempty native route dictionary
		a.mode="move";a.attack={};a.job=-1
		# Existing typed move-only cohort and speed fields, no new metadata.
		# Slowest selected class only (not hidden route length), no acceleration.
		a.march=march;a.march_speed=speed
		result.ordered.append(a.id)
	result.pace=speed
	return result
