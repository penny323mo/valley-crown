extends "res://frontier_v17_civic_crossroads_timber_match_checkpoint.gd"
## Distinct model-only exact R105 R50 native continuation. Inherited
## physical validation and typed march/path encoding are reused; no old
## slot or view/session/persistence API is changed or made available.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const EXACT_FORMAT="valley-crown-four-r106-model-checkpoint-v1"
const EXACT_BUILD="1657f1fced4967dddbe8c8784b30f2f0d0c12c76d364e05d9bf85a5e43ba1c1e"
const EXTRA_FIELDS=["traffic_states","traffic_idle_yields","traffic_counts","traffic_trace_enabled","traffic_events","throughput_plans","throughput_counts","throughput_hold_samples","research_tiers","research_jobs"]

func _typed_scope(g)->bool:
	return Scope.model(g) and g.r76_research_scope() and g.home_food_handoff_seat==0 and g.winner<0 and g._live(0)

func _extra(g)->Dictionary:
	return {"traffic_states":g.traffic_states,"traffic_idle_yields":g.traffic_idle_yields,"traffic_counts":g.traffic_counts,"traffic_trace_enabled":g.traffic_trace_enabled,"traffic_events":g.traffic_events,"throughput_plans":g.throughput_plans,"throughput_counts":g.throughput_counts,"throughput_hold_samples":g.throughput_hold_samples,"research_tiers":g.r76_research_tiers,"research_jobs":g.r76_research_jobs}

func _encode_payload(g)->Dictionary:
	var d:Dictionary=super._encode_payload(g)
	d["spacing_extra_r106"]=_extra(g)
	if not g.r_guard_advance.is_empty():d["guard_advance_v1"]=g.r_guard_advance
	return d

func _counter_table(v:Variant)->bool:
	if not v is Dictionary or v.size()>1024:return false
	for k:Variant in v:
		if not k is String or k.is_empty() or k.length()>128 or not _int_range(v[k],0,MAX_TICKS*MAX_ACTORS):return false
	return true

func _trace(g,v:Variant,limit:int)->bool:
	# Observations do not drive decisions. Existing canonical typed parser
	# bounds all nested values/objects. Preserve true trace exactly.
	if not v is Array or v.size()>limit:return false
	for row:Variant in v:
		if not row is Dictionary or not _int_range(row.get("tick",-1),0,g.ticks) or not _int_range(row.get("seat",-1),0,3) or not _int_range(row.get("id",-1),1,g.next_id-1) or not g.people.has(row.id):return false
	return true

func _check_extra(g,d:Variant)->bool:
	if not d is Dictionary or not _keys(d,EXTRA_FIELDS):return _bad("r106_extra_fields")
	if not d.traffic_states is Dictionary or d.traffic_states.size()>g.people.size() or not d.traffic_idle_yields is Dictionary or d.traffic_idle_yields.size()>g.people.size():return _bad("r106_traffic_collections")
	for id:Variant in d.traffic_states:
		var row:Variant=d.traffic_states[id]
		if not _int_range(id,1,g.next_id-1) or not g.people.has(id) or not row is Dictionary or not _keys(row,["mode","phase","job","goal","attempts","wait","hold","pocket","idle_yield"]):return _bad("r106_traffic_state")
		# A stale blocked-step state is legitimate until the next actual
		# _traffic_state call. Do not reset retry/idle yield or farm target.
		if row.mode not in ["idle","move","gather","build","repair","attack","house_lost_delivery","depot_build"] or row.phase not in ["seek","deliver"] or not _int_range(row.job,-1,maxi(g.stock.size(),g.sites.size())) or not _point(g,row.goal):return _bad("r106_traffic_job")
		if not _int_range(row.attempts,0,g.MAX_REPLANS) or not _int_range(row.wait,0,g.ticks+1) or not row.hold is bool or not row.pocket is bool or not row.idle_yield is bool:return _bad("r106_traffic_budget")
	for id:Variant in d.traffic_idle_yields:
		if not _int_range(id,1,g.next_id-1) or not g.people.has(id) or g.people[id].kind!="worker" or not _int_range(d.traffic_idle_yields[id],0,g.ticks):return _bad("r106_idle_yield")
	if not d.traffic_trace_enabled is bool or not _counter_table(d.traffic_counts) or not _counter_table(d.throughput_counts) or not _trace(g,d.traffic_events,g.TRACE_LIMIT) or not _trace(g,d.throughput_plans,g.PLAN_TRACE_LIMIT) or not _trace(g,d.throughput_hold_samples,g.PLAN_TRACE_LIMIT):return _bad("r106_traffic_trace")
	# R76 paid tech tier and actual in-flight timer are model authority,
	# not UI metadata. Never infer a tier from faster training queue times.
	if not d.research_tiers is Dictionary or d.research_tiers.size()>4 or not d.research_jobs is Dictionary or d.research_jobs.size()>4:return _bad("r106_research_collections")
	for seat:Variant in d.research_tiers:
		var tiers:Variant=d.research_tiers[seat]
		if not _int_range(seat,0,3) or not tiers is Dictionary or tiers.is_empty() or tiers.size()>2:return _bad("r106_research_tiers")
		for branch:Variant in tiers:
			if not branch is String or not g.R76_RESEARCH.has(branch) or not _int_range(tiers[branch],1,2) or g.players[seat].age<tiers[branch]+1:return _bad("r106_research_level")
	for seat:Variant in d.research_jobs:
		var job:Variant=d.research_jobs[seat]
		if not _int_range(seat,0,3) or not job is Dictionary or not _keys(job,["branch","tier","facility","ready_tick"]) or not job.branch is String or not g.R76_RESEARCH.has(job.branch) or not _int_range(job.tier,1,2):return _bad("r106_research_job")
		var learned:Dictionary=d.research_tiers.get(seat,{})
		if job.tier!=int(learned.get(job.branch,0))+1 or g.players[seat].age<job.tier+1 or not _index(job.facility,g.sites):return _bad("r106_research_sequence")
		var spec:Dictionary=g.R76_RESEARCH[job.branch]
		var site:Dictionary=g.sites[job.facility]
		if site.owner!=seat or site.kind!=spec.facility or not site.done or not _int_range(job.ready_tick,g.ticks+1,g.ticks+int(spec.ticks[job.tier-1])):return _bad("r106_research_timer")
		# A destroyed facility may legitimately be pending cancellation
		# until the next native guild tick; preserve, never re-pay or grant.
	# R104 paid crop retarget uses existing farm_contact, goal and path.
	# Verify living current seek matches real managed crop's contact; do
	# not require a stale/dead contact to be vacant or presently visible.
	for a:Dictionary in g.people.values():
		if a.hp<=0. or not g._live(a.seat) or a.kind!="worker" or a.mode!="gather" or a.phase!="seek" or a.cargo!=0 or a.job<0 or a.job>=g.stock.size():continue
		var n:Dictionary=g.stock[a.job]
		if not n.has("farm_site"):continue
		var farm:int=n.farm_site
		if farm<0 or farm>=g.sites.size():return _bad("r106_crop_reference")
		if not a.has("farm_contact") or a.farm_contact!=a.goal or a.goal not in g.site_contact("farm",g.sites[farm].pos):return _bad("r106_crop_contact")
	return true

func _assign_extra(g,d:Dictionary):
	g.traffic_states=d.traffic_states;g.traffic_idle_yields=d.traffic_idle_yields
	g.traffic_counts=d.traffic_counts;g.traffic_trace_enabled=d.traffic_trace_enabled;g.traffic_events=d.traffic_events
	g.throughput_plans=d.throughput_plans;g.throughput_counts=d.throughput_counts;g.throughput_hold_samples=d.throughput_hold_samples
	g.r76_research_tiers=d.research_tiers;g.r76_research_jobs=d.research_jobs

func _save_model(g,tx)->Dictionary:
	if tx!=null or not _typed_scope(g):return _fail("r106_exact_live_model_scope")
	if not _check_extra(g,_extra(g)):return _fail(error)
	error="";nodes=0
	var packed:Variant=_pack(_encode_payload(g))
	if not error.is_empty():return _fail(error)
	var payload:=JSON.stringify(packed)
	var text:=JSON.stringify({"format":EXACT_FORMAT,"build":EXACT_BUILD,"payload":payload,"sha256":payload.sha256_text()})
	if text.to_utf8_buffer().size()>MAX_TEXT:return _fail("r106_size")
	var rebuilt:Dictionary=restore_model(text)
	if not rebuilt.ok:return _fail("r106_live_roundtrip_"+rebuilt.error)
	var same:Dictionary=_source_compare(rebuilt.model,g,false)
	if not same.ok:return same
	if _extra(rebuilt.model)!=_extra(g) or rebuilt.model.r_guard_advance!=g.r_guard_advance:return _fail("r106_live_extra_mismatch")
	return {"ok":true,"text":text,"model_only":true,"session_or_save_ui_qualified":false}

func _reuse_saved_model(_text:String,_tx)->Dictionary:return _fail("r106_no_transaction")

func restore_model(text:String)->Dictionary:
	error="";nodes=0
	if not _json_safe(text,4):return _fail("r106_envelope_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK or JSON.stringify(parser.data)!=text:return _fail("r106_envelope_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","payload","sha256"]) or env.format!=EXACT_FORMAT or env.build!=EXACT_BUILD or not env.payload is String or not env.sha256 is String or env.payload.sha256_text()!=env.sha256:return _fail("r106_exact_version")
	if not _json_safe(env.payload,MAX_DEPTH*3) or parser.parse(env.payload)!=OK or JSON.stringify(parser.data)!=env.payload:return _fail("r106_payload_canonical")
	var d:Variant=_unpack(parser.data)
	if not error.is_empty() or not d is Dictionary or not _keys(d,["players","people","stock","outposts","sites","blockers","reclaimed","groups","next_id","ticks","time","hold","winner","reason","handoff","deployment_dirty","count","economy","layout","resource","landscape","settlement","valley_layout","development","satellite_layout","satellite_records","satellite_masks","typed_paths","map_radius","roster_plan","flag_local_sight","civic_keep_cells","ridge_sha256","layout_variant","spacing_extra_r106"],["guard_advance_v1"]):return _fail("r106_payload_fields")
	if d.count!=4 or d.economy!="grand_estates_realm" or d.layout!="stronghold" or d.resource!="belt" or d.landscape!="plain" or d.settlement!=Match.VALLEY_COMPACT_HALL_COMBAT or d.development!=Scope.Model.OPEN_MODEL_PROFILE or d.valley_layout!=Scope.GEOMETRY_ID or d.satellite_layout!=Scope.Model.OPEN_MODEL_IDS[4]+"-fields" or d.layout_variant!=Pocket.VARIANT_ID or d.handoff!=0 or d.winner!=-1:return _fail("r106_model_identity")
	# Actual exact typed model constructor with normal traffic setup, then
	# validate the old core against the fresh static authority. Never put
	# saved payloads into a live world or simply call old V17 restore.
	var candidate=Scope.Model.new()
	if not candidate.setup_candidate():return _fail("r106_setup_candidate")
	candidate.enable_home_food_handoff(0)
	if not _typed_scope(candidate):return _fail("r106_detached_scope")
	if d.map_radius!=candidate.map.radius or d.roster_plan!=candidate.roster_plan or d.flag_local_sight!=Pocket.FLAG_LOCAL_SIGHT or d.civic_keep_cells!=candidate.map.civic_keep_cells or not d.ridge_sha256 is String or d.ridge_sha256!=_ridge_sha(candidate):return _fail("r106_static_geometry")
	# Existing exact inherited validators reconstruct exhausted stock masks,
	# defensive occupancy and shared march aliases on detached candidate.
	if not _validate(candidate,d):return _fail(error)
	for actor:Dictionary in d.people.values():
		if candidate.map.crossroads_ridges.has(actor.pos) or candidate.map.crossroads_ridges.has(actor.goal) or actor.path.any(func(c):return candidate.map.crossroads_ridges.has(c)):return _fail("r106_actor_ridge")
	for site:Dictionary in d.sites:
		if candidate.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)).any(func(c):return candidate.map.crossroads_ridges.has(c)):return _fail("r106_site_ridge")
	if not d.typed_paths is Array or d.typed_paths!=_path_ids(d.people):return _fail("r106_typed_paths")
	for id:int in d.typed_paths:
		var typed:Array[Vector2i]=[];typed.assign(d.people[id].path);d.people[id]["path"]=typed
	candidate.players=d.players;candidate.people=d.people;candidate.stock=d.stock
	candidate.outposts=d.outposts;candidate.sites=d.sites;candidate.blockers=d.blockers
	candidate.map.reclaimed=d.reclaimed;candidate.next_id=d.next_id;candidate.ticks=d.ticks;candidate.time=d.time
	candidate.hold=d.hold;candidate.winner=d.winner;candidate.reason=d.reason;candidate.home_food_handoff_seat=d.handoff
	if not _typed_scope(candidate) or not _check_extra(candidate,d.spacing_extra_r106):return _fail("r106_detached_extra_"+error)
	_assign_extra(candidate,d.spacing_extra_r106)
	if d.has("guard_advance_v1"):
		if not candidate.r_guard_advance_saved_valid(d.guard_advance_v1):return _fail("r_guard_advance_schema")
		candidate.r_guard_advance=d.guard_advance_v1
	candidate.deployment_reachable.clear();candidate.deployment_dirty=true
	if not d.deployment_dirty:candidate._deployment_routes()
	error="";nodes=0
	var rebuilt:Variant=_pack(_encode_payload(candidate))
	if not error.is_empty() or JSON.stringify(rebuilt)!=env.payload:return _fail("r106_detached_reencode")
	return {"ok":true,"model":candidate,"model_only":true,"session_or_save_ui_qualified":false}

func _source_compare(rebuilt,g,depot:bool)->Dictionary:
	var same:Dictionary=super._source_compare(rebuilt,g,depot)
	if not same.ok:return same
	if rebuilt.r_guard_advance!=g.r_guard_advance:return _fail("r_guard_advance_source")
	return same
