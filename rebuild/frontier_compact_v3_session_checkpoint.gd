extends "res://frontier_compact_v2_session_checkpoint.gd"
## Explicit, distinct compact sustainable timber controller envelope.
## Reuses the exact v2 model codec only (model is unchanged). Never
## reads or writes any v2 view/save slot; no UI or storage route yet.
const Witness=preload("res://frontier_compact_v3_save_witness.gd")
const FastCodec=preload("res://frontier_compact_v3_match_witness.gd")
func _init():codec=FastCodec.new()
const RecoveryAI=preload("res://frontier_realm_compact_recovery_ai.gd")
const NewFormat="valley-crown-session-city-compact-sustainable-timber-v3"
const NewAIHash="6ad9dce3dc0cfb731552981a2bd66c813988209b68b4d45c046ee849a50e5682"
const NewBuild="city-compact-sustainable-timber-v3-strict-receipt-index-r119-"+Valley.SESSION_BUILD+"-"+NewAIHash
const NewKind="compact_sustainable_timber"
func _kind(bot)->String:return NewKind if bot!=null and bot.get_script()==RecoveryAI else ""
func _profile(g,kind:String)->bool:return kind==NewKind and Valley.valid_model(g)
func _snapshot(bot,kind:String)->Dictionary:
	var d:Dictionary=super._snapshot(bot,"normal")
	d["recovery_orders"]=bot.recovery_orders
	d["recovery_paid"]=bot.recovery_paid
	return d
func _validate(g,bot,d:Dictionary,kind:String)->bool:
	if kind!=NewKind or not d.has("recovery_orders") or not d.has("recovery_paid"):return _bad("v3_controller_schema")
	var old:Dictionary=d.duplicate()
	old.erase("recovery_orders");old.erase("recovery_paid")
	if not super._validate(g,bot,old,"normal"):return false
	if not d.recovery_orders is Array or not d.recovery_paid is Array or d.recovery_orders.size()>MAX_ROWS or d.recovery_paid.size()>MAX_ROWS:return _bad("v3_receipt_size")
	# Linear indexes; one reciprocal durable event per actual accepted order
	# and fee. Duplicate work/resume, extra civic trace or forged fee fail.
	var orders:Dictionary={}
	var order_civic:Dictionary={}
	var civic:Dictionary={}
	var civic_paid:Dictionary={}
	var paid:Dictionary={}
	var paid_civic:Dictionary={}
	for row:Array in d.civic_orders:
		if not row[2].begins_with("compact_woodlot_"):continue
		var k:=JSON.stringify([row[0],row[1],row[2],row[3]])
		if civic.has(k):return _bad("v3_duplicate_civic_order")
		civic[k]=true
	for row:Dictionary in d.civic_receipts:
		if not row.kind.begins_with("compact_woodlot_"):continue
		var k:=JSON.stringify([row.tick,row.seat,row.kind,row.target,row.cost,row.before,row.after])
		if civic_paid.has(k):return _bad("v3_duplicate_civic_fee")
		civic_paid[k]=true
	var prev:=0
	for row:Variant in d.recovery_orders:
		if not _record_time(g,row,prev) or not _keys(row,["tick","seat","kind","site","worker"]) or row.seat==d.human or row.kind not in ["compact_woodlot_plant","compact_woodlot_resume","compact_woodlot_work","compact_woodlot_reseed"]:return _bad("v3_order")
		if not _int(row.site,0,g.sites.size()-1) or not _int(row.worker,1,g.next_id-1) or not g.people.has(row.worker):return _bad("v3_references")
		var site:Dictionary=g.sites[row.site];var actor:Dictionary=g.people[row.worker]
		if site.kind!="woodlot" or site.owner!=row.seat or actor.seat!=row.seat or actor.kind!="worker":return _bad("v3_owner")
		var full:=JSON.stringify([row.tick,row.seat,row.kind,row.site,row.worker])
		var common:=JSON.stringify([row.tick,row.seat,row.kind,row.site])
		if orders.has(full) or order_civic.has(common) or not civic.has(common):return _bad("v3_order_civic_link")
		orders[full]=row.kind;order_civic[common]=true
		prev=row.tick
	if order_civic.size()!=civic.size():return _bad("v3_unlinked_civic_order")
	prev=0
	for row:Variant in d.recovery_paid:
		if not _record_time(g,row,prev) or not _keys(row,["tick","seat","kind","site","worker","before","after","cost","goal","supply","empty_worker","visible_home"]) or row.seat==d.human or row.kind not in ["compact_woodlot_plant","compact_woodlot_reseed"]:return _bad("v3_fee")
		var fee:Array=g.WOODLOT_SPEC.cost if row.kind=="compact_woodlot_plant" else g.WOODLOT_REPLANT_COST
		if not _trip(row.before) or not _trip(row.after) or not _trip(row.cost) or row.cost!=fee or not _trip(row.goal) or row.goal not in [[45,45,0],[35,63,0]] or not range(3).all(func(k):return row.before[k]-row.after[k]==fee[k]):return _bad("v3_exact_fee")
		if not row.supply is Dictionary or not _keys(row.supply,["finite","managed","cargo","unknown"]) or not _int(row.supply.finite,0,0) or not _int(row.supply.managed,0,0) or not _int(row.supply.cargo,0,0) or not row.supply.unknown is bool or row.supply.unknown or not row.empty_worker is bool or not row.empty_worker or not row.visible_home is bool or not row.visible_home:return _bad("v3_exhaustion_scope")
		var full:=JSON.stringify([row.tick,row.seat,row.kind,row.site,row.worker])
		var common:=JSON.stringify([row.tick,row.seat,row.kind,row.site,row.cost,row.before,row.after])
		if not orders.has(full) or paid.has(full) or not civic_paid.has(common) or paid_civic.has(common):return _bad("v3_paid_civic_link")
		paid[full]=true;paid_civic[common]=true
		prev=row.tick
	if paid_civic.size()!=civic_paid.size():return _bad("v3_unlinked_civic_fee")
	for full:String in orders:
		if (orders[full] in ["compact_woodlot_plant","compact_woodlot_reseed"])!=paid.has(full):return _bad("v3_order_paid_link")
	return true
func _save_session(g,bot,seed:int,tx)->Dictionary:
	if (tx!=null and (not tx is Witness or tx.get_script()!=Witness or not tx.valid_live(tx.view) or not is_same(g,tx.live) or not is_same(bot,tx.bot) or not tx.session_text.is_empty())) or _kind(bot)!=NewKind or not is_same(g,bot.match_state) or not _profile(g,NewKind) or bot.human_seat!=g.home_food_handoff_seat:return _fail("v3_controller_scope")
	error=""
	var m:Dictionary=codec._save_model(g,tx)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(_snapshot(bot,NewKind))
	if not codec.error.is_empty():return _fail("v3_ai_"+codec.error)
	var body:=JSON.stringify({"kind":NewKind,"seed":str(seed),"model":m.text,"ai":JSON.stringify(a)})
	var text:=JSON.stringify({"format":NewFormat,"build":NewBuild,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("v3_size")
	if tx!=null:tx.session_text=text
	var restored:Dictionary=_restore_session(text,tx)
	if not restored.ok:return _fail("v3_roundtrip_"+restored.error)
	return {"ok":true,"text":text}
func _restore_session(text:String,tx)->Dictionary:
	if tx!=null and (not tx is Witness or tx.get_script()!=Witness or not tx.valid_live(tx.view) or text!=tx.session_text):return _fail("v3_witness_session")
	error=""
	if not codec._json_safe(text,4):return _fail("v3_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("v3_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]) or env.format!=NewFormat or env.build!=NewBuild or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("v3_envelope")
	if not codec._json_safe(env.body,4) or parser.parse(env.body)!=OK:return _fail("v3_body")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or body.kind!=NewKind or not body.model is String or not body.ai is String or not codec._integer(body.seed) or JSON.stringify(body)!=env.body:return _fail("v3_body_schema")
	var m:Dictionary=codec.restore_model(body.model) if tx==null else codec._reuse_saved_model(body.model,tx)
	if not m.ok or not _profile(m.get("model"),NewKind):return _fail("v3_model")
	var g=m.model
	if not codec._json_safe(body.ai,C.MAX_DEPTH*3) or parser.parse(body.ai)!=OK or JSON.stringify(parser.data)!=body.ai:return _fail("v3_ai_parse")
	codec.error="";codec.nodes=0
	var d:Variant=codec._unpack(parser.data)
	if not codec.error.is_empty() or not d is Dictionary or not d.has("human") or not _int(d.human,-1,g.players.size()-1) or d.human!=g.home_food_handoff_seat:return _fail("v3_ai_human")
	var seed:=int(body.seed)
	var bot=RecoveryAI.new(g,d.human,seed)
	if not _validate(g,bot,d,NewKind):return _fail(error)
	bot.next_tick=d.next_tick;bot.plans=d.plans;bot.campaigns=d.campaigns;bot.supply=d.supply
	bot.budget=d.budget;bot.committed=d.committed;bot.observed_orders=d.observed_orders;bot.campaign_orders=d.campaign_orders
	bot.civic_orders=d.civic_orders;bot.siege_proofs=d.siege_proofs;bot.military_receipts=d.military_receipts
	bot.market_receipts=d.market_receipts;bot.civic_receipts=d.civic_receipts
	bot.recovery_orders=d.recovery_orders;bot.recovery_paid=d.recovery_paid
	codec.error="";codec.nodes=0
	var again:Variant=codec._pack(_snapshot(bot,NewKind))
	if not codec.error.is_empty() or JSON.stringify(again)!=body.ai:return _fail("v3_reencode")
	if tx!=null:
		if not tx.valid_live(tx.view) or not is_same(tx.bot.match_state,tx.live) or _kind(tx.bot)!=NewKind:return _fail("v3_witness_live_controller")
		codec.error="";codec.nodes=0
		if JSON.stringify(codec._pack(_snapshot(tx.bot,NewKind)))!=body.ai or not codec.error.is_empty():return _fail("v3_witness_live_ai")
		var recheck:Dictionary=codec._reuse_saved_model(body.model,tx)
		if not recheck.ok:return _fail("v3_witness_post_controller_"+recheck.error)
	return {"ok":true,"model":g,"bot":bot,"kind":NewKind,"seed":seed}
