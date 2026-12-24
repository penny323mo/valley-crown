extends "res://frontier_compact_v6_doctrine_session_checkpoint.gd"
## V6-only fast save transaction. Inherit exact original V6 validators/wire IDs.
const V6Witness=preload("res://frontier_compact_v6_save_witness.gd")
const V6FastModel=preload("res://frontier_compact_v6_match_witness.gd")
func _init():codec=V6FastModel.new()
func _save_session(g,bot,seed:int,tx)->Dictionary:
	if tx==null:return super._save_session(g,bot,seed,null)
	if not tx is V6Witness or tx.get_script()!=V6Witness or not tx.valid_live(tx.view) or not is_same(g,tx.live) or not is_same(bot,tx.bot) or not tx.session_text.is_empty() or _kind(bot)!=V6Kind or bot._unified_economy_active or bot._unified_ordinary_resume or bot._doctrine_economy_active or bot._doctrine_ordinary_resume or not is_same(g,bot.match_state) or not _profile(g,V6Kind) or bot.human_seat!=g.home_food_handoff_seat:return _fail("v6_doctrine_controller_scope")
	error=""
	var m:Dictionary=codec._save_model(g,tx)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(_snapshot(bot,V6Kind))
	if not codec.error.is_empty():return _fail("v6_doctrine_ai_"+codec.error)
	var body:=JSON.stringify({"kind":V6Kind,"seed":str(seed),"model":m.text,"ai":JSON.stringify(a)})
	var text:=JSON.stringify({"format":V6Format,"build":V6Build,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("v6_doctrine_size")
	# Mandatory complete V6 session/view decode inside slot precedes any commit.
	if not tx.seal_session(text):return _fail("v6_witness_session_seal")
	return {"ok":true,"text":text}
func _restore_session(text:String,tx)->Dictionary:
	if tx==null:return super._restore_session(text,null)
	if not tx is V6Witness or tx.get_script()!=V6Witness or not tx.valid_live(tx.view) or not tx.matches_session(text):return _fail("v6_doctrine_witness_session")
	error=""
	if not codec._json_safe(text,4):return _fail("v6_doctrine_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("v6_doctrine_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]) or env.format!=V6Format or env.build!=V6Build or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("v6_doctrine_envelope")
	if not codec._json_safe(env.body,4) or parser.parse(env.body)!=OK:return _fail("v6_doctrine_body")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or body.kind!=V6Kind or not body.model is String or not body.ai is String or not codec._integer(body.seed) or JSON.stringify(body)!=env.body:return _fail("v6_doctrine_body_schema")
	var m:Dictionary=codec._reuse_saved_model(body.model,tx)
	if not m.ok or not _profile(m.get("model"),V6Kind):return _fail("v6_doctrine_model")
	var g=m.model
	if not codec._json_safe(body.ai,C.MAX_DEPTH*3) or parser.parse(body.ai)!=OK or JSON.stringify(parser.data)!=body.ai:return _fail("v6_doctrine_ai_parse")
	codec.error="";codec.nodes=0
	var d:Variant=codec._unpack(parser.data)
	if not codec.error.is_empty() or not d is Dictionary or not d.has("human") or not _int(d.human,-1,g.players.size()-1) or d.human!=g.home_food_handoff_seat:return _fail("v6_doctrine_ai_human")
	var seed:=int(body.seed)
	var bot=DoctrineAI.new(g,d.human,seed)
	if not _validate(g,bot,d,V6Kind):return _fail(error)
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
	codec.error="";codec.nodes=0
	var again:Variant=codec._pack(_snapshot(bot,V6Kind))
	if not codec.error.is_empty() or JSON.stringify(again)!=body.ai:return _fail("v6_doctrine_reencode")
	if not tx.valid_live(tx.view) or not is_same(tx.bot.match_state,tx.live) or _kind(tx.bot)!=V6Kind:return _fail("v6_witness_live_controller")
	codec.error="";codec.nodes=0
	if JSON.stringify(codec._pack(_snapshot(tx.bot,V6Kind)))!=body.ai or not codec.error.is_empty():return _fail("v6_witness_live_ai")
	var recheck:Dictionary=codec._reuse_saved_model(body.model,tx)
	if not recheck.ok:return _fail("v6_witness_post_controller_"+recheck.error)
	return {"ok":true,"model":g,"bot":bot,"kind":V6Kind,"seed":seed}
