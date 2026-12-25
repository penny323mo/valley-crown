extends "res://frontier_v10_regional_bounded_ai.gd"
## New typed Royal Regional controller preserves exact prior ordinary behavior.
## Council AI adoption and Market policy intentionally NOT implemented.
const RoyalMatch=preload("res://frontier_v10_regional_royal_council_match.gd")
const ROYAL_AI_POLICY:="regional_royal_v4_existing_ordinary"
func _lab_model(g)->bool:
	return g!=null and g.get_script()==RoyalMatch and g.council_enabled() and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
