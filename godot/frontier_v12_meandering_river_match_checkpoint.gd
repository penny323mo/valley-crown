extends "res://frontier_compact_satellite_match_checkpoint.gd"
## Independent optional exact pocket-sight schema. Historical codecs untouched.
const Pocket=preload("res://frontier_v12_meandering_river_match.gd")
const POCKET_FORMAT="valley-crown-match-meandering-river-lab-v1"
const POCKET_MODEL="de0e05cda575174d36834503c5f4d05e8307cf5dee21f086279580dc5f81deac"
const POCKET_GEOMETRY="faa609aab23468bcb413d6c3dd082bbbbacc001bdc63fb87fa3fd5d8b7b58f17"
const POCKET_MAP="meandering-river-lab-v1"
const POCKET_FOOTPRINT=SAT_FOOTPRINT+"-"+POCKET_MODEL+"-"+POCKET_GEOMETRY
func _typed_scope(g)->bool:
	return g!=null and g.get_script()==Pocket and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and g.storehouse_enabled() and g.doctrine_enabled() and g.exact_river_map() and g.satellite_fields.size()==5*g.players.size()

func _encode_payload(g)->Dictionary:
	var d:Dictionary=super._encode_payload(g)
	d["development"]=Pocket.RIVER_MODEL_PROFILE
	d["valley_layout"]=g.map.mirror_layout_id
	d["map_radius"]=g.map.radius
	d["roster_plan"]=g.roster_plan
	d["flag_local_sight"]=Pocket.FLAG_LOCAL_SIGHT
	d["river_fingerprint"]=g.river_fingerprint()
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
	if not _keys(d,["players","people","stock","outposts","sites","blockers","reclaimed","groups","next_id","ticks","time","hold","winner","reason","handoff","deployment_dirty","count","economy","layout","resource","landscape","settlement","valley_layout","development","satellite_layout","satellite_records","satellite_masks","typed_paths","map_radius","roster_plan","flag_local_sight","river_fingerprint"]):return _fail("satellite_model_fields")
	if not _int_range(d.count,2,6) or d.count not in [2,4,6] or d.economy!="grand_estates_realm" or d.layout!="stronghold" or d.resource!="belt" or d.landscape!=Pocket.RIVER_LANDSCAPE or d.settlement!=Match.VALLEY_COMPACT_HALL_COMBAT or d.development!=Pocket.RIVER_MODEL_PROFILE or d.valley_layout!=Pocket.RIVER_MAP_IDS.get(d.count,"") or d.satellite_layout!=Pocket.RIVER_MODEL_IDS.get(d.count,"")+"-fields":return _fail("satellite_setup_schema")
	var candidate:=Pocket.new()
	if not candidate.setup(d.count,d.economy,d.layout,d.resource,d.landscape,d.settlement,0,Pocket.RIVER_MODEL_PROFILE,Pocket.RIVER_MODEL_IDS[d.count]) or not _typed_scope(candidate):return _fail("satellite_unsupported_setup")
	if d.map_radius!=candidate.map.radius or d.roster_plan!=candidate.roster_plan or d.flag_local_sight!=Pocket.FLAG_LOCAL_SIGHT or d.river_fingerprint!=candidate.river_fingerprint() or d.river_fingerprint!=candidate.river_bootstrap_sha:return _fail("pocket_exact_layout_or_local_sight")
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
	if rebuilt.open_identity!=g.open_identity or rebuilt.roster_plan!=g.roster_plan or rebuilt.map.radius!=g.map.radius or rebuilt.map.width!=g.map.width or rebuilt.map.base_ring!=g.map.base_ring or rebuilt.map.inner_ring!=g.map.inner_ring or rebuilt.river_fingerprint()!=g.river_fingerprint() or rebuilt.river_bootstrap_sha!=g.river_bootstrap_sha:return _fail("regional_source_geometry")
	return {"ok":true}

# Only additional permanent water/deck invariants. Existing live mutable
# obstacles can still invalidate a stale route normally, but a path through
# immutable river water was never lawful on this map.
func _validate(g,d:Dictionary)->bool:
	if not super._validate(g,d):return false
	for a:Dictionary in d.people.values():
		if g.map.river_blocked.has(a.pos) or g.map.river_blocked.has(a.goal) or a.path.any(func(p):return g.map.river_blocked.has(p)):return _bad("river_permanent_water_actor")
	for p:Vector2i in d.reclaimed:
		if g.map.river_blocked.has(p) or g.map.bridge_cells.has(p):return _bad("river_permanent_water_reclaimed")
	for site:Dictionary in d.sites:
		for p:Vector2i in g.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)):
			if g.map.river_blocked.has(p) or g.map.bridge_cells.has(p):return _bad("river_permanent_deck_or_water_site")
	return true
