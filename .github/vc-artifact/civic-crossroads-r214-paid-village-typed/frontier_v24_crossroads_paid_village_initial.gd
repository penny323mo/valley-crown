extends RefCounted
const Model=preload("res://frontier_v24_crossroads_paid_village_match.gd")
static func pristine(count:int)->Variant:
 if not Model.VILLAGE_IDS.has(count):return null
 var g:=Model.new()
 if not g.setup(count,"grand_estates_realm","stronghold","belt","plain",Model.VALLEY_COMPACT_HALL_COMBAT,0,Model.VILLAGE_PROFILE,Model.VILLAGE_IDS[count]):return null
 return g if g.village_base_scope() else null
static func fresh(count:int)->Variant:
 var g=pristine(count)
 if g==null or not g.complete_paid_village():return null
 return g if g.village_enabled() else null
