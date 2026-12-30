extends "res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd"
## Exact new model gate only. Existing V19 paid strategic behavior is
## inherited; old AI, controllers and codecs remain untouched.
const SpacingModel=preload("res://frontier_r50_timber_reserved_contacts_candidate.gd")
func _lab_model(g)->bool:
	return g!=null and g.get_script()==SpacingModel and g.players.size()==4 and g.open_identity==SpacingModel.OPEN_MODEL_IDS[4] and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and g.traffic_scope() and g.throughput_scope()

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
