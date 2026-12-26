extends "res://frontier_compact_satellite_match_checkpoint.gd"
## Independent optional exact pocket-sight schema. Historical codecs untouched.
const Pocket=preload("res://frontier_v23_crossroads_riverwood_match.gd")
const OpenMap=preload("res://frontier_v15_civic_crossroads_geometry.gd")
const POCKET_FORMAT="valley-crown-match-civic-crossroads-riverwood-v1"
const POCKET_MODEL="adaed91bf61016708463195683de4ba4a1a6b382c0a1d3a75c6db7e1a73884ce"
const POCKET_GEOMETRY="8b45bff085737946b16d177b6ebc749f164ceec87689072b32ad8c3f6edc0749"
const POCKET_MAP="civic-crossroads-riverwood-v1"
const POCKET_FOOTPRINT=SAT_FOOTPRINT+"-"+POCKET_MODEL+"-"+POCKET_GEOMETRY+"-01449172513babf5346fbe53d7122acf74007614afa4e6bd32a8fbd3653d7d99-8ab14c5aeeebca64e2d1bfe67a605326f6de1504076c4050ec66c6b368f067e3-cade9ea3192e398c2dc4e0167cef307e4de4596b99f6bcf3651db4025ca56c1f"
func _typed_scope(g)->bool:
	return g!=null and g.get_script()==Pocket and g.riverwood_enabled() and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and g.storehouse_enabled() and g.doctrine_enabled() and g.map.get_script()==OpenMap and g.satellite_fields.size()==5*g.players.size()

func _ridge_sha(g)->String:
	var rows:Array=[]
	var keys:Array=g.map.crossroads_ridges.keys()
	keys.sort_custom(func(a,b):return a.x<b.x if a.x!=b.x else a.y<b.y)
	for c:Vector2i in keys:rows.append([c.x,c.y])
	return JSON.stringify(rows).sha256_text()

func _encode_payload(g)->Dictionary:
	var d:Dictionary=super._encode_payload(g)
	d["development"]=Pocket.RIVER_PROFILE
	d["layout_variant"]=Pocket.RIVER_VARIANT
	d["valley_layout"]=g.map.mirror_layout_id
	d["map_radius"]=g.map.radius
	d["roster_plan"]=g.roster_plan
	d["flag_local_sight"]=Pocket.FLAG_LOCAL_SIGHT
	d["civic_keep_cells"]=g.map.civic_keep_cells
	d["ridge_sha256"]=_ridge_sha(g)
	d["riverwood_identity"]=g.riverwood_identity
	d["riverwood_receipt"]=g.riverwood_receipt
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
	if not _keys(d,["players","people","stock","outposts","sites","blockers","reclaimed","groups","next_id","ticks","time","hold","winner","reason","handoff","deployment_dirty","count","economy","layout","resource","landscape","settlement","valley_layout","development","satellite_layout","satellite_records","satellite_masks","typed_paths","map_radius","roster_plan","flag_local_sight","civic_keep_cells","ridge_sha256","layout_variant","riverwood_identity","riverwood_receipt"]):return _fail("satellite_model_fields")
	if d.layout_variant!=Pocket.RIVER_VARIANT or not _int_range(d.count,2,6) or d.count not in [2,4,6] or d.economy!="grand_estates_realm" or d.layout!="stronghold" or d.resource!="belt" or d.landscape!="plain" or d.settlement!=Match.VALLEY_COMPACT_HALL_COMBAT or d.development!=Pocket.RIVER_PROFILE or d.valley_layout!=OpenMap.OPENLANDS_IDS.get(d.count,"") or d.satellite_layout!=Pocket.OPEN_MODEL_IDS.get(d.count,"")+"-fields":return _fail("satellite_setup_schema")
	var candidate:=Pocket.new()
	if not candidate.setup(d.count,"grand_estates_realm","stronghold","belt","plain",Match.VALLEY_COMPACT_HALL_COMBAT,0,Pocket.RIVER_PROFILE,Pocket.RIVER_IDS[d.count]):return _fail("crossroads_unsupported_setup")
	if candidate==null or not _typed_scope(candidate):return _fail("satellite_unsupported_setup")
	if d.riverwood_identity!=candidate.riverwood_identity or d.riverwood_receipt!=candidate.riverwood_receipt or d.map_radius!=candidate.map.radius or d.roster_plan!=candidate.roster_plan or d.flag_local_sight!=Pocket.FLAG_LOCAL_SIGHT or d.civic_keep_cells!=candidate.map.civic_keep_cells or not d.ridge_sha256 is String or d.ridge_sha256!=_ridge_sha(candidate):return _fail("pocket_exact_layout_or_local_sight")
	# Exact inherited validation calls the V5-specific site/actor additions.
	if not _validate(candidate,d):return _fail(error)
	# A Crossroads ridge is immutable, unlike temporary sites and depleted stocks.
	# No valid historical actor route, pose or foundation can intersect it.
	for actor:Dictionary in d.people.values():
		if candidate.map.crossroads_ridges.has(actor.pos) or candidate.map.crossroads_ridges.has(actor.goal) or candidate.map.pond_cells.has(actor.pos) or candidate.map.pond_cells.has(actor.goal) or actor.path.any(func(c):return candidate.map.crossroads_ridges.has(c) or candidate.map.pond_cells.has(c)):return _fail("crossroads_actor_ridge")
	for site:Dictionary in d.sites:
		if candidate.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)).any(func(c):return candidate.map.crossroads_ridges.has(c) or candidate.map.pond_cells.has(c)):return _fail("crossroads_site_ridge")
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
	if rebuilt.riverwood_identity!=g.riverwood_identity or rebuilt.riverwood_receipt!=g.riverwood_receipt or rebuilt.open_identity!=g.open_identity or rebuilt.roster_plan!=g.roster_plan or rebuilt.map.radius!=g.map.radius or rebuilt.map.width!=g.map.width or rebuilt.map.base_ring!=g.map.base_ring or rebuilt.map.inner_ring!=g.map.inner_ring or rebuilt.map.civic_keep_cells!=g.map.civic_keep_cells or rebuilt.map.crossroads_ridges!=g.map.crossroads_ridges:return _fail("regional_source_geometry")
	return {"ok":true}
