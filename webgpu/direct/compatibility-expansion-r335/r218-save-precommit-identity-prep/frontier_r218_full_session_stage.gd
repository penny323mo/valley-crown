extends RefCounted
## R218 phase4 unified full-session detached staging. No live scene/slot/UI.
## Exact previous three components are mandatory. Reconstruct actual native
## model and actual native AI in isolation; validate a future view descriptor.
## Do not mount, process, expose, or claim durable save until real engine proof.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Phase1=preload("res://frontier_r218_geometry_stock_snapshot.gd")
const Phase2=preload("res://frontier_r218_actor_site_snapshot.gd")
const Phase3=preload("res://frontier_r218_ai_fog_view_snapshot.gd")
const FORMAT="vc-r218-private-full-session-stage/1"
const WIRE_BUILD="1347e4b4a9d12616ea58c44d5b3789a751f94b6fdb9f9bd9f4c488efbb8aa8b3"
const MODEL_ID="v218_parallel_fronts_equal_service_model_v1"
const MAP_ID="v218_parallel_fronts_equal_service_geometry_v1"
const PHASE3_BUILD="05e642aaae2318a73d4f94195f17d01ddd17985c15f6f6c26c90d8556312bdf2"
const WIDTH:=337
const FOG_SIZE:=113569
const MAX_TEXT:=32*1024*1024
const FIELDS=["players","people","stock","outposts","sites","blockers","next_id","ticks","time","hold","winner","reason"]
# These are generated from the native pristine model/geometry constructor,
# not arbitrary saved data. Live capture compares them against the staged
# reconstruction before returning a qualified detached record.
const SETUP_FIELDS=["flag_stock_cells","role_masks","team_report","home_survey","home_sight_indices","economy_profile","settlement_profile","victory_profile","development_profile","forward_depots","storehouse_scope","doctrine_scope","_doctrine_initializing","fortified_scope","_fortified_initializing","satellite_layout_identity","satellite_ready","satellite_fields","roster_identity","roster_plan","roster_failure","roster_ready","_roster_boot","_roster_used","open_identity","open_ready","open_failure","r218_access_evidence"]
func _fail(why:String)->Dictionary:
	return {"ok":false,"reason":why,"live_scene_assigned":false,"view_mounted":false,"durable_save_qualified":false,"cold_process_qualified":false}
func _keys(d:Variant,keys:Array)->bool:return d is Dictionary and d.size()==keys.size() and keys.all(func(k):return d.has(k))
func _hex(x:Variant,limit:int)->bool:
	if not x is String or x.length()>limit or x.length()%2!=0:return false
	for i:int in x.length():
		var c:int=x.unicode_at(i)
		if not ((c>=48 and c<=57) or (c>=97 and c<=102)):return false
	return true
func _json_safe(text:String,max_depth:int)->bool:
	if text.is_empty() or text.length()>MAX_TEXT or text.to_utf8_buffer().size()>MAX_TEXT:return false
	var depth:=0;var quoted:=false;var escape:=false
	for i:int in text.length():
		var c:int=text.unicode_at(i)
		if quoted:
			if escape:escape=false
			elif c==92:escape=true
			elif c==34:quoted=false
			continue
		if c==34:quoted=true
		elif c==91 or c==123:
			depth+=1
			if depth>max_depth:return false
		elif c==93 or c==125:
			depth-=1
			if depth<0:return false
	return depth==0 and not quoted and not escape
func _json(text:String,depth:int=4)->Dictionary:
	if not _json_safe(text,depth):return _fail("json_limit")
	var p:=JSON.new()
	if p.parse(text)!=OK or not p.data is Dictionary or JSON.stringify(p.data)!=text:return _fail("json_canonical")
	return {"ok":true,"data":p.data}
func _scope(g)->bool:
	return Scope.model(g) and g.r218_identity() and g.home_food_handoff_seat==0 and g.winner==-1 and g.reason=="" and not g._roster_boot and not g._doctrine_initializing and not g._fortified_initializing and g.forward_depots.is_empty()
func _point(m,c:Variant)->bool:
	return c is Vector2i and m.distance(c)<m.radius and m.static_solid[m.index(c)]==0
# Preserve even a stale dirty cache exactly, in actual native insertion order.
# Clean cache is independently rebuilt by the existing native route method
# and compared to its captured sequence; no invented or discarded cache.
func _cache_capture(g)->Dictionary:
	var cache:Dictionary=g.deployment_reachable;var m=g.map
	if cache.size()>FOG_SIZE or not g.deployment_dirty is bool:return _fail("deployment_cache_shape")
	var out:=PackedByteArray();out.resize(cache.size()*4)
	var i:=0
	for c:Variant in cache:
		if not _point(m,c) or cache[c]!=true or not cache[c] is bool:return _fail("deployment_cache_cell")
		out.encode_u32(i*4,m.index(c));i+=1
	return {"ok":true,"dirty":g.deployment_dirty,"indices":out.hex_encode(),"sha256":out.hex_encode().sha256_text()}
func _cache_restore(g,row:Variant,expected_dirty:bool)->bool:
	if not _keys(row,["dirty","indices","sha256"]) or not row.dirty is bool or row.dirty!=expected_dirty or not _hex(row.indices,FOG_SIZE*8) or row.indices.length()%8!=0 or not row.sha256 is String or row.indices.sha256_text()!=row.sha256:return false
	var raw:PackedByteArray=row.indices.hex_decode()
	if raw.hex_encode()!=row.indices or raw.size()%4!=0:return false
	var captured:Dictionary={};var m=g.map
	@warning_ignore("integer_division")
	var count:int=raw.size()/4
	for i:int in count:
		var index:int=raw.decode_u32(i*4)
		if index<0 or index>=FOG_SIZE:return false
		var c:Vector2i=m.decode(index)
		if not _point(m,c) or captured.has(c):return false
		captured[c]=true
	# This model is a detached new instance not owned by any view/controller.
	g.deployment_reachable.clear();g.deployment_dirty=true
	if expected_dirty:
		g.deployment_reachable=captured
	else:
		g._deployment_routes()
		if g.deployment_dirty or g.deployment_reachable!=captured or g.deployment_reachable.keys()!=captured.keys():return false
	var replay:Dictionary=_cache_capture(g)
	return replay.ok and replay.dirty==row.dirty and replay.indices==row.indices and replay.sha256==row.sha256
func _geometry_same(a,b)->bool:
	return a.get_script()==b.get_script() and a.mirror_layout_id==b.mirror_layout_id and a.width==b.width and a.radius==b.radius and a.hex==b.hex and a.static_solid==b.static_solid and a.solid==b.solid and a.seats==b.seats and a.neutral==b.neutral and a.stock_mask==b.stock_mask and a.stock_cover==b.stock_cover and a.reclaimed==b.reclaimed and a.artery_paths==b.artery_paths and a.artery_cells==b.artery_cells and a.district_cells==b.district_cells and a.civic_keep_cells==b.civic_keep_cells and a.crossroads_ridges==b.crossroads_ridges and a.opening_roster==b.opening_roster and a.home_muster_cells==b.home_muster_cells
func _nested_validated(text:String)->Dictionary:
	# Only called after actual phase3 decode_component accepted the full
	# nested canonical payload. Extract exact original phase1/2 text, not
	# a substitute encoding or an unvalidated network/legacy format.
	var env:Dictionary=_json(text)
	if not env.ok:return env
	var body:Dictionary=_json(env.data.body)
	if not body.ok:return body
	var phase2:Dictionary=_json(body.data.phase2)
	if not phase2.ok:return phase2
	var b2:Dictionary=_json(phase2.data.body)
	if not b2.ok:return b2
	return {"ok":true,"phase2":body.data.phase2,"phase1":b2.data.geometry_component,"ai_view_records":body.data.records}
func _build_model(d:Dictionary,phase1:Dictionary,cache:Dictionary):
	# Constructor produces authentic static geometry, exact R218 setup proof,
	# native roster/role masks and deterministic base metadata afresh.
	var g=Phase2.new()._new_reference()
	if g==null or not _scope(g) or g.ticks!=0:return null
	if d.handoff!=0 or d.count!=6 or d.valley_layout!=MAP_ID or d.satellite_layout!=MODEL_ID+"-fields" or d.development!=Scope.Model.PARALLEL_MODEL_PROFILE or not d.deployment_dirty is bool:return null
	# Exactly the two native depletion branches already checked by phase1
	# and phase2; never fabricate a mask or load arbitrary terrain arrays.
	for i:int in 109:
		var s:Dictionary=d.stock[i]
		if s.left==0 and (s.source>=0 or s.kind==1):
			if not g.map.release_exhausted_stock(s.pos):return null
	if not _geometry_same(g.map,phase1.detached_geometry) or g.map.reclaimed!=d.reclaimed:return null
	# Full records already passed phase2 native validator. Assign ONLY to
	# this new detached model; in particular do not deep-copy each actor
	# and break shared march reference groups or typed ordered paths.
	for name:String in FIELDS:g.set(name,d[name])
	g.home_food_handoff_seat=d.handoff
	if not _cache_restore(g,cache,d.deployment_dirty):return null
	# Fresh route-search scratch is not persistent authority: current BFS
	# increments its epoch and overwrites targets/parents before use. Verify
	# that no unsupported setup/scope state has been introduced.
	if not _scope(g) or g.open_identity!=MODEL_ID or g.satellite_fields.size()!=49 or g.flag_stock_cells.size()!=49 or g.players.size()!=6 or g.outposts.size()!=7 or g.roster_plan!={"plan_id":MODEL_ID+"-opening","seats":g.map.opening_roster} or g.home_survey!=g.map.district_cells:return null
	if not g.r218_access_evidence.get("actual_equal_per_lane",false) or g.r218_access_evidence.get("actual_model_setup_tick",-1)!=0:return null
	return g
func _build_ai(g,a:Dictionary):
	# The real native constructor binds its ordinary delivery callback once.
	# No fake dispatcher, no separate AI economy or manually invented signal.
	var bot=Scope.AI.new(g,0,6)
	if not Scope.controller(g,bot) or not is_same(bot.match_state,g) or bot.parallel_growth==null:return null
	for name:String in Phase3.AI_FIELDS:bot.set(name,a[name])
	bot.parallel_growth.due=a.growth.due
	bot.parallel_growth.plot_cursor=a.growth.plot_cursor
	bot.parallel_growth.receipts=a.growth.receipts
	if not Scope.controller(g,bot) or not is_same(bot.match_state,g):return null
	var con:Array=g.satellite_delivered.get_connections()
	if con.size()!=1:return null
	var callback:Callable=con[0].get("callable",Callable())
	if not callback.is_valid() or callback.get_object()!=bot or callback.get_method()!=&"_observe_satellite_delivery" or not callback.get_bound_arguments().is_empty():return null
	# The detached model is not connected to any mounted renderer or live
	# world. Watchtower visual dispatch is attached only at the later stage.
	if g.watchtower_fired.has_connections():return null
	return bot
func _view_plan(r:Dictionary,g,bot)->Dictionary:
	var v:Dictionary=r.view_records
	# Match the actual inherited rebuild_map_view(restored) argument shape.
	# This is an internal descriptor only. It is never passed to live view.
	var memory:Dictionary={"seat":0,"focus":[v.focus.x,v.focus.y],"zoom":v.zoom,"remainder":v.remainder,"flags":v.flags,"stocks":v.stocks,"sites":v.sites,"keeps":v.keeps,"towers":v.towers,"guide":{}}
	var restored:Dictionary={"model":g,"bot":bot,"seed":6,"memory":memory,"explored":r.explored,"current":r.current}
	return {"native_restore_arguments":restored,"selected":v.selected,"selected_group":v.selected_group,"selected_facility":v.selected_facility,"selected_resource":v.selected_resource,"deck_category":v.deck_category,"grid_want_open":v.grid_want_open,"realm_high_quality":v.high_quality,"actual_camera_offset":v.camera_offset,"expected_camera_position":Vector3(v.focus.x,0.,v.focus.y)+v.camera_offset,"expected_tick":g.ticks,"expected_current":r.current,"expected_explored":r.explored,"requires_prepared_inactive_view":true,"requires_no_save_ui_during_staging":true,"requires_actual_paused_mount_and_reencode":true,"requires_user_input_held_until_route_commit":true,"expected_view_records":v,"mount_performed":false}
func _cache_body(row:Dictionary)->Dictionary:return {"dirty":row.dirty,"indices":row.indices,"sha256":row.sha256}
func encode_session(v)->Dictionary:
	# This does not save a file or mutate any currently playing view.
	# Existing phase3 stable-paused view gate and full-state checks apply.
	var phase=Phase3.new()
	if not phase._stable(v):return _fail("stable_native_paused_route")
	var first:Dictionary=_cache_capture(v.sim)
	if not first.ok:return first
	var session:Dictionary=phase.encode_component(v)
	if not session.ok:return _fail("phase3_"+session.reason)
	var current:Dictionary=_cache_capture(v.sim)
	if not current.ok or _cache_body(current)!=_cache_body(first):return _fail("capture_cache_changed")
	var body:=JSON.stringify({"session":session.text,"deployment_cache":_cache_body(current)})
	var text:=JSON.stringify({"format":FORMAT,"build":WIRE_BUILD,"model":MODEL_ID,"geometry":MAP_ID,"phase3_build":PHASE3_BUILD,"body":body,"sha256":body.sha256_text()})
	if not _json_safe(text,4):return _fail("full_session_limit")
	var proof:Dictionary=stage_session(text)
	if not proof.ok:return _fail("detached_stage_"+proof.reason)
	if not phase._stable(v) or v.sim.ticks!=proof.model.ticks:return _fail("live_route_changed")
	if not _geometry_same(v.sim.map,proof.model.map):return _fail("live_static_or_dynamic_map_changed")
	for name:String in SETUP_FIELDS:
		if v.sim.get(name)!=proof.model.get(name):return _fail("live_native_setup_identity_"+name)
	return {"ok":true,"text":text,"tick":v.sim.ticks,"staged_model_ai_roundtrip_required":true,"view_mounted":false,"durable_save_qualified":false,"cold_process_qualified":false}
func stage_session(text:String)->Dictionary:
	var parsed:Dictionary=_json(text)
	if not parsed.ok:return parsed
	var env:Dictionary=parsed.data
	if not _keys(env,["format","build","model","geometry","phase3_build","body","sha256"]) or env.format!=FORMAT or env.build!=WIRE_BUILD or env.model!=MODEL_ID or env.geometry!=MAP_ID or env.phase3_build!=PHASE3_BUILD or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256:return _fail("full_session_identity")
	var body:Dictionary=_json(env.body)
	if not body.ok:return body
	if not _keys(body.data,["session","deployment_cache"]) or not body.data.session is String or not _keys(body.data.deployment_cache,["dirty","indices","sha256"]):return _fail("session_shape")
	var phase=Phase3.new()
	var r:Dictionary=phase.decode_component(body.data.session)
	if not r.ok:return _fail("phase3_"+r.reason)
	var nested:Dictionary=_nested_validated(body.data.session)
	if not nested.ok:return nested
	var phase1:Dictionary=Phase1.new().decode_component(nested.phase1)
	if not phase1.ok:return _fail("phase1_"+phase1.reason)
	var g=_build_model(r.model_records,phase1,body.data.deployment_cache)
	if g==null:return _fail("detached_model_reconstruction")
	var model_again:Dictionary=Phase2.new().encode_component(g)
	if not model_again.ok or model_again.text!=nested.phase2:return _fail("detached_model_canonical_reencode")
	var bot=_build_ai(g,r.ai_records)
	if bot==null:return _fail("detached_controller_reconstruction")
	var ai_again:Dictionary=phase._ai_capture(bot)
	if not ai_again.ok:return _fail("detached_ai_capture")
	var packed:Dictionary=phase._pack_text({"ai":ai_again.data,"view":r.view_records})
	if not packed.ok or packed.text!=nested.ai_view_records:return _fail("detached_ai_canonical_reencode")
	# Independently reconstruct current native visibility from the freshly
	# assigned actual model and compare both planes + view metadata again.
	var records:Dictionary=r.model_records.duplicate()
	for name:String in FIELDS:records[name]=g.get(name)
	if phase._native_current(records,g)!=r.current or not phase._validate_view(r.view_records,records,g,r.current,r.explored):return _fail("detached_view_descriptor_validation")
	var cache_again:Dictionary=_cache_capture(g)
	if not cache_again.ok or _cache_body(cache_again)!=body.data.deployment_cache:return _fail("detached_cache_reencode")
	var plan:Dictionary=_view_plan(r,g,bot)
	# Return private detached objects and expected descriptor. No current
	# scene reference, process call, renderer swap, or persistence here.
	return {"ok":true,"model":g,"bot":bot,"view_plan":plan,"source_sha256":text.sha256_text(),"expected_phase2_text":nested.phase2,"expected_ai_view_records_text":nested.ai_view_records,"expected_deployment_cache":_cache_body(cache_again).duplicate(true),"detached_native_model":true,"detached_native_ai":true,"descriptor_validated":true,"live_scene_assigned":false,"view_mounted":false,"durable_save_qualified":false,"cold_process_qualified":false}

# Future engine-only, read-only precommit guard. A separate future mount
# controller must first construct the actual native R46 view in an isolated
# viewport while the old route remains untouched. This method never mounts,
# swaps, enables input/process, destroys the old scene, or creates a slot.
func verify_isolated_staged_view(v,stage:Dictionary,old_view)->Dictionary:
	if not stage.get("ok",false) or not stage.get("detached_native_model",false) or not stage.get("detached_native_ai",false) or stage.get("live_scene_assigned",true) or not Scope.active_view(v) or not Scope.controller(stage.model,stage.bot) or not is_same(v.sim,stage.model) or not is_same(v.bots,stage.bot):return _fail("staged_exact_native_binding")
	if not is_instance_valid(old_view) or not v.is_inside_tree() or not old_view.is_inside_tree() or v==old_view or v.get_tree()!=old_view.get_tree() or v.get_tree().current_scene!=old_view or v.get_viewport()==old_view.get_viewport():return _fail("staged_isolation_or_old_route")
	# R335: a distinct viewport alone does not prove a distinct native
	# model/controller. Require actual old authority still separately owned.
	if is_same(old_view.get("sim"),v.sim) or is_same(old_view.get("bots"),v.bots):return _fail("staged_old_native_authority_alias")
	# Capture full exact deployment cache from the *original validated
	# session*, not only Phase2's dirty flag. The renderer/native setup may
	# have touched the cache during staging; never certify a changed cache.
	var expected_cache:Variant=stage.get("expected_deployment_cache")
	if not _keys(expected_cache,["dirty","indices","sha256"]) or not expected_cache.dirty is bool or not _hex(expected_cache.indices,FOG_SIZE*8) or not expected_cache.sha256 is String or expected_cache.indices.sha256_text()!=expected_cache.sha256:return _fail("staged_original_cache_pin")
	var current_cache:Dictionary=_cache_capture(v.sim)
	if not current_cache.ok or _cache_body(current_cache)!=expected_cache:return _fail("staged_cache_changed_before_reencode")
	# The isolated renderer must own the new native tower signal exactly
	# once; the existing detached bot must remain its sole satellite
	# delivery listener. Wrong/duplicate/stale scene callbacks are a HOLD.
	var tower_callbacks:Array=v.sim.watchtower_fired.get_connections()
	var satellite_callbacks:Array=v.sim.satellite_delivered.get_connections()
	if tower_callbacks.size()!=1 or satellite_callbacks.size()!=1:return _fail("staged_native_signal_count")
	var tower:Callable=tower_callbacks[0].get("callable",Callable())
	var satellite:Callable=satellite_callbacks[0].get("callable",Callable())
	if not tower.is_valid() or tower.get_object()!=v or tower.get_method()!=&"on_tower_fired" or not tower.get_bound_arguments().is_empty():return _fail("staged_native_tower_callback")
	if not satellite.is_valid() or satellite.get_object()!=v.bots or satellite.get_method()!=&"_observe_satellite_delivery" or not satellite.get_bound_arguments().is_empty():return _fail("staged_native_satellite_callback")
	var vp:Viewport=v.get_viewport()
	if not v.match_paused or v.is_processing() or v.is_processing_input() or v.is_processing_unhandled_input() or not vp.gui_disable_input or vp.disable_3d or v.pending!="" or v.rally_mode or not v.touch.positions.is_empty():return _fail("staged_clock_or_input_not_held")
	if is_instance_valid(v.web_readback_timer) and not v.web_readback_timer.is_stopped():return _fail("staged_web_observer_not_held")
	# R321-R329 placement ink is a derived, model-instance-scoped preview.
	# A fresh staged paused view must not leak an old touch/candidate.
	if not v.r316_attempt_kind.is_empty() or not v.r316_cache_key.is_empty() or not v.r316_cached_preview.is_empty() or (is_instance_valid(v.r316_ink) and v.r316_ink.is_visible_in_tree()):return _fail("staged_transient_placement_not_clear")
	if not is_instance_valid(v.pause_ui) or is_instance_valid(v.pause_ui.save_button) or not is_instance_valid(v.camera) or v.r301_battle_hud==null or not v.r301_battle_hud.active(v):return _fail("staged_native_hud_or_pause_mount")
	var plan:Dictionary=stage.view_plan
	if v.sim.ticks!=plan.expected_tick or v.sight_now!=plan.expected_current or v.sight_then!=plan.expected_explored or not v.camera.position.is_equal_approx(plan.expected_camera_position) or not v.match_camera_offset.is_equal_approx(plan.actual_camera_offset):return _fail("staged_native_fog_or_camera")
	var phase=Phase3.new()
	var ai:Dictionary=phase._ai_capture(v.bots)
	if not ai.ok:return _fail("staged_native_ai_capture")
	var actual_view:Dictionary=phase._view_capture(v)
	var packed:Dictionary=phase._pack_text({"ai":ai.data,"view":actual_view})
	if not packed.ok or packed.text!=stage.expected_ai_view_records_text:return _fail("staged_native_ai_view_reencode")
	var model:Dictionary=Phase2.new().encode_component(v.sim)
	if not model.ok or model.text!=stage.expected_phase2_text:return _fail("staged_native_model_reencode")
	var after_cache:Dictionary=_cache_capture(v.sim)
	if not after_cache.ok or _cache_body(after_cache)!=expected_cache:return _fail("staged_cache_changed_after_reencode")
	# A successful future actual guard is only an isolated renderer witness.
	# Cold process continuation and approved route commit remain separate.
	return {"ok":true,"isolated_staged_view_verified":true,"old_route_still_current":true,"native_model_ai_view_reencode_verified":true,"actual_original_deployment_cache_reencode_verified":true,"actual_native_exact_signal_owners_verified":true,"clock_and_input_held":true,"live_scene_assigned":false,"durable_save_qualified":false,"cold_process_qualified":false}
