extends "res://frontier_v16_civic_crossroads_affordable_ai.gd"
## Same qualified paid behavior, exact new model only.
const TimberMatch=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
func _lab_model(g)->bool:
	return g!=null and g.get_script()==TimberMatch and g.open_identity==TimberMatch.OPEN_MODEL_IDS.get(g.players.size(),"") and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
