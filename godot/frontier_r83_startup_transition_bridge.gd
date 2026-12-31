extends "res://frontier_r61_native_presentation_bridge.gd"
## Distinct explicit startup transition; never accepts old external wire.
## Native authority freezes actual scene subtree only after explicit host
## request. Native still renders visibly. No match pause/save/model changes.
## An actual unchanged frozen packet can be presented, even if sequence has
## advanced due publication, because native independently verifies digest.
const R83_WIRE="vc-r83-four-watchdog-pulse-transition/1"
const R83_HOST="ValleyCrownR83StartupLeaseBridge"
const R83_STARTUP="vc-r83-pulse-ack-frozen-visible-scene/1"
const FREEZE_MAX_MS=16000
const INTENT_MAX_MS=2500
const PulseClock=preload("res://frontier_r83_startup_pulse_clock.gd")
signal startup_intent_resolved(payload:Dictionary)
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
var transition_clock
var transition_clock_pulses:=0
var transition_last_pulse_ms:int=-1
var transition_pulse_in_progress:=false
var pending_startup_intent:Dictionary={}
var pending_startup_deadline:int=0
var pending_startup_after_pulse:int=0
var passive_native_readback:bool=false
var r261_compact_ibl_published:=false

func _native_readback_only()->bool:return passive_native_readback

func _clock_live()->bool:
	var g=v()
	return is_instance_valid(transition_clock) and is_instance_valid(g) and g.is_inside_tree() and transition_clock.get_parent()==g.get_tree().root and transition_clock.process_mode==Node.PROCESS_MODE_ALWAYS and transition_clock.is_processing() and transition_clock.can_process()

func _clear_pending_startup():
	pending_startup_intent.clear()
	pending_startup_deadline=0
	pending_startup_after_pulse=0

func _clock_tick():
	# This signal originates only from actual root Node._process.
	transition_clock_pulses+=1
	transition_last_pulse_ms=Time.get_ticks_msec()
	transition_pulse_in_progress=true
	if not pending_startup_intent.is_empty():
		var q:Dictionary=pending_startup_intent.duplicate(true)
		var due:=pending_startup_deadline
		var previous:=pending_startup_after_pulse
		_clear_pending_startup()
		var answer:Dictionary={}
		if transition_last_pulse_ms>=due:
			answer=_transition_reply(false,"startup_intent_expired_before_native_pulse",int(q.request_id))
		elif transition_clock_pulses<=previous or not _clock_live():
			answer=_transition_reply(false,"startup_actual_process_pulse_unavailable",int(q.request_id))
		else:
			answer=_accept_startup_at_pulse(q,previous)
		# Web receives a deferred reply only after genuine native pulse;
		# headless fixture observes same actual signal, not a fabricated ACK.
		if host!=null:_send(answer)
		startup_intent_resolved.emit(answer)
	transition_pulse_in_progress=false
	publish()

func _clock_exiting():
	# Actual root clock removal must never leave native rendering disabled.
	_clear_pending_startup()
	_restore("startup_watchdog_removed")

func _start_transition_clock()->bool:
	if is_instance_valid(transition_clock):return _clock_live()
	var g=v()
	if not is_instance_valid(g) or not g.is_inside_tree():return false
	transition_clock=PulseClock.new()
	transition_clock.name="R83NativeWatchdogProcess"
	transition_clock.process_mode=Node.PROCESS_MODE_ALWAYS
	transition_clock.native_pulse.connect(_clock_tick)
	transition_clock.tree_exiting.connect(_clock_exiting)
	g.get_tree().root.add_child(transition_clock)
	return _clock_live()

func _stop_transition_clock():
	if is_instance_valid(transition_clock):
		transition_clock.set_process(false)
		transition_clock.queue_free()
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
	_clear_pending_startup()
	_restore_transition(why)
	super._restore(why)

func _watchdog():
	super._watchdog()
	if not _clock_live():
		if not pending_startup_intent.is_empty():_clear_pending_startup()
		if transition_state!="native" or state!="native":_restore("startup_watchdog_not_processing")
		return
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
	return {"schema":R83_STARTUP,"state":transition_state,"reason":transition_reason,"nonce":transition_nonce,"digest":transition_digest,"frozen_session":transition_session,"frozen_model_instance":transition_model,"frozen_sequence":transition_sequence,"frozen_tick":transition_tick,"remaining_ms":maxi(0,transition_deadline-Time.get_ticks_msec()) if transition_state!="native" else 0,"actual_native_process_disabled":is_instance_valid(g) and g.process_mode==Node.PROCESS_MODE_DISABLED,"native_changed_process":transition_changed_process,"native_canvas_retained":true,"native_3d_enabled":is_instance_valid(_vp()) and not _vp().disable_3d,"native_simulation_ticks_frozen":transition_changed_process,"actual_match_paused":bool(g.match_paused) if is_instance_valid(g) else false,"actual_watchdog_pulses":transition_clock_pulses,"actual_watchdog_process_live":_clock_live(),"actual_watchdog_last_pulse_ms":transition_last_pulse_ms,"actual_watchdog_always_mode":is_instance_valid(transition_clock) and transition_clock.process_mode==Node.PROCESS_MODE_ALWAYS,"actual_watchdog_outside_frozen_subtree":is_instance_valid(transition_clock) and is_instance_valid(g) and transition_clock.get_parent()==g.get_tree().root}

func snapshot(force_art:bool=false)->Dictionary:
	_watchdog()
	var packet:=super.snapshot(force_art)
	packet["schema"]=R83_WIRE
	if not bool(packet.get("active",false)):return packet
	if transition_state=="preparing":
		var digest:=_scene_digest(packet)
		if transition_digest.is_empty():
			transition_digest=digest;transition_sequence=int(packet.sequence);transition_tick=int(packet.tick)
		elif digest!=transition_digest or int(packet.tick)!=transition_tick:
			# Never accept a changed scene on a claimed frozen authority.
			_restore_transition("startup_frozen_scene_changed")
			packet=super.snapshot(force_art);packet["schema"]=R83_WIRE
	packet["startup_transition"]=_transition_status()
	return packet

func _transition_reply(ok:bool,why:String,id:int)->Dictionary:
	return {"schema":R83_WIRE,"session":session(),"request_id":id,"accepted":ok,"reason":why,"snapshot":snapshot()}

func _transition_request_id(q:Dictionary)->bool:
	return _integer(q.get("request_id")) and int(q.request_id)>last_lease_request and int(q.request_id)>0 and _integer(q.get("session")) and int(q.session)==session() and q.get("model_instance")==_actual_model()

func _startup_eligibility(q:Dictionary,require_pulse:bool=false,previous:int=0)->Dictionary:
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
		"no_external_count_restore":scene_valid and (not g.has_method("external_count_restore_publication_held") or not g.external_count_restore_publication_held()),
		"native_viewport_valid":is_instance_valid(p),
		"native_3d_enabled":is_instance_valid(p) and not p.disable_3d,
		"native_can_process":scene_valid and g.can_process(),
		"native_process_not_disabled":scene_valid and g.process_mode!=Node.PROCESS_MODE_DISABLED,
		"watchdog_valid":clock_valid,
		"watchdog_running":_clock_live(),
		"watchdog_always":clock_valid and transition_clock.process_mode==Node.PROCESS_MODE_ALWAYS,
		"watchdog_root":clock_valid and scene_valid and transition_clock.get_parent()==g.get_tree().root
	}
	if require_pulse:gates["watchdog_post_intent_native_process_pulse"]=transition_pulse_in_progress and transition_clock_pulses>previous and transition_last_pulse_ms>=0 and _clock_live()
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

func _accept_startup_at_pulse(q:Dictionary,previous:int)->Dictionary:
	var id:=int(q.request_id)
	var g=v()
	var gates:=_startup_eligibility(q,true,previous)
	if not gates.values().all(func(ok):return ok==true):
		var denied:=_transition_reply(false,"startup_live_intent_ineligible_at_actual_pulse",id)
		denied["startup_eligibility"]=gates
		return denied
	transition_view=weakref(g);transition_prior_mode=g.process_mode
	transition_session=int(q.session);transition_model=q.model_instance
	transition_nonce=("%s:%s:%s:%s"%[transition_session,transition_model,id,Time.get_ticks_usec()]).sha256_text()
	transition_state="preparing";transition_reason="explicit_actual_native_process_pulse_scene_frozen"
	transition_digest="";transition_sequence=0;transition_tick=-1
	transition_deadline=Time.get_ticks_msec()+FREEZE_MAX_MS
	g.process_mode=Node.PROCESS_MODE_DISABLED;transition_changed_process=true
	var armed:=_transition_reply(true,transition_reason,id)
	armed["startup_eligibility"]=gates
	armed["startup_watchdog_ack"]={"request_pulse":previous,"accepted_pulse":transition_clock_pulses,"actual_process_callback":transition_pulse_in_progress,"clock_monotonic_ms":transition_last_pulse_ms}
	if transition_state!="preparing":
		armed["accepted"]=false;armed["reason"]=transition_reason
	return armed

func _valid_transition_frame(q:Dictionary)->bool:
	var proof=q.get("frame")
	return proof is Dictionary and proof.size()==7 and proof.get("source_session")==transition_session and proof.get("source_sequence")==transition_sequence and proof.get("source_tick")==transition_tick and proof.get("backend")=="webgl2" and proof.get("context_confirmed")==true and proof.get("frame_submitted")==true and proof.get("gpu_completion_observed")==true

func dispatch(raw:String)->Dictionary:
	_watchdog()
	# Passive native-only observer is incapable of JS command or lease dispatch.
	# The original physical Godot input path is unchanged.
	if passive_native_readback:return _transition_reply(false,"native_only_observer_readonly",0)
	if disposed or busy or applying or raw.to_utf8_buffer().size()>MAX_REQUEST:return _transition_reply(false,"busy_or_bad_size",0)
	var q=JSON.parse_string(raw)
	if not q is Dictionary or q.get("schema")!=R83_WIRE:return _transition_reply(false,"bad_r83_schema",0)
	var action:=str(q.get("type",""))
	if action not in ["startup_prepare","startup_commit","startup_cancel"]:
		# All gameplay and R61 lease requests forbidden during actual freeze,
		# including an old implicit acquisition. No passive read extends hold.
		if transition_state!="native" and action!="snapshot":return _transition_reply(false,"startup_transition_input_frozen",0)
		# No normal R61 pre-activation path on R83; only the explicit transition
		# can acquire the lease. Reuse proven active lease renew/release.
		if action in ["lease_acquire","lease_activate"]:return _transition_reply(false,"r83_requires_startup_transition",0)
		q.schema=LEASE_WIRE
		var result:=super.dispatch(JSON.stringify(q))
		result["schema"]=R83_WIRE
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
		var gates:=_startup_eligibility(q)
		gates["no_pending_startup_intent"]=pending_startup_intent.is_empty()
		if not gates.values().all(func(ok):return ok==true):
			var denied:=_transition_reply(false,"startup_live_intent_ineligible",id)
			denied["startup_eligibility"]=gates
			return denied
		# The transition-only intent is not a stale frame proof. Native stays
		# running and visible. No freeze until a distinct actual process pulse.
		pending_startup_intent=q.duplicate(true)
		pending_startup_after_pulse=transition_clock_pulses
		pending_startup_deadline=Time.get_ticks_msec()+INTENT_MAX_MS
		# Internal return value not sent to Web as a native ACK.
		return {"deferred_native_startup_intent":true,"request_id":id}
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

func _on_request(args:Array):
	if passive_native_readback:return
	if busy or disposed or args.size()!=1 or not args[0] is String:return
	var g=v()
	if is_instance_valid(g) and g.has_method("external_count_restore_publication_held") and g.external_count_restore_publication_held():return
	var payload:=dispatch(args[0])
	if payload.get("deferred_native_startup_intent",false):return
	_send(payload)

func mount_web(_pre_camera:bool=false)->bool:
	if disposed or not OS.has_feature("web"):return false
	var ready:Variant=JavaScriptBridge.eval("(function(){try{var h=window.ValleyCrownR83StartupLeaseBridge;return h&&h.enabled===true&&h.protocol==='vc-r83-four-watchdog-pulse-transition/1'&&h.profile==='vc-r51-spacing-four/1'&&h.model==='vc-r50-timber-reserved-contacts/1'&&h.geometry==='v15_civic_crossroads_4p_geometry_v1'&&h.nativeCanvasRequired===true&&h.presentationLease==='vc-r61-native-3d-lease/1'&&h.startupTransition==='vc-r83-pulse-ack-frozen-visible-scene/1'?'ready':'absent';}catch(e){return 'absent';}})()",true)
	if str(ready)!="ready":return false
	host=JavaScriptBridge.get_interface(R83_HOST)
	if host==null or str(host.protocol)!=R83_WIRE or host.enabled!=true:host=null;return false
	# Missing/unknown property keeps the original complete renderer protocol.
	passive_native_readback=str(host.nativeReadbackOnly)==NATIVE_READBACK_ONLY_PROFILE
	request_callback=JavaScriptBridge.create_callback(_on_request);host.attach(request_callback)
	if not _start_transition_clock():host.detach();host=null;request_callback=null;return false
	return true

func publish():
	_watchdog()
	if host==null or disposed or busy or applying:return
	var now:=Time.get_ticks_msec()
	if now-last_publish_ms<500:return
	last_publish_ms=now
	var packet:Dictionary=snapshot()
	# Same original packet and pulse, never a second snapshot/session call.
	# It is observed before ordinary host transport; a browser witness must
	# require exact accepted host session/sequence/tick/model identity.
	_r261_publish_compact_ibl(packet)
	_send({"schema":R83_WIRE,"type":"snapshot","snapshot":packet})

func _r261_clear_compact_ibl()->void:
	if not r261_compact_ibl_published:return
	r261_compact_ibl_published=false
	if OS.has_feature("web"):JavaScriptBridge.eval("window.ValleyCrownR261NativeSkyReadback=null;",true)

func _r261_publish_compact_ibl(packet:Dictionary)->void:
	var g=v()
	if not passive_native_readback or not is_instance_valid(g) or not g.has_method("r261_native_ibl_pulse_receipt"):
		_r261_clear_compact_ibl();return
	var row:Dictionary=g.r261_native_ibl_pulse_receipt(self,packet)
	if row.is_empty():
		_r261_clear_compact_ibl();return
	# Bounded small object, no hidden scene data, no host wire change. The
	# JS timestamp is set at actual publication, not copied from full art.
	var encoded:String=JSON.stringify(row)
	if encoded.to_utf8_buffer().size()>8192:
		_r261_clear_compact_ibl();return
	JavaScriptBridge.eval("window.ValleyCrownR261NativeSkyReadback="+encoded+";window.ValleyCrownR261NativeSkyReadback.actual_browser_published_ms=performance.now();",true)
	r261_compact_ibl_published=true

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
	_r261_clear_compact_ibl()
	_clear_pending_startup()
	_restore_transition("bridge_disposed")
	_stop_transition_clock()
	super.dispose()
