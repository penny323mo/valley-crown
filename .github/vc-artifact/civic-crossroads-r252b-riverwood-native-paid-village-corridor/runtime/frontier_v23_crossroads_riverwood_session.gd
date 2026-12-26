extends "bounded_haul_checkpoint_base.gd"
## Separate exact typed affordable reinforcement controller identity; old
## Crossroads and Regional envelopes reject this candidate, same model codec.
const GuardedAI=preload("res://frontier_v23_crossroads_riverwood_ai.gd")
const RiverwoodModelHash="38205873eae41ef0534412d11daa8e95fb760b60c640d94ccf7f696807dfbfe1"
const RiverwoodCodecHash="4dc6f5ba2d33e34fb38cf9a23c873a24687dd5aa8ed6db8e5c9bddb64bf96b1e"
const RiverwoodAIIdentityHash="95fee5a1e00be6d1041bf740c7b77bad3691c42640a20c3bfaf8b23fd1bb4d1a"
const GuardedFormat="valley-crown-session-civic-crossroads-riverwood-v1"
const GuardedKind="civic_crossroads_riverwood_typed_v1"
const GuardedAIHash="07fcf812bd842a0a47233448ad225212af88c62a41699bd707845691fa47c0c5"
const GuardParentAIHash="812cb887fa183281eb2a5ede97ffe1594dcb2726e3584602739d38dd7c7417f2"
const ExactFlagAIHash="986b4627755d306f14ea7345c4aac727feb5e894e0e96bebd83e7a056d2ea158"
const ExactRosterAIHash="f41b74c6e3a17ebade067883924b0207b1bd2138c043a0c987db885d3cf5001a"
const OldPocketSessionHash="acf918dc33c8c0b9034be00bf5b5b4f509b30bddd88cde79a95bf43d045b58f3"
const BoundedAIHash="131e7083fb0338f06c59be11a114adbb55e91c909dc8f2084df5f1394749e8c8"
const GuardedCodecHash="c6e258a1b05f20781d1ef24f87eae386826cd5271f6ece4314e64180592b1bac"
const BoundedBaseHash="0bbcb3e2258418db13f9631cff6e0aa3d4a82041f836288b277354efed9dcc02"
const RegionalModelCodec=preload("res://frontier_v23_crossroads_riverwood_match_checkpoint.gd")
# Previous exact v2 codec hash is the wire ABI fingerprint; implementation
# separately pinned and re-qualified byte-for-byte below, not a source claim.
const TemplateCodecImplementationHash="27767d3ef2d08cad297ef043ce502269a68fd6f694ccea203ec4c15cb01fd8b5"
const InitialTemplateImplementationHash="ff252ed27ef74b397e00d98d918c54727ae4d95cad3093c3b01bebce089c4023"
# Strict R131 wire ABI intentionally unchanged; implementation separately pinned.
const RegionalCodecHash="e6c1a846ef3a8925304c4135825caba2118c2b653c877d39d16a3d07aa8d5a93"
const RegionalAIHash="a15bac73c5f4d1e38b2513ee3e03d63f574a1c43e2e789d6cd754c0af9ad3004"
const ExactCrossroadsParentAIHash="9ceedbd542274ff15473bdc52cdb8e052f4b5c0bb9359a41ca80ba3dc454f86c"
const RegionalGeometryHash="069e68047125c57ee9dd2617f089ef75e8df406d793031b72ad38e04b4204aa1"
const GuardedBuild=SatelliteBuild+"-civic-crossroads-riverwood-v1-"+RegionalCodecHash+"-"+RiverwoodAIIdentityHash+"-"+RiverwoodModelHash+"-"+RiverwoodCodecHash+"-"+RegionalAIHash+"-8fd9241288b902db3c348c92394de22a77d2f12da90660e4916d44f548e60a81-64fabe05f8ba73eb2c29432f1e9c23c493ba3bf1c26ed794e1f0992b8ff05f16-"+ExactCrossroadsParentAIHash+"-48b4f0697a7a651ae02a6b79e1ac54b3ec696116ef0f024e99f874c1a5549506-"+RegionalGeometryHash+"-0067e929f598c4965dbc77e09d9e6863789622821b675683e93a796165016691-cade9ea3192e398c2dc4e0167cef307e4de4596b99f6bcf3651db4025ca56c1f"+"-bounded-second-haul-v1-"+BoundedAIHash+"-"+GuardedCodecHash+"-"+BoundedBaseHash+"-"+OldPocketSessionHash+"-"+ExactFlagAIHash+"-"+ExactRosterAIHash+"-"+GuardParentAIHash+"-"+GuardedAIHash
func _init():
	codec=RegionalModelCodec.new()
func _kind(bot)->String:
	return GuardedKind if bot is GuardedAI and bot.get_script()==GuardedAI else ""
func _profile(g,kind:String)->bool:
	return kind==GuardedKind and codec._typed_scope(g)
func _guard_active_proofs(bot)->Array:
	# Historical telemetry is observational, not input. Retain one actual
	# commitment proof for each outstanding guard, even between delivery
	# callback and next AI boundary when the expedition was erased.
	var picks:Array=[]
	for seat:int in bot.retained_guards:
		var row:Dictionary=bot.retained_guards[seat]
		for i:int in range(bot.guard_events.size()-1,-1,-1):
			var event:Dictionary=bot.guard_events[i]
			if event.kind=="retain" and event.tick==row.started and event.seat==seat and event.worker==row.worker and event.guard==row.guard and event.flag==row.flag:
				picks.append(i);break
	picks.sort()
	var result:Array=[]
	for i:int in picks:result.append(bot.guard_events[i])
	return result
func _snapshot(bot,kind:String)->Dictionary:
	var d:Dictionary=super._snapshot(bot,SatelliteKind)
	d["retained_guards"]=bot.retained_guards
	d["guard_active_proofs"]=_guard_active_proofs(bot)
	return d
func _validate(g,bot,d:Dictionary,kind:String)->bool:
	if kind!=GuardedKind:return _bad("guarded_kind")
	var old:Dictionary=d.duplicate()
	for field:String in ["retained_guards","guard_active_proofs"]:
		if not old.has(field):return _bad("guarded_fields")
		old.erase(field)
	if not super._validate(g,bot,old,SatelliteKind):return false
	if not d.retained_guards is Dictionary or d.retained_guards.size()>g.players.size() or not d.guard_active_proofs is Array or d.guard_active_proofs.size()!=d.retained_guards.size():return _bad("guarded_bounds")
	var proofs:Dictionary={}
	var previous:=0
	for event:Variant in d.guard_active_proofs:
		if not _record_time(g,event,previous) or not _keys(event,["tick","seat","kind","flag","worker","guard","bank","guard_at","visible","guard_hp","flag_at","flag_owner","safety","worker_goal","guard_role","health_ratio","worker_distance","near_worker","visible_local_hostiles"]):return _bad("guarded_proof_schema")
		if event.kind!="retain" or event.seat==d.human or proofs.has(event.seat) or not d.retained_guards.has(event.seat) or not _int(event.flag,1,g.outposts.size()-1) or not _ref(g,event.worker,event.seat,"worker") or event.guard_role not in ["spear","bow"] or not _ref(g,event.guard,event.seat,event.guard_role):return _bad("guarded_proof_ref")
		if not _trip(event.bank) or not codec._point(g,event.guard_at) or not codec._point(g,event.worker_goal) or not codec._point(g,event.flag_at) or event.flag_at!=g.outposts[event.flag].pos or g.map.distance(event.guard_at-event.flag_at)>4 or not _int(event.flag_owner,event.seat,event.seat) or not event.visible is bool or not event.visible or not event.safety is bool or not event.safety or not _int(event.visible_local_hostiles,0,0):return _bad("guarded_proof_geometry")
		var max_hp:float=g.unit_spec(event.guard_role).hp
		if not event.guard_hp is float or not event.health_ratio is float or not is_finite(event.guard_hp) or not is_finite(event.health_ratio) or event.guard_hp<.4*max_hp or event.guard_hp>max_hp or not is_equal_approx(event.health_ratio,event.guard_hp/max_hp) or not _int(event.worker_distance,0,2*g.map.radius) or not event.near_worker is bool or event.near_worker!=(event.worker_distance<=GuardedAI.WORKER_NEAR) or (not event.near_worker and event.health_ratio>GuardedAI.WOUNDED_UPPER):return _bad("guarded_proof_opportunity")
		proofs[event.seat]=event;previous=event.tick
	for seat:Variant in d.retained_guards:
		var row:Variant=d.retained_guards[seat]
		if not _int(seat,0,g.players.size()-1) or seat==d.human or not row is Dictionary or not _keys(row,["flag","worker","guard","started"]) or not proofs.has(seat) or not _int(row.flag,1,g.outposts.size()-1) or not _ref(g,row.worker,seat,"worker") or not _int(row.guard,1,g.next_id-1) or not _int(row.started,0,g.ticks):return _bad("guarded_row_schema")
		var event:Dictionary=proofs[seat]
		if row.flag!=event.flag or row.worker!=event.worker or row.guard!=event.guard or row.started!=event.tick:return _bad("guarded_proof_link")
		if d.satellite_expeditions.has(seat):
			var expedition:Dictionary=d.satellite_expeditions[seat]
			if expedition.worker!=row.worker or expedition.flag!=row.flag or row.started<expedition.started:return _bad("guarded_expedition_link")
		else:
			# Real delivery callback may release the expedition between AI
			# updates; the retained guard is then legitimately inert/stale.
			# It must correspond to the actual matching finite delivery.
			var matching:bool=d.satellite_receipts.any(func(r):return r.seat==seat and r.worker==row.worker and r.tick>=row.started and d.satellite_next_probe.get(seat,-1)==r.tick+SatelliteAI.PROBE_INTERVAL and g.satellite_fields[r.node].proposed_outer_flag==row.flag)
			if not matching:return _bad("guarded_orphan")
		# A guard may die, lose ownership or be wounded between decisions;
		# do not change the actual model during restore. Next ordinary AI
		# boundary releases the reservation using the normal real policy.
	for event:Dictionary in d.renewal_active_proofs:
		if not d.retained_guards.has(event.seat):return _bad("renewal_retained_missing")
		var row:Dictionary=d.retained_guards[event.seat]
		if row.guard!=event.guard or row.worker!=event.worker or row.flag!=event.flag or row.started>event.tick:return _bad("renewal_retained_link")
	return true
func _save_session(g,bot,seed:int,tx)->Dictionary:
	if tx!=null or _kind(bot)!=GuardedKind or bot._sequential_scope!=-1 or bot._unified_economy_active or bot._unified_ordinary_resume or bot._doctrine_economy_active or bot._doctrine_ordinary_resume or not is_same(g,bot.match_state) or not _profile(g,GuardedKind) or bot.human_seat!=g.home_food_handoff_seat:return _fail("guarded_session_controller_scope")
	error=""
	if not _source_path_types(g):return _fail("guarded_session_source_path_types")
	var m:Dictionary=_encode_model_for_session(g)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(_snapshot(bot,GuardedKind))
	if not codec.error.is_empty():return _fail("guarded_session_ai_"+codec.error)
	var body:=JSON.stringify({"kind":GuardedKind,"seed":str(seed),"model":m.text,"ai":JSON.stringify(a)})
	var text:=JSON.stringify({"format":GuardedFormat,"build":GuardedBuild,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("guarded_session_size")
	var restored:Dictionary=_restore_session_checked(text,tx,g)
	if not restored.ok:return _fail("guarded_session_roundtrip_"+restored.error)
	if restored.seed!=seed or restored.kind!=GuardedKind or not codec._source_compare(restored.model,g,false).ok:return _fail("guarded_session_live_source")
	codec.error="";codec.nodes=0
	var source_again:Variant=codec._pack(_snapshot(bot,GuardedKind))
	if not codec.error.is_empty() or JSON.stringify(source_again)!=JSON.stringify(a):return _fail("guarded_session_live_ai")
	return {"ok":true,"text":text}
# Internal serialization only: no successful session is emitted before both
# original strict model reconstruction/source comparison and complete session
# validation/reencode. Standalone model save/restore remain untouched.
func _encode_model_for_session(g)->Dictionary:
	var m=codec
	if not m.Valley.STORAGE_READY or not m._typed_scope(g):return m._fail("satellite_exact_model_scope")
	m.error="";m.nodes=0
	var packed:Variant=m._pack(m._encode_payload(g))
	if not m.error.is_empty():return m._fail(m.error)
	var payload:=JSON.stringify(packed)
	var text:=JSON.stringify({"format":m.POCKET_FORMAT,"model":m.POCKET_MODEL,"map":m.POCKET_MAP,"footprint":m.POCKET_FOOTPRINT,"payload":payload,"sha256":payload.sha256_text()})
	if text.to_utf8_buffer().size()>m.MAX_TEXT:return m._fail("satellite_size")
	return {"ok":true,"text":text}
func _restore_session(text:String,tx)->Dictionary:
	return _restore_session_checked(text,tx,null)
func _restore_session_checked(text:String,tx,live_source)->Dictionary:
	if tx!=null:return _fail("guarded_session_witness_session")
	error=""
	if not codec._json_safe(text,4):return _fail("guarded_session_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("guarded_session_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]) or env.format!=GuardedFormat or env.build!=GuardedBuild or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("guarded_session_envelope")
	if not codec._json_safe(env.body,4) or parser.parse(env.body)!=OK:return _fail("guarded_session_body")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or body.kind!=GuardedKind or not body.model is String or not body.ai is String or not codec._integer(body.seed) or JSON.stringify(body)!=env.body:return _fail("guarded_session_body_schema")
	var m:Dictionary=codec.restore_model(body.model)
	if not m.ok or not _profile(m.get("model"),GuardedKind):return _fail("guarded_session_model")
	var g=m.model
	if live_source!=null and not codec._source_compare(g,live_source,false).ok:return _fail("guarded_session_model_source")
	if not codec._json_safe(body.ai,C.MAX_DEPTH*3) or parser.parse(body.ai)!=OK or JSON.stringify(parser.data)!=body.ai:return _fail("guarded_session_ai_parse")
	codec.error="";codec.nodes=0
	var d:Variant=codec._unpack(parser.data)
	if not codec.error.is_empty() or not d is Dictionary or not d.has("human") or not _int(d.human,-1,g.players.size()-1) or d.human!=g.home_food_handoff_seat:return _fail("guarded_session_ai_human")
	var seed:=int(body.seed)
	var bot=GuardedAI.new(g,d.human,seed)
	if not _validate(g,bot,d,GuardedKind):return _fail(error)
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
	var again:Variant=codec._pack(_snapshot(bot,GuardedKind))
	if not codec.error.is_empty() or JSON.stringify(again)!=body.ai:return _fail("guarded_session_reencode")
	return {"ok":true,"model":g,"bot":bot,"kind":GuardedKind,"seed":seed}
