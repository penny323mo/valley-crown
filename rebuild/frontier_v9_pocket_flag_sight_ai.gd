extends "res://frontier_v9_roster_preview_ai.gd"
## Only the new independently identified optional flag sight scenario.
const FlagModel=preload("res://frontier_v9_openlands_pocket_flag_sight_match.gd")
func _lab_model(g)->bool:
	return g.get_script()==FlagModel and g.roster_enabled() and g.satellite_enabled()
