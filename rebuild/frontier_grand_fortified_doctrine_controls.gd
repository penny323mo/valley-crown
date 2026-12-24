extends "res://frontier_grand_doctrine_controls.gd"
## Exact V7 subtype; same ordinary paid Market command UI.
const FortifiedModel=preload("res://frontier_compact_fortified_match.gd")
func _v6()->bool:
	return view!=null and view.compact_v7_slot_active() and view.sim.get_script()==FortifiedModel and view.sim.doctrine_enabled()
