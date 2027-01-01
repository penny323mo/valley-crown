extends "frontier_native_six_session_chronology.gd"
## Separate exact typed affordable reinforcement controller identity; old
## Crossroads and Regional envelopes reject this candidate, same model codec.
const GuardedAI=preload("res://frontier_r46_parallel_fronts_ai.gd")
const GuardedFormat="valley-crown-session-native-parallel-r102-6p-v1"
const GuardedKind="native_parallel_r102_6p_typed_v1"
const GuardedAIHash="e5d55c504b481840c8bdf4ac7ba81d9ddf1e1b49089db2786a60e626371b0fe4"
const GuardParentAIHash="812cb887fa183281eb2a5ede97ffe1594dcb2726e3584602739d38dd7c7417f2"
const ExactFlagAIHash="986b4627755d306f14ea7345c4aac727feb5e894e0e96bebd83e7a056d2ea158"
const ExactRosterAIHash="f41b74c6e3a17ebade067883924b0207b1bd2138c043a0c987db885d3cf5001a"
const OldPocketSessionHash="acf918dc33c8c0b9034be00bf5b5b4f509b30bddd88cde79a95bf43d045b58f3"
const BoundedAIHash="131e7083fb0338f06c59be11a114adbb55e91c909dc8f2084df5f1394749e8c8"
const GuardedCodecHash="c6e258a1b05f20781d1ef24f87eae386826cd5271f6ece4314e64180592b1bac"
const BoundedBaseHash="0bbcb3e2258418db13f9631cff6e0aa3d4a82041f836288b277354efed9dcc02"
const RegionalModelCodec=preload("res://frontier_native_six_model_checkpoint.gd")
# Previous exact v2 codec hash is the wire ABI fingerprint; implementation
# separately pinned and re-qualified byte-for-byte below, not a source claim.
const TemplateCodecImplementationHash="27767d3ef2d08cad297ef043ce502269a68fd6f694ccea203ec4c15cb01fd8b5"
const InitialTemplateImplementationHash="ff252ed27ef74b397e00d98d918c54727ae4d95cad3093c3b01bebce089c4023"
# Strict R131 wire ABI intentionally unchanged; implementation separately pinned.
const RegionalCodecHash="27767d3ef2d08cad297ef043ce502269a68fd6f694ccea203ec4c15cb01fd8b5"
const RegionalAIHash="a15bac73c5f4d1e38b2513ee3e03d63f574a1c43e2e789d6cd754c0af9ad3004"
const ExactCrossroadsParentAIHash="9ceedbd542274ff15473bdc52cdb8e052f4b5c0bb9359a41ca80ba3dc454f86c"
const RegionalGeometryHash="069e68047125c57ee9dd2617f089ef75e8df406d793031b72ad38e04b4204aa1"
const GuardedBuild="native-r102-typed-session-v3-"+RegionalModelCodec.POCKET_FOOTPRINT
const Tactical=preload("res://frontier_r66_tactical_regroup.gd")
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const POLICY_FIELDS=["r165_plan","r165_next","r186_forestry_due","r186_forestry_cursor","r102_second_farm_due","r102_second_farm_cursor","r102_late_wood_due"]

const LARGE_FORMAT="valley-crown-session-native-large-six-389-v1"
const LARGE_KIND="native_parallel_large_6p_389_typed_v1"
const LARGE_BUILD="native-large-six-389-typed-session-v1-"+RegionalModelCodec.LARGE_FOOTPRINT
const PRACTICE_FORMAT="valley-crown-session-native-r102-practice-6p-v1"
const PRACTICE_KIND="native_parallel_r102_practice_6p_typed_v1"
const PRACTICE_BUILD="native-r102-practice-6p-typed-session-v1-"+RegionalModelCodec.PRACTICE_FOOTPRINT
var _large_profile:=false
var _practice_profile:=false
func _init(large_profile:bool=false,practice_profile:bool=false):
	_large_profile=large_profile
	_practice_profile=practice_profile
	codec=RegionalModelCodec.new(large_profile,practice_profile)
func _wire_kind()->String:return PRACTICE_KIND if _practice_profile else (LARGE_KIND if _large_profile else GuardedKind)
func _wire_format()->String:return PRACTICE_FORMAT if _practice_profile else (LARGE_FORMAT if _large_profile else GuardedFormat)
func _wire_build()->String:return PRACTICE_BUILD if _practice_profile else (LARGE_BUILD if _large_profile else GuardedBuild)
func _kind(bot)->String:
	return _wire_kind() if bot is GuardedAI and bot.get_script()==(Scope.PracticeAI if _practice_profile else GuardedAI) else ""
func _profile(g,kind:String)->bool:
	return kind==_wire_kind() and codec._typed_scope(g)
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
	d["r102_policy"]={}
	for k:String in POLICY_FIELDS:d.r102_policy[k]=bot.get(k)
	d.r102_policy["growth_due"]=bot.parallel_growth.due
	d.r102_policy["growth_cursor"]=bot.parallel_growth.plot_cursor
	d.r102_policy["tactical_plans"]=bot.r102_tactical_reform.plans
	d.r102_policy["tactical_cooldown"]=bot.r102_tactical_reform.cooldown
	d.r102_policy["local_siege_orders"]=bot.r102_local_siege_orders
	return d
func _validate(g,bot,d:Dictionary,kind:String)->bool:
	if kind!=_wire_kind():return _bad("guarded_kind")
	var old:Dictionary=d.duplicate(true)
	for field:String in ["retained_guards","guard_active_proofs","r102_policy"]:
		if not old.has(field):return _bad("guarded_fields")
		old.erase(field)
	if not _r102_project_receipts(g,d,old):return false
	if not super._validate(g,bot,old,SatelliteKind):return false
	if not _policy_valid(g,d.r102_policy):return false
	if not d.retained_guards is Dictionary or d.retained_guards.size()>g.players.size() or not d.guard_active_proofs is Array or d.guard_active_proofs.size()!=d.retained_guards.size():return _bad("guarded_bounds")
	var proofs:Dictionary={}
	var previous:=0
	for event:Variant in d.guard_active_proofs:
		if not _record_time(g,event,previous) or not _keys(event,["tick","seat","kind","flag","worker","guard","bank","guard_at","visible","guard_hp","flag_at","flag_owner","safety","worker_goal","guard_role","health_ratio","worker_distance","near_worker","visible_local_hostiles"]):return _bad("guarded_proof_schema")
		if event.kind!="retain" or event.seat==d.human or proofs.has(event.seat) or not d.retained_guards.has(event.seat) or not _int(event.flag,0,g.outposts.size()-1) or not _ref(g,event.worker,event.seat,"worker") or event.guard_role not in ["spear","bow"] or not _ref(g,event.guard,event.seat,event.guard_role):return _bad("guarded_proof_ref")
		if not _trip(event.bank) or not codec._point(g,event.guard_at) or not codec._point(g,event.worker_goal) or not codec._point(g,event.flag_at) or event.flag_at!=g.outposts[event.flag].pos or g.map.distance(event.guard_at-event.flag_at)>4 or not _int(event.flag_owner,event.seat,event.seat) or not event.visible is bool or not event.visible or not event.safety is bool or not event.safety or not _int(event.visible_local_hostiles,0,0):return _bad("guarded_proof_geometry")
		var max_hp:float=g.unit_spec(event.guard_role).hp
		if not event.guard_hp is float or not event.health_ratio is float or not is_finite(event.guard_hp) or not is_finite(event.health_ratio) or event.guard_hp<.4*max_hp or event.guard_hp>max_hp or not is_equal_approx(event.health_ratio,event.guard_hp/max_hp) or not _int(event.worker_distance,0,2*g.map.radius) or not event.near_worker is bool or event.near_worker!=(event.worker_distance<=GuardedAI.WORKER_NEAR) or (not event.near_worker and event.health_ratio>GuardedAI.WOUNDED_UPPER):return _bad("guarded_proof_opportunity")
		proofs[event.seat]=event;previous=event.tick
	for seat:Variant in d.retained_guards:
		var row:Variant=d.retained_guards[seat]
		if not _int(seat,0,g.players.size()-1) or seat==d.human or not row is Dictionary or not _keys(row,["flag","worker","guard","started"]) or not proofs.has(seat) or not _int(row.flag,0,g.outposts.size()-1) or not _ref(g,row.worker,seat,"worker") or not _int(row.guard,1,g.next_id-1) or not _int(row.started,0,g.ticks):return _bad("guarded_row_schema")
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
	if tx!=null or _kind(bot)!=_wire_kind() or bot._sequential_scope!=-1 or bot._unified_economy_active or bot._unified_ordinary_resume or bot._doctrine_economy_active or bot._doctrine_ordinary_resume or not is_same(g,bot.match_state) or not _profile(g,_wire_kind()) or bot.human_seat!=g.home_food_handoff_seat or not (Scope.practice_controller(g,bot) if _practice_profile else Scope.controller(g,bot)) or seed!=6 or bot.r165_decision_seat!=-1 or not is_instance_valid(bot.r102_tactical_reform) or bot.r102_tactical_reform.get_script()!=Tactical or not is_same(bot.r102_tactical_reform.state,g) or bot.parallel_growth.get_script()!=GuardedAI.ParallelGrowth:return _fail("guarded_session_controller_scope")
	error=""
	if not _source_path_types(g):return _fail("guarded_session_source_path_types")
	var m:Dictionary=_encode_model_for_session(g)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(_snapshot(bot,_wire_kind()))
	if not codec.error.is_empty():return _fail("guarded_session_ai_"+codec.error)
	var body:=JSON.stringify({"kind":_wire_kind(),"seed":str(seed),"model":m.text,"ai":JSON.stringify(a)})
	var text:=JSON.stringify({"format":_wire_format(),"build":_wire_build(),"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("guarded_session_size")
	var restored:Dictionary=_restore_session_checked(text,tx,g)
	if not restored.ok:return _fail("guarded_session_roundtrip_"+restored.error)
	if restored.seed!=seed or restored.kind!=_wire_kind() or not codec._source_compare(restored.model,g,false).ok:return _fail("guarded_session_live_source")
	codec.error="";codec.nodes=0
	var source_again:Variant=codec._pack(_snapshot(bot,_wire_kind()))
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
	var text:=JSON.stringify({"format":m._wire_format(),"model":m._wire_model(),"map":m._wire_map(),"footprint":m._wire_footprint(),"payload":payload,"sha256":payload.sha256_text()})
	if text.to_utf8_buffer().size()>m.MAX_TEXT:return m._fail("satellite_size")
	return {"ok":true,"text":text}
func _restore_session(text:String,tx)->Dictionary:
	return _restore_session_checked(text,tx,null)
func _restore_session_checked(text:String,tx,live_source)->Dictionary:
	if tx!=null or not codec._native_gate():return _fail("guarded_session_witness_session")
	error=""
	if not codec._json_safe(text,4):return _fail("guarded_session_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("guarded_session_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]) or env.format!=_wire_format() or env.build!=_wire_build() or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("guarded_session_envelope")
	if not codec._json_safe(env.body,4) or parser.parse(env.body)!=OK:return _fail("guarded_session_body")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or body.kind!=_wire_kind() or not body.model is String or not body.ai is String or not codec._integer(body.seed) or JSON.stringify(body)!=env.body:return _fail("guarded_session_body_schema")
	var m:Dictionary=codec.restore_model(body.model)
	if not m.ok or not _profile(m.get("model"),_wire_kind()):return _fail("guarded_session_model")
	var g=m.model
	if live_source!=null and not codec._source_compare(g,live_source,false).ok:return _fail("guarded_session_model_source")
	if not codec._json_safe(body.ai,C.MAX_DEPTH*3) or parser.parse(body.ai)!=OK or JSON.stringify(parser.data)!=body.ai:return _fail("guarded_session_ai_parse")
	codec.error="";codec.nodes=0
	var d:Variant=codec._unpack(parser.data)
	if not codec.error.is_empty() or not d is Dictionary or not d.has("human") or not _int(d.human,-1,g.players.size()-1) or d.human!=g.home_food_handoff_seat:return _fail("guarded_session_ai_human")
	var seed:=int(body.seed)
	if seed!=6 or d.human!=0:return _fail("r102_seed_or_human")
	var bot=Scope.PracticeAI.new(g,d.human,seed) if _practice_profile else GuardedAI.new(g,d.human,seed)
	if not _validate(g,bot,d,_wire_kind()):return _fail(error)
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
	for k:String in POLICY_FIELDS:bot.set(k,d.r102_policy[k])
	bot.parallel_growth.due=d.r102_policy.growth_due
	bot.parallel_growth.plot_cursor=d.r102_policy.growth_cursor
	bot.r102_tactical_reform.plans=d.r102_policy.tactical_plans
	bot.r102_tactical_reform.cooldown=d.r102_policy.tactical_cooldown
	bot.r102_local_siege_orders=d.r102_policy.local_siege_orders
	codec.error="";codec.nodes=0
	var again:Variant=codec._pack(_snapshot(bot,_wire_kind()))
	if not codec.error.is_empty() or JSON.stringify(again)!=body.ai:return _fail("guarded_session_reencode")
	return {"ok":true,"model":g,"bot":bot,"kind":_wire_kind(),"seed":seed}


# All persistent native R102 policy inputs, distinct from per-call scratch
# and observational event counters. Bound every key to a computer seat.
func _policy_valid(g,p)->bool:
	if not p is Dictionary or not _keys(p,POLICY_FIELDS+["growth_due","growth_cursor","tactical_plans","tactical_cooldown","local_siege_orders"]):return _bad("r102_policy_fields")
	for key:String in p:
		var group=p[key]
		if not group is Dictionary or group.size()>5:return _bad("r102_policy_map")
		for seat:Variant in group:
			if not _int(seat,1,5):return _bad("r102_policy_seat")
			var v=group[seat]
			if key=="r165_plan":
				if not v is Dictionary or not _keys(v,["started","until","paused","pause_count","resume_count"],["pause_reason","last_pause_tick"]):return _bad("r102_plan_schema")
				if not _int(v.started,0,g.ticks) or not _int(v.until,v.started+GuardedAI.R165_WINDOW_TICKS,v.started+GuardedAI.R165_WINDOW_TICKS) or not v.paused is bool or not _int(v.pause_count,0,g.ticks+1) or not _int(v.resume_count,0,v.pause_count):return _bad("r102_plan_times")
				if v.has("pause_reason")!=v.has("last_pause_tick"):return _bad("r102_plan_pause_fields")
				if v.has("pause_reason") and (v.pause_reason not in GuardedAI.R176_TRANSIENT_CONTEXT+["inherited_outer_work_priority","ordinary_not_reached"] or not _int(v.last_pause_tick,v.started,g.ticks) or v.pause_count==0):return _bad("r102_plan_pause")
				if (v.paused or v.pause_count>0) and not v.has("pause_reason"):return _bad("r102_plan_pause_missing")
			elif key=="tactical_plans":
				if not v is Dictionary or not _keys(v,["started","quiet_since","at","flag","slots"]) or not _int(v.started,0,g.ticks) or not _int(v.quiet_since,-1,g.ticks) or (v.quiet_since>=0 and v.quiet_since<v.started) or not codec._point(g,v.at) or not _int(v.flag,-1,g.outposts.size()-1) or not v.slots is Dictionary or v.slots.size()>g.people.size():return _bad("r102_tactical_plan")
				if v.at!=(g.players[seat].entry if v.flag==-1 else g.outposts[v.flag].pos):return _bad("r102_tactical_anchor")
				for id:Variant in v.slots:
					if not _int(id,1,g.next_id-1) or not g.people.has(id) or g.people[id].seat!=seat or g.people[id].kind=="worker" or not codec._point(g,v.slots[id]):return _bad("r102_tactical_slot")
			elif key=="local_siege_orders":
				if not v is Dictionary or not _keys(v,["crew","site"]) or not _ref(g,v.crew,seat,"siege_crew") or not _int(v.site,0,g.sites.size()-1):return _bad("r102_local_siege_order")
				var site:Dictionary=g.sites[v.site]
				if not g._combat_hall(site.kind) or g.allied(seat,site.owner):return _bad("r102_local_siege_target")
			elif key=="tactical_cooldown":
				if not _int(v,0,g.ticks+Tactical.RETRY_COOLDOWN):return _bad("r102_tactical_cooldown")
			elif key.ends_with("cursor"):
				var cap:int=GuardedAI.ParallelGrowth.R135_AXIAL_HOUSE_OFFSETS.size() if key=="growth_cursor" else g.map.area(g.players[seat].keep,18).size()
				if not _int(v,0,cap-1):return _bad("r102_policy_cursor")
			else:
				var max_delta:int=GuardedAI.R165_COOLDOWN_TICKS if key=="r165_next" else GuardedAI.R186_FORESTRY_PLOT_TICKS
				if not _int(v,0,g.ticks+max_delta):return _bad("r102_policy_due")
	return true

# R102 adds two real paid receipt types. Validate exact full rows and retain
# them in the canonical payload; the inherited validators receive only a
# common-field projection for chronological/priority cross-checks. This
# never creates a game order, economic grant, or replacement stored receipt.
func _r102_project_receipts(g,d:Dictionary,old:Dictionary)->bool:
	if not d.has("market_receipts") or not d.has("military_receipts"):return _bad("r102_paid_history_fields")
	if not d.market_receipts is Array or not d.military_receipts is Array:return _bad("r102_paid_history_type")
	for i:int in d.market_receipts.size():
		var row=d.market_receipts[i]
		if not row is Dictionary or not row.has("r102_established"):continue
		if not _keys(row,["tick","seat","kind","site","before","after","quote","r102_established","reserve","full_reinforcement_topup"]) or row.kind!="exchange" or not row.r102_established is bool or not row.r102_established or not row.full_reinforcement_topup is bool or not _record_time(g,row,0) or row.seat==d.human or not _int(row.site,0,g.sites.size()-1) or not _trip(row.before) or not _trip(row.after) or not _trip(row.reserve):return _bad("r102_market_receipt_schema")
		var site:Dictionary=g.sites[row.site]
		if site.owner!=row.seat or site.kind!="market" or not row.quote is Dictionary or not _keys(row.quote,["from","to","paid","amount","ready"]) or row.quote.from not in [2,0] or row.quote.to!=1:return _bad("r102_market_receipt_site_quote")
		var native:Dictionary=g.market_quote(row.quote.from,1)
		native["ready"]=row.tick+g.MARKET_TRADE_TICKS
		if row.quote!=native or not range(3).all(func(k):return row.before[k]-row.after[k]==(native.paid if k==native.from else 0)):return _bad("r102_market_receipt_fee")
		var minimum_wood:int=row.reserve[1] if row.full_reinforcement_topup else row.reserve[1]-g.WORKER_COST[1]
		if minimum_wood<=0 or row.after[0]<row.reserve[0] or row.after[2]<row.reserve[2] or row.before[1]>=minimum_wood or row.after[1]+native.amount<minimum_wood:return _bad("r102_market_receipt_reserve")
		for f:String in ["r102_established","reserve","full_reinforcement_topup"]:old.market_receipts[i].erase(f)
	for i:int in d.military_receipts.size():
		var row=d.military_receipts[i]
		if not row is Dictionary or row.get("kind","")!="r102_established_paid_reinforcement":continue
		if not _keys(row,["tick","seat","kind","role","site","before","after","fee","reserve","field","native_cap","target"]) or not _record_time(g,row,0) or row.seat==d.human or not _int(row.site,0,g.sites.size()-1) or not _trip(row.before) or not _trip(row.after) or not _trip(row.fee) or not _trip(row.reserve) or row.role not in ["spear","bow"] or not _int(row.field,9,GuardedAI.R102_ESTABLISHED_FIELD_CAP-1) or row.target!=GuardedAI.R102_ESTABLISHED_FIELD_CAP or not _int(row.native_cap,row.field+1,MAX_ID):return _bad("r102_reinforcement_receipt_schema")
		var site:Dictionary=g.sites[row.site]
		if site.owner!=row.seat or site.kind!="barracks" or row.fee!=g.unit_spec(row.role).cost or not range(3).all(func(k):return row.before[k]-row.after[k]==row.fee[k] and row.after[k]>=row.reserve[k]):return _bad("r102_reinforcement_receipt_fee")
		for f:String in ["role","fee","reserve","field","native_cap","target"]:old.military_receipts[i].erase(f)
		# Inherited chronological paid-receipt envelope requires proof field;
		# the actual R102-specific proof is validated above, not serialized
		# as this common projection.
		old.military_receipts[i]["proof"]={}
	return true
