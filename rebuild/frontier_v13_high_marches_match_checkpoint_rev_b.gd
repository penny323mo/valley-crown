extends "res://frontier_compact_satellite_match_checkpoint.gd"
## Independent optional exact pocket-sight schema. Historical codecs untouched.
const Pocket=preload("res://frontier_v13_high_marches_match_rev_b.gd")
const OpenMap=preload("res://frontier_v13_high_marches_geometry_rev_b.gd")
const POCKET_FORMAT="valley-crown-match-high-marches-v2"
const POCKET_MODEL="37dd31191e21b0ee47d80732dd8d0c96bdf288ef9f55303734881d8f50afca73"
const POCKET_GEOMETRY="a7dfba2fb04158f7ec75e2afe0ef1d417a09f2162bc37012b4af6466912ad103"
const POCKET_MAP="high-marches-6p-v2"
const POCKET_FOOTPRINT=SAT_FOOTPRINT+"-"+POCKET_MODEL+"-"+POCKET_GEOMETRY+"-be07021e7d89a87d3f77d92185e571a6b7402daa66cc78cbc5fd8d7cba151904-7d110c06de342eef156d3bb8c7f65e9560eb6ce4e64ef4031bbc45a4191edddd"
func _typed_scope(g)->bool:
	return g!=null and g.get_script()==Pocket and g.players.size()==6 and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and g.storehouse_enabled() and g.doctrine_enabled() and g.map.get_script()==OpenMap and g.satellite_fields.size()==5*g.players.size()

func _encode_payload(g)->Dictionary:
	var d:Dictionary=super._encode_payload(g)
	d["development"]=Pocket.OPEN_MODEL_PROFILE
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
	if not _int_range(d.count,2,6) or d.count!=6 or d.economy!="grand_estates_realm" or d.layout!="stronghold" or d.resource!="belt" or d.landscape!="plain" or d.settlement!=Match.VALLEY_COMPACT_HALL_COMBAT or d.development!=Pocket.OPEN_MODEL_PROFILE or d.valley_layout!=OpenMap.OPENLANDS_IDS.get(d.count,"") or d.satellite_layout!=Pocket.OPEN_MODEL_IDS.get(d.count,"")+"-fields":return _fail("satellite_setup_schema")
	var candidate:=Pocket.new()
	if not candidate.setup(d.count,d.economy,d.layout,d.resource,d.landscape,d.settlement,0,Pocket.OPEN_MODEL_PROFILE,Pocket.OPEN_MODEL_IDS[d.count]) or not _typed_scope(candidate):return _fail("satellite_unsupported_setup")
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
