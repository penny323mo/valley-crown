extends "res://frontier_compact_satellite_match_checkpoint.gd"
## Independent High Marches paid frontier settlement schema. Historical codecs untouched.
const Pocket=preload("res://frontier_v13_high_marches_frontier_settlement_match.gd")
const OpenMap=preload("res://frontier_v13_high_marches_geometry_rev_b.gd")
const POCKET_FORMAT="valley-crown-match-high-marches-frontier-settlement-v3"
const POCKET_MODEL="0a764b8cf6a927673aca1c309ca47817da9f81f97b386e2f81dd1dd848b6698e"
const POCKET_GEOMETRY="a7dfba2fb04158f7ec75e2afe0ef1d417a09f2162bc37012b4af6466912ad103"
const POCKET_MAP="high-marches-frontier-settlement-6p-v3"
const POCKET_FOOTPRINT=SAT_FOOTPRINT+"-"+POCKET_MODEL+"-"+POCKET_GEOMETRY+"-be07021e7d89a87d3f77d92185e571a6b7402daa66cc78cbc5fd8d7cba151904-7d110c06de342eef156d3bb8c7f65e9560eb6ce4e64ef4031bbc45a4191edddd-37dd31191e21b0ee47d80732dd8d0c96bdf288ef9f55303734881d8f50afca73-b7355ecb4b9d8e51fe231c8f690f284cc7391216335637d856a2156ee7c63ed9"
func _typed_scope(g)->bool:
	return g!=null and g.get_script()==Pocket and g.players.size()==6 and g.settlement_enabled() and g.role_masks.get(Pocket.SETTLEMENT_KIND,[])==g._storehouse_mask() and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and g.storehouse_enabled() and g.doctrine_enabled() and g.map.get_script()==OpenMap and g.satellite_fields.size()==5*g.players.size()

func _encode_payload(g)->Dictionary:
	var d:Dictionary=super._encode_payload(g)
	d["development"]=Pocket.SETTLEMENT_PROFILE
	d["valley_layout"]=g.map.mirror_layout_id
	d["map_radius"]=g.map.radius
	d["roster_plan"]=g.roster_plan
	d["flag_local_sight"]=Pocket.FLAG_LOCAL_SIGHT
	d["high_marches_geometry"]=_geometry_fingerprint(g)
	return d

func _save_model(g,tx)->Dictionary:
	if tx!=null or not Valley.STORAGE_READY or not _typed_scope(g):return _fail("satellite_exact_model_scope")
	error="";nodes=0
	var packed:Variant=_pack(_encode_payload(g))
	if not error.is_empty():return _fail(error)
	var payload:=JSON.stringify(packed)
	var text:=JSON.stringify({"format":POCKET_FORMAT,"model":POCKET_MODEL,"map":POCKET_MAP,"footprint":POCKET_FOOTPRINT,"payload":payload,"sha256":payload.sha256_text()})
	if text.to_utf8_buffer().size()>MAX_TEXT:return _fail("satellite_size")
	var checked:Dictionary=restore_model(text)
	if not checked.ok:return _fail("satellite_source_"+checked.error)
	var same:Dictionary=_source_compare(checked.model,g,false)
	if not same.ok:return same
	return {"ok":true,"text":text}

func _reuse_saved_model(text:String,tx)->Dictionary:
	return _fail("satellite_no_transaction")

func restore_model(text:String)->Dictionary:
	if not Valley.STORAGE_READY:return _fail("satellite_private_gate")
	error="";nodes=0
	if not _json_safe(text,4):return _fail("satellite_envelope_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("satellite_envelope_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","model","map","footprint","payload","sha256"]) or env.format!=POCKET_FORMAT or env.model!=POCKET_MODEL or env.map!=POCKET_MAP or env.footprint!=POCKET_FOOTPRINT:return _fail("satellite_exact_version")
	if not env.payload is String or not env.sha256 is String or env.payload.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("satellite_envelope_canonical")
	if not _json_safe(env.payload,MAX_DEPTH*3) or parser.parse(env.payload)!=OK or JSON.stringify(parser.data)!=env.payload:return _fail("satellite_payload_canonical")
	var d:Variant=_unpack(parser.data)
	if not error.is_empty() or not d is Dictionary:return _fail("satellite_payload_schema")
	if not _keys(d,["players","people","stock","outposts","sites","blockers","reclaimed","groups","next_id","ticks","time","hold","winner","reason","handoff","deployment_dirty","count","economy","layout","resource","landscape","settlement","valley_layout","development","satellite_layout","satellite_records","satellite_masks","typed_paths","map_radius","roster_plan","flag_local_sight","high_marches_geometry"]):return _fail("satellite_model_fields")
	if not _int_range(d.count,2,6) or d.count!=6 or d.economy!="grand_estates_realm" or d.layout!="stronghold" or d.resource!="belt" or d.landscape!="plain" or d.settlement!=Match.VALLEY_COMPACT_HALL_COMBAT or d.development!=Pocket.SETTLEMENT_PROFILE or d.valley_layout!=OpenMap.OPENLANDS_IDS.get(d.count,"") or d.satellite_layout!=Pocket.MARCHES_SETTLEMENT_IDS.get(d.count,"")+"-fields":return _fail("satellite_setup_schema")
	var candidate:=Pocket.new()
	if not candidate.setup(d.count,d.economy,d.layout,d.resource,d.landscape,d.settlement,0,Pocket.SETTLEMENT_PROFILE,Pocket.MARCHES_SETTLEMENT_IDS[d.count]) or not _typed_scope(candidate):return _fail("satellite_unsupported_setup")
	if not d.high_marches_geometry is String or d.high_marches_geometry!=_geometry_fingerprint(candidate):return _fail("high_marches_exact_immutable_geometry")
	if d.map_radius!=candidate.map.radius or d.roster_plan!=candidate.roster_plan or d.flag_local_sight!=Pocket.FLAG_LOCAL_SIGHT:return _fail("pocket_exact_layout_or_local_sight")
	# Exact inherited validation calls the V5-specific site/actor additions.
	if not _validate(candidate,d):return _fail(error)
	if not d.typed_paths is Array or d.typed_paths!=_path_ids(d.people):return _fail("satellite_typed_paths")
	for id:int in d.typed_paths:
		var typed:Array[Vector2i]=[]
		typed.assign(d.people[id].path)
		d.people[id]["path"]=typed
	candidate.players=d.players;candidate.people=d.people;candidate.stock=d.stock
	candidate.outposts=d.outposts;candidate.sites=d.sites;candidate.blockers=d.blockers
	candidate.map.reclaimed=d.reclaimed;candidate.next_id=d.next_id;candidate.ticks=d.ticks;candidate.time=d.time
	candidate.hold=d.hold;candidate.winner=d.winner;candidate.reason=d.reason;candidate.home_food_handoff_seat=d.handoff
	candidate.deployment_reachable.clear();candidate.deployment_dirty=true
	if not d.deployment_dirty:candidate._deployment_routes()
	if not _typed_scope(candidate):return _fail("satellite_reconstructed_scope")
	error="";nodes=0
	var rebuilt:Variant=_pack(_encode_payload(candidate))
	if not error.is_empty() or JSON.stringify(rebuilt)!=env.payload:return _fail("satellite_model_reencode")
	return {"ok":true,"model":candidate}



func _source_compare(rebuilt,g,depot:bool)->Dictionary:
	var parent:Dictionary=super._source_compare(rebuilt,g,depot)
	if not parent.ok:return parent
	if _geometry_fingerprint(rebuilt)!=_geometry_fingerprint(g) or not g.map.artery_paths.all(func(row):return row.size()==3):return _fail("high_marches_source_fingerprint")
	if rebuilt.open_identity!=g.open_identity or rebuilt.roster_plan!=g.roster_plan or rebuilt.map.radius!=g.map.radius or rebuilt.map.width!=g.map.width or rebuilt.map.base_ring!=g.map.base_ring or rebuilt.map.inner_ring!=g.map.inner_ring:return _fail("regional_source_geometry")
	return {"ok":true}

func _geo_points(points:Array,sorted:bool=false)->Array:
	var copy:Array=points.duplicate()
	if sorted:copy.sort_custom(func(a,b):return a.x<b.x if a.x!=b.x else a.y<b.y)
	return copy.map(func(p):return [p.x,p.y])
func _geometry_fingerprint(g)->String:
	var m=g.map;var seats_:Array=[];var districts:Array=[];var roads:Array=[];var roles:Array=[];var satellites:Array=[]
	for p:Dictionary in m.seats:
		var stocks_:Array=[]
		for s:Dictionary in p.resources:stocks_.append([[s.cell.x,s.cell.y],s.kind,s.amount])
		seats_.append([[p.keep.x,p.keep.y],[p.entry.x,p.entry.y],p.team,p.role,_geo_points(p.yards),stocks_])
	for d:Dictionary in m.district_cells:districts.append(_geo_points(d.keys(),true))
	for row:Array in m.artery_paths:
		var lanes:Array=[]
		for lane:Array in row:lanes.append(_geo_points(lane))
		roads.append(lanes)
	var names:Array=g.role_masks.keys();names.sort()
	for k:String in names:roles.append([k,_geo_points(g.role_masks[k],true)])
	var ids:Array=g.satellite_fields.keys();ids.sort()
	for id:int in ids:
		var f:Dictionary=g.satellite_fields[id]
		satellites.append([id,[f.center.x,f.center.y],f.radius,f.kind,f.amount,f.proposed_outer_flag,f.neighbour_seats])
	return JSON.stringify([m.mirror_layout_id,m.width,m.radius,m.base_ring,m.inner_ring,m.yard_radius,m.keep_radius,m.static_solid.hex_encode().sha256_text(),seats_,districts,roads,_geo_points(m.artery_cells.keys(),true),_geo_points(m.neutral),roles,satellites,g.roster_plan]).sha256_text()

func _validate_sites(g,d:Dictionary)->bool:
	var pledges:Array=[]
	var outer_living:Dictionary={}
	var birth_refs:Dictionary={}
	for seat:int in d.count:pledges.append([])
	for i:int in d.sites.size():
		var s:Variant=d.sites[i]
		if s is Dictionary and s.get("kind","")==Pocket.SETTLEMENT_KIND:
			if not _validate_outer_site(g,d,s,i,outer_living,birth_refs):return false
			continue
		if not s is Dictionary or not _keys(s,["owner","kind","pos","exit","legacy_pad","remaining","builder","queue","done"],["hp","market_order","crop","timber","replanting","rally","watch_ready","paid_pad","ruined"]):return _bad("site_schema")
		if not _int_range(s.owner,0,d.count-1) or not s.kind is String or not _point(g,s.pos) or not _point(g,s.exit) or not s.legacy_pad is bool or not s.done is bool or not _int_range(s.builder,-1,d.next_id-1) or s.builder==0 or not s.queue is Array or s.queue.size()>4:return _bad("site_values")
		var spec:Dictionary=g._building_spec(s.kind)
		if spec.is_empty() or not _number(s.remaining,0,spec.seconds+.001) or (s.done and s.remaining>.00001):return _bad("site_spec")
		if spec.has("hp")!=s.has("hp") or (s.has("hp") and not _number(s.hp,0,spec.hp)):return _bad("site_hp")
		var combat_hall:bool=g._combat_hall(s.kind)
		if combat_hall:
			if not s.has("paid_pad") or not _int_range(s.paid_pad,-1,g.map.seats[s.owner].yards.size()-1) or not s.has("ruined") or not s.ruined is bool or s.ruined!=(s.hp<=0.) or s.legacy_pad!=(s.paid_pad>=0):return _bad("hall_ruin_schema")
			if s.ruined and (s.builder!=-1 or not s.queue.is_empty() or s.has("rally")):return _bad("hall_ruin_active")
			if not s.done and s.has("rally"):return _bad("compact_v2_unfinished_rally")
			if s.has("market_order") or s.has("crop") or s.has("timber") or s.has("replanting") or s.has("watch_ready"):return _bad("hall_unexpected_role")
		elif s.has("paid_pad") or s.has("ruined"):return _bad("unexpected_hall")
		if s.legacy_pad:
			var pad:int=g.map.seats[s.owner].yards.find(s.pos)
			if not Match.BUILD.has(s.kind) or pad<0 or (combat_hall and s.paid_pad!=pad):return _bad("site_pad")
			if not (combat_hall and s.ruined):
				if pad in pledges[s.owner]:return _bad("site_pad")
				pledges[s.owner].append(pad)
		if not s.exit in g.site_contact(s.kind,s.pos,s.legacy_pad):return _bad("site_contact")
		if s.has("rally") and not _point(g,s.rally):return _bad("rally")
		if s.kind=="watchtower":
			if not g.watchtower_enabled() or not s.has("watch_ready") or not _int_range(s.watch_ready,0,d.ticks+Match.WATCHTOWER_INTERVAL):return _bad("tower_cooldown")
		elif s.has("watch_ready"):return _bad("unexpected_tower")
		if s.has("crop") and (s.kind!="farm" or not _index(s.crop,d.stock)):return _bad("farm_ref")
		if s.kind=="farm" and s.done and not s.has("crop"):return _bad("farm_missing")
		if s.has("timber") and (s.kind!="woodlot" or not _index(s.timber,d.stock)):return _bad("timber_ref")
		if s.kind=="woodlot" and s.done and not s.has("timber"):return _bad("timber_missing")
		if s.has("replanting") and (not s.replanting is bool or (s.replanting and (s.kind!="woodlot" or s.done or not s.has("timber")))):return _bad("replant")
		if s.kind=="market":
			if not s.has("market_order") or not s.market_order is Dictionary:return _bad("market_schema")
			var q:Dictionary=s.market_order
			if not q.is_empty():
				if not _keys(q,["from","to","paid","amount","ready"]) or not _int_range(q.from,0,2) or not _int_range(q.to,0,2) or q.from==q.to or not _int_range(q.ready,d.ticks+1,d.ticks+Match.MARKET_TRADE_TICKS) or not s.done or s.hp<=0:return _bad("market_order")
				var quote:Dictionary=g.market_quote(q.from,q.to)
				if not _int_range(q.paid,0,100) or not _int_range(q.amount,0,100) or q.paid!=quote.paid or q.amount!=quote.amount:return _bad("market_quote")
				if g.charter_enabled() and d.players[s.owner].charter_pending!="":return _bad("market_charter_conflict")
		elif s.has("market_order"):return _bad("unexpected_market")
		for q:Variant in s.queue:
			if not q is Dictionary or not _keys(q,["kind","left"],["retry_at"]) or not q.kind is String:return _bad("queue_schema")
			var unit:Dictionary=g.unit_spec(q.kind)
			if unit.is_empty() or unit.facility!=s.kind or not _number(q.left,0,unit.time+.001) or not s.done or (s.has("hp") and s.hp<=0):return _bad("queue_values")
			if q.has("retry_at") and not _int_range(q.retry_at,0,d.ticks+10):return _bad("queue_retry")
	for seat:int in d.count:
		var p:Dictionary=d.players[seat]
		if p.pledges!=pledges[seat]:return _bad("pledge_mismatch")
		if g.guild_enabled() and p.guild_site>=0:
			var s:Dictionary=d.sites[p.guild_site]
			if s.kind!="farm" or s.owner!=seat or not s.done or s.hp<=0:return _bad("guild_site")
		if g.charter_enabled() and p.charter_site>=0:
			var s:Dictionary=d.sites[p.charter_site]
			if s.kind!="market" or s.owner!=seat or not s.done or s.hp<=0:return _bad("charter_site")
	return _validate_legacy_storehouses(g,d)

func _validate_legacy_storehouses(g,d:Dictionary)->bool:
	var living:Array=[]
	for seat:int in d.count:living.append(0)
	for i:int in d.sites.size():
		var s:Dictionary=d.sites[i]
		if s.kind!="storehouse":continue
		if not _keys(s,["owner","kind","pos","exit","legacy_pad","remaining","builder","queue","done","hp"]) or s.legacy_pad or not s.queue.is_empty() or not _number(s.hp,0,StorehouseMatch.STOREHOUSE_SPEC.hp) or (not s.done and s.remaining<=.00001) or d.players[s.owner].age<2:return _bad("v5_storehouse_site")
		if s.hp<=0.:
			if s.builder!=-1:return _bad("v5_destroyed_storehouse_builder")
		else:
			living[s.owner]+=1
			if living[s.owner]>StorehouseMatch.STOREHOUSE_MAX or d.players[s.owner].hp<=0.:return _bad("v5_storehouse_owner_cap")
		# Static placement constraints remain true after stock exhaustion,
		# flag transfer, damage or destruction. Never infer historical
		# current visibility/ownership from a later save.
		var footprint:Array[Vector2i]=g.site_footprint("storehouse",s.pos)
		if footprint.is_empty() or footprint.any(func(c):return g.map.artery_cells.has(c)):return _bad("v5_storehouse_artery")
		for f_id:int in g.outposts.size():
			var f:Dictionary=g.outposts[f_id]
			if g.map.distance(s.pos-f.pos)>g.map.yard_radius+2:continue
			if f_id==0 or footprint.any(func(c):return g.map.distance(c-f.pos)<=1):return _bad("v5_storehouse_flag_collar")
		for p:Dictionary in g.players:
			if g.map.distance(s.pos-p.entry)<=g.map.yard_radius+1 and (p.seat!=s.owner or not g._clears_home_drive(p,footprint)):return _bad("v5_storehouse_home_drive")
	return true

func _outer_fee(row:Variant,cost:Array)->bool:
	return row is Dictionary and _triplet(row.get("before")) and _triplet(row.get("after")) and range(3).all(func(k):return row.before[k]-row.after[k]==cost[k])
func _outer_order(row:Variant,earliest:int,latest:int)->bool:
	return row is Dictionary and _keys(row,["tick","before","after","elapsed","worked"]) and _int_range(row.tick,earliest,latest) and _int_range(row.elapsed,0,latest-row.tick) and _int_range(row.worked,0,mini(Pocket.LOCAL_WORKER_TICKS,row.elapsed)) and _outer_fee(row,Match.WORKER_COST)
func _owned_worker_ref(d:Dictionary,id:Variant,owner:int)->bool:
	return _int_range(id,1,d.next_id-1) and d.people.has(id) and d.people[id] is Dictionary and d.people[id].get("seat",-1)==owner and d.people[id].get("kind","")=="worker" and id in d.players[owner].worker_ids
func _validate_outer_site(g,d:Dictionary,s:Dictionary,i:int,living:Dictionary,birth_refs:Dictionary)->bool:
	if not _keys(s,["owner","kind","pos","exit","legacy_pad","remaining","builder","queue","done","hp","frontier_flag","local_pending","local_left","ruined","foundation_payment","local_order","local_history"]):return _bad("outer_site_schema")
	if not _int_range(s.owner,0,d.count-1) or not _point(g,s.pos) or not _point(g,s.exit) or not s.legacy_pad is bool or s.legacy_pad or not s.done is bool or not _number(s.remaining,0,Pocket.SETTLEMENT_SPEC.seconds+.001) or s.done!=(s.remaining<=.00001) or not _number(s.hp,0,Pocket.SETTLEMENT_SPEC.hp) or not s.ruined is bool or s.ruined!=(s.hp<=0.) or not s.queue is Array or not s.queue.is_empty() or not _int_range(s.builder,-1,d.next_id-1) or s.builder==0 or d.players[s.owner].age<2:return _bad("outer_site_values")
	if not _int_range(s.frontier_flag,1,g.outposts.size()-1) or not s.local_pending is bool or not _int_range(s.local_left,0,Pocket.LOCAL_WORKER_TICKS) or not s.local_order is Dictionary or not s.local_history is Array or s.local_history.size()>MAX_TICKS:return _bad("outer_site_queue_schema")
	var flag:Dictionary=g.outposts[s.frontier_flag]
	var distance:int=g.map.distance(s.pos-flag.pos)
	var mask:Array=g.site_footprint(Pocket.SETTLEMENT_KIND,s.pos)
	var contacts:Array=g.site_contact(Pocket.SETTLEMENT_KIND,s.pos)
	if distance<Pocket.SETTLEMENT_MIN_RADIUS or distance>Pocket.SETTLEMENT_MAX_RADIUS or mask.is_empty() or not s.exit in contacts or mask.any(func(c):return g.map.artery_cells.has(c)):return _bad("outer_site_geometry")
	for fid:int in g.outposts.size():
		var f:Dictionary=g.outposts[fid]
		if g.map.distance(s.pos-f.pos)>g.map.yard_radius+2:continue
		if fid==0 or mask.any(func(c):return g.map.distance(c-f.pos)<=1):return _bad("outer_site_flag_collar")
	for p:Dictionary in g.players:
		if g.map.distance(s.pos-p.entry)<=g.map.yard_radius+1 and (p.seat!=s.owner or not g._clears_home_drive(p,mask)):return _bad("outer_site_home_drive")
	var pay:Variant=s.foundation_payment
	if not pay is Dictionary or not _keys(pay,["tick","founder","before","after"]) or not _int_range(pay.tick,0,d.ticks) or not _owned_worker_ref(d,pay.founder,s.owner) or not _outer_fee(pay,Pocket.SETTLEMENT_SPEC.cost):return _bad("outer_foundation_receipt")
	var earliest:int=pay.tick+roundi(Pocket.SETTLEMENT_SPEC.seconds/Match.DT)
	if s.done and d.ticks<earliest:return _bad("outer_foundation_time")
	if s.ruined:
		if s.builder!=-1 or s.local_pending or s.local_left!=0 or not s.local_order.is_empty():return _bad("outer_ruined_active")
	else:
		if living.has(s.owner) or d.players[s.owner].hp<=0. or not d.outposts[s.frontier_flag] is Dictionary or d.outposts[s.frontier_flag].get("owner",-1)!=s.owner:return _bad("outer_owner_or_cap")
		living[s.owner]=i
	if s.builder>0:
		if not _owned_worker_ref(d,s.builder,s.owner):return _bad("outer_builder_owner")
		var a:Dictionary=d.people[s.builder]
		if not s.done and not s.ruined and a.get("hp",0.)>0. and (a.get("mode","")!="build" or a.get("job",-1)!=i or a.get("cargo",-1)!=0 or a.get("goal",Vector2i.ZERO)!=s.exit):return _bad("outer_builder_active")
	var previous:int=earliest
	for r:Variant in s.local_history:
		if not r is Dictionary or not _keys(r,["order","outcome","worker","pos","tick"]) or not _int_range(r.tick,previous,d.ticks) or not _outer_order(r.order,previous,r.tick) or not _point(g,r.pos) or r.outcome not in ["born","cancelled","destroyed"]:return _bad("outer_local_history")
		var o:Dictionary=r.order;var elapsed:int=r.tick-o.tick
		if o.elapsed not in [elapsed,maxi(0,elapsed-1)]:return _bad("outer_local_elapsed_history")
		if r.outcome=="born":
			if o.elapsed!=elapsed or o.worked!=Pocket.LOCAL_WORKER_TICKS or not _owned_worker_ref(d,r.worker,s.owner) or r.worker in g.players[s.owner].worker_ids or birth_refs.has(r.worker) or not r.pos in contacts:return _bad("outer_local_birth")
			birth_refs[r.worker]=true
		elif r.worker!=-1 or r.pos!=s.pos:return _bad("outer_local_forfeit")
		if r.outcome=="destroyed" and (not s.ruined or r!=s.local_history[-1]):return _bad("outer_local_destroyed")
		previous=r.tick
	if not s.done and (not s.local_history.is_empty() or s.local_pending):return _bad("outer_unfinished_queue")
	if s.local_pending:
		if s.ruined or not s.done or not _outer_order(s.local_order,previous,d.ticks) or s.local_order.elapsed!=d.ticks-s.local_order.tick or s.local_left!=Pocket.LOCAL_WORKER_TICKS-s.local_order.worked:return _bad("outer_active_queue")
	elif s.local_left!=0 or not s.local_order.is_empty():return _bad("outer_empty_queue")
	return true
