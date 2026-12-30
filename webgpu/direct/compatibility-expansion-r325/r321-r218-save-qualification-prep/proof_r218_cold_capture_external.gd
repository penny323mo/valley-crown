extends SceneTree
## Future isolated native-only proof; NOT a shipped project resource.
## No user slot, network, game-service or live route swap. One explicit
## private temporary output, authorized only by qualification runner.
## Exact headless private flags required. Real original native scene and
## ordinary model/AI advancement only; no fixture bank/damage/positions.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Stage=preload("res://frontier_r218_full_session_stage.gd")
const Phase2=preload("res://frontier_r218_actor_site_snapshot.gd")
const Phase3=preload("res://frontier_r218_ai_fog_view_snapshot.gd")
const SCENE=preload("res://frontier_r46_parallel_fronts_view.tscn")
const OPENING_TICKS:=120
const CONTINUE_TICKS:=39
var evidence:Dictionary={"schema":"vc-r218-detached-session-native-witness/1","actual_fixture_grants":false,"actual_fixture_positions":false,"actual_fixture_damage":false,"actual_browser":false,"actual_durable_slot":false,"actual_cold_process":false,"actual_view_restored":false}
func _initialize():call_deferred("run")
func _finish(ok:bool,why:String):
	evidence["pass"]=ok;evidence["reason"]=why
	print("R218_DETACHED_NATIVE "+JSON.stringify(evidence));quit(0 if ok else 1)
func _digest(g,bot)->Dictionary:
	var model:Dictionary=Phase2.new().encode_component(g)
	if not model.ok:return {"ok":false,"reason":"model_"+model.reason}
	var phase=Phase3.new();var actual:Dictionary=phase._ai_capture(bot)
	if not actual.ok:return actual
	var ai:Dictionary=phase._pack_text(actual.data)
	if not ai.ok:return ai
	var cache:Dictionary=Stage.new()._cache_capture(g)
	if not cache.ok:return cache
	return {"ok":true,"model_sha256":model.text.sha256_text(),"ai_sha256":ai.text.sha256_text(),"cache_dirty":cache.dirty,"cache_sha256":cache.sha256,"tick":g.ticks}
func _arg(prefix:String)->String:
	var found:PackedStringArray=[]
	for a:String in OS.get_cmdline_user_args():
		if a.begins_with(prefix):found.append(a.substr(prefix.length()))
	return found[0] if found.size()==1 else ""
func _cold_readonly(path:String,expected_sha:String,expected_model:String,expected_ai:String,expected_cache:String,expected_dirty:String):
	# External private snapshot prepared separately by authorized isolated
	# harness. This witness never creates or emits full saved hidden state.
	# Restrict to explicitly supplied external temporary file, never res://,
	# user://, old slots or any actual project directory.
	if not path.is_absolute_path() or path!=OS.get_environment("VC_R218_PRIVATE_CAPTURE") or not path.ends_with("/private/r218-session.capture") or path.contains("/../") or path.contains("/./") or expected_sha.length()!=64 or expected_model.length()!=64 or expected_ai.length()!=64 or expected_cache.length()!=64 or expected_dirty not in ["0","1"] or not FileAccess.file_exists(path):_finish(false,"cold_input_scope");return
	var f:=FileAccess.open(path,FileAccess.READ)
	if f==null or f.get_length()>Stage.MAX_TEXT:_finish(false,"cold_input_limit");return
	var text:String=f.get_as_text();f.close()
	if text.sha256_text()!=expected_sha:_finish(false,"cold_input_sha");return
	var staged:Dictionary=Stage.new().stage_session(text)
	if not staged.ok:_finish(false,"cold_stage_"+staged.reason);return
	var g=staged.model;var bot=staged.bot
	var first:Dictionary=_digest(g,bot)
	if not first.ok:_finish(false,"cold_initial_"+first.reason);return
	for i:int in CONTINUE_TICKS:
		g.advance_ticks(1);bot.update()
		if g.winner>=0:_finish(false,"cold_match_ended_before_bound");return
	var final:Dictionary=_digest(g,bot)
	evidence.actual_cold_process=true;evidence.actual_input_sha=expected_sha;evidence.initial=first;evidence.final=final
	_finish(final.ok and final.model_sha256==expected_model and final.ai_sha256==expected_ai and final.cache_sha256==expected_cache and final.cache_dirty==(expected_dirty=="1") and final.tick==first.tick+CONTINUE_TICKS,"cold_model_ai_continuation" if final.ok else "cold_final_failure")
func run():
	if DisplayServer.get_name()!="headless" or OS.has_feature("web") or "--r218-save-witness" not in OS.get_cmdline_user_args() or not Scope.Model.r218_native_requested() or current_scene!=null:_finish(false,"isolated_native_fixture_required");return
	var cold:=_arg("--r218-cold-input=")
	if not cold.is_empty():
		_cold_readonly(cold,_arg("--r218-cold-sha="),_arg("--r218-cold-end-model="),_arg("--r218-cold-end-ai="),_arg("--r218-cold-end-cache="),_arg("--r218-cold-end-dirty="));return
	# The actual local, new, isolated view, never the user's existing route.
	var v=SCENE.instantiate();root.add_child(v);current_scene=v
	await process_frame
	if not Scope.scene(v) or not v.title_active or not v.start_lab(6,true):_finish(false,"native_six_actual_opening");return
	v.set_process(false)
	if not Scope.active_view(v) or not v.sim.r218_identity() or not Scope.controller(v.sim,v.bots) or v.sim.ticks!=0:_finish(false,"native_six_exact_scope");return
	if v.compact_v9_slot_active() or v.compact_v7_slot_active() or v.compact_v8_slot_active() or v.compact_v6_slot_active():_finish(false,"old_slot_policy_unexpected");return
	# One genuine ordinary native step and view refresh per simulation tick.
	# This preserves native current/explored/remembered observation history.
	for i:int in OPENING_TICKS:
		v.advance_one();v.refresh(0.0)
		if v.sim.winner>=0:_finish(false,"opening_ended_before_capture");return
	var g=v.sim;var bot=v.bots
	if g.ticks!=OPENING_TICKS or bot.observed_orders.is_empty() or g.sites.is_empty() or not g.people.values().any(func(a):return a.hp>0. and (a.cargo>0 or not a.path.is_empty())):_finish(false,"HOLD_natural_progress_or_paid_site_absent");return
	v.set_match_paused(true)
	if not v.match_paused:_finish(false,"native_pause_failed");return
	# R321 new placement feedback is derived from an active gesture only.
	# A stable pause must contain neither a visible preview nor cache data;
	# never carry a viewport-local Node or prior model-instance ID forward.
	if not v.r316_attempt_kind.is_empty() or not v.r316_cached_preview.is_empty() or not v.r316_cache_key.is_empty() or (is_instance_valid(v.r316_ink) and v.r316_ink.is_visible_in_tree()):_finish(false,"r321_transient_placement_not_clear");return
	evidence["r321_native_transient_placement_clear"]=true
	var stage_codec=Stage.new();var stored:Dictionary=stage_codec.encode_session(v)
	if not stored.ok:_finish(false,"native_full_capture_"+stored.reason);return
	# Exact external private stage capture only. Runner supplies a unique path,
	# starts a distinct fresh process, and deletes only this generated file.
	var outpath:=_arg("--r218-cold-output=")
	if outpath.is_empty() or outpath!=OS.get_environment("VC_R218_PRIVATE_CAPTURE") or not outpath.is_absolute_path() or not outpath.ends_with("/private/r218-session.capture") or outpath.contains("/../") or outpath.contains("/./") or FileAccess.file_exists(outpath):_finish(false,"cold_output_scope");return
	var output:=FileAccess.open(outpath,FileAccess.WRITE)
	if output==null:_finish(false,"cold_output_open");return
	output.store_string(stored.text);output.flush();output.close()
	if FileAccess.get_sha256(outpath)!=stored.text.sha256_text():_finish(false,"cold_output_digest");return
	evidence["actual_private_cold_capture_written"]=true
	evidence.actual_snapshot_sha256=stored.text.sha256_text();evidence.actual_snapshot_bytes=stored.text.to_utf8_buffer().size();evidence.actual_capture_tick=g.ticks;evidence.native_actor_count=g.people.size();evidence.native_site_count=g.sites.size();evidence.native_ai_orders=bot.observed_orders.size()
	var staged:Dictionary=stage_codec.stage_session(stored.text)
	if not staged.ok:_finish(false,"detached_stage_"+staged.reason);return
	var restored=staged.model;var resumed=staged.bot
	if is_same(g,restored) or is_same(bot,resumed):_finish(false,"detached_object_identity");return
	var before:Dictionary=_digest(g,bot);var restored_before:Dictionary=_digest(restored,resumed)
	if not before.ok or before!=restored_before:_finish(false,"source_stage_initial_reencode");return
	evidence.initial=before
	# Original real native view continues; restored native model/AI steps
	# normally in separate objects. No actual restored view is manufactured.
	v.set_match_paused(false)
	var expected_explored:PackedByteArray=staged.view_plan.expected_explored.duplicate()
	var phase=Phase3.new();var latest:=PackedByteArray()
	for i:int in CONTINUE_TICKS:
		v.advance_one();v.refresh(0.0)
		restored.advance_ticks(1);resumed.update()
		if g.winner>=0 or restored.winner>=0:_finish(false,"continued_match_ended_before_bound");return
		var r:Dictionary=Phase2.new()._payload(restored)
		if not r.ok:_finish(false,"detached_model_payload");return
		latest=phase._native_current(r.data,restored)
		for cell:int in latest.size():
			if latest[cell]>0:expected_explored[cell]=128
		if latest!=v.sight_now or expected_explored!=v.sight_then:_finish(false,"native_fog_continuation_mismatch");return
	v.set_match_paused(true)
	var after:Dictionary=_digest(g,bot);var resumed_after:Dictionary=_digest(restored,resumed)
	evidence.original_end=after;evidence.restored_end=resumed_after;evidence.actual_continued_ticks=g.ticks-OPENING_TICKS;evidence.actual_native_fog_match=latest==v.sight_now and expected_explored==v.sight_then
	# Actual cold-process proof needs a new process reading exact same
	# private serialized bytes. This read-only in-memory witness does not
	# falsely claim that additional criterion or any durable UI/storage.
	_finish(after.ok and after==resumed_after and after.tick==OPENING_TICKS+CONTINUE_TICKS,"actual_detached_native_continuation" if after.ok else "native_final_reencode_failure")
