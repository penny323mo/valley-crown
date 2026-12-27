extends RefCounted
const Standard=preload("res://frontier_v15_civic_crossroads_match.gd")
const Timber=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const Stance=preload("res://frontier_current_timber_military_stance_match.gd")
const StanceGate=preload("res://frontier_current_timber_military_stance_route_gate.gd")
static func exact(g)->bool:
	if g!=null and g.get_script() in [Standard,Timber]:return g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
	return g!=null and g.get_script()==Stance and StanceGate.count_allowed(g.players.size()) and g.current_military_stance_scope() and g.players.size()==4 and g.map!=null and not g.map.hex and g.map.radius==128 and g.map.width==257 and g.map.mirror_layout_id=="v15_civic_crossroads_4p_geometry_v1" and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
