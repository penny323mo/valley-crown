extends "res://guard_bounded_second_haul_ai.gd"
## Explicit new regional geometry only. Same actual paid/guarded bounded policy.
const RegionalMatch=preload("res://frontier_v13_high_marches_match_rev_b.gd")
const REGIONAL_AI_POLICY:="high_marches_bounded_haul_v2"
func _lab_model(g)->bool:
	return g!=null and g.get_script()==RegionalMatch and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
