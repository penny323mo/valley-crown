extends "res://guard_bounded_second_haul_ai.gd"
## Candidate only: 6-seat opening doctrine. Exact same paid economy and
## ordinary military actions. No free troop, hidden player knowledge,
## global truce, damage immunity, changed map, or other-seat special case.
## A first local frontier expedition keeps an ordinary home guard and
## does not rush a second sector before genuine paid reinforcements.
const OPENING_POLICY="openlands_six_local_frontier_opening_v1"
const OPENING_CAP:=340
const LOCAL_ALERT_RADIUS:=7
var opening_trace:Array=[] # diagnostics only; all state is existing campaign/actors.
func _opening_active(seat:int)->bool:
	var g=match_state
	if not _selected(seat) or g.players.size()!=6 or g.ticks>=OPENING_CAP:return false
	var p:Dictionary=g.players[seat]
	var living_count:int=p.troop_ids.filter(func(id):return g.people[id].hp>0. and g.people[id].kind!="siege_crew").size()
	# Ordinary initial roster is exactly spear+bow. The third living paid
	# reinforcement is actual, not a queue/free grant or deadline cheat.
	if p.troop_ids.size()>2 and living_count>=3:return false
	return true
func _nearest_opening_flag(seat:int,origin:Vector2i)->int:
	var g=match_state;var p:Dictionary=g.players[seat];var plan:Dictionary=campaigns[seat]
	# All public outer flag terrain positions and own entry are fixed
	# scenario geometry. Never use unknown flag ownership or stock.
	var radius:=9999;var choices:Array[int]=[]
	for j:int in range(1,g.outposts.size()):
		var d:int=g.map.distance(g.outposts[j].pos-p.entry)
		if d<radius:choices.clear();radius=d
		if d==radius:choices.append(j)
	if plan.flag in choices:return plan.flag
	var chosen:=-1;var score:=INF
	for j:int in choices:
		var at:Vector2i=g.outposts[j].pos
		var rank:float=float(g.map.distance(origin-at))
		for i:int in campaigns.size():
			if i!=seat and i!=human_seat and g.allied(seat,i) and campaigns[i].flag==j:rank+=16.
		if g._visible(seat,at):
			if g.outposts[j].owner>=0 and g.allied(seat,g.outposts[j].owner):rank+=12.
		rank+=float(posmod(plans[seat].tie+j*137,500))/1000.
		if rank<score:score=rank;chosen=j
	return chosen
func _opening_log(seat:int,kind:String,id:int,flag:int,extra:Dictionary={}):
	var r:Dictionary={"tick":match_state.ticks,"seat":seat,"kind":kind,"actor":id,"flag":flag,"bank":match_state.bank(seat)}
	r.merge(extra);opening_trace.append(r)
func _go_home_opening(seat:int,a:Dictionary,flag:int):
	var g=match_state;var home:Vector2i=g.players[seat].entry
	# An existing remote-frontier attack is not automatically home
	# defense; preserve only an actual current-visible local threat.
	if a.mode=="attack" and a.attack.get("kind","")=="unit" and g.people.has(a.attack.get("id",-1)):
		var e:Dictionary=g.people[a.attack.id]
		if g._visible(seat,e.pos) and e.hp>0. and not g.allied(seat,e.seat) and g.map.distance(e.pos-home)<=14:return
	if g.map.distance(a.pos-home)<=5 and a.mode=="idle":return
	if a.mode=="move" and a.goal==home:return
	if g.order_move(seat,a.id,home):_op_record(seat,"campaign_muster",-1,a.id);_opening_log(seat,"home_guard",a.id,flag,{"goal":home})
func _local_frontier_defense(seat:int,a:Dictionary,flag:int)->bool:
	var g=match_state;var at:Vector2i=g.outposts[flag].pos
	# Only current visible military already close to the frontier.
	var target:=-1;var distance:=999
	if g.map.distance(a.pos-at)>LOCAL_ALERT_RADIUS:return false
	if a.mode=="attack" and a.attack.get("kind","")=="unit" and g.people.has(a.attack.get("id",-1)):
		var e:Dictionary=g.people[a.attack.id]
		if g._visible(seat,e.pos) and e.hp>0. and not g.allied(seat,e.seat) and e.kind!="worker" and g.map.distance(e.pos-at)<=LOCAL_ALERT_RADIUS:return true
	for e:Dictionary in g.people.values():
		if not g._visible(seat,e.pos):continue
		if e.hp<=0. or e.kind=="worker" or g.allied(seat,e.seat) or g.map.distance(e.pos-at)>LOCAL_ALERT_RADIUS:continue
		var d:int=g.map.distance(e.pos-a.pos)
		if d<distance:target=e.id;distance=d
	if target>=0 and g.attack(seat,a.id,"unit",target):
		_op_record(seat,"campaign_attack_unit",target,a.id)
		_opening_log(seat,"local_visible_contest",a.id,flag,{"target":target,"target_pos":g.people[target].pos})
		return true
	return false
func _expand(seat:int,army:Array):
	if not _opening_active(seat):
		super._expand(seat,army);return
	var g=match_state;var p:Dictionary=g.players[seat]
	# The parent's actual retained-worker guard remains exclusive.
	var guard:=_retained_guard(seat)
	var mobile:Array=army.filter(func(t):return t.id!=guard and t.hp>0. and t.kind!="siege_crew")
	if mobile.is_empty():return
	var all_count:int=p.troop_ids.filter(func(id):return g.people[id].hp>0.).size()
	# Urgent ordinary own-home threat remains superior to an expedition.
	if _home_enemy(seat,p):
		for a:Dictionary in mobile:_go_home_opening(seat,a,campaigns[seat].flag)
		return
	if all_count<2:
		for a:Dictionary in mobile:_go_home_opening(seat,a,campaigns[seat].flag)
		return
	# Keep one actual initial bow/other soldier home rather than sending
	# the entire pair. Use one ordinary real scout, preferring existing spear.
	var scouts:Array=mobile.filter(func(a):return a.kind=="spear")
	var scout:Dictionary=scouts[0] if not scouts.is_empty() else mobile[0]
	var j:int=_nearest_opening_flag(seat,scout.pos)
	if j<0:return
	campaigns[seat].flag=j
	for a:Dictionary in mobile:
		if a.id!=scout.id:_go_home_opening(seat,a,j)
	var f:Dictionary=g.outposts[j];var at:Vector2i=f.pos
	if _local_frontier_defense(seat,scout,j):return
	if g._visible(seat,at):
		var before:Array=g.bank(seat)
		if f.owner<0 and g.claim(seat,j):
			_op_record(seat,"campaign_claim",j);_opening_log(seat,"ordinary_paid_local_claim",scout.id,j,{"at":at,"before":before,"after":g.bank(seat),"fee":g.CLAIM_PRICE.duplicate()});return
		if f.owner>=0 and not g.allied(seat,f.owner) and g.map.distance(scout.pos-at)<=LOCAL_ALERT_RADIUS:
			if scout.mode=="attack" and scout.attack.get("kind","")=="outpost" and scout.attack.get("id",-1)==j:return
			if g.attack(seat,scout.id,"outpost",j):_op_record(seat,"campaign_attack_flag",j,scout.id);_opening_log(seat,"local_visible_flag_attack",scout.id,j);return
	# If claimed, remain physical guard; never seek a second distant flag
	# before the ordinary reinforcement/cap gate. Return from old chase.
	if g.map.distance(scout.pos-at)<=3 and scout.mode=="idle":return
	if scout.mode=="move" and scout.goal==at:return
	if g.order_move(seat,scout.id,at):
		_op_record(seat,"campaign_scout_flag",j,scout.id)
		_opening_log(seat,"local_scout_or_hold",scout.id,j,{"goal":at})
