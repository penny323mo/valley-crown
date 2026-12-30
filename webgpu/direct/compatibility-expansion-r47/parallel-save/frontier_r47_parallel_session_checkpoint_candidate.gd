extends "res://frontier_v36_civic_crossroads_food_access_session.gd"
## In-memory only, distinct exact R46 controller identity. The inherited
## strategy and every paid order/receipt constraint remain authoritative.
const ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const ParallelCodec=preload("res://frontier_r47_parallel_match_checkpoint_candidate.gd")
const Pinned=preload("res://frontier_r47_parallel_save_source_pins.gd")
const ParallelFormat="valley-crown-session-civic-parallel-fronts-6p-candidate-v1"
const ParallelKind="civic_parallel_fronts_6p_candidate_typed_v1"
const ParallelBuild="r47-parallel-fronts-exact-r46-controller-v1-"+Pinned.SOURCE_BUNDLE_SHA256

func _init():
	codec=ParallelCodec.new()
func _kind(bot)->String:
	return ParallelKind if bot!=null and bot.get_script()==ParallelScope.AI and ParallelScope.controller(bot.match_state,bot) else ""
func _profile(g,kind:String)->bool:
	return kind==ParallelKind and codec._typed_scope(g) and g.home_food_handoff_seat==0
func _snapshot(bot,kind:String)->Dictionary:
	if kind!=ParallelKind or _kind(bot)!=ParallelKind:return {}
	# V36's snapshot and receipt selection copied through inheritance; the
	# historical kind is internal validator dispatch only, not an admitted wire.
	return super._snapshot(bot,GuardedKind)
func _validate(g,bot,d:Dictionary,kind:String)->bool:
	if kind!=ParallelKind or not ParallelScope.controller(g,bot):return _bad("parallel_session_kind_or_scope")
	return super._validate(g,bot,d,GuardedKind)

func _save_session(g,bot,seed:int,tx)->Dictionary:
	if tx!=null or seed!=6 or not ParallelScope.controller(g,bot) or _kind(bot)!=ParallelKind or bot._sequential_scope!=-1 or bot._unified_economy_active or bot._unified_ordinary_resume or bot._doctrine_economy_active or bot._doctrine_ordinary_resume or not is_same(g,bot.match_state) or not _profile(g,ParallelKind) or bot.human_seat!=g.home_food_handoff_seat:return _fail("parallel_session_controller_scope")
	error=""
	if not _source_path_types(g):return _fail("parallel_session_source_path_types")
	var m:Dictionary=_encode_model_for_session(g)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(_snapshot(bot,ParallelKind))
	if not codec.error.is_empty():return _fail("parallel_session_ai_"+codec.error)
	var body:=JSON.stringify({"kind":ParallelKind,"seed":str(seed),"model":m.text,"ai":JSON.stringify(a)})
	var text:=JSON.stringify({"format":ParallelFormat,"build":ParallelBuild,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("parallel_session_size")
	var restored:Dictionary=_restore_session_checked(text,tx,g)
	if not restored.ok:return _fail("parallel_session_roundtrip_"+restored.error)
	if restored.seed!=seed or restored.kind!=ParallelKind or not codec._source_compare(restored.model,g,false).ok:return _fail("parallel_session_live_source")
	var live_model:Dictionary=_encode_model_for_session(g)
	if not live_model.ok or live_model.text!=m.text:return _fail("parallel_session_live_model_changed")
	codec.error="";codec.nodes=0
	var source_again:Variant=codec._pack(_snapshot(bot,ParallelKind))
	if not codec.error.is_empty() or JSON.stringify(source_again)!=JSON.stringify(a):return _fail("parallel_session_live_ai")
	return {"ok":true,"text":text}
# Internal serialization only: no successful session is emitted before both
# original strict model reconstruction/source comparison and complete session
# validation/reencode. Standalone model save/restore remain untouched.
func _encode_model_for_session(g)->Dictionary:
	# Only emitted after exact new model reconstruction and session roundtrip.
	return codec._encode_model_wire(g)
func _restore_session(text:String,tx)->Dictionary:
	return _restore_session_checked(text,tx,null)
func _restore_session_checked(text:String,tx,live_source)->Dictionary:
	if tx!=null:return _fail("parallel_session_witness_session")
	error=""
	if not codec._json_safe(text,4):return _fail("parallel_session_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("parallel_session_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]) or env.format!=ParallelFormat or env.build!=ParallelBuild or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("parallel_session_envelope")
	if not codec._json_safe(env.body,4) or parser.parse(env.body)!=OK:return _fail("parallel_session_body")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or body.kind!=ParallelKind or not body.model is String or not body.ai is String or not codec._integer(body.seed) or body.seed!="6" or JSON.stringify(body)!=env.body:return _fail("parallel_session_body_schema")
	var m:Dictionary=codec.restore_model(body.model)
	if not m.ok or not _profile(m.get("model"),ParallelKind):return _fail("parallel_session_model")
	var g=m.model
	if live_source!=null and not codec._source_compare(g,live_source,false).ok:return _fail("parallel_session_model_source")
	if not codec._json_safe(body.ai,C.MAX_DEPTH*3) or parser.parse(body.ai)!=OK or JSON.stringify(parser.data)!=body.ai:return _fail("parallel_session_ai_parse")
	codec.error="";codec.nodes=0
	var d:Variant=codec._unpack(parser.data)
	if not codec.error.is_empty() or not d is Dictionary or not d.has("human") or not _int(d.human,-1,g.players.size()-1) or d.human!=g.home_food_handoff_seat:return _fail("parallel_session_ai_human")
	var seed:=int(body.seed)
	var bot=ParallelScope.AI.new(g,d.human,seed)
	if not ParallelScope.controller(g,bot):return _fail("parallel_session_controller_identity")
	if not _validate(g,bot,d,ParallelKind):return _fail(error)
	if not _restore_path_types(g,d.model_typed_paths):return _fail("parallel_session_path_reconstruction")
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
	codec.error="";codec.nodes=0
	var again:Variant=codec._pack(_snapshot(bot,ParallelKind))
	if not codec.error.is_empty() or JSON.stringify(again)!=body.ai:return _fail("parallel_session_reencode")
	if not ParallelScope.controller(g,bot):return _fail("parallel_session_reconstructed_scope")
	return {"ok":true,"model":g,"bot":bot,"kind":ParallelKind,"seed":seed}
