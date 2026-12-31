extends "res://frontier_v10_regional_bounded_ai.gd"
## Separate strategic opening candidate, unchanged ordinary model and economy.
const MOBILIZATION_POLICY:="regional_mixed_opening_mobilization_research_v1"
const MOBILIZATION_DEADLINE:=650
const MOBILIZATION_RADIUS:=6
const MOBILIZATION_MIN:=4
var mobilization:Dictionary={}
var mobilization_receipts:Array=[]
func _init(state,human:int=0,seed_value:int=1):
	super(state,human,seed_value)
	for p:Dictionary in state.players:
		mobilization[p.seat]={"phase":"mobilizing" if state.ticks==0 else "ordinary","started":state.ticks,"deadline":state.ticks+MOBILIZATION_DEADLINE,"ended":-1,"reason":"","initial":p.troop_ids.slice(0,2)}
func _mobilization_end(seat:int,reason:String):
	var row:Dictionary=mobilization[seat]
	if row.phase!="mobilizing":return
	row.phase="ordinary";row.ended=match_state.ticks;row.reason=reason
	mobilization_receipts.append({"tick":match_state.ticks,"seat":seat,"event":"end","reason":reason,"state":row.duplicate(true),"bank":match_state.bank(seat)})
func _mobilization_army(seat:int,p:Dictionary)->Array:
	var g=match_state;var rows:Array=[]
	for id:int in p.troop_ids:
		var a:Dictionary=g._actor(seat,id)
		if a.is_empty():continue
		rows.append(a)
	return rows
func _mobilization_cell(seat:int,q:Vector2i,p:Dictionary)->bool:
	var g=match_state
	return g.map.distance(q-p.entry)<=MOBILIZATION_RADIUS and g.home_survey[seat].has(q) and g._visible(seat,q) and g._free(q) and not g.live_flag_stock_at(q)
func _mobilization_ready(seat:int,p:Dictionary,army:Array)->bool:
	if army.size()<MOBILIZATION_MIN:return false
	var old:Array=mobilization[seat].initial
	if army.filter(func(a):return not old.has(a.id)).size()<2:return false
	if not army.any(func(a):return a.kind=="spear") or not army.any(func(a):return a.kind=="bow"):return false
	var unique:Dictionary={}
	for a:Dictionary in army:
		if unique.has(a.pos):return false
		unique[a.pos]=true
	return army.all(func(a):return a.mode=="idle" and _mobilization_cell(seat,a.pos,p))
func _mobilization_assemble(seat:int,p:Dictionary,army:Array):
	var g=match_state;var reserved:Dictionary={};var occupied:Dictionary={};var handled:Dictionary={}
	for a:Dictionary in g.people.values():
		if g._visible(seat,a.pos) and a.hp>0.:occupied[a.pos]=a.id
	var ordered:Array=army.duplicate();ordered.sort_custom(func(a,b):return a.id<b.id)
	for a:Dictionary in ordered:
		var q:Vector2i=a.pos if a.mode=="idle" else a.goal
		if not _mobilization_cell(seat,q,p) or reserved.has(q) or (occupied.has(q) and occupied[q]!=a.id):continue
		if a.mode!="idle" and not (a.mode=="move" and a.path.slice(a.cursor).all(func(c):return g._visible(seat,c) and g._free(c))):continue
		reserved[q]=true;handled[a.id]=true
	for a:Dictionary in ordered:
		if handled.has(a.id) or not g._visible(seat,a.pos):continue
		var choices:Array=[]
		for q:Vector2i in g.map.area(p.entry,MOBILIZATION_RADIUS):
			if not _mobilization_cell(seat,q,p) or reserved.has(q) or (occupied.has(q) and occupied[q]!=a.id):continue
			choices.append(q)
		choices.sort_custom(func(x,y):
			var dx:int=g.map.distance(x-a.pos);var dy:int=g.map.distance(y-a.pos)
			return dx<dy if dx!=dy else _canonical_less(seat,x,y,p.entry))
		for q:Vector2i in choices.slice(0,3):
			var route:Dictionary=g._repair_path(seat,a.pos,[q])
			if route.is_empty():continue
			if a.mode=="move" and a.goal==q:continue
			var bank:Array=g.bank(seat);var from:Vector2i=a.pos
			if not g.order_move(seat,a.id,q):continue
			reserved[q]=true;_op_record(seat,"regional_mobilize_home",-1,a.id)
			mobilization_receipts.append({"tick":g.ticks,"seat":seat,"event":"assemble","actor":a.id,"from":from,"after_pos":a.pos,"goal":q,"bank_before":bank,"bank_after":g.bank(seat),"route":a.path.duplicate(),"all_visible":a.path.all(func(c):return g._visible(seat,c))})
			break
func _play(seat:int)->void:
	if not _selected(seat) or not mobilization.has(seat) or mobilization[seat].phase!="mobilizing":super._play(seat);return
	var g=match_state;var p:Dictionary=g.players[seat]
	var army:=_mobilization_army(seat,p)
	if _home_enemy(seat,p) or retained_guards.has(seat) or satellite_expeditions.has(seat) or army.any(func(a):return a.mode=="attack" or a.kind=="siege_crew" or counter_active.has(a.id)):
		_mobilization_end(seat,"urgent_or_existing_engagement");super._play(seat);return
	if g.ticks>=mobilization[seat].deadline:
		_mobilization_end(seat,"bounded_timeout");super._play(seat);return
	if _mobilization_ready(seat,p,army):
		mobilization_receipts.append({"tick":g.ticks,"seat":seat,"event":"actual_cohort","actors":army.map(func(a):return {"id":a.id,"kind":a.kind,"hp":a.hp,"pos":a.pos}),"bank":g.bank(seat),"initial":mobilization[seat].initial.duplicate()})
		_mobilization_end(seat,"paid_mixed_cohort")
		super._play(seat);return
	mobilization_receipts.append({"tick":g.ticks,"seat":seat,"event":"opening_decision","actors":army.map(func(a):return {"id":a.id,"kind":a.kind,"hp":a.hp,"pos":a.pos,"mode":a.mode}),"bank":g.bank(seat)})
	_economy(seat,p)
	if retained_guards.has(seat) or satellite_expeditions.has(seat) or army.any(func(a):return counter_active.has(a.id)):
		_mobilization_end(seat,"ordinary_priority_started");return
	_mobilization_assemble(seat,p,army)
