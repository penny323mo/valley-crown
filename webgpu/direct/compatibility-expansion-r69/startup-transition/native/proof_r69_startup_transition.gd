extends SceneTree
## Future headless actual native-state test only, synthetic host attestation
## explicitly marked. No actual GPU, browser, overlay, pixels or screenshot.
const Bridge=preload("res://frontier_r69_startup_transition_bridge.gd")
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const WIRE="vc-r69-four-startup-transition/1"
var failures:Array[String]=[]
var receipt:Dictionary={"schema":"vc-r69-native-startup-state-proof/1","headless":true,"synthetic_host_attestation_for_native_state_only":true,"actual_gpu":false,"actual_browser_overlay":false,"actual_pixels":false,"screenshot":false,"export":false,"deployment":false,"pass":false}
var g
var b
var serial:=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	if b!=null:
		b.dispose()
	if is_instance_valid(g) and g.is_inside_tree():root.remove_child(g);g.queue_free()
	receipt["failures"]=failures;receipt["pass"]=failures.is_empty()
	print("R69_NATIVE_STARTUP_STATE_PROOF ",JSON.stringify(receipt))
	quit(0 if failures.is_empty() else 1)
func prepare(p:Dictionary)->Dictionary:
	serial+=1
	var o:Dictionary=p.presentation_lease.offer
	return b.dispatch(JSON.stringify({"schema":WIRE,"type":"startup_prepare","request_id":serial,"session":o.session,"model_instance":o.model_instance,"sequence":o.sequence,"tick":o.tick,"token":o.token,"explicit_user_opt_in":true}))
func commit(p:Dictionary)->Dictionary:
	serial+=1
	var t:Dictionary=p.startup_transition
	# Actual fixture only state machine; no actual GPU/overlay claimed.
	return b.dispatch(JSON.stringify({"schema":WIRE,"type":"startup_commit","request_id":serial,"session":t.frozen_session,"model_instance":t.frozen_model_instance,"sequence":t.frozen_sequence,"tick":t.frozen_tick,"nonce":t.nonce,"digest":t.digest,"overlay_visible":true,"frame":{"source_session":t.frozen_session,"source_sequence":t.frozen_sequence,"source_tick":t.frozen_tick,"backend":"webgl2","context_confirmed":true,"frame_submitted":true,"gpu_completion_observed":true}}))
func cancel(p:Dictionary)->Dictionary:
	serial+=1
	var t:Dictionary=p.startup_transition
	return b.dispatch(JSON.stringify({"schema":WIRE,"type":"startup_cancel","request_id":serial,"session":t.frozen_session,"model_instance":t.frozen_model_instance,"nonce":t.nonce}))
func run():
	g=Scene.instantiate();root.add_child(g);await process_frame
	b=Bridge.new(g,true);g.spacing_render_bridge=b
	check(g.title_new.name=="NewSpacingFour" and g.title_new.text=="開始戰局  ›","actual R67 title control")
	g.title_new.pressed.emit()
	for i:int in 6:
		await process_frame
		if Scope.active_view(g):break
	if not check(Scope.active_view(g),"actual native four-player model"):finish();return
	if not check(b._start_transition_clock(),"actual independent PROCESS_MODE_ALWAYS root watchdog"):finish();return
	var p:Dictionary=b.snapshot(true)
	var identity:String=p.presentation_lease.offer.model_instance
	var sid:int=p.session
	var original_mode:int=g.process_mode
	var arm:Dictionary=prepare(p)
	if not check(arm.accepted and arm.snapshot.startup_transition.state=="preparing" and g.process_mode==Node.PROCESS_MODE_DISABLED and not g.camera.get_viewport().disable_3d and not arm.snapshot.input_allowed and not g.match_paused,"actual freeze disables native processing/input, not native 3D or match pause"):finish();return
	var frozen:Dictionary=arm.snapshot
	var ft:Dictionary=frozen.startup_transition
	var pulses:int=ft.actual_watchdog_pulses
	# Actual elapsed native process frames and global watchdog; scene frozen.
	await create_timer(.6,true).timeout
	var heartbeat:Dictionary=b.snapshot()
	check(heartbeat.startup_transition.actual_watchdog_always_mode and heartbeat.startup_transition.actual_watchdog_outside_frozen_subtree and heartbeat.startup_transition.actual_watchdog_pulses>pulses and heartbeat.sequence>frozen.sequence and heartbeat.tick==frozen.tick and heartbeat.startup_transition.digest==ft.digest and heartbeat.startup_transition.nonce==ft.nonce and heartbeat.startup_transition.state=="preparing" and str(g.sim.get_instance_id())==identity,"actual same frozen digest across distinct sequence and elapsed native frames")
	serial+=1
	var denied:Dictionary=b.dispatch(JSON.stringify({"schema":WIRE,"type":"world_tap_px","request_id":serial,"session":sid,"sequence":heartbeat.sequence,"at":[100,100]}))
	check(not denied.accepted and denied.reason=="startup_transition_input_frozen" and g.sim.ticks==frozen.tick,"actual world input denied during native freeze")
	var active:Dictionary=commit(frozen)
	if not check(active.accepted and active.snapshot.presentation_lease.state=="active" and active.snapshot.presentation_lease.actual_viewport_disable_3d and active.snapshot.startup_transition.state=="native" and not active.snapshot.startup_transition.native_changed_process and g.process_mode==original_mode and str(g.sim.get_instance_id())==identity,"atomic native lease activation + same model process restore"):finish();return
	receipt["frozen_tick"]=frozen.tick;receipt["frozen_sequence"]=frozen.sequence;receipt["frozen_digest"]=ft.digest;receipt["heartbeat_sequence"]=heartbeat.sequence
	var start_tick:int=g.sim.ticks
	await create_timer(.5,true).timeout
	check(g.sim.ticks>start_tick,"actual native simulation resumed while only 3D leased")
	g.pause_ui.toggle_requested.emit();await process_frame
	var paused:Dictionary=b.snapshot()
	check(paused.paused and paused.presentation_lease.state=="native" and not g.camera.get_viewport().disable_3d and g.process_mode==original_mode,"actual pause restores native viewport without unpausing")
	g.pause_ui.toggle_requested.emit();await process_frame
	p=b.snapshot();arm=prepare(p)
	if not check(arm.accepted and arm.snapshot.startup_transition.state=="preparing","second explicit startup accepted"):finish();return
	var cancelled:Dictionary=cancel(arm.snapshot)
	check(cancelled.accepted and cancelled.snapshot.startup_transition.state=="native" and g.process_mode==original_mode and not g.camera.get_viewport().disable_3d,"explicit startup cancel restores actual native")
	p=b.snapshot();arm=prepare(p)
	if not check(arm.accepted and arm.snapshot.startup_transition.state=="preparing","third explicit startup accepted for real timeout test"):finish();return
	var expires:=Time.get_ticks_msec()+Bridge.FREEZE_MAX_MS+2500
	while b.transition_state=="preparing" and Time.get_ticks_msec()<expires:
		await create_timer(.2,true).timeout
	p=b.snapshot()
	check(p.startup_transition.state=="native" and p.startup_transition.reason=="startup_transition_expired" and not p.startup_transition.native_changed_process and g.process_mode==original_mode and not g.camera.get_viewport().disable_3d and p.session==sid and str(g.sim.get_instance_id())==identity,"actual bounded startup timeout restores same native model and viewport")
	receipt["actual_expiry_reason"]=p.startup_transition.reason;receipt["last_tick"]=g.sim.ticks
	check(not g.capture_realm_session().ok,"no new save integration")
	finish()
