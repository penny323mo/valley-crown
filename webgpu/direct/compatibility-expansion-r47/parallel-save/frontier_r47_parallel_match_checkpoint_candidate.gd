extends "res://frontier_v36_civic_crossroads_food_access_match_checkpoint.gd"
## Pure in-memory candidate codec. Never opens a slot, invokes a view, or
## accepts historical envelopes. Existing parent validators are reused after
## exact new identity/static geometry validation, not weakened.
const ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Pinned=preload("res://frontier_r47_parallel_save_source_pins.gd")
const ParallelModel=preload("res://frontier_v45_civic_parallel_fronts_match_candidate.gd")
const ParallelGeometry=preload("res://frontier_v45_civic_parallel_fronts_geometry_candidate.gd")
const PARALLEL_FORMAT="valley-crown-match-civic-parallel-fronts-6p-candidate-v1"
const PARALLEL_FIELDS=["players","people","stock","outposts","sites","blockers","reclaimed","groups","next_id","ticks","time","hold","winner","reason","handoff","deployment_dirty","count","economy","layout","resource","landscape","settlement","valley_layout","development","satellite_layout","satellite_records","satellite_masks","typed_paths","map_radius","roster_plan","flag_local_sight","civic_keep_cells","ridge_sha256","layout_variant","manifest_sha256","source_bundle_sha256","opening_roster","home_muster_cells","neutral_stock_rows"]

func _typed_scope(g)->bool:
	if not ParallelScope.model(g) or not g.storehouse_enabled() or not g.doctrine_enabled() or g.forward_depot_enabled():return false
	return g.map.get_script()==ParallelGeometry and g.map.mirror_layout_id==ParallelGeometry.CANDIDATE_ID and not g.map.mirror_team_layout() and not g.map.team_symmetry_layout() and not Valley.valid_model(g) and g.satellite_layout_identity==ParallelModel.PARALLEL_MODEL_ID+"-fields" and g.satellite_fields.size()==ParallelModel.NEUTRAL_NODES and g.map.neutral_stock_rows.size()==ParallelModel.NEUTRAL_NODES and g.map.opening_roster.size()==6 and g.map.home_muster_cells.size()==6

func _encode_payload(g)->Dictionary:
	var d:Dictionary=super._encode_payload(g)
	# Parent codec descriptors are intentionally replaced, never accepted as alias.
	d["development"]=ParallelModel.PARALLEL_MODEL_PROFILE
	d["layout_variant"]=ParallelModel.PARALLEL_MODEL_ID
	d["valley_layout"]=ParallelGeometry.CANDIDATE_ID
	d["manifest_sha256"]=Pinned.MANIFEST_SHA256
	d["source_bundle_sha256"]=Pinned.SOURCE_BUNDLE_SHA256
	d["opening_roster"]=g.map.opening_roster
	d["home_muster_cells"]=g.map.home_muster_cells
	d["neutral_stock_rows"]=g.map.neutral_stock_rows
	return d

func _encode_model_wire(g)->Dictionary:
	# Internal text only, not a qualified save until validated and re-encoded.
	if not Valley.STORAGE_READY or not _typed_scope(g) or g.home_food_handoff_seat!=0:return _fail("parallel_model_scope")
	if _typed_paths(g)!=_path_ids(g.people) or not _typed_paths(g).all(func(id):return g.people[id].path.get_typed_builtin()==TYPE_VECTOR2I):return _fail("parallel_model_path_types")
	error="";nodes=0
	var packed:Variant=_pack(_encode_payload(g))
	if not error.is_empty():return _fail(error)
	var payload:=JSON.stringify(packed)
	var text:=JSON.stringify({"format":PARALLEL_FORMAT,"model":ParallelModel.PARALLEL_MODEL_ID,"map":ParallelGeometry.CANDIDATE_ID,"source":Pinned.SOURCE_BUNDLE_SHA256,"manifest":Pinned.MANIFEST_SHA256,"payload":payload,"sha256":payload.sha256_text()})
	if text.to_utf8_buffer().size()>MAX_TEXT:return _fail("parallel_model_size")
	return {"ok":true,"text":text}

func _save_model(g,tx)->Dictionary:
	if tx!=null:return _fail("parallel_no_transaction")
	var wire:=_encode_model_wire(g)
	if not wire.ok:return wire
	var rebuilt:=restore_model(wire.text)
	if not rebuilt.ok:return _fail("parallel_model_roundtrip_"+rebuilt.error)
	var same:Dictionary=_source_compare(rebuilt.model,g,false)
	if not same.ok:return same
	var live_again:=_encode_model_wire(g)
	if not live_again.ok or live_again.text!=wire.text:return _fail("parallel_live_model_changed")
	return wire

func _reuse_saved_model(_text:String,_tx)->Dictionary:return _fail("parallel_no_transaction")

func restore_model(text:String)->Dictionary:
	if not Valley.STORAGE_READY:return _fail("parallel_native_gate")
	error="";nodes=0
	if not _json_safe(text,4):return _fail("parallel_envelope_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("parallel_envelope_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","model","map","source","manifest","payload","sha256"]) or env.format!=PARALLEL_FORMAT or env.model!=ParallelModel.PARALLEL_MODEL_ID or env.map!=ParallelGeometry.CANDIDATE_ID or env.source!=Pinned.SOURCE_BUNDLE_SHA256 or env.manifest!=Pinned.MANIFEST_SHA256:return _fail("parallel_exact_version")
	if not env.payload is String or not env.sha256 is String or env.payload.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("parallel_envelope_canonical")
	if not _json_safe(env.payload,MAX_DEPTH*3) or parser.parse(env.payload)!=OK or JSON.stringify(parser.data)!=env.payload:return _fail("parallel_payload_canonical")
	var d:Variant=_unpack(parser.data)
	if not error.is_empty() or not d is Dictionary or not _keys(d,PARALLEL_FIELDS):return _fail("parallel_model_fields")
	if d.count!=6 or not _int_range(d.count,6,6) or not _int_range(d.handoff,0,0) or d.economy!="grand_estates_realm" or d.layout!="stronghold" or d.resource!="belt" or d.landscape!="plain" or d.settlement!=ParallelModel.VALLEY_COMPACT_HALL_COMBAT or d.development!=ParallelModel.PARALLEL_MODEL_PROFILE or d.layout_variant!=ParallelModel.PARALLEL_MODEL_ID or d.valley_layout!=ParallelGeometry.CANDIDATE_ID or d.satellite_layout!=ParallelModel.PARALLEL_MODEL_ID+"-fields" or d.manifest_sha256!=Pinned.MANIFEST_SHA256 or d.source_bundle_sha256!=Pinned.SOURCE_BUNDLE_SHA256:return _fail("parallel_exact_setup")
	var candidate:=ParallelModel.new()
	# Real native setup repeats exact candidate-layout.json digest and geometry
	# reachability checks; serialized masks/terrain never instantiate the map.
	if not candidate.setup(6,"grand_estates_realm","stronghold","belt","plain",ParallelModel.VALLEY_COMPACT_HALL_COMBAT,0,ParallelModel.PARALLEL_MODEL_PROFILE,ParallelModel.PARALLEL_MODEL_ID) or not _typed_scope(candidate):return _fail("parallel_native_setup")
	if d.map_radius!=candidate.map.radius or d.roster_plan!=candidate.roster_plan or d.flag_local_sight!=ParallelModel.FLAG_LOCAL_SIGHT or d.civic_keep_cells!=candidate.map.civic_keep_cells or d.ridge_sha256!=_ridge_sha(candidate) or d.opening_roster!=candidate.map.opening_roster or d.home_muster_cells!=candidate.map.home_muster_cells or d.neutral_stock_rows!=candidate.map.neutral_stock_rows:return _fail("parallel_exact_static_geometry")
	# Parent exact saved actor/resource/owner/cargo/paid site/queue validators.
	# This parent validates both center and noncenter physical stock rows via
	# actual outpost reciprocity, and recomputes stock release/blockers.
	if not _validate(candidate,d):return _fail(error)
	for actor:Dictionary in d.people.values():
		if candidate.map.crossroads_ridges.has(actor.pos) or candidate.map.crossroads_ridges.has(actor.goal) or actor.path.any(func(c):return candidate.map.crossroads_ridges.has(c)):return _fail("parallel_actor_ridge")
	for site:Dictionary in d.sites:
		if candidate.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)).any(func(c):return candidate.map.crossroads_ridges.has(c)):return _fail("parallel_site_ridge")
	if not d.typed_paths is Array or d.typed_paths!=_path_ids(d.people):return _fail("parallel_typed_paths")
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
	if not _typed_scope(candidate):return _fail("parallel_reconstructed_scope")
	var rebuilt:=_encode_model_wire(candidate)
	if not rebuilt.ok or rebuilt.text!=text:return _fail("parallel_model_reencode")
	return {"ok":true,"model":candidate}

func _source_compare(rebuilt,g,depot:bool)->Dictionary:
	var prior:Dictionary=super._source_compare(rebuilt,g,depot)
	if not prior.ok:return prior
	if rebuilt.map.opening_roster!=g.map.opening_roster or rebuilt.map.home_muster_cells!=g.map.home_muster_cells or rebuilt.map.neutral_stock_rows!=g.map.neutral_stock_rows or rebuilt.map.crossroads_ridges!=g.map.crossroads_ridges:return _fail("parallel_source_static_geometry")
	return {"ok":true}
