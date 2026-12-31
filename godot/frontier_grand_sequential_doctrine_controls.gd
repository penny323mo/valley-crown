extends "res://frontier_grand_fortified_doctrine_controls.gd"
## Distinct V8 exact controller/slot, shared unchanged paid doctrine mechanics.
func _v6()->bool:
	return view!=null and view.compact_v8_slot_active() and view.sim.get_script()==FortifiedModel and view.sim.doctrine_enabled()
