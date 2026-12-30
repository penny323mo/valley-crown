extends "res://frontier_v36_civic_crossroads_food_access_ai.gd"
## The existing paid strategic controller with an explicit new model fence.
## No change to target policy, timing, resource access or AI fairness claim.
const ParallelModel=preload("res://frontier_v45_civic_parallel_fronts_match_candidate.gd")
func _lab_model(g)->bool:
	return g!=null and g.get_script()==ParallelModel and g.players.size()==6 and g.open_identity==ParallelModel.PARALLEL_MODEL_ID and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
