extends "res://frontier_r61_native_presentation_bridge.gd"
## Distinct explicit startup transition; never accepts old external wire.
## Native authority freezes actual scene subtree only after explicit host
## request. Native still renders visibly. No match pause/save/model changes.
## An actual unchanged frozen packet can be presented, even if sequence has
## advanced due publication, because native independently verifies digest.
const R77_WIRE="vc-r77-four-live-intent-transition/1"
const R77_HOST="ValleyCrownR77StartupLeaseBridge"
const R77_STARTUP="vc-r77-atomic-frozen-visible-scene/1"
const FREEZE_MAX_MS=16000
var transition_state:="native"
var transition_reason:="initial"
var transition_nonce:=""
var transition_digest:=""
var transition_session:=0
var transition_model:=""
var transition_sequence:=0
var transition_tick:=-1
var transition_deadline:=0
var transition_prior_mode:=Node.PROCESS_MODE_INHERIT
var transition_view:WeakRef
var transition_changed_process:=false
var transition_clock:Timer
var transition_clock_pulses:=0

func _clock_tick():
	transition_clock_pulses+=1
	publish()

func _start_transition_clock()->bool:
	if is_instance_valid(transition_clock):return true
	var g=v()
	if not is_instance_valid(g) or not g.is_inside_tree():return false
	# Native independent watchdog/publication clock outside disabled view.
	# This Timer remains PROCESS_MODE_ALWAYS and does not rely on JS.
	transition_clock=Timer.new();transition_clock.name="R77NativeWatchdogClock"
	transition_clock.process_mode=Node.PROCESS_MODE_ALWAYS;transition_clock.wait_time=.10
	transition_clock.timeout.connect(_clock_tick)
	g.get_tree().root.add_child(transition_clock);transition_clock.start()
	return true

func _stop_transition_clock():
	if is_instance_valid(transition_clock):
		transition_clock.stop();transition_clock.queue_free()
	transition_clock=null

func input_allowed()->bool:
	return transition_state=="native" and super.input_allowed()

func _restore_transition(why:String):
	if transition_changed_process and transition_view!=null:
		var g=transition_view.get_ref()
		if is_instance_valid(g) and g.process_mode==Node.PROCESS_MODE_DISABLED:g.process_mode=transition_prior_mode
	transition_changed_process=false;transition_view=null
	transition_state="native";transition_reason=why;transition_nonce="";transition_digest="";transition_session=0;transition_model="";transition_sequence=0;transition_tick=-1;transition_deadline=0

func _restore(why:String):
	_restore_transition(why)
	super._restore(why)

func _watchdog():
	super._watchdog()
	if transition_state=="native":return
	var g=v()
	if Time.get_ticks_msec()>=transition_deadline:
		_restore_transition("startup_transition_expired");return
	if not _lease_scope() or session()!=transition_session or _actual_model()!=transition_model or not is_instance_valid(g) or transition_view==null or g!=transition_view.get_ref() or g.process_mode!=Node.PROCESS_MODE_DISABLED or not is_instance_valid(_vp()) or _vp().disable_3d:
		_restore_transition("startup_transition_scope_changed")

func _scene_digest(packet:Dictionary)->String:
	# Exact actual visible packet. Exclude only outer sequence/schema and
	# R61 per-publication offer; all world/camera/fog/entity/art/HUD state,
	# session/tick/native identity remains in the canonical hash.
	var source:Dictionary=packet.duplicate(false)
	for key:String in ["schema","sequence","presentation_lease","startup_transition"]:source.erase(key)
	return JSON.stringify(source,"",true,true).sha256_text()

func _transition_status()->Dictionary:
	var g=v()
	return {"schema":R77_STARTUP,"state":transition_state,"reason":transition_reason,"nonce":transition_nonce,"digest":transition_digest,"frozen_session":transition_session,"frozen_model_instance":transition_model,"frozen_sequence":transition_sequence,"frozen_tick":transition_tick,"remaining_ms":maxi(0,transition_deadline-Time.get_ticks_msec()) if transition_state!="native" else 0,"actual_native_process_disabled":is_instance_valid(g) and g.process_mode==Node.PROCESS_MODE_DISABLED,"native_changed_process":transition_changed_process,"native_canvas_retained":true,"native_3d_enabled":is_instance_valid(_vp()) and not _vp().disable_3d,"native_simulation_ticks_frozen":transition_changed_process,"actual_match_paused":bool(g.match_paused) if is_instance_valid(g) else false,"actual_watchdog_pulses":transition_clock_pulses,"actual_watchdog_always_mode":is_instance_valid(transition_clock) and transition_clock.process_mode==Node.PROCESS_MODE_ALWAYS,"actual_watchdog_outside_frozen_subtree":is_instance_valid(transition_clock) and is_instance_valid(g) and transition_clock.get_parent()==g.get_tree().root}

func snapshot(force_art:bool=false)->Dictionary:
	_watchdog()
	var packet:=super.snapshot(force_art)
	packet["schema"]=R77_WIRE
	if not bool(packet.get("active",false)):return packet
	if transition_state=="preparing":
		var digest:=_scene_digest(packet)
		if transition_digest.is_empty():
			transition_digest=digest;transition_sequence=int(packet.sequence);transition_tick=int(packet.tick)
		elif digest!=transition_digest or int(packet.tick)!=transition_tick:
			# Never accept a changed scene on a claimed frozen authority.
			_restore_transition("startup_frozen_scene_changed")
			packet=super.snapshot(force_art);packet["schema"]=R77_WIRE
	packet["startup_transition"]=_transition_status()
	return packet

func _transition_reply(ok:bool,why:String,id:int)->Dictionary:
	return {"schema":R77_WIRE,"session":session(),"request_id":id,"accepted":ok,"reason":why,"snapshot":snapshot()}

func _transition_request_id(q:Dictionary)->bool:
	return _integer(q.get("request_id")) and int(q.request_id)>last_lease_request and int(q.request_id)>0 and _integer(q.get("session")) and int(q.session)==session() and q.get("model_instance")==_actual_model()

func _startup_eligibility(q:Dictionary)->Dictionary:
	# Native samples these gates synchronously at the transition-only request.
	# No model/game command, stale actor identity, or old frame is attested.
	var g=v()
	var p:=_vp()
	var scoped:=scope()
	var scene_valid:=is_instance_valid(g)
	var clock_valid:=is_instance_valid(transition_clock)
	var gates:Dictionary={
		"explicit_opt_in":q.explicit_user_opt_in==true,
		"native_transition":transition_state=="native",
		"native_lease":state=="native",
		"same_session":int(q.session)==session(),
		"same_model":q.model_instance==_actual_model(),
		"native_scope":scoped,
		"lease_scope":_lease_scope(),
		"native_input_allowed":super.input_allowed(),
		"native_scene_valid":scene_valid,
		"native_viewport_valid":is_instance_valid(p),
		"native_3d_enabled":is_instance_valid(p) and not p.disable_3d,
		"native_can_process":scene_valid and g.can_process(),
		"native_process_not_disabled":scene_valid and g.process_mode!=Node.PROCESS_MODE_DISABLED,
		"watchdog_valid":clock_valid,
		"watchdog_running":clock_valid and not transition_clock.is_stopped(),
		"watchdog_always":clock_valid and transition_clock.process_mode==Node.PROCESS_MODE_ALWAYS,
		"watchdog_root":clock_valid and scene_valid and transition_clock.get_parent()==g.get_tree().root
	}
	if scoped:
		gates["not_orientation_suspended"]=not g.orientation_suspended
		gates["not_match_paused"]=not g.match_paused
		gates["no_debrief"]=g.debrief==null
		gates["no_match_menu"]=not g.match_menu_open()
		gates["no_expanded_map"]=not g.expanded_map_open()
		gates["no_lobby"]=not is_instance_valid(g.realm_lobby.layer)
		gates["no_winner"]=g.sim.winner<0
		gates["seat_live"]=g.sim._live(g.seat)
	return gates

func _valid_transition_frame(q:Dictionary)->bool:
	var proof=q.get("frame")
	return proof is Dictionary and proof.size()==7 and proof.get("source_session")==transition_session and proof.get("source_sequence")==transition_sequence and proof.get("source_tick")==transition_tick and proof.get("backend")=="webgl2" and proof.get("context_confirmed")==true and proof.get("frame_submitted")==true and proof.get("gpu_completion_observed")==true

func dispatch(raw:String)->Dictionary:
	_watchdog()
	if disposed or busy or applying or raw.to_utf8_buffer().size()>MAX_REQUEST:return _transition_reply(false,"busy_or_bad_size",0)
	var q=JSON.parse_string(raw)
	if not q is Dictionary or q.get("schema")!=R77_WIRE:return _transition_reply(false,"bad_r77_schema",0)
	var action:=str(q.get("type",""))
	if action not in ["startup_prepare","startup_commit","startup_cancel"]:
		# All gameplay and R61 lease requests forbidden during actual freeze,
		# including an old implicit acquisition. No passive read extends hold.
		if transition_state!="native" and action!="snapshot":return _transition_reply(false,"startup_transition_input_frozen",0)
		# No normal R61 pre-activation path on R77; only the explicit transition
		# can acquire the lease. Reuse proven active lease renew/release.
		if action in ["lease_acquire","lease_activate"]:return _transition_reply(false,"r77_requires_startup_transition",0)
		q.schema=LEASE_WIRE
		var result:=super.dispatch(JSON.stringify(q))
		result["schema"]=R77_WIRE
		return result
	if not _transition_request_id(q):return _transition_reply(false,"stale_startup_request_identity",0)
	var id:=int(q.request_id)
	var fields:Array=["schema","type","request_id","session","model_instance"]
	match action:
		"startup_prepare":fields.append("explicit_user_opt_in")
		"startup_commit":fields.append_array(["nonce","digest","sequence","tick","frame","overlay_visible"])
		"startup_cancel":fields.append("nonce")
	if q.size()!=fields.size() or not fields.all(func(k):return q.has(k)):return _transition_reply(false,"invalid_startup_fields",id)
	last_lease_request=id
	if action=="startup_prepare":
		var g=v()
		var p:=_vp()
		var gates:=_startup_eligibility(q)
		if not gates.values().all(func(ok):return ok==true):
			var denied:=_transition_reply(false,"startup_live_intent_ineligible",id)
			denied["startup_eligibility"]=gates
			return denied
		transition_view=weakref(g);transition_prior_mode=g.process_mode
		transition_session=int(q.session);transition_model=q.model_instance
		transition_nonce=("%s:%s:%s:%s"%[transition_session,transition_model,id,Time.get_ticks_usec()]).sha256_text()
		transition_state="preparing";transition_reason="explicit_actual_native_scene_frozen"
		transition_digest="";transition_sequence=0;transition_tick=-1
		transition_deadline=Time.get_ticks_msec()+FREEZE_MAX_MS
		# Disable input, animation/process/physics and simulation in actual
		# subtree; no Canvas/Viewport removal, no match_paused flag changes.
		g.process_mode=Node.PROCESS_MODE_DISABLED;transition_changed_process=true
		# This capability changes presentation only. The current native scene,
		# not the stale offer, is sampled by the new frozen snapshot below.
		var armed:=_transition_reply(true,transition_reason,id)
		armed["startup_eligibility"]=gates
		# Never report an accepted freeze if snapshot creation restored it.
		if transition_state!="preparing":
			armed["accepted"]=false;armed["reason"]=transition_reason
		return armed
	if transition_state!="preparing" or q.nonce!=transition_nonce or int(q.session)!=transition_session or q.model_instance!=transition_model:return _transition_reply(false,"startup_transition_not_bound",id)
	if action=="startup_cancel":
		_restore_transition("host_cancelled_startup");return _transition_reply(true,"restored_native_startup",id)
	if not _integer(q.sequence) or not _integer(q.tick) or int(q.sequence)!=transition_sequence or int(q.tick)!=transition_tick or q.digest!=transition_digest or q.overlay_visible!=true or not _valid_transition_frame(q):
		return _transition_reply(false,"startup_exact_frozen_frame_not_attested",id)
	# Recompute actual authoritative visible packet now, independent of
	# host evidence. Same digest/tick must still hold and time not expired.
	var current:=snapshot()
	if transition_state!="preparing" or not current.active or _scene_digest(current)!=transition_digest or int(current.tick)!=transition_tick or Time.get_ticks_msec()>=transition_deadline:
		_restore_transition("startup_frozen_authority_not_current");return _transition_reply(false,transition_reason,id)
	var p:=_vp()
	if not is_instance_valid(p) or p.disable_3d:
		_restore_transition("startup_viewport_not_native");return _transition_reply(false,transition_reason,id)
	# Atomic native decision: only actual 3D property disabled, actual game
	# resumes same subtree/model by restoring exact prior process mode.
	lease_id=("%s:%s:%s"%[transition_nonce,id,Time.get_ticks_usec()]).sha256_text()
	lease_session=transition_session;lease_model=transition_model;lease_seq=transition_sequence
	viewport_ref=weakref(p);prior_disable=p.disable_3d;p.disable_3d=true;changed_viewport=true
	state="active";reason="native_ack_frozen_scene_lease_3d_only";lease_deadline=Time.get_ticks_msec()+LEASE_MAX_MS
	_restore_transition("startup_committed_same_native_model")
	return _transition_reply(true,reason,id)

func mount_web(_pre_camera:bool=false)->bool:
	if disposed or not OS.has_feature("web"):return false
	var ready:Variant=JavaScriptBridge.eval("(function(){try{var h=window.ValleyCrownR77StartupLeaseBridge;return h&&h.enabled===true&&h.protocol==='vc-r77-four-live-intent-transition/1'&&h.profile==='vc-r51-spacing-four/1'&&h.model==='vc-r50-timber-reserved-contacts/1'&&h.geometry==='v15_civic_crossroads_4p_geometry_v1'&&h.nativeCanvasRequired===true&&h.presentationLease==='vc-r61-native-3d-lease/1'&&h.startupTransition==='vc-r77-atomic-frozen-visible-scene/1'?'ready':'absent';}catch(e){return 'absent';}})()",true)
	if str(ready)!="ready":return false
	host=JavaScriptBridge.get_interface(R77_HOST)
	if host==null or str(host.protocol)!=R77_WIRE or host.enabled!=true:host=null;return false
	request_callback=JavaScriptBridge.create_callback(_on_request);host.attach(request_callback)
	if not _start_transition_clock():host.detach();host=null;request_callback=null;return false
	return true

func publish():
	_watchdog()
	if host==null or disposed or busy or applying:return
	var now:=Time.get_ticks_msec()
	if now-last_publish_ms<500:return
	last_publish_ms=now
	_send({"schema":R77_WIRE,"type":"snapshot","snapshot":snapshot()})

func _send(payload:Dictionary):
	if host==null or disposed:return
	var encoded:=JSON.stringify(payload)
	if encoded.to_utf8_buffer().size()>MAX_SNAPSHOT_BYTES:
		_restore("startup_packet_too_large");return
	busy=true
	var accepted:Variant=host.receive(encoded)
	busy=false
	if accepted!=true and (transition_state!="native" or state!="native"):
		_restore("startup_host_callback_rejected")

func dispose():
	_restore_transition("bridge_disposed")
	_stop_transition_clock()
	super.dispose()
