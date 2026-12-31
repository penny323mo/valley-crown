extends "res://frontier_v10_regional_royal_adaptive_session_checkpoint.gd"
const RegionalWitness=preload("res://frontier_v10_regional_royal_adaptive_product_save_witness.gd")
const FastModel=preload("res://frontier_v10_regional_royal_adaptive_product_match_witness.gd")
func _init():codec=FastModel.new()
func _save_session(g,bot,seed:int,tx)->Dictionary:
	if tx==null:return super._save_session(g,bot,seed,null)
	if not tx is RegionalWitness or tx.get_script()!=RegionalWitness or not tx.valid_live(tx.view) or not is_same(g,tx.live) or not is_same(bot,tx.bot) or not tx.session_text.is_empty() or not _boundary(bot) or _kind(bot)!=AdaptiveKind or bot._sequential_scope!=-1 or bot._unified_economy_active or bot._unified_ordinary_resume or bot._doctrine_economy_active or bot._doctrine_ordinary_resume or not is_same(g,bot.match_state) or not _profile(g,AdaptiveKind) or bot.human_seat!=g.home_food_handoff_seat:return _fail("guarded_session_controller_scope")
	error=""
	if not _source_path_types(g):return _fail("guarded_session_source_path_types")
	var m:Dictionary=codec._save_model(g,tx)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(_snapshot(bot,AdaptiveKind))
	if not codec.error.is_empty():return _fail("guarded_session_ai_"+codec.error)
	var body:=JSON.stringify({"kind":AdaptiveKind,"seed":str(seed),"model":m.text,"ai":JSON.stringify(a)})
	var text:=JSON.stringify({"format":AdaptiveFormat,"build":AdaptiveBuild,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("guarded_session_size")
	if not tx.seal_session(text):return _fail("regional_witness_session_seal")
	return {"ok":true,"text":text}
func _restore_session(text:String,tx)->Dictionary:
	if tx==null:return super._restore_session(text,null)
	if not tx is RegionalWitness or tx.get_script()!=RegionalWitness or not tx.valid_live(tx.view) or not tx.matches_session(text):return _fail("regional_witness_session")
	error=""
	if not codec._json_safe(text,4):return _fail("guarded_session_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("guarded_session_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]) or env.format!=AdaptiveFormat or env.build!=AdaptiveBuild or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("guarded_session_envelope")
	if not codec._json_safe(env.body,4) or parser.parse(env.body)!=OK:return _fail("guarded_session_body")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or body.kind!=AdaptiveKind or not body.model is String or not body.ai is String or not codec._integer(body.seed) or JSON.stringify(body)!=env.body:return _fail("guarded_session_body_schema")
	var m:Dictionary=codec._reuse_saved_model(body.model,tx)
	if not m.ok or not _profile(m.get("model"),AdaptiveKind):return _fail("guarded_session_model")
	var g=m.model
	if not codec._json_safe(body.ai,C.MAX_DEPTH*3) or parser.parse(body.ai)!=OK or JSON.stringify(parser.data)!=body.ai:return _fail("guarded_session_ai_parse")
	codec.error="";codec.nodes=0
	var d:Variant=codec._unpack(parser.data)
	if not codec.error.is_empty() or not d is Dictionary or not d.has("human") or not _int(d.human,-1,g.players.size()-1) or d.human!=g.home_food_handoff_seat:return _fail("guarded_session_ai_human")
	var seed:=int(body.seed)
	var bot=AdaptiveAI.new(g,d.human,seed)
	if not _validate(g,bot,d,AdaptiveKind):return _fail(error)
	if not _restore_path_types(g,d.model_typed_paths):return _fail("guarded_session_path_reconstruction")
	bot.next_tick=d.next_tick;bot.plans=d.plans;bot.campaigns=d.campaigns;bot.supply=d.supply
	bot.budget=d.budget;bot.committed=d.committed;bot.observed_orders=d.observed_orders;bot.campaign_orders=d.campaign_orders
	bot.civic_orders=d.civic_orders;bot.siege_proofs=d.siege_proofs;bot.military_receipts=d.military_receipts
	bot.market_receipts=d.market_receipts;bot.civic_receipts=d.civic_receipts
	bot.recovery_orders=d.recovery_orders;bot.recovery_paid=d.recovery_paid
	bot.fortification_orders=d.fortification_orders;bot.fortification_paid=d.fortification_paid
	bot.counter_siege_orders=d.counter_siege_orders;bot.counter_moves=d.counter_moves
	bot.counter_active=d.counter_active;bot.counter_visited=d.counter_visited
	bot.storehouse_orders=d.storehouse_orders;bot.storehouse_paid=d.storehouse_paid
	bot.storehouse_next_probe=d.storehouse_next_probe;bot.storehouse_fallback_probes=d.storehouse_fallback_probes
	# Synchronous economy scratch is never resumed mid-call.
	bot._unified_economy_active=false;bot._unified_ordinary_resume=false
	for f:String in DOCTRINE_FIELDS.slice(0,5):bot.set(f,d[f])
	bot._doctrine_economy_active=false;bot._doctrine_ordinary_resume=false
	bot.sequential_probes=d.sequential_probes;bot._sequential_scope=-1
	bot.satellite_expeditions=d.satellite_expeditions
	bot.satellite_next_probe=d.satellite_next_probe
	bot.satellite_orders=d.satellite_active_proofs
	bot.satellite_receipts=d.satellite_receipts
	bot.retained_guards=d.retained_guards
	bot.guard_events=d.guard_active_proofs
	bot.second_haul_events=d.renewal_active_proofs
	bot.mobilization=d.mobilization
	bot.opening_budget_attempted=d.opening_budget_attempted
	bot.opening_budget_receipts=d.opening_budget_receipts
	bot._opening_budget_seat=-1;bot._opening_budget_tick=-1;bot._opening_budget_role="";bot._opening_budget_queries=0
	codec.error="";codec.nodes=0
	var again:Variant=codec._pack(_snapshot(bot,AdaptiveKind))
	if not codec.error.is_empty() or JSON.stringify(again)!=body.ai:return _fail("guarded_session_reencode")
	if not tx.valid_live(tx.view) or not is_same(tx.bot.match_state,tx.live) or _kind(tx.bot)!=AdaptiveKind:return _fail("regional_witness_live_controller")
	codec.error="";codec.nodes=0
	if JSON.stringify(codec._pack(_snapshot(tx.bot,AdaptiveKind)))!=body.ai or not codec.error.is_empty():return _fail("regional_witness_live_ai")
	if not codec._reuse_saved_model(body.model,tx).ok:return _fail("regional_witness_post_controller")
	return {"ok":true,"model":g,"bot":bot,"kind":AdaptiveKind,"seed":seed}
