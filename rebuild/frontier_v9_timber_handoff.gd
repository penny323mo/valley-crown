extends RefCounted
## V7 human home wood continuity. Only an actual gather->idle transition
## caused by exhausted SAME immutable home wood source in one ordinary
## simulation tick. Never scan previously idle workers: construction leaves
## its site ID in job, which may coincide with an exhausted stock ID.
const Doctrine=preload("res://frontier_compact_satellite_match.gd")
static func active(g,seat:int)->bool:
	return g.get_script()==Doctrine and g.satellite_enabled() and g.doctrine_enabled() and seat==0 and g.home_food_handoff_seat==seat and g._can_order(seat)
static func home_wood(g,seat:int,node:int)->bool:
	if seat<0 or seat>=g.players.size() or node<0 or node>=g.stock.size() or not node in g.players[seat].stocks:return false
	var s:Dictionary=g.stock[node]
	return s.id==node and s.kind==1 and s.owner==seat and s.source<0 and not s.has("farm_site") and not s.has("woodlot_site") and not s.has("farm_owner") and not s.has("woodlot_owner")
static func capture(g,seat:int)->Dictionary:
	if not active(g,seat):return {}
	var rows:Array=[]
	for id:int in g.players[seat].worker_ids:
		var a:Dictionary=g._actor(seat,id,true)
		if a.is_empty() or a.mode!="gather" or not home_wood(g,seat,a.job):continue
		# Record only original job provenance, never hidden map/resource data.
		rows.append([id,int(a.job)])
	return {"tick":g.ticks,"rows":rows} if not rows.is_empty() else {}
static func reserve(g,seat:int,actor:Dictionary,old:int)->Dictionary:
	var best:Dictionary={}
	for id:int in g.players[seat].stocks:
		if id==old or not home_wood(g,seat,id):continue
		var pile:Dictionary=g.stock[id]
		if pile.left<=0 or not g._visible(seat,pile.pos):continue
		# Same ordinary home stock contacts as gather(). Independent visible
		# route existence uses exact model _repair_path (known current cells
		# only). Hidden obstacles/stock never rank the replacement.
		var path:Dictionary=g._repair_path(seat,actor.pos,g.map.area(pile.pos,3))
		if path.is_empty():continue
		var distance:int=path.cells.size()
		if best.is_empty() or distance<best.distance:
			best={"node":id,"distance":distance}
		# Equal length retains the immutable home-stock list order, including
		# the rotated counterpart order supplied by the map. No hidden retry.
	return best
static func apply(g,seat:int,before:Dictionary)->Array:
	var accepted:Array=[]
	if before.is_empty() or not active(g,seat) or before.get("tick",-2)+1!=g.ticks:return accepted
	for row:Array in before.get("rows",[]):
		var id:int=row[0];var source:int=row[1]
		var a:Dictionary=g._actor(seat,id,true)
		if a.is_empty() or a.mode!="idle" or a.job!=source or a.cargo!=0 or not home_wood(g,seat,source) or g.stock[source].left!=0:continue
		var choice:=reserve(g,seat,a,source)
		if choice.is_empty():continue
		# Only ONE selected known-reachable replacement ordinary gather
		# command. No direct changes to actor/cargo/bank or stock amounts,
		# no special walk speed, no AI intervention. Real later delivery.
		if g.gather(seat,id,choice.node):
			accepted.append({"worker":id,"old":source,"new":choice.node,"visible_route_steps":choice.distance,"tick":g.ticks})
	return accepted
