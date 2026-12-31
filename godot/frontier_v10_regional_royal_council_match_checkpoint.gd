extends "res://frontier_v10_regional_match_checkpoint.gd"
## Independent optional exact pocket-sight schema. Historical codecs untouched.
const Royal=preload("res://frontier_v10_regional_royal_council_match.gd")
const ROYAL_FORMAT="valley-crown-match-regional-royal-council-v4"
const ROYAL_MODEL="4fd6d32d0bde98f799bb65ba8e9a83f55418441d6e65dfa46d7028ca8d0f7886"
const ROYAL_PARENT="7aa3c0980ed5484b4145599d5543cc60d6f3552cb0aebfc2d64ae80e0906b610"
const ROYAL_MAP="regional-royal-council-economy-v4"
const ROYAL_FOOTPRINT=POCKET_FOOTPRINT+"-"+ROYAL_MODEL+"-"+ROYAL_PARENT
func _typed_scope(g)->bool:
	return g!=null and g.get_script()==Royal and g.council_enabled() and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and g.storehouse_enabled() and g.doctrine_enabled() and g.map.get_script()==OpenMap and g.satellite_fields.size()==5*g.players.size()

func _encode_payload(g)->Dictionary:
	var d:Dictionary=super._encode_payload(g)
	d["development"]=Royal.ROYAL_PROFILE
	d["royal_councils"]=g.royal_councils
	d["royal_plant"]=g.royal_plant
	d["royal_records"]=g.royal_records
	d["valley_layout"]=g.map.mirror_layout_id
	d["map_radius"]=g.map.radius
	d["roster_plan"]=g.roster_plan
	d["flag_local_sight"]=Pocket.FLAG_LOCAL_SIGHT
	return d

func _save_model(g,tx)->Dictionary:
	if tx!=null or not Valley.STORAGE_READY or not _typed_scope(g):return _fail("satellite_exact_model_scope")
	error="";nodes=0
	var packed:Variant=_pack(_encode_payload(g))
	if not error.is_empty():return _fail(error)
	var payload:=JSON.stringify(packed)
	var text:=JSON.stringify({"format":ROYAL_FORMAT,"model":ROYAL_MODEL,"map":ROYAL_MAP,"footprint":ROYAL_FOOTPRINT,"payload":payload,"sha256":payload.sha256_text()})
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
	if not env is Dictionary or not _keys(env,["format","model","map","footprint","payload","sha256"]) or env.format!=ROYAL_FORMAT or env.model!=ROYAL_MODEL or env.map!=ROYAL_MAP or env.footprint!=ROYAL_FOOTPRINT:return _fail("satellite_exact_version")
	if not env.payload is String or not env.sha256 is String or env.payload.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("satellite_envelope_canonical")
	if not _json_safe(env.payload,MAX_DEPTH*3) or parser.parse(env.payload)!=OK or JSON.stringify(parser.data)!=env.payload:return _fail("satellite_payload_canonical")
	var d:Variant=_unpack(parser.data)
	if not error.is_empty() or not d is Dictionary:return _fail("satellite_payload_schema")
	if not _keys(d,["players","people","stock","outposts","sites","blockers","reclaimed","groups","next_id","ticks","time","hold","winner","reason","handoff","deployment_dirty","count","economy","layout","resource","landscape","settlement","valley_layout","development","satellite_layout","satellite_records","satellite_masks","typed_paths","map_radius","roster_plan","flag_local_sight","royal_councils","royal_plant","royal_records"]):return _fail("satellite_model_fields")
	if not _int_range(d.count,2,6) or d.count not in [2,4,6] or d.economy!="grand_estates_realm" or d.layout!="stronghold" or d.resource!="belt" or d.landscape!="plain" or d.settlement!=Match.VALLEY_COMPACT_HALL_COMBAT or d.development!=Royal.ROYAL_PROFILE or d.valley_layout!=OpenMap.OPENLANDS_IDS.get(d.count,"") or d.satellite_layout!=Royal.ROYAL_MODEL_IDS.get(d.count,"")+"-fields":return _fail("satellite_setup_schema")
	var candidate:=Royal.new()
	if not candidate.restore_initial(d.count) or not _typed_scope(candidate):return _fail("satellite_unsupported_setup")
	if d.map_radius!=candidate.map.radius or d.roster_plan!=candidate.roster_plan or d.flag_local_sight!=Pocket.FLAG_LOCAL_SIGHT:return _fail("pocket_exact_layout_or_local_sight")
	# Exact inherited validation calls the V5-specific site/actor additions.
	if not _validate_royal(candidate,d) or not _validate(candidate,d):return _fail(error)
	if not d.typed_paths is Array or d.typed_paths!=_path_ids(d.people):return _fail("satellite_typed_paths")
	for id:int in d.typed_paths:
		var typed:Array[Vector2i]=[]
		typed.assign(d.people[id].path)
		d.people[id]["path"]=typed
	candidate.players=d.players;candidate.people=d.people;candidate.stock=d.stock
	candidate.royal_councils.assign(d.royal_councils);candidate.royal_plant=d.royal_plant;candidate.royal_records.assign(d.royal_records)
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



func _validate_royal_base_sites(g,d:Dictionary)->bool:
	var pledges:Array=[]
	for seat:int in d.count:pledges.append([])
	for i:int in d.sites.size():
		var s:Variant=d.sites[i]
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
				if not _keys(q,["from","to","paid","amount","ready"]) or not _int_range(q.from,0,2) or not _int_range(q.to,0,2) or q.from==q.to or not _int_range(q.ready,d.ticks+1,d.ticks+(Royal.EXCHANGE_TICKS if q.get("paid",0)==Royal.EXCHANGE_LOT else Match.MARKET_TRADE_TICKS)) or not s.done or s.hp<=0:return _bad("market_order")
				var quote:Dictionary=g.market_quote(q.from,q.to)
				if q.paid==Royal.EXCHANGE_LOT:
					quote={"paid":Royal.EXCHANGE_LOT,"amount":floori(float(Royal.EXCHANGE_LOT*Match.MARKET_WEIGHTS[q.from])*Royal.EXCHANGE_RATE/float(Match.MARKET_WEIGHTS[q.to]))}
				if not _int_range(q.paid,0,100) or not _int_range(q.amount,0,160) or q.paid!=quote.paid or q.amount!=quote.amount:return _bad("market_quote")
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
	return true

func _validate_sites(g,d:Dictionary)->bool:
	if not _validate_royal_base_sites(g,d):return false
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

func _validate_royal_base_stock(g,d:Dictionary)->bool:
	for i:int in d.outposts.size():
		var f:Variant=d.outposts[i];var base:Dictionary=g.outposts[i]
		if not f is Dictionary or not _keys(f,["pos","owner","hp","stocks"]) or f.pos!=base.pos or f.stocks!=base.stocks or not _unique_ids(f.stocks,0,g.stock.size()-1) or not _int_range(f.owner,-1,d.count-1) or not _number(f.hp,0,Match.OUTPOST_HP) or ((f.owner==-1)!=(f.hp==0.0)):return _bad("flag_schema")
		if f.owner>=0 and d.players[f.owner].hp<=0:return _bad("dead_flag_owner")
	for i:int in d.stock.size():
		var s:Variant=d.stock[i]
		if not s is Dictionary or not _keys(s,["id","pos","kind","left","owner","source"],["farm_site","farm_owner","woodlot_site","woodlot_owner","produced","generation"]):return _bad("stock_schema")
		if not _int_range(s.id,0,d.stock.size()-1) or s.id!=i or not _point(g,s.pos) or not _int_range(s.kind,0,2) or not _int_range(s.left,0,MAX_TICKS) or not _int_range(s.owner,-1,d.count-1) or not _index(s.source,d.outposts,true):return _bad("stock_values")
		if i<g.stock.size():
			var base:Dictionary=g.stock[i]
			for k in ["id","pos","kind","source"]:
				if s[k]!=base[k]:return _bad("stock_static")
			var owner:int=base.owner if s.source<0 else d.outposts[s.source].owner
			if s.owner!=owner or s.left>base.left or s.size()!=6:return _bad("initial_stock")
			if s.source<0 and s.kind==1 and s.left==0:g.map.release_exhausted_stock(s.pos)
		elif s.has("farm_site"):
			if not g.guild_enabled() or not _keys(s,["id","pos","kind","left","owner","source","farm_site","farm_owner","produced"]) or not _index(s.farm_site,d.sites) or not _int_range(s.produced,0,MAX_TICKS*10) or s.kind!=0 or s.source!=-1 or s.left not in [0,Match.GRAND_BUNDLE]:return _bad("crop_schema")
			var f:Dictionary=d.sites[s.farm_site]
			if f.kind!="farm" or f.get("crop",-1)!=i or f.pos!=s.pos or not _int_range(s.farm_owner,0,d.count-1) or f.owner!=s.farm_owner or s.owner!=(f.owner if f.hp>0 else -1) or (f.hp<=0 and s.left!=0):return _bad("crop_provenance")
		elif s.has("woodlot_site"):
			if not g.forestry_enabled() or not _keys(s,["id","pos","kind","left","owner","source","woodlot_site","woodlot_owner","produced","generation"]) or not _index(s.woodlot_site,d.sites) or not _int_range(s.produced,0,MAX_TICKS*10) or not _int_range(s.generation,1,MAX_TICKS) or s.kind!=1 or s.source!=-1 or s.left>_royal_batch_size(d,i,s.generation):return _bad("timber_schema")
			var f:Dictionary=d.sites[s.woodlot_site]
			if f.kind!="woodlot" or f.get("timber",-1)!=i or f.pos!=s.pos or not _int_range(s.woodlot_owner,0,d.count-1) or f.owner!=s.woodlot_owner or s.owner!=(f.owner if f.hp>0 else -1) or (f.hp<=0 and s.left!=0):return _bad("timber_provenance")
		else:return _bad("unexpected_stock")
	for i:int in d.sites.size():
		var site:Dictionary=d.sites[i]
		if site.has("crop") and d.stock[site.crop].get("farm_site",-1)!=i:return _bad("crop_reverse")
		if site.has("timber") and d.stock[site.timber].get("woodlot_site",-1)!=i:return _bad("timber_reverse")
	if d.reclaimed!=g.map.reclaimed or not d.reclaimed.keys().all(func(k):return k is Vector2i and d.reclaimed[k] is bool and d.reclaimed[k]):return _bad("reclaimed_mismatch")
	# Derive exact physical footprint union after real stock release.
	var blockers:Dictionary={}
	for s:Dictionary in d.sites:
		if s.get("hp",1.0)<=0:continue
		for c:Vector2i in g.site_footprint(s.kind,s.pos,s.legacy_pad):
			if blockers.has(c) or not g.map.can_walk(c):return _bad("invalid_occupied_footprint")
			blockers[c]=true
	if blockers!=d.blockers or not d.blockers.keys().all(func(k):return k is Vector2i and d.blockers[k] is bool and d.blockers[k]):return _bad("blockers_mismatch")
	return true

func _validate_stock(g,d:Dictionary)->bool:
	if not d.satellite_records is Array or d.satellite_records!=_satellite_records(g) or not d.satellite_masks is Dictionary or d.satellite_masks.size()!=g.satellite_fields.size():return _bad("satellite_geometry")
	for id:int in g.satellite_fields:
		var field:Dictionary=g.satellite_fields[id]
		var s:Variant=d.stock[id]
		if not s is Dictionary or not _keys(s,["id","pos","kind","left","owner","source"]) or s.id!=id or s.pos!=field.center or s.kind!=field.kind or s.source!=field.proposed_outer_flag or not _int_range(s.left,0,field.amount):return _bad("satellite_stock")
		if s.left!=0 and (field.amount-s.left)%Match.GRAND_BUNDLE!=0:return _bad("satellite_bundle_depletion")
		if s.left==0:
			if not g.map.release_exhausted_stock(field.center):return _bad("satellite_release")
		if not d.satellite_masks.has(id) or d.satellite_masks[id]!=g.map.stock_mask.get(field.center,[]):return _bad("satellite_mask")
	if not _validate_royal_base_stock(g,d):return false
	return true

# Stale seek/delivery routes can survive a later actor's flag loss, contest
# or obstruction until their next tick. Do not pretend historical owner/
# visibility is today's owner/visibility. Current ownership reciprocity
# already validated by the inherited complete stock/outpost checks.
func _validate_forestry(g,d:Dictionary)->bool:
	if not g.forestry_enabled():return true
	var produced:Array=[];var carried:Array=[];var local:Array=[]
	for seat:int in d.count:produced.append(0);carried.append(0);local.append(0)
	for site:Dictionary in d.sites:
		if site.kind!="woodlot":continue
		if site.hp>0:
			local[site.owner]+=1
			if local[site.owner]>1:return _bad("duplicate_live_woodlot")
		if site.get("replanting",false):
			if site.remaining>(Royal.FOREST_SECONDS if d.royal_plant.has(d.stock[site.timber].woodlot_site) else Match.WOODLOT_REPLANT_SECONDS)+.001 or d.stock[site.timber].left!=0:return _bad("replant_batch")
		elif site.hp>0 and not site.done and site.has("timber"):return _bad("woodlot_phase")
	for node:Dictionary in d.stock:
		if not node.has("woodlot_site"):continue
		var site:Dictionary=d.sites[node.woodlot_site]
		if node.left%Match.GRAND_BUNDLE!=0 or node.produced%Match.GRAND_BUNDLE!=0:return _bad("woodlot_bundle")
		var total:int=node.generation*Match.WOODLOT_BATCH+_royal_expanded_count(d,node.id)*Match.WOODLOT_BATCH
		if node.produced<total-_royal_batch_size(d,node.id,node.generation) or node.produced+node.left>total:return _bad("woodlot_generation")
		if site.hp>0 and node.produced+node.left!=total:return _bad("woodlot_balance")
		produced[node.woodlot_owner]+=node.produced
	for actor:Dictionary in d.people.values():
		if not actor.has("woodlot_origin"):continue
		if actor.kind!="worker" or actor.cargo!=Match.GRAND_BUNDLE or actor.has("crop_origin"):return _bad("woodlot_cargo_type")
		carried[actor.seat]+=actor.cargo
	for seat:int in d.count:
		var delivered:int=d.players[seat].get("managed_wood_delivered",0)
		if delivered%Match.GRAND_BUNDLE!=0 or delivered+carried[seat]>produced[seat]:return _bad("woodlot_ledger")
	return true

func _royal_expanded_count(d:Dictionary,node:int)->int:
	var n:=0
	for r:Dictionary in d.royal_records:
		if r.kind=="forest" and r.outcome=="complete" and r.timber==node:n+=1
	return n
func _royal_batch_size(d:Dictionary,node:int,generation:int)->int:
	for r:Dictionary in d.royal_records:
		if r.kind=="forest" and r.outcome=="complete" and r.timber==node and r.generation==generation:return Royal.FOREST_BATCH
	return Match.WOODLOT_BATCH
func _royal_fee(r:Dictionary,cost:Array)->bool:
	return _triplet(r.before) and _triplet(r.after) and range(3).all(func(i):return r.before[i]-r.after[i]==cost[i])
func _validate_royal(g,d:Dictionary)->bool:
	# Before inherited semantics, type-check only the extra exact data
	# and its references. Never assign untrusted state to a live model.
	if not _int_range(d.count,2,6) or not _int_range(d.ticks,0,MAX_TICKS) or not d.players is Array or d.players.size()!=d.count or not d.stock is Array or not d.sites is Array:return _bad("royal_shape")
	if not d.royal_councils is Array or d.royal_councils.size()!=d.count or not d.royal_records is Array or d.royal_records.size()>4096 or not d.royal_plant is Dictionary or d.royal_plant.size()>d.count:return _bad("royal_limits")
	var completed:Dictionary={};var pending_councils:Dictionary={};var pending_markets:Dictionary={};var pending_forests:Dictionary={};var generations:Dictionary={};var last:=0
	for i:int in d.royal_records.size():
		var r:Variant=d.royal_records[i]
		if not r is Dictionary or r.get("kind","") not in ["council","exchange","forest"]:return _bad("royal_record_kind")
		var fields:Array=["kind","seat","site","start","ready","before","after","outcome","end"]
		if r.kind=="council":fields.append_array(["choice","woodlot"])
		elif r.kind=="exchange":fields.append_array(["from","to","amount"])
		else:fields.append_array(["timber","generation"])
		if not _keys(r,fields) or not _int_range(r.seat,0,d.count-1) or not _index(r.site,d.sites) or not _int_range(r.start,last,d.ticks) or r.outcome not in ["pending","cancelled","interrupted","complete"] or not _int_range(r.end,-1,d.ticks):return _bad("royal_record_schema")
		last=r.start
		if (r.outcome=="pending")!=(r.end==-1) or (r.end>=0 and r.end<r.start):return _bad("royal_record_end")
		var s:Variant=d.sites[r.site]
		if not s is Dictionary or s.get("owner",-1)!=r.seat:return _bad("royal_site_ref")
		if r.kind=="council":
			if s.get("kind","")!="market" or r.choice not in ["exchequer","forestry"] or not _royal_fee(r,Royal.COUNCIL_COST) or r.ready!=r.start+Royal.COUNCIL_TICKS or completed.has(r.seat) or pending_councils.has(r.seat):return _bad("royal_council_record")
			if r.choice=="forestry":
				if not _index(r.woodlot,d.sites) or not d.sites[r.woodlot] is Dictionary or d.sites[r.woodlot].get("kind","")!="woodlot" or d.sites[r.woodlot].get("owner",-1)!=r.seat:return _bad("royal_council_woodlot")
			elif r.woodlot!=-1:return _bad("royal_exchequer_woodlot")
			if r.outcome=="pending":
				if r.ready<=d.ticks or not s.get("done",false) or float(s.get("hp",0))<=0. or not s.get("market_order",{}).is_empty():return _bad("royal_pending_council")
				if r.choice=="forestry" and (not d.sites[r.woodlot].get("done",false) or float(d.sites[r.woodlot].get("hp",0))<=0.):return _bad("royal_pending_woodlot")
				pending_councils[r.seat]=i
			elif r.outcome=="complete":
				if r.end!=r.ready:return _bad("royal_early_council")
				completed[r.seat]=i
			elif r.end>r.ready:return _bad("royal_late_council_end")
		elif r.kind=="exchange":
			if not completed.has(r.seat) or d.royal_records[completed[r.seat]].choice!="exchequer" or d.royal_records[completed[r.seat]].end>r.start:return _bad("royal_exchange_choice")
			if s.get("kind","")!="market" or not _int_range(r.from,0,2) or not _int_range(r.to,0,2) or r.from==r.to or r.ready!=r.start+Royal.EXCHANGE_TICKS:return _bad("royal_exchange_schema")
			var fee:Array=[0,0,0];fee[r.from]=Royal.EXCHANGE_LOT
			var amount:=floori(float(Royal.EXCHANGE_LOT*Match.MARKET_WEIGHTS[r.from])*Royal.EXCHANGE_RATE/float(Match.MARKET_WEIGHTS[r.to]))
			if not _royal_fee(r,fee) or r.amount!=amount:return _bad("royal_exchange_value")
			if r.outcome=="pending":
				if r.ready<=d.ticks or pending_markets.has(r.site) or not s.get("done",false) or float(s.get("hp",0))<=0. or s.get("market_order",{})!={"from":r.from,"to":r.to,"paid":Royal.EXCHANGE_LOT,"amount":r.amount,"ready":r.ready}:return _bad("royal_exchange_pending")
				pending_markets[r.site]=i
			elif r.outcome=="complete":
				if r.end!=r.ready:return _bad("royal_early_exchange")
			elif r.end>r.ready:return _bad("royal_late_exchange_end")
		else:
			if not completed.has(r.seat) or d.royal_records[completed[r.seat]].choice!="forestry" or d.royal_records[completed[r.seat]].end>r.start:return _bad("royal_forest_choice")
			if s.get("kind","")!="woodlot" or not _index(r.timber,d.stock) or s.get("timber",-1)!=r.timber or not _int_range(r.generation,2,MAX_TICKS) or r.ready!=-1 or not _royal_fee(r,Royal.FOREST_COST):return _bad("royal_forest_schema")
			var node:Variant=d.stock[r.timber]
			if not node is Dictionary or node.get("woodlot_site",-1)!=r.site or node.get("woodlot_owner",-1)!=r.seat or not _int_range(node.get("generation",0),1,MAX_TICKS):return _bad("royal_forest_node")
			var prior:int=generations.get(r.timber,1)
			if r.generation<=prior or r.generation>node.generation+1:return _bad("royal_forest_generation")
			if r.outcome=="pending":
				if pending_forests.has(r.site) or r.generation!=node.generation+1 or s.get("done",true) or not s.get("replanting",false) or float(s.get("hp",0))<=0. or node.get("left",-1)!=0:return _bad("royal_forest_pending")
				pending_forests[r.site]=i
			elif r.outcome=="complete":
				if r.generation>node.generation or r.end-r.start<int(Royal.FOREST_SECONDS/Match.DT):return _bad("royal_forest_duration")
				generations[r.timber]=r.generation
	for seat:int in d.count:
		var r:Variant=d.royal_councils[seat];var p:Variant=d.players[seat]
		if not r is Dictionary or not _keys(r,["choice","pending","market","woodlot","ready"]) or not p is Dictionary:return _bad("royal_council_row")
		if not _int_range(r.ready,0,d.ticks+Royal.COUNCIL_TICKS) or not _int_range(r.market,-1,d.sites.size()-1) or not _int_range(r.woodlot,-1,d.sites.size()-1):return _bad("royal_council_values")
		var expected:String=d.royal_records[completed[seat]].choice if completed.has(seat) and float(p.get("hp",0))>0. else ""
		if r.choice!=expected:return _bad("royal_council_choice_ledger")
		if expected!="" or pending_councils.has(seat):
			if p.get("age",0)!=3 or p.get("charter_choice","") not in ["economy","military"]:return _bad("royal_council_prerequisites")
		if pending_councils.has(seat):
			var pay:Dictionary=d.royal_records[pending_councils[seat]]
			if float(p.get("hp",0))<=0. or r.pending!=pay.choice or r.market!=pay.site or r.woodlot!=pay.woodlot or r.ready!=pay.ready:return _bad("royal_council_pending_ledger")
		elif r.pending!="" or r.market!=-1 or r.woodlot!=-1 or r.ready!=0:return _bad("royal_council_orphan")
	if d.royal_plant.size()!=pending_forests.size():return _bad("royal_plant_count")
	for index:Variant in d.royal_plant:
		if not pending_forests.has(index):return _bad("royal_plant_orphan")
		var p:Variant=d.royal_plant[index];var pay:Dictionary=d.royal_records[pending_forests[index]]
		if not p is Dictionary or not _keys(p,["owner","timber","generation","paid_tick","record"]) or p.owner!=pay.seat or p.timber!=pay.timber or p.generation!=pay.generation-1 or p.paid_tick!=pay.start or p.record!=pending_forests[index]:return _bad("royal_plant_record")
	for index:int in d.sites.size():
		var s:Variant=d.sites[index]
		if not s is Dictionary:return _bad("royal_site_shape")
		var q:Variant=s.get("market_order",{})
		if q is Dictionary and q.get("paid",0)==Royal.EXCHANGE_LOT and not pending_markets.has(index):return _bad("royal_exchange_orphan")
	return true
