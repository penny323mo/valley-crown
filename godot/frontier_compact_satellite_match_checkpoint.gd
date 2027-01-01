extends "res://frontier_compact_v7_fortified_match_checkpoint.gd"
## Separate private satellite-model protocol. No old session, controller,
## slot, map/Gate or actor validators modified. No witness/fast path.
const SatelliteMatch=preload("res://frontier_compact_satellite_match.gd")
const Geometry=preload("res://frontier_satellite_geometry_contract.gd")
const SAT_FORMAT="valley-crown-match-compact-satellite-layout-v1"
const SAT_MODEL="647efdb4b2992032d90ba898d3c2ba2863053014988a3d2e95c23b1920d39ed2"
const SAT_GEOMETRY="61d72eec3e57908ae1b27d1415db9f74f9deef0167f8799d7b4e4703d4d0810a"
const SAT_PARENT="31637bd2557dbb3e340c7511b655c33d1e8f68de5ca6e9cabad47eb925cd0473"
const SAT_MAP="satellite-frontier-layout-v1"
const SAT_FOOTPRINT=V7_FOOTPRINT+"-"+SAT_MODEL+"-"+SAT_GEOMETRY+"-"+SAT_PARENT
const SAT_DEVELOPMENT=SatelliteMatch.SATELLITE_PROFILE

func _typed_scope(g)->bool:
	return g is SatelliteMatch and g.get_script()==SatelliteMatch and g.satellite_enabled() and g.storehouse_enabled() and g.doctrine_enabled() and not Valley.valid_model(g)

func _pack(v:Variant,depth:int=0)->Variant:
	if v is StringName and str(v)=="satellite_origin":
		if not _budget(depth):return null
		return ["n","satellite_origin"]
	return super._pack(v,depth)

func _unpack(v:Variant,depth:int=0)->Variant:
	if v is Array and v.size()==2 and v[0] is String and v[0]=="n" and v[1] is String and v[1]=="satellite_origin":
		if not _budget(depth):return null
		return StringName("satellite_origin")
	return super._unpack(v,depth)

func _satellite_records(g)->Array:
	var rows:Array=[]
	for id:int in g.satellite_fields:
		rows.append({"id":id,"field":g.satellite_fields[id],"contacts":g.satellite_contacts(id)})
	return rows

func _satellite_masks(g)->Dictionary:
	var masks:Dictionary={}
	for id:int in g.satellite_fields:
		var center:Vector2i=g.satellite_fields[id].center
		masks[id]=g.map.stock_mask.get(center,[])
	return masks

func _typed_paths(g)->Array:
	var ids:Array=[]
	for id:int in g.people:
		if g.people[id].path.is_typed():ids.append(id)
	ids.sort()
	return ids

func _path_ids(people:Dictionary)->Array:
	var ids:Array=[]
	for id:int in people:
		if not people[id].path.is_empty():ids.append(id)
	ids.sort()
	return ids

func _encode_payload(g)->Dictionary:
	var data:Dictionary=super._encode_payload(g)
	data["development"]=SAT_DEVELOPMENT
	data["satellite_layout"]=g.satellite_layout_identity
	data["satellite_records"]=_satellite_records(g)
	data["satellite_masks"]=_satellite_masks(g)
	data["typed_paths"]=_typed_paths(g)
	return data

func _source_compare(rebuilt,g,depot:bool)->Dictionary:
	var parent:Dictionary=super._source_compare(rebuilt,g,depot)
	if not parent.ok:return parent
	if rebuilt.satellite_layout_identity!=g.satellite_layout_identity or rebuilt.satellite_fields!=g.satellite_fields or _satellite_records(rebuilt)!=_satellite_records(g) or _satellite_masks(rebuilt)!=_satellite_masks(g) or _typed_paths(rebuilt)!=_typed_paths(g):return _fail("satellite_source_static")
	if not _typed_paths(g).all(func(id):return g.people[id].path.get_typed_builtin()==TYPE_VECTOR2I):return _fail("satellite_path_type")
	return {"ok":true}

func _save_model(g,tx)->Dictionary:
	if tx!=null or not Valley.STORAGE_READY or not _typed_scope(g):return _fail("satellite_exact_model_scope")
	error="";nodes=0
	var packed:Variant=_pack(_encode_payload(g))
	if not error.is_empty():return _fail(error)
	var payload:=JSON.stringify(packed)
	var text:=JSON.stringify({"format":SAT_FORMAT,"model":SAT_MODEL,"map":SAT_MAP,"footprint":SAT_FOOTPRINT,"payload":payload,"sha256":payload.sha256_text()})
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
	if not env is Dictionary or not _keys(env,["format","model","map","footprint","payload","sha256"]) or env.format!=SAT_FORMAT or env.model!=SAT_MODEL or env.map!=SAT_MAP or env.footprint!=SAT_FOOTPRINT:return _fail("satellite_exact_version")
	if not env.payload is String or not env.sha256 is String or env.payload.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("satellite_envelope_canonical")
	if not _json_safe(env.payload,MAX_DEPTH*3) or parser.parse(env.payload)!=OK or JSON.stringify(parser.data)!=env.payload:return _fail("satellite_payload_canonical")
	var d:Variant=_unpack(parser.data)
	if not error.is_empty() or not d is Dictionary:return _fail("satellite_payload_schema")
	if not _keys(d,["players","people","stock","outposts","sites","blockers","reclaimed","groups","next_id","ticks","time","hold","winner","reason","handoff","deployment_dirty","count","economy","layout","resource","landscape","settlement","valley_layout","development","satellite_layout","satellite_records","satellite_masks","typed_paths"]):return _fail("satellite_model_fields")
	if not _int_range(d.count,2,6) or d.count not in [2,4,6] or d.economy!="grand_estates_realm" or d.layout!="stronghold" or d.resource!="belt" or d.landscape!="plain" or d.settlement!=Match.VALLEY_COMPACT_HALL_COMBAT or d.development!=SAT_DEVELOPMENT or d.valley_layout!=Geometry.ORIGINAL.get(d.count,"") or d.satellite_layout!=Geometry.IDENTITIES.get(d.count,""):return _fail("satellite_setup_schema")
	var candidate:=SatelliteMatch.new()
	if not candidate.setup(d.count,d.economy,d.layout,d.resource,d.landscape,d.settlement,0,SAT_DEVELOPMENT,d.satellite_layout) or not _typed_scope(candidate):return _fail("satellite_unsupported_setup")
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


# Pre-release only candidate-private finite masks, before inherited exact
# reclaimed/blocker reconstruction. Old stock validation still runs fully,
# including static identities and owner reciprocity. No input mask is applied.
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
	if not super._validate_stock(g,d):return false
	return true

# Stale seek/delivery routes can survive a later actor's flag loss, contest
# or obstruction until their next tick. Do not pretend historical owner/
# visibility is today's owner/visibility. Current ownership reciprocity
# already validated by the inherited complete stock/outpost checks.
func _satellite_actor_ledger(g,d:Dictionary)->bool:
	var carried:Dictionary={}
	var partial:Dictionary={}
	var reserved:Dictionary={}
	for a:Dictionary in d.people.values():
		var satellite_job:bool=g.satellite_fields.has(a.job)
		if a.mode=="gather" and satellite_job:
			if a.kind!="worker":return _bad("satellite_gather_worker")
			if a.phase=="seek":
				if a.cargo!=0 or not a.goal in g.satellite_contacts(a.job):return _bad("satellite_contact")
				if a.hp>0. and d.players[a.seat].hp>0.:
					var key:=str([a.seat,a.job,a.goal])
					if reserved.has(key):return _bad("satellite_duplicate_contact")
					reserved[key]=true
			elif a.cargo<=0 or a.get("satellite_origin",-1)!=a.job:return _bad("satellite_missing_origin")
		if not a.has("satellite_origin"):continue
		var origin:Variant=a.satellite_origin
		if not origin is int or not g.satellite_fields.has(origin) or a.kind!="worker" or a.mode!="gather" or a.phase!="deliver" or a.job!=origin or a.cargo<=0 or a.cargo>Match.GRAND_BUNDLE or a.material!=d.stock[origin].kind or a.has("crop_origin") or a.has("woodlot_origin") or a.has("storehouse_drop"):return _bad("satellite_cargo_origin")
		var pile:Dictionary=d.stock[origin]
		var field:Dictionary=g.satellite_fields[origin]
		if a.goal not in [d.outposts[field.proposed_outer_flag].pos,d.players[a.seat].entry,a.pos]:return _bad("satellite_delivery_goal")
		if a.cargo!=Match.GRAND_BUNDLE:
			if pile.left!=0 or a.cargo!=field.amount%Match.GRAND_BUNDLE or partial.has(origin):return _bad("satellite_partial_bundle")
			partial[origin]=true
		carried[origin]=int(carried.get(origin,0))+a.cargo
		if carried[origin]>field.amount-pile.left:return _bad("satellite_carried_depletion")
	return true

# Exact legacy V5 actor validation body with only satellite_origin added
# to optional keys and the isolated satellite constraints at the end.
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
		if not a is Dictionary or not _keys(a,["id","seat","kind","hp","pos","goal","path","cursor","pace","mode","cool","job","phase","work","cargo","material","attack"],["crop_origin","woodlot_origin","farm_contact","march_speed","checkpoint_march","repair_order","storehouse_drop","satellite_origin"]+(["forward_depot_flag","forward_drop"] if g.forward_depot_enabled() else [])):return _bad("actor_schema")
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
				var fort:bool=g.has_method("r414_fort_repair_kind") and g.r414_fort_repair_kind(s.kind)
				if s.owner!=a.seat or (s.kind not in ["housing","farm","market","siege_workshop","watchtower","woodlot","storehouse"] and not g._combat_hall(s.kind) and not fort) or not s.done or s.hp<=0 or s.hp>=g._building_spec(s.kind).hp:return _bad("repair_target")
				if fort and not a.goal in g.site_contact(s.kind,s.pos):return _bad("r414_fort_repair_goal")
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
	return _satellite_actor_ledger(g,d)

