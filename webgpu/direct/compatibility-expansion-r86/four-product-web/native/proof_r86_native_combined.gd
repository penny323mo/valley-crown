extends SceneTree
## Future headless actual native-state test only, synthetic host attestation
## explicitly marked. No actual GPU, browser, overlay, pixels or screenshot.
const Bridge=preload("res://frontier_r83_startup_transition_bridge.gd")
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const WIRE="vc-r83-four-watchdog-pulse-transition/1"
var failures:Array[String]=[]
var receipt:Dictionary={"schema":"vc-r86-native-combined-product-proof/1","headless":true,"synthetic_host_attestation_for_native_state_only":true,"actual_gpu":false,"actual_browser_overlay":false,"actual_pixels":false,"screenshot":false,"export":false,"deployment":false,"pass":false}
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
	print("R86_NATIVE_COMBINED_PRODUCT_PROOF ",JSON.stringify(receipt))
	quit(0 if failures.is_empty() else 1)
func request_intent(p:Dictionary,explicit:bool=true)->Dictionary:
	serial+=1
	var o:Dictionary=p.presentation_lease.offer
	return b.dispatch(JSON.stringify({"schema":WIRE,"type":"startup_prepare","request_id":serial,"session":o.session,"model_instance":o.model_instance,"explicit_user_opt_in":explicit}))
func prepare(p:Dictionary,explicit:bool=true)->Dictionary:
	var before_pulse:int=b.transition_clock_pulses
	var mode:int=g.process_mode
	var q:Dictionary=request_intent(p,explicit)
	if not q.get("deferred_native_startup_intent",false):return q
	check(g.process_mode==mode and not g.camera.get_viewport().disable_3d and b.transition_state=="native" and not b.pending_startup_intent.is_empty(),"actual requested intent leaves native scene processing/visible before pulse")
	var result:Dictionary=await b.startup_intent_resolved
	var ack:Dictionary=result.get("startup_watchdog_ack",{})
	check(result.accepted and ack.get("actual_process_callback")==true and ack.get("request_pulse")==before_pulse and int(ack.get("accepted_pulse",0))>before_pulse and ack.get("accepted_pulse")==result.snapshot.startup_transition.actual_watchdog_pulses and ack.get("clock_monotonic_ms")==result.snapshot.startup_transition.actual_watchdog_last_pulse_ms and result.get("startup_eligibility",{}).get("watchdog_post_intent_native_process_pulse")==true,"actual distinct native root process pulse acknowledged before freeze")
	receipt["actual_watchdog_ack"]=ack.duplicate(true)
	return result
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
	check(g.title_new.name=="NewSpacingFour" and g.title_new.text=="開始戰局","actual R67 title control")
	g.title_new.pressed.emit()
	for i:int in 6:
		await process_frame
		if Scope.active_view(g):break
	if not check(Scope.active_view(g),"actual native four-player model"):finish();return
	if not check(b._start_transition_clock(),"actual independent PROCESS_MODE_ALWAYS root watchdog"):finish();return
	# Actual native materials and actual HUD tree on this exact new source.
	var hd:Dictionary=g.r70_native_hd_receipt()
	var hud:Dictionary=g.r70_native_hud_receipt()
	var keep:Dictionary=g.r78_detailed_keep_receipt()
	var env:Dictionary=g.r82_native_environment_receipt()
	var arch:Dictionary=g.r82_native_architecture.receipt(g)
	var worker:Dictionary=g.r83_worker_detail.receipt(g)
	# Bounded observation only: actual scene refresh and layout can complete
	# after active scope first appears. No fake asset binding or geometry.
	for i:int in 6:
		if _hd_bound(hd,keep) and _hud_bound(hud) and env.get("actual_normal_maps_bound",false):break
		await process_frame
		hd=g.r70_native_hd_receipt();hud=g.r70_native_hud_receipt();keep=g.r78_detailed_keep_receipt();env=g.r82_native_environment_receipt();arch=g.r82_native_architecture.receipt(g);worker=g.r83_worker_detail.receipt(g)
	receipt["actual_native_hd"]=hd;receipt["actual_native_hud"]=hud;receipt["actual_native_detailed_keep"]=keep.duplicate(true);receipt["actual_native_environment"]=env.duplicate(true);receipt["actual_native_architecture"]=arch.duplicate(true);receipt["actual_native_worker_detail"]=worker.duplicate(true);receipt["actual_native_tactical_camera"]=g.r86_tactical_camera_receipt.duplicate(true)
	check(_hd_bound(hd,keep),"actual 2K ground and own central stone material bindings")
	# Inspect the actual retained R51 compound mesh, not a sibling route.
	var query:MeshInstance3D=g.r78_detailed_keep.original
	var query_triangles:int=0
	var query_surfaces:int=0
	if is_instance_valid(query) and query.mesh!=null:
		query_surfaces=query.mesh.get_surface_count()
		for i:int in range(query_surfaces):
			var arrays:Array=query.mesh.surface_get_arrays(i)
			if arrays[Mesh.ARRAY_INDEX]!=null and arrays[Mesh.ARRAY_INDEX].size()>0:
				query_triangles+=int(arrays[Mesh.ARRAY_INDEX].size()/3)
			elif arrays[Mesh.ARRAY_VERTEX]!=null:query_triangles+=int(arrays[Mesh.ARRAY_VERTEX].size()/3)
	receipt["actual_old_query_surface_count"]=query_surfaces
	receipt["actual_old_query_mesh_triangles"]=query_triangles
	check(query_surfaces==23 and query_triangles==8570,"actual R51 native retained 23-surface 8570-triangle query mesh")
	check(_hud_bound(hud),"actual native HUD mounted with safe layout and retained command identities")
	# Worker upgrade may be deferred until the current projected-size gate;
	# report only genuinely active current rows, never manufacture opening proof.
	check(worker.get("schema")=="vc-r83-native-worker-detail/1" and worker.get("current_onscreen_worker_rows",[]).size()<=4 and worker.get("current_onscreen_worker_rows",[]).all(func(r):return r.get("old_body_triangles")==5150 and r.get("authored_detail_body_triangles")==16816 and r.get("native_tool_triangles")==264 and r.get("same_native_skin_animation_and_body_transform")==true),"actual worker presentation receipt, retained native animation")
	var tactical:Dictionary=g.r86_tactical_camera_receipt.duplicate(true)
	# If the native safe fit algorithm declines closer framing this is recorded
	# as a real camera quality hold, not a synthetic passing visual upgrade.
	check(not tactical.get("applied",false) or (tactical.get("basis_unchanged")==true and tactical.get("input_projection_unchanged")==true and float(tactical.get("new_size",999.))<float(tactical.get("old_size",0.))),"actual tactical frame preserves native camera basis/input when applied")
	check(env.get("schema")=="vc-r82-native-environment/1" and env.get("actual_normal_maps_bound",false) and env.get("normal_source_pixels")==[1024,1024] and env.get("normal_source_sha256")==["c8591f9b01112d33c9227d62ec2a9d0cfccdb08bc7e24c204031d9456c14e957","a1225243fbb67d244bf36ab8493c7a961dfbe9f7461f5c3bdd8abf0685d86b12"] and env.get("native_authored_forest_admitted")==false and env.get("actual_active_grove_count")==0 and env.get("actual_current_groves",[])==[] and env.get("actual_prior_native_photo_groves",[]).all(func(r):return r.get("actual_existing_native_photo_mesh")==true),"actual R85 authored forest quality HOLD, unchanged native current photo grove and normal binding")
	var p:Dictionary=b.snapshot(true)
	var identity:String=p.presentation_lease.offer.model_instance
	var sid:int=p.session
	var original_mode:int=g.process_mode
	# A stopped actual root process must deny new startup, not bypass safety.
	b.transition_clock.set_process(false)
	p=b.snapshot()
	var stopped:Dictionary=request_intent(p,true)
	check(not stopped.accepted and stopped.get("startup_eligibility",{}).get("watchdog_running")==false and g.process_mode==original_mode and not g.camera.get_viewport().disable_3d,"actual nonprocessing watchdog cannot freeze scene")
	receipt["stopped_clock_gates"]=stopped.get("startup_eligibility",{}).duplicate(true)
	b.transition_clock.set_process(true)
	await create_timer(.15,true).timeout
	p=b.snapshot()
	var queued:Dictionary=request_intent(p,true)
	check(queued.get("deferred_native_startup_intent",false) and g.process_mode==original_mode,"actual queued intent leaves native visible")
	b.transition_clock.set_process(false)
	await create_timer(.25,true).timeout
	var cancelled_before_pulse:Dictionary=b.snapshot()
	check(cancelled_before_pulse.startup_transition.state=="native" and g.process_mode==original_mode and b.pending_startup_intent.is_empty() and not g.camera.get_viewport().disable_3d,"actual queued request cancelled when watchdog stopped before pulse")
	receipt["actual_no_freeze_when_clock_stopped_after_intent"]=true if cancelled_before_pulse.startup_transition.state=="native" and g.process_mode==original_mode and b.pending_startup_intent.is_empty() else false
	b.transition_clock.set_process(true)
	await create_timer(.15,true).timeout
	p=b.snapshot()
	# Native rejects a real false opt-in with independently sampled gates.
	var denied_intent:Dictionary=await prepare(p,false)
	check(not denied_intent.accepted and denied_intent.reason=="startup_live_intent_ineligible" and denied_intent.startup_eligibility.explicit_opt_in==false and denied_intent.snapshot.startup_transition.state=="native" and g.process_mode==original_mode,"explicit consent rejection has actual per-gate receipt, no scene mutation")
	receipt["actual_rejected_gates"]=denied_intent.get("startup_eligibility",{})
	# Deliberately age original publication past existing offer TTL; native
	# ticks must advance normally and old offer must actually fail R61 check.
	await create_timer(1.6,true).timeout
	check(not b._verify_offer(p.presentation_lease.offer) and g.sim.ticks>p.tick,"old R61 frame offer expired while native simulation advanced")
	receipt["old_offer_tick"]=p.tick;receipt["native_tick_before_atomic_intent"]=g.sim.ticks
	var arm:Dictionary=await prepare(p)
	check(arm.get("startup_eligibility",{}).size()>=17 and arm.get("startup_eligibility",{}).values().all(func(ok):return ok==true),"actual transition gate evidence all passed")
	receipt["actual_accepted_gates"]=arm.get("startup_eligibility",{});receipt["initial_accepted_watchdog_ack"]=arm.get("startup_watchdog_ack",{}).duplicate(true)
	check(arm.snapshot.tick>=receipt.native_tick_before_atomic_intent and arm.snapshot.tick>p.tick,"atomic transition samples actual current native tick, not old offer")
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
	p=b.snapshot();arm=await prepare(p)
	if not check(arm.accepted and arm.snapshot.startup_transition.state=="preparing","second explicit startup accepted"):finish();return
	var cancelled:Dictionary=cancel(arm.snapshot)
	check(cancelled.accepted and cancelled.snapshot.startup_transition.state=="native" and g.process_mode==original_mode and not g.camera.get_viewport().disable_3d,"explicit startup cancel restores actual native")
	p=b.snapshot();arm=await prepare(p)
	if not check(arm.accepted and arm.snapshot.startup_transition.state=="preparing","third explicit startup accepted for real timeout test"):finish();return
	var expires:=Time.get_ticks_msec()+Bridge.FREEZE_MAX_MS+2500
	while b.transition_state=="preparing" and Time.get_ticks_msec()<expires:
		await create_timer(.2,true).timeout
	p=b.snapshot()
	check(p.startup_transition.state=="native" and p.startup_transition.reason=="startup_transition_expired" and not p.startup_transition.native_changed_process and g.process_mode==original_mode and not g.camera.get_viewport().disable_3d and p.session==sid and str(g.sim.get_instance_id())==identity,"actual bounded startup timeout restores same native model and viewport")
	receipt["actual_expiry_reason"]=p.startup_transition.reason;receipt["last_tick"]=g.sim.ticks
	check(not g.capture_realm_session().ok,"no new save integration")
	finish()

func _hd_bound(h:Dictionary,k:Dictionary)->bool:
	if h.get("schema")!="vc-r70-native-four-hd-bindings/1" or not bool(h.get("native_ground_actual_bound",false)) or h.get("ground_source_pixels")!=[2048,2048] or h.get("ground_source_sha256")!=["8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113","e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79"]:return false
	if not h.get("actual_own_warden_structural_slots",[]).is_empty() or h.get("old_query_structural_slots_not_rendered",[]).is_empty():return false
	if k.get("schema")!="vc-r78-native-detailed-keep-bindings/1" or not k.get("actual_visible_detail",false) or not k.get("original_visible_query_body_retained",false) or k.get("source_asset_sha256")!="111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42" or k.get("source_triangles")!=15600 or k.get("old_query_triangles")!=8570 or k.get("actual_mesh_roles",{}).size()!=6 or k.get("actual_mesh_roles",{}).get("stone_l1")!=7232:return false
	var rows:Array=k.get("native_2k_structural_slots",[])
	return rows.size()==1 and rows[0].role=="stone_l1" and rows[0].diffuse_pixels==2048 and rows[0].normal_pixels==1024 and rows[0].arm_pixels==1024 and rows[0].diffuse_sha256=="de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041"

func _hud_bound(h:Dictionary)->bool:
	if h.get("schema")!="vc-r72-native-hud-geometry/1" or not bool(h.get("actual_mounted",false)) or bool(h.get("actual_geometry_hold",true)) or not bool(h.get("actual_native_command_identity_retained",false)):return false
	# Headless cannot claim measured browser CSS. Only the actual native
	# logical reference and resulting real control rectangles are checked.
	if h.get("actual_css_scale")!=null or bool(h.get("actual_css_scale_measured",true)) or float(h.get("actual_layout_scale",0.))!=1. or h.get("actual_layout_scale_source")!="native_logical_reference_headless" or h.get("actual_web_css_viewport")!=[] or bool(h.get("actual_touch_reference_hold",true)):return false
	var safe:Array=h.get("actual_safe_rect",[])
	var rows:Dictionary=h.get("actual_controls",{})
	if safe.size()!=4 or safe[2]<=0. or safe[3]<=0.:return false
	for key:String in ["header","ledger","status","navigation","home","menu","pause","minimap","expand","commands","feedback"]:
		if not rows.has(key):return false
	for key:String in ["header","minimap","pause","menu","home","expand"]:
		var row:Dictionary=rows[key]
		if not row.visible:return false
		var r:Array=row.rect
		if r.size()!=4 or r[2]<=0. or r[3]<=0. or r[0]<safe[0]-2. or r[1]<safe[1]-2. or r[0]+r[2]>safe[0]+safe[2]+2. or r[1]+r[3]>safe[1]+safe[3]+2.:return false
		if key in ["pause","menu","home","expand"] and minf(float(r[2]),float(r[3]))<44.:return false
	return true
