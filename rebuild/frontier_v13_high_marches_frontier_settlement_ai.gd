extends "res://frontier_v13_high_marches_ai_rev_b.gd"
const Candidate=preload("res://frontier_v13_high_marches_frontier_settlement_match.gd")
func _lab_model(g)->bool:
	return g!=null and g.get_script()==Candidate and g.settlement_enabled() and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
