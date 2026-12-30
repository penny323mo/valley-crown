extends RefCounted
## Native exact 1v1 fresh entry with distinct R88 AI; same actual qualified model geometry.
## Does not open or modify old known-good Timber slot or any codec.
const Scope=preload("res://frontier_r62_duel_art_scope.gd")
static func start(preset:String,count:int,seed:int)->Dictionary:
	if preset!=Scope.PRESET or count!=2:return {"ok":false,"error":"duel_preset_identity"}
	var g=Scope.Model.new()
	if not g.setup(2,"grand_estates_realm","stronghold","belt","plain",Scope.Model.VALLEY_COMPACT_HALL_COMBAT,0,Scope.Model.OPEN_MODEL_PROFILE,Scope.Model.OPEN_MODEL_IDS[2]):
		return {"ok":false,"error":g.open_failure}
	g.enable_home_food_handoff(0)
	var bot=Scope.AI.new(g,0,seed)
	if not Scope.controller(g,bot) or not bot._selected(1):return {"ok":false,"error":"duel_exact_controller"}
	return {"ok":true,"preset":Scope.PRESET,"model":g,"bot":bot,"seed":seed}

static func resume(_preset:String,_count:int,_text:String)->Dictionary:
	return {"ok":false,"error":"duel_fresh_only"}
