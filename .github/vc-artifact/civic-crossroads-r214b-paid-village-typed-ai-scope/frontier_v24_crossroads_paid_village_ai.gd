extends "res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd"
## Explicit new paid-village model admission only; same original AI policy.
const PaidVillageMatch=preload("res://frontier_v24_crossroads_paid_village_match.gd")
const PAID_VILLAGE_AI_ID:="crossroads_paid_village_unchanged_policy_v1"
func _lab_model(g)->bool:
	return g!=null and g.get_script()==PaidVillageMatch and g.village_enabled() and g.open_identity==PaidVillageMatch.OPEN_MODEL_IDS.get(g.players.size(),"") and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
