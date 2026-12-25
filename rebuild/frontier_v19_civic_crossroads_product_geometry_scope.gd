extends RefCounted
const Standard=preload("res://frontier_v15_civic_crossroads_match.gd")
const Timber=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
static func exact(g)->bool:
	return g!=null and g.get_script() in [Standard,Timber] and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
