extends RefCounted
## Isolated native experiment, not installed in the former R46/R54 view.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const AI=preload("res://frontier_r56_parallel_civic_haul_ai.gd")
const PRESET:="parallel_fronts_civic_haul_6p_private_r56_v1"
const SAVE_MODE:="fresh_only_civic_haul_codec_unqualified"
static func controller(g,bot)->bool:
	return Scope.model(g) and bot!=null and bot.get_script()==AI and is_same(g,bot.match_state) and bot.human_seat==0 and g.home_food_handoff_seat==0 and not bot._unified_economy_active and not bot._unified_ordinary_resume and not bot._doctrine_economy_active and not bot._doctrine_ordinary_resume and bot._sequential_scope==-1
static func start(preset:String,count:int,seed:int)->Dictionary:
	if preset!=PRESET or count!=6 or seed!=1:return {"ok":false,"error":"civic_haul_exact_six_preset"}
	var g=Scope.Model.new()
	if not g.setup(6,"grand_estates_realm","stronghold","belt","plain",Scope.Model.VALLEY_COMPACT_HALL_COMBAT,0,Scope.Model.PARALLEL_MODEL_PROFILE,Scope.Model.PARALLEL_MODEL_ID) or not Scope.model(g):
		return {"ok":false,"error":"civic_haul_six_model"}
	g.enable_home_food_handoff(0)
	var bot=AI.new(g,0,seed)
	if not controller(g,bot) or Scope.controller(g,bot) or bot._selected(0):return {"ok":false,"error":"civic_haul_exact_controller"}
	for s:int in range(1,count):
		if not bot._selected(s):return {"ok":false,"error":"civic_haul_bot_disabled"}
	return {"ok":true,"preset":preset,"save_mode":SAVE_MODE,"model":g,"bot":bot,"seed":seed}
static func resume(_preset:String,_count:int,_text:String)->Dictionary:
	return {"ok":false,"error":"civic_haul_codec_not_qualified"}
