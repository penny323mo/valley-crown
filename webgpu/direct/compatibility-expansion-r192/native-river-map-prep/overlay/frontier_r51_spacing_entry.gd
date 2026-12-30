extends RefCounted
const Scope=preload("res://frontier_r51_spacing_scope.gd")
static func start(preset:String,count:int,seed:int)->Dictionary:
	if preset!=Scope.PRESET or count!=4 or seed!=1:return {"ok":false,"error":"spacing_preset_identity"}
	var g=Scope.Model.new()
	if not g.setup_candidate() or not Scope.model(g):return {"ok":false,"error":"spacing_model_scope"}
	g.enable_home_food_handoff(0)
	var bot=Scope.AI.new(g,0,seed)
	if not Scope.controller(g,bot):return {"ok":false,"error":"spacing_exact_controller"}
	for s:int in range(1,4):
		if not bot._selected(s):return {"ok":false,"error":"spacing_ai_seat_disabled"}
	return {"ok":true,"preset":Scope.PRESET,"model":g,"bot":bot,"seed":seed}
static func resume(_preset:String,_count:int,_text:String)->Dictionary:
	return {"ok":false,"error":"spacing_codec_not_qualified"}

static func start_r192_native_river(count:int,seed:int)->Dictionary:
	if not Scope.Model.r192_native_river_requested() or count!=4 or seed!=1:return {"ok":false,"error":"r192_native_only"}
	var g=Scope.Model.new()
	if not g.setup_r192_river_candidate() or not Scope.river_model(g):return {"ok":false,"error":"r192_native_river_geometry"}
	g.enable_home_food_handoff(0)
	var bot=Scope.AI.new(g,0,seed)
	if not Scope.playable_controller(g,bot):return {"ok":false,"error":"r192_native_river_controller"}
	for s:int in range(1,4):
		if not bot._selected(s):return {"ok":false,"error":"r192_native_river_ai"}
	return {"ok":true,"preset":"r192_ring_river_private","model":g,"bot":bot,"seed":seed}
