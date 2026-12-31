extends RefCounted
const Model=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
static func fresh(count:int)->Variant:
	if not Model.OPEN_MODEL_IDS.has(count):return null
	var g:=Model.new()
	if not g.setup(count,"grand_estates_realm","stronghold","belt","plain",Model.VALLEY_COMPACT_HALL_COMBAT,0,Model.OPEN_MODEL_PROFILE,Model.OPEN_MODEL_IDS[count]):return null
	return g if g.roster_enabled() else null
