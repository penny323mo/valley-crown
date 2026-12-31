extends "res://guard_bounded_second_haul_ai.gd"
## Explicit new regional geometry only. Same actual paid/guarded bounded policy.
const RegionalMatch=preload("res://frontier_v14_civic_scale_match_v2.gd")
const REGIONAL_AI_POLICY:="civic_scale_bounded_haul_v2"
func _lab_model(g)->bool:
	return g!=null and g.get_script()==RegionalMatch and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
