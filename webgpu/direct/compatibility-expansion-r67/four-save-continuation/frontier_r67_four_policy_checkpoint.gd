extends RefCounted
## Pure in-memory *extension* codec for exact R66 native decision state.
## No storage, old save aliases, UI, reconstruction or live application.
## A later full model/session codec must independently validate its base
## model and AI, then restore these fields only on a detached candidate.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Core=preload("res://frontier_v17_civic_crossroads_timber_match_checkpoint.gd")
const PriorSession=preload("res://frontier_v19_civic_crossroads_timber_secure_composition_session.gd")
const Tactical=preload("res://frontier_r66_tactical_regroup.gd")
const FORMAT:="valley-crown-four-spacing-policy-extension-r67-v1"
const BUILD:="r66-native-source-3d3ab79b43458ee809909d4097aa2a389ee00402baadfca1b9d00a9342be7900"
const MAX_BYTES:=4*1024*1024
const RESERVED_SLOT_FORMAT:="valley-crown-four-spacing-manual-r67-v1"
const RESERVED_SLOT_PATH:="user://realm-session-four-spacing-manual-r67-v1.json"
const FIELDS=["traffic_states","traffic_idle_yields","traffic_counts","traffic_trace_enabled","traffic_events","throughput_plans","throughput_counts","throughput_hold_samples","tactical_plans","tactical_cooldown","tactical_receipts","reform_visited"]

static func _fail(why:String)->Dictionary:return {"ok":false,"error":why}
static func _keys(d:Dictionary,keys:Array)->bool:return d.size()==keys.size() and keys.all(func(k):return d.has(k))
static func _int(v:Variant,low:int,high:int)->bool:return v is int and v>=low and v<=high
static func _point(g,v:Variant)->bool:return v is Vector2i and g.map.distance(v)<g.map.radius
static func _scope(g,bot)->bool:
	return Scope.controller(g,bot) and bot.tactical_reform!=null and bot.tactical_reform.get_script()==Tactical and is_same(bot.tactical_reform.state,g)
static func _pack(v:Variant)->Dictionary:
	var c=Core.new()
	c.error="";c.nodes=0
	var packed:Variant=c._pack(v)
	if not c.error.is_empty():return _fail("typed_pack_"+c.error)
	var text:=JSON.stringify(packed)
	return {"ok":true,"text":text}
static func _unpack(text:String)->Dictionary:
	var c=Core.new()
	if not c._json_safe(text,c.MAX_DEPTH*3):return _fail("typed_bounds")
	var parser:=JSON.new()
	if parser.parse(text)!=OK or JSON.stringify(parser.data)!=text:return _fail("typed_canonical_json")
	c.error="";c.nodes=0
	var value:Variant=c._unpack(parser.data)
	if not c.error.is_empty() or not value is Dictionary:return _fail("typed_unpack_"+c.error)
	var encoded:=_pack(value)
	if not encoded.ok or encoded.text!=text:return _fail("typed_canonical")
	return {"ok":true,"value":value}

static func base_fingerprint(g,bot)->Dictionary:
	if not _scope(g,bot):return _fail("exact_scope")
	# These are exact typed payload fingerprints, not an assertion that the
	# prior public codec can decode R50. It still rejects this model/AI.
	var model:=_pack(Core.new()._encode_payload(g))
	var prior:=PriorSession.new()
	var ai:=_pack(prior._snapshot(bot,prior.GuardedKind))
	if not model.ok or not ai.ok:return _fail("base_fingerprint_pack")
	return {"ok":true,"model_sha256":model.text.sha256_text(),"ai_sha256":ai.text.sha256_text(),"tick":g.ticks}
static func _snapshot(g,bot)->Dictionary:
	return {
		"traffic_states":g.traffic_states.duplicate(true),
		"traffic_idle_yields":g.traffic_idle_yields.duplicate(true),
		"traffic_counts":g.traffic_counts.duplicate(true),
		"traffic_trace_enabled":g.traffic_trace_enabled,
		"traffic_events":g.traffic_events.duplicate(true),
		"throughput_plans":g.throughput_plans.duplicate(true),
		"throughput_counts":g.throughput_counts.duplicate(true),
		"throughput_hold_samples":g.throughput_hold_samples.duplicate(true),
		"tactical_plans":bot.tactical_reform.plans.duplicate(true),
		"tactical_cooldown":bot.tactical_reform.cooldown.duplicate(true),
		"tactical_receipts":bot.tactical_reform.receipts.duplicate(true),
		"reform_visited":bot._reform_visited.duplicate(true)
	}
static func _counter_table(value:Variant)->bool:
	if not value is Dictionary or value.size()>1024:return false
	for k:Variant in value:
		if not k is String or k.is_empty() or k.length()>128 or not _int(value[k],0,922337203685477580):return false
	return true
static func _trace(g,value:Variant,maximum:int)->bool:
	# Observational rows are retained losslessly; never consumed as decisions.
	# Existing typed codec bounds all nested values and denies objects.
	if not value is Array or value.size()>maximum:return false
	for row:Variant in value:
		if not row is Dictionary or not _int(row.get("tick"),0,g.ticks) or not _int(row.get("seat"),0,3):return false
	return true
static func _validate(g,d:Dictionary)->bool:
	if not _keys(d,FIELDS):return false
	if not d.traffic_states is Dictionary or d.traffic_states.size()>g.people.size() or not d.traffic_idle_yields is Dictionary or d.traffic_idle_yields.size()>g.people.size():return false
	for id:Variant in d.traffic_states:
		if not _int(id,1,g.next_id-1) or not g.people.has(id):return false
		var row:Variant=d.traffic_states[id]
		if not row is Dictionary or not _keys(row,["mode","phase","job","goal","attempts","wait","hold","pocket","idle_yield"]):return false
		# Traffic entries may legitimately be stale until the next native walk
		# calls _traffic_state; don't rewrite or erase an old waiting streak.
		if row.mode not in ["idle","move","gather","build","repair","depot_build","attack","house_lost_delivery"] or row.phase not in ["seek","deliver"] or not _int(row.job,-1,maxi(g.stock.size(),g.sites.size())) or not _point(g,row.goal):return false
		if not _int(row.attempts,0,g.MAX_REPLANS) or not _int(row.wait,0,g.ticks+1) or not row.hold is bool or not row.pocket is bool or not row.idle_yield is bool:return false
	for id:Variant in d.traffic_idle_yields:
		if not _int(id,1,g.next_id-1) or not g.people.has(id) or g.people[id].kind!="worker" or not _int(d.traffic_idle_yields[id],0,g.ticks):return false
	if not d.traffic_trace_enabled is bool or not _counter_table(d.traffic_counts) or not _counter_table(d.throughput_counts) or not _trace(g,d.traffic_events,g.TRACE_LIMIT) or not _trace(g,d.throughput_plans,g.PLAN_TRACE_LIMIT) or not _trace(g,d.throughput_hold_samples,g.PLAN_TRACE_LIMIT) or not _trace(g,d.tactical_receipts,256):return false
	if not d.tactical_plans is Dictionary or d.tactical_plans.size()>3 or not d.tactical_cooldown is Dictionary or d.tactical_cooldown.size()>3 or not d.reform_visited is Dictionary or d.reform_visited.size()>3:return false
	for seat:Variant in d.tactical_plans:
		if not _int(seat,1,3):return false
		var plan:Variant=d.tactical_plans[seat]
		if not plan is Dictionary or not _keys(plan,["started","quiet_since","at","flag","slots"]) or not _int(plan.started,0,g.ticks) or not _int(plan.quiet_since,-1,g.ticks) or (plan.quiet_since>=0 and plan.quiet_since<plan.started) or not _point(g,plan.at) or not _int(plan.flag,-1,g.outposts.size()-1) or not plan.slots is Dictionary or plan.slots.size()>g.people.size():return false
		# Flag ownership/current safety can change between policy decisions;
		# immutable actual anchor identity must still be exact.
		if plan.at!=(g.players[seat].entry if plan.flag==-1 else g.outposts[plan.flag].pos):return false
		for id:Variant in plan.slots:
			if not _int(id,1,g.next_id-1) or not g.people.has(id) or g.people[id].seat!=seat or g.people[id].kind=="worker" or not _point(g,plan.slots[id]):return false
		# Historical dead/removed unit slots remain permissible until next
		# policy pass, with no new order on restore or fabricated safety.
	for seat:Variant in d.tactical_cooldown:
		if not _int(seat,1,3) or not _int(d.tactical_cooldown[seat],0,g.ticks+Tactical.RETRY_COOLDOWN):return false
	for seat:Variant in d.reform_visited:
		if not _int(seat,1,3) or d.reform_visited[seat]!=true or not d.reform_visited[seat] is bool:return false
	return true
static func capture(g,bot)->Dictionary:
	if not _scope(g,bot):return _fail("exact_scope")
	var core:=base_fingerprint(g,bot)
	if not core.ok:return core
	var d:=_snapshot(g,bot)
	if not _validate(g,d):return _fail("policy_source_schema")
	var policy:=_pack(d)
	if not policy.ok:return policy
	var body:=JSON.stringify({"model_sha256":core.model_sha256,"ai_sha256":core.ai_sha256,"tick":str(core.tick),"policy":policy.text})
	var text:=JSON.stringify({"format":FORMAT,"build":BUILD,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>MAX_BYTES:return _fail("policy_size")
	var verified:=decode(g,bot,text)
	if not verified.ok:return verified
	if verified.policy!=d:return _fail("policy_roundtrip")
	return {"ok":true,"text":text,"source_model_sha256":core.model_sha256,"source_ai_sha256":core.ai_sha256}
static func decode(g,bot,text:String)->Dictionary:
	if not _scope(g,bot) or text.to_utf8_buffer().size()>MAX_BYTES:return _fail("exact_scope_or_size")
	var c=Core.new()
	if not c._json_safe(text,4):return _fail("header_bounds")
	var parser:=JSON.new()
	if parser.parse(text)!=OK or JSON.stringify(parser.data)!=text:return _fail("header_parse")
	var e:Variant=parser.data
	if not e is Dictionary or not _keys(e,["format","build","body","sha256"]) or e.format!=FORMAT or e.build!=BUILD or not e.body is String or not e.sha256 is String or e.sha256!=e.body.sha256_text():return _fail("header_exact_version")
	if not c._json_safe(e.body,4) or parser.parse(e.body)!=OK or JSON.stringify(parser.data)!=e.body:return _fail("body_parse")
	var b:Variant=parser.data
	if not b is Dictionary or not _keys(b,["model_sha256","ai_sha256","tick","policy"]) or not b.policy is String:return _fail("body_fields")
	var exact:=base_fingerprint(g,bot)
	if not exact.ok or exact.model_sha256!=b.model_sha256 or exact.ai_sha256!=b.ai_sha256 or str(exact.tick)!=b.tick:return _fail("wrong_core_model_or_ai")
	var d:=_unpack(b.policy)
	if not d.ok or not _validate(g,d.value):return _fail("policy_decoded_schema")
	# This returns data only. Future full restore must independently prove
	# detached model/AI construction, fog and deterministic next decisions.
	return {"ok":true,"policy":d.value,"model_sha256":exact.model_sha256,"ai_sha256":exact.ai_sha256,"detached_apply_supported":false}
