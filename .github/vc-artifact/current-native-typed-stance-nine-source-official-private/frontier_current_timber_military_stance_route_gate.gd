extends RefCounted
## Private, explicit product QA only. No public/native title exposure by default.
## Future Web authorization is a separate exact source and actual browser gate.
const Route=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
static var qa_native_stance_enabled:bool=false
static func enabled()->bool:
	return qa_native_stance_enabled and not OS.has_feature("web") and Route.ordinary_active()
static func count_allowed(count:int)->bool:return count==4 and enabled()
