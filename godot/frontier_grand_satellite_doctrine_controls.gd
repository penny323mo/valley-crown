extends "res://frontier_grand_sequential_doctrine_controls.gd"
## Exact V9 subtype only. Existing paid doctrine actions unchanged.
const SatelliteModel=preload("res://frontier_compact_satellite_match.gd")
func _v6()->bool:
	return view!=null and view.compact_v9_slot_active() and view.sim.get_script()==SatelliteModel and view.sim.satellite_enabled() and view.sim.doctrine_enabled()
