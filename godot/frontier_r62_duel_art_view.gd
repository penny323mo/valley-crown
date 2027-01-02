extends "res://frontier_v15_civic_crossroads_product_preview_view.gd"
## Standalone native 2P Crossroads duel candidate, fresh-only.
## Existing authoritative battlefield, camera, touch, selection, paid
## command buttons, fog, simulation and AI; no old PCK default changes.
const R235Aim=preload("res://frontier_r235_duel_move_aim.gd")
var r235_aim=R235Aim.new()
var r235_aim_timer:Timer
const DuelEntry=preload("res://frontier_r47_duel_private.gd")
const DuelScope=preload("res://frontier_r62_duel_art_scope.gd")
const DuelSlotFence=preload("res://frontier_r47_duel_slot_fence.gd")
const DuelPause=preload("res://frontier_r47_duel_pause.gd")
const DuelBridge=preload("res://frontier_r62_duel_art_bridge.gd")
const R72HousePlacement=preload("res://frontier_r72_duel_house_placement.gd")
const R67Materials=preload("res://frontier_r67_duel_product_materials.gd")
var duel_product_materials=R67Materials.new()
const R249DuelBow=preload("res://frontier_r249_native_battle_cues.gd")
var r249_duel_bow=R249DuelBow.new()
const R293Woodland=preload("res://frontier_r293_six_woodland.gd")
var r293_duel_woodland=R293Woodland.new()
const R83DetailedKeep=preload("res://frontier_r83_duel_detailed_keep.gd")
var duel_detailed_keep=R83DetailedKeep.new()
const R459Gatecourt=preload("res://frontier_r459_private_duel_gatecourt.gd")
var r459_gatecourt=R459Gatecourt.new()
const R316Worker=preload("res://frontier_r316_six_worker_wool.gd")
var r316_duel_worker=R316Worker.new()
const R87DuelCamera=preload("res://frontier_r87_duel_tactical_camera.gd")
var r87_tactical_camera_receipt:Dictionary={}
const R146Court=preload("res://frontier_r146_duel_organic_court.gd")
var r146_court=R146Court.new()
# R130 private native light rig. Change only the existing physical
# directional sun/environment after exact fresh native battle mount.
# No light, caster, contact geometry, postprocess or terrain shader added.
const R146_LIGHTING_PROFILE="vc-r146-duel-native-directional-depth/1"
var r146_light_sun:DirectionalLight3D
var r146_light_environment:WorldEnvironment
var r146_light_light_prior:Dictionary={}
var r146_light_light_model:int=0
var r146_light_light_reason:="not_attempted"
func _r146_light_reset_lighting():
	r146_light_sun=null;r146_light_environment=null;r146_light_light_prior.clear();r146_light_light_model=0;r146_light_light_reason="not_attempted"
func _r146_light_sample_lighting(sun:DirectionalLight3D,holder:WorldEnvironment)->Dictionary:
	if not is_instance_valid(sun) or not is_instance_valid(holder) or holder.environment==null:return {}
	var env:Environment=holder.environment
	var euler:Vector3=sun.rotation_degrees
	return {"ambient_source":int(env.ambient_light_source),"ambient_color":[env.ambient_light_color.r,env.ambient_light_color.g,env.ambient_light_color.b],"ambient_energy":env.ambient_light_energy,"sun_rotation_degrees":[euler.x,euler.y,euler.z],"sun_color":[sun.light_color.r,sun.light_color.g,sun.light_color.b],"sun_energy":sun.light_energy,"actual_shadow_enabled":sun.shadow_enabled,"shadow_mode":int(sun.directional_shadow_mode),"shadow_max_distance":sun.directional_shadow_max_distance,"shadow_split_1":sun.directional_shadow_split_1,"shadow_blend_splits":sun.directional_shadow_blend_splits,"shadow_fade_start":sun.directional_shadow_fade_start,"shadow_bias":sun.shadow_bias,"shadow_normal_bias":sun.shadow_normal_bias,"shadow_blur":sun.shadow_blur,"shadow_opacity":sun.shadow_opacity,"light_cull_mask":sun.light_cull_mask}
func _r146_light_apply_lighting()->void:
	if not DuelScope.active_view(self) or staff_overview or not is_instance_valid(world) or not is_instance_valid(camera):r146_light_light_reason="scope_held";return
	var lights:Array[DirectionalLight3D]=[]
	var envs:Array[WorldEnvironment]=[]
	for child:Node in world.get_children():
		if child is DirectionalLight3D:lights.append(child as DirectionalLight3D)
		elif child is WorldEnvironment:envs.append(child as WorldEnvironment)
	if lights.size()!=1 or envs.size()!=1:r146_light_light_reason="actual_single_original_light_environment_unavailable";return
	var sun:DirectionalLight3D=lights[0]
	var holder:WorldEnvironment=envs[0]
	var env:Environment=holder.environment
	if env==null or env.ambient_light_source!=Environment.AMBIENT_SOURCE_COLOR or not env.ambient_light_color.is_equal_approx(Color("#bcb8a6")) or not is_equal_approx(env.ambient_light_energy,.64) or not sun.rotation_degrees.is_equal_approx(Vector3(-55.,-33.,0.)) or not sun.light_color.is_equal_approx(Color.WHITE) or not is_equal_approx(sun.light_energy,1.03) or not sun.shadow_enabled or sun.directional_shadow_mode!=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS or not is_equal_approx(sun.directional_shadow_max_distance,100.):
		r146_light_light_reason="exact_original_native_light_held";return
	# Camera looking 45 degrees down; near opening ground depth 43–62 m.
	# The old sun projects behind the castle. Same single real light now
	# comes across the visible scene for legible lateral cast shadows.
	r146_light_light_prior=_r146_light_sample_lighting(sun,holder)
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
	if sun.light_cull_mask!=old_mask:r146_light_light_reason="actual_cull_mask_changed";return
	r146_light_sun=sun;r146_light_environment=holder;r146_light_light_model=sim.get_instance_id();r146_light_light_reason=""
func _r146_light_current_lighting_receipt()->Dictionary:
	var known:bool=DuelScope.active_view(self) and sim.get_instance_id()==r146_light_light_model and is_instance_valid(r146_light_sun) and is_instance_valid(r146_light_environment) and r146_light_sun.get_parent()==world and r146_light_environment.get_parent()==world
	var actual:Dictionary=_r146_light_sample_lighting(r146_light_sun,r146_light_environment) if known else {}
	var active:bool=known and not actual.is_empty() and r146_light_sun.shadow_enabled and r146_light_sun.rotation_degrees.is_equal_approx(Vector3(-47.,40.,0.)) and r146_light_sun.light_color.is_equal_approx(Color("#ffe5c9")) and is_equal_approx(r146_light_sun.light_energy,1.15) and r146_light_environment.environment.ambient_light_color.is_equal_approx(Color("#b8c1c6")) and is_equal_approx(r146_light_environment.environment.ambient_light_energy,.49) and r146_light_sun.directional_shadow_mode==DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS and is_equal_approx(r146_light_sun.directional_shadow_split_1,.36) and is_equal_approx(r146_light_sun.directional_shadow_max_distance,float(r146_light_light_prior.get("shadow_max_distance",-1.))) and r146_light_sun.light_cull_mask==int(r146_light_light_prior.get("light_cull_mask",-1))
	var screen_shadow:Array=[]
	if active and is_instance_valid(camera):
		var ray:Vector3=-r146_light_sun.global_transform.basis.z.normalized()
		if ray.y<-.001:
			var offset:=ray/(-ray.y);offset.y=0.
			var center:Vector3=focus
			var shadow_delta:Vector2=camera.unproject_position(center+offset)-camera.unproject_position(center)
			screen_shadow=[shadow_delta.x,shadow_delta.y]
	return {"schema":R146_LIGHTING_PROFILE,"actual_current_light_properties_bound":active,"actual_live_light":actual,"actual_prior_light":r146_light_light_prior.duplicate(true),"actual_model_instance":str(r146_light_light_model) if known else null,"actual_ground_shadow_projection_per_world_height_logical_px":screen_shadow,"actual_projection_only_not_raster":true,"reason":r146_light_light_reason,"added_light_count":0,"changed_native_visibility_or_caster_set":false,"actual_raster_verified":false,"physical_phone_verified":false}


const R239DuelFieldHUD=preload("res://frontier_r239_duel_field_hud.gd")
var r239_duel_hud
const SelectedPaidQueue=preload("res://frontier_r147_native_paid_work_cues.gd")
var selected_paid_queue=SelectedPaidQueue.new()
func _r102_reflow():
	if r239_duel_hud!=null and r239_duel_hud.active(self):r239_duel_hud.reflow(self)
	else:super._r102_reflow()

var title_new:Button
var session_seed:=2
var duel_render_bridge
var web_readback_timer:Timer
var last_start:Dictionary={}
var save_busy:bool=false
var pocket_busy:bool:
	get:return false

func _ready():
	realm_save_flow=DuelSlotFence.new()
	super._ready()
	# Native canvas is still the only presentation/input owner.
	if OS.has_feature("web"):
		web_readback_timer=Timer.new()
		web_readback_timer.wait_time=.5
		web_readback_timer.timeout.connect(_publish_web_readback)
		add_child(web_readback_timer)
		web_readback_timer.start()
		r235_aim_timer=Timer.new()
		r235_aim_timer.wait_time=.18
		r235_aim_timer.timeout.connect(_r235_publish_aim)
		add_child(r235_aim_timer);r235_aim_timer.start()

func _lab_scope()->bool:
	return lab_ready and lab_wide and lab_count==2 and DuelScope.model(sim) and realm_difficulty=="normal"

# Exact fresh private duel only; the shared minimap gesture changes no
# selection, fog, game command or model. Do not gate on world aim: the
# expanded native tactical map is a deliberate separate GUI modal.
func r455_duel_web_minimap_scope()->bool:
	if not OS.has_feature("web") or OS.get_cmdline_user_args()!=PackedStringArray(["--vc-four-startup-memory-probe"]) or not is_inside_tree() or get_tree().current_scene!=self or not DuelScope.active_view(self):return false
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return is_instance_valid(router) and router.get_script()!=null and router.get_script().resource_path=="res://frontier_r121_native_match_router.gd" and not router.pending and router.current_count==2

func exact_open_pad_fallback_active()->bool:return _lab_scope() and not staff_overview
func preview_worker_tap_scope()->bool:return exact_open_pad_fallback_active()
# R247: exact duel initial touch only, live rendered body bounds. Preserve
# original strict pick and context priority; a forgiving hit never uses a
# browser aim ID or old projection as the authority.
func r247_worker_body_projection(id:int)->Dictionary:
	if not r84_own_worker(id):return {}
	var actor:Node3D=units[id]
	var rig:Node3D=actor.get_meta("rig_mesh",null)
	if not is_instance_valid(rig):return {}
	var body:MeshInstance3D
	var height:float=0.
	for node:Node in rig.find_children("*","MeshInstance3D",true,false):
		var mesh_node:=node as MeshInstance3D
		if not is_instance_valid(mesh_node) or not mesh_node.is_visible_in_tree() or mesh_node.mesh==null or mesh_node.skin==null:continue
		var h:float=mesh_node.get_aabb().size.y*mesh_node.global_transform.basis.y.length()
		if h>height:height=h;body=mesh_node
	if body==null or height<=.2:return {}
	var box:AABB=body.get_aabb()
	var rect:=Rect2();var filled:bool=false
	for i:int in 8:
		var world_at:Vector3=body.global_transform*box.get_endpoint(i)
		if camera.is_position_behind(world_at):return {}
		var at:Vector2=camera.unproject_position(world_at)
		if not filled:rect=Rect2(at,Vector2.ZERO);filled=true
		else:rect=rect.expand(at)
	if not filled or rect.size.y<8. or rect.size.y>90. or rect.size.x<1. or rect.size.x>rect.size.y*1.8:return {}
	var anchor:Vector2=camera.unproject_position(actor.position+Vector3.UP*.52)
	var padding:float=clampf(rect.size.y*.20,3.,7.)
	var max_radius:float=clampf(rect.size.y*.68,10.,22.)
	return {"actor":id,"point":[anchor.x,anchor.y],"actual_body_rest_projected_rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"actual_body_projected_height":rect.size.y,"actual_forgiving_padding":padding,"actual_anchor_radius":max_radius,"actual_source_skin_bound":true,"actual_animated_pixel_mask":false}

func r247_first_pick(screen:Vector2)->Dictionary:
	var strict:int=super.preview_worker_tap_direct_id(screen)
	var result:Dictionary={"actor":strict,"hit_kind":"native_original_direct" if strict>=0 else "none","reason":"","actual_body":{}}
	if strict>=0:
		if r84_own_worker(strict):result.actual_body=r247_worker_body_projection(strict)
		return result
	if not preview_first_worker_tap_active():result.reason="not_initial_duel_scope";return result
	if not preview_worker_tap_clear_ground(screen):result.reason="native_structure_priority";return result
	for row:Variant in _web72_exclusions():
		if Rect2(row[0],row[1],row[2],row[3]).has_point(screen):result.reason="native_gui_priority";return result
	var cell:Vector2i=cell_at(ground_on_screen(screen))
	# Existing resource/body and satellite click owners retain priority for
	# a forgiving hit. Exact original direct hit above was not altered.
	if ResourceInspection.pick(self,cell,screen)>=0 or SatelliteFieldArt.pick(self,cell)>=0:
		result.reason="native_resource_or_satellite_priority";return result
	for i:int in sim.outposts.size():
		var flag:Dictionary=sim.outposts[i]
		if not visible_now(flag.pos) or not sim._visible(seat,flag.pos):continue
		if sim.map.distance(cell-flag.pos)<=2 or (flags.has(i) and screen.distance_to(camera.unproject_position(flags[i].position))<=14.):
			result.reason="native_flag_priority";return result
	var hits:Array[Dictionary]=[]
	for id:int in sim.players[seat].worker_ids:
		var body:Dictionary=r247_worker_body_projection(id)
		if body.is_empty():continue
		var r:Array=body.actual_body_rest_projected_rect
		var rect:=Rect2(r[0],r[1],r[2],r[3])
		var at:=Vector2(body.point[0],body.point[1])
		if rect.grow(body.actual_forgiving_padding).has_point(screen) and at.distance_to(screen)<=body.actual_anchor_radius:hits.append(body)
	if hits.size()!=1:result.reason="no_unique_current_body" if hits.is_empty() else "ambiguous_current_own_body";return result
	var target:Dictionary=hits[0]
	# Any other current visible actor near the finger makes expanded
	# selection ambiguous. Never expose foreign actor identity.
	for a:Dictionary in sim.people.values():
		if a.id==target.actor or a.hp<=0. or not visible_now(a.pos) or not sim._visible(seat,a.pos) or not units.has(a.id) or not units[a.id].visible:continue
		var w:Vector3=units[a.id].position+Vector3.UP*.52
		if not camera.is_position_behind(w) and camera.unproject_position(w).distance_to(screen)<=22.:
			result.reason="ambiguous_other_current_actor";return result
	result.actor=target.actor;result.hit_kind="native_current_body_bounded";result.actual_body=target
	return result

func preview_worker_tap_direct_id(screen:Vector2)->int:
	if not preview_first_worker_tap_active():return super.preview_worker_tap_direct_id(screen)
	return r247_first_pick(screen).actor

# Exact current native press ownership, private normal 1v1 Web only.
# The existing touch.finish discriminator still owns tap/drag/cancel and
# raw second-finger suppression. The legacy forgiving body path is unchanged.
const R247_EXACT_PRESS_MAX_MS:=1500
var r247_exact_press_release_receipt:Dictionary={}

func _r247_exact_press_scope()->bool:
	if not OS.has_feature("web") or OS.get_cmdline_user_args()!=PackedStringArray(["--vc-four-startup-memory-probe"]) or not DuelScope.active_view(self) or get_tree().current_scene!=self:return false
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return is_instance_valid(router) and not router.pending and router.current_count==2 and preview_first_worker_tap_active()

func preview_worker_tap_begin(index:int,screen:Vector2):
	super.preview_worker_tap_begin(index,screen)
	if preview_worker_tap.is_empty() or not _r247_exact_press_scope() or r_touch_raw_ids.size()!=1 or not r_touch_raw_ids.has(index):return
	var id:int=preview_worker_tap.worker
	# The actual inherited strict native body-center hit must agree at
	# DOWN. Neither previously published aim ID nor forgiving-body-only
	# hit qualifies for the new capture.
	if super.preview_worker_tap_direct_id(screen)!=id or not r84_own_worker(id):return
	if _web72_exclusions().any(func(r):return Rect2(r[0],r[1],r[2],r[3]).has_point(screen)):return
	var router:Node=get_node("/root/R121NativeMatchRouter")
	preview_worker_tap["r247_exact_live_press"]=true
	preview_worker_tap["r247_press_screen"]=screen
	preview_worker_tap["r247_press_route_epoch"]=router.r122_route_epoch

func preview_worker_tap_release(index:int,screen:Vector2)->bool:
	r247_exact_press_release_receipt.clear()
	if preview_worker_tap.get("r247_exact_live_press",false):
		var intent:Dictionary=preview_worker_tap.duplicate()
		preview_worker_tap.clear()
		# Invalid capture consumes this tap. It must never retarget a
		# different worker or convert an old press into gather/move.
		if not _r247_exact_press_scope() or index!=intent.index or sim.get_instance_id()!=intent.match or not touch.positions.is_empty() or not r_touch_raw_ids.is_empty():return true
		var router:Node=get_node("/root/R121NativeMatchRouter")
		if router.r122_route_epoch!=intent.r247_press_route_epoch:return true
		if camera.global_transform!=intent.camera or camera.size!=intent.zoom or get_viewport().get_visible_rect()!=intent.viewport or get_viewport().get_stretch_transform()!=intent.stretch:return true
		if screen.distance_to(intent.r247_press_screen)*maxf(.01,gesture_pixel_scale())>=12.:return true
		if not preview_worker_tap_clear_ground(screen) or _web72_exclusions().any(func(r):return Rect2(r[0],r[1],r[2],r[3]).has_point(screen)):return true
		var elapsed:int=Time.get_ticks_msec()-int(intent.ms)
		var ticks:int=sim.ticks-int(intent.tick)
		if elapsed<0 or elapsed>R247_EXACT_PRESS_MAX_MS or ticks<0 or ticks>PREVIEW_WORKER_TAP_MAX_TICKS:return true
		var id:int=intent.worker
		if not r84_own_worker(id):return true
		var worker:Dictionary=sim._actor(seat,id,true)
		var node:Node3D=units[id]
		if not node.is_visible_in_tree() or node.position.distance_to(intent.root)>PREVIEW_WORKER_TAP_MAX_WORLD:return true
		var current:Vector3=node.position+Vector3.UP*.52
		if camera.is_position_behind(current) or not get_viewport().get_visible_rect().has_point(camera.unproject_position(current)):return true
		# Selection-only completion of the real live DOWN. The actor may
		# now have moved off the finger; no fresh release hit is claimed.
		var release_direct_matches:bool=super.preview_worker_tap_direct_id(screen)==id
		var displacement:float=node.position.distance_to(intent.root)
		var bank:Array=sim.bank(seat)
		var actor_before:Dictionary=worker.duplicate(true)
		depot_abandon_confirm=false
		clear_resource_inspection()
		if placement_ui_active():placement_ui_feedback.clear()
		selected_facility=-1
		selected=id
		selected_group.clear()
		status="已選取 %s #%d" % [unit_name(worker.kind),id]
		compact_grid_after_selection()
		r247_exact_press_release_receipt={"actual_exact_live_press_capture":true,"actual_native_selection_completed":picked_units()==[id],"actor":id,"model_instance":str(sim.get_instance_id()),"route_epoch":router.r122_route_epoch,"index":index,"press_tick":intent.tick,"release_tick":sim.ticks,"actual_elapsed_ms":elapsed,"actual_tick_span":ticks,"press_point":[intent.r247_press_screen.x,intent.r247_press_screen.y],"release_point":[screen.x,screen.y],"actual_same_native_press_owner":true,"actual_current_own_visible_at_release":true,"actual_unchanged_actor":sim._actor(seat,id,true)==actor_before,"actual_unchanged_bank":sim.bank(seat)==bank,"actual_selection_only":true,"actual_fresh_release_hit_claimed":false,"actual_original_direct_release_matches_captured":release_direct_matches,"actual_world_displacement":displacement}
		return true
	# Historical forgiving body/legacy fallback is unchanged.
	if not preview_worker_tap.is_empty() and preview_first_worker_tap_active():
		var expected:int=preview_worker_tap.get("worker",-1)
		if preview_worker_tap_direct_id(screen)!=expected:
			preview_worker_tap.clear()
			return true
	return super.preview_worker_tap_release(index,screen)

func r98_native_first_touch_strict_actor()->bool:
	# If no current direct/body capture, suppress unrelated inherited
	# broad 22px open-ground actor fallback on this exact first tap only.
	return preview_first_worker_tap_active()


func _show_lab_menu():
	_native_foundation_touch_hide()
	selected_paid_queue.reset()
	r239_duel_hud=null
	r87_tactical_camera_receipt.clear()
	r84_clear_observation()
	web72_paid_event.clear()
	duel_product_materials.reset()
	_r62_release_landscape()
	set_process(false)
	lab_ready=false;title_active=true;lab_count=0;lab_wide=false;lab_new_pending=false;transition_pending=false
	if sim!=null and sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
	if is_instance_valid(world):
		remove_child(world);world.queue_free()
	for level in get_children():
		if level is CanvasLayer:
			remove_child(level);level.queue_free()
	world=null;pause_ui=null;debrief=null;bots=null;title_screen=null
	lab_menu=CanvasLayer.new();lab_menu.name="CrossroadsDuelPrivateTitle";add_child(lab_menu)
	var bg:=ColorRect.new();bg.color=Color("#16251c");lab_menu.add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var center:=CenterContainer.new();bg.add_child(center);center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var column:=VBoxContainer.new();center.add_child(column);column.add_theme_constant_override("separation",16)
	var heading:=Label.new();locale.label(heading,"title");heading.text="霧谷王旗｜雙雄三路爭霸";heading.add_theme_font_size_override("font_size",36);heading.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;column.add_child(heading)
	var detail:=Label.new();locale.label(detail);detail.text="雙人戰場 · 1 對 1\n獨立新戰場，暫不提供儲存或續局";detail.add_theme_font_size_override("font_size",25);detail.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;column.add_child(detail)
	title_new=Button.new();title_new.name="NewCrossroadsDuelTwo";title_new.text="開始雙人木材前線";locale.button(title_new);title_new.custom_minimum_size=Vector2(340,100);title_new.add_theme_font_size_override("font_size",28);column.add_child(title_new)
	title_new.pressed.connect(request_lab_new.bind(2,true))
	lab_status=Label.new();locale.label(lab_status);lab_status.text="兩邊資源及開局土地相同｜本次不儲存";lab_status.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;column.add_child(lab_status)

func start_lab(count:int,wide:bool)->bool:
	if count!=2 or not wide or not title_active or transition_pending:return false
	var r:=DuelEntry.start(DuelScope.PRESET,count,session_seed)
	last_start={"entry":r.get("ok",false),"error":r.get("error",""),"controller":DuelScope.controller(r.get("model"),r.get("bot")),"precinct":Precinct.ready(),"grand_controls":GrandControls.assets_ready(),"storehouse":StorehouseArt.prepare()}
	if not last_start.entry or not last_start.controller or not last_start.precinct or not last_start.grand_controls or not last_start.storehouse:
		if is_instance_valid(lab_status):lab_status.text="雙人地圖未能建立｜未修改存檔"
		return false
	set_process(false)
	if sim!=null and sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
	sim=r.model;session_seed=r.seed;lab_count=2;lab_wide=true;lab_ready=true;lab_error="";realm_difficulty="normal"
	# Build real view with old controller selection and old save UI disabled.
	enable_bots=false
	var ok:=rebuild_map_view("grand_estates_realm","stronghold")
	last_start["rebuild"]=ok
	if not ok:
		_show_lab_menu();lab_status.text="未能重建雙人戰場";return false
	bots=r.bot;enable_bots=true
	last_start["pause_mount"]=_mount_duel_pause()
	last_start["bound_controller"]=DuelScope.controller(sim,bots)
	last_start["view_scope"]=DuelScope.active_view(self)
	last_start["no_legacy_save_button"]=is_instance_valid(pause_ui) and not is_instance_valid(pause_ui.save_button)
	if not last_start.pause_mount or not last_start.bound_controller or not last_start.view_scope or not last_start.no_legacy_save_button:
		_show_lab_menu();lab_status.text="未能建立獨立雙人控制器";return false
	if is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="雙人｜手動新增存檔及核驗續玩" if r_native_duel_save_mode() else "雙人木材前線｜本次不儲存"
	r239_duel_hud=R239DuelFieldHUD.new()
	if not r239_duel_hud.mount(self):r239_duel_hud=null
	last_start["r239_duel_field_hud"]=r239_duel_hud!=null
	duel_detailed_keep.refresh(self)
	last_start["duel_art_mounted"]=r62_refresh_actual_landscape()
	duel_product_materials.refresh(self)
	# One native camera plan after actual donor/material/HUD mount.
	r87_tactical_camera_receipt=R87DuelCamera.apply(self,true)
	r146_court.sync(self,DuelScope.active_view(self))
	_r146_light_apply_lighting()
	set_process(true)
	return true

# Preserve existing real pause-button geometry; mount actual no-save
# lifecycle with visible confirmation. No hidden or fabricated commands.
func _mount_duel_pause()->bool:
	if not is_instance_valid(pause_ui):return false
	var old=pause_ui
	var parent:=old.get_parent() as Control
	if parent==null:return false
	var anchors:Array=[old.open_button.anchor_left,old.open_button.anchor_top,old.open_button.anchor_right,old.open_button.anchor_bottom]
	var offsets:Array=[old.open_button.offset_left,old.open_button.offset_top,old.open_button.offset_right,old.open_button.offset_bottom]
	parent.remove_child(old);old.queue_free()
	pause_ui=NativeDuelManualPause.new() if r_native_duel_save_mode() else DuelPause.new()
	pause_ui.mount_fresh(parent,locale,map_panel.back(false),realm_high_quality)
	pause_ui.open_button.anchor_left=anchors[0];pause_ui.open_button.anchor_top=anchors[1];pause_ui.open_button.anchor_right=anchors[2];pause_ui.open_button.anchor_bottom=anchors[3]
	pause_ui.open_button.offset_left=offsets[0];pause_ui.open_button.offset_top=offsets[1];pause_ui.open_button.offset_right=offsets[2];pause_ui.open_button.offset_bottom=offsets[3]
	pause_ui.toggle_requested.connect(toggle_match_pause)
	pause_ui.quality_requested.connect(toggle_realm_render_quality)
	pause_ui.return_requested.connect(_request_duel_title)
	pause_ui.confirm_requested.connect(_confirm_duel_title)
	if pause_ui is NativeDuelManualPause:pause_ui.manual_save_requested.connect(r_native_duel_request_manual_save)
	pause_ui.set_paused(match_paused,false)
	return not is_instance_valid(pause_ui.save_button) and is_instance_valid(pause_ui.find_child("ReturnPocketTitle",true,false))

func _request_duel_title():
	if DuelScope.active_view(self) and match_paused and not save_busy and pause_ui is DuelPause:
		pause_ui.ask("title","返回主選單？未儲存進度不保留；可從雙人核驗本機存檔恢復。" if r_native_duel_save_mode() else "返回主選單？此戰局未提供儲存，進度將不保留。")
func _confirm_duel_title(action:String):
	if action=="title" and DuelScope.active_view(self) and match_paused and not save_busy and pause_ui is DuelPause:
		_finish_duel_title.call_deferred(sim.get_instance_id())
func _finish_duel_title(model_id:int):
	if DuelScope.active_view(self) and match_paused and sim.get_instance_id()==model_id:
		if not _r122_return_to_shared_title():_show_lab_menu()

# Distinct exact 2P native-only observational Web readback. No callbacks,
# command endpoint, external renderer, lease, old host or save transport.
var web72_publish_seq:int=0
var web72_paid_event:Dictionary={}
func _web72_rect(rect:Rect2)->Array:
	return [rect.position.x,rect.position.y,rect.size.x,rect.size.y]
func _web72_clip(c:Control)->Rect2:
	var r:Rect2=c.get_global_rect().intersection(get_viewport().get_visible_rect())
	var parent:Node=c.get_parent()
	while is_instance_valid(parent):
		if parent is Control and parent.clip_contents:r=r.intersection(parent.get_global_rect())
		parent=parent.get_parent()
	return r
func _web72_button(b,action:String,rows:Array):
	if not is_instance_valid(b) or not b is Button or not b.is_visible_in_tree() or b.disabled or b.pressed.get_connections().is_empty():return
	var r:Rect2=_web72_clip(b)
	if r.size.x>0. and r.size.y>0.:
		rows.append({"action":action,"name":String(b.name),"rect":_web72_rect(b.get_global_rect()),"clip":_web72_rect(r)})
func _web72_exclusions()->Array:
	var out:Array=[]
	for node:Node in find_children("*","Control",true,false):
		var c:=node as Control
		if not is_instance_valid(c) or not c.is_visible_in_tree() or (c.mouse_filter!=Control.MOUSE_FILTER_STOP and not c is Button):continue
		var r:Rect2=_web72_clip(c)
		if r.size.x>0. and r.size.y>0.:out.append(_web72_rect(r))
	return out
# R80: real selection owns the native construction tray. The inherited
# pocket console deliberately opened only building selection; this duel
# route explicitly opens on a fresh single owned current-visible worker.
# Do not change direct ground commands, gesture arbitration or payment.
func r80_context_worker()->int:
	if not DuelScope.active_view(self) or match_paused or orientation_suspended or debrief!=null or match_menu_open() or expanded_map_open() or sim.winner>=0 or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or selected_facility>=0:return -1
	var ids:Array=picked_units()
	if ids.size()!=1:return -1
	var id:int=ids[0]
	var a:Dictionary=sim._actor(seat,id,true)
	if a.is_empty() or not units.has(id) or not is_instance_valid(units[id]) or not units[id].visible or not visible_now(a.pos) or not sim._visible(seat,a.pos):return -1
	return id

func compact_grid_after_selection():
	super.compact_grid_after_selection()
	if r80_context_worker()<0 or not compact_grid_retract_enabled():return
	deck_category="build"
	compact_grid_want_open=true
	# Only presentation intent on this explicit freshly selected worker.
	# Existing GrandControls.refresh still owns actual visibility/enabled
	# tests, affordability, build action, cancel and exact resource debit.
	if grand_controls!=null:grand_controls.fold_open=true

func compact_grid_present():
	super.compact_grid_present()
	if not DuelScope.active_view(self) or not is_instance_valid(compact_grid_reopen):return
	# Manual close remains possible and is not undone on refresh. The
	# existing reopen button always identifies the active command context.
	compact_grid_reopen.text=("建造 +" if deck_category=="build" else ("軍事 +" if deck_category=="train" else "資源 +")) if r80_context_worker()>=0 else "指令 +"
	compact_grid_reopen.tooltip_text="開啟目前選取單位的原生指令"

func _web80_deck_state(b)->Dictionary:
	if not is_instance_valid(b) or not b is Button:return {"exists":false}
	var r:Rect2=_web72_clip(b)
	return {"exists":true,"name":String(b.name),"caption":b.text,"visible_in_tree":b.is_visible_in_tree(),"disabled":b.disabled,"clip":_web72_rect(r),"callback_count":b.pressed.get_connections().size()}

# R84 read-only native touch timing and rendered worker pose observation.
# No browser command bridge, no pointer injection, no wider actor hit
# radius, no selection/order writes. Actual inherited input runs once.
var r84_pose:Dictionary={}
var r84_pose_signature:Array=[]
var r84_touch_trace:Array[Dictionary]=[]
var r84_pose_model_id:int=0
func r84_clear_observation():
	r235_aim.reset()
	r84_pose.clear();r84_pose_signature.clear();r84_touch_trace.clear();r84_pose_model_id=0
func r84_sample_actual_pose():
	if not DuelScope.active_view(self):return
	var signature:Array=[sim.get_instance_id(),camera.global_transform,camera.size,get_viewport().get_visible_rect(),get_viewport().get_stretch_transform()]
	if r84_pose_signature!=signature:
		r84_pose.clear();r84_pose_signature=signature
	if r84_pose_model_id!=sim.get_instance_id():
		r84_touch_trace.clear();r84_pose_model_id=sim.get_instance_id()
	var present:Dictionary={}
	var now:int=Time.get_ticks_msec()
	for id:int in sim.players[seat].worker_ids:
		var a:Dictionary=sim._actor(seat,id,true)
		if a.is_empty() or not units.has(id) or not is_instance_valid(units[id]) or not units[id].visible or not visible_now(a.pos) or not sim._visible(seat,a.pos):continue
		var world_at:Vector3=units[id].position+Vector3.UP*.52
		if camera.is_position_behind(world_at):continue
		var at:Vector2=camera.unproject_position(world_at)
		var old:Dictionary=r84_pose.get(id,{})
		var stable_since:int=now
		# Compare to a fixed stationary anchor, not only the last frame;
		# accumulating slow motion may not masquerade as stationary.
		if not old.is_empty() and at.distance_to(old.anchor)<=.5:stable_since=old.since
		present[id]={"anchor":old.anchor if stable_since!=now and not old.is_empty() else at,"since":stable_since,"at":at,"tick":sim.ticks,"frame":Engine.get_process_frames(),"sample_ms":now}
	r84_pose=present
func r84_own_worker(id:int)->bool:
	if id<0 or not DuelScope.active_view(self):return false
	var a:Dictionary=sim._actor(seat,id,true)
	return not a.is_empty() and units.has(id) and is_instance_valid(units[id]) and units[id].visible and visible_now(a.pos) and sim._visible(seat,a.pos)
func _native_foundation_route()->bool:return DuelScope.active_view(self)
func _native_foundation_hud():return r239_duel_hud
func _native_foundation_reason(kind:String,center:Vector2i,ids:Array)->String:return str(_r305_open_build_reason(kind,center,ids).get("detail",""))

func _input(event:InputEvent):
	super._input(event)
	# Existing raw touch lifecycle runs first, including GUI-consumed
	# fingers. This exact private HUD only records whether its original
	# real button gesture gained a second finger or was canceled.
	if OS.has_feature("web") and event is InputEventScreenTouch and event.device!=InputEvent.DEVICE_ID_EMULATION and r239_duel_hud!=null and r239_duel_hud.active(self):
		r239_duel_hud.observe_private_duel_worker_raw(event)

func _unhandled_input(event:InputEvent):
	if not event is InputEventScreenTouch or event.device==InputEvent.DEVICE_ID_EMULATION or not DuelScope.active_view(self):
		super._unhandled_input(event);return
	# The actual routed native event (not DOM pointer position). Scope is
	# own current-visible data only. No hidden/foreign actor ID disclosed.
	var screen:Vector2=event.position
	var before:Array=picked_units().duplicate()
	var eligible:bool=preview_first_worker_tap_active()
	var clear:bool=preview_worker_tap_clear_ground(screen) if eligible else false
	var closest:int=preview_worker_tap_direct_id(screen) if eligible and clear else -1
	var candidate:int=closest if r84_own_worker(closest) else -1
	var prior_intent:int=int(preview_worker_tap.get("worker",-1))
	var before_tick:int=sim.ticks
	var now:int=Time.get_ticks_msec()
	var point_row:Dictionary={}
	if candidate>=0:
		var world_at:Vector3=units[candidate].position+Vector3.UP*.52
		var at:Vector2=camera.unproject_position(world_at)
		point_row={"actor":candidate,"point":[at.x,at.y],"offset_px":at.distance_to(screen)}
	var intent_before:int=prior_intent if r84_own_worker(prior_intent) else -1
	var r235_event:Dictionary=r235_aim.before_event(self,event)
	r247_exact_press_release_receipt.clear()
	super._unhandled_input(event)
	r235_aim.after_event(self,r235_event)
	if OS.has_feature("web"):_r235_publish_aim()
	var after:Array=picked_units().duplicate() if DuelScope.active_view(self) else []
	var captured:int=int(preview_worker_tap.get("worker",-1))
	r84_touch_trace.append({"index":event.index,"down":event.pressed,"canceled":event.canceled,"screen":[screen.x,screen.y],"actual_model":sim.get_instance_id(),"native_tick_before":before_tick,"native_tick_after":sim.ticks,"native_ms":now,"readback_sequence":web72_publish_seq,"first_pick_eligible":eligible,"first_pick_clear_ground_sampled":eligible,"clear_ground":clear,"own_direct_candidate":point_row,"owned_intent_before":intent_before,"owned_intent_after":captured if r84_own_worker(captured) else -1,"picked_before":before,"picked_after":after,"pending_after":pending})
	if r84_touch_trace.size()>16:r84_touch_trace.pop_front()
func _r235_publish_aim():
	if not OS.has_feature("web"):return
	var row:Dictionary=r235_aim.snapshot(self)
	JavaScriptBridge.eval("window.ValleyCrownR247DuelAim=Object.assign("+JSON.stringify(row)+",{published_browser_ms:performance.now()})",true)
func _publish_web_readback():
	if not OS.has_feature("web"):return
	var vp:Rect2=get_viewport().get_visible_rect()
	var active:bool=DuelScope.active_view(self)
	var rows:Array=[]
	if title_active:_web72_button(title_new,"new_duel",rows)
	var input_ready:bool=active and not match_paused and not orientation_suspended and debrief==null and not match_menu_open() and not expanded_map_open() and sim.winner<0
	web72_publish_seq+=1
	var result:Dictionary={"schema":"vc-r87-duel-native-web-readback/1","private":true,"public":false,"native_canvas_only":true,"renderer_created":false,"native_draw_lease":false,"save_mode":"fresh_only_codec_unqualified","profile":DuelScope.PROFILE,"geometry":DuelScope.GEOMETRY_ID,"model":DuelScope.MODEL_ID,"viewport":[vp.size.x,vp.size.y],"title":title_active,"transition":transition_pending or lab_new_pending,"buttons":rows,"active":active,"model_bound":active,"sequence":web72_publish_seq,"input_allowed":input_ready}
	if active:
		var actors:Array=[]
		var exclusions:Array=_web72_exclusions() if input_ready else []
		for id:int in sim.players[seat].worker_ids:
			var a:Dictionary=sim._actor(seat,id,true)
			if a.is_empty() or not units.has(id) or not units[id].visible or not visible_now(a.pos) or not sim._visible(seat,a.pos):continue
			var world_at:Vector3=units[id].position+Vector3.UP*.52
			if camera.is_position_behind(world_at):continue
			var at:Vector2=camera.unproject_position(world_at)
			if not vp.has_point(at) or exclusions.any(func(r):return Rect2(r[0],r[1],r[2],r[3]).has_point(at)):continue
			if preview_worker_tap_direct_id(at)!=id or not preview_worker_tap_clear_ground(at):continue
			var recent:Dictionary=r84_pose.get(id,{})
			var stable:int=0
			if not recent.is_empty() and recent.tick==sim.ticks and recent.at.distance_to(at)<=.5:
				stable=maxi(0,int(recent.sample_ms)-int(recent.since))
			actors.append({"id":id,"point":[at.x,at.y],"kind":"worker","cargo":a.cargo,"mode":a.mode,"actual_render_pose_stable_ms":stable,"actual_model_tick":sim.ticks,"native_classifier_direct_id":id})
		var actual_house:Button
		if grand_controls!=null:
			var i:int=grand_controls.actions.find("grand_house")
			if i>=0 and i<grand_controls.buttons.size():actual_house=grand_controls.buttons[i]
		if input_ready:
			_web72_button(compact_grid_reopen,"deck_open",rows)
			_web72_button(compact_grid_close,"deck_close",rows)
			_web72_button(deck_build_tab,"build_tab",rows)
			_web72_button(deck_train_tab,"train_tab",rows)
			_web72_button(deck_economy_tab,"economy_tab",rows)
			_web72_button(actual_house,"grand_house",rows)
			if grand_controls!=null:_web72_button(grand_controls.economy_toggle,"civic_toggle",rows)
		if r239_duel_hud!=null and r239_duel_hud.active(self):result["r239_duel_field_hud"]=r239_duel_hud.receipt(self)
		result["native_deck"]={"category":String(deck_category),"want_open":compact_grid_want_open,"actual_grid_visible":is_instance_valid(compact_action_grid) and compact_action_grid.is_visible_in_tree(),"actual_target_row_visible":is_instance_valid(compact_grid_target_row) and compact_grid_target_row.is_visible_in_tree(),"current_worker":r80_context_worker(),"actual_columns":compact_action_grid.columns if is_instance_valid(compact_action_grid) else 0,"deck_open":_web80_deck_state(compact_grid_reopen),"deck_close":_web80_deck_state(compact_grid_close),"build_tab":_web80_deck_state(deck_build_tab),"house":_web80_deck_state(actual_house)}
		var sites:Array=[]
		for id:int in sim.sites.size():
			var s:Dictionary=sim.sites[id]
			if s.owner!=seat or s.kind!="housing" or not sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false)).all(func(q):return visible_now(q) and sim._visible(seat,q)):continue
			sites.append({"id":id,"cell":[s.pos.x,s.pos.y],"kind":s.kind,"done":s.done,"hp":s.hp,"remaining":s.remaining,"footprint":sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false)).size()})
		var center:Vector3=Vector3(focus.x,0.,focus.z)
		var cp:Vector2=camera.unproject_position(center)
		var cx:Vector2=camera.unproject_position(center+Vector3.RIGHT*CELL)-cp
		var cz:Vector2=camera.unproject_position(center+Vector3.BACK*CELL)-cp
		var ground:Dictionary={"origin_cell":[center.x/CELL,center.z/CELL],"origin_point":[cp.x,cp.y],"x_axis":[cx.x,cx.y],"z_axis":[cz.x,cz.y]}
		result.merge({"tick":sim.ticks,"seats":sim.players.size(),"width":sim.map.width,"radius":sim.map.radius,"hex":sim.map.hex,"keep_nodes":keep_views.size(),"fog_size":sight_now.size(),"ground":ground,"current_b64":Marshalls.raw_to_base64(sight_now),"world_input_exclusions":exclusions,"own_current_worker_points":actors,"picked":picked_units(),"pending":pending,"bank":sim.bank(seat),"sites":sites,"paid_event":web72_paid_event,"material_bindings":duel_product_materials.receipt(self),"native_detailed_keep":duel_detailed_keep.receipt(self),"r459_private_duel_gatecourt":r459_gatecourt.receipt(self),"r316_native_duel_worker_wool":r316_duel_worker.receipt(self),"r146_native_organic_court":r146_court.receipt(self,DuelScope.active_view(self)),"r146_native_lighting":_r146_light_current_lighting_receipt(),"native_tactical_camera":r87_tactical_camera_receipt.duplicate(true),"actual_native_world_touch_trace":r84_touch_trace,"native_observed_ms":Time.get_ticks_msec(),"mount":last_start},true)
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	if router!=null:result["route_epoch"]=router.r122_route_epoch
	JavaScriptBridge.eval("window.ValleyCrownR87NativeReadback=Object.assign("+JSON.stringify(result)+",{published_browser_ms:performance.now()})",true)

func set_match_paused(paused:bool,background:bool=false):
	super.set_match_paused(paused,background)
	if _lab_scope() and is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="雙人｜手動新增存檔及核驗續玩" if r_native_duel_save_mode() else "雙人木材前線｜本次不儲存"
func return_to_launch_title():
	if _lab_scope() and sim.winner>=0 and not _r122_return_to_shared_title():_show_lab_menu()
# Block all inherited view save/restore entry points, even direct invocation.
func restore_lab_text(_text:String)->bool:return false
func restore_lab_witness(_w,_count:int,_sha:String)->bool:return false
func _mount_regional_verified(_r:Dictionary,_ver:int=0)->bool:return false
func capture_realm_session()->Dictionary:return {"ok":false,"error":"duel_fresh_only"}
func _capture_realm_session_for_save(_tx)->Dictionary:return {"ok":false,"error":"duel_fresh_only"}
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
	selected_paid_queue.reset()
	if OS.has_feature("web"):JavaScriptBridge.eval("delete window.ValleyCrownR235DuelAim;delete window.ValleyCrownR241DuelAim;delete window.ValleyCrownR243DuelAim;delete window.ValleyCrownR247DuelAim;",true)
	_r62_release_landscape()
	if duel_render_bridge!=null:
		duel_render_bridge.dispose();duel_render_bridge=null
	super._exit_tree()


# Exact 197-square regional native mesh, fresh-only. Source producer installs
# actual same shader/ground resources on this scene, never on old R47.
const R62Terrain=preload("res://frontier_r122_duel_product_terrain.gd")
const R62Forecourt=preload("res://frontier_r62_duel_gate_forecourt.gd")
var product_landscape
var r62_landscape_attempted:=false
func draw_ground(town_court:bool=false):
	if not DuelScope.model(sim) or staff_overview:
		super.draw_ground(town_court);return
	terrain_art=R62Terrain.new()
	world.add_child(terrain_art.build(sim.map,CELL,sight_texture,true,true,true,true,true,false,true,true))

func _r62_release_landscape():
	r249_duel_bow.reset()
	_r146_light_reset_lighting();r146_court.reset()
	r293_duel_woodland.reset()
	r316_duel_worker.reset()
	r459_gatecourt.reset()
	duel_detailed_keep.reset()
	if is_instance_valid(product_landscape):product_landscape.restore()
	product_landscape=null;r62_landscape_attempted=false

func r62_refresh_actual_landscape()->bool:
	if not DuelScope.active_view(self) or terrain_art==null or not terrain_art.paid_court_enabled:return false
	if not is_instance_valid(product_landscape):
		if r62_landscape_attempted:return false
		r62_landscape_attempted=true
		var candidate=R62Forecourt.new()
		if not candidate.mount(self):return false
		product_landscape=candidate
	if product_landscape.refresh(self):return true
	product_landscape.restore();product_landscape=null
	return false

func _process(delta:float):
	super._process(delta)
	# Inherited process bypasses refresh on pause/menu/rotation/title.
	# Only the ordinary native Duel cue pipeline is cleared here.
	if r249_duel_bow._default_duel_route(self) and (orientation_suspended or title_active or match_paused or debrief!=null or match_menu_open()):
		r249_duel_bow.tick_duel(self,0.)

func refresh(delta:float):
	super.refresh(delta)
	r249_duel_bow.tick_duel(self,delta)
	selected_paid_queue.tick(self)
	if DuelScope.active_view(self):
		duel_detailed_keep.refresh(self)
		r62_refresh_actual_landscape()
		duel_product_materials.refresh(self)
		r146_court.sync(self,DuelScope.active_view(self))
		r84_sample_actual_pose()
	elif OS.has_feature("web"):
		if is_instance_valid(r459_gatecourt.visual):r459_gatecourt.retire()
	else:
		# Clear authored visual holders immediately when exact native view is lost.
		r293_duel_woodland.refresh(self,true)
	# Always allow immediate scope-loss restoration, while upload jobs
	# run only on the exact active duel admitted by the controller.
	r316_duel_worker.tick(self)

## Actual touch/click still reaches the existing authoritative point handler.
## Just refine the visible rejection reason for this exact 2P housing route.
# Exact R242 user-only single-worker command, after all normal context
# priorities. Multi-select, building, AI and emergency orders unchanged.
# In the exact current native route, an active military squad tapping known
# walkable empty ground must not attack solely because a hostile rig's
# 22px center halo overlaps it. Preserve the strict direct radius, the
# actual conservative rendered rig+equipment bounds plus a 3px margin.
# Unknown geometry, context structures, workers, unseen cells and Web stay
# with the old behavior. The base dispatch still owns actual attack/move.
func hostile_context_forgiving_hit(id:int,screen:Vector2,cell:Vector2i)->bool:
	if OS.has_feature("web") or not DuelScope.active_view(self) or get_tree().current_scene!=self or not is_processing_unhandled_input() or get_viewport().gui_disable_input or get_viewport().disable_3d:return true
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

# The inherited final blank-ground dispatch already protects all
# actual actor/facility/keep/tower/resource/flag target picks. Duel lacked
# an override and deselected a production hall on a legitimate empty tap.
# Exact native Duel only; retain old explicit rally mode and every original
# input/placement/formation/paid training rule. No new model or saved state.
func _native_duel_direct_rally_eligible()->bool:
	if OS.has_feature("web") or not DuelScope.active_view(self) or get_tree().current_scene!=self or not is_processing_unhandled_input() or get_viewport().gui_disable_input or get_viewport().disable_3d:return false
	if match_paused or orientation_suspended or transition_pending or match_menu_open() or expanded_map_open() or debrief!=null or not pending.is_empty() or rally_mode or construction_retreat_actor>=0:return false
	if selected>=0 or not selected_group.is_empty() or not picked_units().is_empty() or selected_resource>=0 or selected_facility<0 or selected_facility>=sim.sites.size():return false
	var site:Dictionary=sim.sites[selected_facility]
	if site.owner!=seat or site.kind not in ["barracks","stable"] or not site.done or site.get("hp",0.)<=0. or not sim.can_edit_rally(seat,selected_facility):return false
	if not visible_now(site.pos) or not sim._visible(seat,site.pos) or not facilities.has(selected_facility):return false
	var footprint:Array[Vector2i]=sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
	if footprint.is_empty() or not footprint.all(func(c):return visible_now(c) and sim._visible(seat,c)):return false
	var node:Node3D=facilities[selected_facility].get("model") as Node3D
	return is_instance_valid(node) and node.is_visible_in_tree()

func select_facility(picked:int)->bool:
	var ok:bool=super.select_facility(picked)
	if ok and _native_duel_direct_rally_eligible():
		status="已選%s｜點空地設定新兵集合點。" % facility_name(sim.sites[selected_facility].kind)
	return ok

func direct_production_rally_from_blank(screen:Vector2,cell:Vector2i)->bool:
	# Called exclusively by the real final native no-target branch at
	# actual tap/click. Never handle DOWN/drag/pinch, actor/stock picks or
	# alter existing queued production; native set_rally owns legality.
	if not _native_duel_direct_rally_eligible() or not touch.positions.is_empty():return false
	if not get_viewport().get_visible_rect().has_point(screen) or sim.map.distance(cell)>=sim.map.radius or not visible_now(cell) or not sim._visible(seat,cell):return false
	if not sim._free(cell) or int(sim.map.stock_cover.get(sim.map.index(cell),0))>0 or sim.live_flag_stock_at(cell):return false
	for i:int in sim.outposts.size():
		var flag:Dictionary=sim.outposts[i]
		if not visible_now(flag.pos) or not sim._visible(seat,flag.pos):continue
		if sim.map.distance(cell-flag.pos)<=2:return false
		if flags.has(i):
			var marker:Node3D=flags[i] as Node3D
			if is_instance_valid(marker) and marker.is_visible_in_tree() and screen.distance_to(camera.unproject_position(marker.position))<=14.:return false
	# This single original authoritative API applies existing current
	# route reachability, native ownership, sight and exact paid unit
	# deployment semantics. No resource, queue, actor or site mutation
	# here other than the original accepted rally marker.
	if not sim.set_rally(seat,selected_facility,cell):return false
	status="已設新兵集合點｜點空地可更改。"
	compact_grid_after_order()
	return true

func r242_manual_loaded_ground_move(screen:Vector2,cell:Vector2i)->bool:
	if not DuelScope.active_view(self) or match_paused or orientation_suspended or match_menu_open() or expanded_map_open() or debrief!=null or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or selected_facility>=0:return false
	var ids:Array=picked_units()
	if ids.size()!=1 or not visible_now(cell) or not preview_worker_tap_clear_ground(screen):return false
	# Flags have their original independent projection and cell priority.
	for i:int in sim.outposts.size():
		var f:Dictionary=sim.outposts[i]
		if not visible_now(f.pos):continue
		if sim.map.distance(cell-f.pos)<=2 or (flags.has(i) and screen.distance_to(camera.unproject_position(flags[i].position))<=14.):return false
	var id:int=ids[0]
	if not sim.r242_loaded_worker_eligible(seat,id) or not units.has(id) or not units[id].visible:return false
	if not sim.r242_manual_loaded_ground_move(seat,id,cell):return false
	if practice_guide!=null:practice_guide.note_move(id)
	return true

# Idempotent contextual harvesting only after an actual same-source
# settled native worker is already earning load time. Retargeting,
# interrupted/path-blocked work, cargo delivery and other roles retain
# the original model gather API. No AI/model/resource rule is changed.
var repeated_home_work:int=0
var newly_issued_gather:int=0
func _preserve_repeated_home_work(id:int,node:int)->bool:
	if not DuelScope.active_view(self) or match_paused or orientation_suspended or transition_pending or match_menu_open() or expanded_map_open() or debrief!=null or staff_overview or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or not sim._can_order(seat):return false
	if get_viewport().disable_3d or get_viewport().gui_disable_input:return false
	if OS.has_feature("web") or get_tree().current_scene!=self or not is_processing_unhandled_input():return false
	var a:Dictionary=sim._actor(seat,id,true)
	if a.is_empty() or a.mode!="gather" or a.job!=node or a.phase!="seek" or a.cargo!=0 or a.pos!=a.goal or not is_finite(float(a.work)) or a.work<=0.:return false
	if node<0 or node>=sim.stock.size() or node not in sim.players[seat].stocks:return false
	var target:Dictionary=sim.stock[node]
	if target.id!=node or target.owner!=seat or target.source>=0 or target.kind not in [0,1,2] or target.left<=0 or target.has("farm_site") or target.has("woodlot_site"):return false
	if not sim.home_survey[seat].has(target.pos) or not sim.home_survey[seat].has(a.pos) or not sim._free(a.pos):return false
	if not visible_now(target.pos) or not sim._visible(seat,target.pos) or not visible_now(a.pos) or not sim._visible(seat,a.pos):return false
	return true
func player_gather(id:int,node:int)->bool:
	if _preserve_repeated_home_work(id,node):
		repeated_home_work+=1
		# Current task acknowledged; native work/path/cargo stays byte-for-byte.
		show_order_feedback("gather",sim.stock[node].pos)
		return true
	var accepted:bool=super.player_gather(id,node)
	if accepted:newly_issued_gather+=1
	return accepted

func point(screen:Vector2):
	repeated_home_work=0;newly_issued_gather=0
	# Preserve the dedicated existing housing diagnostic/payment witness.
	# Other open-ground roles get the same local denial explanation as
	# six-player, only after an actual rejected native placement.
	var build_kind:String=str(pending)
	var inspect_other:bool=DuelScope.active_view(self) and not orientation_suspended and not match_paused and debrief==null and not match_menu_open() and not expanded_map_open() and sim.winner<0 and build_kind!="housing" and placement_ui_kind(build_kind) and not rally_mode and construction_retreat_actor<0
	var other_cell:=Vector2i.ZERO
	var other_workers:Array=[]
	var other_sites:int=-1
	var other_bank:Array=[]
	if inspect_other:
		other_cell=cell_at(ground_on_screen(screen))
		other_workers=picked_units().duplicate()
		other_sites=sim.sites.size()
		other_bank=sim.bank(seat)
		if build_kind in ["barracks","stable"] and other_cell in sim.map.seats[seat].yards:inspect_other=false
	var inspect_house:bool=DuelScope.active_view(self) and not match_paused and debrief==null and pending=="housing" and not rally_mode and construction_retreat_actor<0
	var center:Vector2i=cell_at(ground_on_screen(screen)) if inspect_house else Vector2i.ZERO
	var workers:Array=picked_units().duplicate() if inspect_house else []
	var before:int=sim.sites.size() if inspect_house else -1
	var bank_before:Array=sim.bank(seat) if inspect_house and OS.has_feature("web") else []
	super.point(screen)
	if repeated_home_work>0 and newly_issued_gather==0:
		status="村民繼續採集；原有工作進度保留。"
	if inspect_other and DuelScope.active_view(self) and sim.sites.size()==other_sites and sim.bank(seat)==other_bank and pending==build_kind and placement_ui_feedback.get("state","")=="rejected":
		var other_reason:Dictionary=_r305_open_build_reason(build_kind,other_cell,other_workers)
		if not other_reason.is_empty():
			status=other_reason.detail+"。未付款。"
			placement_ui_feedback["short"]="未付款｜"+other_reason.short
			placement_ui_feedback["detail"]=status
	if inspect_house and OS.has_feature("web") and pending.is_empty() and sim.sites.size()==before+1:
		var site:Dictionary=sim.sites[before]
		if site.owner==seat and site.kind=="housing" and not site.done:
			web72_paid_event={"site":before,"cell":[site.pos.x,site.pos.y],"worker":site.builder,"tick":sim.ticks,"bank_before":bank_before,"bank_after":sim.bank(seat),"footprint":sim.site_footprint("housing",site.pos,site.get("legacy_pad",false)).size(),"native_paid":true}
	if not inspect_house or pending!="housing" or sim.sites.size()!=before:return
	var reason:String="no_owned_worker"
	for id:int in workers:
		var r:Dictionary=R72HousePlacement.inspect(self,id,center,false)
		reason=r.reason
		if r.ok:
			# Local inspection passed; no detailed hidden route reason disclosed.
			reason="route_unavailable";break
		if reason not in ["no_owned_worker","worker_busy"]:break
	var note:Dictionary=R72HousePlacement.feedback(reason)
	status=note.detail+" 未付款。"
	placement_ui_feedback={"state":"rejected","kind":"housing","short":note.short,"detail":status}

# Existing explicit Home native behavior runs first. Distant overview
# may return to tactical zoom only when the actual current plan is safe.
func focus_home():
	super.focus_home()
	if DuelScope.active_view(self) and not match_paused and not orientation_suspended and pending.is_empty() and touch.positions.is_empty() and camera.size>=31.:
		var framed:Dictionary=R87DuelCamera.apply(self,false)
		if framed.get("applied",false):r87_tactical_camera_receipt=framed

# Only called after the foregoing existing native pause confirmation/winner.
func _r122_return_to_shared_title()->bool:
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return router!=null and router.return_from_confirmed_match(self)


# Exact current fresh-only Duel military formation. Keep single, mixed,
# loaded, unknown ground exploration and context/build/rally dispatch
# unchanged. Known pure military groups use existing native slot planner
# with complete current-visible paths and occupied destination protection.
const DuelSquadFormation=preload("res://frontier_r66_spacing_squad_formation.gd")
func group_move(cell:Vector2i)->bool:
	if not DuelScope.active_view(self) or get_tree().current_scene!=self or not is_processing_unhandled_input() or get_viewport().gui_disable_input or get_viewport().disable_3d:
		return super.group_move(cell)
	if match_paused or orientation_suspended or transition_pending or match_menu_open() or expanded_map_open() or debrief!=null or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or selected_group.size()<2:
		return super.group_move(cell)
	var planned:Dictionary=DuelSquadFormation.issue(sim,seat,picked_units(),cell,visible_now,true)
	if planned.is_empty():return super.group_move(cell)
	if planned.ordered.is_empty():
		status="未能完整排列部隊｜原有指令保留，請揀另一片可見空地。"
		return false
	return true

# Exact routed native Duel save/restore; existing old slot/codec fences
# stay in place, including all Web and non-default argument routes.
const NativeDuelCheckpoint=preload("res://frontier_native_duel_view_checkpoint.gd")
const NativeDuelSlot=preload("res://frontier_native_duel_manual_slot.gd")
const NativeDuelManualPause=preload("res://frontier_native_duel_manual_pause.gd")
var native_duel_last_manual:Dictionary={}
var native_duel_last_restore:Dictionary={}
func r_native_duel_save_mode()->bool:
	if not NativeDuelCheckpoint.enabled():return false
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return router!=null and router.native_duel_route_allowed(self)
func toggle_match_pause():
	if save_busy:return
	super.toggle_match_pause()
func r_native_duel_request_manual_save():
	if save_busy or not NativeDuelCheckpoint.new().stable(self) or not pause_ui is NativeDuelManualPause:return
	save_busy=true;pause_ui.set_manual_busy(true)
	_r_native_duel_finish_save.call_deferred(sim.get_instance_id(),sim.ticks)
func _r_native_duel_finish_save(model_id:int,tick:int):
	if not save_busy:return
	var result:Dictionary={"ok":false,"error":"save_changed_boundary"}
	if NativeDuelCheckpoint.new().stable(self) and sim.get_instance_id()==model_id and sim.ticks==tick and pause_ui is NativeDuelManualPause:
		result=NativeDuelSlot.new().save_explicit(self)
	save_busy=false;native_duel_last_manual=result
	if is_instance_valid(pause_ui) and pause_ui is NativeDuelManualPause:
		pause_ui.set_manual_busy(false);pause_ui.report_saved(result)
func r_native_duel_restore_from_router(router:Node)->bool:
	if not r_native_duel_save_mode() or not title_active or transition_pending or staff_overview or _pocket_restoring or router!=get_node_or_null("/root/R121NativeMatchRouter"):return false
	var checked:Dictionary=router.take_duel_resume_payload(self)
	if not checked.get("ok",false):return false
	var r:Dictionary=checked.payload
	if not DuelScope.controller(r.model,r.bot) or r.seed!=2 or not Precinct.ready() or not GrandControls.assets_ready() or not StorehouseArt.prepare():return false
	set_process(false)
	if sim!=null and sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
	sim=r.model;session_seed=r.seed;lab_count=2;lab_wide=true;lab_ready=true;lab_error="";realm_difficulty="normal"
	enable_bots=true;_pocket_restoring=true
	var rebuilt:bool=rebuild_map_view("grand_estates_realm","stronghold",r)
	_pocket_restoring=false
	if not rebuilt or not _mount_duel_pause() or not DuelScope.active_view(self) or not match_paused or not is_same(sim,r.model) or not is_same(bots,r.bot):return false
	r239_duel_hud=R239DuelFieldHUD.new()
	if not r239_duel_hud.mount(self):r239_duel_hud=null
	duel_detailed_keep.refresh(self)
	r62_refresh_actual_landscape()
	duel_product_materials.refresh(self)
	r87_tactical_camera_receipt.clear()
	r146_court.sync(self,DuelScope.active_view(self))
	_r146_light_apply_lighting()
	var c:Dictionary=NativeDuelCheckpoint.new().capture(self)
	var equal:bool=c.get("ok",false) and c.tick==checked.tick and c.text.sha256_text()==checked.sha256 and sim.ticks==checked.tick and match_paused and is_instance_valid(r239_duel_hud) and r239_duel_hud.active(self)
	# Mount a genuine native HUD and keep paused; only ordinary Resume runs.
	native_duel_last_restore={"ok":equal,"tick":sim.ticks,"canonical_match":equal,"paused":match_paused,"storage_write":false,"raster_verified":false}
	if not equal:return false
	pause_ui.mode_label.text="已恢復雙人戰局｜撳繼續由存檔時間開始"
	set_process(true)
	return true
