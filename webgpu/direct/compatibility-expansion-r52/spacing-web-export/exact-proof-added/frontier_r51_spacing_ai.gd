extends "res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd"
## Exact new model gate only. Existing V19 paid strategic behavior is
## inherited; old AI, controllers and codecs remain untouched.
const SpacingModel=preload("res://frontier_r50_timber_reserved_contacts_candidate.gd")
func _lab_model(g)->bool:
	return g!=null and g.get_script()==SpacingModel and g.players.size()==4 and g.open_identity==SpacingModel.OPEN_MODEL_IDS[4] and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and g.traffic_scope() and g.throughput_scope()
