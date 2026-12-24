extends "res://frontier_v9_pocket_flag_sight_ai.gd"
## New Openlands-only controller experiment. Retain one already physically
## present guard during an ordinary worker expedition. No paid commands,
## hidden state, extra sight, stock mutation, model change or free troops.
const RETENTION_POLICY:="openlands_actual_pocket_guard_v1"
var retained_guards:Dictionary={}
var guard_events:Array=[]
func _retention_log(seat:int,kind:String,row:Dictionary,detail:Dictionary={}):
	var receipt:Dictionary={"tick":match_state.ticks,"seat":seat,"kind":kind,"flag":row.flag,"worker":row.worker,"guard":row.guard,"bank":match_state.bank(seat)}
	receipt.merge(detail)
	guard_events.append(receipt)
func _guard_actor(seat:int,j:int,id:int)->bool:
	var g=match_state
	var a:Dictionary=g._actor(seat,id)
	if a.is_empty() or a.kind in ["worker","siege_crew"] or not g._visible(seat,a.pos):return false
	var at:Vector2i=g.outposts[j].pos
	if g.map.distance(a.pos-at)>4:return false
	if a.hp<.4*float(g.unit_spec(a.kind).hp) or a.mode=="attack":return false
	return a.mode!="move" or g.map.distance(a.goal-at)<=4
func _guard_choice(seat:int,j:int)->int:
	var g=match_state;var p:Dictionary=g.players[seat];var chosen:=-1;var distance:=999
	var count:int=p.troop_ids.filter(func(id):return g.people[id].hp>0.0).size()
	# Do not tie up a seat's last field troop.
	if count<2:return -1
	for id:int in p.troop_ids:
		if not _guard_actor(seat,j,id):continue
		var d:int=g.map.distance(g.people[id].pos-g.outposts[j].pos)
		if d<distance:distance=d;chosen=id
	return chosen
func _release_guard(seat:int,reason:String):
	if not retained_guards.has(seat):return
	var row:Dictionary=retained_guards[seat]
	_retention_log(seat,"release",row,{"reason":reason,"held":match_state.ticks-row.started})
	retained_guards.erase(seat)
func _retained_guard(seat:int)->int:
	var g=match_state
	if not _selected(seat) or not retained_guards.has(seat):return -1
	var row:Dictionary=retained_guards[seat]
	if not satellite_expeditions.has(seat):_release_guard(seat,"expedition_finished");return -1
	var plan:Dictionary=satellite_expeditions[seat]
	if row.worker!=plan.worker or row.flag!=plan.flag:_release_guard(seat,"expedition_changed");return -1
	var p:Dictionary=g.players[seat]
	if _home_enemy(seat,p) or not _guarded_flag(seat,row.flag) or not _guard_actor(seat,row.flag,row.guard):
		_release_guard(seat,"real_guard_or_safety_lost");return -1
	if p.troop_ids.filter(func(id):return g.people[id].hp>0.0).size()<2:
		_release_guard(seat,"last_field_troop");return -1
	if g.ticks-row.started>EXPEDITION_LIMIT:_release_guard(seat,"deadline");return -1
	return row.guard
func _satellite_tick(seat:int,p:Dictionary,unchanged_workers:Array=[])->bool:
	if not _selected(seat):return super._satellite_tick(seat,p,unchanged_workers)
	# If our committed guard truly disappears, normal worker recall handles
	# the actual expedition before any new request. No replacement spawn.
	if retained_guards.has(seat):
		var id:=_retained_guard(seat)
		if id<0 and satellite_expeditions.has(seat):
			_finish_expedition(seat,satellite_expeditions[seat],true)
			return false
	var accepted:bool=super._satellite_tick(seat,p,unchanged_workers)
	if not satellite_expeditions.has(seat):
		_release_guard(seat,"expedition_finished");return accepted
	if retained_guards.has(seat):return accepted
	var g=match_state;var row:Dictionary=satellite_expeditions[seat];var chosen:=_guard_choice(seat,row.flag)
	# Do not add a troop expedition or hold a distant troop: the original
	# worker departure requires a genuinely present current visible guard.
	if chosen<0:return accepted
	retained_guards[seat]={"flag":row.flag,"worker":row.worker,"guard":chosen,"started":g.ticks}
	_retention_log(seat,"retain",retained_guards[seat],{"guard_at":g.people[chosen].pos,"visible":g._visible(seat,g.people[chosen].pos),"guard_hp":g.people[chosen].hp,"flag_at":g.outposts[row.flag].pos,"flag_owner":g.outposts[row.flag].owner,"safety":_flag_secure(seat,row.flag),"worker_goal":g.people[row.worker].goal})
	return accepted
func _muster(seat:int,army:Array):
	var guard:=_retained_guard(seat)
	var mobile:Array=army.filter(func(t):return t.id!=guard)
	if not mobile.is_empty():super._muster(seat,mobile)
func _expand(seat:int,army:Array):
	var guard:=_retained_guard(seat)
	var mobile:Array=army.filter(func(t):return t.id!=guard)
	if not mobile.is_empty():super._expand(seat,mobile)
func _supply_guard(seat:int,army:Array)->int:
	var guard:=_retained_guard(seat)
	if guard<0 or not army.any(func(t):return t.id==guard):return super._supply_guard(seat,army)
	# Existing castle supply role can be the very same physical guard.
	# No synthetic readiness: inherited caller checks all original force gates.
	var j:int=retained_guards[seat].flag
	supply[seat].flag=j;supply[seat].guard=guard;supply[seat].reported=true
	return guard
