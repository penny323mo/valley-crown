extends "res://frontier_v15_civic_crossroads_product_district_view.gd"
# Explicit developer WebGPU presentation host; ordinary no-args game
# remains unchanged when the private host is absent.
const WebRenderBridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
const WebTitleBridge=preload("res://frontier_v23_crossroads_title_bridge.gd")
var _web_title_bridge
var _web_title_host_checked:=false
var _web_render_bridge
var _web_render_host_checked:=false
# Private exact restored Timber4 ridge publication latch; never a model/visibility flag.
var _ridge_cold_publish_model_id:=0
var _count_cold_publish_model_id:=0
var _web_title_mount_frames:=0
# Separate opt-in 3D viewport probe, NOT a camera cull-mask retry.
# Keep the native scene tree, CPU camera/ray/GUI/save semantics intact.
# No authority granted by this lease. Old native routes never enter it.
const VIEWPORT_3D_PROBE:="r264-viewport-3d-authority-probe-v1"
const VIEWPORT_SAFE_TITLE:="r268-viewport-safe-title-recovery-v1"
const VIEWPORT_SAFE_COUNT:="r274-viewport-safe-count-two-six-v1"
# Same-session recovery only in this separate explicit four-player host arm.
const VIEWPORT_SAFE_RESUME:="r29-viewport-safe-resume-v1"
var _vp_recovery_generation:=0
var _vp_recovery_challenge_sequence:=-1
var _vp_recovery_floor:=-1
var _vp_recovery_hb:=-1
var _vp_recovery_hb_at:=-1
var _vp_recovery_ready:=false
var _vp_recovery_permit:=false
var _vp_safe_profile:=""
var _vp_safe_mode:=false
var _vp_recovery_active:=false
var _vp_recovery_reason:=""
var _vp_battle_world:WeakRef
var _vp_recovery_tick:=-1

func external_viewport_recovery_active()->bool:
	return _vp_safe_mode and _vp_recovery_active and is_instance_valid(_vp_probe)

func _vp_battle_attached()->bool:
	if _vp_battle_world==null:return false
	var prior:Variant=_vp_battle_world.get_ref()
	return is_instance_valid(prior) and prior.is_inside_tree()

func external_viewport_recovery_snapshot()->Dictionary:
	if not _vp_safe_mode or not is_instance_valid(_vp_probe):return {}
	var result:Dictionary={"profile":_vp_safe_profile if not _vp_safe_profile.is_empty() else VIEWPORT_SAFE_TITLE,"hold":_vp_recovery_active,"reason":_vp_recovery_reason,"actual_viewport_disable_3d":_vp_probe.disable_3d,"saved_viewport_disable_3d":_vp_prior_disable,"actual_native_battle_attached":_vp_battle_attached(),"actual_paused":match_paused,"actual_hold_tick":_vp_recovery_tick,"actual_tick":int(sim.ticks) if sim!=null else -1,"actual_model_identity":str(_vp_model_id),"actual_old_battle_fallback_forbidden":true,"automatic_save":false,"automatic_return":false}
	if _vp_safe_profile==VIEWPORT_SAFE_RESUME:
		result.merge({"generation":_vp_recovery_generation,"challenge_sequence":_vp_recovery_challenge_sequence,"resume_ready":_vp_recovery_ready},true)
	return result

func _vp_recovery_new_challenge()->void:
	_vp_recovery_generation+=1
	_vp_recovery_challenge_sequence=(_web_render_bridge.seq+1) if _web_render_bridge!=null else -1
	_vp_recovery_floor=maxi(_vp_hb,_vp_recovery_hb)
	_vp_recovery_hb=-1;_vp_recovery_hb_at=-1;_vp_recovery_ready=false
	_vp_recovery_permit=false

func _vp_recovery_candidate(h:Dictionary,now:int)->bool:
	if _vp_safe_profile!=VIEWPORT_SAFE_RESUME or not external_viewport_recovery_active() or not _vp_battle_attached() or not _vp_probe.disable_3d:return false
	if sim==null or sim.get_instance_id()!=_vp_model_id or int(sim.ticks)!=_vp_recovery_tick or not match_paused or sim.winner>=0 or title_active or orientation_suspended or staff_overview or transition_pending or debrief!=null or pocket_busy or not touch.positions.is_empty():return false
	if not is_instance_valid(pause_ui) or not pause_ui is PlayerPause or not is_instance_valid(pause_ui.resume_button) or not pause_ui.resume_button.is_visible_in_tree() or (is_instance_valid(pause_ui.confirmation) and pause_ui.confirmation.is_visible_in_tree()):return false
	if match_menu_open() or expanded_map_open() or is_instance_valid(realm_lobby.layer) or _web_render_bridge==null:return false
	var sid:int=_web_render_bridge.session()
	if sid<=0 or h.get("profile","")!=VIEWPORT_SAFE_RESUME or h.get("state","")!="presented" or not _vp_exact_int(h.get("sid")) or int(h.sid)!=sid or not _vp_exact_int(h.get("hb")):return false
	var frame:Variant=h.get("recovery")
	if not frame is Dictionary:return false
	for field:String in ["generation","session","tick","sequence","heartbeat"]:
		if not _vp_exact_int(frame.get(field)):return false
	if int(frame.generation)!=_vp_recovery_generation or int(frame.session)!=sid or frame.get("model_identity")!=str(_vp_model_id) or int(frame.tick)!=_vp_recovery_tick or _vp_recovery_challenge_sequence<0 or int(frame.sequence)<_vp_recovery_challenge_sequence or int(frame.sequence)>_web_render_bridge.seq:return false
	var hb:int=int(h.hb)
	if int(frame.heartbeat)!=hb or hb<=_vp_recovery_floor or hb<_vp_recovery_hb:return false
	if _vp_recovery_hb_at>=0 and (now<_vp_recovery_hb_at or now-_vp_recovery_hb_at>3000):return false
	if hb>_vp_recovery_hb:
		_vp_recovery_hb=hb;_vp_recovery_hb_at=now
	return _vp_recovery_hb_at>=0 and now>=_vp_recovery_hb_at and now-_vp_recovery_hb_at<=3000

func _vp_recovery_refresh()->void:
	_vp_recovery_refresh_with_sample(_vp_probe_host(),Time.get_ticks_msec())

# Internal pure input split; production wrapper samples actual JS/native clock.
func _vp_recovery_refresh_with_sample(h:Dictionary,now:int)->void:
	if _vp_safe_profile!=VIEWPORT_SAFE_RESUME:return
	var ready:=_vp_recovery_candidate(h,now)
	if _vp_recovery_ready and not ready:_vp_recovery_new_challenge()
	_vp_recovery_ready=ready
	if is_instance_valid(pause_ui) and is_instance_valid(pause_ui.resume_button):
		pause_ui.resume_button.disabled=not ready

func external_viewport_resume_ready()->bool:
	return _vp_recovery_ready and _vp_safe_profile==VIEWPORT_SAFE_RESUME and external_viewport_recovery_active()

# Invoked synchronously only by current authorized bridge recovery lifecycle.
# Unlike ordinary native toggle/Escape, this is not a generic unpause path.
func external_viewport_resume_from_bridge()->bool:
	return _vp_recovery_release_sample(_vp_probe_host(),Time.get_ticks_msec())

# Internal sample-based transaction; never exposed through browser dispatch.
func _vp_recovery_release_sample(h:Dictionary,now:int)->bool:
	if not external_viewport_resume_ready() or not _vp_recovery_candidate(h,now):
		if _vp_recovery_ready:_vp_recovery_new_challenge()
		return false
	_vp_recovery_permit=true
	set_match_paused(false)
	_vp_recovery_permit=false
	if match_paused:return false
	_vp_hb=_vp_recovery_hb;_vp_hb_at=_vp_recovery_hb_at
	_vp_recovery_active=false;_vp_recovery_reason="";_vp_recovery_tick=-1
	_vp_recovery_ready=false;_vp_recovery_challenge_sequence=-1
	_vp_recovery_floor=-1;_vp_recovery_hb=-1;_vp_recovery_hb_at=-1
	# Never restore legacy 3D viewport while the old battlefield is attached.
	return _vp_probe.disable_3d

func _vp_safe_hold(reason:String)->void:
	if not _vp_safe_mode or not is_instance_valid(_vp_probe):return
	# Never render the unsupported legacy battlefield as a fallback. Use the
	# native pause/menu/Save confirmation lifecycle; no automatic storage write,
	# no hidden tactical action, no automatic return/discard.
	if not _vp_probe.disable_3d:_vp_probe.disable_3d=true
	var first:=not _vp_recovery_active
	if first:
		_vp_recovery_active=true;_vp_recovery_reason=reason
		_vp_recovery_tick=int(sim.ticks) if sim!=null else -1
		if _vp_safe_profile==VIEWPORT_SAFE_RESUME:_vp_recovery_new_challenge()
	if sim!=null and sim.winner<0 and not match_paused and is_instance_valid(pause_ui):set_match_paused(true)
	if is_instance_valid(pause_ui):
		if is_instance_valid(pause_ui.resume_button):pause_ui.resume_button.disabled=true
		if first and not pocket_busy and is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="新引擎畫面已暫停；可儲存或返回主選單。"
	if first:print("VC_SAFE_VIEWPORT_RECOVERY ",JSON.stringify({"stage":"held_no_old_battle","actual":external_viewport_recovery_snapshot(),"actual_ms":Time.get_ticks_msec()}))

var _vp_probe:Viewport
var _vp_prior_disable:=false
var _vp_model_id:=0
var _vp_started:=-1
var _vp_hb:=-1
var _vp_hb_at:=-1
var _vp_presented:=false

func _vp_probe_host()->Dictionary:
	if not OS.has_feature("web"):return {}
	# One JS-side primitive string, not ambiguous JavaScriptObject equality.
	var raw:Variant=JavaScriptBridge.eval("(function(){try{var h=window.ValleyCrownRenderBridge;if(!h||h.enabled!==true||h.protocol!=='vc-crossroads-render/1'||!['r264-viewport-3d-authority-probe-v1','r268-viewport-safe-title-recovery-v1','r274-viewport-safe-count-two-six-v1','r29-viewport-safe-resume-v1'].includes(h.native_viewport_3d_profile))return '{}';return JSON.stringify({profile:h.native_viewport_3d_profile,state:h.native_draw_state,sid:h.native_draw_session,hb:h.native_draw_heartbeat,recovery:h.native_recovery_frame});}catch(e){return '{}';}})()",true)
	var row:Variant=JSON.parse_string(str(raw))
	return row if row is Dictionary else {}

func _vp_exact_int(x:Variant)->bool:
	return (x is int or x is float) and is_finite(float(x)) and absf(float(x))<9007199254740991. and float(x)==floorf(float(x))

func _vp_probe_restore(reason:String)->void:
	if not is_instance_valid(_vp_probe):return
	# Restore the saved native viewport flag only when the old battlefield
	# is no longer attached. A return/title action uses the real native
	# world teardown before this method. An attached failure is a pause.
	if _vp_safe_mode and _vp_battle_attached():
		_vp_safe_hold(reason);return
	if _vp_safe_mode:print("VC_SAFE_VIEWPORT_RECOVERY ",JSON.stringify({"stage":"restore_after_battle_detached","reason":reason,"actual_title_active":title_active,"actual_old_battle_attached":false,"saved_disable_3d":_vp_prior_disable,"actual_model_identity":str(_vp_model_id),"actual_ms":Time.get_ticks_msec()}))
	var vp:Viewport=_vp_probe
	vp.disable_3d=_vp_prior_disable
	if is_inside_tree() and get_tree().process_frame.is_connected(_vp_probe_tick):get_tree().process_frame.disconnect(_vp_probe_tick)
	print("VC_VIEWPORT_3D_PROBE ",JSON.stringify({"stage":"restore","reason":reason,"actual_disable_3d":vp.disable_3d,"saved_disable_3d":_vp_prior_disable,"model_id":_vp_model_id,"actual_ms":Time.get_ticks_msec()}))
	_vp_probe=null;_vp_model_id=0;_vp_started=-1;_vp_hb=-1;_vp_hb_at=-1;_vp_presented=false
	_vp_safe_mode=false;_vp_safe_profile="";_vp_recovery_active=false;_vp_recovery_reason="";_vp_battle_world=null;_vp_recovery_tick=-1
	_vp_recovery_ready=false;_vp_recovery_permit=false;_vp_recovery_challenge_sequence=-1
	_vp_recovery_floor=-1;_vp_recovery_hb=-1;_vp_recovery_hb_at=-1

# Separate actual typed geometry scope; no change to original four-player
# host route. Native QA can read the real model predicate independently, not
# activate a Web viewport or fabricate a browser result.
func _vp_exact_count_safe_scope(profile:String,dev_map:String)->bool:
	if profile!="grand_estates_realm" or dev_map!="stronghold" or not lab_wide or staff_overview or sim==null or sim.get_script()!=TimberVisualModel or sim.map==null:return false
	var count:int=sim.players.size()
	if count not in [2,6]:return false
	var radius:int=98 if count==2 else 168
	return sim.map.player_count==count and sim.map.hex==(count==6) and sim.map.radius==radius and sim.map.width==radius*2+1 and sim.map.mirror_layout_id=="v15_civic_crossroads_%dp_geometry_v1"%count and sim.map.profile_id=="stronghold" and sim.map.resource_profile=="belt" and sim.map.resource_pattern==0 and sim.map.landscape_profile=="plain"

func _vp_probe_begin(profile:String,dev_map:String)->void:
	# Original scope is unchanged; only the new explicit host profile may
	# request exact 2/6 typed battle viewport preparation.
	if not OS.has_feature("web"):return
	var old_four:bool=profile=="grand_estates_realm" and dev_map=="stronghold" and lab_wide and not staff_overview and sim!=null and sim.get_script()==TimberVisualModel and sim.players.size()==4 and sim.map!=null and not sim.map.hex and sim.map.radius==128 and sim.map.width==257 and sim.map.mirror_layout_id=="v15_civic_crossroads_4p_geometry_v1"
	if not old_four and not _vp_exact_count_safe_scope(profile,dev_map):return
	var h:=_vp_probe_host()
	if h.get("profile","")==VIEWPORT_SAFE_COUNT:
		if not _vp_exact_count_safe_scope(profile,dev_map):return
	elif not old_four:return
	if h.get("state","")!="preload" or not _vp_exact_int(h.get("sid")) or int(h.sid)!=0:return
	var vp:Viewport=get_viewport()
	if not is_instance_valid(vp) or is_instance_valid(_vp_probe):return
	_vp_safe_mode=h.get("profile","") in [VIEWPORT_SAFE_TITLE,VIEWPORT_SAFE_COUNT,VIEWPORT_SAFE_RESUME]
	_vp_safe_profile=String(h.get("profile","")) if _vp_safe_mode else ""
	_vp_recovery_active=false;_vp_recovery_reason="";_vp_battle_world=null;_vp_recovery_tick=-1
	_vp_probe=vp;_vp_prior_disable=vp.disable_3d;_vp_model_id=sim.get_instance_id();_vp_started=Time.get_ticks_msec()
	_vp_hb=-1;_vp_hb_at=-1;_vp_presented=false
	vp.disable_3d=true
	get_tree().process_frame.connect(_vp_probe_tick)
	print("VC_VIEWPORT_3D_PROBE ",JSON.stringify({"stage":"before_native_world_rebuild","actual_disable_3d":vp.disable_3d,"saved_disable_3d":_vp_prior_disable,"model_id":_vp_model_id,"native_tick":sim.ticks,"actual_ms":_vp_started}))

func _vp_probe_tick()->void:
	if not is_instance_valid(_vp_probe):return
	if _vp_safe_mode and _vp_recovery_active:
		if title_active and not _vp_battle_attached():_vp_probe_restore("actual_title_battle_detached");return
		_vp_safe_hold(_vp_recovery_reason);_vp_recovery_refresh();return
	if sim==null or sim.get_instance_id()!=_vp_model_id or title_active or staff_overview or orientation_suspended or debrief!=null:
		_vp_probe_restore("scope_lost");return
	var h:=_vp_probe_host()
	if _vp_safe_profile==VIEWPORT_SAFE_COUNT and h.get("profile","")!=VIEWPORT_SAFE_COUNT:_vp_probe_restore("count_safe_host_profile_lost");return
	if _vp_safe_profile==VIEWPORT_SAFE_RESUME and h.get("profile","")!=VIEWPORT_SAFE_RESUME:_vp_probe_restore("resume_safe_host_profile_lost");return
	var state:String=str(h.get("state",""))
	var now:=Time.get_ticks_msec()
	if not _vp_exact_int(h.get("sid")):
		_vp_probe_restore("host_missing_or_invalid");return
	var sid:int=int(h.sid)
	var native_sid:int=_web_render_bridge.session() if _web_render_bridge!=null else 0
	if state=="preload" and not _vp_presented and sid in [0,native_sid] and now>=_vp_started and now-_vp_started<=180000:return
	if state!="presented" or native_sid<=0 or sid!=native_sid or not _vp_exact_int(h.get("hb")) or int(h.hb)<0:
		_vp_probe_restore("native_fallback_or_invalid_lease");return
	var hb:int=int(h.hb)
	if hb>_vp_hb:
		_vp_hb=hb;_vp_hb_at=now
	elif hb<_vp_hb:
		_vp_probe_restore("heartbeat_reversed");return
	if _vp_hb_at<0 or now<_vp_hb_at or now-_vp_hb_at>3000:
		_vp_probe_restore("heartbeat_expired");return
	if not _vp_presented:
		_vp_presented=true
		print("VC_VIEWPORT_3D_PROBE ",JSON.stringify({"stage":"presented_native_session","session":native_sid,"actual_disable_3d":_vp_probe.disable_3d,"model_id":_vp_model_id,"actual_ms":now}))

func _queue_web_title_bridge_mount():
	if not OS.has_feature("web") or _web_title_host_checked or _web_title_bridge!=null:return
	_web_title_mount_frames=4
	if not get_tree().process_frame.is_connected(_try_web_title_bridge_mount):
		get_tree().process_frame.connect(_try_web_title_bridge_mount,CONNECT_ONE_SHOT)
func _try_web_title_bridge_mount():
	if _web_title_host_checked or _web_title_bridge!=null or not title_active or transition_pending:return
	_web_title_mount_frames-=1
	if is_instance_valid(lab_menu) and lab_menu.is_inside_tree():
		var title_candidate=WebTitleBridge.new(self)
		if title_candidate.scope() and title_candidate.current_state()=="crossroads_title" and not title_candidate._rows("crossroads_title").is_empty():
			_web_title_host_checked=true
			if title_candidate.mount_web():_web_title_bridge=title_candidate
			return
	if _web_title_mount_frames>0 and is_inside_tree() and not get_tree().process_frame.is_connected(_try_web_title_bridge_mount):
		get_tree().process_frame.connect(_try_web_title_bridge_mount,CONNECT_ONE_SHOT)
# A distinct host-opted cold publication gate, not an art eligibility waiver.
func _ridge_cold_web_host_scope()->bool:
	if not OS.has_feature("web") or sim==null or sim.get_script()!=TimberVisualModel or sim.players.size()!=4 or sim.map==null or sim.map.hex or sim.map.radius!=128 or sim.map.width!=257 or sim.map.mirror_layout_id!="v15_civic_crossroads_4p_geometry_v1":return false
	var raw:Variant=JavaScriptBridge.eval("(function(){try{var h=window.ValleyCrownRenderBridge,d=h&&Object.getOwnPropertyDescriptor(h,'native_ridge_art');return !!h&&h.enabled===true&&h.protocol==='vc-crossroads-render/1'&&['r268-viewport-safe-title-recovery-v1','r29-viewport-safe-resume-v1'].includes(h.native_viewport_3d_profile)&&d&&d.value==='r279-current-native-civic-ridge-v1'&&d.writable===false&&d.configurable===false?'exact':'absent';}catch(e){return 'absent';}})()",true)
	return str(raw)=="exact"

# Pure actual-world readiness, usable by isolated native QA. No state mutation.
func _ridge_cold_publish_ready(expected:int)->bool:
	return expected!=0 and is_inside_tree() and sim!=null and sim.get_instance_id()==expected and not _pocket_restoring and not title_active and not transition_pending and match_paused and _lab_scope() and is_instance_valid(camera) and crossroads_ridge.eligible(self) and is_instance_valid(crossroads_ridge.node) and crossroads_ridge.node.mesh is ArrayMesh and crossroads_ridge.layout==sim.map and crossroads_ridge.mask==sim.map.crossroads_ridges

func _finish_ridge_cold_publish(expected:int)->void:
	# Deferred only after actual successful mount; a title/new model invalidates
	# the expected id. Leave any unexpected attached failure safely held.
	if _ridge_cold_publish_model_id!=expected:return
	if not _ridge_cold_publish_ready(expected) or not _ridge_cold_web_host_scope():
		_vp_probe_restore("ridge_cold_post_mount_publish_gate")
		return
	_ridge_cold_publish_model_id=0
	print("VC_NATIVE_RIDGE_COLD_POST_MOUNT ",JSON.stringify({"actual_tick":int(sim.ticks),"actual_paused":match_paused,"actual_pocket_restoring":_pocket_restoring,"actual_model_id":str(expected),"actual_ridge_mask_cells":crossroads_ridge.mask.size()}))
	_refresh_web_render_bridge()

# Count restore-only publication gate. Do not classify incomplete native
# viewport lease packets as the legacy 4P logistics scope. No change to
# actual bridge validation, rules, save, camera, fog or native controls.
func _count_cold_web_host_scope(profile:String,dev_map:String)->bool:
	if not OS.has_feature("web") or not _vp_exact_count_safe_scope(profile,dev_map):return false
	var count:int=sim.players.size()
	var raw:Variant=JavaScriptBridge.eval("(function(){try{var h=window.ValleyCrownRenderBridge,c="+str(count)+",k=c===2?'construction_count_paid_profile':'construction_count_hex_paid_profile',v=c===2?'vc-native-construction-square-two-paid-barracks-v3':'vc-native-construction-hex-six-paid-barracks-v3',d=h&&Object.getOwnPropertyDescriptor(h,k);return !!h&&h.enabled===true&&h.protocol==='vc-crossroads-render/1'&&h.native_viewport_3d_profile==='r274-viewport-safe-count-two-six-v1'&&d&&d.value===v&&d.writable===false&&d.configurable===false?'exact':'absent';}catch(e){return 'absent';}})()",true)
	return str(raw)=="exact"

func external_count_restore_publication_held()->bool:
	return _count_cold_publish_model_id!=0

# Pure common state readiness for native headless diagnostics, no Web lease.
func _count_cold_native_ready(expected:int)->bool:
	return expected!=0 and is_inside_tree() and sim!=null and sim.get_instance_id()==expected and _vp_exact_count_safe_scope("grand_estates_realm","stronghold") and not _pocket_restoring and not title_active and not transition_pending and not pocket_busy and not orientation_suspended and match_paused and debrief==null and not match_menu_open() and not expanded_map_open() and is_instance_valid(world) and world.is_inside_tree() and is_instance_valid(camera) and camera.is_inside_tree() and is_instance_valid(pause_ui) and is_instance_valid(pause_ui.confirmation) and not pause_ui.confirmation.is_visible_in_tree() and is_instance_valid(pause_ui.resume_button) and not pause_ui.resume_button.disabled and pause_ui.resume_button.is_visible_in_tree() and not pause_ui.resume_button.pressed.get_connections().is_empty() and touch.positions.is_empty() and not is_instance_valid(realm_lobby.layer) and crossroads_ridge.eligible(self) and is_instance_valid(crossroads_ridge.node) and crossroads_ridge.node.mesh is ArrayMesh and crossroads_ridge.layout==sim.map and crossroads_ridge.mask==sim.map.crossroads_ridges

func _count_cold_publish_ready(expected:int)->bool:
	return _count_cold_native_ready(expected) and _vp_safe_mode and _vp_safe_profile==VIEWPORT_SAFE_COUNT and not external_viewport_recovery_active() and is_instance_valid(_vp_probe) and _vp_probe.disable_3d and _vp_model_id==expected and _vp_battle_attached() and _vp_battle_world.get_ref()==world and _count_cold_web_host_scope("grand_estates_realm","stronghold")

func _finish_count_cold_publish(expected:int)->void:
	if _count_cold_publish_model_id!=expected:return
	if not _count_cold_publish_ready(expected):
		_vp_probe_restore("count_cold_post_mount_publish_gate");return
	_count_cold_publish_model_id=0
	print("VC_NATIVE_COUNT_COLD_POST_MOUNT ",JSON.stringify({"actual_count":sim.players.size(),"actual_tick":int(sim.ticks),"actual_paused":match_paused,"actual_pocket_restoring":_pocket_restoring,"actual_model_id":str(expected),"actual_recovery":external_viewport_recovery_snapshot()}))
	_refresh_web_render_bridge()

func _refresh_web_render_bridge():
	if not OS.has_feature("web"):return
	# During actual restored-world rebuild, virtual refresh precedes ridge mount.
	# Neither mount_web nor publish may emit that incomplete source packet.
	if _ridge_cold_publish_model_id!=0:return
	if external_count_restore_publication_held():return
	if not _web_render_host_checked and _lab_scope() and not title_active and not transition_pending:
		_web_render_host_checked=true
		var candidate=WebRenderBridge.new(self)
		if candidate.mount_web():_web_render_bridge=candidate
	if _web_render_bridge!=null:_web_render_bridge.publish()

# Explicit new startup gate; never disables old/native/default titles or UI.
# Existing reconcile retains actual original mask before camera enters tree.
func prepare_external_battle_camera_before_tree()->void:
	var diagnostic:=false
	if OS.has_feature("web"):
		var diagnostic_host:Variant=JavaScriptBridge.eval("(function(){try{var h=window.ValleyCrownRenderBridge;return !!h&&h.enabled===true&&h.protocol==='vc-crossroads-render/1'&&h.native_draw_startup_profile==='r229-before-camera-tree-v1'?'diagnostic':'absent';}catch(e){return 'absent';}})()",true)
		diagnostic=str(diagnostic_host)=="diagnostic"
	if diagnostic:
		print("VC_NATIVE_PRE_CAMERA_PROBE ",JSON.stringify({"stage":"entry","ordinary_lab_scope":_lab_scope(),"title_active":title_active,"transition_pending":transition_pending,"lab_wide":lab_wide,"staff_overview":staff_overview,"camera_valid":is_instance_valid(camera),"camera_in_tree":camera.is_inside_tree() if is_instance_valid(camera) else false,"actual_camera_mask":camera.cull_mask if is_instance_valid(camera) else -1,"actual_controller_present":bots!=null,"enable_bots":enable_bots,"actual_model_present":sim!=null,"actual_model_script":sim.get_script().resource_path if sim!=null and sim.get_script()!=null else "","actual_ms":Time.get_ticks_msec()}))
	if not OS.has_feature("web") or not _lab_scope() or title_active or transition_pending or not lab_wide or staff_overview or not is_instance_valid(camera):return
	var host_enabled:Variant=JavaScriptBridge.eval("(function(){try{var h=window.ValleyCrownRenderBridge;return !!h&&h.enabled===true&&h.protocol==='vc-crossroads-render/1'?'enabled':'absent';}catch(e){return 'absent';}})()",true)
	if diagnostic:print("VC_NATIVE_PRE_CAMERA_PROBE ",JSON.stringify({"stage":"host_sentinel","actual_host_sentinel":str(host_enabled),"actual_ms":Time.get_ticks_msec()}))
	if str(host_enabled)!="enabled":return
	var h=JavaScriptBridge.get_interface("ValleyCrownRenderBridge")
	if diagnostic:print("VC_NATIVE_PRE_CAMERA_PROBE ",JSON.stringify({"stage":"host_interface","actual_host_present":h!=null,"actual_draw_profile":str(h.native_draw_profile) if h!=null else "","actual_draw_state":str(h.native_draw_state) if h!=null else "","actual_startup_profile":str(h.native_draw_startup_profile) if h!=null else "","actual_ms":Time.get_ticks_msec()}))
	if h==null or h.enabled!=true or str(h.protocol)!="vc-crossroads-render/1" or str(h.native_draw_profile)!="r222-external-battle-authority-only-v1" or str(h.native_draw_state)!="preload" or str(h.native_draw_startup_profile)!="r229-before-camera-tree-v1":return
	if _web_render_bridge==null:
		var candidate=WebRenderBridge.new(self)
		var mounted:bool=candidate.mount_web(true)
		if diagnostic:print("VC_NATIVE_PRE_CAMERA_PROBE ",JSON.stringify({"stage":"mount_result","actual_mount":mounted,"actual_authority_scope":candidate.scope(),"actual_draw":candidate.draw_budget_last,"actual_controller_present":bots!=null,"actual_ms":Time.get_ticks_msec()}))
		if not mounted:return
		_web_render_bridge=candidate
		_web_render_host_checked=true
	else:_web_render_bridge._sync_native_draw_budget()
	# No publish before world nodes finish; first real process frame handles it.
	var actual:Dictionary=_web_render_bridge.draw_budget_last
	if diagnostic:print("VC_NATIVE_PRE_CAMERA_PROBE ",JSON.stringify({"stage":"draw_before_camera_tree","actual_draw":actual,"actual_camera_mask":camera.cull_mask,"actual_camera_in_tree":camera.is_inside_tree(),"actual_controller_present":bots!=null,"actual_ms":Time.get_ticks_msec()}))
	if actual.get("suppressed",false) and camera.cull_mask==0:
		print("VC_NATIVE_PRE_CAMERA_CULL ",JSON.stringify({"actual_camera_in_tree":camera.is_inside_tree(),"actual_original_mask":actual.get("saved_native_camera_mask"),"actual_current_mask":camera.cull_mask,"actual_session":actual.get("session"),"actual_provisional_draw_only":_web_render_bridge.draw_budget.provisional_model_id!=0,"actual_model_identity":str(sim.get_instance_id()),"actual_camera_identity":str(camera.get_instance_id()),"actual_controller_present":bots!=null,"actual_model_mutated":false,"actual_ms":Time.get_ticks_msec()}))

## Bounded production route integration draft. Inherit current role selection,
## direct touch, feedback, district lens, save/Continue lifecycle verbatim.
## Exact typed Civic route: contact only extends to 2P; existing 4/6 art/query remain unchanged. No old route changes.
const Housing=preload("res://frontier_v9_r040_paid_house.gd")
const Finish=preload("res://frontier_v9_r041_district_finish.gd")
const Workshop=preload("res://frontier_v9_r042b_workshop_query.gd")
const DistrictForest=preload("res://frontier_v15_civic_crossroads_forest_canopy.gd")
const FieldDossier=preload("res://frontier_v15_civic_crossroads_field_dossier.gd")
const DistrictLandscape=preload("res://frontier_v15_civic_crossroads_product_district_contact.gd")
const TimberForecourt=preload("res://frontier_v19_timber_gate_forecourt.gd")
const TimberVisualModel=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const VisibleCombat=preload("res://frontier_v9_bounded_visible_combat.gd")
var civic_dossier:Control
const CrossRidge=preload("res://frontier_v15_crossroads_ridge.gd")
var crossroads_ridge=CrossRidge.new()
var product_landscape
var product_landscape_attempted:=false
var battle_console_clock:Panel
var battle_console_clock_value:Label
var battle_console_clock_title:Label
var battle_console_skin_key:Array=[]
var command_table_face
var command_table_settle_queued:=false
func _restore_command_table_now():
	if is_instance_valid(command_table_face):command_table_face.restore()
	if CommandTable.REVIEW_CANDIDATE:CommandTable.restore_prepared_buttons(self)
func _retire_command_table():
	if CommandTable.REVIEW_CANDIDATE:CommandTable.restore_prepared_buttons(self)
	if is_instance_valid(command_table_face):
		command_table_face.restore()
		command_table_face.queue_free()
	command_table_face=null
	command_table_settle_queued=false
func _queue_command_table_settle():
	if not CommandTable.REVIEW_CANDIDATE or command_table_settle_queued or not is_instance_valid(console_root):return
	command_table_settle_queued=true
	_settle_command_table.call_deferred(console_root.get_instance_id())
func _command_table_valid_settle(identity:int)->bool:
	return console_scene_identity(identity) and CommandTable.active(self) and console_active and not command_table_hold and console_plan.get("command_table_v3",false) and compact_action_grid.visible
func _hold_command_table():
	command_table_hold=true
	_restore_command_table_now()
	console_layout_key.clear()
	battle_console_skin_key.clear()
	queue_console()
func _settle_command_table(identity:int):
	# Final style preparation is complete before this deferred wait.
	# Wait for combined minimum and container sort, then request the exact
	# supported grid extent again. Godot may retain a former larger size
	# even after its minimum falls. Never size below actual new minimum.
	if not console_scene_identity(identity):return
	await get_tree().process_frame
	if not console_scene_identity(identity):return
	await get_tree().process_frame
	if not console_scene_identity(identity):return
	if not _command_table_valid_settle(identity):
		command_table_settle_queued=false
		_restore_command_table_now()
		return
	var page:int=console_page
	var pin:Array=console_layout_key.duplicate(true)
	if not CommandTable.settle_requested_grid(self):
		command_table_settle_queued=false
		_hold_command_table()
		return
	await get_tree().process_frame
	if not console_scene_identity(identity):return
	command_table_settle_queued=false
	if not _command_table_valid_settle(identity):
		_restore_command_table_now()
		return
	# A different page/context/resize during wait must be measured from
	# its own last final skin, never apply stale geometry to new commands.
	if page!=console_page or pin!=console_layout_key:
		_queue_command_table_settle()
		return
	if not is_instance_valid(command_table_face):
		command_table_face=CommandTable.new()
		command_table_face.name="ReviewedCrossroadsCommandTable"
		console_root.add_child(command_table_face)
	if not command_table_face.apply(self):
		# Actual settled geometry/descriptor mismatch: restore original live
		# cards and conservatively return to original layout for this match.
		_hold_command_table()
func _command_table_palette():
	if not CommandTable.active(self) or not console_plan.get("command_table_v3",false):return
	var header:=find_child("TeamHeader",true,false) as PanelContainer
	var nav:=find_child("RealmNavigationDock",true,false) as PanelContainer
	if not is_instance_valid(header) or not is_instance_valid(nav):return
	# Original ownership and fold layout unchanged; continuous surface,
	# low-contrast actual ashlar backing already mounted by Console.crust.
	header.add_theme_stylebox_override("panel",Console.flat(CommandTable.INK,CommandTable.INK,2.,0))
	nav.add_theme_stylebox_override("panel",Console.flat(CommandTable.INK,CommandTable.INK,0.,0))
	for k:int in 3:
		var tile:=find_child("ResourceLedger"+str(k),true,false) as PanelContainer
		if is_instance_valid(tile):tile.add_theme_stylebox_override("panel",Console.flat(CommandTable.INK,CommandTable.BRONZE,2.,0))
	console_rail.add_theme_stylebox_override("panel",Console.flat(CommandTable.INK,CommandTable.BRONZE,0.,1))
	map_panel.add_theme_stylebox_override("panel",Console.flat(CommandTable.INK,CommandTable.BRONZE,3.,1))
	r102_feedback.add_theme_stylebox_override("panel",Console.flat(CommandTable.INK,CommandTable.BRONZE,4.,1))

func _civic_contact_route()->bool:
	return sim!=null and SaveScope.enabled() and _lens_scope() and sim.players.size() in [2,4,6] and sim.map.landscape_profile=="plain"
func _bounded_landscape_route()->bool:
	return sim!=null and SaveScope.enabled() and _lens_scope() and sim.players.size() in [4,6] and sim.map.landscape_profile=="plain"
func _r040_scope()->bool:
	# Qualified helper compatibility alias: art is allowed only while the
	# actual scoped landscape mounted successfully. No partial hidden
	# art if texture/resource/scene initialization fails.
	return product_landscape!=null and _bounded_landscape_route()
func _release_landscape_art()->void:
	if product_landscape==null:return
	# Return every alternate render/query to exact existing original.
	for id in facilities:
		var holder:Node3D=facilities[id].model
		if not is_instance_valid(holder):continue
		var donor:=holder.get_node_or_null(Housing.NODE) as Node3D
		if is_instance_valid(donor):
			if donor.has_meta("r041_finishes"):Finish.set_enabled(donor,false,"housing")
			Housing.set_enabled(holder,donor,false)
		elif holder.get_child_count()==1:
			var body:=holder.get_child(0) as Node3D
			if is_instance_valid(body) and body.scene_file_path==Workshop.ASSET and body.has_meta("r041_finishes"):Finish.set_enabled(body,false,"siege_workshop")
	for id in resource_views:
		for piece:Node in resource_views[id]:
			if not is_instance_valid(piece) or not piece is MeshInstance3D or not piece.has_meta("r043_prior_photo"):continue
			var prior:Mesh=piece.get_meta("r043_prior_photo")
			if piece.mesh==piece.get_meta("r043_crown"):piece.mesh=prior
			piece.set_meta("belt_photo_mesh",prior)
	product_landscape.restore()
	product_landscape=null
	if terrain_art!=null:terrain_art.set_staff_overview(staff_overview)
	if sim!=null and not title_active and is_instance_valid(camera):refresh_stronghold_markers()
func _show_lab_menu():
	_count_cold_publish_model_id=0
	_retire_command_table()
	command_table_hold=false
	crossroads_ridge.retire()
	_retire_civic_dossier()
	if is_instance_valid(battle_console_clock):battle_console_clock.hide()
	# Title teardown disables processing and removes the old world before
	# another refresh. Release scoped materials while that world is live.
	_release_landscape_art()
	product_landscape_attempted=false
	discard_console_scene_lifetime()
	super._show_lab_menu()
	_ridge_cold_publish_model_id=0
	_vp_probe_restore("return_title")
	_queue_web_title_bridge_mount()
func rebuild_map_view(profile:String,dev_map:String,restored:Dictionary={})->bool:
	_ridge_cold_publish_model_id=sim.get_instance_id() if _pocket_restoring and _ridge_cold_web_host_scope() else 0
	_count_cold_publish_model_id=sim.get_instance_id() if _pocket_restoring and _count_cold_web_host_scope(profile,dev_map) else 0
	_retire_command_table()
	command_table_hold=false
	crossroads_ridge.retire()
	_retire_civic_dossier()
	_release_landscape_art()
	product_landscape_attempted=false
	discard_console_scene_lifetime()
	_vp_probe_restore("rebuild_previous")
	_vp_probe_begin(profile,dev_map)
	var rebuilt:bool=super.rebuild_map_view(profile,dev_map,restored)
	if _vp_safe_mode and is_instance_valid(_vp_probe) and is_instance_valid(world) and not title_active:_vp_battle_world=weakref(world)
	if not rebuilt:
		_vp_probe_restore("rebuild_failed");return false
	_update_product_landscape()
	if not SaveScope.ordinary_active_for(self) or not _lab_scope() or not crossroads_ridge.mount(self):
		_vp_probe_restore("ridge_mount_failed")
		lab_error="Crossroads ridge mount unavailable";return false
	if _ridge_cold_publish_model_id!=0:
		# _mount_regional_verified clears _pocket_restoring synchronously and
		# _finish_regional_restore installs the actual paused controls first.
		_finish_ridge_cold_publish.call_deferred(_ridge_cold_publish_model_id)
	if _count_cold_publish_model_id!=0:_finish_count_cold_publish.call_deferred(_count_cold_publish_model_id)
	return true
func _update_product_landscape()->void:
	if not _civic_contact_route() or terrain_art==null or not is_instance_valid(world):
		if product_landscape!=null:
			_release_landscape_art()
			product_landscape_attempted=false
		return
	if product_landscape==null and not product_landscape_attempted:
		product_landscape_attempted=true
		var candidate=TimberForecourt.new() if sim.get_script()==TimberVisualModel else DistrictLandscape.new()
		if candidate.mount(self):product_landscape=candidate
		else:push_warning("Bounded coherent landscape held: "+candidate.failure)
	if product_landscape==null:return
	# Contact-only 2P. Existing 4/6 replacement meshes and their query/animation scope stay exact.
	if _r040_scope():
		Housing.present(self)
		Finish.present(self)
		Workshop.markers(self)
		DistrictForest.present(self)
	if not product_landscape.refresh(self):
		_release_landscape_art()
		product_landscape_attempted=true
		return
	for p:Dictionary in sim.players:
		var h:Node3D=keep_views[p.seat]
		if h.get_node("LicensedCompleteCastle").visible and civic_full(p.seat) and p.hp>0. and product_landscape.courtyard_ready(p.seat):h.get_node("OccupiedPaving").hide()
func present_troop(view:Node3D,a:Dictionary,delta:float)->void:
	if _bounded_landscape_route() and VisibleCombat.present(self,view,a,delta):return
	VisibleCombat.clear(view)
	super.present_troop(view,a,delta)

func refresh(delta:float):
	super.refresh(delta)
	_update_product_landscape()
	if SaveScope.ordinary_active_for(self) and _lab_scope():crossroads_ridge.refresh(self)
	else:crossroads_ridge.retire()
	_refresh_battle_console_clock()
	_refresh_web_render_bridge()
func facility_at(ground:Vector3,ray:Vector3)->int:
	# Check the footprint and the roof projection. Security still comes
	# from the same seat-owned, finished-site gate used by sim.train.
	if not _r040_scope():return super.facility_at(ground,ray)
	var picked:=-1
	var best:=INF
	for i in sim.sites.size():
		var site:Dictionary=sim.sites[i]
		if site.owner!=seat or (not site.done and site.kind!="woodlot") or not visible_now(site.pos) or site.get("hp",1.0)<=0.0:continue
		var at:Vector3=where(site.pos)
		# New exact body authority only while this own workshop really has
		# the new fully-current visible art. Partial/current fallback keeps
		# the previous picker for the actual unchanged old body.
		if site.kind=="siege_workshop" and sim.players[site.owner].team==0 and Workshop.eligible(self,i)!=null:
			if Workshop.hit(self,i,ground,ray):
				var actual_score:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if actual_score<best:picked=i;best=actual_score
			continue
		if realm_forestry_ui() and site.kind=="woodlot" and sim._visible(seat,site.pos) and cell_at(ground) in sim.site_footprint(site.kind,site.pos):
			var ds:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
			if ds<best:picked=i;best=ds
			continue
		if site.kind=="storehouse" and compact_unified_mechanics_active():
			if not enemy_tower_full_sight(i):continue
			var body5:Node3D=facilities[i].model if facilities.has(i) else null
			if cell_at(ground) in sim.site_footprint(site.kind,site.pos) or StorehouseArt.hit(body5,ground,ray):
				var ds5:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if ds5<best:picked=i;best=ds5
			continue
		if site.kind=="watchtower":
			var body:Node3D=facilities[i].model if facilities.has(i) else null
			if cell_at(ground) in sim.site_footprint(site.kind,site.pos) or Lookout.hit(body,ground,ray):
				var ds:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if ds<best:picked=i;best=ds
			continue
		if (sim.production_halls_enabled() or sim.valley_compact_hall_combat_enabled()) and site.kind in ["barracks","stable"]:
			var body:Node3D=facilities[i].model if facilities.has(i) else null
			var footprint=sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)) if sim.valley_compact_hall_combat_enabled() else sim.site_footprint(site.kind,site.pos)
			if cell_at(ground) in footprint or HallArt.hit(body,ground,ray):
				var ds:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if ds<best:picked=i;best=ds
			continue
		if stronghold_dev and site.kind in ["housing","farm","market"]:
			var body:Node3D=facilities[i].model if facilities.has(i) else null
			if cell_at(ground) in sim.site_footprint(site.kind,site.pos) or TownArt.hit(body,ground,ray):
				var actual_score:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if actual_score<best:picked=i;best=actual_score
			continue
		var footprint_size:Vector2=sim.foundation_size(site.kind,site.get("legacy_pad",false))
		var roof:Vector3=ground+ray*((.25 if site.kind=="farm" else (1.0 if site.kind=="woodlot" else 1.65))/ray.y)
		var base_rect:=Rect2(Vector2(at.x,at.z)-footprint_size*0.5,footprint_size)
		var base2:=Vector2(ground.x,ground.z)
		var roof2:=Vector2(roof.x,roof.z)
		if not base_rect.has_point(base2) and not base_rect.has_point(roof2):continue
		var score:=minf(base2.distance_squared_to(base_rect.get_center()),roof2.distance_squared_to(base_rect.get_center()))
		if score<best:
			picked=i
			best=score
	return picked


## R050 actual bounded tactical console redesign: same node ownership and
## semantic signal dispatch. Page controls separate from command categories.
## No gameplay/collision/vision/AI/slot logic is changed.
func bounded_battle_console_v2()->bool:
	return sim!=null and SaveScope.enabled() and SaveScope.enabled() and _lab_scope() and lab_wide and not staff_overview and not title_active and sim.players.size() in [2,4,6]
func _battle_scope()->bool:
	return bounded_battle_console_v2() and console_active and console_plan.get("battle_console_v2",false) and is_instance_valid(console_root)
func mount_console():
	super.mount_console()
	if not _battle_scope() or not is_instance_valid(console_context_frame):return
	# Move only existing page Buttons: no replacement, callback, or hidden
	# copy. Their actual page/cancel/selection ownership stays in parent.
	for b:Button in [console_prev,console_next]:
		if is_instance_valid(b) and b.get_parent()!=console_context_frame:b.reparent(console_context_frame,false)
	battle_console_skin_key.clear()
	_mount_battle_console_clock()
func _mount_battle_console_clock():
	if not _battle_scope():return
	if is_instance_valid(battle_console_clock):return
	battle_console_clock=Panel.new();battle_console_clock.name="TacticalMatchClock"
	battle_console_clock.mouse_filter=Control.MOUSE_FILTER_IGNORE
	battle_console_clock.add_theme_stylebox_override("panel",Console.flat(Color("#28332b"),Color("#9a8056"),3.,2))
	console_root.add_child(battle_console_clock);battle_console_clock.hide()
	battle_console_clock_title=Label.new();battle_console_clock_title.name="BattleClockTitle";locale.label(battle_console_clock_title)
	battle_console_clock_title.text="戰時";battle_console_clock_title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	battle_console_clock_title.mouse_filter=Control.MOUSE_FILTER_IGNORE;battle_console_clock.add_child(battle_console_clock_title)
	battle_console_clock_value=Label.new();battle_console_clock_value.name="BattleClockElapsed";locale.label(battle_console_clock_value)
	battle_console_clock_value.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	battle_console_clock_value.mouse_filter=Control.MOUSE_FILTER_IGNORE;battle_console_clock.add_child(battle_console_clock_value)
func _refresh_battle_console_clock():
	if not is_instance_valid(battle_console_clock):return
	if not _battle_scope() or match_paused or match_menu_open() or expanded_map_open() or debrief!=null:
		battle_console_clock.hide();return
	if not is_instance_valid(battle_console_clock_value):return
	var seconds:int=maxi(0,floori(sim.ticks*sim.DT))
	var next:String="%02d:%02d"%[seconds/60,seconds%60]
	if battle_console_clock_value.text!=next:battle_console_clock_value.text=next
	# Actual visible gap after legacy fold; don't invent an empty 568 slot.
	var header:=find_child("TeamHeader",true,false) as Control
	var toggle:Button=grand_controls.economy_toggle
	if not console_plan.wide or not is_instance_valid(header) or not is_instance_valid(toggle) or not toggle.is_visible_in_tree():
		battle_console_clock.hide();return
	var sc:Vector2=console_plan.scale;var a:Rect2=header.get_global_rect();var b:Rect2=toggle.get_global_rect()
	var r:=Rect2(Vector2(a.end.x+4./sc.x,a.position.y),Vector2(b.position.x-a.end.x-8./sc.x,minf(a.size.y,b.size.y)))
	if r.size.x*sc.x<64. or r.size.y*sc.y<44.:
		battle_console_clock.hide();return
	if not console_plan.header.encloses(r):battle_console_clock.hide();return
	r.position-=console_root.get_global_rect().position
	Console.place(battle_console_clock,r)
	Console.text_label(battle_console_clock_title,11.,sc,Console.MUTED)
	Console.text_label(battle_console_clock_value,17.,sc)
	Console.place(battle_console_clock_title,Rect2(Vector2.ZERO,Vector2(r.size.x,22./sc.y)))
	Console.place(battle_console_clock_value,Rect2(Vector2(0.,22./sc.y),Vector2(r.size.x,r.size.y-22./sc.y)))
	battle_console_clock.show()
func _refresh_civic_dossier():
	if not _battle_scope() or not is_instance_valid(console_root):
		if is_instance_valid(civic_dossier):civic_dossier.restore()
		return
	if not is_instance_valid(civic_dossier):
		civic_dossier=FieldDossier.new();civic_dossier.name="CivicFieldIntelligence";console_root.add_child(civic_dossier)
	civic_dossier.refresh_from(self)
func _retire_civic_dossier():
	if is_instance_valid(civic_dossier):civic_dossier.restore();civic_dossier.queue_free()
	civic_dossier=null
func refresh_deck():
	super.refresh_deck()
	if CommandTable.REVIEW_CANDIDATE:_queue_command_table_settle()
	if _battle_scope():_battle_inspector()
	_refresh_civic_dossier()
func _battle_inspector():
	var p:Dictionary=console_plan;var sc:Vector2=p.scale
	realm_card_icon.custom_minimum_size=Vector2(52.,46.)/sc if p.wide else Vector2(48.,44.)/sc
	var portrait:=realm_card_icon.get_parent() as PanelContainer
	if is_instance_valid(portrait):portrait.add_theme_stylebox_override("panel",Console.flat(Color("#26362d"),Color("#b19464"),2.,2))
	realm_card_health.custom_minimum_size.y=10./sc.y
	realm_card_value.custom_minimum_size.y=14./sc.y
	Console.text_label(realm_card_value,12.,sc)
	Console.text_label(realm_card_title,14. if p.wide else 13.,sc)
	Console.text_label(realm_card_hint,12.,sc,Color("#e1d9c7"))
	realm_card_title.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	realm_card_title.max_lines_visible=2
func apply_console(identity:int):
	if not console_scene_identity(identity):return
	super.apply_console(identity)
	if CommandTable.REVIEW_CANDIDATE:
		if not CommandTable.active(self) or not console_plan.get("command_table_v3",false):
			_restore_command_table_now()
		else:_queue_command_table_settle()
	_refresh_civic_dossier()
	if not _battle_scope():return
	var p:Dictionary=console_plan;var sc:Vector2=p.scale
	var k:Array=[console_layout_key,compact_action_grid.visible,compact_grid_target_row.visible,console_page_label.text,console_prev.visible,console_next.visible]
	if battle_console_skin_key==k:return
	battle_console_skin_key=k.duplicate(true)
	_battle_inspector()
	# Distinct actual minimap, portrait panel and action rail instead of one
	# flat rectangular button grid. Actual map object unchanged.
	map_panel.add_theme_stylebox_override("panel",Console.flat(Color("#1e2824"),Color("#b89b66"),3.,2))
	r102_feedback.add_theme_stylebox_override("panel",Console.flat(Color("#192822"),Color("#ad9468"),4.,2))
	console_rail.add_theme_stylebox_override("panel",Console.flat(Color("#17221d"),Color("#b39b70"),0.,2))
	if compact_action_grid.visible:
		var info:Rect2=p.info
		var multiple:bool=console_prev.visible or console_next.visible
		var h:float=48. if multiple else 25.
		var strip:=Rect2(Vector2(info.position.x,info.position.y-(h+4.)/sc.y),Vector2(info.size.x,h/sc.y))
		Console.place(console_context_frame,strip)
		console_context_frame.add_theme_stylebox_override("panel",Console.flat(Color("#27362d"),Color("#a18b60"),0.,2))
		if multiple:
			var left:=Rect2(Vector2(2.,2.)/sc,Vector2(44.,44.)/sc)
			var right:=Rect2(Vector2(strip.size.x-46./sc.x,2./sc.y),Vector2(44.,44.)/sc)
			Console.control(console_prev,left.size,sc);Console.place(console_prev,left)
			Console.control(console_next,right.size,sc);Console.place(console_next,right)
			var mid_x:=48./sc.x;var mid_w:=strip.size.x-96./sc.x
			Console.place(compact_grid_heading,Rect2(Vector2(mid_x,0.),Vector2(mid_w,24./sc.y)))
			Console.place(console_page_label,Rect2(Vector2(mid_x,24./sc.y),Vector2(mid_w,22./sc.y)))
			compact_grid_heading.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;console_page_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		else:
			Console.place(compact_grid_heading,Rect2(Vector2(4.,0.)/sc,Vector2(strip.size.x-42./sc.x,25./sc.y)))
			Console.place(console_page_label,Rect2(Vector2(strip.size.x-38./sc.x,0.),Vector2(34.,25.)/sc))
			compact_grid_heading.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT;console_page_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
		Console.text_label(compact_grid_heading,12.,sc);Console.text_label(console_page_label,11.,sc,Console.MUTED)
		# Same real cards and cost nodes. Enlarge actual authored portraits;
		# dedicated art/caption/price rows rather than a tiny floating image.
		for button:Button in console_commands:
			if not is_instance_valid(button) or button.get_parent()!=compact_action_grid or not button.is_visible_in_tree():continue
			if CommandTable.REVIEW_CANDIDATE:CommandTable.restore_prepared_hitbox(button)
			_battle_action_card(button,sc)
		if CommandTable.REVIEW_CANDIDATE:
			CommandTable.snapshot(self,"post_landscape_final_skin")
			# This is the LAST skin writer for the current page. Prepare the
			# paid-only hit surfaces only now, not inside super.apply_console.
			if CommandTable.active(self) and not command_table_hold and p.get("command_table_v3",false):
				for button:Button in console_commands:
					if not is_instance_valid(button) or button.get_parent()!=compact_action_grid or not button.is_visible_in_tree():continue
					if not CommandTable.prepare_overlay_hitbox(self,button,button.custom_minimum_size,sc):
						_hold_command_table()
						return
				CommandTable.snapshot(self,"post_final_paid_hitbox_prepare")
	elif compact_grid_target_row.visible and is_instance_valid(compact_grid_target_button):
		_battle_action_card(compact_grid_target_button,sc)
	_command_table_palette()
	_refresh_battle_console_clock()
func _battle_action_card(button:Button,sc:Vector2):
	var portrait:=button.get_node_or_null("ArtPortrait") as TextureRect
	var price:=button.get_node_or_null("CommandPrice") as Control
	var pictured:=is_instance_valid(portrait) and portrait.visible and portrait.texture!=null
	var priced:=is_instance_valid(price) and price.visible
	if pictured:
		portrait.set_anchors_preset(Control.PRESET_CENTER_TOP)
		portrait.offset_left=-34./sc.x;portrait.offset_right=34./sc.x
		portrait.offset_top=2./sc.y;portrait.offset_bottom=40./sc.y
		portrait.mouse_filter=Control.MOUSE_FILTER_IGNORE
	for state:String in ["normal","hover","pressed","disabled"]:
		var fill:=Color("#25352b");var edge:=Color("#9c845a")
		if state=="hover":fill=Color("#354a38");edge=Console.GOLD
		elif state=="pressed":fill=Color("#665331");edge=Color("#e4c98c")
		elif state=="disabled":fill=Color("#1d2722");edge=Color("#57645a")
		var skin:=Console.flat(fill,edge,2.,2)
		skin.content_margin_top=(42. if pictured else 3.)/sc.y
		skin.content_margin_bottom=(22. if priced else 3.)/sc.y
		button.add_theme_stylebox_override(state,skin)
func settle_console_fold():
	super.settle_console_fold()
	_refresh_battle_console_clock()
	_refresh_civic_dossier()
func retire_console():
	_retire_command_table()
	_retire_civic_dossier()
	if is_instance_valid(battle_console_clock):
		battle_console_clock.hide();battle_console_clock.queue_free()
	battle_console_clock=null;battle_console_clock_title=null;battle_console_clock_value=null
	battle_console_skin_key.clear()
	super.retire_console()

func set_match_paused(paused:bool,background:bool=false):
	if not paused and external_viewport_recovery_active() and not _vp_recovery_permit:return
	if paused and CommandTable.REVIEW_CANDIDATE:_restore_command_table_now()
	super.set_match_paused(paused,background)
	if CommandTable.REVIEW_CANDIDATE:queue_console()
	_refresh_battle_console_clock()
	_refresh_civic_dossier()
func open_match_menu():
	if CommandTable.REVIEW_CANDIDATE:_restore_command_table_now()
	super.open_match_menu()
	_refresh_battle_console_clock()
	_refresh_civic_dossier()
func close_match_menu():
	super.close_match_menu()
	if CommandTable.REVIEW_CANDIDATE:queue_console()
	_refresh_battle_console_clock()
	_refresh_civic_dossier()

const RegionalTerrain=preload("res://frontier_v15_civic_crossroads_product_terrain.gd")
func draw_ground(town_court:bool=false):
	if not SaveScope.enabled() or not _lab_scope():
		super.draw_ground(town_court);return
	terrain_art=RegionalTerrain.new()
	# Private road appearance only, isolated to explicitly selected compact v2/v3 maps.
	var exact:=_lab_scope() and not staff_overview
	world.add_child(terrain_art.build(sim.map,CELL,sight_texture,exact,exact,exact,exact,exact,false,exact and sim.players.size() in [2,4,6],exact))

	if sim.map.landscape_profile in ["ponds","river"]:
		var pond:=PondArt.build(sim.map,sight_texture)
		if pond!=null:
			pond.material_override.set_shader_parameter("realm_shallow",sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"])
			world.add_child(pond)

	if sim.map.landscape_profile=="highlands":
		var rock:=HighlandArt.build(sim.map,sight_texture)
		if rock!=null:world.add_child(rock)

## Expanded-map input can show/hide the modal synchronously before the
## normal refresh loop has a chance to reflect its visibility. Keep the
## clock's existing scope predicate and actual map callbacks unchanged.
func open_expanded_map():
	_restore_command_table_now()
	super.open_expanded_map()
	_refresh_battle_console_clock()
	_refresh_civic_dossier()
func close_expanded_map():
	super.close_expanded_map()
	if CommandTable.REVIEW_CANDIDATE:queue_console()
	_refresh_battle_console_clock()
	_refresh_civic_dossier()

func refresh_paid_workcourt():
	if not _lab_scope():super.refresh_paid_workcourt()

func _exit_tree():
	_vp_probe_restore("exit_tree")
	if is_inside_tree() and get_tree().process_frame.is_connected(_try_web_title_bridge_mount):get_tree().process_frame.disconnect(_try_web_title_bridge_mount)
	if _web_title_bridge!=null:_web_title_bridge.dispose()
	_web_title_bridge=null
	if _web_render_bridge!=null:_web_render_bridge.dispose()
	_web_render_bridge=null
	crossroads_ridge.retire()
	super._exit_tree()
