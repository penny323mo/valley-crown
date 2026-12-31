extends SceneTree
## HEADLESS STATE-MACHINE FIXTURE ONLY. Synthetic same-page host attestation
## tests actual native state and viewport transitions, never actual GPU evidence.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Bridge=preload("res://frontier_r61_native_presentation_bridge.gd")
const WIRE="vc-r61-four-presentation-lease/1"
var failures:Array[String]=[]
var receipt:Dictionary={"schema":"vc-r62-native-presentation-state-machine-proof/1","headless":true,"synthetic_host_attestation_for_native_state_only":true,"actual_gpu":false,"actual_browser_overlay":false,"actual_pixels":false,"screenshot":false,"export":false,"deployment":false,"pass":false}
var serial:=0
var g
var b
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	if b!=null:
		if process_frame.is_connected(b.publish):process_frame.disconnect(b.publish)
		b.dispose()
	if is_instance_valid(g) and g.is_inside_tree():root.remove_child(g);g.queue_free()
	receipt["failures"]=failures;receipt["pass"]=failures.is_empty()
	print("R62_NATIVE_LEASE_STATE_MACHINE ",JSON.stringify(receipt))
	quit(0 if failures.is_empty() else 1)
func _request(t:String,p:Dictionary,id:String,changes:Dictionary={})->Dictionary:
	var offer:Dictionary=p.presentation_lease.offer
	serial+=1
	var q:Dictionary={"schema":WIRE,"type":t,"request_id":serial,"session":p.session,"model_instance":offer.model_instance,"lease_id":id}
	if t!="lease_release":
		# Intentionally synthetic header. A Godot headless run cannot prove
		# WebGL2 draw/fence or actual Three overlay; never report this as GPU.
		q.merge({"sequence":offer.sequence,"tick":offer.tick,"token":offer.token,"frame":{"source_session":offer.session,"source_sequence":offer.sequence,"source_tick":offer.tick,"backend":"webgl2","context_confirmed":true,"frame_submitted":true,"gpu_completion_observed":true}})
	if t=="lease_activate":q["overlay_visible"]=true
	q.merge(changes,true)
	return b.dispatch(JSON.stringify(q))
func _same_identity(p:Dictionary,session:int,model:String)->bool:
	return p.active and p.session==session and p.presentation_lease.offer.model_instance==model and str(g.sim.get_instance_id())==model
func _arm_activate(p:Dictionary)->Dictionary:
	var armed:Dictionary=_request("lease_acquire",p,"")
	if not check(armed.accepted and armed.snapshot.presentation_lease.state=="armed" and not g.camera.get_viewport().disable_3d,"acquire ACK keeps true native 3D enabled"):
		return {}
	var next:Dictionary=armed.snapshot
	var id:String=next.presentation_lease.lease_id
	var active:Dictionary=_request("lease_activate",next,id)
	if not check(active.accepted and active.snapshot.presentation_lease.state=="active" and g.camera.get_viewport().disable_3d and active.snapshot.presentation_lease.native_changed_3d,"only accepted synthetic activation changes actual native 3D viewport"):
		return {}
	return active.snapshot
func run():
	g=Scene.instantiate()
	root.add_child(g)
	await process_frame
	b=Bridge.new(g,true)
	g.spacing_render_bridge=b
	check(not b.snapshot().active,"no active prestart native data")
	check(g.title_new.is_visible_in_tree() and not g.title_new.disabled,"real native start button")
	g.title_new.pressed.emit()
	for i:int in 6:
		await process_frame
		if Scope.active_view(g):break
	if not check(Scope.active_view(g),"real R50 four-player native view + controller"):finish();return
	# Real process_frame watchdog, no actual web host in this headless test.
	process_frame.connect(b.publish)
	var p:Dictionary=b.snapshot(true)
	if not check(p.active and p.schema==WIRE and p.lineage==51 and not g.camera.get_viewport().disable_3d,"actual native 3D active with new wire"):finish();return
	var session:int=p.session
	var model:String=p.presentation_lease.offer.model_instance
	receipt["actual_session"]=session;receipt["actual_model_instance"]=model
	receipt["opening_tick"]=g.sim.ticks
	var rejected:Dictionary=b.dispatch(JSON.stringify({"schema":"vc-r53-spacing-three-render/1","type":"snapshot"}))
	check(not rejected.accepted and not g.camera.get_viewport().disable_3d,"old external wire rejected without suspension")
	p=rejected.snapshot
	rejected=_request("lease_acquire",p,"",{"model_instance":"wrong"})
	check(not rejected.accepted and not g.camera.get_viewport().disable_3d,"wrong actual model rejected")
	p=rejected.snapshot
	rejected=_request("lease_acquire",p,"",{"token":"forged"})
	check(not rejected.accepted and not g.camera.get_viewport().disable_3d,"wrong offer rejected")
	p=rejected.snapshot
	rejected=_request("lease_activate",p,"unarmed")
	check(not rejected.accepted and not g.camera.get_viewport().disable_3d,"early activation denied while true native fallback remains")
	p=_arm_activate(rejected.snapshot)
	if p.is_empty():finish();return
	var active_tick:int=g.sim.ticks
	receipt["active_tick"]=active_tick
	receipt["active_actual_viewport_disable_3d"]=g.camera.get_viewport().disable_3d
	check(_same_identity(p,session,model),"same actual session retained during lease")
	var id:String=p.presentation_lease.lease_id
	var renewal_offer:Dictionary=p
	var renewed:Dictionary=_request("lease_renew",renewal_offer,id)
	if not check(renewed.accepted and renewed.snapshot.presentation_lease.state=="active" and renewed.snapshot.presentation_lease.ack_frame_sequence==renewal_offer.sequence,"distinct offered frame renewal accepted"):
		finish();return
	var expiry:int=b.lease_deadline
	var replay:Dictionary=_request("lease_renew",renewal_offer,id)
	check(not replay.accepted and b.lease_deadline<=expiry,"consumed exact proof rejected; expiry not extended")
	# No frame heartbeat (including no passive snapshot) until actual
	# native watchdog independently restores the previously enabled viewport.
	var wait_start:=Time.get_ticks_msec()
	while b.state!="native" and Time.get_ticks_msec()-wait_start<4200:
		await process_frame
	var after:Dictionary=b.snapshot()
	receipt["expired_actual_viewport_disable_3d"]=g.camera.get_viewport().disable_3d
	receipt["expired_tick"]=g.sim.ticks
	receipt["actual_expiry_reason"]=after.presentation_lease.reason
	check(after.presentation_lease.state=="native" and not g.camera.get_viewport().disable_3d and after.presentation_lease.reason=="lease_expired","actual heartbeat expiry restores true native property without host release")
	check(g.sim.ticks>active_tick and _same_identity(after,session,model),"actual native simulation advanced while leased and retained identity on fallback")
	p=_arm_activate(after)
	if p.is_empty():finish();return
	# Existing pause callback, not a lease command or model reset.
	g.pause_ui.toggle_requested.emit()
	await process_frame
	var paused:Dictionary=b.snapshot()
	receipt["actual_user_pause"]=g.match_paused
	receipt["actual_paused_tick"]=g.sim.ticks
	receipt["paused_actual_viewport_disable_3d"]=g.camera.get_viewport().disable_3d
	check(g.match_paused and paused.presentation_lease.state=="native" and not g.camera.get_viewport().disable_3d and _same_identity(paused,session,model),"real native user pause independently restores display without releasing pause")
	var denied:Dictionary=_request("lease_acquire",paused,"")
	check(not denied.accepted and g.match_paused and not g.camera.get_viewport().disable_3d,"paused native battle cannot acquire lease")
	g.pause_ui.toggle_requested.emit()
	await process_frame
	p=_arm_activate(b.snapshot())
	if p.is_empty():finish();return
	var released:Dictionary=_request("lease_release",p,p.presentation_lease.lease_id)
	check(released.accepted and released.snapshot.presentation_lease.state=="native" and not g.camera.get_viewport().disable_3d and _same_identity(released.snapshot,session,model),"explicit release restores actual native property and identity")
	receipt["last_tick"]=g.sim.ticks
	check(not g.capture_realm_session().ok and not is_instance_valid(g.pause_ui.save_button),"no save path acquired")
	finish()
