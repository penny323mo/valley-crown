extends "res://frontier_r46_parallel_fronts_ai.gd"
## Fresh-only native R102 learning opponent. Existing Realm difficulty
## identifier `practice`, but not the old Realm/model or normal saved wire.
## No fee/stat/stock/clock changes. Parent continues all normal defensive,
## safe route, siege, guard and real paid construction authority.
const NATIVE_DIFFICULTY:="practice"
const PRACTICE_ECONOMY_TICKS:=26
const PRACTICE_HOME_RESERVE:=2
const PRACTICE_SCOUTS:=2

func practice_scope(seat:int)->bool:
	return not OS.has_feature("web") and _selected(seat) and _satellite_first_flag()==0 and human_seat==0 and match_state.home_food_handoff_seat==0

func _economy(seat:int,p:Dictionary)->void:
	if not practice_scope(seat):super._economy(seat,p);return
	# The native scheduler and military reaction still run every 13
	# ticks. Only an optional new economy decision waits for the next
	# 26-tick beat; never postpone actual emergency repair/guard/recall.
	if _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat) or r165_plan.has(seat) or not _r359_active_repairs(seat,p).is_empty() or posmod(match_state.ticks-1,PRACTICE_ECONOMY_TICKS)<DECISION_TICKS:
		super._economy(seat,p)

func _expand(seat:int,army:Array):
	var g=match_state
	if not practice_scope(seat):super._expand(seat,army);return
	var p:Dictionary=g.players[seat]
	# Castle-age tactics, real combat, retreat and active supply duties
	# retain the full exact normal doctrine. Practice only restrains the
	# early voluntary map expansion, not actual battle abilities.
	if p.age>=3 or _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat) or r102_tactical_reform.plans.has(seat) or army.any(func(a):return a.mode=="attack" or a.kind=="siege_crew" or counter_active.has(a.id)):
		super._expand(seat,army);return
	var protected:Array=_r165_guard_ids(seat)
	var home:Array=army.filter(func(a):return a.seat==seat and a.hp>0. and a.kind in ["spear","bow","horse","armour"] and not protected.has(a.id) and g._visible(seat,a.pos) and g.map.distance(a.pos-p.entry)<=14 and (a.mode=="idle" or (a.mode=="move" and g.map.distance(a.goal-p.entry)<=14)))
	# Fail open to the existing defensive/strategic authority if no
	# authentic home reserve can presently be retained. No synthetic
	# worker/guard, unsafe recall path, or extra strategic state.
	if home.size()<PRACTICE_HOME_RESERVE:super._expand(seat,army);return
	home.sort_custom(func(a,b):var da:int=g.map.distance(a.pos-p.entry);var db:int=g.map.distance(b.pos-p.entry);return da<db if da!=db else a.id<b.id)
	var reserve:Array=home.slice(0,PRACTICE_HOME_RESERVE)
	var mobile:Array=army.filter(func(a):return not reserve.any(func(r):return r.id==a.id))
	var away:Array=mobile.filter(func(a):return g.map.distance(a.pos-p.entry)>14 or (a.mode=="move" and g.map.distance(a.goal-p.entry)>14))
	# Never strand surviving patrols previously dispatched by a valid
	# combat/retreat/guard override. Existing parent owns those cases.
	if away.size()>PRACTICE_SCOUTS:super._expand(seat,army);return
	mobile.sort_custom(func(a,b):return away.has(a) if away.has(a)!=away.has(b) else a.id<b.id)
	var scouts:Array=mobile.slice(0,PRACTICE_SCOUTS)
	if not scouts.is_empty():super._expand(seat,scouts)
