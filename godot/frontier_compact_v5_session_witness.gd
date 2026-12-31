extends "res://frontier_compact_v5_unified_session_checkpoint.gd"
## V5-only fast save transaction. Inherit exact original V5 validators and wire IDs.
const V5Witness=preload("res://frontier_compact_v5_save_witness.gd")
const V5FastModel=preload("res://frontier_compact_v5_match_witness.gd")
func _init():codec=V5FastModel.new()
func _save_session(g,bot,seed:int,tx)->Dictionary:
	if tx==null:return super._save_session(g,bot,seed,null)
	if not tx is V5Witness or tx.get_script()!=V5Witness or not tx.valid_live(tx.view) or not is_same(g,tx.live) or not is_same(bot,tx.bot) or not tx.session_text.is_empty() or _kind(bot)!=UnifiedKind or bot._unified_economy_active or bot._unified_ordinary_resume or not is_same(g,bot.match_state) or not _profile(g,UnifiedKind) or bot.human_seat!=g.home_food_handoff_seat:return _fail("v5_unified_controller_scope")
	error=""
	var m:Dictionary=codec._save_model(g,tx)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(_snapshot(bot,UnifiedKind))
	if not codec.error.is_empty():return _fail("v5_unified_ai_"+codec.error)
	var body:=JSON.stringify({"kind":UnifiedKind,"seed":str(seed),"model":m.text,"ai":JSON.stringify(a)})
	var text:=JSON.stringify({"format":UnifiedFormat,"build":UnifiedBuild,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("v5_unified_size")
	# Only the private slot can commit, after one mandatory complete session/view decode.
	if not tx.seal_session(text):return _fail("v5_witness_session_seal")
	return {"ok":true,"text":text}
func _restore_session(text:String,tx)->Dictionary:
	if tx==null:return super._restore_session(text,null)
	if not tx is V5Witness or tx.get_script()!=V5Witness or not tx.valid_live(tx.view) or not tx.matches_session(text):return _fail("v5_unified_witness_session")
	error=""
	if not codec._json_safe(text,4):return _fail("v5_unified_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("v5_unified_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]) or env.format!=UnifiedFormat or env.build!=UnifiedBuild or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("v5_unified_envelope")
	if not codec._json_safe(env.body,4) or parser.parse(env.body)!=OK:return _fail("v5_unified_body")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or body.kind!=UnifiedKind or not body.model is String or not body.ai is String or not codec._integer(body.seed) or JSON.stringify(body)!=env.body:return _fail("v5_unified_body_schema")
	var m:Dictionary=codec._reuse_saved_model(body.model,tx)
	if not m.ok or not _profile(m.get("model"),UnifiedKind):return _fail("v5_unified_model")
	var g=m.model
	if not codec._json_safe(body.ai,C.MAX_DEPTH*3) or parser.parse(body.ai)!=OK or JSON.stringify(parser.data)!=body.ai:return _fail("v5_unified_ai_parse")
	codec.error="";codec.nodes=0
	var d:Variant=codec._unpack(parser.data)
	if not codec.error.is_empty() or not d is Dictionary or not d.has("human") or not _int(d.human,-1,g.players.size()-1) or d.human!=g.home_food_handoff_seat:return _fail("v5_unified_ai_human")
	var seed:=int(body.seed)
	var bot=UnifiedAI.new(g,d.human,seed)
	if not _validate(g,bot,d,UnifiedKind):return _fail(error)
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
	codec.error="";codec.nodes=0
	var again:Variant=codec._pack(_snapshot(bot,UnifiedKind))
	if not codec.error.is_empty() or JSON.stringify(again)!=body.ai:return _fail("v5_unified_reencode")
	if not tx.valid_live(tx.view) or not is_same(tx.bot.match_state,tx.live) or _kind(tx.bot)!=UnifiedKind:return _fail("v5_witness_live_controller")
	codec.error="";codec.nodes=0
	if JSON.stringify(codec._pack(_snapshot(tx.bot,UnifiedKind)))!=body.ai or not codec.error.is_empty():return _fail("v5_witness_live_ai")
	var recheck:Dictionary=codec._reuse_saved_model(body.model,tx)
	if not recheck.ok:return _fail("v5_witness_post_controller_"+recheck.error)
	return {"ok":true,"model":g,"bot":bot,"kind":UnifiedKind,"seed":seed}
