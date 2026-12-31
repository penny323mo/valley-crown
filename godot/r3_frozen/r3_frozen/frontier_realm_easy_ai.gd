extends "res://r3_frozen/frontier_realm_ai.gd"
## Explicit learning opponent: deliberately slower decisions and visible
## defensive priorities. No model stats, resources, clock or orders changed.
const EASY_DECISION_TICKS=26
var easy_receipts:Array=[]
var easy_round:=0
func update()->void:
	if not _enabled():super.update();return
	if match_state.winner>=0 or match_state.ticks<next_tick:return
	next_tick=match_state.ticks+EASY_DECISION_TICKS
	var count:int=match_state.players.size()
	var first:=posmod(easy_round,count) if count>0 else 0
	easy_round+=1
	for i:int in count:
		var seat:=posmod(first+i,count)
		if seat==human_seat or match_state.players[seat].hp<=0:continue
		_play(seat)
func _hold_home(seat:int,army:Array,point:Vector2i):
	for t:Dictionary in army:
		var enemy:=_enemy_near(seat,t,point,14)
		if enemy>=0:
			if t.mode=="attack" and t.attack.kind=="unit" and t.attack.id==enemy:continue
			if match_state.attack(seat,t.id,"unit",enemy):_op_record(seat,"easy_home_defend",enemy,t.id);continue
		if match_state.map.distance(t.pos-point)<=5:
			if (t.mode=="attack" or (t.mode=="move" and t.goal!=point)) and match_state.order_move(seat,t.id,point):_op_record(seat,"easy_home_return",-1,t.id)
			continue
		if t.mode=="move" and t.goal==point:continue
		if match_state.order_move(seat,t.id,point):_op_record(seat,"easy_home_return",-1,t.id)
func _play(seat:int)->void:
	if not _enabled():super._play(seat);return
	var p:Dictionary=match_state.players[seat]
	_economy(seat,p)
	var army:Array=[]
	for id:int in p.troop_ids:
		var t:Dictionary=match_state.people[id]
		if t.hp>0:army.append(t)
	if army.is_empty():return
	var urgent:=_home_enemy(seat,p)
	var sorted:=army.duplicate()
	sorted.sort_custom(func(a,b):
		return match_state.map.distance(a.pos-p.entry)<match_state.map.distance(b.pos-p.entry))
	# Maintain two actual nearest home defenders rather than emptying home.
	# A real home raid recalls the local field, not the entire map.
	var reserve:int=mini(2,sorted.size())
	var home:Array=sorted.slice(0,reserve)
	var mobile:Array=sorted.slice(reserve)
	if urgent:
		_hold_home(seat,home,p.entry)
		for t:Dictionary in mobile:
			if match_state.map.distance(t.pos-p.entry)<=18:_hold_home(seat,[t],p.entry)
		return
	_hold_home(seat,home,p.entry)
	if mobile.is_empty():return
	# Early opposing civilization scouts and claims actual neutral supply,
	# but commits only limited field patrols until its own earned castle age.
	# This is policy restraint, never player immunity: all commands remain legal.
	if p.age<3 or mobile.size()<5:
		var scouts:Array=mobile.slice(0,mini(2,mobile.size()))
		_expand(seat,scouts)
		_hold_home(seat,mobile.slice(scouts.size()),p.entry)
		return
	var guardable:Array=mobile.filter(func(t):return t.kind!="siege_crew")
	if guardable.is_empty():return
	var guard:=_supply_guard(seat,guardable)
	var attackers:Array=mobile.filter(func(t):return t.id!=guard)
	var mixed:bool=attackers.any(func(t):return t.kind=="spear") and attackers.any(func(t):return t.kind=="bow")
	var flag:int=supply[seat].flag
	if guard>=0 and attackers.size()>=4 and mixed and _flag_secure(seat,flag) and match_state.map.distance(match_state.people[guard].pos-match_state.outposts[flag].pos)<=4:
		committed[seat]=attackers
		easy_receipts.append({"tick":match_state.ticks,"seat":seat,"age":p.age,"home_reserve":home.map(func(t):return t.id),"escort":attackers.size(),"flag":flag})
		_castle_pressure(seat,attackers)
		committed.erase(seat);return
	if guard>=0:_expand(seat,attackers)
	else:_expand(seat,mobile)
