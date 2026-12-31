extends RefCounted
## V7 tactical movement command only. Existing model, march and checkpoint
## schema stay exact. Known-area routes use ordinary four/six-neighbor walk
## rules; never probe fogged terrain or occupied cells for formation slots.
const Doctrine=preload("res://frontier_compact_satellite_match.gd")
const Layout=preload("res://frontier_map_layout.gd")
const MAX_GROUP:=96
const MAX_VISITED:=18000
const MAX_RADIUS:=8
static func role(kind:String)->String:
	if kind in ["spear","armour"]:return "front"
	if kind=="horse":return "flank"
	if kind=="bow":return "rear"
	return "support"
static func eligible(g,seat:int,ids:Array)->Array:
	var result:Array=[];var seen:Dictionary={}
	for id:int in ids:
		if seen.has(id):continue
		seen[id]=true
		var a:Dictionary=g._actor(seat,id)
		if a.is_empty() or a.cargo>0 or a.mode=="build":continue
		result.append(a)
	return result
static func current(g,seat:int,cell:Vector2i,shown:Callable)->bool:
	return g.map.distance(cell)<g.map.radius and bool(shown.call(cell)) and g._visible(seat,cell)
static func canonical(map,seat:int,p:Vector2i)->Vector2i:
	var ex:Vector2i=map.seat_local(Vector2i.RIGHT,seat)
	var ey:Vector2i=map.seat_local(Vector2i.DOWN,seat)
	var det:int=ex.x*ey.y-ex.y*ey.x
	if det==0:return p
	return Vector2i(roundi(float(p.x*ey.y-p.y*ey.x)/det),roundi(float(ex.x*p.y-ex.y*p.x)/det))
static func walkable(g,p:Vector2i,known:Dictionary,cache:Dictionary)->bool:
	# Short circuit before actual map solidity/blocker lookup. Only visible
	# cells can affect planning, even if caller's current fog mask is false.
	if not known.has(p):return false
	if not cache.has(p):cache[p]=g._free(p)
	return cache[p]
static func reachable(g,start:Vector2i,ranked:Array,known:Dictionary,cache:Dictionary,seat:int)->Dictionary:
	if ranked.is_empty() or not known.has(start):return {}
	var parent:Dictionary={start:start}
	var q:Array[Vector2i]=[start];var i:=0
	# Canonical rotated/mirrored traversal only for this new V7 command.
	var dirs:Array=[]
	for d:Vector2i in (Layout.HEX_DIRS if g.map.hex else Layout.SQUARE_DIRS):dirs.append(g.map.seat_local(d,seat))
	var target:Vector2i=ranked[0]
	while i<q.size() and q.size()<MAX_VISITED and not parent.has(target):
		var at:Vector2i=q[i];i+=1
		for d:Vector2i in dirs:
			var land:=at+d
			if parent.has(land) or not walkable(g,land,known,cache):continue
			parent[land]=at;q.append(land)
			if land==target:break
	var picked:Variant=null
	for c:Vector2i in ranked:
		if parent.has(c):picked=c;break
	if picked==null:return {}
	var cells:Array[Vector2i]=[];var cur:Vector2i=picked
	while cur!=start:
		cells.append(cur);cur=parent[cur]
	cells.reverse()
	return {"goal":picked,"cells":cells}
static func make_plan(g,seat:int,actors:Array,anchor:Vector2i,shown:Callable)->Dictionary:
	if g.get_script()!=Doctrine or not g.satellite_enabled() or not g.doctrine_enabled() or actors.size()<2 or actors.size()>MAX_GROUP or not current(g,seat,anchor,shown):return {}
	var known:Dictionary={}
	# Existing authoritative vision union. Intersect with actual frontend
	# current sight; hidden occupation never enters slot/path search.
	for p:Vector2i in g._repair_visible_cells(seat):
		if g.map.distance(p)<g.map.radius and bool(shown.call(p)):known[p]=true
	if not known.has(anchor):return {}
	var cache:Dictionary={};var selected:Dictionary={};var occupied:Dictionary={}
	var origin:=Vector2.ZERO
	var groups={"front":[],"flank":[],"rear":[],"support":[]}
	for a:Dictionary in actors:
		selected[a.id]=true;origin+=g.map.world_position(a.pos,1.0)
		groups[role(a.kind)].append(a)
	origin/=float(actors.size())
	for other:Dictionary in g.people.values():
		# Only presently known current actor positions can reserve cells.
		if other.hp>0. and not selected.has(other.id) and known.has(other.pos):occupied[other.pos]=true
	var target:Vector2=g.map.world_position(anchor,1.0)
	var heading:Vector2=target-origin
	if heading.length_squared()<.01:
		heading=g.map.world_position(g.players[seat].entry-g.players[seat].keep,1.0)
	if heading.length_squared()<.01:heading=Vector2.RIGHT
	heading=heading.normalized()
	var across:=Vector2(-heading.y,heading.x)
	if g.map.mirrored_local_seat(seat):across=-across
	# More room for larger armies (normal max group below96); slots cannot
	# extend into fog or beyond live walkable map. No fixed 3-cell cap.
	var radius:=clampi(ceili(sqrt(float(actors.size()))*.72)+2,3,MAX_RADIUS)
	var choices:Array[Vector2i]=[]
	for p:Vector2i in g.map.area(anchor,radius):
		if not occupied.has(p) and walkable(g,p,known,cache):choices.append(p)
	var used:Dictionary={};var orders:Array=[]
	# First reserve frontline, then wings, then actual rear ranks/support.
	for kind:String in ["front","flank","rear","support"]:
		var row:Array=groups[kind]
		row.sort_custom(func(a:Dictionary,b:Dictionary):
			var av:=roundi(1000.*g.map.world_position(a.pos,1.0).dot(across))
			var bv:=roundi(1000.*g.map.world_position(b.pos,1.0).dot(across))
			return av<bv or (av==bv and a.id<b.id))
		var count:int=row.size()
		for j:int in count:
			var a:Dictionary=row[j]
			var lane:float=(float(j)-float(count-1)*.5)*1.25
			var depth:=2.2 if kind=="front" else (-2.5 if kind=="rear" else -0.7)
			if kind=="flank":
				var left_count:=ceili(float(count)*.5)
				var sign_side:float=-1. if j<left_count else 1.
				var wing_rank:int=j if j<left_count else j-left_count
				lane=sign_side*(maxf(2.8,float(groups.front.size()+groups.rear.size())*.35)+float(wing_rank)*1.15)
				depth=.65
			# Very large lines fold naturally into nearest available cells; no
			# teleport or overlapping fallback if a narrow visible path lacks room.
			var wanted:=target+heading*depth+across*lane
			var ranked:Array=choices.filter(func(c):return not used.has(c))
			ranked.sort_custom(func(x:Vector2i,y:Vector2i):
				var a_pos:Vector2=g.map.world_position(x,1.0)
				var b_pos:Vector2=g.map.world_position(y,1.0)
				var ad:=roundi(1000.*a_pos.distance_squared_to(wanted));var bd:=roundi(1000.*b_pos.distance_squared_to(wanted))
				if ad!=bd:return ad<bd
				var al:=canonical(g.map,seat,x-anchor);var bl:=canonical(g.map,seat,y-anchor)
				return al.y<bl.y or (al.y==bl.y and al.x<bl.x))
			var found:=reachable(g,a.pos,ranked,known,cache,seat)
			if found.is_empty():continue
			used[found.goal]=true
			orders.append({"id":a.id,"kind":a.kind,"role":kind,"goal":found.goal,"cells":found.cells})
	return {"orders":orders,"radius":radius,"origin":origin,"heading":heading,"across":across}
static func issue(g,seat:int,ids:Array,anchor:Vector2i,shown:Callable)->Dictionary:
	if g.get_script()!=Doctrine or not g.satellite_enabled() or not g.doctrine_enabled():return {"mode":"out_of_scope","ordered":[]}
	var actors:=eligible(g,seat,ids)
	var accepted:Array=[]
	if actors.is_empty() or actors.size()>MAX_GROUP:return {"mode":"none","ordered":accepted}
	# Preserve single eligible actor exact ordinary movement. Fog exploration
	# uses one ordinary explicit waypoint per actor, no nearby hidden probing,
	# no hidden formation preview or specialized fallback.
	if actors.size()==1 or not current(g,seat,anchor,shown):
		for a:Dictionary in actors:
			if g.order_move(seat,a.id,anchor):accepted.append(a.id)
		if actors.size()>1:g.pace_mixed_march(seat,ids,accepted)
		return {"mode":"ordinary_waypoint","ordered":accepted}
	var plan:=make_plan(g,seat,actors,anchor,shown)
	if plan.is_empty():return {"mode":"visible_formation","ordered":accepted,"orders":[]}
	for row:Dictionary in plan.orders:
		# Same eligibility and normal move path installation contract as
		# Match.order_move; the only distinction is path selected exclusively
		# within current visible cells above, with actual legal neighbor steps.
		var a:Dictionary=g._actor(seat,row.id)
		if a.is_empty() or a.cargo>0 or a.mode=="build":continue
		if not g._keep_path(a,{"goal":row.goal,"cells":row.cells}):continue
		a.mode="move";a.attack={};a.job=-1
		accepted.append(a.id)
	g.pace_mixed_march(seat,ids,accepted)
	plan.mode="visible_formation";plan.ordered=accepted
	return plan
