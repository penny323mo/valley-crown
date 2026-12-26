extends RefCounted
const Model=preload("res://frontier_v23_crossroads_riverwood_match.gd")
static func fresh(count:int)->Variant:
 if not Model.RIVER_IDS.has(count):return null
 var g:=Model.new()
 if not g.setup(count,"grand_estates_realm","stronghold","belt","plain",Model.VALLEY_COMPACT_HALL_COMBAT,0,Model.RIVER_PROFILE,Model.RIVER_IDS[count]):return null
 return g if g.riverwood_enabled() else null
