extends RefCounted
const Standard=preload("res://frontier_v15_civic_crossroads_match.gd")
const Riverwood=preload("res://frontier_v23_crossroads_riverwood_match.gd")
const Timber=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
static func exact(g)->bool:
	if g!=null and g.get_script()==Riverwood:return g.riverwood_enabled() and g.players.size()==4 and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
	return g!=null and g.get_script() in [Standard,Timber] and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
