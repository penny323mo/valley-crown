extends RefCounted
## Private fresh native construction. No old session/slot is opened.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
static func start(preset:String,count:int,seed:int)->Dictionary:
	var practice:bool=preset==Scope.PRACTICE_PRESET and not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and seed==6
	var alternate:bool=preset==Scope.R218_PRESET and Scope.Model.r218_variant_requested()
	var large:bool=preset==Scope.LARGE_PRESET and Scope.Model.large_native_requested()
	if (preset!=Scope.PRESET and not practice and not alternate and not large) or count!=6:return {"ok":false,"error":"parallel_preset_identity"}
	var g=Scope.Model.new()
	if not g.setup(6,"grand_estates_realm","stronghold","belt","plain",Scope.Model.VALLEY_COMPACT_HALL_COMBAT,0,Scope.Model.LARGE_MODEL_PROFILE if large else Scope.Model.PARALLEL_MODEL_PROFILE,Scope.Model.LARGE_MODEL_ID if large else (Scope.Model.R218_MODEL_ID if alternate else Scope.Model.PARALLEL_MODEL_ID)):
		return {"ok":false,"error":g.open_failure}
	g.enable_home_food_handoff(0)
	if preset==Scope.PRESET and not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and not g.r420_admit_hub():return {"ok":false,"error":"native_r420_hub_scope"}
	var bot=Scope.PracticeAI.new(g,0,seed) if practice else Scope.AI.new(g,0,seed)
	if not (Scope.practice_controller(g,bot) if practice else Scope.controller(g,bot)):
		return {"ok":false,"error":"parallel_exact_controller"}
	for s:int in range(1,6):
		if not bot._selected(s):return {"ok":false,"error":"parallel_ai_seat_disabled"}
	return {"ok":true,"preset":preset,"model":g,"bot":bot,"seed":seed}
# No saved payload admitted, not even an apparent new identity. The new
# exact model's storage/restore must be implemented and qualified separately.
static func resume(_preset:String,_count:int,_text:String)->Dictionary:
	return {"ok":false,"error":"parallel_codec_not_qualified"}
