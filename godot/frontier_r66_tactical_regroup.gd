extends RefCounted
## Local visible-contact squad retreat/reform; four-seat Timber candidate only.
## The caller supplies the existing expansion army, excluding protected roles.
## Every accepted action is an ordinary native order_move; no direct state edits.
const CONTACT_RADIUS:int=8
const SUPPORT_RADIUS:int=10
const SAFETY_RADIUS:int=8
const REFORM_RADIUS:int=5
const REGROUP_LIMIT:int=156
const QUIET_TICKS:int=26
const RETRY_COOLDOWN:int=39
const MAX_PATH_PROBES:int=8
const SLOT_OFFSETS:Array[Vector2i]=[
	Vector2i(-2,-2),Vector2i(-2,2),Vector2i(2,-2),Vector2i(2,2),
	Vector2i(-3,0),Vector2i(3,0),Vector2i(0,-3),Vector2i(0,3),
	Vector2i(-4,-1),Vector2i(-4,1),Vector2i(4,-1),Vector2i(4,1),
	Vector2i(-1,-4),Vector2i(1,-4),Vector2i(-1,4),Vector2i(1,4)]
var state
var plans:Dictionary={}
var cooldown:Dictionary={}
var receipts:Array=[] # observation only, never decision input
func _init(g):
	state=g
func _record(seat:int,event:String,row:Dictionary)->void:
	if receipts.size()>=256:receipts.pop_front()
	var entry:Dictionary=row.duplicate(true)
	entry.merge({"tick":state.ticks,"seat":seat,"event":event},true)
	receipts.append(entry)
func cancel(seat:int)->void:
	# Do not stop or rewrite a legitimate inherited native command.
	plans.erase(seat)
func _point_safe(enemies:Array,at:Vector2i)->bool:
	for e:Dictionary in enemies:
		if state.map.distance(e.pos-at)<=SAFETY_RADIUS:return false
	return true
# Exact canonical six-player R102: defeated seats retain historical
# actor records but native authority no longer advances or admits orders.
# Never treat those records as live threats or as allied combat support.
func _r102_live_contact_scope()->bool:
	return state.get_script()!=null and state.get_script().resource_path=="res://frontier_v45_civic_parallel_fronts_match_candidate.gd" and state.open_identity=="v102_parallel_fronts_equal_neutral_model_v1" and state.map.get_script()!=null and state.map.get_script().resource_path=="res://frontier_v45_civic_parallel_fronts_geometry_candidate.gd" and state.map.mirror_layout_id=="v102_parallel_fronts_equal_neutral_geometry_v1" and state.map.hex and state.map.width==337 and state.map.radius==168 and state.players.size()==6

func _contacts(seat:int)->Array:
	var enemies:Array=[]
	var r102:bool=_r102_live_contact_scope()
	for a:Dictionary in state.people.values():
		# Never derive a decision from hidden opposing HP, role or order.
		if state.allied(seat,a.seat) or not state._visible(seat,a.pos):continue
		if a.hp<=0. or a.kind=="worker" or (r102 and not state._live(int(a.seat))):continue
		enemies.append(a)
	enemies.sort_custom(func(a,b):return a.id<b.id)
	return enemies
func _strength(a:Dictionary)->float:
	var spec:Dictionary=state.unit_spec(a.kind)
	if spec.is_empty() or float(spec.get("hp",0.))<=0.:return 0.
	# Effective field strength follows existing native HP and base damage.
	# No speculative counter calculation; siege is deliberately weak vs troops.
	var integrity:float=clampf(float(a.hp)/float(spec.hp),0.,1.)
	var power:float=clampf(float(spec.get("hit",12.))/12.,0.65,1.65)
	if a.kind=="siege_crew":power=0.5
	return integrity*power
func _pressure(seat:int,army:Array,enemies:Array)->Dictionary:
	var chosen:Dictionary={}
	var r102:bool=_r102_live_contact_scope()
	for anchor:Dictionary in army:
		var opponents:Array=enemies.filter(func(e):return state.map.distance(e.pos-anchor.pos)<=CONTACT_RADIUS)
		if opponents.size()<2:continue
		var our_local:Array=army.filter(func(t):return state.map.distance(t.pos-anchor.pos)<=SUPPORT_RADIUS)
		var allied_strength:float=0.
		# Count visible nearby allied military support, but never attempt to
		# command allied actors and never require their hidden plans/orders.
		for other:Dictionary in state.people.values():
			if other.seat==seat or not state.allied(seat,other.seat) or not state._visible(seat,other.pos):continue
			if other.hp>0. and other.kind!="worker" and (not r102 or state._live(int(other.seat))) and state.map.distance(other.pos-anchor.pos)<=SUPPORT_RADIUS:
				allied_strength+=_strength(other)
		var own_strength:float=0.
		var enemy_strength:float=0.
		for t:Dictionary in our_local:own_strength+=_strength(t)
		for e:Dictionary in opponents:enemy_strength+=_strength(e)
		# Avoid withdrawing a healthy group merely because an isolated scout
		# sees an opponent. Retreat only a real local disadvantage, with at
		# least one full combat-equivalent deficit and a 1.35x ratio.
		var ratio:float=enemy_strength/maxf(0.25,own_strength+allied_strength)
		if enemy_strength<own_strength+allied_strength+0.85 or ratio<1.35:continue
		if chosen.is_empty() or ratio>float(chosen.ratio):
			chosen={"at":anchor.pos,"ratio":ratio,"own_strength":own_strength,"allied_strength":allied_strength,"enemy_strength":enemy_strength,"enemy_ids":opponents.map(func(e):return e.id),"local_ids":our_local.map(func(t):return t.id)}
	return chosen
func _ranking_distance(army:Array,at:Vector2i)->float:
	var distance:float=0.
	for a:Dictionary in army:distance+=float(state.map.distance(a.pos-at))
	return distance/float(army.size())
func _canonical(seat:int,at:Vector2i)->Vector2i:
	var map=state.map
	# R102 uses authored reflection (self-inverse seat_local), not
	# ring rotation. Exact old 4P ranking is preserved.
	if state.get_script()!=null and state.get_script().resource_path=="res://frontier_v45_civic_parallel_fronts_match_candidate.gd" and state.open_identity=="v102_parallel_fronts_equal_neutral_model_v1" and map.get_script()!=null and map.get_script().resource_path=="res://frontier_v45_civic_parallel_fronts_geometry_candidate.gd" and map.mirror_layout_id=="v102_parallel_fronts_equal_neutral_geometry_v1" and map.hex and map.width==337 and map.radius==168 and state.players.size()==6:
		return map.seat_local(at-state.players[seat].entry,seat)
	var q:Vector2i=map.rotate(at-state.players[seat].entry,posmod(-map.seat_turns(seat),6 if map.hex else 4))
	if map.mirrored_local_seat(seat):q=Vector2i(q.x+q.y,-q.y) if map.hex else Vector2i(q.x,-q.y)
	return q
func _rally_less(seat:int,a:Dictionary,b:Dictionary)->bool:
	if not is_equal_approx(float(a.score),float(b.score)):return a.score<b.score
	var x:Vector2i=_canonical(seat,a.at)
	var y:Vector2i=_canonical(seat,b.at)
	return x.x<y.x if x.x!=y.x else x.y<y.y
func _rally(seat:int,army:Array,enemies:Array)->Dictionary:
	var candidates:Array=[]
	# Public flag position is known, but ownership is read only after
	# current team sight. No presumed safety from fog/old flag state.
	for j:int in state.outposts.size():
		var flag:Dictionary=state.outposts[j]
		var at:Vector2i=flag.pos
		if not state._visible(seat,at):continue
		if flag.owner<0 or not state.allied(seat,flag.owner) or not _point_safe(enemies,at):continue
		candidates.append({"at":at,"flag":j,"score":_ranking_distance(army,at)})
	var home:Vector2i=state.players[seat].entry
	if state._visible(seat,home) and _point_safe(enemies,home):
		candidates.append({"at":home,"flag":-1,"score":_ranking_distance(army,home)+3.})
	if candidates.is_empty():return {}
	candidates.sort_custom(func(a,b):return _rally_less(seat,a,b))
	return candidates[0]
func _rally_valid(seat:int,row:Dictionary,enemies:Array)->bool:
	var at:Vector2i=row.at
	if not state._visible(seat,at) or not _point_safe(enemies,at):return false
	if row.flag<0:return at==state.players[seat].entry
	var flag:Dictionary=state.outposts[row.flag]
	return flag.pos==at and flag.owner>=0 and state.allied(seat,flag.owner)
func _safe_slot(seat:int,at:Vector2i,enemies:Array)->bool:
	# Do not inspect walkability or blockers before visibility.
	return state._visible(seat,at) and _point_safe(enemies,at) and state._free(at)
func _regroup_orders(seat:int,row:Dictionary,army:Array,enemies:Array,accepted:Callable)->bool:
	var reserved:Dictionary={}
	var probes:int=0
	var owned_order:bool=false
	var at:Vector2i=row.at
	var slots:Dictionary=row.slots
	# First reserve distinct already-selected physical rally cells only.
	for a:Dictionary in army:
		if not slots.has(a.id):continue
		var old:Vector2i=slots[a.id]
		if _safe_slot(seat,old,enemies) and ((a.mode=="idle" and a.pos==old) or (a.mode=="move" and a.goal==old)):
			reserved[old]=true
		else:slots.erase(a.id)
	for a:Dictionary in army:
		if slots.has(a.id):
			owned_order=true
			continue
		# Already physically safe in the rally zone: don't rewrite an
		# idle order, but cancel an active attack by issuing a normal move.
		if a.mode=="idle" and state.map.distance(a.pos-at)<=REFORM_RADIUS and _safe_slot(seat,a.pos,enemies) and not reserved.has(a.pos):
			slots[a.id]=a.pos;reserved[a.pos]=true;owned_order=true;continue
		for local:Vector2i in SLOT_OFFSETS:
			if probes>=MAX_PATH_PROBES:break
			var q:Vector2i=at+state.map.seat_local(local,seat)
			if reserved.has(q) or not _safe_slot(seat,q,enemies):continue
			probes+=1
			if not state.order_move(seat,a.id,q):continue
			slots[a.id]=q;reserved[q]=true;owned_order=true
			accepted.call(seat,"tactical_group_regroup",row.flag,a.id)
			_record(seat,"retreat_order",{"actor":a.id,"anchor":at,"slot":q,"flag":row.flag})
			break
	return owned_order
# Only the exact R102 casualty-muster caller may protect a lone living
# survivor. Existing local pressure still requires at least TWO currently
# visible opponents and the same real strength disadvantage/safe rally.
# All other callers retain their existing two-person minimum.
func tick(seat:int,army:Array,accepted:Callable,post_loss_muster:bool=false)->bool:
	var lone_survivor:bool=post_loss_muster and army.size()==1 and _r102_live_contact_scope() and seat>0 and seat<state.players.size() and state.players[seat].troop_ids.any(func(id):return state.people[id].hp<=0.)
	if army.size()<2 and not lone_survivor:
		cancel(seat);return false
	# Stable ordering; all passed actors are already live and own.
	var live:Array=army.duplicate()
	live.sort_custom(func(a,b):return a.id<b.id)
	var enemies:Array=_contacts(seat)
	var row:Dictionary=plans.get(seat,{})
	var pressure:Dictionary=_pressure(seat,live,enemies)
	if not row.is_empty():
		if state.ticks-row.started>=REGROUP_LIMIT:
			_record(seat,"regroup_timeout",{"anchor":row.at,"flag":row.flag})
			cancel(seat);cooldown[seat]=state.ticks+RETRY_COOLDOWN;return false
		if not _rally_valid(seat,row,enemies):
			var replacement:Dictionary=_rally(seat,live,enemies)
			if replacement.is_empty():
				cancel(seat);return false
			row.at=replacement.at;row.flag=replacement.flag;row.slots={};row.quiet_since=-1
			_record(seat,"regroup_retarget",{"anchor":row.at,"flag":row.flag})
		var clustered:bool=live.all(func(a):return state.map.distance(a.pos-row.at)<=REFORM_RADIUS)
		if clustered and pressure.is_empty():
			if row.quiet_since<0:row.quiet_since=state.ticks
			if state.ticks-row.quiet_since>=QUIET_TICKS:
				_record(seat,"regroup_complete",{"anchor":row.at,"flag":row.flag,"actors":live.map(func(a):return a.id)})
				cancel(seat);cooldown[seat]=state.ticks+RETRY_COOLDOWN;return false
		else:row.quiet_since=-1
	else:
		if pressure.is_empty() or state.ticks<int(cooldown.get(seat,0)):return false
		var rally:Dictionary=_rally(seat,live,enemies)
		if rally.is_empty():return false
		row={"started":state.ticks,"quiet_since":-1,"at":rally.at,"flag":rally.flag,"slots":{}}
		plans[seat]=row
		_record(seat,"visible_disadvantage",{"anchor":row.at,"flag":row.flag,"pressure":pressure})
	if _regroup_orders(seat,row,live,enemies,accepted):return true
	# No accepted/reused real move or safe idle position: yield to legacy
	# immediately rather than blocking AI for a fictional retreat.
	cancel(seat);cooldown[seat]=state.ticks+RETRY_COOLDOWN
	return false
