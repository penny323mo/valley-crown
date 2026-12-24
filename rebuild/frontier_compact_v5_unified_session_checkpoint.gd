extends "res://frontier_compact_v4_session_checkpoint.gd"
## Strict isolated integrated V5 model + unified territorial/storage controller.
## No old view/slot/witness, no arbitrary objects, no UI/storage route.
## All prior V3 forestry and V4 territorial validation retained through super.
const V5ModelCodec=preload("res://frontier_compact_v5_match_checkpoint.gd")
const UnifiedAI=preload("res://frontier_realm_compact_unified_ai.gd")
const UnifiedFormat="valley-crown-session-city-compact-unified-v5"
const UnifiedAIHash="e5646039d79ac6245103874fe9e6783df32c4a475906ab08ebbd1ee5fd1ce425"
const UnifiedBuild="city-compact-unified-v5-r134-"+V4Build+"-"+V5ModelCodec.V5_MODEL+"-"+UnifiedAIHash
const UnifiedKind="compact_unified_storehouse_fortification"
const UNIFIED_FIELDS=["storehouse_orders","storehouse_paid","storehouse_next_probe","storehouse_fallback_probes","unified_active","unified_resume"]
func _init():codec=V5ModelCodec.new()
func _kind(bot)->String:return UnifiedKind if bot is UnifiedAI and bot.get_script()==UnifiedAI else ""
func _profile(g,kind:String)->bool:return kind==UnifiedKind and codec._typed_scope(g)
func _snapshot(bot,kind:String)->Dictionary:
	var d:Dictionary=super._snapshot(bot,V4Kind)
	for name:String in UNIFIED_FIELDS.slice(0,4):d[name]=bot.get(name)
	d["unified_active"]=bot._unified_economy_active
	d["unified_resume"]=bot._unified_ordinary_resume
	return d
func _validate(g,bot,d:Dictionary,kind:String)->bool:
	if kind!=UnifiedKind:return _bad("v5_unified_kind")
	var prior:Dictionary=d.duplicate()
	for name:String in UNIFIED_FIELDS:
		if not prior.has(name):return _bad("v5_unified_schema")
		prior.erase(name)
	if not super._validate(g,bot,prior,V4Kind):return false
	if not d.unified_active is bool or d.unified_active or not d.unified_resume is bool or d.unified_resume:return _bad("v5_unified_unstable_boundary")
	for name:String in ["storehouse_orders","storehouse_paid"]:
		if not d[name] is Array or d[name].size()>MAX_ROWS:return _bad("v5_storehouse_receipt_size")
	if not d.storehouse_next_probe is Dictionary or d.storehouse_next_probe.size()>g.players.size() or not d.storehouse_next_probe.keys().all(func(seat):return _int(seat,0,g.players.size()-1) and seat!=d.human and _int(d.storehouse_next_probe[seat],130,g.ticks+130)):return _bad("v5_storehouse_probe_timer")
	return _warehouse(g,d)
func _warehouse_ref(g,id:Variant,seat:int)->bool:
	return _int(id,0,g.sites.size()-1) and g.sites[id].kind=="storehouse" and g.sites[id].owner==seat
func _warehouse_stock(g,id:Variant,seat:int)->bool:
	if not _int(id,0,g.stock.size()-1):return false
	var pile:Dictionary=g.stock[id]
	# Original managed owner preserved after destruction. Current remaining
	# stock and sight do not prove old planning-time observations.
	return pile.source==-1 and (pile.get("farm_owner",pile.get("woodlot_owner",pile.owner))==seat) and (pile.owner==-1 or pile.owner==seat)
func _warehouse_score(g,seat:int,site:int,builder:int,score:Variant)->bool:
	if not score is Dictionary or not _keys(score,["workers","saving"]) or not score.workers is Array or score.workers.size()<2 or score.workers.size()>4 or not _int(score.saving,6,4*g.map.width*g.map.width):return false
	var seen:Dictionary={};var sum:=0
	for row:Variant in score.workers:
		if not row is Dictionary or not _keys(row,["worker","node","old","planned","saving"]) or not _ref(g,row.worker,seat,"worker") or row.worker==builder or seen.has(row.worker) or not _warehouse_stock(g,row.node,seat):return false
		if not _int(row.old,5,g.map.width*g.map.width) or not _int(row.planned,0,g.map.width*g.map.width) or not _int(row.saving,g.STOREHOUSE_MIN_ROUTE_SAVING,g.map.width*g.map.width) or row.old-row.planned!=row.saving:return false
		if g.map.distance(g.stock[row.node].pos-g.sites[site].pos)>g.STOREHOUSE_SERVICE_RADIUS:return false
		seen[row.worker]=true;sum+=row.saving
	return sum==score.saving
func _warehouse(g,d:Dictionary)->bool:
	var civic:Dictionary={};var fees:Dictionary={};var build:Dictionary={};var accepted_builds:Dictionary={}
	var prior_decisions:Dictionary={}
	# New lower-priority storage cannot share a seat/tick with any prior
	# inherited forestry/tower accepted order; check retained ordinary
	# resume trace as well, but do not infer missing truncated observations.
	for f:String in ["recovery_orders","fortification_orders"]:
		for row:Dictionary in d[f]:prior_decisions[JSON.stringify([row.tick,row.seat])]=true
	for row:Array in d.observed_orders:
		if row[2]=="resume":prior_decisions[JSON.stringify([row[0],row[1]])]=true
	for row:Array in d.civic_orders:
		if not row[2].begins_with("compact_storehouse_"):continue
		var k:=_key(row[0],row[1],row[2],row[3])
		if civic.has(k) or row[2] not in ["compact_storehouse_build","compact_storehouse_resume"]:return _bad("v5_storehouse_civic")
		civic[k]=row[4]
	for row:Dictionary in d.civic_receipts:
		if not row.kind.begins_with("compact_storehouse_"):continue
		var k:=_key(row.tick,row.seat,row.kind,row.target)
		if fees.has(k) or row.kind!="compact_storehouse_build":return _bad("v5_storehouse_civic_fee")
		fees[k]=row
	var seen:Dictionary={};var seen_sites:Dictionary={};var decisions:Dictionary={};var prev:=0
	for row:Variant in d.storehouse_orders:
		if not _record_time(g,row,prev) or row.seat==d.human or not row.has("kind") or row.kind not in ["build","resume"]:return _bad("v5_storehouse_order")
		var fields:Array=["tick","seat","kind","site","worker"]
		fields.append_array(["before","after","cost","reserve","estimated_visible_saving"] if row.kind=="build" else ["remaining","bank"])
		if not _keys(row,fields) or not _warehouse_ref(g,row.site,row.seat) or not _ref(g,row.worker,row.seat,"worker"):return _bad("v5_storehouse_refs")
		var k:=_key(row.tick,row.seat,"compact_storehouse_"+row.kind,row.site)
		var decision:=JSON.stringify([row.tick,row.seat])
		if seen.has(k) or not civic.has(k) or decisions.has(decision) or prior_decisions.has(decision):return _bad("v5_storehouse_priority_civic")
		seen[k]=true;decisions[decision]=true
		# AI plan prefilters entirely within the owner's authored home survey.
		if not g.site_footprint("storehouse",g.sites[row.site].pos).all(func(c):return g.home_survey[row.seat].has(c)):return _bad("v5_storehouse_ai_scope")
		if row.kind=="build":
			if not d.storehouse_next_probe.has(row.seat) or d.storehouse_next_probe[row.seat]<row.tick+130:return _bad("v5_storehouse_paid_probe")
			if seen_sites.has(row.site) or not fees.has(k) or not _trip(row.before) or not _trip(row.after) or not _trip(row.cost) or row.cost!=g.STOREHOUSE_SPEC.cost or not _trip(row.reserve) or row.reserve not in [[45,45,0],[35,63,0]] or not range(3).all(func(i):return row.before[i]-row.after[i]==row.cost[i] and row.after[i]>=row.reserve[i]) or not _warehouse_score(g,row.seat,row.site,row.worker,row.estimated_visible_saving):return _bad("v5_storehouse_paid")
			var f:Dictionary=fees[k]
			if f.before!=row.before or f.after!=row.after or f.cost!=row.cost or civic[k]!=row.after:return _bad("v5_storehouse_fee_link")
			build[k]=row;accepted_builds[k]=true;seen_sites[row.site]=true
		else:
			if not row.remaining is float or not is_finite(row.remaining) or row.remaining<=0. or row.remaining>g.STOREHOUSE_SPEC.seconds or not _trip(row.bank) or civic[k]!=row.bank or fees.has(k):return _bad("v5_storehouse_resume")
		prev=row.tick
	if seen.size()!=civic.size() or build.size()!=fees.size():return _bad("v5_storehouse_unlinked_civic")
	# Observed commands are a 512-row rolling ring, not a complete ledger.
	# Reject forged retained storehouse traces and require each receipt that
	# must still be retained. At the oldest retained tick, intra-tick
	# positions may have been truncated, so only positive linkage is safe.
	var trace:Dictionary={}
	for row:Array in d.observed_orders:
		if not row[2].begins_with("compact_storehouse_"):continue
		var key:=_key(row[0],row[1],row[2],row[3])
		if not seen.has(key) or trace.has(key):return _bad("v5_storehouse_trace_link")
		trace[key]=true
	for row:Dictionary in d.storehouse_orders:
		if d.observed_orders.size()==512 and row.tick<=d.observed_orders[0][0]:continue
		if not trace.has(_key(row.tick,row.seat,"compact_storehouse_"+row.kind,row.site)):return _bad("v5_storehouse_trace_missing")
	prev=0
	for row:Variant in d.storehouse_paid:
		if not _record_time(g,row,prev) or not _keys(row,["tick","seat","kind","site","worker","before","after","cost","reserve","estimated_visible_saving"]) or row.kind!="build" or not _warehouse_ref(g,row.site,row.seat) or not _ref(g,row.worker,row.seat,"worker") or not _trip(row.before) or not _trip(row.after) or not _trip(row.cost) or not _trip(row.reserve) or not _warehouse_score(g,row.seat,row.site,row.worker,row.estimated_visible_saving):return _bad("v5_storehouse_paid_schema")
		var k:=_key(row.tick,row.seat,"compact_storehouse_build",row.site)
		if not build.has(k) or build[k]!=row:return _bad("v5_storehouse_paid_reciprocal")
		build.erase(k);prev=row.tick
	if not build.is_empty():return _bad("v5_storehouse_missing_paid")
	if not d.storehouse_fallback_probes is Array or d.storehouse_fallback_probes.size()>64:return _bad("v5_fallback_probe_limit")
	var probes:Dictionary={};prev=0
	for row:Variant in d.storehouse_fallback_probes:
		if not _record_time(g,row,prev) or not _keys(row,["tick","seat","old_ranked","old_choices","raw","legal","optimistic","exact","attempts","accepted"]) or row.seat==d.human:return _bad("v5_fallback_probe_schema")
		var decision:=JSON.stringify([row.tick,row.seat])
		if probes.has(decision) or prior_decisions.has(decision) or not d.storehouse_next_probe.has(row.seat) or d.storehouse_next_probe[row.seat]<row.tick+130:return _bad("v5_fallback_probe_binding")
		probes[decision]=true
		if not _int(row.old_ranked,0,MAX_ID) or not _int(row.old_choices,0,mini(16,row.old_ranked)) or not _int(row.raw,0,MAX_ID) or not _int(row.legal,0,row.raw) or not _int(row.optimistic,0,row.legal) or not _int(row.exact,0,mini(16,row.optimistic)) or not _int(row.attempts,0,mini(16,row.exact*2)) or not _int(row.accepted,-1,g.sites.size()-1):return _bad("v5_fallback_probe_bounds")
		if row.accepted>=0 and (row.attempts==0 or not _warehouse_ref(g,row.accepted,row.seat) or not accepted_builds.has(_key(row.tick,row.seat,"compact_storehouse_build",row.accepted))):return _bad("v5_fallback_probe_paid_link")
		if row.accepted<0 and decisions.has(decision):return _bad("v5_fallback_probe_order")
		prev=row.tick
	return true
func _save_session(g,bot,seed:int,tx)->Dictionary:
	if tx!=null or _kind(bot)!=UnifiedKind or bot._unified_economy_active or bot._unified_ordinary_resume or not is_same(g,bot.match_state) or not _profile(g,UnifiedKind) or bot.human_seat!=g.home_food_handoff_seat:return _fail("v5_unified_controller_scope")
	error=""
	var m:Dictionary=codec._save_model(g,null)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(_snapshot(bot,UnifiedKind))
	if not codec.error.is_empty():return _fail("v5_unified_ai_"+codec.error)
	var body:=JSON.stringify({"kind":UnifiedKind,"seed":str(seed),"model":m.text,"ai":JSON.stringify(a)})
	var text:=JSON.stringify({"format":UnifiedFormat,"build":UnifiedBuild,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("v5_unified_size")
	var restored:Dictionary=_restore_session(text,tx)
	if not restored.ok:return _fail("v5_unified_roundtrip_"+restored.error)
	return {"ok":true,"text":text}
func _restore_session(text:String,tx)->Dictionary:
	if tx!=null:return _fail("v5_unified_witness_session")
	error=""
	if not codec._json_safe(text,4):return _fail("v5_unified_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("v5_unified_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]) or env.format!=UnifiedFormat or env.build!=UnifiedBuild or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("v5_unified_envelope")
	if not codec._json_safe(env.body,4) or parser.parse(env.body)!=OK:return _fail("v5_unified_body")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or body.kind!=UnifiedKind or not body.model is String or not body.ai is String or not codec._integer(body.seed) or JSON.stringify(body)!=env.body:return _fail("v5_unified_body_schema")
	var m:Dictionary=codec.restore_model(body.model)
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
	return {"ok":true,"model":g,"bot":bot,"kind":UnifiedKind,"seed":seed}
