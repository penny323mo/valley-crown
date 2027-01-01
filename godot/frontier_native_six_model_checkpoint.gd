extends "res://frontier_compact_satellite_match_checkpoint.gd"
## Native-only 6P R102 model checkpoint. No session/view/slot admission.
## R218 and all historical exact model identities are rejected.
const Pocket=preload("res://frontier_v45_civic_parallel_fronts_match_candidate.gd")
const OpenMap=preload("res://frontier_v45_civic_parallel_fronts_geometry_candidate.gd")
const POCKET_FORMAT="valley-crown-match-native-parallel-r102-6p-v1"
const POCKET_MODEL="v102_parallel_fronts_equal_neutral_model_v1"
const POCKET_GEOMETRY="c7fa574901421f4dfe15f4d37d30956362c8204cd01a8dc6625680ec69c441c2"
const POCKET_MAP="v102_parallel_fronts_equal_neutral_geometry_v1"
const POCKET_FOOTPRINT=SAT_FOOTPRINT+"-native-r102-model-v1-"+POCKET_MODEL+"-"+POCKET_GEOMETRY
# Private prototype: constructor-selected immutable identity, not inferred
# from payload, model or filesystem. No title/session/slot admission here.
const LARGE_FORMAT="valley-crown-match-native-large-six-389-v1"
const LARGE_FOOTPRINT=SAT_FOOTPRINT+"-native-large-six-389-v1-"+Pocket.LARGE_MODEL_ID+"-"+OpenMap.LARGE_MANIFEST_SHA
var _large_profile:=false
func _init(large_profile:bool=false):
	_large_profile=large_profile
func _native_gate()->bool:
	return not OS.has_feature("web") and (Pocket.large_save_native_requested() if _large_profile else OS.get_cmdline_user_args().is_empty())
func _wire_format()->String:return LARGE_FORMAT if _large_profile else POCKET_FORMAT
func _wire_model()->String:return Pocket.LARGE_MODEL_ID if _large_profile else POCKET_MODEL
func _wire_map()->String:return OpenMap.LARGE_ID if _large_profile else POCKET_MAP
func _wire_footprint()->String:return LARGE_FOOTPRINT if _large_profile else POCKET_FOOTPRINT
func _wire_development()->String:return Pocket.LARGE_MODEL_PROFILE if _large_profile else Pocket.PARALLEL_MODEL_PROFILE
func _wire_radius()->int:return 194 if _large_profile else 168
func _wire_width()->int:return 389 if _large_profile else 337
func _typed_scope(g)->bool:
	# Guarded march and R401 research are admitted only on ordinary native
	# R102 routes. A large checkpoint may never silently carry or discard
	# state for commands that this separate 389 route cannot issue.
	if _large_profile and g!=null and (not g.r_guard_advance.is_empty() or not g.r401_research_tiers.is_empty() or not g.r401_research_jobs.is_empty()):return false
	return _native_gate() and g!=null and g.players.size()==6 and g.get_script()==Pocket and g.open_identity==_wire_model() and g.map.mirror_layout_id==_wire_map() and g.map.width==_wire_width() and g.map.radius==_wire_radius() and (not _large_profile or g.large_identity()) and g.map.hex and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and g.storehouse_enabled() and g.doctrine_enabled() and g.map.get_script()==OpenMap and g.satellite_fields.size()==Pocket.NEUTRAL_NODES

func _ridge_sha(g)->String:
	var rows:Array=[]
	var keys:Array=g.map.crossroads_ridges.keys()
	keys.sort_custom(func(a,b):return a.x<b.x if a.x!=b.x else a.y<b.y)
	for c:Vector2i in keys:rows.append([c.x,c.y])
	return JSON.stringify(rows).sha256_text()

func _encode_payload(g)->Dictionary:
	var d:Dictionary=super._encode_payload(g)
	d["development"]=_wire_development()
	d["layout_variant"]=_wire_map()
	d["valley_layout"]=g.map.mirror_layout_id
	d["map_radius"]=g.map.radius
	d["roster_plan"]=g.roster_plan
	d["flag_local_sight"]=Pocket.FLAG_LOCAL_SIGHT
	d["civic_keep_cells"]=g.map.civic_keep_cells
	d["ridge_sha256"]=_ridge_sha(g)
	# Empty-state V1 checkpoints retain their exact old canonical payload.
	if not g.r401_research_tiers.is_empty() or not g.r401_research_jobs.is_empty():
		d["research_r401"]={"tiers":g.r401_research_tiers,"jobs":g.r401_research_jobs}
	if not g.r_guard_advance.is_empty():d["guard_advance_v1"]=g.r_guard_advance
	return d

func _save_model(g,tx)->Dictionary:
	if tx!=null or not Valley.STORAGE_READY or not _typed_scope(g):return _fail("satellite_exact_model_scope")
	error="";nodes=0
	var packed:Variant=_pack(_encode_payload(g))
	if not error.is_empty():return _fail(error)
	var payload:=JSON.stringify(packed)
	var text:=JSON.stringify({"format":_wire_format(),"model":_wire_model(),"map":_wire_map(),"footprint":_wire_footprint(),"payload":payload,"sha256":payload.sha256_text()})
	if text.to_utf8_buffer().size()>MAX_TEXT:return _fail("satellite_size")
	var checked:Dictionary=restore_model(text)
	if not checked.ok:return _fail("satellite_source_"+checked.error)
	var same:Dictionary=_source_compare(checked.model,g,false)
	if not same.ok:return same
	return {"ok":true,"text":text}

func _reuse_saved_model(text:String,tx)->Dictionary:
	return _fail("satellite_no_transaction")

func restore_model(text:String)->Dictionary:
	if not Valley.STORAGE_READY or not _native_gate():return _fail("r102_native_gate")
	error="";nodes=0
	if not _json_safe(text,4):return _fail("satellite_envelope_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("satellite_envelope_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","model","map","footprint","payload","sha256"]) or env.format!=_wire_format() or env.model!=_wire_model() or env.map!=_wire_map() or env.footprint!=_wire_footprint():return _fail("satellite_exact_version")
	if not env.payload is String or not env.sha256 is String or env.payload.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("satellite_envelope_canonical")
	if not _json_safe(env.payload,MAX_DEPTH*3) or parser.parse(env.payload)!=OK or JSON.stringify(parser.data)!=env.payload:return _fail("satellite_payload_canonical")
	var d:Variant=_unpack(parser.data)
	if not error.is_empty() or not d is Dictionary:return _fail("satellite_payload_schema")
	if not _keys(d,["players","people","stock","outposts","sites","blockers","reclaimed","groups","next_id","ticks","time","hold","winner","reason","handoff","deployment_dirty","count","economy","layout","resource","landscape","settlement","valley_layout","development","satellite_layout","satellite_records","satellite_masks","typed_paths","map_radius","roster_plan","flag_local_sight","civic_keep_cells","ridge_sha256","layout_variant"],["research_r401","guard_advance_v1"]):return _fail("satellite_model_fields")
	if _large_profile and (d.has("guard_advance_v1") or d.has("research_r401")):return _fail("large_native_unadmitted_optional_state")
	if d.layout_variant!=_wire_map() or not _int_range(d.count,2,6) or d.count!=6 or d.economy!="grand_estates_realm" or d.layout!="stronghold" or d.resource!="belt" or d.landscape!="plain" or d.settlement!=Match.VALLEY_COMPACT_HALL_COMBAT or d.development!=_wire_development() or d.valley_layout!=_wire_map() or d.satellite_layout!=_wire_model()+"-fields":return _fail("satellite_setup_schema")
	var candidate:=Pocket.new()
	if not candidate.setup(d.count,"grand_estates_realm","stronghold","belt","plain",Match.VALLEY_COMPACT_HALL_COMBAT,0,_wire_development(),_wire_model()):return _fail("crossroads_unsupported_setup")
	if candidate==null or not _typed_scope(candidate):return _fail("satellite_unsupported_setup")
	if d.map_radius!=candidate.map.radius or d.roster_plan!=candidate.roster_plan or d.flag_local_sight!=Pocket.FLAG_LOCAL_SIGHT or d.civic_keep_cells!=candidate.map.civic_keep_cells or not d.ridge_sha256 is String or d.ridge_sha256!=_ridge_sha(candidate):return _fail("pocket_exact_layout_or_local_sight")
	# Exact inherited validation calls the V5-specific site/actor additions.
	if not _validate(candidate,d):return _fail(error)
	if d.has("research_r401") and not _r401_validate_research(candidate,d):return _fail(error)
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
	if d.has("research_r401"):
		candidate.r401_research_tiers=d.research_r401.tiers
		candidate.r401_research_jobs=d.research_r401.jobs
	if d.has("guard_advance_v1"):
		if not candidate.r_guard_advance_saved_valid(d.guard_advance_v1):return _fail("r_guard_advance_schema")
		candidate.r_guard_advance=d.guard_advance_v1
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
	if rebuilt.r_guard_advance!=g.r_guard_advance:return _fail("r_guard_advance_source")
	if rebuilt.r401_research_tiers!=g.r401_research_tiers or rebuilt.r401_research_jobs!=g.r401_research_jobs:return _fail("r401_source_research")
	if rebuilt.open_identity!=g.open_identity or rebuilt.roster_plan!=g.roster_plan or rebuilt.map.radius!=g.map.radius or rebuilt.map.width!=g.map.width or rebuilt.map.base_ring!=g.map.base_ring or rebuilt.map.inner_ring!=g.map.inner_ring or rebuilt.map.civic_keep_cells!=g.map.civic_keep_cells or rebuilt.map.crossroads_ridges!=g.map.crossroads_ridges:return _fail("r102_source_geometry")
	if rebuilt.map.seats!=g.map.seats or rebuilt.map.neutral!=g.map.neutral or rebuilt.map.home_muster_cells!=g.map.home_muster_cells or rebuilt.map.opening_roster!=g.map.opening_roster or rebuilt.map.artery_paths!=g.map.artery_paths or rebuilt.map.neutral_stock_rows!=g.map.neutral_stock_rows:return _fail("r102_authored_layout")
	return {"ok":true}


# The optional payload is canonical only when nonempty. Strictly validate
# branch, age, tier sequence, paid job's actual hall and native timer.
func _r401_validate_research(g,d:Dictionary)->bool:
	var r:Variant=d.research_r401
	if not r is Dictionary or not _keys(r,["tiers","jobs"]) or not r.tiers is Dictionary or not r.jobs is Dictionary or (r.tiers.is_empty() and r.jobs.is_empty()) or r.tiers.size()>6 or r.jobs.size()>6:return _bad("r401_research_fields")
	for seat:Variant in r.tiers:
		var tiers:Variant=r.tiers[seat]
		if not _int_range(seat,0,5) or not tiers is Dictionary or tiers.is_empty() or tiers.size()>2:return _bad("r401_research_tiers")
		for branch:Variant in tiers:
			if not branch is String or not g.R401_RESEARCH.has(branch) or not _int_range(tiers[branch],1,2) or d.players[seat].age<tiers[branch]+1:return _bad("r401_research_level")
	for seat:Variant in r.jobs:
		var job:Variant=r.jobs[seat]
		if not _int_range(seat,0,5) or not job is Dictionary or not _keys(job,["branch","tier","facility","ready_tick"]) or not job.branch is String or not g.R401_RESEARCH.has(job.branch) or not _int_range(job.tier,1,2):return _bad("r401_research_job")
		var tiers:Dictionary=r.tiers.get(seat,{})
		if job.tier!=int(tiers.get(job.branch,0))+1 or d.players[seat].age<job.tier+1 or not _index(job.facility,d.sites):return _bad("r401_research_sequence")
		var spec:Dictionary=g.R401_RESEARCH[job.branch]
		var hall:Dictionary=d.sites[job.facility]
		if hall.owner!=seat or hall.kind!=spec.facility or not hall.done or not _int_range(job.ready_tick,d.ticks+1,d.ticks+int(spec.ticks[job.tier-1])):return _bad("r401_research_timer")
	return true
