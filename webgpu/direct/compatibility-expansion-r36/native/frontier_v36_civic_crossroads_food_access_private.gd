extends RefCounted
## Native caller-only entry for independently qualified six-player scenario.
## Never modifies product title/menu, storage slots, active PCK, or old routes.
const Model=preload("res://frontier_v35_civic_crossroads_food_access_match.gd")
const AI=preload("res://frontier_v36_civic_crossroads_food_access_ai.gd")
const Codec=preload("res://frontier_v36_civic_crossroads_food_access_session.gd")
const PRESET:="crossroads_timber_food_access_6p_private_v1"
static func start(preset:String,count:int,seed:int)->Dictionary:
	if preset!=PRESET or count!=6:return {"ok":false,"error":"private_preset_identity"}
	var g=Model.new()
	if not g.setup(6,"grand_estates_realm","stronghold","belt","plain",Model.VALLEY_COMPACT_HALL_COMBAT,0,Model.OPEN_MODEL_PROFILE,Model.OPEN_MODEL_IDS[6]):return {"ok":false,"error":g.open_failure}
	g.enable_home_food_handoff(0)
	var bot=AI.new(g,0,seed)
	if not bot._lab_model(g):return {"ok":false,"error":"private_ai_scope"}
	return {"ok":true,"preset":PRESET,"model":g,"bot":bot,"seed":seed}
static func resume(preset:String,count:int,text:String)->Dictionary:
	if preset!=PRESET or count!=6:return {"ok":false,"error":"private_preset_identity"}
	var restored=Codec.new().restore_session(text)
	if not restored.ok:return restored
	if restored.kind!=Codec.GuardedKind or restored.model.get_script()!=Model or restored.model.players.size()!=6 or restored.bot.get_script()!=AI or restored.bot.human_seat!=0:return {"ok":false,"error":"private_resume_scope"}
	restored["preset"]=PRESET
	return restored
