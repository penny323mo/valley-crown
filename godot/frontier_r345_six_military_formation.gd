extends RefCounted
## Exact R218 and default native R102 six-player military squad. Native command/ownership only.
## Full pure military groups arrange distinct known reachable formation cells.
## Ordinary single/mixed/unknown exploration commands remain with caller.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Layout=preload("res://frontier_map_layout.gd")
const PrivateR402=preload("res://frontier_r402_private_r102_gate.gd")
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
static func _route(g,start:Vector2i,wanted:Array,known:Dictionary,cache:Dictionary,dirs:Array,passages:Dictionary)->Dictionary:
	if wanted.is_empty() or not known.has(start):return {}
	var parents:Dictionary={start:start}
	var q:Array[Vector2i]=[start]
	var cursor:=0
	var preferred:Vector2i=wanted[0]
	while cursor<q.size() and q.size()<MAX_VISITED and not parents.has(preferred):
		var p:Vector2i=q[cursor];cursor+=1
		for d:Vector2i in dirs:
			var land:Vector2i=p+d
			if parents.has(land) or not known.has(land) or (not _walkable(g,land,known,cache) and not passages.has(land)):continue
			parents[land]=p;q.append(land)
			if land==preferred:break
	var found:Variant=null
	for p:Vector2i in wanted:
		if parents.has(p):found=p;break
	if found==null:return {}
	var cells:Array[Vector2i]=[]
	var cur:Vector2i=found
	while cur!=start:
		cells.append(cur);cur=parents[cur]
	cells.reverse()
	return {"goal":found,"cells":cells}

static func native_r102(g)->bool:
	return g!=null and g.has_method("r410_wall_scope") and g.r410_wall_scope()

# R474: exact released R402 caller opt-in only. The helper checks
# original packed args/manifest/model and never creates a route grant.
# No native fortification passages, research or storage admission.
static func private_r102(g,requested:bool)->bool:
	return requested and PrivateR402.enabled() and Scope.model(g) and g.get_script().resource_path==PrivateR402.MODEL and g.open_identity==PrivateR402.MODEL_ID and g.map.mirror_layout_id==PrivateR402.GEOMETRY_ID and not g.r218_identity() and not g.large_identity()

static func admitted(g,private_web:bool=false)->bool:
	return Scope.model(g) and (g.r218_identity() or native_r102(g) or private_r102(g,private_web))

static func plan(g,seat:int,ids:Array,anchor:Vector2i,shown:Callable,private_web:bool=false)->Dictionary:
	# Live R46 caller still owns exact active route, contextual input and
	# current local visibility. Existing native/R218 default unchanged.
	if not admitted(g,private_web) or seat!=0 or ids.size()<2 or not g._can_order(seat):return {}
	var r102_live_roster:bool=native_r102(g) or private_r102(g,private_web)
	var actors:Array=[];var chosen:Dictionary={};var origin:=Vector2.ZERO
	for id:int in ids:
		var a:Dictionary=g._actor(seat,id)
		if chosen.has(id) or a.is_empty() or a.kind not in KINDS or a.cargo>0 or a.mode in ["build","repair","depot_build"]:return {}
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
	# Transit-only allied gate cells; never admit a blocked formation destination.
	var passages:Dictionary=g._route_passages(seat) if native_r102(g) else {}
	for other:Dictionary in g.people.values():
		# Check authorized cell before live health and selected occupancy.
		if not known.has(other.pos):continue
		if other.hp<=0. or chosen.has(other.id) or (r102_live_roster and not g._live(other.seat)):continue
		occupied[other.pos]=true
		# Keep another human cohort's known reserved destinations out of
		# this formation too. Do not inspect or reserve enemy future goals.
		if other.seat==seat and other.mode=="move" and known.has(other.goal):occupied[other.goal]=true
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
			var route:=_route(g,a.pos,ranked,known,cache,dirs,passages)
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

static func issue(g,seat:int,ids:Array,anchor:Vector2i,shown:Callable,private_web:bool=false)->Dictionary:
	var result:=plan(g,seat,ids,anchor,shown,private_web)
	if result.is_empty():return {}
	result.ordered=[]
	if result.orders.is_empty():return result
	# No processing/yield between plan and commit. Validate entire squad before
	# changing any previous order; _keep_path is the native order_move installer.
	# Every row is a fully current-visible free path; never call unknown-route
	# search while constructing the formation.
	if result.orders.size()!=ids.size():return result
	var speed:=INF
	var goals:Dictionary={};var verified_ids:Dictionary={}
	# Exact path preflight: no hidden cell query, duplicate destination
	# or invalid step may commit a fragment of the planned cohort.
	for row:Dictionary in result.orders:
		var a:Dictionary=g._actor(seat,row.id)
		if a.is_empty() or a.kind!=row.kind or a.cargo>0 or a.mode in ["build","repair","depot_build"] or not g._visible(seat,a.pos) or not bool(shown.call(a.pos)):return result
		if row.id not in ids or verified_ids.has(row.id) or goals.has(row.goal):return result
		if not bool(shown.call(row.goal)) or not g._visible(seat,row.goal) or not g._free(row.goal):return result
		var previous:Vector2i=a.pos
		for p:Vector2i in row.cells:
			if g.map.distance(p-previous)!=1 or not bool(shown.call(p)) or not g._visible(seat,p):return result
			if not (g._route_step_allowed(seat,p,row.goal) if native_r102(g) else g._free(p)):return result
			previous=p
		if previous!=row.goal:return result
		var spec:Dictionary=g.unit_spec(a.kind)
		if spec.is_empty() or float(spec.speed)<=0.:return result
		speed=minf(speed,float(spec.speed));goals[row.goal]=true;verified_ids[row.id]=true
	var march:Dictionary={"valid":true}
	for row:Dictionary in result.orders:
		var a:Dictionary=g._actor(seat,row.id)
		g._keep_path(a,{"goal":row.goal,"cells":row.cells}) # exact native installer accepts every preflighted nonempty route dictionary
		a.mode="move";a.attack={};a.job=-1
		# Existing typed move-only cohort and speed fields, no new metadata.
		# Slowest selected class only (not hidden route length), no acceleration.
		a.march=march;a.march_speed=speed
		result.ordered.append(a.id)
	result.pace=speed
	return result
