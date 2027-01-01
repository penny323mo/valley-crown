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
const PRACTICE_FORMAT="valley-crown-match-native-r102-practice-6p-v1"
const PRACTICE_FOOTPRINT=POCKET_FOOTPRINT+"-practice-profile-v1"
var _large_profile:=false
var _practice_profile:=false
func _init(large_profile:bool=false,practice_profile:bool=false):
	_large_profile=large_profile
	_practice_profile=practice_profile
func _native_gate()->bool:
	return not (_large_profile and _practice_profile) and not OS.has_feature("web") and (Pocket.large_save_native_requested() if _large_profile else OS.get_cmdline_user_args().is_empty())
func _wire_format()->String:return PRACTICE_FORMAT if _practice_profile else (LARGE_FORMAT if _large_profile else POCKET_FORMAT)
func _wire_model()->String:return Pocket.LARGE_MODEL_ID if _large_profile else POCKET_MODEL
func _wire_map()->String:return OpenMap.LARGE_ID if _large_profile else POCKET_MAP
func _wire_footprint()->String:return PRACTICE_FOOTPRINT if _practice_profile else (LARGE_FOOTPRINT if _large_profile else POCKET_FOOTPRINT)
func _wire_development()->String:return Pocket.LARGE_MODEL_PROFILE if _large_profile else Pocket.PARALLEL_MODEL_PROFILE
func _wire_radius()->int:return 194 if _large_profile else 168
func _wire_width()->int:return 389 if _large_profile else 337
func _typed_scope(g)->bool:
	# Guarded march and R401 research are admitted only on ordinary native
	# R102 routes. A large checkpoint may never silently carry or discard
	# state for commands that this separate 389 route cannot issue.
	if _large_profile and g!=null and (not g.r_guard_advance.is_empty() or not g.r401_research_tiers.is_empty() or not g.r401_research_jobs.is_empty() or g.sites.any(func(s):return s.kind in [Pocket.R410_WALL,Pocket.R411_GATE])):return false
	if g!=null and g.get_script()==Pocket and not g.r420_hubs.is_empty() and (_large_profile or _practice_profile or not g.r420_hub_scope()):return false
	if g!=null and g.get_script()==Pocket and not g.r435_refuge.is_empty() and (_large_profile or _practice_profile or not g.r435_refuge_scope()):return false
	if g!=null and g.get_script()==Pocket and not g.r440_worker_rallies.is_empty() and (_large_profile or _practice_profile or not g.r440_worker_rally_scope()):return false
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
	var walls:Array=[]
	for i:int in g.sites.size():
		if g.sites[i].kind==Pocket.R410_WALL:walls.append(i)
	if not walls.is_empty():d["wall_r410_v1"]={"profile":"native_r102_wall_axis0","site_ids":walls}
	var gates:Array=[]
	for i:int in g.sites.size():
		if g.sites[i].kind==Pocket.R411_GATE:gates.append({"id":i,"owner":g.sites[i].owner})
	if not gates.is_empty():d["gate_r411_v1"]={"profile":"native_r102_gate_axis0_direct_move","sites":gates}
	if not g.r420_hubs.is_empty():d["hub_r420_v1"]=g.r420_hubs
	if not g.r435_refuge.is_empty():d["refuge_r435_v1"]=g.r435_refuge
	if not g.r440_worker_rallies.is_empty():d["worker_rally_r440_v1"]=g.r440_worker_rallies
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
	if not _keys(d,["players","people","stock","outposts","sites","blockers","reclaimed","groups","next_id","ticks","time","hold","winner","reason","handoff","deployment_dirty","count","economy","layout","resource","landscape","settlement","valley_layout","development","satellite_layout","satellite_records","satellite_masks","typed_paths","map_radius","roster_plan","flag_local_sight","civic_keep_cells","ridge_sha256","layout_variant"],["research_r401","guard_advance_v1","wall_r410_v1","gate_r411_v1","hub_r420_v1","refuge_r435_v1","worker_rally_r440_v1"]):return _fail("satellite_model_fields")
	if (_large_profile or _practice_profile) and d.has("hub_r420_v1"):return _fail("r420_unadmitted_optional_state")
	if (_large_profile or _practice_profile) and d.has("refuge_r435_v1"):return _fail("r435_unadmitted_optional_state")
	if (_large_profile or _practice_profile) and d.has("worker_rally_r440_v1"):return _fail("r440_unadmitted_optional_state")
	if _large_profile and (d.has("guard_advance_v1") or d.has("research_r401") or d.has("wall_r410_v1") or d.has("gate_r411_v1")):return _fail("large_native_unadmitted_optional_state")
	if d.layout_variant!=_wire_map() or not _int_range(d.count,2,6) or d.count!=6 or d.economy!="grand_estates_realm" or d.layout!="stronghold" or d.resource!="belt" or d.landscape!="plain" or d.settlement!=Match.VALLEY_COMPACT_HALL_COMBAT or d.development!=_wire_development() or d.valley_layout!=_wire_map() or d.satellite_layout!=_wire_model()+"-fields":return _fail("satellite_setup_schema")
	var candidate:=Pocket.new()
	if not candidate.setup(d.count,"grand_estates_realm","stronghold","belt","plain",Match.VALLEY_COMPACT_HALL_COMBAT,0,_wire_development(),_wire_model()):return _fail("crossroads_unsupported_setup")
	if not _large_profile and not _practice_profile and not candidate.r420_admit_hub():return _fail("r420_restore_scope")
	if candidate==null or not _typed_scope(candidate):return _fail("satellite_unsupported_setup")
	if d.map_radius!=candidate.map.radius or d.roster_plan!=candidate.roster_plan or d.flag_local_sight!=Pocket.FLAG_LOCAL_SIGHT or d.civic_keep_cells!=candidate.map.civic_keep_cells or not d.ridge_sha256 is String or d.ridge_sha256!=_ridge_sha(candidate):return _fail("pocket_exact_layout_or_local_sight")
	# Exact inherited validation calls the V5-specific site/actor additions.
	if not _validate(candidate,d):return _fail(error)
	if d.has("research_r401") and not _r401_validate_research(candidate,d):return _fail(error)
	if not _r410_validate_walls(candidate,d) or not _r411_validate_gates(candidate,d) or not _r414_validate_repairs(candidate,d) or not _r420_validate_hubs(candidate,d) or not _r435_validate_refuge(candidate,d) or not _r440_validate_rallies(candidate,d):return _fail(error)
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
	if d.has("hub_r420_v1"):candidate.r420_hubs=d.hub_r420_v1
	if d.has("refuge_r435_v1"):candidate.r435_refuge=d.refuge_r435_v1
	if d.has("worker_rally_r440_v1"):candidate.r440_worker_rallies=d.worker_rally_r440_v1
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
	if rebuilt.r420_hubs!=g.r420_hubs:return _fail("r420_source_hubs")
	if rebuilt.r435_refuge!=g.r435_refuge:return _fail("r435_source_refuge")
	if rebuilt.r440_worker_rallies!=g.r440_worker_rallies:return _fail("r440_source_rallies")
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

# The common validators own ordinary site schema, HP, exact live blocker
# union, typed paths and builder/ownership. Add only exact wall-specific
# records, including historical destroyed sites; empty old V1 unchanged.
func _r410_validate_walls(g,d:Dictionary)->bool:
	var ids:Array=[]
	var living:Array=[0,0,0,0,0,0]
	for i:int in d.sites.size():
		var s:Dictionary=d.sites[i]
		if s.kind!=Pocket.R410_WALL:continue
		ids.append(i)
		if not g.r410_wall_scope() or not _keys(s,["owner","kind","pos","exit","legacy_pad","remaining","builder","queue","done","hp"]) or s.legacy_pad or not s.queue.is_empty() or (not s.done and s.remaining<=.00001):return _bad("r410_wall_schema")
		var cells:Array[Vector2i]=g.site_footprint(s.kind,s.pos)
		if cells!=[s.pos+Vector2i.LEFT,s.pos,s.pos+Vector2i.RIGHT] or cells.any(func(c):return g.map.artery_cells.has(c)):return _bad("r410_wall_axis_or_artery")
		for f:int in g.outposts.size():
			if g.map.distance(s.pos-g.outposts[f].pos)<=g.map.yard_radius+2 and (f==0 or cells.any(func(c):return g.map.distance(c-g.outposts[f].pos)<=1)):return _bad("r410_wall_flag")
		for p:Dictionary in g.players:
			if g.map.distance(s.pos-p.entry)<=g.map.yard_radius+1 and (p.seat!=s.owner or not g._clears_home_drive(p,cells)):return _bad("r410_wall_drive")
		if s.hp<=0.:
			if s.builder!=-1:return _bad("r410_wall_destroyed_builder")
			continue
		living[s.owner]+=1
		if living[s.owner]>Pocket.R410_WALL_MAX or d.players[s.owner].hp<=0.:return _bad("r410_wall_owner_cap")
		if d.people.values().any(func(a):return a.hp>0. and d.players[a.seat].hp>0. and a.pos in cells):return _bad("r410_wall_occupied")
		if not s.done and s.builder>=1:
			var a:Dictionary=d.people[s.builder]
			if a.hp>0. and (a.mode!="build" or a.job!=i or a.cargo!=0 or a.goal!=s.exit):return _bad("r410_wall_builder")
	if ids.is_empty():return not d.has("wall_r410_v1") or _bad("r410_wall_empty_marker")
	var marker:Variant=d.get("wall_r410_v1")
	if not marker is Dictionary or not _keys(marker,["profile","site_ids"]) or marker.profile!="native_r102_wall_axis0" or marker.site_ids!=ids:return _bad("r410_wall_marker")
	return true


func _r411_validate_gates(g,d:Dictionary)->bool:
	var ids:Array=[]
	var living:Array=[0,0,0,0,0,0]
	for i:int in d.sites.size():
		var s:Dictionary=d.sites[i]
		if s.kind!=Pocket.R411_GATE:continue
		ids.append({"id":i,"owner":s.owner})
		if not g.r410_wall_scope() or not _keys(s,["owner","kind","pos","exit","legacy_pad","remaining","builder","queue","done","hp"]) or s.legacy_pad or not s.queue.is_empty() or (not s.done and s.remaining<=.00001):return _bad("r411_gate_schema")
		var cells:Array[Vector2i]=g.site_footprint(s.kind,s.pos)
		if cells!=[s.pos+Vector2i.LEFT,s.pos,s.pos+Vector2i.RIGHT] or cells.any(func(c):return g.map.artery_cells.has(c)):return _bad("r411_gate_axis_or_artery")
		for f:int in g.outposts.size():
			if g.map.distance(s.pos-g.outposts[f].pos)<=g.map.yard_radius+2 and (f==0 or cells.any(func(c):return g.map.distance(c-g.outposts[f].pos)<=1)):return _bad("r411_gate_flag")
		for p:Dictionary in g.players:
			if g.map.distance(s.pos-p.entry)<=g.map.yard_radius+1 and (p.seat!=s.owner or not g._clears_home_drive(p,cells)):return _bad("r411_gate_drive")
		if s.hp<=0.:
			if s.builder!=-1:return _bad("r411_gate_destroyed_builder")
			continue
		living[s.owner]+=1
		if living[s.owner]>Pocket.R411_GATE_MAX or d.players[s.owner].hp<=0.:return _bad("r411_gate_owner_cap")
		for a:Dictionary in d.people.values():
			if a.hp<=0. or d.players[a.seat].hp<=0. or a.pos not in cells:continue
			if not s.done or a.pos!=s.pos or a.seat<0 or d.players[a.seat].team!=d.players[s.owner].team:return _bad("r411_gate_occupied")
		if not s.done and s.builder>=1:
			var a:Dictionary=d.people[s.builder]
			if a.hp>0. and (a.mode!="build" or a.job!=i or a.cargo!=0 or a.goal!=s.exit):return _bad("r411_gate_builder")
	if ids.is_empty():return not d.has("gate_r411_v1") or _bad("r411_gate_empty_marker")
	var marker:Variant=d.get("gate_r411_v1")
	if not marker is Dictionary or not _keys(marker,["profile","sites"]) or marker.profile!="native_r102_gate_axis0_direct_move" or marker.sites!=ids:return _bad("r411_gate_marker")
	return true


# Keep the existing repair_order wire object; reject forged fort targets
# and duplicate active workers under exact R102 rules. An interrupted
# future path may be blocked, but its normal endpoint must be contact.
func _r414_validate_repairs(g,d:Dictionary)->bool:
	var assigned:Dictionary={}
	for a:Dictionary in d.people.values():
		var order:Dictionary=a.get("repair_order",{})
		if order.is_empty() or order.kind!="facility":continue
		var index:int=order.target
		var site:Dictionary=d.sites[index]
		if site.kind not in [Pocket.R410_WALL,Pocket.R411_GATE]:continue
		if not g.r414_fort_repair_kind(site.kind) or not g.repair_enabled() or a.hp<=0. or d.players[a.seat].hp<=0. or site.owner!=a.seat or not site.done or site.hp<=0. or assigned.has(index) or not a.goal in g.site_contact(site.kind,site.pos):return _bad("r414_fort_repair_authority")
		assigned[index]=a.id
	return true

# Optional marker carries only actual hub sites and normal pending payment.
# Ordinary actor/site/blocker validators run first; do not infer historical
# control from current contested flag. Unadmitted practice/large stay closed.
func _r420_fee_receipt(r:Dictionary,fee:Array,tick:int)->bool:
	return _int_range(r.tick,0,tick) and _triplet(r.before) and _triplet(r.after) and range(3).all(func(k):return r.before[k]-r.after[k]==fee[k])

func _r420_validate_hubs(g,d:Dictionary)->bool:
	var ids:Array=[]
	var live:Array=[0,0,0,0,0,0]
	for i:int in d.sites.size():
		if d.sites[i].kind==Pocket.R420_HUB:ids.append(i)
	if ids.is_empty():return not d.has("hub_r420_v1") or _bad("r420_empty_marker")
	var marker:Variant=d.get("hub_r420_v1")
	if not g.r420_hub_scope() or not marker is Dictionary or marker.keys()!=ids:return _bad("r420_marker")
	for i:int in ids:
		var s:Dictionary=d.sites[i]
		var row:Variant=marker[i]
		if not row is Dictionary or not _keys(row,["flag","foundation","local"]) or not _int_range(row.flag,1,d.outposts.size()-1) or not row.foundation is Dictionary or not _keys(row.foundation,["tick","founder","before","after"]) or not row.local is Dictionary:return _bad("r420_hub_record")
		if not _r420_fee_receipt(row.foundation,Pocket.R420_HUB_SPEC.cost,d.ticks) or not _int_range(row.foundation.founder,1,d.next_id-1) or not d.people.has(row.foundation.founder):return _bad("r420_foundation_payment")
		var founder:Dictionary=d.people[row.foundation.founder]
		if founder.kind!="worker" or founder.seat!=s.owner or d.players[s.owner].age<2:return _bad("r420_founder")
		if not _keys(s,["owner","kind","pos","exit","legacy_pad","remaining","builder","queue","done","hp"]) or s.legacy_pad or not s.queue.is_empty() or s.done!=(s.remaining<=.00001):return _bad("r420_site")
		var cells:Array[Vector2i]=g.site_footprint(s.kind,s.pos)
		var dist:int=g.map.distance(s.pos-d.outposts[row.flag].pos)
		if dist<Pocket.R420_FOUND_MIN or dist>Pocket.R420_FOUND_MAX or cells.is_empty() or cells.any(func(c):return g.map.artery_cells.has(c)):return _bad("r420_static_site")
		for f:int in d.outposts.size():
			if g.map.distance(s.pos-d.outposts[f].pos)<=g.map.yard_radius+2 and (f==0 or cells.any(func(c):return g.map.distance(c-d.outposts[f].pos)<=1)):return _bad("r420_flag_collar")
		for p:Dictionary in d.players:
			if g.map.distance(s.pos-p.entry)<=g.map.yard_radius+1 and (p.seat!=s.owner or not g._clears_home_drive(p,cells)):return _bad("r420_drive")
		if s.hp<=0.:
			if s.builder!=-1 or not row.local.is_empty():return _bad("r420_destroyed_active")
			continue
		live[s.owner]+=1
		if live[s.owner]>1 or d.players[s.owner].hp<=0.:return _bad("r420_owner_cap")
		if d.people.values().any(func(a):return a.hp>0. and d.players[a.seat].hp>0. and a.pos in cells):return _bad("r420_occupied")
		if not s.done and s.builder>=1:
			var a:Dictionary=d.people[s.builder]
			if a.hp>0. and (a.mode!="build" or a.job!=i or a.cargo!=0 or a.goal!=s.exit):return _bad("r420_builder")
		if not row.local.is_empty():
			var q:Dictionary=row.local
			if not s.done or not _keys(q,["tick","left","before","after"]) or not _r420_fee_receipt(q,Match.WORKER_COST,d.ticks) or not _int_range(q.left,0,Match.WORKER_TICKS) or q.tick<row.foundation.tick or Match.WORKER_TICKS-q.left>d.ticks-q.tick:return _bad("r420_pending_payment")
	return true


# Only model-native ordinary actor records, never a second roster or an
# arbitrary hidden coordinate. Old empty optional state remains absent.
func _r435_validate_refuge(g,d:Dictionary)->bool:
	if not d.has("refuge_r435_v1"):return true
	var rows:Variant=d.refuge_r435_v1
	if not g.r435_refuge_scope() or not rows is Dictionary or rows.is_empty() or rows.size()>6*Pocket.R435_REFUGE_CAP:return _bad("r435_marker")
	var counts:Array=[0,0,0,0,0,0];var contacts:Dictionary={}
	for id:Variant in rows:
		if not _int_range(id,1,d.next_id-1) or not d.people.has(id):return _bad("r435_actor_id")
		var a:Dictionary=d.people[id]
		var row:Variant=rows[id]
		if not row is Dictionary or not _keys(row,["phase","contact","tick"],["entered"]) or row.phase not in ["approach","inside"] or not _point(g,row.contact) or not _int_range(row.tick,0,d.ticks):return _bad("r435_row")
		var p:Dictionary=d.players[a.seat]
		if a.kind!="worker" or a.hp<=0. or p.hp<=0. or id not in p.worker_ids or a.cargo!=0 or a.material!=-1 or a.job!=-1 or not a.attack.is_empty() or a.has("repair_order") or a.has("storehouse_drop") or a.has("crop_origin") or a.has("woodlot_origin") or a.has("satellite_origin") or a.has("checkpoint_march") or a.has("march_speed"):return _bad("r435_worker_state")
		counts[a.seat]+=1
		if counts[a.seat]>Pocket.R435_REFUGE_CAP:return _bad("r435_capacity")
		if g.map.distance(row.contact-p.keep)!=g.map.keep_radius+1 or g.map.crossroads_ridges.has(row.contact):return _bad("r435_keep_contact")
		if row.phase=="approach":
			if row.has("entered") or a.mode!="move" or a.goal!=row.contact:return _bad("r435_approach")
			var key:String=str([a.seat,row.contact])
			if contacts.has(key):return _bad("r435_duplicate_approach")
			contacts[key]=true
		else:
			if not row.has("entered") or not _int_range(row.entered,row.tick,d.ticks) or a.mode!="idle" or a.pos!=p.keep or a.goal!=p.keep or not a.path.is_empty() or a.cursor!=0 or a.pace!=0. or a.work!=0.:return _bad("r435_interior")
	return true

# Structurally validate persistent preference rather than reauthorize a
# historical currently hidden/depleted/contested target. The live birth
# checks ordinary visibility/ownership/contact again, never trusts wire.
func _r440_validate_rallies(g,d:Dictionary)->bool:
	if not d.has("worker_rally_r440_v1"):return true
	var rows:Variant=d.worker_rally_r440_v1
	if not g.r440_worker_rally_scope() or not rows is Dictionary or rows.is_empty() or rows.size()>2 or d.players[0].hp<=0.:return _bad("r440_marker")
	for source:Variant in rows:
		if not _int_range(source,-1,d.sites.size()-1) or not _index(rows[source],d.stock):return _bad("r440_source_or_node")
		var node:int=rows[source];var n:Dictionary=d.stock[node]
		if source==-1:
			if n.source>=0 or not g.home_survey[0].has(n.pos):return _bad("r440_home_node")
			if node in d.players[0].stocks:continue
			if not n.has("farm_site") and not n.has("woodlot_site"):return _bad("r440_home_origin")
			var id:int=n.get("farm_site",n.get("woodlot_site",-1))
			if not _index(id,d.sites) or d.sites[id].owner!=0 or not d.sites[id].done:return _bad("r440_home_site")
			if (n.has("farm_site") and (n.farm_owner!=0 or d.sites[id].kind!="farm")) or (n.has("woodlot_site") and (n.woodlot_owner!=0 or d.sites[id].kind!="woodlot")):return _bad("r440_home_owner")
		else:
			if not d.has("hub_r420_v1") or not d.hub_r420_v1.has(source):return _bad("r440_missing_hub")
			var site:Dictionary=d.sites[source];var flag:int=d.hub_r420_v1[source].flag
			if site.owner!=0 or site.kind!=Pocket.R420_HUB or not site.done or site.hp<=0. or n.source!=flag or node not in d.outposts[flag].stocks or not g.satellite_fields.has(node):return _bad("r440_hub_node")
	return true
