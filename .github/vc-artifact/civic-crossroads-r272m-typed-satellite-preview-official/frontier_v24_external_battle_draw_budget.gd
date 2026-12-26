extends RefCounted
## Isolated research: suppress only the native Camera3D's actual 3D draw mask
## while an explicit external Web renderer holds a live presentation lease.
## No model, physics, visibility, transform, camera geometry, UI or save writes.
const PROFILE="r222-external-battle-authority-only-v1"
const PRELOAD_MAX_MS:=180000
const ACTIVE_LEASE_MS:=3000
var camera_ref:WeakRef
var saved_mask:int=-1
var held_session:int=0
var held_state:String=""
var preloaded_session:int=0
var preload_began_ms:int=-1
var last_heartbeat:int=-1
var heartbeat_seen_ms:int=-1
var last_reason:String="native_default"
# Presentation-only provisional reservation before the fresh native controller is installed.
# Never a native authority session; no input or snapshot is authorized by this state.
const PROVISIONAL_MAX_MS:=30000
var provisional_model_id:int=0
var provisional_began_ms:int=-1
var provisional_frame:int=-1

func _camera()->Camera3D:
	if camera_ref==null:return null
	var c=camera_ref.get_ref()
	return c if is_instance_valid(c) and c is Camera3D else null

func restore(reason:String="native_fallback")->void:
	var c:=_camera()
	if c!=null and saved_mask>=0:c.cull_mask=saved_mask
	camera_ref=null
	saved_mask=-1
	held_session=0
	held_state=""
	provisional_model_id=0
	provisional_began_ms=-1
	provisional_frame=-1
	last_reason=reason

func reset(reason:String="native_session_reset")->void:
	restore(reason)
	preloaded_session=0
	preload_began_ms=-1
	last_heartbeat=-1
	heartbeat_seen_ms=-1

func _hold(c:Camera3D,sid:int,state:String)->bool:
	if _camera()!=c or held_session!=sid:
		restore("native_camera_replaced")
		# Never invent the prior mask; preserve exactly the actual original bits.
		saved_mask=c.cull_mask
		camera_ref=weakref(c)
		held_session=sid
	if saved_mask<0:return false
	if c.cull_mask!=0:c.cull_mask=0
	held_state=state
	last_reason="external_battle_draw_suppressed"
	return true

# Exact current caller validates the ordinary typed route and explicit preload host.
# Preserve actual original mask before first native camera insertion.
func reserve_pre_camera(c:Camera3D,model_id:int,now_ms:int,frame:int)->bool:
	if not is_instance_valid(c) or c.is_inside_tree() or model_id==0 or now_ms<0 or frame<0 or saved_mask>=0 or c.cull_mask<=0:return false
	camera_ref=weakref(c)
	saved_mask=c.cull_mask
	held_session=0;held_state="pre_camera"
	provisional_model_id=model_id;provisional_began_ms=now_ms;provisional_frame=frame
	c.cull_mask=0
	last_reason="external_pre_camera_draw_only"
	return true

func retain_pre_camera(c:Camera3D,model_id:int,now_ms:int)->bool:
	if provisional_model_id==0:return false
	if not is_instance_valid(c) or _camera()!=c or model_id!=provisional_model_id or c.cull_mask!=0 or saved_mask<=0 or now_ms<provisional_began_ms or now_ms-provisional_began_ms>PROVISIONAL_MAX_MS:
		reset("native_pre_camera_invalid_or_expired")
		return false
	return true

# Adopt only the true subsequent session for the identical camera/model.
# Do not restore/re-capture the mask, which would lose the original lease.
func adopt_pre_camera(c:Camera3D,model_id:int,sid:int,now_ms:int)->bool:
	if sid<=0 or not retain_pre_camera(c,model_id,now_ms):return false
	held_session=sid
	held_state="preload"
	preloaded_session=sid
	preload_began_ms=provisional_began_ms
	provisional_model_id=0;provisional_began_ms=-1;provisional_frame=-1
	last_heartbeat=-1;heartbeat_seen_ms=-1
	last_reason="external_pre_camera_adopted"
	return true

func reconcile(c:Camera3D,sid:int,allowed:bool,opt_in:bool,state:String,host_sid:int,heartbeat:int,now_ms:int)->Dictionary:
	# Caller supplies actual scope and local monotonic time; untrusted host only
	# supplies presentation state/session/monotone heartbeat, no simulation.
	if not allowed or not opt_in or not is_instance_valid(c) or sid<=0:
		reset("native_opt_out_or_scope")
		return receipt(c,sid)
	if _camera()!=null and (_camera()!=c or held_session!=sid):
		reset("native_camera_or_session_changed")
	if preloaded_session!=sid:
		preloaded_session=sid
		preload_began_ms=now_ms
		last_heartbeat=-1
		heartbeat_seen_ms=-1
	if state=="native" or state=="failed":
		heartbeat_seen_ms=-1
		restore("native_explicit_fallback")
		return receipt(c,sid)
	# Preload opt-in only, before renderer first matched display. First scope can
	# start host_sid=0; never suppress a later mismatch or indefinite preload.
	if state=="preload":
		if last_heartbeat>=0 or host_sid not in [0,sid] or now_ms<preload_began_ms or now_ms-preload_began_ms>PRELOAD_MAX_MS:
			restore("native_preload_expired_or_stale")
			return receipt(c,sid)
		_hold(c,sid,state)
		return receipt(c,sid)
	if state!="presented" or host_sid!=sid or heartbeat<0:
		restore("native_bad_external_lease")
		return receipt(c,sid)
	if heartbeat>last_heartbeat:
		last_heartbeat=heartbeat
		heartbeat_seen_ms=now_ms
	elif heartbeat<last_heartbeat:
		heartbeat_seen_ms=-1
		restore("native_stale_external_heartbeat")
		return receipt(c,sid)
	if heartbeat_seen_ms<0 or now_ms<heartbeat_seen_ms or now_ms-heartbeat_seen_ms>ACTIVE_LEASE_MS:
		restore("native_external_heartbeat_expired")
		return receipt(c,sid)
	_hold(c,sid,state)
	return receipt(c,sid)

func receipt(c:Camera3D,sid:int)->Dictionary:
	return {"profile":PROFILE,"actual_native_camera_mask":c.cull_mask if is_instance_valid(c) else -1,"saved_native_camera_mask":saved_mask,"suppressed":is_instance_valid(c) and c.cull_mask==0 and _camera()==c and held_session==sid and saved_mask>=0,"session":sid,"state":held_state,"reason":last_reason,"native_world_visibility_mutated":false,"model_mutated":false}
