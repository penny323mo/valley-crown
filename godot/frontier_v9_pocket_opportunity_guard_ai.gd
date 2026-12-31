extends "res://frontier_v9_pocket_guarded_economy_ai.gd"
## Conditional supply protection, not blanket detention. A living
## damaged but viable unit can guard while healthy ordinary units press
## objectives. A worker already in the pocket's collar can be helped by
## an ordinary nearby guard without a long offensive opportunity cost.
const OPPORTUNITY_POLICY:="openlands_conditional_guard_v2"
const WORKER_NEAR:=12
const WOUNDED_UPPER:=.65
const LOCAL_ALERT:=8
func _guard_choice(seat:int,j:int)->int:
	var g=match_state
	if not _selected(seat) or not satellite_expeditions.has(seat):return -1
	var p:Dictionary=g.players[seat];var row:Dictionary=satellite_expeditions[seat]
	var f:Dictionary=g.outposts[j];var worker:Dictionary=g._actor(seat,row.worker,true)
	if worker.is_empty() or not g._visible(seat,worker.pos) or _visible_military(seat,f.pos,LOCAL_ALERT)>0:return -1
	var near:bool=g.map.distance(worker.pos-f.pos)<=WORKER_NEAR
	if p.troop_ids.filter(func(id):return g.people[id].hp>0.).size()<2:return -1
	var choice:=-1;var best:=INF
	for id:int in p.troop_ids:
		if not _guard_actor(seat,j,id):continue
		var a:Dictionary=g.people[id]
		# Keep rare specialized armour/cavalry/crew with the ordinary
		# combat doctrine; one actual ordinary spear or bow is sufficient.
		if a.kind not in ["spear","bow"]:continue
		var ratio:float=a.hp/float(g.unit_spec(a.kind).hp)
		if not near and ratio>WOUNDED_UPPER:continue
		# Most viable low-health nearby ordinary unit first, using only
		# its actual health, position and deterministic actor order.
		var rank:float=ratio*10.0+float(g.map.distance(a.pos-f.pos))
		if rank<best:choice=id;best=rank
	return choice
func _retained_guard(seat:int)->int:
	var guard:=super._retained_guard(seat)
	if guard<0:return -1
	var row:Dictionary=retained_guards[seat]
	if _visible_military(seat,match_state.outposts[row.flag].pos,LOCAL_ALERT)>0:
		_release_guard(seat,"visible_local_alert")
		return -1
	return guard
func _retention_log(seat:int,kind:String,row:Dictionary,detail:Dictionary={}):
	var result:=detail.duplicate(true)
	if kind=="retain":
		var g=match_state;var actor:Dictionary=g.people[row.guard];var worker:Dictionary=g.people[row.worker]
		result["guard_role"]=actor.kind;result["health_ratio"]=actor.hp/float(g.unit_spec(actor.kind).hp)
		result["worker_distance"]=g.map.distance(worker.pos-g.outposts[row.flag].pos)
		result["near_worker"]=result.worker_distance<=WORKER_NEAR
		result["visible_local_hostiles"]=_visible_military(seat,g.outposts[row.flag].pos,LOCAL_ALERT)
	super._retention_log(seat,kind,row,result)
