extends "res://frontier_compact_satellite_match_checkpoint.gd"
## Independent optional exact pocket-sight schema. Historical codecs untouched.
const Pocket=preload("res://frontier_current_timber_military_stance_match.gd")
const OpenMap=preload("res://frontier_v15_civic_crossroads_geometry.gd")
const POCKET_FORMAT="valley-crown-match-civic-crossroads-timber-stance-v1"
const POCKET_MODEL="24321265eada93d2fad584738bc2285c1ff9803d542f59e5270371c2e5b2c3fd"
const POCKET_GEOMETRY="069e68047125c57ee9dd2617f089ef75e8df406d793031b72ad38e04b4204aa1"
const POCKET_MAP="civic-crossroads-timber-stance-v1"
const POCKET_FOOTPRINT=SAT_FOOTPRINT+"-"+POCKET_MODEL+"-"+POCKET_GEOMETRY+"-01449172513babf5346fbe53d7122acf74007614afa4e6bd32a8fbd3653d7d99-8ab14c5aeeebca64e2d1bfe67a605326f6de1504076c4050ec66c6b368f067e3-cade9ea3192e398c2dc4e0167cef307e4de4596b99f6bcf3651db4025ca56c1f"
func _typed_scope(g)->bool:
	return g!=null and g.get_script()==Pocket and g.players.size()==4 and g.current_military_stance_scope() and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and g.storehouse_enabled() and g.doctrine_enabled() and g.map.get_script()==OpenMap and g.satellite_fields.size()==5*g.players.size()

func _ridge_sha(g)->String:
	var rows:Array=[]
	var keys:Array=g.map.crossroads_ridges.keys()
	keys.sort_custom(func(a,b):return a.x<b.x if a.x!=b.x else a.y<b.y)
	for c:Vector2i in keys:rows.append([c.x,c.y])
	return JSON.stringify(rows).sha256_text()

func _encode_payload(g)->Dictionary:
	var d:Dictionary=super._encode_payload(g)
	d["development"]=Pocket.OPEN_MODEL_PROFILE
	d["layout_variant"]=Pocket.STANCE_LAYOUT_VARIANT
	d["valley_layout"]=g.map.mirror_layout_id
	d["map_radius"]=g.map.radius
	d["roster_plan"]=g.roster_plan
	d["flag_local_sight"]=Pocket.FLAG_LOCAL_SIGHT
	d["civic_keep_cells"]=g.map.civic_keep_cells
	d["ridge_sha256"]=_ridge_sha(g)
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
	if not _keys(d,["players","people","stock","outposts","sites","blockers","reclaimed","groups","next_id","ticks","time","hold","winner","reason","handoff","deployment_dirty","count","economy","layout","resource","landscape","settlement","valley_layout","development","satellite_layout","satellite_records","satellite_masks","typed_paths","map_radius","roster_plan","flag_local_sight","civic_keep_cells","ridge_sha256","layout_variant"]):return _fail("satellite_model_fields")
	if d.layout_variant!=Pocket.STANCE_LAYOUT_VARIANT or not _int_range(d.count,4,4) or d.count!=4 or d.economy!="grand_estates_realm" or d.layout!="stronghold" or d.resource!="belt" or d.landscape!="plain" or d.settlement!=Match.VALLEY_COMPACT_HALL_COMBAT or d.development!=Pocket.OPEN_MODEL_PROFILE or d.valley_layout!=OpenMap.OPENLANDS_IDS.get(d.count,"") or d.satellite_layout!=Pocket.OPEN_MODEL_IDS.get(d.count,"")+"-fields":return _fail("satellite_setup_schema")
	var candidate:=Pocket.new()
	if not candidate.setup(d.count,"grand_estates_realm","stronghold","belt","plain",Match.VALLEY_COMPACT_HALL_COMBAT,0,Pocket.OPEN_MODEL_PROFILE,Pocket.OPEN_MODEL_IDS[d.count]):return _fail("crossroads_unsupported_setup")
	if candidate==null or not _typed_scope(candidate):return _fail("satellite_unsupported_setup")
	if d.map_radius!=candidate.map.radius or d.roster_plan!=candidate.roster_plan or d.flag_local_sight!=Pocket.FLAG_LOCAL_SIGHT or d.civic_keep_cells!=candidate.map.civic_keep_cells or not d.ridge_sha256 is String or d.ridge_sha256!=_ridge_sha(candidate):return _fail("pocket_exact_layout_or_local_sight")
	# Exact inherited validation calls the V5-specific site/actor additions.
	if not _validate(candidate,d):return _fail(error)
	# A Crossroads ridge is immutable, unlike temporary sites and depleted stocks.
	# No valid historical actor route, pose or foundation can intersect it.
	for actor:Dictionary in d.people.values():
		if candidate.map.crossroads_ridges.has(actor.pos) or candidate.map.crossroads_ridges.has(actor.goal) or actor.path.any(func(c):return candidate.map.crossroads_ridges.has(c)):return _fail("crossroads_actor_ridge")
	for site:Dictionary in d.sites:
		if candidate.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)).any(func(c):return candidate.map.crossroads_ridges.has(c)):return _fail("crossroads_site_ridge")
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
	if rebuilt.open_identity!=g.open_identity or rebuilt.roster_plan!=g.roster_plan or rebuilt.map.radius!=g.map.radius or rebuilt.map.width!=g.map.width or rebuilt.map.base_ring!=g.map.base_ring or rebuilt.map.inner_ring!=g.map.inner_ring or rebuilt.map.civic_keep_cells!=g.map.civic_keep_cells or rebuilt.map.crossroads_ridges!=g.map.crossroads_ridges:return _fail("regional_source_geometry")
	return {"ok":true}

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
		if not a is Dictionary or not _keys(a,["id","seat","kind","hp","pos","goal","path","cursor","pace","mode","cool","job","phase","work","cargo","material","attack"],["crop_origin","woodlot_origin","farm_contact","march_speed","checkpoint_march","repair_order","storehouse_drop","satellite_origin","military_stance"]+(["forward_depot_flag","forward_drop"] if g.forward_depot_enabled() else [])):return _bad("actor_schema")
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
		if a.has("military_stance") and not _validate_military_stance(g,d,a):return false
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
	return _satellite_actor_ledger(g,d)

## Independently typed addition only. Parent actor fields/refs/geometry stay exact.
func _validate_military_stance(g,d:Dictionary,a:Dictionary)->bool:
	var st:Variant=a.military_stance
	if not g.current_military_stance_scope() or d.count!=4 or a.kind not in ["spear","bow","horse","armour","siege_crew"] or a.cargo!=0 or a.job!=-1 or a.has("checkpoint_march") or a.has("march_speed") or a.has("repair_order"):return _bad("stance_owner_or_shape")
	if not st is Dictionary or not _keys(st,["kind","anchor","phase","target"]) or not st.kind is String or not st.phase is String or st.kind not in ["stop","defend"] or st.phase not in ["hold","pursue","return"] or not _point(g,st.anchor) or g.map.distance(st.anchor)>=g.map.radius or g.map.crossroads_ridges.has(st.anchor):return _bad("stance_fields")
	# Stale actual target and temporarily blocked route can exist between native
	# actor ticks. Persist them exactly; normal native tick rechecks current
	# physical visibility, life, allegiance and leash before movement/attack.
	if not st.target is Dictionary or st.target!=a.attack or (not st.target.is_empty() and not _keys(st.target,["kind","id"])):return _bad("stance_target")
	if not g._stance_inside(st.anchor,a.pos) or not g._stance_inside(st.anchor,a.goal) or a.path.size()>64 or not a.path.all(func(c):return g._stance_inside(st.anchor,c) and not g.map.crossroads_ridges.has(c)):return _bad("stance_leash")
	if st.kind=="stop":
		if st.phase!="hold" or a.pos!=st.anchor or a.goal!=a.pos or not a.path.is_empty() or a.cursor!=0 or a.pace!=0. or a.mode not in ["idle","attack"]:return _bad("stance_stop_motion")
		if (a.mode=="attack")!=(not st.target.is_empty()):return _bad("stance_stop_target")
	elif st.phase=="hold":
		if a.pos!=st.anchor or a.goal!=a.pos or not a.path.is_empty() or a.cursor!=0 or a.pace!=0. or a.mode!="idle" or not st.target.is_empty():return _bad("stance_defend_hold")
	elif st.phase=="pursue":
		if a.mode!="attack" or st.target.is_empty():return _bad("stance_defend_pursue")
	elif st.phase=="return":
		if a.mode not in ["idle","move"] or not st.target.is_empty() or (a.mode=="move" and a.goal!=st.anchor) or (a.mode=="idle" and (a.goal!=a.pos or not a.path.is_empty())):return _bad("stance_defend_return")
	return true
