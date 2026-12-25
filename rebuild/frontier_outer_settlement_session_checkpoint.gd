extends "res://opening_ready_typed_session_checkpoint.gd"
## New exact outer-settlement session. Previous R034/R031 wire remains
## unchanged; diagnostic tapes excluded from decisions and serialization.
const OuterCodec=preload("frontier_outer_settlement_match_checkpoint.gd")
const OuterAI=preload("frontier_outer_settlement_ai.gd")
const OuterFormat="valley-crown-session-openlands-outer-settlement-v1"
const OuterKind="openlands_outer_settlement_typed_v1"
const OuterAIHash="3f04fc5e14121ff6f2ff0cb342d0127619b3598a8d7c00889eaff86574300395"
const OuterCodecHash="3495ca327e95e360f5ed3a7438be60fe8ba29ba7145bbbea31b5bf0fe95a99f2"
const OuterParentHash="574651feb295347a2037e06025033487fe2b09000e81a3e83032acb059d07047"
const OuterBuild=GuardedBuild+"-outer-settlement-v1-"+OuterAIHash+"-"+OuterCodecHash+"-"+OuterParentHash
func _init():codec=OuterCodec.new()
func _kind(bot)->String:return OuterKind if bot is OuterAI and bot.get_script()==OuterAI else ""
func _profile(g,kind:String)->bool:return kind==OuterKind and g!=null and g.players.size() in [2,4,6] and codec._typed_scope(g)
func _snapshot(bot,kind:String)->Dictionary:return super._snapshot(bot,GuardedKind)
func _validate(g,bot,d:Dictionary,kind:String)->bool:
	if kind!=OuterKind or not super._validate(g,bot,d,GuardedKind):return _bad("outer_session_parent")
	var paid:Dictionary={}
	for r:Dictionary in d.civic_receipts:
		if r.kind not in ["frontier_settlement","frontier_local_hire"]:continue
		if not _int(r.target,0,g.sites.size()-1):return _bad("outer_ai_site_ref")
		var s:Dictionary=g.sites[r.target]
		if s.kind!=g.SETTLEMENT_KIND or s.owner!=r.seat:return _bad("outer_ai_site_owner")
		var expected:Array=g.SETTLEMENT_SPEC.cost if r.kind=="frontier_settlement" else g.WORKER_COST
		if r.cost!=expected or not range(3).all(func(k):return r.before[k]-r.after[k]==expected[k]):return _bad("outer_ai_exact_fee")
		if not d.civic_orders.any(func(o):return o[0]==r.tick and o[1]==r.seat and o[2]==r.kind and o[3]==r.target and o[4]==r.after):return _bad("outer_ai_order_receipt")
		var match_rows:Array=[s.foundation_payment] if r.kind=="frontier_settlement" else s.local_history.map(func(x):return x.order)
		if r.kind=="frontier_local_hire" and s.local_pending:match_rows.append(s.local_order)
		if match_rows.filter(func(x):return x.tick==r.tick and x.before==r.before and x.after==r.after).size()!=1:return _bad("outer_ai_model_receipt")
		var key:String="%s:%d:%d:%d"%[r.kind,r.seat,r.target,r.tick]
		if paid.has(key):return _bad("outer_ai_duplicate_receipt")
		paid[key]=true
	for i:int in g.sites.size():
		var s:Dictionary=g.sites[i]
		if s.kind!=g.SETTLEMENT_KIND or s.owner==d.human:continue
		var key:String="frontier_settlement:%d:%d:%d"%[s.owner,i,s.foundation_payment.tick]
		if not paid.has(key):return _bad("outer_ai_foundation_without_receipt")
		var rows:Array=s.local_history.map(func(x):return x.order)
		if s.local_pending:rows.append(s.local_order)
		for o:Dictionary in rows:
			key="frontier_local_hire:%d:%d:%d"%[s.owner,i,o.tick]
			if not paid.has(key):return _bad("outer_ai_local_without_receipt")
	return true
func _save_session(g,bot,seed:int,tx)->Dictionary:
	if tx!=null or _kind(bot)!=OuterKind or bot._sequential_scope!=-1 or bot._unified_economy_active or bot._unified_ordinary_resume or bot._doctrine_economy_active or bot._doctrine_ordinary_resume or not is_same(g,bot.match_state) or not _profile(g,OuterKind) or bot.human_seat!=g.home_food_handoff_seat:return _fail("guarded_session_controller_scope")
	error=""
	if not _source_path_types(g):return _fail("guarded_session_source_path_types")
	var m:Dictionary=codec._save_model(g,null)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(_snapshot(bot,OuterKind))
	if not codec.error.is_empty():return _fail("guarded_session_ai_"+codec.error)
	var body:=JSON.stringify({"kind":OuterKind,"seed":str(seed),"model":m.text,"ai":JSON.stringify(a)})
	var text:=JSON.stringify({"format":OuterFormat,"build":OuterBuild,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("guarded_session_size")
	var restored:Dictionary=_restore_session(text,tx)
	if not restored.ok:return _fail("guarded_session_roundtrip_"+restored.error)
	if restored.seed!=seed or restored.kind!=OuterKind or not codec._source_compare(restored.model,g,false).ok:return _fail("guarded_session_live_source")
	codec.error="";codec.nodes=0
	var source_again:Variant=codec._pack(_snapshot(bot,OuterKind))
	if not codec.error.is_empty() or JSON.stringify(source_again)!=JSON.stringify(a):return _fail("guarded_session_live_ai")
	return {"ok":true,"text":text}
func _restore_session(text:String,tx)->Dictionary:
	if tx!=null:return _fail("guarded_session_witness_session")
	error=""
	if not codec._json_safe(text,4):return _fail("guarded_session_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("guarded_session_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]) or env.format!=OuterFormat or env.build!=OuterBuild or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("guarded_session_envelope")
	if not codec._json_safe(env.body,4) or parser.parse(env.body)!=OK:return _fail("guarded_session_body")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or body.kind!=OuterKind or not body.model is String or not body.ai is String or not codec._integer(body.seed) or JSON.stringify(body)!=env.body:return _fail("guarded_session_body_schema")
	var m:Dictionary=codec.restore_model(body.model)
	if not m.ok or not _profile(m.get("model"),OuterKind):return _fail("guarded_session_model")
	var g=m.model
	if not codec._json_safe(body.ai,C.MAX_DEPTH*3) or parser.parse(body.ai)!=OK or JSON.stringify(parser.data)!=body.ai:return _fail("guarded_session_ai_parse")
	codec.error="";codec.nodes=0
	var d:Variant=codec._unpack(parser.data)
	if not codec.error.is_empty() or not d is Dictionary or not d.has("human") or not _int(d.human,-1,g.players.size()-1) or d.human!=g.home_food_handoff_seat:return _fail("guarded_session_ai_human")
	var seed:=int(body.seed)
	var bot=OuterAI.new(g,d.human,seed)
	if not _validate(g,bot,d,OuterKind):return _fail(error)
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
	codec.error="";codec.nodes=0
	var again:Variant=codec._pack(_snapshot(bot,OuterKind))
	if not codec.error.is_empty() or JSON.stringify(again)!=body.ai:return _fail("guarded_session_reencode")
	return {"ok":true,"model":g,"bot":bot,"kind":OuterKind,"seed":seed}
