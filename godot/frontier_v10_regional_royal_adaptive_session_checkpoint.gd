extends "res://frontier_v10_regional_royal_council_session_checkpoint.gd"
## Strict new optional AI-only session. Exact Royal V4 MODEL wire and all legacy sessions unchanged.
const AdaptiveAI=preload("res://frontier_v10_regional_royal_adaptive_ai.gd")
const Royal=preload("res://frontier_v10_regional_royal_council_match.gd")
const AdaptiveKind="regional_royal_adaptive_opening_typed_v3"
const AdaptiveFormat="valley-crown-session-regional-royal-adaptive-v3"
const AdaptiveBuild=GuardedBuild+"-adaptive-opening-v3-visible-8-strict-training-"+"4eb21c1fb52c000091200e99be3cde3a8c1d58554b9cfbd7102c0dc8f54dfc7d"+"-"+"b267bb38a219bb67a24d3d322d0866f08080202b7421a743f431e18a528310b2"+"-"+"0ecb2f1b7350b6d25bfbcb6793e3327fded27e5d2f55f9e1844336c1e133e13d"+"-"+"1e45e62c9edbf6cb473ec40c95a85b69b849e570f393e135fc6d44579da089b9"
const ADAPTIVE_FIELDS=["mobilization","opening_budget_attempted","opening_budget_receipts"]
const END_REASONS=["urgent_or_existing_engagement","bounded_timeout","paid_mixed_cohort","ordinary_priority_started","ordinary_age_path_committed","ordinary_civic_budget_closes_path","ordinary_paid_cohort_unavailable"]
func _kind(bot)->String:
	return AdaptiveKind if bot is AdaptiveAI and bot.get_script()==AdaptiveAI else ""
func _profile(g,kind:String)->bool:
	return kind==AdaptiveKind and codec._typed_scope(g)
func _boundary(bot)->bool:
	return _kind(bot)==AdaptiveKind and bot._opening_budget_seat==-1 and bot._opening_budget_tick==-1 and bot._opening_budget_role==""
func _snapshot(bot,kind:String)->Dictionary:
	var d:Dictionary=super._snapshot(bot,GuardedKind)
	d["mobilization"]=bot.mobilization
	d["opening_budget_attempted"]=bot.opening_budget_attempted
	d["opening_budget_receipts"]=bot.opening_budget_receipts
	# Opening assembly/phase telemetry is append-only and NOT a decision input.
	return d
func _validate(g,bot,d:Dictionary,kind:String)->bool:
	if kind!=AdaptiveKind:return _bad("adaptive_kind")
	var old:=d.duplicate()
	for f:String in ADAPTIVE_FIELDS:
		if not old.has(f):return _bad("adaptive_fields")
		old.erase(f)
	if not super._validate(g,bot,old,GuardedKind):return false
	if not d.mobilization is Dictionary or d.mobilization.size()!=g.players.size() or not d.opening_budget_attempted is Dictionary or d.opening_budget_attempted.size()>g.players.size() or not d.opening_budget_receipts is Array or d.opening_budget_receipts.size()!=d.opening_budget_attempted.size():return _bad("adaptive_bounds")
	# Fresh source-pinned geometry, separate immutable value, never live state.
	var pristine=Royal.Initial.fresh(g.players.size())
	if pristine==null:return _bad("adaptive_initial_template")
	for seat:Variant in d.mobilization:
		if not _int(seat,0,g.players.size()-1):return _bad("adaptive_seat")
		var row:Variant=d.mobilization[seat]
		if not row is Dictionary or not _keys(row,["phase","started","deadline","ended","reason","initial"]) or row.phase not in ["mobilizing","ordinary"] or not _int(row.started,0,0) or not _int(row.deadline,AdaptiveAI.MOBILIZATION_DEADLINE,AdaptiveAI.MOBILIZATION_DEADLINE) or not row.initial is Array or row.initial!=pristine.players[seat].troop_ids.slice(0,2):return _bad("adaptive_phase_schema")
		if row.phase=="mobilizing":
			if not _int(row.ended,-1,-1) or row.reason!="":return _bad("adaptive_open_phase")
		else:
			if seat==d.human or not _int(row.ended,1,g.ticks) or row.reason not in END_REASONS:return _bad("adaptive_closed_phase")
			if row.reason=="bounded_timeout" and row.ended<row.deadline:return _bad("adaptive_early_timeout")
	for seat:Variant in d.opening_budget_attempted:
		if not _int(seat,0,g.players.size()-1) or seat==d.human or not _int(d.opening_budget_attempted[seat],1,mini(g.ticks,AdaptiveAI.MOBILIZATION_DEADLINE-1)):return _bad("adaptive_attempt")
		var row:Dictionary=d.mobilization[seat]
		if row.phase=="ordinary" and d.opening_budget_attempted[seat]>row.ended:return _bad("adaptive_attempt_after_close")
	var seen:Dictionary={};var last:=0
	for r:Variant in d.opening_budget_receipts:
		if not _record_time(g,r,last) or not _keys(r,["tick","seat","site","role","first_role","first_actor","ordinary","visible_force","before","after","fee","reserve","queue_before","queue_after","training","age_ready_before","age_ready_after","original_plan","queries","accepted","sites_unchanged","hire_unchanged"]):return _bad("adaptive_receipt_schema")
		if seen.has(r.seat) or d.opening_budget_attempted.get(r.seat,-1)!=r.tick or r.role not in ["spear","bow"] or r.first_role not in ["spear","bow"] or r.role==r.first_role or not _ref(g,r.first_actor,r.seat,r.first_role) or d.mobilization[r.seat].initial.has(r.first_actor) or not _int(r.site,0,g.sites.size()-1):return _bad("adaptive_receipt_link")
		var site:Dictionary=g.sites[r.site]
		if site.owner!=r.seat or site.kind!="barracks" or not _trip(r.before) or not _trip(r.after) or r.fee!=g.unit_spec(r.role).cost or r.reserve!=AdaptiveAI.MatchState.CLAIM_PRICE or not range(3).all(func(k):return r.before[k]>=r.fee[k]+r.reserve[k]):return _bad("adaptive_receipt_fee")
		if r.original_plan!={"kind":"age2","cost":AdaptiveAI.MatchState.AGE2_COST} or not r.ordinary is Dictionary or not _keys(r.ordinary,["kind","goal","field"]) or r.ordinary.kind!=r.role or not _int(r.ordinary.field,3,3) or r.ordinary.goal!=[r.fee[0]+r.reserve[0],r.fee[1]+r.reserve[1],r.fee[2]+r.reserve[2]]:return _bad("adaptive_receipt_plan")
		if not r.visible_force is Dictionary or not _keys(r.visible_force,["spear","bow","horse","armour","siege_crew"]) or not r.visible_force.values().all(func(v):return _int(v,0,g.next_id-1)) or r.visible_force.siege_crew!=0:return _bad("adaptive_receipt_visible")
		if r.queue_before!=[] or not r.queue_after is Array or r.queue_after.size()>4 or not r.training is float or not is_finite(r.training) or not is_equal_approx(r.training,float(g.unit_spec(r.role).time)) or not _int(r.age_ready_before,0,0) or not r.age_ready_after is int or r.age_ready_after not in [0,r.tick+AdaptiveAI.MatchState.AGE2_TICKS] or not _int(r.queries,0,2) or not r.accepted is bool or not r.sites_unchanged is bool or not r.hire_unchanged is bool:return _bad("adaptive_receipt_values")
		for q:Variant in r.queue_after:
			if not q is Dictionary or not _keys(q,["kind","left"]) or not q.kind is String or g.unit_spec(q.kind).is_empty() or not q.left is float or not is_finite(q.left) or q.left<=0.:return _bad("adaptive_receipt_queue")
		var paid:bool=r.queue_after.size()==1 and r.queue_after[0].kind==r.role and is_equal_approx(r.queue_after[0].left,r.training) and range(3).all(func(k):return r.before[k]-r.after[k]==r.fee[k]) and r.age_ready_after==r.age_ready_before and r.sites_unchanged and r.hire_unchanged
		if paid!=r.accepted:return _bad("adaptive_receipt_paid")
		# Ordinary spear/bow records use the inherited rolling observed_orders tape,
		# not the special military paid receipt array. If same-time tape still
		# retained, require actual ordinary accepted train record. Do not require
		# an already-evicted record from a late long match.
		if paid and not d.observed_orders.is_empty() and d.observed_orders[0][0]<r.tick and not d.observed_orders.any(func(o):return o==[r.tick,r.seat,"train",r.site]):return _bad("adaptive_receipt_train")
		seen[r.seat]=true;last=r.tick
	return true
func _save_session(g,bot,seed:int,tx)->Dictionary:
	if tx!=null or not _boundary(bot) or _kind(bot)!=AdaptiveKind or bot._sequential_scope!=-1 or bot._unified_economy_active or bot._unified_ordinary_resume or bot._doctrine_economy_active or bot._doctrine_ordinary_resume or not is_same(g,bot.match_state) or not _profile(g,AdaptiveKind) or bot.human_seat!=g.home_food_handoff_seat:return _fail("guarded_session_controller_scope")
	error=""
	if not _source_path_types(g):return _fail("guarded_session_source_path_types")
	var m:Dictionary=codec._save_model(g,null)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(_snapshot(bot,AdaptiveKind))
	if not codec.error.is_empty():return _fail("guarded_session_ai_"+codec.error)
	var body:=JSON.stringify({"kind":AdaptiveKind,"seed":str(seed),"model":m.text,"ai":JSON.stringify(a)})
	var text:=JSON.stringify({"format":AdaptiveFormat,"build":AdaptiveBuild,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("guarded_session_size")
	var restored:Dictionary=_restore_session(text,tx)
	if not restored.ok:return _fail("guarded_session_roundtrip_"+restored.error)
	if restored.seed!=seed or restored.kind!=AdaptiveKind or not codec._source_compare(restored.model,g,false).ok:return _fail("guarded_session_live_source")
	codec.error="";codec.nodes=0
	var source_again:Variant=codec._pack(_snapshot(bot,AdaptiveKind))
	if not codec.error.is_empty() or JSON.stringify(source_again)!=JSON.stringify(a):return _fail("guarded_session_live_ai")
	return {"ok":true,"text":text}
func _restore_session(text:String,tx)->Dictionary:
	if tx!=null:return _fail("guarded_session_witness_session")
	error=""
	if not codec._json_safe(text,4):return _fail("guarded_session_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("guarded_session_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]) or env.format!=AdaptiveFormat or env.build!=AdaptiveBuild or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("guarded_session_envelope")
	if not codec._json_safe(env.body,4) or parser.parse(env.body)!=OK:return _fail("guarded_session_body")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or body.kind!=AdaptiveKind or not body.model is String or not body.ai is String or not codec._integer(body.seed) or JSON.stringify(body)!=env.body:return _fail("guarded_session_body_schema")
	var m:Dictionary=codec.restore_model(body.model)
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
	return {"ok":true,"model":g,"bot":bot,"kind":AdaptiveKind,"seed":seed}
