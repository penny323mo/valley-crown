extends "res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd"
## Explicit new model admission only. No changed AI policy.
const RiverwoodMatch=preload("res://frontier_v23_crossroads_riverwood_match.gd")
func _lab_model(g)->bool:
	return g!=null and g.get_script()==RiverwoodMatch and g.riverwood_enabled() and g.open_identity==RiverwoodMatch.OPEN_MODEL_IDS.get(g.players.size(),"") and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
