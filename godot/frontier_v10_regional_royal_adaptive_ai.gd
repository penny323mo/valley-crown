extends "res://frontier_v10_regional_mobilization_adaptive_budget_ai.gd"
## Explicit optional research controller only. Same exact Royal V4 model and paid orders.
const RoyalMatch=preload("res://frontier_v10_regional_royal_council_match.gd")
const ROYAL_ADAPTIVE_POLICY:="regional_royal_adaptive_budget_visible_research_v3"
func _lab_model(g)->bool:
	return g!=null and g.get_script()==RoyalMatch and g.council_enabled() and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()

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
			# Own alive actor sight is radius 8. A genuine visible BFS route
			# with <=8 steps proves ANY ordinary shortest order_move path
			# stays in current own sight; no hidden obstacle can alter it.
			# Longer/detoured paths decline this optional staging action.
			if route.is_empty() or route.cells.size()>8:continue
			if a.mode=="move" and a.goal==q:continue
			var bank:Array=g.bank(seat);var from:Vector2i=a.pos
			if not g.order_move(seat,a.id,q):continue
			reserved[q]=true;_op_record(seat,"regional_mobilize_home",-1,a.id)
			mobilization_receipts.append({"tick":g.ticks,"seat":seat,"event":"assemble","actor":a.id,"from":from,"after_pos":a.pos,"goal":q,"bank_before":bank,"bank_after":g.bank(seat),"route":a.path.duplicate(),"all_visible":a.path.all(func(c):return g._visible(seat,c))})
			break
