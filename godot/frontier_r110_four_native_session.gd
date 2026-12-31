extends "res://frontier_v19_civic_crossroads_timber_secure_composition_session.gd"
## R110 exact R105 model and AI session, active match; model codec is
## actual R109-qualified R106. No fog/view/local storage or menu changes.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const ModelCodec=preload("res://frontier_r106_four_model_checkpoint.gd")
const Tactical=preload("res://frontier_r66_tactical_regroup.gd")
const Growth=preload("res://frontier_r76_competitive_growth.gd")
const EXACT_FORMAT="valley-crown-four-r110-native-session-v1"
const EXACT_KIND="r51_four_timber_native_session_r110_v1"
const EXACT_BUILD="02540acb3072b1ca5fa4bc6743f5116357c18bd7a59dbacf10453d6a32efd0f3"
const EXTRA_FIELDS=["tactical_plans","tactical_cooldown","tactical_receipts","reform_visited","growth_due","growth_plot_cursor","growth_receipts","affordable_reinforcement_receipts","home_recall_receipts","secure_composition_receipts"]
func _init():
	codec=ModelCodec.new()
func _kind(bot)->String:
	return EXACT_KIND if bot!=null and bot.get_script()==Scope.AI else ""
func _profile(g,kind:String)->bool:
	return kind==EXACT_KIND and codec._typed_scope(g)
func _stable(g,bot)->bool:
	return Scope.controller(g,bot) and bot.tactical_reform!=null and bot.tactical_reform.get_script()==Tactical and is_same(bot.tactical_reform.state,g) and bot.competitive_growth!=null and bot.competitive_growth.get_script()==Growth
func _snapshot(bot,kind:String)->Dictionary:
	var d:Dictionary=super._snapshot(bot,GuardedKind)
	d.merge({"tactical_plans":bot.tactical_reform.plans,"tactical_cooldown":bot.tactical_reform.cooldown,"tactical_receipts":bot.tactical_reform.receipts,"reform_visited":bot._reform_visited,"growth_due":bot.competitive_growth.due,"growth_plot_cursor":bot.competitive_growth.plot_cursor,"growth_receipts":bot.competitive_growth.receipts,"affordable_reinforcement_receipts":bot.affordable_reinforcement_receipts,"home_recall_receipts":bot.home_recall_receipts,"secure_composition_receipts":bot.secure_composition_receipts})
	return d
func _trace(g,rows:Variant,maximum:int)->bool:
	# Observational receipts do not drive decisions. Preserve those exact
	# bounded rows, with canonical typed parser bounding nested values.
	if not rows is Array or rows.size()>maximum:return false
	var previous:=0
	for row:Variant in rows:
		if not row is Dictionary or not _int(row.get("tick"),previous,g.ticks) or not _int(row.get("seat"),1,3):return false
		previous=row.tick
	return true
func _validate(g,bot,d:Dictionary,kind:String)->bool:
	if kind!=EXACT_KIND or not _stable(g,bot):return _bad("r110_controller_scope")
	var base:Dictionary=d.duplicate()
	for field:String in EXTRA_FIELDS:
		if not base.has(field):return _bad("r110_extra_missing")
		base.erase(field)
	if not super._validate(g,bot,base,GuardedKind):return false
	for field:String in ["tactical_plans","tactical_cooldown","reform_visited","growth_due","growth_plot_cursor"]:
		if not d[field] is Dictionary or d[field].size()>3 or not d[field].keys().all(func(s):return _int(s,1,3)):return _bad("r110_decision_seats")
	for seat:int in d.tactical_plans:
		var row:Variant=d.tactical_plans[seat]
		if not row is Dictionary or not _keys(row,["started","quiet_since","at","flag","slots"]) or not _int(row.started,0,g.ticks) or not _int(row.quiet_since,-1,g.ticks) or (row.quiet_since>=0 and row.quiet_since<row.started) or not codec._point(g,row.at) or not _int(row.flag,-1,g.outposts.size()-1) or not row.slots is Dictionary or row.slots.size()>g.people.size():return _bad("r110_tactical_plan")
		# Owner/safety and actual actor vitality may change before the next
		# normal plan update; do not invalidate or act on a stale intention.
		if row.at!=(g.players[seat].entry if row.flag==-1 else g.outposts[row.flag].pos):return _bad("r110_tactical_anchor")
		for id:Variant in row.slots:
			if not _int(id,1,g.next_id-1) or not g.people.has(id) or g.people[id].seat!=seat or g.people[id].kind=="worker" or not codec._point(g,row.slots[id]):return _bad("r110_tactical_slot")
	for seat:int in d.tactical_cooldown:
		if not _int(d.tactical_cooldown[seat],0,g.ticks+Tactical.RETRY_COOLDOWN):return _bad("r110_tactical_timer")
	for seat:int in d.reform_visited:
		if not d.reform_visited[seat] is bool or not d.reform_visited[seat]:return _bad("r110_tactical_visit")
	for seat:int in d.growth_due:
		if not _int(d.growth_due[seat],0,g.ticks+Growth.PLOT_COOLDOWN):return _bad("r110_growth_due")
	for seat:int in d.growth_plot_cursor:
		if not _int(d.growth_plot_cursor[seat],0,Growth.HOUSE_OFFSETS.size()-1):return _bad("r110_growth_cursor")
	if not _trace(g,d.tactical_receipts,256) or not _trace(g,d.growth_receipts,256) or not _trace(g,d.affordable_reinforcement_receipts,bot.FALLBACK_DIAGNOSTIC_LIMIT) or not _trace(g,d.home_recall_receipts,256) or not _trace(g,d.secure_composition_receipts,256):return _bad("r110_observation_schema")
	return true
func _assign_extra(bot,d:Dictionary):
	bot.tactical_reform.plans=d.tactical_plans;bot.tactical_reform.cooldown=d.tactical_cooldown;bot.tactical_reform.receipts=d.tactical_receipts;bot._reform_visited=d.reform_visited
	bot.competitive_growth.due=d.growth_due;bot.competitive_growth.plot_cursor=d.growth_plot_cursor;bot.competitive_growth.receipts=d.growth_receipts
	bot.affordable_reinforcement_receipts=d.affordable_reinforcement_receipts;bot.home_recall_receipts=d.home_recall_receipts;bot.secure_composition_receipts=d.secure_composition_receipts
func _save_session(g,bot,seed:int,tx)->Dictionary:
	if tx!=null or seed!=1 or not _stable(g,bot) or _kind(bot)!=EXACT_KIND or bot._sequential_scope!=-1 or bot._unified_economy_active or bot._unified_ordinary_resume or bot._doctrine_economy_active or bot._doctrine_ordinary_resume or not is_same(g,bot.match_state) or not _profile(g,EXACT_KIND) or bot.human_seat!=g.home_food_handoff_seat:return _fail("r110_session_controller_scope")
	error=""
	if not _source_path_types(g):return _fail("r110_session_source_path_types")
	var m:Dictionary=codec.save_model(g)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(_snapshot(bot,EXACT_KIND))
	if not codec.error.is_empty():return _fail("r110_session_ai_"+codec.error)
	var body:=JSON.stringify({"kind":EXACT_KIND,"seed":str(seed),"model":m.text,"ai":JSON.stringify(a)})
	var text:=JSON.stringify({"format":EXACT_FORMAT,"build":EXACT_BUILD,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("r110_session_size")
	var restored:Dictionary=_restore_session_checked(text,tx,g)
	if not restored.ok:return _fail("r110_session_roundtrip_"+restored.error)
	if restored.seed!=seed or restored.kind!=EXACT_KIND or not codec._source_compare(restored.model,g,false).ok or codec._extra(restored.model)!=codec._extra(g):return _fail("r110_session_live_source")
	codec.error="";codec.nodes=0
	var source_again:Variant=codec._pack(_snapshot(restored.bot,EXACT_KIND))
	if not codec.error.is_empty() or JSON.stringify(source_again)!=JSON.stringify(a):return _fail("r110_session_live_ai")
	return {"ok":true,"text":text,"model_and_ai_only":true,"view_storage_qualified":false}
func _restore_session(text:String,tx)->Dictionary:
	return _restore_session_checked(text,tx,null)
func _restore_session_checked(text:String,tx,live_source)->Dictionary:
	if tx!=null:return _fail("r110_session_witness_session")
	error=""
	if not codec._json_safe(text,4):return _fail("r110_session_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("r110_session_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]) or env.format!=EXACT_FORMAT or env.build!=EXACT_BUILD or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("r110_session_envelope")
	if not codec._json_safe(env.body,4) or parser.parse(env.body)!=OK:return _fail("r110_session_body")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or body.kind!=EXACT_KIND or not body.model is String or not body.ai is String or not codec._integer(body.seed) or JSON.stringify(body)!=env.body:return _fail("r110_session_body_schema")
	var m:Dictionary=codec.restore_model(body.model)
	if not m.ok or not _profile(m.get("model"),EXACT_KIND):return _fail("r110_session_model")
	var g=m.model
	if live_source!=null and (not codec._source_compare(g,live_source,false).ok or codec._extra(g)!=codec._extra(live_source)):return _fail("r110_session_model_source")
	if not codec._json_safe(body.ai,C.MAX_DEPTH*3) or parser.parse(body.ai)!=OK or JSON.stringify(parser.data)!=body.ai:return _fail("r110_session_ai_parse")
	codec.error="";codec.nodes=0
	var d:Variant=codec._unpack(parser.data)
	if not codec.error.is_empty() or not d is Dictionary or not d.has("human") or not _int(d.human,-1,g.players.size()-1) or d.human!=g.home_food_handoff_seat:return _fail("r110_session_ai_human")
	var seed:=int(body.seed)
	if seed!=1:return _fail("r110_session_exact_seed")
	var bot=Scope.AI.new(g,d.human,seed)
	if not _validate(g,bot,d,EXACT_KIND):return _fail(error)
	if not _restore_path_types(g,d.model_typed_paths):return _fail("r110_session_path_reconstruction")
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
	_assign_extra(bot,d)
	codec.error="";codec.nodes=0
	var again:Variant=codec._pack(_snapshot(bot,EXACT_KIND))
	if not codec.error.is_empty() or JSON.stringify(again)!=body.ai:return _fail("r110_session_reencode")
	return {"ok":true,"model":g,"bot":bot,"kind":EXACT_KIND,"seed":seed,"view_storage_qualified":false}
