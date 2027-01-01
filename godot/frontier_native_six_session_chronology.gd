extends "res://frontier_compact_v7_sequential_siege_typed_path_session_checkpoint.gd"
## Independent native R102 six-only satellite chronology; original V8/legacy
## schema, codecs, controller, slots, and map Gate are unchanged.
const SatelliteCodec=preload("res://frontier_v9_pocket_match_checkpoint.gd")
const SatelliteAI=preload("res://frontier_v9_pocket_flag_sight_ai.gd")
const SatelliteSessionFormat="valley-crown-session-openlands-pockets-flag-sight-v1"
const SatelliteKind="openlands_pocket_flag_sight_sequential_v1"
const SatelliteAIHash="9d427d305be984408abb05c63f55d4774fcb69b58f4f31a46023d123b01bfdef"
const SatelliteModelCodecHash="a342980226c93692c6ecde8935c0191b51bb37d295e5619fd7c9b334c42b7753"
const SatelliteParentSessionHash="ab2079dac396f5856738d4580ef7864288db9f70d02c97d228860c09aff91fd0"
const SatelliteBuild=SequentialBuild+"-openlands-pocket-flag-sight-v1-"+SatelliteModelCodecHash+"-"+SatelliteAIHash+"-"+SatelliteParentSessionHash
const SAT_SESSION_FIELDS=["satellite_expeditions","satellite_next_probe","satellite_active_proofs","satellite_receipts","renewal_active_proofs"]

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
		var depart:=-1;var latest:=-1;var gather:=-1;var first_gather:=-1
		var receipt:Dictionary=bot._renewal(seat)
		for i:int in range(bot.satellite_orders.size()-1,-1,-1):
			var event:Dictionary=bot.satellite_orders[i]
			if event.seat!=seat or event.worker!=row.worker or event.flag!=row.flag or event.tick<row.started:continue
			if event.kind in ["depart","survey","gather"] and latest<0:latest=i
			if event.kind=="gather" and gather<0:gather=i
			if not receipt.is_empty() and event.kind=="gather" and event.node==receipt.node and event.tick<=receipt.tick and first_gather<0:first_gather=i
			if event.kind=="depart" and event.tick==row.started:depart=i;break
		for i:int in [depart,latest,gather if row.node>=0 else -1,first_gather]:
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
	d["renewal_active_proofs"]=_renewal_proofs(bot)
	return d

func _validate(g,bot,d:Dictionary,kind:String)->bool:
	if kind!=SatelliteKind:return _bad("sat_session_kind")
	var parent:Dictionary=d.duplicate()
	for field:String in SAT_SESSION_FIELDS:
		if not parent.has(field):return _bad("sat_session_fields")
		parent.erase(field)
	if not super._validate(g,bot,parent,SequentialKind):return false
	if not d.satellite_next_probe is Dictionary or d.satellite_next_probe.size()>g.players.size() or not d.satellite_expeditions is Dictionary or d.satellite_expeditions.size()>g.players.size() or not d.satellite_active_proofs is Array or d.satellite_active_proofs.size()>4*g.players.size() or not d.satellite_receipts is Array:return _bad("sat_session_bounds")
	for seat:Variant in d.satellite_next_probe:
		if not _int(seat,0,g.players.size()-1) or seat==d.human or not _int(d.satellite_next_probe[seat],SatelliteAI.PROBE_INTERVAL,g.ticks+SatelliteAI.PROBE_INTERVAL):return _bad("sat_probe_schema")
	if not d.renewal_active_proofs is Array or d.renewal_active_proofs.size()>g.players.size():return _bad("renewal_bounds")
	return _validate_expeditions(g,d) and _validate_satellite_receipts(g,d) and _validate_renewals(g,d)

func _active_order(g,d:Dictionary,row:Variant,previous:int)->bool:
	if not _record_time(g,row,previous) or not row.has("kind") or row.kind not in ["depart","survey","gather"]:return _bad("sat_proof_time")
	var fields:Array=["tick","seat","kind","worker","flag","bank","from","goal","visible"]
	if row.kind=="depart":fields.append("need")
	if row.kind=="gather":fields.append_array(["node","left","need"])
	if not _keys(row,fields) or row.seat==d.human or not _ref(g,row.worker,row.seat,"worker") or not _int(row.flag,0,g.outposts.size()-1) or not _trip(row.bank) or not codec._point(g,row.from) or not codec._point(g,row.goal) or not row.visible is bool or not row.visible:return _bad("sat_proof_schema")
	if row.kind in ["depart","gather"]:
		if not _trip(row.need) or not range(3).all(func(k):return row.need[k]>=SatelliteAI.FIELD_NEED_FLOOR[k]) or range(3).all(func(k):return row.bank[k]>=row.need[k]):return _bad("sat_proof_need")
	if row.kind=="depart" and row.goal!=g.outposts[row.flag].pos:return _bad("sat_proof_depart")
	if row.kind=="survey":
		var delta:Vector2i=row.goal-row.from
		var steps:int=g.map.distance(delta)
		var valid_step:bool=steps==1 or (row.flag==0 and steps in [2,3] and g.map.HEX_DIRS.any(func(v):return delta==v*steps))
		if not valid_step or g.map.distance(row.goal-g.outposts[row.flag].pos)>SatelliteAI.SURVEY_LIMIT:return _bad("sat_proof_survey")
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
		if not _int(seat,0,g.players.size()-1) or seat==d.human or not row is Dictionary or not _keys(row,["worker","flag","phase","goal","node","started"]) or not _ref(g,row.worker,seat,"worker") or not _int(row.flag,0,g.outposts.size()-1) or row.phase not in ["approach","survey","gather"] or not codec._point(g,row.goal) or not _int(row.started,0,g.ticks) or not d.satellite_next_probe.has(seat)  or not proof_by_seat.has(seat):return _bad("sat_expedition_schema")
		if not _int(row.node,-1,g.stock.size()-1) or (row.node>=0 and (not g.satellite_fields.has(row.node) or g.satellite_fields[row.node].proposed_outer_flag!=row.flag)):return _bad("sat_expedition_node")
		var renew:Array=d.renewal_active_proofs.filter(func(e):return e is Dictionary and e.get("seat",-1)==seat)
		if renew.size()>1:return _bad("renewal_duplicate")
		if renew.is_empty() and d.satellite_next_probe[seat]!=row.started+SatelliteAI.PROBE_INTERVAL:return _bad("sat_expedition_probe")
		var orders:Array=proof_by_seat[seat]
		if orders.is_empty() or orders.size()>(3 if renew.is_empty() else 4) or orders[0].kind!="depart" or orders[0].tick!=row.started:return _bad("sat_expedition_depart_proof")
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
		if row.node>=0 and (gathers.is_empty() or gathers[-1].node!=row.node or (renew.is_empty() and gathers.size()!=1) or gathers.size()>2):return _bad("sat_expedition_gather_proof")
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
		if row.worker==event.worker and event.tick>=row.started and g.satellite_fields[event.node].proposed_outer_flag==row.flag:
			var matches:Array=d.renewal_active_proofs.filter(func(e):return e is Dictionary and e.get("seat",-1)==event.seat and e.get("tick",-1)==event.tick and e.get("first_node",-1)==event.node and e.get("worker",-1)==event.worker)
			if matches.size()!=1:return _bad("sat_receipt_active_callback")
	return true


func _renewal_proofs(bot)->Array:
	var result:Array=[]
	for event:Dictionary in bot.second_haul_events:
		var first:Dictionary=bot._renewal(event.seat)
		if not first.is_empty() and first.tick==event.tick and first.worker==event.worker and first.node==event.first_node:result.append(event)
	return result
func _validate_renewals(g,d:Dictionary)->bool:
	var previous:=0
	var seen:Dictionary={}
	for e:Variant in d.renewal_active_proofs:
		if not _record_time(g,e,previous) or not _keys(e,["tick","seat","flag","worker","guard","kind","first_node","first_amount","bank","need","guard_hp","guard_role","guard_pos","worker_at","first_stock_visible","first_stock_left","deadline"]):return _bad("renewal_schema")
		if seen.has(e.seat) or e.seat==d.human or not d.satellite_expeditions.has(e.seat):return _bad("renewal_seat")
		var row:Dictionary=d.satellite_expeditions[e.seat]
		if not _ref(g,e.worker,e.seat,"worker") or not _int(e.flag,0,g.outposts.size()-1) or e.worker!=row.worker or e.flag!=row.flag or e.tick<row.started or not _int(e.deadline,e.tick+SatelliteAI.PROBE_INTERVAL,e.tick+SatelliteAI.PROBE_INTERVAL) or d.satellite_next_probe[e.seat]!=e.deadline:return _bad("renewal_link")
		# At most the interval until the next actual ordinary AI boundary.
		if g.ticks>e.deadline+12:return _bad("renewal_stale_deadline")
		if not _int(e.first_node,0,g.stock.size()-1) or not g.satellite_fields.has(e.first_node) or g.satellite_fields[e.first_node].proposed_outer_flag!=e.flag or not _int(e.kind,0,2) or e.kind!=g.satellite_fields[e.first_node].kind or not _int(e.first_amount,1,g.GRAND_BUNDLE):return _bad("renewal_stock")
		var f:Dictionary=g.satellite_fields[e.first_node]
		if not e.first_stock_visible is bool or not _int(e.first_stock_left,-1,f.amount) or (not e.first_stock_visible and e.first_stock_left!=-1) or (e.first_stock_visible and (e.first_stock_left<1 or e.first_stock_left<g.stock[e.first_node].left or (f.amount-e.first_stock_left)%g.GRAND_BUNDLE!=0)):return _bad("renewal_stock_visibility")
		if not _trip(e.bank) or not _trip(e.need) or not range(3).all(func(k):return e.need[k]>=SatelliteAI.FIELD_NEED_FLOOR[k]) or e.bank[e.kind]>=e.need[e.kind]:return _bad("renewal_need")
		if e.guard_role not in ["spear","bow"] or not _ref(g,e.guard,e.seat,e.guard_role) or not e.guard_hp is float or not is_finite(e.guard_hp) or e.guard_hp<.4*g.unit_spec(e.guard_role).hp or e.guard_hp>g.unit_spec(e.guard_role).hp or not codec._point(g,e.guard_pos) or g.map.distance(e.guard_pos-g.outposts[e.flag].pos)>4 or not codec._point(g,e.worker_at) or e.worker_at!=g.outposts[e.flag].pos:return _bad("renewal_guard_geometry")
		# Exactly one genuine finite receipt, at an actual own flag deposit.
		var matches:Array=d.satellite_receipts.filter(func(r):return r.seat==e.seat and r.worker==e.worker and r.tick>=row.started and g.satellite_fields[r.node].proposed_outer_flag==e.flag)
		if matches.size()!=1:return _bad("renewal_receipt_count")
		var receipt:Dictionary=matches[0]
		if receipt.tick!=e.tick or receipt.node!=e.first_node or receipt.kind!=e.kind or receipt.amount!=e.first_amount or receipt.at!=e.worker_at:return _bad("renewal_receipt_link")
		var orders:Array=d.satellite_active_proofs.filter(func(o):return o.seat==e.seat and o.kind=="gather" and o.tick<=e.tick and o.node==e.first_node)
		if orders.size()!=1 or orders[0].tick<row.started:return _bad("renewal_first_gather")
		seen[e.seat]=true;previous=e.tick
	return true
