extends "res://frontier_compact_v7_sequential_siege_typed_path_session_checkpoint.gd"
## Independent exact satellite model/controller session. Original V8/legacy
## schema, codecs, controller, slots, and map Gate are unchanged.
const SatelliteCodec=preload("res://frontier_v9_pocket_match_checkpoint.gd")
const SatelliteAI=preload("res://frontier_v9_pocket_flag_sight_ai.gd")
const SatelliteSessionFormat="valley-crown-session-openlands-pockets-flag-sight-v1"
const SatelliteKind="openlands_pocket_flag_sight_sequential_v1"
const SatelliteAIHash="9d427d305be984408abb05c63f55d4774fcb69b58f4f31a46023d123b01bfdef"
const SatelliteModelCodecHash="a342980226c93692c6ecde8935c0191b51bb37d295e5619fd7c9b334c42b7753"
const SatelliteParentSessionHash="ab2079dac396f5856738d4580ef7864288db9f70d02c97d228860c09aff91fd0"
const SatelliteBuild=SequentialBuild+"-openlands-pocket-flag-sight-v1-"+SatelliteModelCodecHash+"-"+SatelliteAIHash+"-"+SatelliteParentSessionHash
const SAT_SESSION_FIELDS=["satellite_expeditions","satellite_next_probe","satellite_active_proofs","satellite_receipts"]

func _init():
	codec=SatelliteCodec.new()

func _kind(bot)->String:
	return SatelliteKind if bot is SatelliteAI and bot.get_script()==SatelliteAI else ""

func _profile(g,kind:String)->bool:
	return kind==SatelliteKind and codec._typed_scope(g)

# The runtime satellite_orders tape is observational only, except the
# authoritative callback directly releases expedition/updates next probe.
# Keep at most three genuine source orders per outstanding reservation:
# its depart, latest gather (only if node retained), latest current action.
# Historical survey/depart/return/stop orders do not affect decisions.
func _active_proofs(bot)->Array:
	var picks:Dictionary={}
	for seat:int in bot.satellite_expeditions:
		var row:Dictionary=bot.satellite_expeditions[seat]
		var depart:=-1;var latest:=-1;var gather:=-1
		for i:int in range(bot.satellite_orders.size()-1,-1,-1):
			var event:Dictionary=bot.satellite_orders[i]
			if event.seat!=seat or event.worker!=row.worker or event.flag!=row.flag or event.tick<row.started:continue
			if event.kind in ["depart","survey","gather"] and latest<0:latest=i
			if event.kind=="gather" and gather<0:gather=i
			if event.kind=="depart" and event.tick==row.started:depart=i;break
		for i:int in [depart,latest,gather if row.node>=0 else -1]:
			if i>=0:picks[i]=true
	var ids:Array=picks.keys();ids.sort()
	var result:Array=[]
	for i:int in ids:result.append(bot.satellite_orders[i])
	return result

func _snapshot(bot,kind:String)->Dictionary:
	var d:Dictionary=super._snapshot(bot,SequentialKind)
	d["satellite_expeditions"]=bot.satellite_expeditions
	d["satellite_next_probe"]=bot.satellite_next_probe
	d["satellite_active_proofs"]=_active_proofs(bot)
	d["satellite_receipts"]=bot.satellite_receipts
	return d

func _validate(g,bot,d:Dictionary,kind:String)->bool:
	if kind!=SatelliteKind:return _bad("sat_session_kind")
	var parent:Dictionary=d.duplicate()
	for field:String in SAT_SESSION_FIELDS:
		if not parent.has(field):return _bad("sat_session_fields")
		parent.erase(field)
	if not super._validate(g,bot,parent,SequentialKind):return false
	if not d.satellite_next_probe is Dictionary or d.satellite_next_probe.size()>g.players.size() or not d.satellite_expeditions is Dictionary or d.satellite_expeditions.size()>g.players.size() or not d.satellite_active_proofs is Array or d.satellite_active_proofs.size()>3*g.players.size() or not d.satellite_receipts is Array:return _bad("sat_session_bounds")
	for seat:Variant in d.satellite_next_probe:
		if not _int(seat,0,g.players.size()-1) or seat==d.human or not _int(d.satellite_next_probe[seat],SatelliteAI.PROBE_INTERVAL,g.ticks+SatelliteAI.PROBE_INTERVAL):return _bad("sat_probe_schema")
	return _validate_expeditions(g,d) and _validate_satellite_receipts(g,d)

func _active_order(g,d:Dictionary,row:Variant,previous:int)->bool:
	if not _record_time(g,row,previous) or not row.has("kind") or row.kind not in ["depart","survey","gather"]:return _bad("sat_proof_time")
	var fields:Array=["tick","seat","kind","worker","flag","bank","from","goal","visible"]
	if row.kind=="depart":fields.append("need")
	if row.kind=="gather":fields.append_array(["node","left","need"])
	if not _keys(row,fields) or row.seat==d.human or not _ref(g,row.worker,row.seat,"worker") or not _int(row.flag,1,g.outposts.size()-1) or not _trip(row.bank) or not codec._point(g,row.from) or not codec._point(g,row.goal) or not row.visible is bool or not row.visible:return _bad("sat_proof_schema")
	if row.kind in ["depart","gather"]:
		if not _trip(row.need) or not range(3).all(func(k):return row.need[k]>=SatelliteAI.FIELD_NEED_FLOOR[k]) or range(3).all(func(k):return row.bank[k]>=row.need[k]):return _bad("sat_proof_need")
	if row.kind=="depart" and row.goal!=g.outposts[row.flag].pos:return _bad("sat_proof_depart")
	if row.kind=="survey" and (g.map.distance(row.goal-row.from)!=1 or g.map.distance(row.goal-g.outposts[row.flag].pos)>SatelliteAI.SURVEY_LIMIT):return _bad("sat_proof_survey")
	if row.kind=="gather":
		if not row.node is int or not g.satellite_fields.has(row.node):return _bad("sat_proof_node")
		var f:Dictionary=g.satellite_fields[row.node]
		if f.proposed_outer_flag!=row.flag or not _int(row.left,1,f.amount) or row.left<g.stock[row.node].left or (f.amount-row.left)%g.GRAND_BUNDLE!=0 or row.bank[f.kind]>=row.need[f.kind] or not row.goal in g.satellite_contacts(row.node):return _bad("sat_proof_gather")
	# Reciprocal to actual ordinary rolling trace wherever it still survives.
	# Equal-to-first tick may have been partly evicted in the ring.
	var trace:Array=[row.tick,row.seat,"satellite_"+row.kind,row.node if row.kind=="gather" else row.flag]
	if not (d.observed_orders.size()==512 and row.tick<=d.observed_orders[0][0]) and not trace in d.observed_orders:return _bad("sat_proof_trace")
	return true

func _validate_expeditions(g,d:Dictionary)->bool:
	var proof_by_seat:Dictionary={}
	var previous:=0
	for event:Variant in d.satellite_active_proofs:
		if not _active_order(g,d,event,previous):return false
		if not d.satellite_expeditions.has(event.seat):return _bad("sat_proof_orphan")
		var list:Array=proof_by_seat.get(event.seat,[])
		if not list.is_empty() and event.tick<=list[-1].tick:return _bad("sat_proof_sequence")
		list.append(event);proof_by_seat[event.seat]=list;previous=event.tick
	for seat:Variant in d.satellite_expeditions:
		var row:Variant=d.satellite_expeditions[seat]
		if not _int(seat,0,g.players.size()-1) or seat==d.human or not row is Dictionary or not _keys(row,["worker","flag","phase","goal","node","started"]) or not _ref(g,row.worker,seat,"worker") or not _int(row.flag,1,g.outposts.size()-1) or row.phase not in ["approach","survey","gather"] or not codec._point(g,row.goal) or not _int(row.started,0,g.ticks) or not d.satellite_next_probe.has(seat) or d.satellite_next_probe[seat]!=row.started+SatelliteAI.PROBE_INTERVAL or not proof_by_seat.has(seat):return _bad("sat_expedition_schema")
		if not _int(row.node,-1,g.stock.size()-1) or (row.node>=0 and (not g.satellite_fields.has(row.node) or g.satellite_fields[row.node].proposed_outer_flag!=row.flag)):return _bad("sat_expedition_node")
		var orders:Array=proof_by_seat[seat]
		if orders.is_empty() or orders.size()>3 or orders[0].kind!="depart" or orders[0].tick!=row.started:return _bad("sat_expedition_depart_proof")
		var gathers:Array=[]
		for i:int in orders.size():
			var event:Dictionary=orders[i]
			if event.worker!=row.worker or event.flag!=row.flag or (i>0 and event.kind=="depart"):return _bad("sat_expedition_owner_proof")
			if event.kind=="gather":gathers.append(event)
		var last:Dictionary=orders[-1]
		var expected:String="depart" if row.phase=="approach" else row.phase
		if last.kind!=expected or last.goal!=row.goal:return _bad("sat_expedition_phase_proof")
		if row.phase=="approach" and (row.node!=-1 or orders.size()!=1):return _bad("sat_expedition_approach")
		if row.node<0 and not gathers.is_empty():return _bad("sat_expedition_extra_gather")
		if row.node>=0 and (gathers.size()!=1 or gathers[0].node!=row.node):return _bad("sat_expedition_gather_proof")
		if row.phase=="gather" and row.node<0:return _bad("sat_expedition_missing_node")
		if row.phase=="survey" and g.map.distance(row.goal-g.outposts[row.flag].pos)>SatelliteAI.SURVEY_LIMIT:return _bad("sat_expedition_survey")
		# Dead actors/defeated seats preserve their real inert reservation.
		# A later ordinary priority purchase can preempt a worker without
		# calling _satellite_tick; next actual policy boundary cancels it.
		# Neither legitimately stale case rewrites a live actor or grants
		# an order. Historic proof and ownership above remain mandatory.
		var a:Dictionary=g.people[row.worker]
		if a.hp<=0. or g.players[seat].hp<=0.:continue
		if a.mode=="gather" and row.phase=="gather" and a.job==row.node:
			if a.cargo>0:
				if a.get("satellite_origin",-1)!=row.node or a.material!=g.stock[row.node].kind or a.phase!="deliver":return _bad("sat_expedition_loaded_origin")
			elif a.phase!="seek" or not a.goal in g.satellite_contacts(row.node):return _bad("sat_expedition_live_contact")
		# Matching approach/survey movement must be ordinary empty worker;
		# loaded satellite cargo is never allowed to move independently.
		elif a.mode=="move" and a.goal==row.goal:
			if a.cargo!=0:return _bad("sat_expedition_moving_cargo")
	return true

func _validate_satellite_receipts(g,d:Dictionary)->bool:
	# Runtime connects at model creation, observing ALL deliveries including
	# human; paid economic tapes are independently retained by parent.
	# Finite fields cannot reload, so receipts have a strict map-dependent
	# ceiling and exact per-field conservation with live/dead carried cargo.
	var cap:=0;var consumed:Dictionary={};var partial:Dictionary={}
	for node:int in g.satellite_fields:
		var amount:int=g.satellite_fields[node].amount
		cap+=ceili(float(amount)/g.GRAND_BUNDLE)
		consumed[node]=0
	if d.satellite_receipts.size()>cap:return _bad("sat_receipt_size")
	var deposited:Array=[]
	for seat:int in g.players.size():deposited.append([0,0,0])
	var previous:=0;var seen:Dictionary={}
	for event:Variant in d.satellite_receipts:
		if not _record_time(g,event,previous) or not _keys(event,["tick","seat","worker","node","kind","amount","at"]) or not _ref(g,event.worker,event.seat,"worker") or not event.node is int or not g.satellite_fields.has(event.node) or not _int(event.tick,1,g.ticks):return _bad("sat_receipt_schema")
		var field:Dictionary=g.satellite_fields[event.node];var pile:Dictionary=g.stock[event.node]
		if not _int(event.kind,0,2) or event.kind!=field.kind or not _int(event.amount,1,g.GRAND_BUNDLE) or event.at not in [g.players[event.seat].entry,g.outposts[field.proposed_outer_flag].pos]:return _bad("sat_receipt_material")
		var key:=str([event.tick,event.worker])
		if seen.has(key):return _bad("sat_receipt_duplicate")
		seen[key]=true
		if event.amount!=g.GRAND_BUNDLE:
			if pile.left!=0 or event.amount!=field.amount%g.GRAND_BUNDLE or partial.has(event.node):return _bad("sat_receipt_partial")
			partial[event.node]=true
		consumed[event.node]+=event.amount
		deposited[event.seat][event.kind]+=event.amount
		previous=event.tick
	for a:Dictionary in g.people.values():
		if not a.has("satellite_origin"):continue
		var origin:int=a.satellite_origin
		if a.cargo!=g.GRAND_BUNDLE:
			if partial.has(origin):return _bad("sat_receipt_partial_cargo_duplicate")
			partial[origin]=true
		consumed[origin]+=a.cargo
	for node:int in consumed:
		if consumed[node]!=g.satellite_fields[node].amount-g.stock[node].left:return _bad("sat_receipt_conservation")
	for seat:int in g.players.size():
		if not range(3).all(func(k):return deposited[seat][k]<=g.players[seat].deposited[k]):return _bad("sat_receipt_seat_deposit")
	# A callback matching an active reservation would have erased it. A
	# later expedition can legitimately use the same worker/node at a new
	# started tick, including after a previous receipt.
	for event:Dictionary in d.satellite_receipts:
		if not d.satellite_expeditions.has(event.seat):continue
		var row:Dictionary=d.satellite_expeditions[event.seat]
		if row.worker==event.worker and row.node==event.node and event.tick>=row.started:return _bad("sat_receipt_active_callback")
	return true

func _save_session(g,bot,seed:int,tx)->Dictionary:
	if tx!=null or _kind(bot)!=SatelliteKind or bot._sequential_scope!=-1 or bot._unified_economy_active or bot._unified_ordinary_resume or bot._doctrine_economy_active or bot._doctrine_ordinary_resume or not is_same(g,bot.match_state) or not _profile(g,SatelliteKind) or bot.human_seat!=g.home_food_handoff_seat:return _fail("sat_session_controller_scope")
	error=""
	if not _source_path_types(g):return _fail("sat_session_source_path_types")
	var m:Dictionary=codec._save_model(g,null)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(_snapshot(bot,SatelliteKind))
	if not codec.error.is_empty():return _fail("sat_session_ai_"+codec.error)
	var body:=JSON.stringify({"kind":SatelliteKind,"seed":str(seed),"model":m.text,"ai":JSON.stringify(a)})
	var text:=JSON.stringify({"format":SatelliteSessionFormat,"build":SatelliteBuild,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("sat_session_size")
	var restored:Dictionary=_restore_session(text,tx)
	if not restored.ok:return _fail("sat_session_roundtrip_"+restored.error)
	if restored.seed!=seed or restored.kind!=SatelliteKind or not codec._source_compare(restored.model,g,false).ok:return _fail("sat_session_live_source")
	codec.error="";codec.nodes=0
	var source_again:Variant=codec._pack(_snapshot(bot,SatelliteKind))
	if not codec.error.is_empty() or JSON.stringify(source_again)!=JSON.stringify(a):return _fail("sat_session_live_ai")
	return {"ok":true,"text":text}
func _restore_session(text:String,tx)->Dictionary:
	if tx!=null:return _fail("sat_session_witness_session")
	error=""
	if not codec._json_safe(text,4):return _fail("sat_session_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("sat_session_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]) or env.format!=SatelliteSessionFormat or env.build!=SatelliteBuild or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("sat_session_envelope")
	if not codec._json_safe(env.body,4) or parser.parse(env.body)!=OK:return _fail("sat_session_body")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or body.kind!=SatelliteKind or not body.model is String or not body.ai is String or not codec._integer(body.seed) or JSON.stringify(body)!=env.body:return _fail("sat_session_body_schema")
	var m:Dictionary=codec.restore_model(body.model)
	if not m.ok or not _profile(m.get("model"),SatelliteKind):return _fail("sat_session_model")
	var g=m.model
	if not codec._json_safe(body.ai,C.MAX_DEPTH*3) or parser.parse(body.ai)!=OK or JSON.stringify(parser.data)!=body.ai:return _fail("sat_session_ai_parse")
	codec.error="";codec.nodes=0
	var d:Variant=codec._unpack(parser.data)
	if not codec.error.is_empty() or not d is Dictionary or not d.has("human") or not _int(d.human,-1,g.players.size()-1) or d.human!=g.home_food_handoff_seat:return _fail("sat_session_ai_human")
	var seed:=int(body.seed)
	var bot=SatelliteAI.new(g,d.human,seed)
	if not _validate(g,bot,d,SatelliteKind):return _fail(error)
	if not _restore_path_types(g,d.model_typed_paths):return _fail("sat_session_path_reconstruction")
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
	codec.error="";codec.nodes=0
	var again:Variant=codec._pack(_snapshot(bot,SatelliteKind))
	if not codec.error.is_empty() or JSON.stringify(again)!=body.ai:return _fail("sat_session_reencode")
	return {"ok":true,"model":g,"bot":bot,"kind":SatelliteKind,"seed":seed}
