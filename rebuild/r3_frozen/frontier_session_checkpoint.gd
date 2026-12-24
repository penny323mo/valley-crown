extends RefCounted
## Versioned offline model + approved strategy-controller state, no storage,
## UI, external auth, or arbitrary object/script deserialization.
const C=preload("res://r3_frozen/frontier_match_checkpoint.gd")
const N=preload("res://r3_frozen/frontier_realm_ai.gd")
const E=preload("res://r3_frozen/frontier_realm_easy_ai.gd")
const CN=preload("res://r3_frozen/frontier_realm_charter_normal_conservative.gd")
const CE=preload("res://r3_frozen/frontier_realm_charter_easy_ai.gd")
const FORMAT:="valley-crown-session-r3-v1"
const BUILD:="aebd987ae1bd564b302c83cc7edbd247445f7f33fb369bf9f1e661437d82b2af"
const MAX_ROWS:=100000
const MAX_ID:=4096
var error:=""
var codec=C.new()
func _fail(why:String)->Dictionary:return {"ok":false,"error":why}
func _bad(why:String)->bool:
	if error.is_empty():error=why
	return false
func _int(v:Variant,lo:int,hi:int)->bool:return v is int and v>=lo and v<=hi
func _keys(d:Dictionary,req:Array,opt:Array=[])->bool:return codec._keys(d,req,opt)
func _trip(v:Variant)->bool:return codec._triplet(v)
func _kind(bot)->String:
	if bot==null:return ""
	var script:Script=bot.get_script()
	if script==N:return "normal"
	if script==E:return "easy"
	if script==CN:return "charter_normal"
	if script==CE:return "charter_easy"
	return ""
func _ctor(kind:String)->Script:
	match kind:
		"normal":return N
		"easy":return E
		"charter_normal":return CN
		"charter_easy":return CE
	return null
func _profile(g,kind:String)->bool:
	return g.victory_profile=="conquest" and g.map.profile_id=="stronghold" and g.map.resource_profile=="belt" and g.economy_profile==("grand_estates_realm_charter" if kind.begins_with("charter_") else "grand_estates_realm")
func _snapshot(bot,kind:String)->Dictionary:
	var d:Dictionary={"human":bot.human_seat,"next_tick":bot.next_tick,"plans":bot.plans,"campaigns":bot.campaigns,
		"supply":bot.supply,"budget":bot.budget,"committed":bot.committed,"observed_orders":bot.observed_orders,
		"campaign_orders":bot.campaign_orders,"civic_orders":bot.civic_orders,"siege_proofs":bot.siege_proofs,
		"military_receipts":bot.military_receipts,"market_receipts":bot.market_receipts,"civic_receipts":bot.civic_receipts}
	if kind.ends_with("easy"):
		d["easy_round"]=bot.easy_round;d["easy_receipts"]=bot.easy_receipts
	if kind=="charter_easy":
		var p=bot.charter_planner
		d["charter"]={"receipts":p.receipts,"completed":p.completed,"seen":p.seen,"reasons":p.reasons}
	return d
func save_session(g,bot,seed:int)->Dictionary:
	var kind:=_kind(bot)
	if kind.is_empty() or not is_same(g,bot.match_state) or not _profile(g,kind):return _fail("unsupported_controller")
	if bot.human_seat!=g.home_food_handoff_seat:return _fail("human_seat_mismatch")
	var m:Dictionary=codec.save_model(g)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var ai:Variant=codec._pack(_snapshot(bot,kind))
	if not codec.error.is_empty():return _fail("ai_"+codec.error)
	var ai_text:=JSON.stringify(ai)
	var body:=JSON.stringify({"kind":kind,"seed":str(seed),"model":m.text,"ai":ai_text})
	var text:=JSON.stringify({"format":FORMAT,"build":BUILD,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("session_size")
	var restored:=restore_session(text)
	if not restored.ok:return _fail("source_"+restored.error)
	return {"ok":true,"text":text}
func restore_session(text:String)->Dictionary:
	error=""
	if not codec._json_safe(text,4):return _fail("session_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("session_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]):return _fail("session_schema")
	if env.format!=FORMAT or env.build!=BUILD:return _fail("wrong_session_version")
	if not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256:return _fail("session_checksum")
	if JSON.stringify(env)!=text or not codec._json_safe(env.body,4):return _fail("session_canonical")
	if parser.parse(env.body)!=OK:return _fail("body_parse")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or not body.kind is String or not body.model is String or not body.ai is String or not codec._integer(body.seed) or JSON.stringify(body)!=env.body:return _fail("body_schema")
	var ctor:=_ctor(body.kind)
	if ctor==null:return _fail("unapproved_controller")
	var m:Dictionary=codec.restore_model(body.model)
	if not m.ok:return _fail("model_"+m.error)
	var g=m.model
	if not _profile(g,body.kind):return _fail("profile_controller_mismatch")
	if not codec._json_safe(body.ai,C.MAX_DEPTH*3) or parser.parse(body.ai)!=OK:return _fail("ai_parse")
	var packed:Variant=parser.data
	if JSON.stringify(packed)!=body.ai:return _fail("ai_noncanonical")
	codec.error="";codec.nodes=0
	var d:Variant=codec._unpack(packed)
	if not codec.error.is_empty() or not d is Dictionary:return _fail("ai_"+(codec.error if not codec.error.is_empty() else "schema"))
	if not d.has("human") or not _int(d.human,-1,g.players.size()-1) or d.human!=g.home_food_handoff_seat:return _fail("ai_human")
	var seed:=int(body.seed)
	var bot=ctor.new(g,d.human,seed)
	# Constructor's RNG is local only; its one-time draws are verified.
	if not _validate(g,bot,d,body.kind):return _fail(error)
	bot.next_tick=d.next_tick;bot.plans=d.plans;bot.campaigns=d.campaigns;bot.supply=d.supply
	bot.budget=d.budget;bot.committed=d.committed;bot.observed_orders=d.observed_orders;bot.campaign_orders=d.campaign_orders
	bot.civic_orders=d.civic_orders;bot.siege_proofs=d.siege_proofs;bot.military_receipts=d.military_receipts
	bot.market_receipts=d.market_receipts;bot.civic_receipts=d.civic_receipts
	if body.kind.ends_with("easy"):
		bot.easy_round=d.easy_round;bot.easy_receipts=d.easy_receipts
	if body.kind=="charter_easy":
		var advisor=bot.charter_planner
		advisor.receipts=d.charter.receipts;advisor.completed=d.charter.completed;advisor.seen=d.charter.seen;advisor.reasons=d.charter.reasons
	codec.error="";codec.nodes=0
	var packed_again:Variant=codec._pack(_snapshot(bot,body.kind))
	if not codec.error.is_empty() or JSON.stringify(packed_again)!=body.ai:return _fail("ai_reencode_mismatch")
	return {"ok":true,"model":g,"bot":bot,"kind":body.kind,"seed":seed}

func _memo(d:Variant,lo:int,hi:int,max_tick:int)->bool:
	if not d is Dictionary:return false
	return d.keys().all(func(k):return _int(k,lo,hi) and _int(d[k],0,max_tick))
func _truths(d:Variant,lo:int,hi:int)->bool:
	if not d is Dictionary:return false
	return d.keys().all(func(k):return _int(k,lo,hi) and d[k] is bool and d[k])
func _action(v:Variant)->bool:return v is String and not v.is_empty() and v.length()<=64
func _row_time(g,row:Variant,prev:int)->bool:return row is Array and row.size()>=2 and _int(row[0],prev,g.ticks) and _int(row[1],0,g.players.size()-1)
func _record_time(g,row:Variant,prev:int)->bool:return row is Dictionary and row.has("tick") and row.has("seat") and _int(row.tick,prev,g.ticks) and _int(row.seat,0,g.players.size()-1)
func _owned_units(g,seat:int,ids:Variant)->bool:
	if not ids is Array:return false
	var seen:Dictionary={}
	for id:Variant in ids:
		if not _int(id,1,g.next_id-1) or not g.people.has(id) or g.people[id].seat!=seat or g.people[id].kind=="worker" or seen.has(id):return false
		seen[id]=true
	return true
func _validate(g,bot,d:Dictionary,kind:String)->bool:
	var fields:Array=["human","next_tick","plans","campaigns","supply","budget","committed","observed_orders","campaign_orders","civic_orders","siege_proofs","military_receipts","market_receipts","civic_receipts"]
	if kind.ends_with("easy"):fields.append_array(["easy_round","easy_receipts"])
	if kind=="charter_easy":fields.append("charter")
	if not _keys(d,fields) or not bot._enabled():return _bad("ai_fields")
	var cadence:=26 if kind.ends_with("easy") else 13
	# Snapshot between complete update calls, never a mid-decision alias.
	if not _int(d.next_tick,g.ticks if g.winner>=0 else g.ticks+1,g.ticks+cadence) or not d.committed is Dictionary or not d.committed.is_empty():return _bad("ai_unstable_boundary")
	if not d.plans is Array or not d.campaigns is Array or not d.supply is Array or d.plans.size()!=g.players.size() or d.campaigns.size()!=g.players.size() or d.supply.size()!=g.players.size():return _bad("ai_seat_arrays")
	for seat:int in g.players.size():
		var p:Variant=d.plans[seat];var f:Variant=d.campaigns[seat];var s:Variant=d.supply[seat]
		if not p is Dictionary or not _keys(p,["target","blocked","tie","cavalry_commission_until"]) or not _int(p.target,-1,g.outposts.size()-1) or not _memo(p.blocked,0,g.outposts.size()-1,g.ticks+100) or not _int(p.tie,0,499) or p.tie!=bot.plans[seat].tie or not _int(p.cavalry_commission_until,-1,g.ticks+450):return _bad("ai_plan_or_seed")
		if not f is Dictionary or not _keys(f,["phase","sector","flag","cleared","blocked_sector","blocked_flag"]) or f.phase not in ["expansion","muster","assault"] or not _int(f.sector,-1,g.players.size()-1) or not _int(f.flag,-1,g.outposts.size()-1) or not _truths(f.cleared,0,g.players.size()-1) or not _memo(f.blocked_sector,0,g.players.size()-1,g.ticks+100) or not _memo(f.blocked_flag,0,g.outposts.size()-1,g.ticks+100):return _bad("ai_campaign")
		if f.cleared.keys().any(func(id):return g.allied(seat,id)):return _bad("ai_campaign_allied")
		if not s is Dictionary or not _keys(s,["flag","guard","reported"]) or not _int(s.flag,-1,g.outposts.size()-1) or not _int(s.guard,-1,g.next_id-1) or s.guard==0 or not s.reported is bool:return _bad("ai_supply")
		if s.guard>0 and not _owned_units(g,seat,[s.guard]):return _bad("ai_guard_owner")
	if not d.budget is Dictionary or not d.budget.keys().all(func(k):return _int(k,0,g.players.size()-1) and _trip(d.budget[k])):return _bad("ai_budget")
	if not d.observed_orders is Array or d.observed_orders.size()>512:return _bad("ai_orders")
	for field:String in ["campaign_orders","civic_orders","siege_proofs","military_receipts","market_receipts","civic_receipts"]:
		if not d[field] is Array or d[field].size()>MAX_ROWS:return _bad("ai_receipt_size")
	for field:String in ["observed_orders","campaign_orders","civic_orders"]:
		var previous:=0
		for row:Variant in d[field]:
			if not _row_time(g,row,previous) or row.size()!=(4 if field=="observed_orders" else 5) or not _action(row[2]) or not _int(row[3],-1,MAX_ID):return _bad("ai_order_row")
			if field=="campaign_orders" and not _int(row[4],-1,g.next_id-1):return _bad("ai_campaign_actor")
			if field=="civic_orders" and not _trip(row[4]):return _bad("ai_civic_bank")
			if row[1]==d.human:return _bad("ai_human_order")
			previous=row[0]
	for field:String in ["siege_proofs","military_receipts","market_receipts","civic_receipts"]:
		var previous:=0
		for row:Variant in d[field]:
			if not _record_time(g,row,previous) or row.seat==d.human:return _bad("ai_receipt_time")
			if field=="siege_proofs":
				if not _keys(row,["tick","seat","target","actor","age","flag","guard","guard_dist","secure","army","spear","bow","visible_keep"]) or not _int(row.target,0,g.players.size()-1) or not _owned_units(g,row.seat,[row.actor,row.guard]) or not _int(row.age,1,3) or not _int(row.flag,0,g.outposts.size()-1) or not _int(row.guard_dist,0,g.map.radius*2) or not _int(row.army,1,MAX_ID) or not [row.secure,row.spear,row.bow,row.visible_keep].all(func(v):return v is bool):return _bad("ai_siege_receipt")
			else:
				var required:Array=["tick","seat","kind","before","after"]
				if field=="civic_receipts":required.append_array(["target","cost"])
				else:required.append("site")
				if field=="military_receipts":required.append("proof")
				if not _keys(row,required,["quote"] if field=="market_receipts" else []) or not _action(row.kind) or not _trip(row.before) or not _trip(row.after):return _bad("ai_paid_receipt")
				if field=="civic_receipts":
					if not _int(row.target,-1,MAX_ID) or not _trip(row.cost):return _bad("ai_civic_receipt")
				elif not _int(row.site,0,g.sites.size()-1):return _bad("ai_receipt_site")
				if field=="military_receipts":
					if not row.proof is Dictionary or not row.proof.keys().all(func(k):return k in ["visible_siege","visible_bow","age","ordinary_field","flag","guard","escort"] and _int(row.proof[k],-1,MAX_ID)):return _bad("ai_military_proof")
				if row.has("quote"):
					var q:Variant=row.quote
					if not q is Dictionary or not _keys(q,["from","to","paid","amount","ready"]) or not _int(q.from,0,2) or not _int(q.to,0,2) or q.from==q.to or not _int(q.paid,0,100) or not _int(q.amount,0,100) or not _int(q.ready,0,g.ticks+80):return _bad("ai_market_quote")
			previous=row.tick
	if kind.ends_with("easy"):
		if not _int(d.easy_round,0,g.ticks+1) or not d.easy_receipts is Array or d.easy_receipts.size()>MAX_ROWS:return _bad("ai_easy_fields")
		var previous:=0
		for row:Variant in d.easy_receipts:
			if not _record_time(g,row,previous) or not _keys(row,["tick","seat","age","home_reserve","escort","flag"]) or row.seat==d.human or not _int(row.age,1,3) or not _owned_units(g,row.seat,row.home_reserve) or not _int(row.escort,1,MAX_ID) or not _int(row.flag,0,g.outposts.size()-1):return _bad("ai_easy_receipts")
			previous=row.tick
	if kind=="charter_easy" and not _charter(g,d.charter,d.human):return false
	return true
func _charter(g,d:Variant,human:int)->bool:
	if not d is Dictionary or not _keys(d,["receipts","completed","seen","reasons"]) or not d.receipts is Array or not d.completed is Array or d.receipts.size()>MAX_ROWS or d.completed.size()>g.players.size() or not d.seen is Dictionary or not d.reasons is Dictionary:return _bad("ai_charter_schema")
	if not d.seen.keys().all(func(k):return _int(k,0,g.players.size()-1) and k!=human and d.seen[k] in ["economy","military"]):return _bad("ai_charter_seen")
	for seat:Variant in d.reasons:
		if not _int(seat,0,g.players.size()-1) or seat==human or not d.reasons[seat] is Dictionary:return _bad("ai_charter_reasons")
		for why:Variant in d.reasons[seat]:
			if not _action(why) or not _int(d.reasons[seat][why],1,g.ticks+1):return _bad("ai_charter_reason_count")
	var previous:=0
	for row:Variant in d.receipts:
		if not _record_time(g,row,previous) or row.seat==human or not _keys(row,["tick","seat","kind","site","before","after","age","field","crop"],["choice_intent","paid_troops","food"]) or row.kind not in ["market","economy","military"] or not _int(row.site,0,g.sites.size()-1) or not _trip(row.before) or not _trip(row.after) or not _int(row.age,1,3) or not _int(row.field,0,MAX_ID) or not _int(row.crop,0,C.MAX_TICKS*10):return _bad("ai_charter_receipt")
		if row.kind=="market":
			if not row.has("choice_intent") or row.choice_intent not in ["economy","military"]:return _bad("ai_charter_intent")
		elif not row.has("paid_troops") or not row.has("food") or not _int(row.paid_troops,0,MAX_ID) or not _int(row.food,0,C.MAX_TICKS*10):return _bad("ai_charter_effect")
		previous=row.tick
	previous=0
	for row:Variant in d.completed:
		if not _record_time(g,row,previous) or row.seat==human or not _keys(row,["seat","tick","choice","crop","troops"]) or row.choice not in ["economy","military"] or not _int(row.crop,0,C.MAX_TICKS*10) or not _int(row.troops,0,MAX_ID):return _bad("ai_charter_completion")
		previous=row.tick
	return true
