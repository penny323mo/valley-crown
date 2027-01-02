extends "res://frontier_v15_civic_crossroads_product_preview_view.gd"
## Standalone native 4P spacing private scene, fresh-only.
## Existing authoritative battlefield, camera, touch, selection, paid
## command buttons, fog, simulation and AI; no old PCK default changes.
const SpacingEntry=preload("res://frontier_r51_spacing_entry.gd")
const SpacingScope=preload("res://frontier_r51_spacing_scope.gd")
const SpacingSlotFence=preload("res://frontier_r51_spacing_slot_fence.gd")
const SpacingPause=preload("res://frontier_r51_spacing_pause.gd")
const R118Pause=preload("res://frontier_r118_spacing_manual_pause.gd")
const R118RecordsTitle=preload("res://frontier_r122_cinematic_direct_title.gd")
const R118Slot=preload("res://frontier_r118_four_manual_slot.gd")
const R148Restore=preload("res://frontier_r118_four_verified_mount.gd")
const R148ViewCodec=preload("res://frontier_r118_four_view_checkpoint.gd")
const R148_CONTINUE_ARG="--r148-native-continue-private"
var r148_continue_busy:=false
var r148_last_restore:Dictionary={}

const R121SaveObserver=preload("res://frontier_r121_native_save_observer.gd")
var r121_save_observer=R121SaveObserver.new()
const R123CommandTrace=preload("res://frontier_r123_native_command_trace.gd")
var r123_command_trace
var r118_last_manual:Dictionary={}
var r118_title_records:Button
const SpacingBridge=preload("res://frontier_r83_startup_transition_bridge.gd")
const R53Forecourt=preload("res://frontier_r53_spacing_gate_forecourt.gd")
const R53RegionalTerrain=preload("res://frontier_v15_civic_crossroads_product_terrain.gd")
const R67Title=preload("res://frontier_r67_native_immersive_title.gd")
const R70BattleHUD=preload("res://frontier_r70_native_battle_hud_layout.gd")
var r70_battle_hud
const R70NativeHD=preload("res://frontier_r70_native_four_hd.gd")
var r70_native_hd=R70NativeHD.new()
const R82NativeArchitecture=preload("res://frontier_r82_native_architecture.gd")
var r82_native_architecture=R82NativeArchitecture.new()
const R184Portal=preload("res://frontier_r184_native_barracks_portal.gd")
var r184_portal=R184Portal.new()
const R95LeadRoof=preload("res://frontier_r95_native_lead_roof.gd")
var r95_lead_roof=R95LeadRoof.new()
const R83WorkerDetail=preload("res://frontier_r83_native_worker_detail.gd")
var r83_worker_detail=R83WorkerDetail.new()
const R472WorkerDetail=preload("res://frontier_r316_six_worker_wool.gd")
var r472_worker_admitted:bool=false
const R130ArmoredSpear=preload("res://frontier_r130_native_armored_spear.gd")
var r130_armored_spear=R130ArmoredSpear.new()
const R159ArcherWool=preload("res://frontier_r159_native_archer_wool.gd")
var r159_archer_wool=R159ArcherWool.new()
const R219HorseDetail=preload("res://frontier_r219_native_horse_detail.gd")
var r219_horse_detail=R219HorseDetail.new()
const R78DetailedKeep=preload("res://frontier_r78_native_detailed_keep.gd")
var r78_detailed_keep=R78DetailedKeep.new()
const R458Gatecourt=preload("res://frontier_r458_private_four_gatecourt.gd")
var r458_gatecourt=R458Gatecourt.new()
const R212KeepLogistics=preload("res://frontier_r212_native_keep_logistics.gd")
var r212_keep_logistics=R212KeepLogistics.new()
const R102PrivateCivic=preload("res://frontier_r102_private_civic_precinct.gd")
var r102_private_civic=R102PrivateCivic.new()
const R82Environment=preload("res://frontier_r293_six_woodland.gd")
var r82_environment=R82Environment.new()
var product_landscape
var r53_landscape_attempted:=false
const R86TacticalCamera=preload("res://frontier_r86_tactical_camera.gd")
var r86_tactical_camera_receipt:Dictionary={}
# Explicit private Web quality candidate only. Existing native quality menu
# can still be toggled deliberately. Never modify physical input or logical
# viewport coordinates, native canvas backing or render engine selection.
const R126_SSAA_ARG="--r126-native-quality-private"
const R126_SSAA_SCALE:=1.25
const R126_SSAA_MAX_RENDER_PIXELS:=850000
const R161NativeQuality=preload("res://frontier_r161_native_render_quality.gd")
var r161_high_requested:=true
# R174: title opens at standard internal allocation. The same real native
# model earns higher quality in bounded steps after native post-draw signals.
# No CPU signal is represented as GPU completion or device performance.
const R174_STARTUP_MIN_FRAMES:=8
const R174_STARTUP_MIN_MS:=2000
const R174_STEADY_MAX_GAP_MS:=500
const R174_STAGE_DEADLINE_MS:=45000
# R202: smaller real 3D target allocation steps. Same R161 axis/pixel cap,
# same original post-draw stability, same native camera/input coordinates.
const R202_QUALITY_STEPS:Array[float]=[1.05,1.15,1.25,1.30,1.40]
# R210 optional native WebGL2 polygon AA. Explicit private flag only.
# No simultaneous SSAA + MSAA, no new render/draw/texture code.
const R210_MSAA_ARG="--r210-native-msaa2-private"
const R210_MAX_COVERAGE_SLOTS:=1050000
const R210_MAX_MSAA_TARGET_BYTES:=8400000
var r210_attempted:=false
var r210_owned:=false
var r210_retire_pending:=false
var r210_pending_reason:=""
var r210_retire_retry_after_ms:int=0
var r210_reason:="not_requested"
var r210_capability:Dictionary={}
var r210_last_frame_ms:int=0
var r210_grace_draws:int=0
var r210_slow_draw_gaps:int=0
func _r210_requested()->bool:
	return R161NativeQuality.enabled() and _r126_quality_enabled() and R210_MSAA_ARG in OS.get_cmdline_user_args()
func _r210_release_owned(reason:String)->void:
	if r210_owned and get_viewport().msaa_3d==Viewport.MSAA_2X:
		get_viewport().msaa_3d=Viewport.MSAA_DISABLED
	r210_owned=false;r210_retire_pending=false;r210_pending_reason="";r210_retire_retry_after_ms=0;r210_reason=reason
	r210_last_frame_ms=0;r210_grace_draws=0;r210_slow_draw_gaps=0
func _r210_reset()->void:
	_r210_release_owned("awaiting_base_stability" if _r210_requested() else "not_requested")
	r210_attempted=false;r210_capability.clear()
func _r210_read_capability(backing:Vector2i)->Dictionary:
	# Called only after a real same-model native post-draw. The connected
	# engine's existing WebGL2 context is read, no test alloc or GL mutation.
	var raw:Variant=JavaScriptBridge.eval("(function(){try{var c=document.getElementById('canvas');if(!c||!c.isConnected)return '';var g=c.getContext('webgl2');if(!g||g.isContextLost())return '';var f=function(x){return Array.from(g.getInternalformatParameter(g.RENDERBUFFER,x,g.SAMPLES)||[]);};return JSON.stringify({schema:'vc-r210-webgl2-sample-capability/1',drawing:[g.drawingBufferWidth,g.drawingBufferHeight],maxSamples:g.getParameter(g.MAX_SAMPLES),maxRenderbuffer:g.getParameter(g.MAX_RENDERBUFFER_SIZE),rgb8:f(g.RGB8),rgba8:f(g.RGBA8),depth24Stencil8:f(g.DEPTH24_STENCIL8),defaultContextAntialias:g.getContextAttributes()?.antialias===true});}catch(e){return '';}})()",true)
	if not raw is String or str(raw).is_empty():return {}
	var q:Variant=JSON.parse_string(str(raw))
	if not q is Dictionary or q.get("schema","")!="vc-r210-webgl2-sample-capability/1":return {}
	var d:Array=q.get("drawing",[])
	if d.size()!=2 or int(d[0])!=backing.x or int(d[1])!=backing.y:return {}
	return q
func _r210_try_request(backing:Vector2i,late_base:bool)->bool:
	if not _r210_requested() or r210_attempted or r210_owned:return false
	r210_attempted=true
	var viewport:=get_viewport()
	if not is_equal_approx(r174_stage_cap,1.0) or not is_equal_approx(viewport.scaling_3d_scale,1.0) or viewport.msaa_3d!=Viewport.MSAA_DISABLED or viewport.use_hdr_2d or viewport.use_xr:
		r210_reason="base_topology_not_eligible";return false
	var pixels:int=backing.x*backing.y
	if pixels<=0 or pixels*2>R210_MAX_COVERAGE_SLOTS or pixels*16>R210_MAX_MSAA_TARGET_BYTES:
		# No reduced backing or forced higher budget. R202 remains available.
		r210_reason="coverage_or_attachment_budget_held";return false
	r210_capability=_r210_read_capability(backing)
	if r210_capability.is_empty() or int(r210_capability.get("maxSamples",0))<2 or int(r210_capability.get("maxRenderbuffer",0))<maxi(backing.x,backing.y):
		r210_reason="actual_context_capability_unavailable";return false
	# Require exact 2 in both 8-bit color formats and D24S8 sample lists,
	# rather than trusting MAX_SAMPLES alone or accepting a 4x round-up.
	for key:String in ["rgb8","rgba8","depth24Stencil8"]:
		var samples:Variant=r210_capability.get(key,[])
		if not samples is Array or not (2 in samples):
			r210_reason="exact_two_sample_formats_unavailable";return false
	if late_base:r202_late_reassessment_used=true
	r174_quality_reason="r210_msaa_deferred";r210_reason="one_request_deferred"
	call_deferred("_r210_apply_requested",r174_quality_model,backing)
	return true
func _r210_apply_requested(model_id:int,backing:Vector2i)->void:
	if not _r210_requested() or not r161_high_requested or not SpacingScope.active_view(self) or sim.get_instance_id()!=model_id or r174_quality_model!=model_id or r174_quality_backing!=backing or r174_quality_reason!="r210_msaa_deferred" or not r210_attempted:return
	var b:Dictionary=R161NativeQuality.read_canvas()
	if b.get("schema","")!="vc-r161-native-canvas-budget/1" or int(b.get("activePointerCount",-1))!=0 or b.get("pendingResize",true) or _r126_actual_canvas_backing()!=backing:
		r210_reason="deferred_input_or_resize_hold";_r174_begin_stage("r210_base_released");return
	var v:=get_viewport()
	if not is_equal_approx(v.scaling_3d_scale,1.0) or v.msaa_3d!=Viewport.MSAA_DISABLED or v.use_hdr_2d or v.use_xr:
		r210_reason="deferred_native_setting_changed";_r174_begin_stage("r210_base_released");return
	v.msaa_3d=Viewport.MSAA_2X
	r210_owned=v.msaa_3d==Viewport.MSAA_2X
	if not r210_owned:
		r210_reason="native_property_request_held";_r174_begin_stage("r210_base_released");return
	r210_reason="native_property_2x_requested_actual_gpu_unverified"
	r174_quality_reason="r210_msaa_active_no_ssaa"
	r210_last_frame_ms=0;r210_grace_draws=0;r210_slow_draw_gaps=0
	realm_high_quality=true
	if is_instance_valid(pause_ui):
		pause_ui.show_quality(true)
		if is_instance_valid(pause_ui.quality_button):pause_ui.quality_button.text="畫質：2倍邊緣平滑（待確認）"
func _r210_queue_retire(reason:String)->void:
	if r210_retire_pending:return
	r210_retire_pending=true;r210_pending_reason=reason;r210_retire_retry_after_ms=Time.get_ticks_msec()+500
	call_deferred("_r210_retire",r174_quality_model,r174_quality_backing,reason)
func _r210_monitor(now:int)->void:
	if not r210_owned:return
	if r210_retire_pending:
		# Wait for real no-contact geometry before the one requested retirement.
		if now>=r210_retire_retry_after_ms:
			r210_retire_retry_after_ms=now+500
			call_deferred("_r210_retire",r174_quality_model,r174_quality_backing,r210_pending_reason)
		return
	if get_viewport().msaa_3d!=Viewport.MSAA_2X:
		_r210_queue_retire("native_property_changed");return
	if r210_last_frame_ms==0:r210_last_frame_ms=now;return
	var gap:int=now-r210_last_frame_ms
	r210_last_frame_ms=now
	# Two post-draw intervals allow the one requested allocation to settle.
	if r210_grace_draws<2:r210_grace_draws+=1;return
	if gap>R174_STEADY_MAX_GAP_MS:r210_slow_draw_gaps+=1
	else:r210_slow_draw_gaps=0
	if r210_slow_draw_gaps>=3:
		_r210_queue_retire("slow_native_postdraw_gaps")
func _r210_retire(model_id:int,backing:Vector2i,reason:String)->void:
	if not SpacingScope.active_view(self) or sim.get_instance_id()!=model_id or r174_quality_model!=model_id or r174_quality_backing!=backing or not r210_retire_pending or r210_pending_reason!=reason:return
	# A resize/input event may have happened since the post-draw; avoiding
	# render-target reallocation under live contacts applies to rollback too.
	var b:Dictionary=R161NativeQuality.read_canvas()
	if b.get("schema","")!="vc-r161-native-canvas-budget/1" or int(b.get("activePointerCount",-1))!=0 or b.get("pendingResize",true):return
	_r210_release_owned(reason)
	if reason=="manual_quality_changed":
		r161_high_requested=false;r126_quality_manual=true
	# One attempt was consumed; ordinary R202 ramp can earn its own new
	# stable window, never re-enable MSAA for this same model/backing.
	r174_stage_cap=1.0
	_r174_begin_stage("r210_base_released")
	_r126_apply_default_render_quality()
var r202_late_reassessment_used:=false
var r202_quality_prior_cap:=1.0
var r202_late_steady_frames:int=0
var r202_late_steady_start_ms:int=0
var r202_late_last_frame_ms:int=0
var r174_quality_model:int=0
var r174_quality_backing:=Vector2i.ZERO
var r174_stage_cap:=1.0
var r174_stage_started_ms:int=0
var r174_last_frame_ms:int=0
var r174_steady_start_ms:int=0
var r174_steady_frames:int=0
var r174_total_frames:int=0
var r174_quality_reason:="title_or_unmounted"
func _r174_reset_quality()->void:
	_r210_reset()
	r174_quality_model=0;r174_quality_backing=Vector2i.ZERO;r174_stage_cap=1.0
	r174_stage_started_ms=0;r174_last_frame_ms=0;r174_steady_start_ms=0;r174_steady_frames=0;r174_total_frames=0
	r174_quality_reason="title_or_unmounted"
	r202_late_reassessment_used=false;r202_quality_prior_cap=1.0
	r202_late_steady_frames=0;r202_late_steady_start_ms=0;r202_late_last_frame_ms=0
func _r174_begin_stage(reason:String)->void:
	r174_stage_started_ms=Time.get_ticks_msec();r174_last_frame_ms=0;r174_steady_start_ms=0;r174_steady_frames=0
	r174_quality_reason=reason
func _r174_quality_post_draw()->void:
	if not R161NativeQuality.enabled() or not _r126_quality_enabled() or r174_quality_model==0:return
	if not SpacingScope.active_view(self) or sim.get_instance_id()!=r174_quality_model:return
	var now:=Time.get_ticks_msec()
	# Passive monitor only if our explicit real radiance resource is bound.
	# Keep monitoring even after the existing real quality ramp is complete.
	if r220_ibl.sky!=null and r220_ibl.monitor(now):
		call_deferred("_r220_retire_ibl",r174_quality_model,"slow_native_postdraw_gaps")
		return
	if not r161_high_requested or r174_stage_cap>=1.4 or r174_quality_reason in ["target_budget_limit","promotion_deferred","r210_msaa_deferred","r220_ibl_deferred"]:return
	if r210_owned:_r210_monitor(now);return
	var late_base_reassessment:bool=r174_quality_reason=="held_stage_deadline"
	if late_base_reassessment:
		# Initial boot can be busy while real native art is loaded. A held base
		# is not an allocation failure. Permit one later opportunity, ONLY if
		# still at 1x and the SAME genuine stability gate actually becomes true.
		# No timer retry, no forced action, no late promotion after a raised stage.
		if r202_late_reassessment_used or not is_equal_approx(r174_stage_cap,1.0):return
		if r202_late_last_frame_ms==0 or now-r202_late_last_frame_ms>R174_STEADY_MAX_GAP_MS:
			r202_late_steady_start_ms=now;r202_late_steady_frames=0
		r202_late_last_frame_ms=now;r202_late_steady_frames+=1
		if r202_late_steady_frames<R174_STARTUP_MIN_FRAMES or now-r202_late_steady_start_ms<R174_STARTUP_MIN_MS:return
	else:
		if now-r174_stage_started_ms>R174_STAGE_DEADLINE_MS:
			r174_quality_reason="held_stage_deadline"
			r202_late_steady_frames=0;r202_late_steady_start_ms=0;r202_late_last_frame_ms=0
			if is_instance_valid(pause_ui) and is_instance_valid(pause_ui.quality_button):
				pause_ui.quality_button.text="畫質：維持目前（未達穩定）"
			return
		if r174_last_frame_ms==0 or now-r174_last_frame_ms>R174_STEADY_MAX_GAP_MS:
			r174_steady_start_ms=now;r174_steady_frames=0
		r174_last_frame_ms=now;r174_steady_frames+=1;r174_total_frames+=1
		if r174_steady_frames<R174_STARTUP_MIN_FRAMES or now-r174_steady_start_ms<R174_STARTUP_MIN_MS:return
	# Existing actual canvas and native input safety gate. No active-pointer
	# resize, no logical viewport, light, texture LOD, or command changes.
	var b:Dictionary=R161NativeQuality.read_canvas()
	if b.get("schema","")!="vc-r161-native-canvas-budget/1" or int(b.get("activePointerCount",-1))!=0 or b.get("pendingResize",true):return
	if _r126_actual_canvas_backing()!=r174_quality_backing:
		_r126_apply_default_render_quality();return
	if not bool(r126_quality_receipt.get("actual_canvas_budget_admitted",false)):return
	# Explicit IBL candidate waits for actual native tick40 and the same
	# original steady-frame/actual pointer gate. Never concurrent with R210.
	if r220_ibl.should_wait(self):return
	if r220_ibl.try_queue(self,r174_quality_backing):
		if late_base_reassessment:r202_late_reassessment_used=true
		r174_quality_reason="r220_ibl_deferred"
		call_deferred("_r220_commit_ibl",r174_quality_model,r174_quality_backing)
		return
	if _r210_try_request(r174_quality_backing,late_base_reassessment):return
	# Choose the smallest strictly larger real scale that fits the existing
	# exact budget. Never spend a stage on a same-size or unsupported target.
	var next_cap:=0.0
	var live_scale:float=get_viewport().scaling_3d_scale
	for step:float in R202_QUALITY_STEPS:
		if step<=r174_stage_cap+0.0001:continue
		var selected:float=R161NativeQuality.select(r174_quality_backing,true,step)
		if selected>live_scale+0.0001:
			next_cap=step;break
	if next_cap<=0.0:
		r174_quality_reason="target_budget_limit";return
	if late_base_reassessment:r202_late_reassessment_used=true
	r202_quality_prior_cap=r174_stage_cap
	r174_stage_cap=next_cap
	_r174_begin_stage("promotion_deferred")
	call_deferred("_r174_promote_quality",r174_quality_model,r174_quality_backing,next_cap)
func _r174_promote_quality(model_id:int,backing:Vector2i,cap:float)->void:
	if not SpacingScope.active_view(self) or sim.get_instance_id()!=model_id or r174_quality_model!=model_id or r174_quality_backing!=backing or r174_stage_cap!=cap or not r161_high_requested:return
	var b:Dictionary=R161NativeQuality.read_canvas()
	if b.get("schema","")!="vc-r161-native-canvas-budget/1" or int(b.get("activePointerCount",-1))!=0 or b.get("pendingResize",true):
		r174_stage_cap=r202_quality_prior_cap
		_r174_begin_stage("promotion_deferred_for_touch");return
	_r126_apply_default_render_quality()
	if r174_quality_model!=model_id or r174_quality_backing!=backing or r174_stage_cap!=cap:return
	# A higher stage must earn its own fresh observations before the next one.
	if get_viewport().scaling_3d_scale<=r202_quality_prior_cap+0.0001:
		r174_quality_reason="target_budget_limit";return
	_r174_begin_stage("high_target_selected" if cap>=1.4 else "intermediate_stage_selected")

var r126_quality_manual:bool=false
var r126_quality_receipt:Dictionary={}
func _r126_quality_enabled()->bool:
	return OS.has_feature("web") and R126_SSAA_ARG in OS.get_cmdline_user_args()
func _r126_actual_canvas_backing()->Vector2i:
	if not _r126_quality_enabled():return Vector2i.ZERO
	var raw:Variant=JavaScriptBridge.eval("(function(){var c=document.getElementById('canvas');return c&&c.isConnected&&Number.isInteger(c.width)&&Number.isInteger(c.height)?JSON.stringify([c.width,c.height]):'';})()",true)
	if not raw is String or str(raw).is_empty():return Vector2i.ZERO
	var pair:Variant=JSON.parse_string(str(raw))
	if not pair is Array or pair.size()!=2:return Vector2i.ZERO
	var w:float=float(pair[0]);var h:float=float(pair[1])
	if not is_finite(w) or not is_finite(h) or w!=floorf(w) or h!=floorf(h) or w<=0. or h<=0. or w>8192. or h>8192.:return Vector2i.ZERO
	return Vector2i(int(w),int(h))
func _r126_apply_default_render_quality()->void:
	if not _r126_quality_enabled() or not SpacingScope.active_view(self):return
	var backing:=_r126_actual_canvas_backing()
	if backing==Vector2i.ZERO:return
	if R161NativeQuality.enabled():
		var model_id:int=sim.get_instance_id()
		if r174_quality_model!=model_id or r174_quality_backing!=backing:
			_r174_reset_quality()
			r174_quality_model=model_id;r174_quality_backing=backing
			_r174_begin_stage("standard_opening")
		r126_quality_receipt=R161NativeQuality.apply(self,backing,r161_high_requested,r174_stage_cap)
		if r210_owned and get_viewport().msaa_3d==Viewport.MSAA_2X:
			realm_high_quality=true
			if is_instance_valid(pause_ui):
				pause_ui.show_quality(true)
				if is_instance_valid(pause_ui.quality_button):pause_ui.quality_button.text="畫質：2倍邊緣平滑（待確認）"
		return
	if r126_quality_manual:return
	var pixels:int=ceili(backing.x*R126_SSAA_SCALE)*ceili(backing.y*R126_SSAA_SCALE)
	var selected_scale:float=R126_SSAA_SCALE if pixels<=R126_SSAA_MAX_RENDER_PIXELS else 1.0
	var v:=get_viewport()
	v.scaling_3d_mode=Viewport.SCALING_3D_MODE_BILINEAR
	if not is_equal_approx(v.scaling_3d_scale,selected_scale):v.scaling_3d_scale=selected_scale
	realm_high_quality=is_equal_approx(v.scaling_3d_scale,R126_SSAA_SCALE)
	if is_instance_valid(pause_ui):pause_ui.show_quality(realm_high_quality)
	r126_quality_receipt={"schema":"vc-r126-bounded-native-ssaa/1","actual_canvas_backing":[backing.x,backing.y],"candidate_scale":R126_SSAA_SCALE,"candidate_render_pixels":pixels,"auto_budget_pixels":R126_SSAA_MAX_RENDER_PIXELS,"auto_selected_scale":selected_scale,"actual_scale_property":v.scaling_3d_scale,"actual_mode_property":int(v.scaling_3d_mode),"requested_internal_pixel_dimensions":[ceili(backing.x*selected_scale),ceili(backing.y*selected_scale)],"actual_gpu_allocation_verified":false,"actual_raster_verified":false,"native_input_projection_changed":false}
func _r126_quality_resize()->void:
	# At most one deferred native viewport size event; no per-frame JS poll.
	call_deferred("_r126_apply_default_render_quality")
func toggle_realm_render_quality():
	if R161NativeQuality.enabled() and _r126_quality_enabled():
		if not SpacingScope.active_view(self) or not match_paused or not is_instance_valid(pause_ui) or not is_instance_valid(pause_ui.quality_button) or sim.economy_profile not in ["grand_estates_realm","grand_estates_realm_charter"]:return
		if r210_owned:
			_r210_queue_retire("manual_quality_changed");return
		r161_high_requested=true if r174_quality_reason=="held_stage_deadline" else not r161_high_requested
		r126_quality_manual=true
		if not r161_high_requested and r220_ibl.sky!=null:r220_ibl.retire("manual_quality_changed")
		# Deliberate native quality toggle always remains available. Re-request
		# high starts a fresh bounded steady-draw admission, never a forced spike.
		r174_stage_cap=1.0
		r202_quality_prior_cap=1.0;r202_late_reassessment_used=false
		r202_late_steady_frames=0;r202_late_steady_start_ms=0;r202_late_last_frame_ms=0
		_r174_begin_stage("manual_high_requested" if r161_high_requested else "manual_standard_requested")
		_r126_apply_default_render_quality()
		return
	var before:float=get_viewport().scaling_3d_scale
	super.toggle_realm_render_quality()
	if _r126_quality_enabled() and not is_equal_approx(before,get_viewport().scaling_3d_scale):
		r126_quality_manual=true
		r126_quality_receipt["actual_manual_override"]=true
func _r126_current_quality_receipt()->Dictionary:
	var row:Dictionary=r126_quality_receipt.duplicate(true)
	row["explicit_private_mode"]=_r126_quality_enabled()
	row["actual_manual_override"]=r126_quality_manual
	row["actual_scale_property"]=get_viewport().scaling_3d_scale
	row["actual_msaa_property"]=int(get_viewport().msaa_3d)
	row["actual_logical_viewport"]=[get_viewport().get_visible_rect().size.x,get_viewport().get_visible_rect().size.y]
	row["actual_gpu_allocation_verified"]=false
	if R161NativeQuality.enabled():
		row["r174_progressive_startup"]={"schema":"vc-r174-native-staged-quality/1","actual_current_model_id":str(r174_quality_model),"actual_stage_cap":r174_stage_cap,"actual_observed_native_post_draw_count":r174_total_frames,"actual_steady_post_draw_count":r174_steady_frames,"actual_stage_elapsed_ms":maxi(0,Time.get_ticks_msec()-r174_stage_started_ms) if r174_stage_started_ms>0 else 0,"actual_stage_reason":r174_quality_reason,"actual_gpu_completion_verified":false,"physical_phone_verified":false}
	if R161NativeQuality.enabled():
		row["r202_incremental_clarity"]={"schema":"vc-r202-native-small-step-clarity/1","actual_stage_steps":R202_QUALITY_STEPS.duplicate(),"actual_previous_stage_cap":r202_quality_prior_cap,"actual_late_reassessment_used":r202_late_reassessment_used,"actual_late_steady_post_draw_count":r202_late_steady_frames,"actual_late_steady_window_ms":maxi(0,r202_late_last_frame_ms-r202_late_steady_start_ms) if r202_late_steady_start_ms>0 else 0,"actual_original_stability_gate_preserved":true,"actual_render_target_setting":get_viewport().scaling_3d_scale,"actual_gpu_completion_verified":false,"physical_phone_verified":false}
	if _r210_requested():
		row["r210_native_msaa"]={"schema":"vc-r210-exclusive-bounded-native-msaa2/1","actual_explicit_private_request":true,"actual_request_attempted":r210_attempted,"actual_native_property_owned":r210_owned and get_viewport().msaa_3d==Viewport.MSAA_2X,"actual_native_property":int(get_viewport().msaa_3d),"actual_native_scale":get_viewport().scaling_3d_scale,"actual_capability_query":r210_capability.duplicate(true),"max_coverage_slots":R210_MAX_COVERAGE_SLOTS,"max_attachment_payload_bytes":R210_MAX_MSAA_TARGET_BYTES,"actual_requested_coverage_slots":r174_quality_backing.x*r174_quality_backing.y*2 if r210_owned else 0,"actual_requested_color_depth_attachment_payload_bytes":r174_quality_backing.x*r174_quality_backing.y*16 if r210_owned else 0,"actual_reason":r210_reason,"actual_gpu_attachment_samples_verified":false,"actual_gpu_completion_verified":false,"actual_phone_verified":false}
	return row
# R130 private native light rig. Change only the existing physical
# directional sun/environment after exact fresh native battle mount.
# No light, caster, contact geometry, postprocess or terrain shader added.
# R220 genuine native static hemispherical radiance. Default off.
const R220SkyIBL=preload("res://frontier_r220_native_sky_ibl.gd")
var r220_ibl=R220SkyIBL.new()
# R252 optional bounded genuine first loading frame. No additional 3D world,
# renderer, gameplay model or synthetic GPU work. Original title stays 2D.
const R252_LOAD_LIMIT_MS:=1500
# R255 separate deliberate private quality/loading tradeoff, grounded in the
# actual R254 one-time 6136ms CPU-observed loading draw; no active retry.
const R255_EXTENDED_LOAD_ARG="--r255-native-sky-extended-loading-private"
const R255_EXTENDED_LOAD_LIMIT_MS:=8000
var r252_load_limit_ms:int=R252_LOAD_LIMIT_MS
var r252_loading:=false
var r252_load_model:int=0
var r252_load_world:int=0
var r252_load_started:int=0
var r252_load_backing:=Vector2i.ZERO
var r252_load_layer:CanvasLayer
var r252_load_receipt:Dictionary={}
# R261 compact current IBL receipt: not the heavy full-art timer. It is
# sampled exactly once beside the real existing native host packet on its
# own root pulse. No new Timer, renderer, data refresh, commands or frame.
func r261_native_ibl_pulse_receipt(bridge,packet:Dictionary)->Dictionary:
	if not _r255_extended_loading_requested() or not SpacingScope.active_view(self) or not is_instance_valid(bridge) or not is_same(bridge,spacing_render_bridge) or not bridge.passive_native_readback or not bridge._clock_live():return {}
	if not packet.get("active",false) or packet.get("schema","")!="vc-r83-four-watchdog-pulse-transition/1" or not packet.get("input_allowed",false) or packet.get("paused",true) or transition_pending or title_active or not is_processing() or r252_loading:return {}
	var model_id:int=sim.get_instance_id()
	var lease:Dictionary=packet.get("presentation_lease",{})
	var transition:Dictionary=packet.get("startup_transition",{})
	var offer:Dictionary=lease.get("offer",{})
	var sid:int=int(packet.get("session",0))
	var sequence:int=int(packet.get("sequence",0))
	var tick:int=int(packet.get("tick",-1))
	if sid<=0 or sequence<=0 or tick<0 or tick!=sim.ticks or bridge.last_model_id!=model_id or int(bridge.epoch)!=sid or lease.get("state","")!="native" or lease.get("actual_viewport_disable_3d",true) or transition.get("state","")!="native" or transition.get("native_changed_process",true) or str(offer.get("model_instance",""))!=str(model_id) or int(offer.get("session",0))!=sid or int(offer.get("sequence",0))!=sequence or int(offer.get("tick",-1))!=tick:return {}
	var viewport:Viewport=get_viewport()
	if viewport.disable_3d or viewport.gui_disable_input:return {}
	# Live property reads only. The loading receipt is historical once-off
	# evidence, clearly separate from current actual environment binding.
	var sky_now:Dictionary=r220_ibl.receipt(self)
	return {"schema":"vc-r261-native-current-ibl-pulse/1","active":true,"actual_session":sid,"actual_sequence":sequence,"actual_tick":tick,"actual_model_instance":str(model_id),"actual_native_pulse":bridge.transition_clock_pulses,"actual_native_pulse_ms":bridge.transition_last_pulse_ms,"actual_native_packet_offer_bound":true,"actual_current_scene_scope":true,"actual_process_running":is_processing(),"actual_input_released":not viewport.gui_disable_input,"actual_native_msaa_property":int(viewport.msaa_3d),"actual_native_render_scale":viewport.scaling_3d_scale,"actual_camera_instance":str(camera.get_instance_id()),"actual_live_ibl":sky_now,"actual_loading_receipt_historical":r252_load_receipt.duplicate(true),"actual_observation_only":true,"actual_no_full_art_claim":true,"actual_gpu_sample_verified":false,"actual_raster_verified":false,"actual_phone_verified":false}

func _r255_extended_loading_requested()->bool:
	return R220SkyIBL.loading_requested() and R255_EXTENDED_LOAD_ARG in OS.get_cmdline_user_args()
func _r252_prepare_fresh_loading()->bool:
	if not R220SkyIBL.loading_requested():return false
	var extended:bool=_r255_extended_loading_requested()
	# Freeze budget once for this actual model; ordinary R252 retains 1500ms.
	r252_load_limit_ms=R255_EXTENDED_LOAD_LIMIT_MS if extended else R252_LOAD_LIMIT_MS
	var before_request_ms:int=Time.get_ticks_msec()
	var backing:Vector2i=_r126_actual_canvas_backing()
	var b:Dictionary=R161NativeQuality.read_canvas()
	var ok:bool=_r126_quality_enabled() and R161NativeQuality.enabled() and r161_high_requested and bool(r126_quality_receipt.get("actual_canvas_budget_admitted",false)) and b.get("schema","")=="vc-r161-native-canvas-budget/1" and int(b.get("activePointerCount",-1))==0 and not b.get("pendingResize",true) and r174_quality_model==sim.get_instance_id() and r174_quality_backing==backing and is_equal_approx(r174_stage_cap,1.)
	# Source bridge stays native-only: current transition flag will fence all
	# existing native scope/JS input while actual fresh draw is awaited.
	if is_instance_valid(spacing_render_bridge) and (spacing_render_bridge.transition_state!="native" or spacing_render_bridge.transition_changed_process):ok=false
	r252_load_receipt={"schema":"vc-r252-native-fresh-loading-ibl/1","actual_requested":true,"actual_loading_mount_attempted":true,"actual_process_off_before_mount":not is_processing(),"actual_tick_before_mount":sim.ticks,"actual_backing":[backing.x,backing.y],"actual_same_native_environment_requested":false,"actual_native_postdraw_seen":false,"actual_gpu_completion_verified":false,"actual_raster_verified":false,"actual_phone_verified":false,"actual_original_active_battle_stability_unchanged":true,"actual_no_new_3d_viewport":true,"actual_loading_soft_limit_ms":r252_load_limit_ms,"actual_extended_loading_explicit":extended,"actual_extended_timer_includes_native_mount_request":extended,"actual_hard_deadline_guaranteed":false}
	if not r220_ibl.try_loading(self,backing,ok):
		r252_load_receipt["actual_reason"]=r220_ibl.reason;return false
	r252_load_model=sim.get_instance_id();r252_load_world=world.get_instance_id();r252_load_backing=backing;r252_load_started=before_request_ms if extended else Time.get_ticks_msec();r252_loading=true
	r252_load_receipt["actual_same_native_environment_requested"]=true
	r252_load_receipt["actual_model_instance"]=str(r252_load_model)
	# Keep the already disabled original simulator off for exactly this
	# bounded first genuine render. No active game/clicks until completion.
	transition_pending=true
	get_viewport().gui_disable_input=true
	r252_load_layer=CanvasLayer.new();r252_load_layer.name="R252NativeLightLoading";r252_load_layer.layer=127;add_child(r252_load_layer)
	var panel:=ColorRect.new();panel.color=Color(0.035,0.06,0.05,.72);panel.mouse_filter=Control.MOUSE_FILTER_STOP;r252_load_layer.add_child(panel);panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var text:=Label.new();text.text="正在準備高清戰場光影…" if extended else "正在載入戰場光影…";text.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;text.vertical_alignment=VERTICAL_ALIGNMENT_CENTER;text.add_theme_font_size_override("font_size",24);text.mouse_filter=Control.MOUSE_FILTER_IGNORE;panel.add_child(text);text.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	RenderingServer.frame_post_draw.connect(_r252_first_actual_draw,CONNECT_ONE_SHOT)
	# The extended budget includes the real native environment request, not
	# just the first draw. Main/render thread stalls cannot be preempted by
	# a scene timer; actual elapsed is still checked before retention.
	var remaining_ms:int=maxi(1,r252_load_limit_ms-(Time.get_ticks_msec()-r252_load_started)) if extended else r252_load_limit_ms
	get_tree().create_timer(float(remaining_ms)/1000.,true,false,true).timeout.connect(_r252_loading_deadline.bind(r252_load_model,r252_load_world),CONNECT_ONE_SHOT)
	return true
func _r252_first_actual_draw()->void:
	if r252_loading:call_deferred("_r252_finish_loading",r252_load_model,r252_load_world,true)
func _r252_loading_deadline(model_id:int,world_id:int)->void:
	if r252_loading and r252_load_model==model_id and r252_load_world==world_id:_r252_finish_loading(model_id,world_id,false)
func _r252_clear_loading()->void:
	if RenderingServer.frame_post_draw.is_connected(_r252_first_actual_draw):RenderingServer.frame_post_draw.disconnect(_r252_first_actual_draw)
	if is_instance_valid(r252_load_layer):
		if r252_load_layer.get_parent()==self:remove_child(r252_load_layer)
		r252_load_layer.queue_free()
	r252_load_layer=null
	if r252_loading:
		get_viewport().gui_disable_input=false
		transition_pending=false
	r252_loading=false;r252_load_model=0;r252_load_world=0;r252_load_backing=Vector2i.ZERO
func _r252_finish_loading(model_id:int,world_id:int,actual_postdraw:bool)->void:
	if not r252_loading or model_id!=r252_load_model or world_id!=r252_load_world:return
	var elapsed:int=Time.get_ticks_msec()-r252_load_started
	var limit_ms:int=r252_load_limit_ms
	var backing:Vector2i=r252_load_backing
	var same_scene_model:bool=not title_active and lab_ready and sim!=null and sim.get_instance_id()==model_id and is_instance_valid(world) and world.get_instance_id()==world_id
	var exact:bool=same_scene_model and not is_processing() and not match_paused and sim.ticks==0
	var b:Dictionary=R161NativeQuality.read_canvas()
	var canvas_ok:bool=b.get("schema","")=="vc-r161-native-canvas-budget/1" and int(b.get("activePointerCount",-1))==0 and not b.get("pendingResize",true) and _r126_actual_canvas_backing()==backing
	_r252_clear_loading()
	var current:bool=exact and SpacingScope.active_view(self)
	var bound:bool=current and bool(r220_ibl.receipt(self).get("actual_native_environment_bound",false))
	var accepted:bool=bound and canvas_ok and actual_postdraw and elapsed>=0 and elapsed<=limit_ms
	r252_load_receipt["actual_native_postdraw_seen"]=actual_postdraw
	r252_load_receipt["actual_loading_elapsed_ms"]=elapsed
	r252_load_receipt["actual_same_current_native_tick_zero"]=current
	r252_load_receipt["actual_current_environment_kept"]=accepted
	r252_load_receipt["actual_gpu_completion_verified"]=false
	r252_load_receipt["actual_reason"]="actual_loading_postdraw_with_environment_bound_gpu_unverified" if accepted else "loading_hold_restore_original_environment_no_retry"
	if not accepted:r220_ibl.loading_hold("r252_loading_postdraw_or_current_scope_held")
	if same_scene_model:
		# Resume original process lifecycle even if a real background/pause/
		# resize changed eligibility during the hold; _process itself respects
		# its original pause/orientation controls. Never start a replacement.
		_r174_begin_stage("r252_loading_completed_standard_base" if accepted else "r252_loading_fallback_standard_base")
		set_process(true)
func _r220_commit_ibl(model_id:int,backing:Vector2i)->void:
	if not SpacingScope.active_view(self) or sim.get_instance_id()!=model_id or r174_quality_model!=model_id or r174_quality_backing!=backing or r174_quality_reason!="r220_ibl_deferred":
		r220_ibl.cancel_queue("native_model_or_backing_changed");return
	var b:Dictionary=R161NativeQuality.read_canvas()
	if not r161_high_requested or b.get("schema","")!="vc-r161-native-canvas-budget/1" or int(b.get("activePointerCount",-1))!=0 or b.get("pendingResize",true) or _r126_actual_canvas_backing()!=backing or get_viewport().msaa_3d!=Viewport.MSAA_DISABLED or not is_equal_approx(get_viewport().scaling_3d_scale,1.):
		r220_ibl.cancel_queue("deferred_native_input_or_quality_held")
		_r174_begin_stage("r220_base_released");return
	var ok:bool=r220_ibl.commit(self)
	# This one-time native radiance request is never combined with an
	# immediate SSAA allocation. Existing ramp earns a fresh steady gate.
	_r174_begin_stage("r220_native_ibl_bound_new_quality_window" if ok else "r220_base_released")
func _r220_retire_ibl(model_id:int,reason:String)->void:
	if not SpacingScope.active_view(self) or sim.get_instance_id()!=model_id or r220_ibl.model_id!=model_id:return
	r220_ibl.retire(reason)
const R130_LIGHTING_PROFILE="vc-r130-native-directional-depth/1"
var r130_sun:DirectionalLight3D
var r130_environment:WorldEnvironment
var r130_light_prior:Dictionary={}
var r130_light_model:int=0
var r130_light_reason:="not_attempted"
func _r130_reset_lighting():
	r220_ibl.reset()
	r130_sun=null;r130_environment=null;r130_light_prior.clear();r130_light_model=0;r130_light_reason="not_attempted"
func _r130_sample_lighting(sun:DirectionalLight3D,holder:WorldEnvironment)->Dictionary:
	if not is_instance_valid(sun) or not is_instance_valid(holder) or holder.environment==null:return {}
	var env:Environment=holder.environment
	var euler:Vector3=sun.rotation_degrees
	return {"ambient_source":int(env.ambient_light_source),"ambient_color":[env.ambient_light_color.r,env.ambient_light_color.g,env.ambient_light_color.b],"ambient_energy":env.ambient_light_energy,"sun_rotation_degrees":[euler.x,euler.y,euler.z],"sun_color":[sun.light_color.r,sun.light_color.g,sun.light_color.b],"sun_energy":sun.light_energy,"actual_shadow_enabled":sun.shadow_enabled,"shadow_mode":int(sun.directional_shadow_mode),"shadow_max_distance":sun.directional_shadow_max_distance,"shadow_split_1":sun.directional_shadow_split_1,"shadow_blend_splits":sun.directional_shadow_blend_splits,"shadow_fade_start":sun.directional_shadow_fade_start,"shadow_bias":sun.shadow_bias,"shadow_normal_bias":sun.shadow_normal_bias,"shadow_blur":sun.shadow_blur,"shadow_opacity":sun.shadow_opacity,"light_cull_mask":sun.light_cull_mask}
func _r130_apply_lighting()->void:
	if not SpacingScope.active_view(self) or staff_overview or not is_instance_valid(world) or not is_instance_valid(camera):r130_light_reason="scope_held";return
	var lights:Array[DirectionalLight3D]=[]
	var envs:Array[WorldEnvironment]=[]
	for child:Node in world.get_children():
		if child is DirectionalLight3D:lights.append(child as DirectionalLight3D)
		elif child is WorldEnvironment:envs.append(child as WorldEnvironment)
	if lights.size()!=1 or envs.size()!=1:r130_light_reason="actual_single_original_light_environment_unavailable";return
	var sun:DirectionalLight3D=lights[0]
	var holder:WorldEnvironment=envs[0]
	var env:Environment=holder.environment
	if env==null or env.ambient_light_source!=Environment.AMBIENT_SOURCE_COLOR or not env.ambient_light_color.is_equal_approx(Color("#bcb8a6")) or not is_equal_approx(env.ambient_light_energy,.64) or not sun.rotation_degrees.is_equal_approx(Vector3(-55.,-33.,0.)) or not sun.light_color.is_equal_approx(Color.WHITE) or not is_equal_approx(sun.light_energy,1.03) or not sun.shadow_enabled or sun.directional_shadow_mode!=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS or not is_equal_approx(sun.directional_shadow_max_distance,100.):
		r130_light_reason="exact_original_native_light_held";return
	# Camera looking 45 degrees down; near opening ground depth 43–62 m.
	# The old sun projects behind the castle. Same single real light now
	# comes across the visible scene for legible lateral cast shadows.
	r130_light_prior=_r130_sample_lighting(sun,holder)
	var old_mask:int=sun.light_cull_mask
	env.ambient_light_color=Color("#b8c1c6")
	env.ambient_light_energy=.49
	sun.rotation_degrees=Vector3(-47.,40.,0.)
	sun.light_color=Color("#ffe5c9")
	sun.light_energy=1.15
	# Two real shadow cascades instead of the prior four. Keep the original
	# 100m range/fade/blend/cull mask so far-zoom range doesn't regress.
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_split_1=.36
	# Modest bias reduction for contact. Never increase a pre-existing
	# lower bias, and keep the original shadow opacity and filtering.
	sun.shadow_bias=minf(sun.shadow_bias,.07)
	sun.shadow_normal_bias=minf(sun.shadow_normal_bias,1.25)
	if sun.light_cull_mask!=old_mask:r130_light_reason="actual_cull_mask_changed";return
	r130_sun=sun;r130_environment=holder;r130_light_model=sim.get_instance_id();r130_light_reason=""
func _r130_current_lighting_receipt()->Dictionary:
	var known:bool=SpacingScope.active_view(self) and sim.get_instance_id()==r130_light_model and is_instance_valid(r130_sun) and is_instance_valid(r130_environment) and r130_sun.get_parent()==world and r130_environment.get_parent()==world
	var actual:Dictionary=_r130_sample_lighting(r130_sun,r130_environment) if known else {}
	var active:bool=known and not actual.is_empty() and r130_sun.shadow_enabled and r130_sun.rotation_degrees.is_equal_approx(Vector3(-47.,40.,0.)) and r130_sun.light_color.is_equal_approx(Color("#ffe5c9")) and is_equal_approx(r130_sun.light_energy,1.15) and r130_environment.environment.ambient_light_color.is_equal_approx(Color("#b8c1c6")) and is_equal_approx(r130_environment.environment.ambient_light_energy,.49) and r130_sun.directional_shadow_mode==DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS and is_equal_approx(r130_sun.directional_shadow_split_1,.36) and is_equal_approx(r130_sun.directional_shadow_max_distance,float(r130_light_prior.get("shadow_max_distance",-1.))) and r130_sun.light_cull_mask==int(r130_light_prior.get("light_cull_mask",-1))
	var screen_shadow:Array=[]
	if active and is_instance_valid(camera):
		var ray:Vector3=-r130_sun.global_transform.basis.z.normalized()
		if ray.y<-.001:
			var offset:=ray/(-ray.y);offset.y=0.
			var center:Vector3=focus
			var shadow_delta:Vector2=camera.unproject_position(center+offset)-camera.unproject_position(center)
			screen_shadow=[shadow_delta.x,shadow_delta.y]
	return {"schema":R130_LIGHTING_PROFILE,"actual_current_light_properties_bound":active,"actual_live_light":actual,"actual_prior_light":r130_light_prior.duplicate(true),"actual_model_instance":str(r130_light_model) if known else null,"actual_ground_shadow_projection_per_world_height_logical_px":screen_shadow,"actual_projection_only_not_raster":true,"reason":r130_light_reason,"added_light_count":0,"changed_native_visibility_or_caster_set":false,"actual_raster_verified":false,"physical_phone_verified":false}

const R89Court=preload("res://frontier_r89_native_courtyard.gd")
var r89_courtyard=R89Court.new()
const R106Cobble=preload("res://frontier_r106_native_cobblestone.gd")
var r106_cobblestone=R106Cobble.new()
const R114AuthoredMarket=preload("res://frontier_r114_authored_market.gd")
var r114_authored_market=R114AuthoredMarket.new()
const R116MarketHD=preload("res://frontier_r116_market_hd.gd")
var r116_market_hd=R116MarketHD.new()
const R122Ore=preload("res://frontier_r122_native_ore_detail.gd")
var r122_ore=R122Ore.new()
const R171Berry=preload("res://frontier_r171_native_satellite_berry.gd")
var r171_berry=R171Berry.new()
const R178Meadow=preload("res://frontier_r178_native_meadow_understory.gd")
var r178_meadow=R178Meadow.new()
const R134Ridges=preload("res://frontier_r134_existing_r50_ridges.gd")
var r134_ridges=R134Ridges.new()
const R147PaidWork=preload("res://frontier_r147_native_paid_work_cues.gd")
var r147_paid_work=R147PaidWork.new()
const R168Parallel=preload("res://frontier_r168_native_parallel_production.gd")
var r168_parallel=R168Parallel.new()
const R173DirectRally=preload("res://frontier_r173_native_direct_rally.gd")
var r173_direct_rally=R173DirectRally.new()
const R121PaidForge=preload("res://frontier_r121_paid_forge_art.gd")
var r121_paid_forge=R121PaidForge.new()
const R115MarketWitness=preload("res://frontier_r115_paid_market_witness.gd")
var r115_paid_market_witness=R115MarketWitness.new()
const R90CompactAim=preload("res://frontier_r90_native_compact_aim.gd")
var r90_compact_aim=R90CompactAim.new()
var title_new:Button
var session_seed:=1
var spacing_render_bridge
var web_readback_timer:Timer
var last_start:Dictionary={}
var save_busy:bool=false
var pocket_busy:bool:
	get:return false

func _ready():
	realm_save_flow=SpacingSlotFence.new()
	super._ready()
	r123_command_trace=R123CommandTrace.new()
	r123_command_trace.mount(self)
	# No old JS API, no private storage access. Host mount has exact explicit
	# profile AND geometry gates; absent host leaves native canvas visible.
	if _r126_quality_enabled():get_viewport().size_changed.connect(_r126_quality_resize)
	if R161NativeQuality.enabled() and _r126_quality_enabled():RenderingServer.frame_post_draw.connect(_r174_quality_post_draw)
	if OS.has_feature("web"):
		web_readback_timer=Timer.new()
		web_readback_timer.process_mode=Node.PROCESS_MODE_ALWAYS
		web_readback_timer.wait_time=.5
		web_readback_timer.timeout.connect(_publish_web_readback)
		add_child(web_readback_timer)
		web_readback_timer.start()

func _lab_scope()->bool:
	return lab_ready and lab_wide and lab_count==4 and SpacingScope.model(sim) and realm_difficulty=="normal"

func exact_open_pad_fallback_active()->bool:return _lab_scope() and not staff_overview
func preview_worker_tap_scope()->bool:return exact_open_pad_fallback_active()
# Exact actual native 4P lane only. Other modes, Three ownership, mouse,
# context commands and multi-finger/box gesture paths retain their rules.
func r98_native_first_touch_strict_actor()->bool:
	return r90_compact_aim.native_surface(self) and preview_first_worker_tap_active()

# R245: avoid dispatching a second generic picker after a slow native
# touch when exact current strict release independently resolves the same
# originally captured actor. No longer moving-intent window, new halo,
# actor command, model update, or authority changes.
var r245_direct_pick_resolution:Dictionary={}
func preview_worker_tap_release(index:int,screen:Vector2)->bool:
	r245_direct_pick_resolution.clear()
	if not r90_compact_aim.native_surface(self) or preview_worker_tap.is_empty():return super.preview_worker_tap_release(index,screen)
	var intent:Dictionary=preview_worker_tap
	if not preview_first_worker_tap_active() or index!=intent.index or sim.get_instance_id()!=intent.match:return super.preview_worker_tap_release(index,screen)
	if camera.global_transform!=intent.camera or camera.size!=intent.zoom or get_viewport().get_visible_rect()!=intent.viewport or get_viewport().get_stretch_transform()!=intent.stretch:return super.preview_worker_tap_release(index,screen)
	if not preview_worker_tap_clear_ground(screen):return super.preview_worker_tap_release(index,screen)
	var id:int=intent.worker
	var worker:Dictionary=sim._actor(seat,id,true)
	if worker.is_empty() or not units.has(id) or not is_instance_valid(units[id]) or not units[id].visible or not visible_now(worker.pos) or not sim._visible(seat,worker.pos):return super.preview_worker_tap_release(index,screen)
	var model:Node3D=units[id]
	if camera.is_position_behind(model.position+Vector3.UP*.52):return super.preview_worker_tap_release(index,screen)
	var native_ms:int=Time.get_ticks_msec()-int(intent.ms)
	var native_ticks:int=sim.ticks-int(intent.tick)
	var moved:float=model.position.distance_to(intent.root)
	var expired:bool=native_ms>PREVIEW_WORKER_TAP_MAX_MS or native_ticks>PREVIEW_WORKER_TAP_MAX_TICKS or moved>PREVIEW_WORKER_TAP_MAX_WORLD
	if not expired:return super.preview_worker_tap_release(index,screen)
	# These extra current checks are restrictive. They only permit the
	# same original strict direct target, NOT an expired captured intent.
	if preview_worker_tap_direct_id(screen)!=id or not spacing_render_bridge._world_point(self,screen):return super.preview_worker_tap_release(index,screen)
	preview_worker_tap.clear()
	depot_abandon_confirm=false
	clear_resource_inspection()
	if placement_ui_active():placement_ui_feedback.clear()
	selected_facility=-1
	selected=id
	selected_group.clear()
	status="已選取 %s #%d" % [unit_name(worker.kind),id]
	compact_grid_after_selection()
	r245_direct_pick_resolution={"schema":"vc-r245-exact-current-release-pick/1","actual_current_same_direct_actor":id,"actual_model_instance":str(sim.get_instance_id()),"actual_native_session":int(spacing_render_bridge.epoch),"actual_native_tick":sim.ticks,"actual_native_elapsed_ms":native_ms,"actual_native_elapsed_ticks":native_ticks,"actual_native_displacement":moved,"expired_capture_not_used_as_authority":true,"current_camera_and_gui_query_verified":true,"moving_intent_limits_unchanged":true,"actual_native_selection_only":true}
	return true

func r148_continue_enabled()->bool:
	# Exact default native four-player records are locally verified before mount.
	# All other routes, including Web, retain the existing private argument gate.
	var args:=OS.get_cmdline_user_args()
	return SpacingScope.scene(self) and (R148_CONTINUE_ARG in args or (not OS.has_feature("web") and args.is_empty()))

func _r148_current_title(source)->bool:
	return r148_continue_enabled() and title_active and not transition_pending and not lab_new_pending and not save_busy and not staff_overview and not _pocket_restoring and is_instance_valid(source) and source.get_script()==R118RecordsTitle and source.owner_view==self and is_instance_valid(r118_title_records) and r118_title_records.get_parent()==source and is_instance_valid(lab_menu) and lab_menu.is_ancestor_of(source)

func request_lab_new(count:int,wide:bool):
	if r148_continue_busy:return
	var show_extended_hint:bool=_r255_extended_loading_requested() and count==4 and wide and title_active and not lab_new_pending and not transition_pending and is_instance_valid(lab_status)
	super.request_lab_new(count,wide)
	# Existing native title callback already holds through the next process
	# frame, so give genuine loading status before the expensive build. No
	# promise that the browser compositor has painted this particular label.
	if show_extended_hint and lab_new_pending and is_instance_valid(lab_status):
		lab_status.text="正在準備高清光影 · 首次載入需數秒"

func r148_request_continue(source,id:String,sha:String,tick:int,modal_id:int,button_id:int)->bool:
	if r148_continue_busy or not _r148_current_title(source) or not source.r148_selection_matches(id,sha,tick,modal_id,button_id,false):return false
	r148_continue_busy=true
	r148_last_restore.clear()
	source.r148_set_loading()
	_r148_finish_continue.call_deferred(source,id,sha,tick,modal_id,button_id)
	return true

func _r148_finish_continue(source,id:String,sha:String,tick:int,modal_id:int,button_id:int):
	# Like native New, retain the real title through mouse-emulated release.
	await get_tree().process_frame
	if not r148_continue_busy or not _r148_current_title(source) or not source.r148_selection_matches(id,sha,tick,modal_id,button_id,true):
		r148_continue_busy=false
		if _r148_current_title(source):source.r148_restore_rejected()
		return
	var origin_instance:int=source.get_instance_id()
	# Existing exact R118 helper re-reads selected ID and digest before any
	# native model/view replacement; old namespace is never accessed.
	var restored:Dictionary=R148Restore.new().mount_verified(self,id,sha)
	var accepted:bool=restored.get("ok",false)
	var canonical_equal:=false
	if accepted:
		set_process(false)
		# Use saved camera, never the fresh opening camera preset.
		_r130_apply_lighting()
		_r126_apply_default_render_quality()
		if is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="已恢復戰局｜撳繼續由存檔時間開始"
		var canonical:Dictionary=R148ViewCodec.new().capture(self)
		canonical_equal=canonical.get("ok",false) and canonical.get("tick",-1)==tick and canonical.get("text") is String and canonical.text.sha256_text()==sha
		accepted=canonical_equal and SpacingScope.active_view(self) and match_paused and restored.get("tick",-1)==tick and restored.get("actual_model_id",0)==sim.get_instance_id() and r70_battle_hud!=null and r70_battle_hud.active(self) and is_instance_valid(pause_ui.resume_button) and not is_instance_valid(pause_ui.save_button)
		if not accepted:restored={"ok":false,"error":"continue_current_native_digest_or_hud"}
	# Only harmless receipt metadata leaves native; full ID/digest never.
	r148_continue_busy=false
	if not accepted:
		if not title_active:_show_lab_menu()
		if _r148_current_title(source) and source.get_instance_id()==origin_instance:source.r148_restore_rejected()
		elif is_instance_valid(lab_status):lab_status.text="未能恢復戰局｜未修改存檔"
		r148_last_restore={"schema":"vc-r148-native-verified-continue/1","actual_attempted":true,"actual_restore_pass":false,"visible_prefix":id.substr(0,12),"actual_expected_tick":tick,"canonical_digest_match":false,"actual_storage_write":false,"error":restored.get("error","continue_held")}
		return
	r148_last_restore={"schema":"vc-r148-native-verified-continue/1","actual_attempted":true,"actual_restore_pass":true,"visible_prefix":id.substr(0,12),"actual_expected_tick":tick,"actual_restored_tick":sim.ticks,"actual_restored_model_instance":str(sim.get_instance_id()),"actual_restored_paused_at_mount":match_paused,"canonical_digest_match":canonical_equal,"actual_saved_camera_focus_zoom_clock_fog_model_ai_exact":canonical_equal,"actual_current_native_hud_mounted":true,"actual_storage_write":false,"actual_automatic_resume":false,"actual_raster_verified":false,"physical_phone_verified":false}
	# Actual restored game stays paused. Existing visible Resume button alone
	# advances it; presentation refresh is the same original native process.
	set_process(true)

func _show_lab_menu():
	_native_foundation_touch_hide()
	_r252_clear_loading()
	r252_load_receipt.clear()
	r148_continue_busy=false;r148_last_restore.clear()
	_r130_reset_lighting()
	# Reset only the explicit automatic quality candidate on the fresh title.
	if _r126_quality_enabled():
		r126_quality_manual=false;r161_high_requested=true;r126_quality_receipt.clear();realm_high_quality=false
		_r174_reset_quality()
		get_viewport().scaling_3d_scale=1.0
	r118_last_manual.clear()
	r90_compact_aim.reset()
	r245_direct_pick_resolution.clear()
	r86_tactical_camera_receipt.clear()
	if spacing_render_bridge!=null:spacing_render_bridge._restore("native_title_requested")
	_r53_release_landscape()
	set_process(false)
	lab_ready=false;title_active=true;lab_count=0;lab_wide=false;lab_new_pending=false;transition_pending=false
	if sim!=null and sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
	if is_instance_valid(world):
		remove_child(world);world.queue_free()
	for level in get_children():
		if level is CanvasLayer:
			remove_child(level);level.queue_free()
	world=null;pause_ui=null;debrief=null;bots=null;title_screen=null
	lab_menu=CanvasLayer.new();lab_menu.name="SpacingPrivateTitle";add_child(lab_menu)
	# One actual native title only: licensed castle presentation, real New.
	var title_art=R118RecordsTitle.new()
	var controls:Dictionary=title_art.mount(lab_menu,self,locale)
	title_new=controls.new_button
	r118_title_records=title_art.records_button
	lab_status=controls.status
	title_new.pressed.connect(title_art.r158_start_selected)

func start_lab(count:int,wide:bool)->bool:
	if count!=4 or not wide or not title_active or transition_pending or r148_continue_busy:return false
	r118_last_manual.clear();r148_last_restore.clear()
	_vc_startup_memory_probe("model_before")
	var r:=SpacingEntry.start(SpacingScope.PRESET,count,session_seed)
	_vc_startup_memory_probe("model_after")
	last_start={"entry":r.get("ok",false),"error":r.get("error",""),"controller":SpacingScope.controller(r.get("model"),r.get("bot")),"precinct":Precinct.ready(),"grand_controls":GrandControls.assets_ready(),"storehouse":StorehouseArt.prepare()}
	if not last_start.entry or not last_start.controller or not last_start.precinct or not last_start.grand_controls or not last_start.storehouse:
		if is_instance_valid(lab_status):lab_status.text="四人地圖未能建立｜未修改存檔"
		return false
	set_process(false)
	if sim!=null and sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
	sim=r.model;session_seed=r.seed;lab_count=4;lab_wide=true;lab_ready=true;lab_error="";realm_difficulty="normal"
	# Build real view with old controller selection and old save UI disabled.
	enable_bots=false
	var ok:=rebuild_map_view("grand_estates_realm","stronghold")
	_vc_startup_memory_probe("rebuild_return")
	last_start["rebuild"]=ok
	if not ok:
		_show_lab_menu();lab_status.text="未能重建四人戰場";return false
	bots=r.bot;enable_bots=true
	last_start["pause_mount"]=_mount_spacing_pause()
	last_start["bound_controller"]=SpacingScope.controller(sim,bots)
	last_start["view_scope"]=SpacingScope.active_view(self)
	last_start["no_legacy_save_button"]=is_instance_valid(pause_ui) and not is_instance_valid(pause_ui.save_button)
	if not last_start.pause_mount or not last_start.bound_controller or not last_start.view_scope or not last_start.no_legacy_save_button:
		_show_lab_menu();lab_status.text="未能建立獨立四人控制器";return false
	if is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="手動新增存檔｜可從已核驗紀錄恢復" if r148_continue_enabled() else "手動新增存檔｜暫未開放續玩"
	# Install only after native scene + real pause controls are bound. Unknown
	# hierarchy retains the old native layout; no actual order is replaced.
	r70_battle_hud=R70BattleHUD.new()
	if not r70_battle_hud.mount(self):r70_battle_hud=null
	elif not OS.has_feature("web"):r70_battle_hud.fresh_opening(self)
	# New fresh camera composition uses current actual own model and HUD.
	r86_tactical_camera_receipt=R86TacticalCamera.apply(self,true)
	_r130_apply_lighting()
	_r126_apply_default_render_quality()
	if not _r252_prepare_fresh_loading():set_process(true)
	return true

# Preserve existing real pause-button geometry; mount actual no-save
# lifecycle with visible confirmation. No hidden or fabricated commands.
func _mount_spacing_pause()->bool:
	if not is_instance_valid(pause_ui):return false
	var old=pause_ui
	var parent:=old.get_parent() as Control
	if parent==null:return false
	var anchors:Array=[old.open_button.anchor_left,old.open_button.anchor_top,old.open_button.anchor_right,old.open_button.anchor_bottom]
	var offsets:Array=[old.open_button.offset_left,old.open_button.offset_top,old.open_button.offset_right,old.open_button.offset_bottom]
	parent.remove_child(old);old.queue_free()
	pause_ui=R118Pause.new()
	pause_ui.mount_fresh(parent,locale,map_panel.back(false),realm_high_quality)
	pause_ui.open_button.anchor_left=anchors[0];pause_ui.open_button.anchor_top=anchors[1];pause_ui.open_button.anchor_right=anchors[2];pause_ui.open_button.anchor_bottom=anchors[3]
	pause_ui.open_button.offset_left=offsets[0];pause_ui.open_button.offset_top=offsets[1];pause_ui.open_button.offset_right=offsets[2];pause_ui.open_button.offset_bottom=offsets[3]
	pause_ui.toggle_requested.connect(toggle_match_pause)
	pause_ui.quality_requested.connect(toggle_realm_render_quality)
	pause_ui.return_requested.connect(_request_spacing_title)
	pause_ui.confirm_requested.connect(_confirm_spacing_title)
	pause_ui.manual_save_requested.connect(r118_request_manual_save)
	pause_ui.set_paused(match_paused,false)
	if match_paused and r148_continue_enabled() and is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="手動新增存檔｜可從已核驗紀錄恢復"
	return not is_instance_valid(pause_ui.save_button) and is_instance_valid(pause_ui.find_child("ReturnPocketTitle",true,false))

func _request_spacing_title():
	if SpacingScope.active_view(self) and match_paused and not save_busy and pause_ui is SpacingPause:
		pause_ui.ask("title","返回主選單？未儲存進度不保留；可從已核驗本機存檔恢復。" if r148_continue_enabled() else "返回主選單？未儲存進度不保留；已新增嘅本機存檔會保留，暫未開放續玩。")
func _confirm_spacing_title(action:String):
	if action=="title" and SpacingScope.active_view(self) and match_paused and not save_busy and pause_ui is SpacingPause:
		_finish_spacing_title.call_deferred(sim.get_instance_id())
func r118_request_manual_save():
	if save_busy or not SpacingScope.active_view(self) or not match_paused or not pause_ui is R118Pause:return
	save_busy=true
	pause_ui.set_manual_busy(true)
	r118_finish_manual_save.call_deferred(sim.get_instance_id(),sim.ticks)

func r118_finish_manual_save(model_id:int,tick:int):
	if not save_busy:return
	var result:Dictionary={"ok":false,"error":"save_changed_boundary"}
	if SpacingScope.active_view(self) and match_paused and sim.get_instance_id()==model_id and sim.ticks==tick and pause_ui is R118Pause:
		result=R118Slot.new().save_explicit(self)
	save_busy=false
	r118_last_manual=result
	if is_instance_valid(pause_ui) and pause_ui is R118Pause:
		pause_ui.set_manual_busy(false)
		pause_ui.report_saved(result)
		if result.get("ok",false) and r148_continue_enabled() and is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="已新增本機存檔｜可從已核驗紀錄恢復"

func toggle_match_pause():
	if save_busy or r148_continue_busy:return
	super.toggle_match_pause()

func _finish_spacing_title(model_id:int):
	if SpacingScope.active_view(self) and match_paused and sim.get_instance_id()==model_id:
		_show_lab_menu()

# Existing current native HUD texture identity only; no drawing, texture
# loading, model/authority/input changes or GPU raster quality claim.
func r97_art_control_clip(c:Control)->Rect2:
	if not is_instance_valid(c) or not c.is_inside_tree() or not c.is_visible_in_tree() or c.self_modulate.a<=.01:return Rect2()
	var clip:Rect2=get_viewport().get_visible_rect().intersection(c.get_global_rect())
	var node:Node=c
	while is_instance_valid(node):
		var ci:=node as CanvasItem
		if ci!=null and ci.modulate.a<=.01:return Rect2()
		var parent_control:=node as Control
		if node!=c and parent_control!=null and parent_control.clip_contents:
			clip=clip.intersection(parent_control.get_global_rect())
		if not clip.has_area():return Rect2()
		node=node.get_parent()
	return clip

func r97_art_rect(r:Rect2)->Array:
	return [r.position.x,r.position.y,r.size.x,r.size.y]

func r97_art_texture(tex:Texture2D,source_region:Rect2=Rect2())->Dictionary:
	if tex==null:return {}
	var source:Texture2D=tex
	var region:Rect2=source_region
	if tex is AtlasTexture:
		var atlas:=tex as AtlasTexture
		source=atlas.atlas
		if not region.has_area():region=atlas.region
	if source==null or source.get_width()<=0 or source.get_height()<=0:return {}
	return {"texture_path":tex.resource_path,"texture_instance":str(tex.get_instance_id()),"source_texture_path":source.resource_path,"source_texture_instance":str(source.get_instance_id()),"actual_source_pixels":[source.get_width(),source.get_height()],"actual_effective_texture_pixels":[tex.get_width(),tex.get_height()],"actual_source_region":r97_art_rect(region) if region.has_area() else [],"actual_source_region_pixels":[region.size.x,region.size.y] if region.has_area() else []}

func r97_visible_native_portrait_receipt()->Dictionary:
	var result:Dictionary={"schema":"vc-r97-native-current-portrait-readback/1","active":false,"selected_card":{},"actual_visible_command_art":[],"actual_raster_verified":false,"physical_phone_verified":false}
	if not SpacingScope.active_view(self) or not R66CommandArtHUD.scope(self):return result
	result.active=true
	# The actual selected-card icon is the existing RolePortrait TextureRect,
	# never a load of what ought to be present. Verify current own context.
	var icon:=realm_card_icon
	var card_clip:=r97_art_control_clip(icon)
	if is_instance_valid(realm_card) and realm_card.is_visible_in_tree() and card_clip.has_area() and icon.texture!=null and resource_inspection_info.is_empty():
		var role:=""
		var current_ids:Array[int]=[]
		var card_site:=-1
		if selected_facility>=0 and selected_facility<sim.sites.size():
			var site:Dictionary=sim.sites[selected_facility]
			if site.owner==seat and site.hp>0. and visible_now(site.pos) and sim._visible(seat,site.pos):
				role="house" if site.kind=="housing" else String(site.kind)
				card_site=selected_facility
		else:
			for id:int in picked_units():
				var actor:Dictionary=sim._actor(seat,id,true)
				if actor.is_empty() or not units.has(id) or not is_instance_valid(units[id]) or not units[id].visible or not visible_now(actor.pos) or not sim._visible(seat,actor.pos):continue
				if current_ids.is_empty():role=String({"worker":"villager","spear":"spearman","bow":"archer","horse":"cavalry","armour":"armour","siege_crew":"siege_crew"}.get(actor.kind,""))
				current_ids.append(id)
		if not role.is_empty():
			var t:=r97_art_texture(icon.texture)
			if not t.is_empty():
				var exact_r93:bool=icon.texture.resource_path=="res://ui/portraits/r93/%s.png"%role and portrait_textures.get("r93:"+role)==icon.texture and icon.texture.get_size()==Vector2(512.,512.)
				result.selected_card={"native_role":role,"native_actor_ids":current_ids,"native_facility_id":card_site,"native_control_rect":r97_art_rect(icon.get_global_rect()),"native_visible_clip":r97_art_rect(card_clip),"native_control_instance":str(icon.get_instance_id()),"actual_source":t,"actual_r93_texture_identity":exact_r93}
	# Actual drawn art, not descriptor() (which may load other assets). A
	# visible R66 face covers the native tile; its crop draws the folio ATLAS,
	# not the nominal pic. Otherwise use the existing visible TextureRect.
	var visited:Dictionary={}
	for grid in [compact_action_grid,compact_grid_target_row]:
		if not is_instance_valid(grid) or not grid.is_visible_in_tree():continue
		for candidate in grid.get_children():
			var button:=candidate as Button
			if button==null or visited.has(button):continue
			visited[button]=true
			var button_clip:=r97_art_control_clip(button)
			if not button_clip.has_area():continue
			var actual:Dictionary={}
			var draw_kind:=""
			var art_clip:=Rect2()
			var face:=button.get_node_or_null(R66CommandArtHUD.FACE) as R66CommandArtHUD
			if face!=null and r97_art_control_clip(face).has_area() and not face.data.is_empty() and not face.data.has("badge"):
				var pic:Texture2D=face.data.get("pic")
				if pic==null:continue # visible custom glyph, no image texture
				var crop:Rect2=face.data.get("crop",Rect2())
				actual=r97_art_texture(R66CommandArtHUD.ATLAS,crop) if crop.has_area() else r97_art_texture(pic)
				draw_kind="actual_folio_atlas_region" if crop.has_area() else "actual_r66_direct_texture"
				art_clip=r97_art_control_clip(face)
			else:
				var tile:=button.get_node_or_null("ArtPortrait") as TextureRect
				var tile_clip:=r97_art_control_clip(tile)
				if not tile_clip.has_area() or tile.texture==null:continue
				actual=r97_art_texture(tile.texture)
				draw_kind="actual_native_texture_rect"
				art_clip=tile_clip
			if actual.is_empty():continue
			result.actual_visible_command_art.append({"native_button_name":String(button.name),"native_button_instance":str(button.get_instance_id()),"native_button_rect":r97_art_rect(button.get_global_rect()),"native_button_visible_clip":r97_art_rect(button_clip),"actual_art_control_clip":r97_art_rect(art_clip),"native_button_disabled":button.disabled,"actual_draw_kind":draw_kind,"actual_source":actual})
	return result

func _publish_web_readback():
	if spacing_render_bridge==null:
		var candidate=SpacingBridge.new(self)
		if candidate.mount_web():spacing_render_bridge=candidate
		else:candidate.dispose()
	var vp:=get_viewport().get_visible_rect()
	var buttons:Array=[]
	if title_active and is_instance_valid(title_new) and title_new.is_inside_tree() and title_new.is_visible_in_tree():
		var rect:=title_new.get_global_rect()
		var clip:=rect.intersection(vp)
		if clip.size.x>0. and clip.size.y>0.:
			buttons.append({"name":String(title_new.name),"enabled":not title_new.disabled,"rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"clip":[clip.position.x,clip.position.y,clip.size.x,clip.size.y]})
	var active:=SpacingScope.active_view(self)
	var result:Dictionary={"schema":"vc-r51-spacing-four-readback/1","viewport":[vp.size.x,vp.size.y],"title":title_active,"transition":transition_pending or lab_new_pending,"buttons":buttons,"active":active,"paused":match_paused if active else false,"tick":sim.ticks if active else -1,"seats":sim.players.size() if active else 0,"keep_nodes":keep_views.size() if active else 0,"fog_size":sight_now.size() if active else 0,"model_bound":active,"mount":last_start,"save_mode":"manual_create_only_candidate_continue_disabled"}
	# Independent manual save candidate receipt: no local key/payload/IDs.
	if R220SkyIBL.loading_requested():result["r252_native_ibl_loading"]=r252_load_receipt.duplicate(true)
	result["r118_manual_save"]={"busy":save_busy,"actual_last_ok":r118_last_manual.get("ok",false),"actual_last_tick":r118_last_manual.get("tick",-1),"actual_last_error":r118_last_manual.get("error",""),"continue_enabled":false}
	result["r121_save_controls"]=r121_save_observer.snapshot(self)
	if r148_continue_enabled():
		result["save_mode"]="manual_create_and_explicit_verified_continue_private"
		result["r118_manual_save"]["continue_enabled"]=true
		result["r148_continue"]={"schema":"vc-r148-native-verified-continue-readback/1","actual_enabled":true,"actual_busy":r148_continue_busy,"last_restore":r148_last_restore.duplicate(true),"actual_current_paused":match_paused if active else false,"actual_current_tick":sim.ticks if active else -1}
	if title_active and is_instance_valid(r118_title_records):
		var native_title=r118_title_records.get_parent()
		if is_instance_valid(native_title) and native_title.get_script()==R118RecordsTitle:
			result["r158_title_modes"]=native_title.r158_mode_receipt()
	# Genuine native current material and HUD geometry readback, read-only.
	if active:
		result["native_hd"]=r70_native_hd_receipt()
		result["native_architecture_hd"]=r82_native_architecture.receipt(self)
		result["native_barracks_entry_portal"]=r184_portal.receipt(self)
		result["native_lead_roof"]=r95_lead_roof.receipt(self)
		result["native_worker_detail"]=r83_worker_detail.receipt(self)
		result["r249_native_battle_cues"]=r249_battle_cues.receipt(self)
		result["native_armored_spear_private"]=r130_armored_spear.receipt(self)
		result["native_archer_wool_private"]=r159_archer_wool.receipt(self)
		result["native_authored_horse_private"]=r219_horse_detail.receipt(self)
		result["actual_native_direct_touch_trace"]=r90_compact_aim.receipt()
		result["r245_current_direct_pick_resolution"]=r245_direct_pick_resolution.duplicate(true)
		if r70_battle_hud!=null and r70_battle_hud.active(self):result["native_fixed_worker_selection"]=r70_battle_hud.worker_selection_receipt()
		result["native_hud"]=r70_native_hud_receipt()
		result["native_current_portrait_art"]=r97_visible_native_portrait_receipt()
		result["native_detailed_keep"]=r78_detailed_keep_receipt()
		result["r458_private_four_gatecourt"]=r458_gatecourt.receipt(self)
		if result["r458_private_four_gatecourt"].actual_visible_composition:
			result["retained_inactive_four_tevy_provenance"]=result["native_detailed_keep"]
			result["native_detailed_keep"]={"actual_visible_detail":false,"retained_query_and_art_provenance":true}
			result["native_architecture_hd"]["retained_inactive_four_castle_roles"]=result["native_architecture_hd"].get("current_onscreen_castle_roles",[])
			result["native_architecture_hd"]["current_onscreen_castle_roles"]=[]
			result["retained_inactive_four_lead_provenance"]=result["native_lead_roof"]
			result["native_lead_roof"]={"actual_bound":false,"retained_castle_material_provenance":true}
		result["native_keep_logistics"]=r212_keep_logistics.receipt(self)
		result["native_private_civic"]=r102_private_civic.receipt(self)
		if result["native_private_civic"].actual_view_active:
			result["retained_inactive_castle_provenance"]=result["native_detailed_keep"]
			result["native_detailed_keep"]={"actual_visible_detail":false,"retained_query_and_art_provenance":true}
			result["native_architecture_hd"]["retained_inactive_castle_roles"]=result["native_architecture_hd"].get("current_onscreen_castle_roles",[])
			result["native_architecture_hd"]["current_onscreen_castle_roles"]=[]
			result["retained_inactive_lead_provenance"]=result["native_lead_roof"]
			result["native_lead_roof"]={"actual_bound":false,"retained_castle_material_provenance":true}
		result["native_environment"]=r82_native_environment_receipt()
		result["native_tactical_camera"]=r86_tactical_camera_receipt.duplicate(true)
		result["r126_native_render_quality"]=_r126_current_quality_receipt()
		result["r130_native_lighting"]=_r130_current_lighting_receipt()
		if R220SkyIBL.requested():result["r220_native_static_ibl"]=r220_ibl.receipt(self)
		result["native_organic_courtyard"]=r89_courtyard.receipt(self,SpacingScope.active_view(self))
		result["native_original_cobblestone"]=r106_cobblestone.receipt(self)
		result["native_authored_market"]=r114_authored_market.receipt(self)
		result["native_market_semantic_hd"]=r116_market_hd.receipt(self)
		result["native_original_ore_detail"]=r122_ore.receipt(self)
		result["native_current_satellite_berry"]=r171_berry.receipt(self)
		result["native_current_meadow_understory"]=r178_meadow.receipt(self)
		result["native_existing_authoritative_ridges"]=r134_ridges.receipt(self)
		result["native_current_paid_work_cues"]=r147_paid_work.receipt(self)
		result["native_parallel_paid_production"]=r168_parallel.receipt(self)
		result["native_contextual_direct_rally"]=r173_direct_rally.receipt(self)
		result["native_paid_forge_authored"]=r121_paid_forge.receipt(self)
		result["native_paid_market_witness"]=r115_paid_market_witness.receipt(self)
		if is_instance_valid(r123_command_trace):result["native_command_route_trace"]=r123_command_trace.receipt(self)
		if r70_battle_hud!=null and r70_battle_hud.active(self):
			result["r126_native_field_skin"]=r70_battle_hud.r126_field_skin_receipt()
			result["r137_command_grid_commit"]=r70_battle_hud.root.get_meta("r137_command_grid_commit",{})
	# Actual same native model/bridge session/tick, no session side effects.
	if active:
		var model_id:int=sim.get_instance_id()
		result["actual_art_model_instance"]=str(model_id)
		result["actual_art_session"]=int(spacing_render_bridge.epoch) if is_instance_valid(spacing_render_bridge) and spacing_render_bridge.last_model_id==model_id else 0
		result["actual_art_tick"]=sim.ticks
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	if router!=null and router.admitted_rows().size()>=2:result["route_epoch"]=router.r122_route_epoch
	JavaScriptBridge.eval("window.ValleyCrownSpacingReadback="+JSON.stringify(result)+";window.ValleyCrownSpacingReadback.actual_art_browser_published_ms=performance.now();",true)

func set_match_paused(paused:bool,background:bool=false):
	super.set_match_paused(paused,background)
	r168_parallel.hide_if_inactive(self)
	if paused and match_paused and spacing_render_bridge!=null:spacing_render_bridge._restore("native_pause_or_background")
	if _lab_scope() and is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="手動新增存檔｜可從已核驗紀錄恢復" if r148_continue_enabled() else "手動新增存檔｜暫未開放續玩"
func command(action:String):
	if r252_loading:return
	if action=="r76_military_research":
		r76_issue_research();return
	if action=="rematch":
		if _lab_scope() and sim.winner>=0:_show_lab_menu()
		return
	if action in ["two","four","six","grand_toggle","grand_forestry_toggle"]:return
	var before_event:Dictionary=r115_paid_market_witness.before(self,action) if action=="grand_age" or (action=="horse" and r115_paid_market_witness.horse_witness_enabled()) else {}
	var r123_before:Dictionary=r123_command_trace.before_command(self,action) if is_instance_valid(r123_command_trace) else {}
	super.command(action)
	r168_parallel.hide_if_inactive(self)
	if is_instance_valid(r123_command_trace):r123_command_trace.after_command(self,action,r123_before)
	r115_paid_market_witness.after(self,before_event)
# Use the existing original native empty-ground branch, not a competing
# picker or new mouse/gesture handler. Exact current 4P scope in helper.
func direct_production_rally_from_blank(screen:Vector2,cell:Vector2i)->bool:
	return r173_direct_rally.blank_ground(self,screen,cell)
func select_facility(picked:int)->bool:
	var ok:bool=super.select_facility(picked)
	if ok and r173_direct_rally.eligible(self):
		status="已選%s｜點空地設定新兵集合點。" % facility_name(sim.sites[selected_facility].kind)
	return ok
func refresh_realm_card(summary:String):
	super.refresh_realm_card(summary)
	# Preserve actual existing queue/health text and dimensions. Add a
	# brief direct-action hint only if it fits current label width.
	if not r173_direct_rally.eligible(self) or not is_instance_valid(realm_card_hint) or not realm_card_hint.is_visible_in_tree():return
	var label:Label=realm_card_hint
	if not label.text.contains("點空地"):
		var candidate:String=label.text+"｜點空地集結"
		var font:Font=label.get_theme_font("font")
		var font_size:int=label.get_theme_font_size("font_size")
		if font!=null and label.size.x>0. and font.get_string_size(candidate,HORIZONTAL_ALIGNMENT_LEFT,-1.,font_size).x<=label.size.x-2.:
			label.text=candidate
		label.tooltip_text=candidate

# Same existing final blank-ground native dispatch as qualified 2P R242,
# but this exact four-seat model retains the R106 checkpoint cargo ABI.
func r242_manual_loaded_ground_move(screen:Vector2,cell:Vector2i)->bool:
	if not SpacingScope.active_view(self) or match_paused or orientation_suspended or match_menu_open() or expanded_map_open() or debrief!=null or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or selected_facility>=0:return false
	var ids:Array=picked_units()
	if ids.size()!=1 or not visible_now(cell) or not preview_worker_tap_clear_ground(screen):return false
	for i:int in sim.outposts.size():
		var flag:Dictionary=sim.outposts[i]
		if not visible_now(flag.pos):continue
		if sim.map.distance(cell-flag.pos)<=2 or (flags.has(i) and screen.distance_to(camera.unproject_position(flags[i].position))<=14.):return false
	var id:int=ids[0]
	var worker:Dictionary=sim._actor(seat,id,true)
	if worker.is_empty() or worker.cargo<=0 or not units.has(id) or not units[id].visible:return false
	if not sim.r257_loaded_worker_eligible(seat,id):
		if worker.mode=="gather" and worker.phase=="deliver":status="前線貨物先按原路交貨；貨物保留，交貨後再移動。"
		return false
	if not sim.r257_manual_loaded_ground_move(seat,id,cell):
		status="未有可見安全空地路線；保留原有貨物及交貨指令。"
		return false
	if practice_guide!=null:practice_guide.note_move(id)
	return true

# R281: explain a genuinely rejected exact open-ground command without
# retrying, probing hidden terrain, changing cost, or moving the chosen cell.
# For an uncertain/path-dependent failure retain the native generic verdict.
func r281_open_build_reason(kind:String,cell:Vector2i,workers:Array)->String:
	if not SpacingScope.active_view(self) or not placement_ui_kind(kind):return ""
	if not visible_now(cell) or not sim._visible(seat,cell):
		return "地點目前不可見｜先開視野"
	var footprint:Array[Vector2i]=sim.site_footprint(kind,cell)
	if footprint.is_empty() or not footprint.all(func(q):return visible_now(q) and sim._visible(seat,q)):
		return "地基未完全可見｜先開視野"
	var eligible:Array=[]
	for id:int in workers:
		var actor:Dictionary=sim._actor(seat,id,true)
		if not actor.is_empty() and actor.mode!="build":eligible.append(actor)
	if eligible.is_empty():return "需要未在施工嘅村民"
	var spec:Dictionary=sim._building_spec(kind)
	if spec.is_empty():return "建築尚未解鎖"
	var cost:Array=spec.cost
	var bank:Array=sim.bank(seat)
	var shortfalls:Array[String]=[]
	var names:Array[String]=["糧食","木材","鐵礦"]
	for i:int in range(mini(cost.size(),bank.size())):
		if i<names.size() and bank[i]<cost[i]:shortfalls.append("%s差%d"%[names[i],cost[i]-bank[i]])
	if not shortfalls.is_empty():return "資源不足｜"+"、".join(shortfalls)
	if kind in ["farm","market","watchtower","storehouse"] and sim.players[seat].age<2:return "需要第二時代"
	if kind=="housing" and sim.housing_count(seat)>=sim.GRAND_MAX_HOUSES:return "房屋已達數量上限"
	if kind=="farm" and sim.farm_count(seat)>=sim.MAX_FARMS:return "農田已達數量上限"
	if kind=="market" and sim.market_count(seat)>=1:return "市場已達數量上限"
	if kind=="watchtower" and sim.watchtower_count(seat)>=sim.WATCHTOWER_MAX:return "瞭望塔已達數量上限"
	if kind=="storehouse":
		if sim.storehouse_count(seat)>=sim.STOREHOUSE_MAX:return "倉庫已達數量上限"
		if not sim._visible_source_near(seat,cell):return "倉庫需靠近自己可見資源"
		if eligible.all(func(a):return a.cargo>0):return "建倉庫前先交貨"
	if kind=="woodlot" and not sim.woodlot_available(seat):return "未符合林場解鎖條件"
	if kind=="siege_workshop" and not sim.siege_workshop_available(seat):return "未符合攻城工場解鎖條件"
	if sim.map.profile_id in ["spacious","stronghold"] and footprint.any(func(q):return sim.map.artery_cells.has(q)):
		return "地基覆蓋保留道路｜向旁邊移"
	if sim.map.distance(cell-sim.players[seat].entry)<=sim.map.yard_radius+1 and not sim._clears_home_drive(sim.players[seat],footprint):
		return "地基覆蓋主城出入通道"
	if footprint.any(func(q):return not sim.map.can_walk(q)):
		return "地基有不可通行地形或資源"
	if footprint.any(func(q):return not sim._free(q) or sim.live_flag_stock_at(q)):
		return "地基與現有障礙重疊"
	for person:Dictionary in sim.people.values():
		if person.pos in footprint and sim.construction_actor_blocks(kind,person):
			if person.seat==seat:return "村民或己方單位擋住地基"
			return "地基有單位佔用"
	return ""

# Idempotent contextual harvesting only after an actual same-source
# settled native worker is already earning load time. Retargeting,
# interrupted/path-blocked work, cargo delivery and other roles retain
# the original model gather API. No AI/model/resource rule is changed.
var repeated_home_work:int=0
var newly_issued_gather:int=0
func _preserve_repeated_home_work(id:int,node:int)->bool:
	if not SpacingScope.active_view(self) or match_paused or orientation_suspended or transition_pending or match_menu_open() or expanded_map_open() or debrief!=null or staff_overview or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or not sim._can_order(seat):return false
	if get_viewport().disable_3d or get_viewport().gui_disable_input:return false
	if OS.has_feature("web") and not r90_compact_aim.native_surface(self):return false
	if spacing_render_bridge!=null and spacing_render_bridge.transition_state!="native":return false
	var a:Dictionary=sim._actor(seat,id,true)
	if a.is_empty() or a.mode!="gather" or a.job!=node or a.phase!="seek" or a.cargo!=0 or a.pos!=a.goal or not is_finite(float(a.work)) or a.work<=0.:return false
	if node<0 or node>=sim.stock.size() or node not in sim.players[seat].stocks:return false
	var target:Dictionary=sim.stock[node]
	if target.id!=node or target.owner!=seat or target.source>=0 or target.kind not in [0,1,2] or target.left<=0 or target.has("farm_site") or target.has("woodlot_site"):return false
	if not sim.home_survey[seat].has(target.pos) or not sim.home_survey[seat].has(a.pos) or not sim._free(a.pos):return false
	if not visible_now(target.pos) or not sim._visible(seat,target.pos) or not visible_now(a.pos) or not sim._visible(seat,a.pos):return false
	return true
func player_move(id:int,to:Vector2i)->bool:
	var accepted:bool=super.player_move(id,to)
	if accepted and r70_battle_hud!=null:r70_battle_hud.opening_move(id,to)
	return accepted

func player_gather(id:int,node:int)->bool:
	if _preserve_repeated_home_work(id,node):
		repeated_home_work+=1
		# Current task acknowledged; native work/path/cargo stays byte-for-byte.
		show_order_feedback("gather",sim.stock[node].pos)
		if r70_battle_hud!=null:r70_battle_hud.opening_gather(id,node)
		return true
	var accepted:bool=super.player_gather(id,node)
	if accepted:
		newly_issued_gather+=1
		if r70_battle_hud!=null:r70_battle_hud.opening_gather(id,node)
	return accepted

func point(screen:Vector2):
	repeated_home_work=0;newly_issued_gather=0
	var build_kind:String=str(pending)
	var inspect_failure:bool=SpacingScope.active_view(self) and not staff_overview and not title_active and not match_paused and debrief==null and not rally_mode and construction_retreat_actor<0 and placement_ui_kind(build_kind)
	var target_cell:=Vector2i.ZERO
	var workers:Array=[]
	var site_count:int=0
	if inspect_failure:
		target_cell=cell_at(ground_on_screen(screen))
		workers=picked_units()
		site_count=sim.sites.size()
		# Exact reserved pads have separate footprint and rules. Keep their
		# actual native verdict rather than falsely explaining an open plot.
		if build_kind in ["barracks","stable"] and target_cell in sim.map.seats[seat].yards:inspect_failure=false
	var before_event:Dictionary=r115_paid_market_witness.before(self,pending,screen)
	super.point(screen)
	if repeated_home_work>0 and newly_issued_gather==0:
		status="村民繼續採集；原有工作進度保留。"
	r115_paid_market_witness.after(self,before_event)
	if inspect_failure and sim.sites.size()==site_count and pending==build_kind and placement_ui_feedback.get("state","")=="rejected":
		var reason:String=r281_open_build_reason(build_kind,target_cell,workers)
		if not reason.is_empty():
			status=reason+"。未付款。"
			placement_ui_feedback["detail"]=status
			placement_ui_feedback["short"]="未付款｜"+reason
func return_to_launch_title():
	if _lab_scope() and sim.winner>=0:_show_lab_menu()
# Block all inherited view save/restore entry points, even direct invocation.
func restore_lab_text(_text:String)->bool:return false
func restore_lab_witness(_w,_count:int,_sha:String)->bool:return false
func capture_realm_session()->Dictionary:return {"ok":false,"error":"spacing_codec_not_qualified"}
func _capture_realm_session_for_save(_tx)->Dictionary:return {"ok":false,"error":"spacing_codec_not_qualified"}
func restore_realm_session(_text:String)->bool:return false
func _apply_realm_session(_r:Dictionary)->bool:return false
func title_save_descriptor(_kind:String)->Dictionary:return {}
func title_mirror_save_descriptor()->Dictionary:return {}
func title_valley_save_descriptor(_count:int)->Dictionary:return {}
func combat_title_payload()->String:return ""
func load_depot_saved_slot()->bool:return false
func request_realm_save_slot():return
func finish_realm_save_slot():return
func queue_realm_saved_slot(_resume_process:bool,_variant:bool=false,_combat:bool=false,_highlands:bool=false,_depot:bool=false,_recovery:bool=false):return
# No native renderer-disable/recovery lease. Existing native view survives.
func external_viewport_recovery_active()->bool:return false
func external_viewport_resume_ready()->bool:return false
func external_viewport_recovery_snapshot()->Dictionary:return {}
func external_viewport_resume_from_bridge()->bool:return false
func _exit_tree():
	_r252_clear_loading()
	if RenderingServer.frame_post_draw.is_connected(_r174_quality_post_draw):RenderingServer.frame_post_draw.disconnect(_r174_quality_post_draw)
	r220_ibl.reset()
	_r174_reset_quality()
	_r53_release_landscape()
	if spacing_render_bridge!=null:
		spacing_render_bridge.dispose();spacing_render_bridge=null
	super._exit_tree()


# R53 region art port: exact R50 model and existing real RegionalTerrain,
# not old landscape/SaveScope or new simulation. R51 plain map only.
func draw_ground(town_court:bool=false):
	if not SpacingScope.model(sim) or staff_overview:
		super.draw_ground(town_court);return
	terrain_art=R53RegionalTerrain.new()
	world.add_child(terrain_art.build(sim.map,CELL,sight_texture,true,true,true,true,true,false,true,true))
	_vc_startup_memory_probe("terrain_base_after")
	r70_native_hd.bind_ground(self)
	_vc_startup_memory_probe("ground_diffuse_after")
	r82_environment.bind_ground(self)
	_vc_startup_memory_probe("ground_normals_after")

const R249BattleCues=preload("res://frontier_r249_native_battle_cues.gd")
var r249_battle_cues=R249BattleCues.new()

func _process(delta:float):
	super._process(delta)
	# The inherited process skips refresh in these states. Clear only the
	# new no-argument native cue route; the historical explicit pilot and
	# Web route keep their existing behavior.
	if r249_battle_cues._default_four_route(self) and (orientation_suspended or title_active or match_paused or debrief!=null or match_menu_open()):
		r249_battle_cues.tick(self,0.)

# Native exact four-view retirement uses existing visual node lifecycle.
# Cache the route admission once per synchronous refresh, not per actor.
# The historical model record/HP/orders are untouched.
var native_defeated_actor_visual_scope:bool=false
func actor_view_presentable(actor:Dictionary)->bool:
	return not native_defeated_actor_visual_scope or sim._live(actor.seat)

func refresh(delta:float):
	native_defeated_actor_visual_scope=not OS.has_feature("web") and SpacingScope.active_view(self)
	super.refresh(delta)
	# The actual base refresh already commits native actor transforms, fog and
	# command deck. Publish exact current direct-pick points before optional
	# imported-material/mesh/forest staging. Native GUI and input still judge.
	r90_compact_aim.tick(self)
	r249_battle_cues.tick(self,delta)
	if not r70_native_hd.keep_attempted and SpacingScope.active_view(self):r70_native_hd.bind_own_keep(self)
	if not r78_detailed_keep.attempted and SpacingScope.active_view(self):r78_detailed_keep.bind(self)
	r82_native_architecture.opening_castle_step(self)
	r458_gatecourt.tick(self)
	r82_environment.refresh(self)
	r82_native_architecture.tick(self)
	r184_portal.tick(self)
	r95_lead_roof.tick(self)
	# Retain a single worker-art controller/cache. Exact private Web four
	# uses the source-qualified R472 adapter; all other modes retain R83.
	var worker_web_four:bool=r82_environment._r457_web_four(self)
	if worker_web_four!=r472_worker_admitted:
		r83_worker_detail.reset()
		r472_worker_admitted=worker_web_four
		r83_worker_detail=R472WorkerDetail.new() if worker_web_four else R83WorkerDetail.new()
	r83_worker_detail.tick(self)
	r130_armored_spear.tick(self)
	r159_archer_wool.tick(self)
	r219_horse_detail.tick(self)
	# The qualified R53 ground belongs to the actual native battlefield,
	# not to the optional renderer/JS readback bridge.  Mount it once on
	# the exact active 4P route, then refresh only for changed visual
	# authority.  Preserve the legacy paving as the existing fail-closed
	# fallback when the authenticated ground cannot mount.
	if SpacingScope.active_view(self) and terrain_art!=null and terrain_art.paid_court_enabled:
		if not is_instance_valid(product_landscape) or product_landscape.last_tick!=sim.ticks or product_landscape.last_sight!=sight_now or product_landscape.last_explored!=sight_then:
			r53_refresh_actual_landscape()
	_r465_private_square_scan_turf()
	r89_courtyard.sync(self,SpacingScope.active_view(self))
	r106_cobblestone.tick(self)
	r102_private_civic.tick(self)
	r114_authored_market.tick(self)
	r116_market_hd.tick(self)
	r122_ore.tick(self)
	r171_berry.tick(self)
	r178_meadow.tick(self)
	r134_ridges.tick(self)
	r121_paid_forge.tick(self)
	r147_paid_work.tick(self)
	r168_parallel.refresh(self)
	r212_keep_logistics.tick(self)

# One passive observation from the actual exact native root, before GUI
# dispatch. No event consumed, emitted or forwarded to fabricated controls.
func _native_foundation_route()->bool:return SpacingScope.active_view(self) and not r252_loading
func _native_foundation_hud():return r70_battle_hud
func _native_foundation_reason(kind:String,center:Vector2i,ids:Array)->String:return r281_open_build_reason(kind,center,ids)

# Existing private native-only 4P route; no optional external host
# is needed for the original local worker-selection button.
func private_four_worker_no_bridge_scope()->bool:
	if not OS.has_feature("web") or OS.get_cmdline_user_args()!=PackedStringArray(["--vc-four-startup-memory-probe"]) or spacing_render_bridge!=null or not SpacingScope.active_view(self) or not is_inside_tree() or get_tree().current_scene!=self:return false
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	if not is_instance_valid(router) or router.get_script()==null or router.get_script().resource_path!="res://frontier_r121_native_match_router.gd" or router.pending or router.current_count!=4 or router.r402_private_six_requested() or router.r272_private_six_requested() or not router._actual_match(self,router._mode_row(4)):return false
	return not r148_continue_enabled() and last_start.get("entry",false) and last_start.get("rebuild",false) and last_start.get("bound_controller",false) and last_start.get("view_scope",false) and last_start.get("no_legacy_save_button",false) and not r252_loading and not save_busy and not r148_continue_busy and is_processing() and is_processing_unhandled_input() and not get_viewport().gui_disable_input and not get_viewport().disable_3d

func _input(event:InputEvent):
	if r252_loading:
		get_viewport().set_input_as_handled();return
	super._input(event)
	# Exact private 4P worker shortcut observes only the already-tracked
	# real raw input lifecycle, never consumes or dispatches any event.
	if OS.has_feature("web") and event is InputEventScreenTouch and event.device!=InputEvent.DEVICE_ID_EMULATION and r70_battle_hud!=null and r70_battle_hud.active(self):
		r70_battle_hud.observe_private_four_worker_raw(event)
	if is_instance_valid(r123_command_trace):r123_command_trace.raw_root_input(self,event)

func _unhandled_input(event:InputEvent):
	if r252_loading:
		get_viewport().set_input_as_handled();return
	if event is InputEventScreenTouch and event.device!=InputEvent.DEVICE_ID_EMULATION:r245_direct_pick_resolution.clear()
	if is_instance_valid(r123_command_trace):r123_command_trace.world_unhandled(self,event)
	var row:Dictionary=r90_compact_aim.before_touch(self,event)
	super._unhandled_input(event)
	r90_compact_aim.after_touch(self,row)

func r78_detailed_keep_receipt()->Dictionary:return r78_detailed_keep.receipt(self)
# Candidate only: existing true private route and already-mapped original
# 2048 input objects on the real product landscape, no new GPU resources.
func _r465_private_square_scan_turf()->void:
	if not OS.has_feature("web") or not is_instance_valid(product_landscape):return
	var m:ShaderMaterial=product_landscape.material
	if m==null or m.shader==null or m.shader.resource_path!="res://frontier_v19_timber_gate_forecourt_ground.gdshader":return
	if m.get_shader_parameter("r465_square_scan_turf")==true:return
	if not r82_environment._r457_web_four(self):return
	if not m.get_shader_parameter("r82_native_detail") or not m.get_shader_parameter("r98_natural_landscape") or m.get_shader_parameter("sight_cells")!=sight_texture:return
	if m.get_shader_parameter("meadow_photo")!=r70_native_hd.textures.get("meadow_diff") or m.get_shader_parameter("track_photo")!=r70_native_hd.textures.get("earth_diff"):return
	if m.get_shader_parameter("r82_leaf_normal")!=r82_environment.normals.get("r82_leaf_normal") or m.get_shader_parameter("r82_track_normal")!=r82_environment.normals.get("r82_track_normal"):return
	for key:String in ["meadow_photo","track_photo","r82_leaf_normal","r82_track_normal"]:
		var texture:Texture2D=m.get_shader_parameter(key)
		if texture==null or texture.get_size()!=Vector2(2048,2048):return
	m.set_shader_parameter("r465_square_scan_turf",true)

func r82_native_environment_receipt()->Dictionary:return r82_environment.receipt(self)
func r114_authored_market_receipt()->Dictionary:return r114_authored_market.receipt(self)
func r116_market_hd_receipt()->Dictionary:return r116_market_hd.receipt(self)
func r121_paid_forge_receipt()->Dictionary:return r121_paid_forge.receipt(self)

func r70_native_hd_receipt()->Dictionary:
	var r:Dictionary=r70_native_hd.receipt(self)
	if r78_detailed_keep_receipt().actual_visible_detail:
		r["old_query_structural_slots_not_rendered"]=r.get("actual_own_warden_structural_slots",[])
		r["actual_own_warden_structural_slots"]=[]
	return r

func r70_native_hud_receipt()->Dictionary:
	if r70_battle_hud==null or not r70_battle_hud.active(self):
		return {"schema":"vc-r72-native-hud-geometry/1","actual_mounted":false}
	var h=r70_battle_hud
	var safe:Rect2=h.root.get_meta("r70_hud_safe_rect",Rect2())
	var controls:Dictionary={"header":h.header,"ledger":h.ledger,"status":h.status_dock,"navigation":h.nav,"home":h.home,"menu":h.menu,"pause":h.pause,"minimap":h.map,"expand":h.expand,"commands":h.commands,"feedback":h.feedback,"select_worker":h.worker_button}
	var rows:Dictionary={}
	for name:String in controls:
		var c:Control=controls[name] as Control
		if not is_instance_valid(c) or not c.is_inside_tree():continue
		var rect:=c.get_global_rect()
		var row:Dictionary={"rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"visible":c.is_visible_in_tree(),"name":String(c.name)}
		if c is Button:row["enabled"]=not c.disabled
		rows[name]=row
	return {"schema":"vc-r72-native-hud-geometry/1","actual_mounted":true,"actual_safe_rect":[safe.position.x,safe.position.y,safe.size.x,safe.size.y],"actual_geometry_hold":bool(h.root.get_meta("r70_hud_geometry_hold",true)),"actual_layout":String(h.root.get_meta("r70_hud_layout","")),"actual_css_scale":float(h.cached_css_scale) if h.cached_css_measured else null,"actual_css_scale_measured":h.cached_css_measured,"actual_layout_scale":float(h.cached_css_scale),"actual_layout_scale_source":h.cached_scale_source,"actual_web_css_viewport":[h.cached_css_viewport.x,h.cached_css_viewport.y] if h.cached_css_measured else [],"actual_touch_min_logical":h.touch_min,"actual_touch_reference_hold":h.touch_reference_hold,"actual_controls":rows,"actual_native_command_identity_retained":h.commands==r102_command and h.map==map_panel and h.pause==pause_ui.open_button}


func _r53_release_landscape():
	r249_battle_cues.reset()
	r115_paid_market_witness.reset()
	r121_paid_forge.reset()
	r116_market_hd.reset()
	r122_ore.reset()
	r171_berry.reset()
	r178_meadow.reset()
	r134_ridges.reset()
	r147_paid_work.reset()
	r168_parallel.reset()
	r173_direct_rally.reset()
	r114_authored_market.reset()
	r106_cobblestone.reset()
	r102_private_civic.reset()
	r89_courtyard.reset()
	if is_instance_valid(product_landscape):product_landscape.restore()
	product_landscape=null;r53_landscape_attempted=false
	r219_horse_detail.reset()
	r159_archer_wool.reset()
	r130_armored_spear.reset()
	r83_worker_detail.reset()
	if r472_worker_admitted:
		r83_worker_detail=R83WorkerDetail.new();r472_worker_admitted=false
	r95_lead_roof.reset()
	r184_portal.reset()
	r82_native_architecture.reset()
	r82_environment.reset()
	r212_keep_logistics.reset()
	r458_gatecourt.reset()
	r78_detailed_keep.reset()
	r70_native_hd.reset()

func r53_refresh_actual_landscape()->bool:
	if not SpacingScope.active_view(self) or terrain_art==null or not terrain_art.paid_court_enabled:return false
	if not is_instance_valid(product_landscape):
		if r53_landscape_attempted:return false
		r53_landscape_attempted=true
		var candidate=R53Forecourt.new()
		if not candidate.mount(self):return false
		product_landscape=candidate
	if product_landscape.refresh(self):
		r89_courtyard.sync(self,SpacingScope.active_view(self))
		return true
	product_landscape.restore();product_landscape=null
	return false

# Actual R50-only military squad dispatch: takes effect after existing point()
# contextual attack/gather/build/selection branches have already declined.
# Mixed workers, unknown exploration, single units, gestures and all other
# route identities continue through the existing native implementation.
# The ordinary contextual structure tap now spreads actual selected
# military approaches when safe. No extra button, mode or action target.
# In the exact native four route, an active military squad tapping known
# walkable empty ground must not attack solely because a hostile rig's
# 22px center halo overlaps it. Preserve the strict direct radius, the
# actual conservative rendered rig+equipment bounds and original margin.
# Unknown geometry, context structures, workers, unseen cells and Web stay
# with the old behavior. The base dispatch still owns actual attack/move.
func hostile_context_forgiving_hit(id:int,screen:Vector2,cell:Vector2i)->bool:
	if OS.has_feature("web") or not SpacingScope.active_view(self) or get_tree().current_scene!=self or not is_processing_unhandled_input() or get_viewport().gui_disable_input or get_viewport().disable_3d:return true
	if match_paused or orientation_suspended or match_menu_open() or expanded_map_open() or debrief!=null or not pending.is_empty() or rally_mode or construction_retreat_actor>=0:return true
	var ids:Array=picked_units()
	if ids.is_empty():return true
	for own_id:int in ids:
		var a:Dictionary=sim._actor(seat,own_id)
		if a.is_empty() or a.kind not in ["spear","armour","horse","bow","siege_crew"] or not visible_now(a.pos) or not sim._visible(seat,a.pos):return true
	if not preview_worker_tap_clear_ground(screen) or not sim._free(cell):return true
	# Any occupied visible ground cell retains the original forgiving hit.
	for a:Dictionary in sim.people.values():
		if a.pos==cell and visible_now(a.pos) and sim._visible(seat,a.pos) and a.hp>0.:return true
	if not sim.people.has(id) or not units.has(id):return true
	var enemy:Dictionary=sim.people[id]
	if not visible_now(enemy.pos) or not sim._visible(seat,enemy.pos) or enemy.hp<=0. or sim.allied(seat,enemy.seat):return true
	var actor:Node3D=units[id]
	if not is_instance_valid(actor) or not actor.is_visible_in_tree():return true
	var rig:Node3D=actor.get_meta("rig_mesh",null)
	if not is_instance_valid(rig):return true
	var bounds:=Rect2();var has_bounds:bool=false
	for node:Node in rig.find_children("*","MeshInstance3D",true,false):
		var part:=node as MeshInstance3D
		if not part.is_visible_in_tree() or part.mesh==null:continue
		var box:AABB=part.get_aabb()
		for j:int in 8:
			var w:Vector3=part.global_transform*box.get_endpoint(j)
			if not w.is_finite() or camera.is_position_behind(w):return true
			var at:Vector2=camera.unproject_position(w)
			if not at.is_finite():return true
			if not has_bounds:bounds=Rect2(at,Vector2.ZERO);has_bounds=true
			else:bounds=bounds.expand(at)
	# Conservative projected source bounds, not animated pixel masks.
	# In unusual donor/zoom cases retain accessibility rather than guess.
	if not has_bounds or bounds.size.x<1. or bounds.size.y<8. or bounds.size.x>110. or bounds.size.y>110.:return true
	return bounds.grow(3.).has_point(screen)

func group_attack(kind:String,target:int)->bool:
	if not SpacingScope.active_view(self) or match_paused or orientation_suspended or not pending.is_empty() or rally_mode or selected_group.size()<2 or selected_group.size()>64 or kind not in ["keep","facility","outpost"]:
		return super.group_attack(kind,target)
	var ids:Array=picked_units()
	var chosen:Dictionary={}
	for id:int in ids:
		var a:Dictionary=sim._actor(seat,id)
		if chosen.has(id) or a.is_empty() or a.kind not in ["spear","armour","horse","bow","siege_crew"] or not visible_now(a.pos) or not sim._visible(seat,a.pos):
			return super.group_attack(kind,target)
		chosen[id]=true
	# Stable ordering; earlier accepted troop goals will be seen by later
	# troops. Enemy actors and mixed selections retain the inherited path.
	ids=ids.duplicate()
	ids.sort()
	var accepted:=false
	for id:int in ids:
		if sim.r232_assault_contact(seat,id,kind,target,visible_now):accepted=true
	if accepted:
		var cell:Vector2i
		match kind:
			"keep":cell=sim.players[target].keep
			"facility":cell=sim.sites[target].pos
			"outpost":cell=sim.outposts[target].pos
		show_order_feedback("attack",cell)
	return accepted

const R66SquadFormation=preload("res://frontier_r66_spacing_squad_formation.gd")
func group_move(cell:Vector2i)->bool:
	if not SpacingScope.active_view(self) or not pending.is_empty() or rally_mode or match_paused or selected_group.size()<2:
		return super.group_move(cell)
	var result:=R66SquadFormation.issue(sim,seat,picked_units(),cell,visible_now)
	if result.is_empty():return super.group_move(cell)
	if result.ordered.is_empty():
		status="未能完整排列部隊；保留原有指令。請選另一片空地。"
		return false
	return true


func _r102_reflow():
	if r70_battle_hud!=null and r70_battle_hud.active(self):
		r70_battle_hud.reflow(self)
	else:
		super._r102_reflow()


# Native contextual research tile: only actual selected production hall.
# Every new context/tier gets a new real Button identity; a stale token
# cannot pay for another hall or research stage after selection changes.
var r76_research_button:Button
var r76_research_button_key:=""
func r76_offer()->Dictionary:
	if not SpacingScope.active_view(self) or match_paused or orientation_suspended or match_menu_open() or expanded_map_open() or debrief!=null or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or selected_facility<0 or deck_category!="train":return {}
	var row:Dictionary=sim.r76_research_offer(seat,selected_facility)
	if row.is_empty():return {}
	var site:Dictionary=sim.sites[selected_facility]
	if not visible_now(site.pos):return {}
	return row
func refresh_deck():
	super.refresh_deck()
	r76_refresh_research_tile()
func r76_refresh_research_tile():
	var row:=r76_offer()
	if row.is_empty() or not is_instance_valid(compact_action_grid):
		if is_instance_valid(r76_research_button):r76_research_button.hide()
		return
	var key:String="%d/%s/%d"%[row.facility,row.branch,row.level]
	if not is_instance_valid(r76_research_button) or r76_research_button.get_parent()!=compact_action_grid or r76_research_button_key!=key:
		if is_instance_valid(r76_research_button):
			r76_research_button.hide();r76_research_button.queue_free()
		var icon:String="res://ui/spearman.svg" if row.branch=="infantry" else "res://ui/cavalry.svg"
		r76_research_button=order_button("兵種研究","r76_military_research",icon)
		r76_research_button.name="R76MilitaryResearch"
		r76_research_button.custom_minimum_size=Vector2(150,116)
		compact_grid_add(r76_research_button,compact_action_grid)
		r76_research_button.add_theme_font_size_override("font_size",17)
		r76_research_button_key=key
	var title:String="步兵操練" if row.branch=="infantry" else "騎兵操練"
	var job:Dictionary=row.pending
	r76_research_button.show()
	if row.complete:
		r76_research_button.text=title+" II\n研發完成"
		r76_research_button.tooltip_text="本兵種已完成兩級研究；只加快新訓練，不修改既有隊列。"
	elif not job.is_empty():
		var left:int=ceili(float(maxi(0,int(job.ready_tick)-sim.ticks))*sim.DT)
		r76_research_button.text=title+("\n研究中 %d秒"%left if job.branch==row.branch else "\n另一兵種研究中")
		r76_research_button.tooltip_text="每人同時最多一項軍事研究；原生計時，原有訓練隊列不變。"
	elif not row.age_ok:
		r76_research_button.text=title+(" I" if row.next==1 else " II")+"\n需時代"+("II" if row.required_age==2 else "III")
		r76_research_button.tooltip_text="先完成真正時代升級。"
	else:
		r76_research_button.text=title+(" I" if row.next==1 else " II")+"\n%d糧 %d木 %d鐵\n新訓練 -%d%%"%[row.cost[0],row.cost[1],row.cost[2],roundi((1.-float(row.factor))*100.)]
		r76_research_button.tooltip_text="%d秒研究；該兵種新訓練時間×%.2f；與全局軍事章程疊加時最低原時間65%%。"%[roundi(float(row.ticks)*sim.DT),row.factor]
	r76_research_button.disabled=not row.get("available",false)

func r76_issue_research():
	var row:=r76_offer()
	if row.is_empty() or not is_instance_valid(r76_research_button) or not r76_research_button.is_visible_in_tree() or r76_research_button.disabled or not row.get("available",false):return
	if not sim.r76_begin_research(seat,row.facility):status="研究條件已改變，未付款。";return
	status="已付款開始%s級研究。"%("一" if row.next==1 else "二")
	refresh(0.0)

# Existing actual Home native callback; only explicit distant Home asks
# for tactical framing. Manual pinch, wheel and minimap remain native.
func focus_home():
	super.focus_home()
	if _lab_scope() and not title_active and not transition_pending and not match_paused and not orientation_suspended and pending.is_empty() and touch.positions.is_empty() and camera.size>=31.:
		var framed:Dictionary=R86TacticalCamera.apply(self,false)
		if framed.get("applied",false):r86_tactical_camera_receipt=framed
