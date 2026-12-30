extends "res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd"
## Exact new model gate only. Existing V19 paid strategic behavior is
## inherited; old AI, controllers and codecs remain untouched.
const SpacingModel=preload("res://frontier_r50_timber_reserved_contacts_candidate.gd")
func _lab_model(g)->bool:
	return g!=null and g.get_script()==SpacingModel and g.players.size()==4 and (g.open_identity==SpacingModel.OPEN_MODEL_IDS[4] or g.r192_river_identity()) and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and g.traffic_scope() and g.throughput_scope()

## Separate source candidate: only existing expansion decisions may use
## visible-contact tactical reform; all exact existing model fences stay.
const TacticalReform=preload("res://frontier_r66_tactical_regroup.gd")
var tactical_reform
var _reform_visited:Dictionary={}
func _init(state,human:int=0,seed_value:int=1):
	super(state,human,seed_value)
	tactical_reform=TacticalReform.new(state)
func _play(seat:int)->void:
	# Clear the expansion retreat intention when overriding home defence
	# becomes necessary; inherited home/paid logic still owns this update.
	if tactical_reform!=null and _selected(seat) and _home_enemy(seat,match_state.players[seat]):
		tactical_reform.cancel(seat)
	_reform_visited.erase(seat)
	super._play(seat)
	if tactical_reform!=null and not _reform_visited.has(seat):tactical_reform.cancel(seat)
func _expand(seat:int,army:Array):
	if _selected(seat) and not _home_enemy(seat,match_state.players[seat]) and tactical_reform!=null:
		_reform_visited[seat]=true
		var protected_guard:int=-1
		# Protected worker-expedition guard is not moved by this feature.
		if retained_guards.has(seat):protected_guard=int(retained_guards[seat].guard)
		var supply_guard:int=int(supply[seat].guard)
		var mobile:Array=army.filter(func(t):return t.hp>0. and t.seat==seat and t.kind!="worker" and t.id!=protected_guard and t.id!=supply_guard)
		if tactical_reform.tick(seat,mobile,Callable(self,"_op_record")):return
	super._expand(seat,army)

## Paid population growth is deliberately subordinate to every inherited
## purchase, defense, charter, recovery and secure siege decision.
const CompetitiveGrowth=preload("res://frontier_r76_competitive_growth.gd")
const R76ResearchPolicy=preload("res://frontier_r76_research_ai_policy.gd")
var competitive_growth=CompetitiveGrowth.new()
func _economy(seat:int,p:Dictionary)->void:
	var g=match_state
	var before:Array=g.bank(seat)
	var worker_before:Dictionary={}
	if _selected(seat):
		for id:int in p.worker_ids:
			var a:Dictionary=g.people[id]
			worker_before[id]=[a.mode,a.job,a.phase,a.goal,a.cargo,a.work]
	super._economy(seat,p)
	if not _selected(seat) or before!=g.bank(seat):return
	if _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat):return
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field<4 or p.age<2:return
	var reserve:Dictionary=_reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat))
	if reserve.kind!="" or (budget.has(seat) and budget[seat]!=[0,0,0]):return
	# Retention of the ordinary preferred recruit + claim fee, even when
	# the inherited bank did not spend because production was busy.
	var surplus_reserve:Array=ordinary.goal.duplicate()
	var unchanged:Array=[]
	for id:int in _workers(seat,p):
		var a:Dictionary=g.people[id]
		if worker_before.has(id) and worker_before[id]==[a.mode,a.job,a.phase,a.goal,a.cargo,a.work]:
			unchanged.append(id)
	# Record actual current worker commands immediately before this lower
	# priority growth step, not its diagnostic tape (never decision input).
	var before_growth:Dictionary={}
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		before_growth[id]=[a.mode,a.job,a.phase,a.goal,a.cargo,a.work,a.cursor,a.pace]
	var old_ready:int=p.worker_ready
	var old_sites:int=g.sites.size()
	competitive_growth.tick(g,seat,p,ordinary.field,surplus_reserve,unchanged,Callable(self,"_op_record"))
	# Only the last unused economy decision may consider research. No
	# same-step spending or competing hire/build/resume/idle reassignment.
	if before!=g.bank(seat) or old_ready!=p.worker_ready or old_sites!=g.sites.size():return
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if before_growth.get(id)!=[a.mode,a.job,a.phase,a.goal,a.cargo,a.work,a.cursor,a.pace]:return
	R76ResearchPolicy.consider(self,seat,p,before,surplus_reserve)
