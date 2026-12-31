extends RefCounted
## Optional genuine native sky radiance PBR; no scene reflection probe that
## can capture unseen enemies, no terrain/fog/input/model/save mutation.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const SkyShader=preload("res://frontier_r220_native_sky_ibl.gdshader")
const ARG="--r220-native-static-sky-ibl-private"
const LOADING_ARG="--r252-native-sky-loading-private"
const AA_ARG="--r210-native-msaa2-private"
const PROFILE="vc-r220-native-static-hemisphere-radiance-ibl/1"
const MIX:=.25
const MAX_OUTPUT_PIXELS:=1000000
const MIN_NATIVE_TICK:=40
const RADIANCE_PAYLOAD_UPPER_BYTES:=262144
var sky:Sky
var sky_material:ShaderMaterial
var owner:Environment
var prior:Dictionary={}
var attempted:=false
var queued:=false
var model_id:int=0
var reason:="not_requested"
var last_ms:int=0
var grace_intervals:int=0
var slow_gaps:int=0
var retire_queued:=false

static func requested()->bool:
	var args:=OS.get_cmdline_user_args()
	return OS.has_feature("web") and ARG in args and AA_ARG not in args

func _bound()->bool:
	return sky!=null and owner!=null and owner.sky==sky and owner.reflected_light_source==Environment.REFLECTION_SOURCE_SKY and owner.ambient_light_source==Environment.AMBIENT_SOURCE_SKY and is_equal_approx(owner.ambient_light_sky_contribution,MIX) and sky.sky_material==sky_material

func _restore(reason_text:String)->void:
	# Restore only our explicitly installed fields, preserving any unrelated
	# future source change; never revert model/environment lifecycle wholesale.
	if owner!=null and sky!=null and owner.sky==sky:
		if owner.reflected_light_source==Environment.REFLECTION_SOURCE_SKY:owner.reflected_light_source=Environment.REFLECTION_SOURCE_BG
		if owner.ambient_light_source==Environment.AMBIENT_SOURCE_SKY:owner.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
		if is_equal_approx(owner.ambient_light_sky_contribution,MIX):owner.ambient_light_sky_contribution=float(prior["ambient_mix"])
		owner.sky=prior["sky"] as Sky
	sky=null;sky_material=null;owner=null;prior.clear()
	queued=false;retire_queued=false;last_ms=0;grace_intervals=0;slow_gaps=0
	reason=reason_text

func reset()->void:
	_restore("awaiting_real_native_stability" if requested() else "not_requested")
	attempted=false;model_id=0

static func loading_requested()->bool:
	return requested() and LOADING_ARG in OS.get_cmdline_user_args()

func try_loading(v,backing:Vector2i,canvas_ok:bool)->bool:
	# Only the exact original fresh Start call, after native real model,
	# controller, fog, camera and original light mount, before process enable.
	# This is not active-battle instability bypass. One attempt, no fallback
	# to R220 active-bind or rerender if the initial loading gate holds.
	if not loading_requested() or attempted:return false
	attempted=true
	if not Scope.active_view(v) or v.is_processing() or v.sim.ticks!=0 or v.match_paused or v.transition_pending or v.orientation_suspended or not v.touch.positions.is_empty() or not canvas_ok:
		reason="r252_exact_fresh_loading_scope_held";return false
	model_id=v.sim.get_instance_id()
	var vp:Viewport=v.get_viewport()
	if backing.x<=0 or backing.y<=0 or backing.x*backing.y>MAX_OUTPUT_PIXELS or vp.msaa_3d!=Viewport.MSAA_DISABLED or not is_equal_approx(vp.scaling_3d_scale,1.) or vp.use_hdr_2d or vp.use_xr or vp.gui_disable_input or vp.disable_3d:
		reason="r252_fresh_loading_budget_or_viewport_held";return false
	queued=true;reason="r252_one_fresh_native_loading_request"
	return commit(v)

func loading_hold(reason_text:String)->void:
	if not loading_requested():return
	retire(reason_text)
	attempted=true

func should_wait(v)->bool:
	return requested() and not loading_requested() and not attempted and Scope.active_view(v) and v.sim.ticks<MIN_NATIVE_TICK

func try_queue(v,backing:Vector2i)->bool:
	if not requested() or loading_requested() or attempted or not Scope.active_view(v) or v.sim.ticks<MIN_NATIVE_TICK:return false
	attempted=true;model_id=v.sim.get_instance_id()
	var viewport:Viewport=v.get_viewport()
	if backing.x<=0 or backing.y<=0 or backing.x*backing.y>MAX_OUTPUT_PIXELS or viewport.msaa_3d!=Viewport.MSAA_DISABLED or not is_equal_approx(viewport.scaling_3d_scale,1.) or viewport.use_hdr_2d or viewport.use_xr:
		reason="actual_base_target_budget_not_eligible";return false
	queued=true;reason="one_current_native_request_deferred"
	return true

func cancel_queue(reason_text:String)->void:
	queued=false;reason=reason_text

func commit(v)->bool:
	if not queued or not requested() or not Scope.active_view(v) or v.sim.get_instance_id()!=model_id:
		cancel_queue("current_native_scope_held");return false
	queued=false
	# The exact real R130 source rig already mounted: same original single
	# sun, original background and exact ambient color/energy. No fake world.
	if v.r130_light_model!=model_id or not is_instance_valid(v.r130_environment) or not is_instance_valid(v.r130_sun) or v.r130_environment.get_parent()!=v.world or v.r130_sun.get_parent()!=v.world:
		reason="current_native_r130_rig_held";return false
	var env:Environment=v.r130_environment.environment
	var light:DirectionalLight3D=v.r130_sun
	if env==null or env.sky!=null or env.background_mode!=Environment.BG_COLOR or env.reflected_light_source!=Environment.REFLECTION_SOURCE_BG or env.ambient_light_source!=Environment.AMBIENT_SOURCE_COLOR or not env.ambient_light_color.is_equal_approx(Color("#b8c1c6")) or not is_equal_approx(env.ambient_light_energy,.49) or not light.shadow_enabled or not light.rotation_degrees.is_equal_approx(Vector3(-47.,40.,0.)) or not light.light_color.is_equal_approx(Color("#ffe5c9")) or not is_equal_approx(light.light_energy,1.15):
		reason="exact_original_native_flat_ambient_reflection_held";return false
	prior={"sky":env.sky,"reflection_source":int(env.reflected_light_source),"ambient_source":int(env.ambient_light_source),"ambient_mix":env.ambient_light_sky_contribution,"ambient_color":env.ambient_light_color,"ambient_energy":env.ambient_light_energy,"background_mode":int(env.background_mode),"background_color":env.background_color,"sun_rotation":light.rotation_degrees,"sun_energy":light.light_energy,"sun_color":light.light_color,"sun_shadow_mode":int(light.directional_shadow_mode),"sun_shadow_distance":light.directional_shadow_max_distance,"sun_cull_mask":light.light_cull_mask}
	var mat:=ShaderMaterial.new()
	mat.shader=SkyShader
	var candidate:=Sky.new()
	candidate.radiance_size=Sky.RADIANCE_SIZE_64
	# Broad static 64x64 radiation probe: no TIME/POSITION/LIGHT/uniform
	# update, so the actual GLES3 engine generates it only at binding.
	# The first generation can still take a single expensive frame.
	candidate.process_mode=Sky.PROCESS_MODE_QUALITY
	candidate.sky_material=mat
	owner=env;sky=candidate;sky_material=mat
	env.sky=sky
	env.ambient_light_sky_contribution=MIX
	env.ambient_light_source=Environment.AMBIENT_SOURCE_SKY
	env.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	if not _bound():
		_restore("native_environment_binding_held");return false
	reason="native_radiance_properties_bound_actual_gpu_unverified"
	last_ms=0;grace_intervals=0;slow_gaps=0
	return true

func monitor(now:int)->bool:
	if not _bound() or retire_queued:return false
	if last_ms==0:last_ms=now;return false
	var gap:int=now-last_ms;last_ms=now
	if grace_intervals<4:grace_intervals+=1;return false
	if gap>500:slow_gaps+=1
	else:slow_gaps=0
	if slow_gaps>=3:
		retire_queued=true;return true
	return false

func retire(reason_text:String)->void:
	_restore(reason_text)
	# Preserve attempted=true so the same current native model does not
	# automatically reintroduce the radiance probe during later quality ramp.

func receipt(v)->Dictionary:
	var active:bool=Scope.active_view(v) and v.sim.get_instance_id()==model_id and _bound() and is_instance_valid(v.r130_environment) and owner==v.r130_environment.environment
	var old_direct_preserved:=false
	if active:
		var l:DirectionalLight3D=v.r130_sun
		old_direct_preserved=is_instance_valid(l) and l.rotation_degrees==prior["sun_rotation"] and is_equal_approx(l.light_energy,float(prior["sun_energy"])) and l.light_color==prior["sun_color"] and int(l.directional_shadow_mode)==int(prior["sun_shadow_mode"]) and is_equal_approx(l.directional_shadow_max_distance,float(prior["sun_shadow_distance"])) and l.light_cull_mask==int(prior["sun_cull_mask"]) and l.shadow_enabled
	return {"schema":PROFILE,"actual_private_request":requested(),"actual_attempted":attempted,"actual_native_environment_bound":active,"actual_same_original_direct_sun_and_shadow_properties":old_direct_preserved,"actual_original_ambient_color_energy_and_background_retained":active and owner.ambient_light_color==prior["ambient_color"] and is_equal_approx(owner.ambient_light_energy,float(prior["ambient_energy"])) and int(owner.background_mode)==int(prior["background_mode"]) and owner.background_color==prior["background_color"],"actual_ambient_source":int(owner.ambient_light_source) if active else null,"actual_ambient_sky_mix":owner.ambient_light_sky_contribution if active else null,"actual_reflection_source":int(owner.reflected_light_source) if active else null,"actual_radiance_size_property":int(sky.radiance_size) if active else null,"actual_radiance_target_pixels_per_face":64 if active else 0,"actual_radiance_process_property":int(sky.process_mode) if active else null,"actual_shader_sha256":sky_material.shader.code.sha256_text() if active else "","estimated_two_cubemap_full_mip_payload_upper_bytes":RADIANCE_PAYLOAD_UPPER_BYTES,"actual_gpu_cubemap_verified":false,"actual_gpu_pbr_sample_verified":false,"actual_raster_verified":false,"actual_camera_or_model_mutation":false,"actual_reason":reason}
