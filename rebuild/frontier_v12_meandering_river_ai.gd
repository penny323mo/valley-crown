extends "res://guard_bounded_second_haul_ai.gd"
## Explicit new private map controller, no old Regional or Royal model alias.
const RiverMatch=preload("res://frontier_v12_meandering_river_match.gd")
const RIVER_AI_POLICY="meandering_river_bounded_haul_lab_v1"
func _lab_model(g)->bool:
	return g!=null and g.get_script()==RiverMatch and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
