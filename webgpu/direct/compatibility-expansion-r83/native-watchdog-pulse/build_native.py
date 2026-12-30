from pathlib import Path
d=Path(__file__).resolve().parent
p=Path('/workspace/scratch/539b1a9434de/vc-r81-four-combined-product-source/project')
def rep(s,a,b):
 assert s.count(a)==1,(s.count(a),a);return s.replace(a,b)
s=(p/'frontier_r77_startup_transition_bridge.gd').read_text().replace('R77','R83').replace('r77','r83').replace('vc-r83-four-live-intent-transition/1','vc-r83-four-watchdog-pulse-transition/1').replace('vc-r83-atomic-frozen-visible-scene/1','vc-r83-pulse-ack-frozen-visible-scene/1')
s=rep(s,'const FREEZE_MAX_MS=16000','''const FREEZE_MAX_MS=16000
const INTENT_MAX_MS=2500
const PulseClock=preload("res://frontier_r83_startup_pulse_clock.gd")
signal startup_intent_resolved(payload:Dictionary)''')
s=rep(s,'var transition_clock:Timer\nvar transition_clock_pulses:=0','''var transition_clock
var transition_clock_pulses:=0
var transition_last_pulse_ms:int=-1
var transition_pulse_in_progress:=false
var pending_startup_intent:Dictionary={}
var pending_startup_deadline:int=0
var pending_startup_after_pulse:int=0''')
a=s.index('func _clock_tick():');b=s.index('\nfunc input_allowed()',a)
s=s[:a]+'''func _clock_live()->bool:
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
'''+s[b:]
s=rep(s,'func _restore(why:String):\n\t_restore_transition(why)','func _restore(why:String):\n\t_clear_pending_startup()\n\t_restore_transition(why)')
s=rep(s,'\tsuper._watchdog()\n\tif transition_state=="native":return','''	super._watchdog()
	if not _clock_live():
		if not pending_startup_intent.is_empty():_clear_pending_startup()
		if transition_state!="native" or state!="native":_restore("startup_watchdog_not_processing")
		return
	if transition_state=="native":return''')
# queue absent clock pulse does not freeze. Existing state remains native.
s=rep(s,'func _startup_eligibility(q:Dictionary)->Dictionary:','func _startup_eligibility(q:Dictionary,require_pulse:bool=false,previous:int=0)->Dictionary:')
s=rep(s,'"watchdog_running":clock_valid and not transition_clock.is_stopped(),','"watchdog_running":_clock_live(),')
s=rep(s,'\tif scoped:\n\t\tgates["not_orientation_suspended"]','''	if require_pulse:gates["watchdog_post_intent_native_process_pulse"]=transition_pulse_in_progress and transition_clock_pulses>previous and transition_last_pulse_ms>=0 and _clock_live()
	if scoped:
		gates["not_orientation_suspended"]''')
# ACK metadata explicitly reports pulse delta from genuine process.
mark='func _valid_transition_frame(q:Dictionary)->bool:'
s=rep(s,mark,'''func _accept_startup_at_pulse(q:Dictionary,previous:int)->Dictionary:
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

'''+mark)
a=s.index('\tif action=="startup_prepare":\n\t\tvar g=v()');b=s.index('\n\tif transition_state!="preparing"',a)
s=s[:a]+'''	if action=="startup_prepare":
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
		return {"deferred_native_startup_intent":true,"request_id":id}'''+s[b:]
s=rep(s,'func mount_web(_pre_camera:bool=false)->bool:','''func _on_request(args:Array):
	if busy or disposed or args.size()!=1 or not args[0] is String:return
	var g=v()
	if is_instance_valid(g) and g.has_method("external_count_restore_publication_held") and g.external_count_restore_publication_held():return
	var payload:=dispatch(args[0])
	if payload.get("deferred_native_startup_intent",false):return
	_send(payload)

func mount_web(_pre_camera:bool=false)->bool:''')
s=rep(s,'func dispose():\n\t_restore_transition','func dispose():\n\t_clear_pending_startup()\n\t_restore_transition')
# Actual clock state in every native packet. Browser checks it independently.
s=rep(s,'"actual_watchdog_pulses":transition_clock_pulses,','"actual_watchdog_pulses":transition_clock_pulses,"actual_watchdog_process_live":_clock_live(),"actual_watchdog_last_pulse_ms":transition_last_pulse_ms,')
(d/'native/frontier_r83_startup_transition_bridge.gd').write_text(s)
s=(p/'frontier_r51_spacing_view.gd').read_text().replace('res://frontier_r77_startup_transition_bridge.gd','res://frontier_r83_startup_transition_bridge.gd')
(d/'native/frontier_r51_spacing_view.gd').write_text(s)
