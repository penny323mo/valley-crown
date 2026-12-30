extends RefCounted
## Explicit fresh V45 model + exact R47 controller. Not an exported game route;
## previous native R46 scene/host/model/save codec remain untouched.
const Scope=preload("res://frontier_r47_parallel_strategy_scope.gd")
static func start(preset:String,count:int,seed:int)->Dictionary:
	if preset!=Scope.PRESET or count!=6:
		return {"ok":false,"error":"parallel_strategy_preset_identity"}
	var g=Scope.Previous.Model.new()
	if not g.setup(6,"grand_estates_realm","stronghold","belt","plain",Scope.Previous.Model.VALLEY_COMPACT_HALL_COMBAT,0,Scope.Previous.Model.PARALLEL_MODEL_PROFILE,Scope.Previous.Model.PARALLEL_MODEL_ID):
		return {"ok":false,"error":g.open_failure}
	g.enable_home_food_handoff(0)
	var bot=Scope.Strategy.new(g,0,seed)
	if not Scope.controller(g,bot) or Scope.Previous.controller(g,bot):
		return {"ok":false,"error":"parallel_strategy_controller_scope"}
	for s:int in range(1,6):
		if not bot._selected(s):return {"ok":false,"error":"parallel_strategy_ai_seat_disabled"}
	if bot._selected(0):return {"ok":false,"error":"human_seat_admitted"}
	return {"ok":true,"preset":Scope.PRESET,"strategy":Scope.STRATEGY_ID,"model":g,"bot":bot,"seed":seed}
static func resume(_preset:String,_count:int,_text:String)->Dictionary:
	return {"ok":false,"error":"parallel_strategy_codec_not_qualified"}
