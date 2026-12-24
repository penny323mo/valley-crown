extends "res://frontier_compact_v2_match_checkpoint.gd"
## Exact V5 storehouse MODEL ONLY. Independent envelope, no V2/V3/V4
## view, controller, transaction, title, or slot routing.
const StorehouseMatch=preload("res://frontier_compact_storehouse_match.gd")
const V5_FORMAT="valley-crown-match-city-compact-storehouse-v5"
const V5_MODEL="a76c9cedde3eca5092a9a1ffbab246436b6e0814d025b0e981ec5d3dcefa4a90"
const V5_FOOTPRINT=Valley.FOOTPRINT+"-"+V5_MODEL
const V5_DEVELOPMENT=StorehouseMatch.STOREHOUSE_PROFILE

func _typed_scope(g)->bool:
	return g is StorehouseMatch and g.get_script()==StorehouseMatch and g.storehouse_enabled() and g.development_profile==V5_DEVELOPMENT and g.settlement_profile==Match.VALLEY_COMPACT_HALL_COMBAT and not Valley.valid_model(g)

# Extend the inherited exact typed StringName allowlist by only the one
# actual dot-assigned V5 field. Nested calls still use inherited limits.
func _pack(v:Variant,depth:int=0)->Variant:
	if v is StringName and str(v)=="storehouse_drop":
		if not _budget(depth):return null
		return ["n","storehouse_drop"]
	return super._pack(v,depth)
func _unpack(v:Variant,depth:int=0)->Variant:
	if v is Array and v.size()==2 and v[0] is String and v[0]=="n" and v[1] is String and v[1]=="storehouse_drop":
		if not _budget(depth):return null
		return StringName("storehouse_drop")
	return super._unpack(v,depth)
func _encode_payload(g)->Dictionary:
	var data:Dictionary=super._encode_payload(g)
	data["development"]=V5_DEVELOPMENT
	return data

func _save_model(g,tx)->Dictionary:
	if tx!=null or not Valley.STORAGE_READY or not _typed_scope(g):return _fail("v5_exact_model_scope")
	error="";nodes=0
	var packed:Variant=_pack(_encode_payload(g))
	if not error.is_empty():return _fail(error)
	var payload:=JSON.stringify(packed)
	var text:=JSON.stringify({"format":V5_FORMAT,"model":V5_MODEL,"map":Valley.MAP,"footprint":V5_FOOTPRINT,"payload":payload,"sha256":payload.sha256_text()})
	if text.to_utf8_buffer().size()>MAX_TEXT:return _fail("v5_size")
	var checked:Dictionary=restore_model(text)
	if not checked.ok:return _fail("v5_source_"+checked.error)
	var same:Dictionary=_source_compare(checked.model,g,false)
	if not same.ok:return same
	return {"ok":true,"text":text}

func _reuse_saved_model(text:String,tx)->Dictionary:
	return _fail("v5_no_transaction")

func restore_model(text:String)->Dictionary:
	if not Valley.STORAGE_READY:return _fail("v5_private_gate")
	error="";nodes=0
	if not _json_safe(text,4):return _fail("v5_envelope_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("v5_envelope_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","model","map","footprint","payload","sha256"]) or env.format!=V5_FORMAT or env.model!=V5_MODEL or env.map!=Valley.MAP or env.footprint!=V5_FOOTPRINT:return _fail("v5_exact_version")
	if not env.payload is String or not env.sha256 is String or env.payload.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("v5_envelope_canonical")
	if not _json_safe(env.payload,MAX_DEPTH*3) or parser.parse(env.payload)!=OK or JSON.stringify(parser.data)!=env.payload:return _fail("v5_payload_canonical")
	var d:Variant=_unpack(parser.data)
	if not error.is_empty() or not d is Dictionary:return _fail("v5_payload_schema")
	if not _keys(d,["players","people","stock","outposts","sites","blockers","reclaimed","groups","next_id","ticks","time","hold","winner","reason","handoff","deployment_dirty","count","economy","layout","resource","landscape","settlement","valley_layout","development"]):return _fail("v5_model_fields")
	if not _int_range(d.count,2,6) or d.count not in [2,4,6] or d.economy!="grand_estates_realm" or d.layout!="stronghold" or d.resource!="belt" or d.landscape!="plain" or d.settlement!=Match.VALLEY_COMPACT_HALL_COMBAT or d.development!=V5_DEVELOPMENT or not Valley.valid_identity(d.valley_layout,d.count):return _fail("v5_setup_schema")
	var candidate:=StorehouseMatch.new()
	if not candidate.setup(d.count,d.economy,d.layout,d.resource,d.landscape,d.settlement,0,V5_DEVELOPMENT,d.valley_layout) or not _typed_scope(candidate):return _fail("v5_unsupported_setup")
	# Exact inherited validation calls the V5-specific site/actor additions.
	if not _validate(candidate,d):return _fail(error)
	candidate.players=d.players;candidate.people=d.people;candidate.stock=d.stock
	candidate.outposts=d.outposts;candidate.sites=d.sites;candidate.blockers=d.blockers
	candidate.map.reclaimed=d.reclaimed;candidate.next_id=d.next_id;candidate.ticks=d.ticks;candidate.time=d.time
	candidate.hold=d.hold;candidate.winner=d.winner;candidate.reason=d.reason;candidate.home_food_handoff_seat=d.handoff
	candidate.deployment_reachable.clear();candidate.deployment_dirty=true
	if not d.deployment_dirty:candidate._deployment_routes()
	if not _typed_scope(candidate):return _fail("v5_reconstructed_scope")
	error="";nodes=0
	var rebuilt:Variant=_pack(_encode_payload(candidate))
	if not error.is_empty() or JSON.stringify(rebuilt)!=env.payload:return _fail("v5_model_reencode")
	return {"ok":true,"model":candidate}

func _source_compare(rebuilt,g,depot:bool)->Dictionary:
	# Static and derived snapshots must correspond to the actual live
	# model, not merely form an independently valid geometry.
	if rebuilt.map.solid!=g.map.solid or rebuilt.map.static_solid!=g.map.static_solid or rebuilt.map.stock_mask!=g.map.stock_mask or rebuilt.map.stock_cover!=g.map.stock_cover or rebuilt.map.reclaimed!=g.map.reclaimed or rebuilt.map.seats!=g.map.seats or rebuilt.map.neutral!=g.map.neutral or rebuilt.map.pond_cells!=g.map.pond_cells or rebuilt.map.pond_centers!=g.map.pond_centers or rebuilt.map.artery_paths!=g.map.artery_paths or rebuilt.map.artery_cells!=g.map.artery_cells or rebuilt.map.district_cells!=g.map.district_cells or rebuilt.map.highland_cells!=g.map.highland_cells:return _fail("source_terrain_mismatch")
	if rebuilt.map.mirror_layout_id!=g.map.mirror_layout_id or rebuilt.settlement_profile!=g.settlement_profile or not _typed_scope(rebuilt) or not _typed_scope(g):return _fail("compact_v2_source_identity")
	if rebuilt.home_survey!=g.home_survey or rebuilt.home_sight_indices!=g.home_sight_indices or rebuilt.role_masks!=g.role_masks or rebuilt.flag_stock_cells!=g.flag_stock_cells or rebuilt.team_report!=g.team_report:return _fail("source_static_mismatch")
	if not g.deployment_dirty and rebuilt.deployment_reachable!=g.deployment_reachable:return _fail("source_deployment_mismatch")
	if depot and (rebuilt.development_profile!=g.development_profile or rebuilt.forward_depots!=g.forward_depots):return _fail("source_depot_mismatch")
	if rebuilt.role_masks.get("storehouse",[])!=rebuilt._storehouse_mask() or g.role_masks.get("storehouse",[])!=g._storehouse_mask():return _fail("v5_source_storehouse_mask")
	return {"ok":true}

# Base checks every site and derives the physical occupied union in its
# stock validator using the exact V5 site mask. Additional V5 fields/invariants.
func _validate_sites(g,d:Dictionary)->bool:
	if not super._validate_sites(g,d):return false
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

func _validate_actors(g,d:Dictionary,memberships:Dictionary)->bool:
	var groups:Array=d.groups
	var group_refs:Dictionary={}
	for cohort:Variant in groups:
		if not cohort is Dictionary or not _keys(cohort,["valid"]) or not cohort.valid is bool:return _bad("march_group")
	var dirs:Array=Match.Layout.HEX_DIRS if g.map.hex else Match.Layout.SQUARE_DIRS
	var expected_id:=1
	for id:Variant in d.people:
		if id!=expected_id or not id is int or not memberships.has(id):return _bad("actor_id_order")
		expected_id+=1
		var a:Variant=d.people[id]
		if not a is Dictionary or not _keys(a,["id","seat","kind","hp","pos","goal","path","cursor","pace","mode","cool","job","phase","work","cargo","material","attack"],["crop_origin","woodlot_origin","farm_contact","march_speed","checkpoint_march","repair_order","storehouse_drop"]+(["forward_depot_flag","forward_drop"] if g.forward_depot_enabled() else [])):return _bad("actor_schema")
		var owner:Array=memberships[id]
		if not _int_range(a.id,1,d.next_id-1) or not _int_range(a.seat,0,d.count-1) or a.id!=id or a.seat!=owner[0] or (a.kind=="worker")!=owner[1] or not a.kind is String:return _bad("actor_owner")
		var spec:Dictionary={} if a.kind=="worker" else g.unit_spec(a.kind)
		if a.kind!="worker" and spec.is_empty():return _bad("actor_kind")
		if not _number(a.hp,0,30.0 if a.kind=="worker" else spec.hp) or not _point(g,a.pos) or not _point(g,a.goal) or not _number(a.pace,0,100) or not _number(a.cool,0,2) or not _number(a.work,0,100) or not _int_range(a.cargo,0,Match.CHARTER_CROP_BUNDLE) or not _int_range(a.material,-1,2) or not _int_range(a.job,-1,maxi(d.sites.size(),d.stock.size())-1):return _bad("actor_values")
		if not a.path is Array or a.path.size()>g.map.width*g.map.width or not _int_range(a.cursor,0,a.path.size()) or not a.path.all(func(c):return _point(g,c)):return _bad("actor_path")
		if a.path.is_empty():
			if a.goal!=a.pos:return _bad("empty_path_goal")
		else:
			if a.goal!=a.path[-1] or (a.cursor>0 and a.pos!=a.path[a.cursor-1]) or (a.cursor==0 and not (a.path[0]-a.pos) in dirs):return _bad("path_cursor")
			for i:int in range(1,a.path.size()):
				if not (a.path[i]-a.path[i-1]) in dirs:return _bad("path_adjacency")
		if a.mode not in (["idle","move","gather","build","repair","attack","house_lost_delivery"]+(["depot_build"] if g.forward_depot_enabled() else [])) or a.phase not in ["seek","deliver"] or (a.cargo==0)!=(a.material==-1):return _bad("actor_mode")
		if a.kind!="worker" and (a.cargo>0 or a.mode in ["gather","build","repair","house_lost_delivery","depot_build"]):return _bad("troop_mode")
		if a.kind=="worker" and a.mode=="attack":return _bad("worker_attack")
		if a.mode=="gather" and not _index(a.job,d.stock):return _bad("gather_ref")
		if a.mode=="build":
			if not _index(a.job,d.sites):return _bad("build_ref")
			var s:Dictionary=d.sites[a.job]
			if s.owner!=a.seat or (a.hp>0 and d.players[a.seat].hp>0 and (s.builder!=id or s.done)):return _bad("build_owner")
		if a.mode=="house_lost_delivery" and a.cargo<=0:return _bad("lost_delivery")
		if a.has("farm_contact") and not _point(g,a.farm_contact):return _bad("farm_contact")
		if a.has("crop_origin"):
			if not _index(a.crop_origin,d.stock) or not d.stock[a.crop_origin].has("farm_site") or d.stock[a.crop_origin].farm_owner!=a.seat or a.cargo<=0 or a.material!=0:return _bad("cargo_crop")
		if a.has("woodlot_origin"):
			if not _index(a.woodlot_origin,d.stock) or not d.stock[a.woodlot_origin].has("woodlot_site") or d.stock[a.woodlot_origin].woodlot_owner!=a.seat or a.cargo<=0 or a.material!=1:return _bad("cargo_woodlot")
		if not a.attack is Dictionary:return _bad("attack_schema")
		if not a.attack.is_empty():
			var attack:Dictionary=a.attack
			if not _keys(attack,["kind","id"]):return _bad("attack_fields")
			match attack.kind:
				"unit":
					if not _int_range(attack.id,1,d.next_id-1) or not d.people.has(attack.id):return _bad("attack_unit")
				"keep":
					if not _int_range(attack.id,0,d.count-1):return _bad("attack_keep")
				"facility":
					if not _index(attack.id,d.sites):return _bad("attack_facility")
				"outpost":
					if not _index(attack.id,d.outposts):return _bad("attack_flag")
				_:return _bad("attack_kind")
		elif a.mode=="attack":return _bad("attack_missing")
		if a.has("repair_order"):
			var r:Variant=a.repair_order
			if not g.repair_enabled() or a.mode!="repair" or a.kind!="worker" or a.cargo!=0 or not r is Dictionary or not _keys(r,["kind","target","left"]) or not _int_range(r.left,1,Match.REPAIR_TICKS):return _bad("repair_schema")
			if r.kind=="keep":
				if not _int_range(r.target,0,d.count-1) or r.target!=a.seat or d.players[a.seat].hp<=0 or d.players[a.seat].hp>=Match.HOME_HP:return _bad("repair_keep")
			elif r.kind=="facility":
				if not _index(r.target,d.sites):return _bad("repair_site")
				var s:Dictionary=d.sites[r.target]
				if s.owner!=a.seat or (s.kind not in ["housing","farm","market","siege_workshop","watchtower","woodlot","storehouse"] and not g._combat_hall(s.kind)) or not s.done or s.hp<=0 or s.hp>=g._building_spec(s.kind).hp:return _bad("repair_target")
				if s.kind=="storehouse" and not a.goal in g.site_contact(s.kind,s.pos):return _bad("v5_storehouse_repair_goal")
			else:return _bad("repair_kind")
		elif a.mode=="repair":return _bad("repair_missing")
		if a.has("storehouse_drop") and not _validate_storehouse_marker(g,d,a):return false
		if a.has("checkpoint_march"):
			if not _index(a.checkpoint_march,groups) or not a.has("march_speed") or not _number(a.march_speed,1,10) or a.kind=="worker":return _bad("march_ref")
			var cohort:int=a.checkpoint_march
			if group_refs.has(cohort) and group_refs[cohort]!=[a.seat,a.march_speed]:return _bad("march_members")
			group_refs[cohort]=[a.seat,a.march_speed]
			a["march"]=groups[cohort];a.erase("checkpoint_march")
		elif a.has("march_speed"):return _bad("march_speed_without_group")
	if group_refs.size()!=groups.size():return _bad("unused_cohort")
	for i:int in d.sites.size():
		var s:Dictionary=d.sites[i]
		if s.builder>=0 and (not memberships.has(s.builder) or memberships[s.builder]!=[s.owner,true]):return _bad("site_builder")
		if s.kind=="storehouse" and s.hp>0. and not s.done and s.builder>=1:
			var builder:Dictionary=d.people[s.builder]
			if builder.hp>0. and (builder.mode!="build" or builder.job!=i or builder.cargo!=0 or builder.goal!=s.exit):return _bad("v5_storehouse_builder")
	# Live duplicate repair commitments never exist under ordinary commands.
	var reserved:Dictionary={}
	var marked_cargo:Dictionary={}
	for a:Dictionary in d.people.values():
		if a.has("storehouse_drop"):marked_cargo[a.job]=int(marked_cargo.get(a.job,0))+a.cargo
		if a.mode!="repair" or a.hp<=0 or d.players[a.seat].hp<=0:continue
		var job:Dictionary=a.repair_order
		var key:=":%d:%s:%d"%[a.seat,job.kind,job.target]
		if reserved.has(key):return _bad("duplicate_repair")
		reserved[key]=true
	for node:int in marked_cargo:
		var pile:Dictionary=d.stock[node]
		# Count ALL V5-marked cargo, including dead individuals, against
		# actual available production/depletion of that precise source.
		var maximum:int=int(pile.produced) if pile.has("farm_site") or pile.has("woodlot_site") else int(g.stock[node].left)-int(pile.left)
		if marked_cargo[node]>maximum:return _bad("v5_drop_source_ledger")
	return true

# A marker may legitimately be stale immediately after a later actor's
# real destruction or a paid obstruction. Current fog/path cost/HP is NOT
# a historical receipt. On the next actual tick the model recomputes/falls
# back. Keep loss explicitly removes the eliminated owner's markers.
func _validate_storehouse_marker(g,d:Dictionary,a:Dictionary)->bool:
	if a.kind!="worker" or a.mode!="gather" or a.phase!="deliver" or a.cargo<=0 or a.cargo>Match.GRAND_BUNDLE or d.players[a.seat].hp<=0. or not _index(a.storehouse_drop,d.sites) or not _index(a.job,d.stock):return _bad("v5_drop_marker_schema")
	var s:Dictionary=d.sites[a.storehouse_drop];var pile:Dictionary=d.stock[a.job]
	if s.kind!="storehouse" or s.owner!=a.seat or not s.done or not a.goal in g.site_contact("storehouse",s.pos) or pile.source!=-1 or pile.kind!=a.material or g.map.distance(s.pos-pile.pos)>StorehouseMatch.STOREHOUSE_SERVICE_RADIUS:return _bad("v5_drop_marker_route")
	if pile.has("farm_site"):
		if pile.farm_owner!=a.seat or a.get("crop_origin",-1)!=a.job or a.has("woodlot_origin"):return _bad("v5_drop_crop_provenance")
	elif pile.has("woodlot_site"):
		if pile.woodlot_owner!=a.seat or a.get("woodlot_origin",-1)!=a.job or a.has("crop_origin"):return _bad("v5_drop_woodlot_provenance")
	elif pile.owner!=a.seat or a.has("crop_origin") or a.has("woodlot_origin"):return _bad("v5_drop_finite_provenance")
	# An actual live finite source remains owned even if last bundle was
	# loaded; a destroyed farm/woodlot can become owner=-1 with origin.
	if pile.owner!=-1 and pile.owner!=a.seat:return _bad("v5_drop_source_owner")
	return true
