extends "res://frontier_realm_compact_doctrine_ai.gd"
## Same decisions as V6; private exact V7 acceptance only. No new policy.
const FortifiedModel=preload("res://frontier_compact_fortified_match.gd")
func _selected(seat:int)->bool:
	return super._enabled() and match_state.get_script()==FortifiedModel and match_state.doctrine_enabled() and match_state._can_order(seat) and seat!=human_seat

func _observe_doctrines():
	# Observation only, no resource or decision mutation. Even a defeated
	# seat will be observed at the next update boundary.
	var g=match_state
	if g.get_script()!=FortifiedModel or not g.doctrine_enabled():return
	for seat:int in doctrine_pending.keys():
		var row:Dictionary=doctrine_pending[seat]
		var p:Dictionary=g.players[seat]
		if p.charter_pending==row.choice and p.charter_site==row.site:continue
		var outcome:="completed" if p.charter_choice==row.choice else "cancelled"
		doctrine_observed.append({"tick":g.ticks,"seat":seat,"kind":outcome,"site":row.site,"choice":row.choice,"paid_tick":row.tick,"ready":row.ready})
		doctrine_pending.erase(seat)

