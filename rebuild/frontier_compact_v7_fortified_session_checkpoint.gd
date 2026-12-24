extends "res://frontier_compact_v5_unified_session_checkpoint.gd"
## Distinct strict V7 model+AI session only. No old view, slot, witness.
const V7ModelCodec=preload("res://frontier_compact_v7_fortified_match_checkpoint.gd")
const FortifiedAI=preload("res://frontier_realm_compact_fortified_ai.gd")
const V7Format="valley-crown-session-city-compact-fortified-v7"
const V7AIHash="b3336c31a8fa24c4a332e7564c03136dc2c053dd5fef32a24bf1864e0e22d025"
const V7ModelCodecHash="31637bd2557dbb3e340c7511b655c33d1e8f68de5ca6e9cabad47eb925cd0473"
const V5SessionHash="3e8f25952488d39903ed04ed1db94a08680a663e4a0195c75782195f2a1f2f8b"
const V6ParentModelHash="c5094af754cad2750a7e82a1e73e6e2d60563eb129347968a2bbc6bfb66b3419"
const V6ParentAIHash="e2820430e5f9f926513e57b94568371575aab954a50e8e173f68297671510239"
const V7Build="city-compact-fortified-v7-r197-"+UnifiedBuild+"-"+V5SessionHash+"-"+V7ModelCodec.V7_MODEL+"-"+V7ModelCodecHash+"-"+V7AIHash+"-"+V6ParentModelHash+"-"+V6ParentAIHash
const V7Kind="compact_unified_fortified_keep"
const DOCTRINE_FIELDS=["doctrine_orders","doctrine_paid","doctrine_observed","doctrine_pending","doctrine_next_probe","doctrine_active","doctrine_resume"]
func _init():codec=V7ModelCodec.new()
func _kind(bot)->String:return V7Kind if bot is FortifiedAI and bot.get_script()==FortifiedAI else ""
func _profile(g,kind:String)->bool:return kind==V7Kind and codec._typed_scope(g)
func _snapshot(bot,kind:String)->Dictionary:
	var d:Dictionary=super._snapshot(bot,UnifiedKind)
	for f:String in DOCTRINE_FIELDS.slice(0,5):d[f]=bot.get(f)
	d["doctrine_active"]=bot._doctrine_economy_active
	d["doctrine_resume"]=bot._doctrine_ordinary_resume
	return d
func _validate(g,bot,d:Dictionary,kind:String)->bool:
	if kind!=V7Kind:return _bad("v7_doctrine_kind")
	var previous:Dictionary=d.duplicate()
	for f:String in DOCTRINE_FIELDS:
		if not previous.has(f):return _bad("v7_doctrine_field")
		previous.erase(f)
	# Old generic action validation allows these tags structurally. Keep
	# full old rolling trace, do not truncate or drop the new rows, then
	# independently require all exact new reciprocal receipts below.
	if not super._validate(g,bot,previous,UnifiedKind):return false
	if not d.doctrine_active is bool or d.doctrine_active or not d.doctrine_resume is bool or d.doctrine_resume:return _bad("v7_doctrine_unstable_boundary")
	for f:String in DOCTRINE_FIELDS.slice(0,3):
		if not d[f] is Array or d[f].size()>MAX_ROWS:return _bad("v7_doctrine_rows")
	if not d.doctrine_pending is Dictionary or d.doctrine_pending.size()>g.players.size() or not d.doctrine_next_probe is Dictionary or d.doctrine_next_probe.size()>g.players.size():return _bad("v7_doctrine_memos")
	if not d.doctrine_next_probe.keys().all(func(s):return _int(s,0,g.players.size()-1) and s!=d.human and _int(d.doctrine_next_probe[s],130,g.ticks+130)):return _bad("v7_doctrine_probe")
	return _validate_doctrine_tape(g,d)

func _market_ref(g,site:Variant,seat:int)->bool:
	return _int(site,0,g.sites.size()-1) and g.sites[site].kind=="market" and g.sites[site].owner==seat

func _proof(g,row:Dictionary)->bool:
	var proof:Variant=row.proof;var p:Dictionary=g.players[row.seat]
	if not proof is Dictionary or not _keys(proof,["choice","farmers","crop","paid_troops","queued","production","food"]) or proof.choice not in ["economy","military"] or not _int(proof.farmers,0,p.worker_ids.size()) or not _int(proof.crop,0,p.crop_delivered) or not _int(proof.paid_troops,0,maxi(0,p.troop_ids.size()-2)) or not _int(proof.queued,0,g.sites.size()*4) or not _int(proof.production,0,g.sites.size()) or not _int(proof.food,0,MAX_ID*MAX_ID) or proof.food!=row.before[0] or p.age!=3 or not _int(row.field,4,p.troop_ids.size()):return false
	var choice:=""
	if proof.production>0 and proof.paid_troops+proof.queued>=4 and proof.food>=120 and (proof.queued>0 or proof.farmers==0):choice="military"
	elif proof.crop>=48 and proof.farmers>=1:choice="economy"
	elif proof.production>0 and proof.paid_troops+proof.queued>=4 and proof.food>=120:choice="military"
	return proof.choice==choice

func _validate_doctrine_tape(g,d:Dictionary)->bool:
	if d.doctrine_orders!=d.doctrine_paid:return _bad("v7_doctrine_orders_paid")
	var paid:Dictionary={};var civic:Dictionary={};var fees:Dictionary={};var by_seat:Dictionary={};var decisions:Dictionary={};var market_sites:Dictionary={};var higher:Dictionary={}
	for f:String in ["recovery_orders","fortification_orders","storehouse_orders"]:
		for row:Dictionary in d[f]:higher[JSON.stringify([row.tick,row.seat])]=true
	for f:String in ["military_receipts","market_receipts"]:
		for row:Dictionary in d[f]:higher[JSON.stringify([row.tick,row.seat])]=true
	for row:Array in d.observed_orders:
		if row[2] in ["resume","train","build"]:higher[JSON.stringify([row[0],row[1]])]=true
	for row:Array in d.civic_orders:
		if not row[2].begins_with("compact_doctrine_"):continue
		var k:=_key(row[0],row[1],row[2],row[3])
		if civic.has(k) or row[2] not in ["compact_doctrine_market","compact_doctrine_research"]:return _bad("v7_doctrine_civic")
		civic[k]=row[4]
	for row:Dictionary in d.civic_receipts:
		if not row.kind.begins_with("compact_doctrine_"):
			higher[JSON.stringify([row.tick,row.seat])]=true;continue
		var k:=_key(row.tick,row.seat,row.kind,row.target)
		if fees.has(k) or row.kind not in ["compact_doctrine_market","compact_doctrine_research"]:return _bad("v7_doctrine_fee")
		fees[k]=row
	var previous:=0
	for row:Variant in d.doctrine_paid:
		if not _record_time(g,row,previous) or row.seat==d.human or not row.has("kind") or row.kind not in ["market","research"]:return _bad("v7_doctrine_paid_time")
		var fields:Array=["tick","seat","kind","site","before","after","cost","reserve","proof","field"]
		fields.append_array(["worker"] if row.kind=="market" else ["choice","ready"])
		if not _keys(row,fields) or not _market_ref(g,row.site,row.seat) or not _trip(row.before) or not _trip(row.after) or not _trip(row.cost) or not _trip(row.reserve) or row.reserve not in [[45,45,0],[35,63,0]] or not _proof(g,row):return _bad("v7_doctrine_paid_schema")
		var cost:Array=g.MARKET_SPEC.cost if row.kind=="market" else g.CHARTER_COST
		if row.cost!=cost or not range(3).all(func(k):return row.before[k]-row.after[k]==cost[k] and row.after[k]>=row.reserve[k]+(g.CHARTER_COST[k] if row.kind=="market" else 0)):return _bad("v7_doctrine_exact_fee")
		var key:=_key(row.tick,row.seat,"compact_doctrine_"+row.kind,row.site)
		var decision:=JSON.stringify([row.tick,row.seat])
		if paid.has(key) or decisions.has(decision) or higher.has(decision) or not civic.has(key) or not fees.has(key) or civic[key]!=row.after:return _bad("v7_doctrine_priority_link")
		var fee:Dictionary=fees[key]
		if fee.before!=row.before or fee.after!=row.after or fee.cost!=row.cost:return _bad("v7_doctrine_fee_link")
		paid[key]=row;decisions[decision]=true
		if row.kind=="market":
			if market_sites.has(row.site) or not _ref(g,row.worker,row.seat,"worker") or not d.doctrine_next_probe.has(row.seat) or d.doctrine_next_probe[row.seat]<row.tick+130 or not g.site_footprint("market",g.sites[row.site].pos).all(func(q):return g.home_survey[row.seat].has(q)):return _bad("v7_doctrine_market")
			market_sites[row.site]=row
		else:
			if row.choice!=row.proof.choice or not _int(row.ready,row.tick+g.CHARTER_TICKS,row.tick+g.CHARTER_TICKS):return _bad("v7_doctrine_research")
			if not by_seat.has(row.seat):by_seat[row.seat]=[]
			by_seat[row.seat].append(row)
		previous=row.tick
	if paid.size()!=fees.size() or paid.size()!=civic.size():return _bad("v7_doctrine_unlinked_civic")
	var trace:Dictionary={}
	for row:Array in d.observed_orders:
		if not row[2].begins_with("compact_doctrine_"):continue
		var key:=_key(row[0],row[1],row[2],row[3])
		if not paid.has(key) or trace.has(key):return _bad("v7_doctrine_trace")
		trace[key]=true
	for row:Dictionary in d.doctrine_paid:
		if d.observed_orders.size()==512 and row.tick<=d.observed_orders[0][0]:continue
		if not trace.has(_key(row.tick,row.seat,"compact_doctrine_"+row.kind,row.site)):return _bad("v7_doctrine_trace_missing")
	return _validate_doctrine_outcomes(g,d,paid,by_seat)

func _validate_doctrine_outcomes(g,d:Dictionary,paid:Dictionary,by_seat:Dictionary)->bool:
	var finished:Dictionary={};var previous:=0
	for row:Variant in d.doctrine_observed:
		if not _record_time(g,row,previous) or not _keys(row,["tick","seat","kind","site","choice","paid_tick","ready"]) or row.seat==d.human or row.kind not in ["completed","cancelled"] or row.choice not in ["economy","military"] or not _int(row.paid_tick,0,row.tick) or not _int(row.ready,row.paid_tick+g.CHARTER_TICKS,row.paid_tick+g.CHARTER_TICKS) or not _market_ref(g,row.site,row.seat):return _bad("v7_doctrine_outcome")
		var key:=_key(row.paid_tick,row.seat,"compact_doctrine_research",row.site)
		if not paid.has(key) or finished.has(key) or row.choice!=paid[key].choice or row.ready!=paid[key].ready:return _bad("v7_doctrine_outcome_link")
		if row.kind=="completed" and row.tick<row.ready:return _bad("v7_doctrine_early_complete")
		if row.kind=="cancelled" and (row.tick>row.ready or g.sites[row.site].hp>0.):return _bad("v7_doctrine_cancel")
		finished[key]=row;previous=row.tick
	for seat:Variant in d.doctrine_pending:
		if not _int(seat,0,g.players.size()-1) or seat==d.human or not by_seat.has(seat) or not d.doctrine_pending[seat] is Dictionary:return _bad("v7_doctrine_pending_ref")
	for seat:int in g.players.size():
		if seat==d.human:continue
		var p:Dictionary=g.players[seat]
		var rows:Array=by_seat.get(seat,[])
		var final_choice:=""
		var pending:Dictionary={}
		var last_event_tick:=-1
		for row:Dictionary in rows:
			if final_choice!="" or not pending.is_empty() or row.tick<last_event_tick:return _bad("v7_doctrine_research_sequence")
			var k:=_key(row.tick,seat,"compact_doctrine_research",row.site)
			if finished.has(k):
				var event:Dictionary=finished[k]
				last_event_tick=event.tick
				if event.kind=="completed":final_choice=row.choice
			else:pending=row
		if pending.is_empty():
			if d.doctrine_pending.has(seat) or p.charter_pending!="":return _bad("v7_doctrine_unlinked_pending")
		elif not d.doctrine_pending.has(seat) or d.doctrine_pending[seat]!=pending or p.charter_pending!=pending.choice or p.charter_site!=pending.site or p.charter_ready!=pending.ready or p.hp<=0.:return _bad("v7_doctrine_pending_reciprocal")
		if p.hp>0. and p.charter_choice!=final_choice:return _bad("v7_doctrine_choice_reciprocal")
	return true

func _save_session(g,bot,seed:int,tx)->Dictionary:
	if tx!=null or _kind(bot)!=V7Kind or bot._unified_economy_active or bot._unified_ordinary_resume or bot._doctrine_economy_active or bot._doctrine_ordinary_resume or not is_same(g,bot.match_state) or not _profile(g,V7Kind) or bot.human_seat!=g.home_food_handoff_seat:return _fail("v7_doctrine_controller_scope")
	error=""
	var m:Dictionary=codec._save_model(g,null)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(_snapshot(bot,V7Kind))
	if not codec.error.is_empty():return _fail("v7_doctrine_ai_"+codec.error)
	var body:=JSON.stringify({"kind":V7Kind,"seed":str(seed),"model":m.text,"ai":JSON.stringify(a)})
	var text:=JSON.stringify({"format":V7Format,"build":V7Build,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("v7_doctrine_size")
	var restored:Dictionary=_restore_session(text,tx)
	if not restored.ok:return _fail("v7_doctrine_roundtrip_"+restored.error)
	return {"ok":true,"text":text}
func _restore_session(text:String,tx)->Dictionary:
	if tx!=null:return _fail("v7_doctrine_witness_session")
	error=""
	if not codec._json_safe(text,4):return _fail("v7_doctrine_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("v7_doctrine_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]) or env.format!=V7Format or env.build!=V7Build or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("v7_doctrine_envelope")
	if not codec._json_safe(env.body,4) or parser.parse(env.body)!=OK:return _fail("v7_doctrine_body")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or body.kind!=V7Kind or not body.model is String or not body.ai is String or not codec._integer(body.seed) or JSON.stringify(body)!=env.body:return _fail("v7_doctrine_body_schema")
	var m:Dictionary=codec.restore_model(body.model)
	if not m.ok or not _profile(m.get("model"),V7Kind):return _fail("v7_doctrine_model")
	var g=m.model
	if not codec._json_safe(body.ai,C.MAX_DEPTH*3) or parser.parse(body.ai)!=OK or JSON.stringify(parser.data)!=body.ai:return _fail("v7_doctrine_ai_parse")
	codec.error="";codec.nodes=0
	var d:Variant=codec._unpack(parser.data)
	if not codec.error.is_empty() or not d is Dictionary or not d.has("human") or not _int(d.human,-1,g.players.size()-1) or d.human!=g.home_food_handoff_seat:return _fail("v7_doctrine_ai_human")
	var seed:=int(body.seed)
	var bot=FortifiedAI.new(g,d.human,seed)
	if not _validate(g,bot,d,V7Kind):return _fail(error)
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
	var again:Variant=codec._pack(_snapshot(bot,V7Kind))
	if not codec.error.is_empty() or JSON.stringify(again)!=body.ai:return _fail("v7_doctrine_reencode")
	return {"ok":true,"model":g,"bot":bot,"kind":V7Kind,"seed":seed}
