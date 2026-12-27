extends "res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd"
## Distinct optional model scope. Every ordinary AI policy/fee/order remains inherited.
const StanceMatch=preload("res://frontier_current_timber_military_stance_match.gd")
func _lab_model(g)->bool:
	return g!=null and g.get_script()==StanceMatch and g.players.size()==4 and g.current_military_stance_scope() and g.open_identity==StanceMatch.OPEN_MODEL_IDS.get(g.players.size(),"") and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
