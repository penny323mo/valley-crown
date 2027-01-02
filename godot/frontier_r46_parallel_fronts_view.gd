extends "res://frontier_v15_civic_crossroads_product_preview_view.gd"
## Standalone native 6P parallel-front private scene, fresh-only.
## Existing authoritative battlefield, camera, touch, selection, paid
## command buttons, fog, simulation and AI; no old PCK default changes.
const ParallelEntry=preload("res://frontier_r46_parallel_fronts_private.gd")
const ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const ParallelSlotFence=preload("res://frontier_r46_parallel_fronts_slot_fence.gd")
const ParallelPause=preload("res://frontier_r46_parallel_fronts_pause.gd")
const ParallelBridge=preload("res://frontier_r75_six_semantic_context_bridge.gd")
const R86TacticalCamera=preload("res://frontier_r86_tactical_camera.gd")
var r86_tactical_camera_receipt:Dictionary={}
# Exact six-only ground and original-fit donor; shared 4P source untouched.
const R142Ground=preload("res://frontier_r142_six_materials.gd")
const R142Keep=preload("res://frontier_r142_six_detailed_keep.gd")
const R142HD=preload("res://frontier_r70_native_four_hd.gd")
var r70_native_hd=R142HD.new() # texture loader only; no 4P ground/keep method
var r142_ground=R142Ground.new()
const NativeSixWorkyards=preload("res://frontier_native_six_workyards.gd")
var native_six_workyards=NativeSixWorkyards.new()
var r142_keep=R142Keep.new()
const R114SixMarket=preload("res://frontier_r114_authored_market.gd")
const R116SixMarketHD=preload("res://frontier_r116_market_hd.gd")
var r114_authored_market=R114SixMarket.new()
var r116_market_hd=R116SixMarketHD.new()
const R121SixForge=preload("res://frontier_r121_paid_forge_art.gd")
var r121_paid_forge=R121SixForge.new()

func r116_native_six_market_mode()->bool:return r114_authored_market.native_six(self)

const R301HUD=preload("res://frontier_r301_six_native_hud.gd")
var r301_battle_hud
const SelectedPaidQueue=preload("res://frontier_r147_native_paid_work_cues.gd")
var selected_paid_queue=SelectedPaidQueue.new()
const R293Woodland=preload("res://frontier_r293_six_woodland.gd")
var r293_woodland=R293Woodland.new()
const R316Worker=preload("res://frontier_r316_six_worker_wool.gd")
var r316_worker=R316Worker.new()
const R359Spear=preload("res://frontier_r130_native_armored_spear.gd")
var r359_spear=R359Spear.new()
const R366Horse=preload("res://frontier_r219_native_horse_detail.gd")
var r366_horse=R366Horse.new()
const R159SixArcher=preload("res://frontier_r159_native_archer_wool.gd")
var r159_six_archer=R159SixArcher.new()
const R249SixBow=preload("res://frontier_r249_native_battle_cues.gd")
var r249_six_bow=R249SixBow.new()
# R130 private native light rig. Change only the existing physical
# directional sun/environment after exact fresh native battle mount.
# No light, caster, contact geometry, postprocess or terrain shader added.
const R142_LIGHTING_PROFILE="vc-r142-six-native-directional-depth/1"
var r142_light_sun:DirectionalLight3D
var r142_light_environment:WorldEnvironment
var r142_light_light_prior:Dictionary={}
var r142_light_light_model:int=0
var r142_light_light_reason:="not_attempted"
var r142_light_private_balanced:=false
func _r142_light_reset_lighting():
	r142_light_sun=null;r142_light_environment=null;r142_light_light_prior.clear();r142_light_light_model=0;r142_light_light_reason="not_attempted";r142_light_private_balanced=false
func _r142_light_sample_lighting(sun:DirectionalLight3D,holder:WorldEnvironment)->Dictionary:
	if not is_instance_valid(sun) or not is_instance_valid(holder) or holder.environment==null:return {}
	var env:Environment=holder.environment
	var euler:Vector3=sun.rotation_degrees
	return {"ambient_source":int(env.ambient_light_source),"ambient_color":[env.ambient_light_color.r,env.ambient_light_color.g,env.ambient_light_color.b],"ambient_energy":env.ambient_light_energy,"sun_rotation_degrees":[euler.x,euler.y,euler.z],"sun_color":[sun.light_color.r,sun.light_color.g,sun.light_color.b],"sun_energy":sun.light_energy,"actual_shadow_enabled":sun.shadow_enabled,"shadow_mode":int(sun.directional_shadow_mode),"shadow_max_distance":sun.directional_shadow_max_distance,"shadow_split_1":sun.directional_shadow_split_1,"shadow_blend_splits":sun.directional_shadow_blend_splits,"shadow_fade_start":sun.directional_shadow_fade_start,"shadow_bias":sun.shadow_bias,"shadow_normal_bias":sun.shadow_normal_bias,"shadow_blur":sun.shadow_blur,"shadow_opacity":sun.shadow_opacity,"light_cull_mask":sun.light_cull_mask}
func _r142_light_apply_lighting()->void:
	if not ParallelScope.active_view(self) or staff_overview or not is_instance_valid(world) or not is_instance_valid(camera):r142_light_light_reason="scope_held";return
	var lights:Array[DirectionalLight3D]=[]
	var envs:Array[WorldEnvironment]=[]
	for child:Node in world.get_children():
		if child is DirectionalLight3D:lights.append(child as DirectionalLight3D)
		elif child is WorldEnvironment:envs.append(child as WorldEnvironment)
	if lights.size()!=1 or envs.size()!=1:r142_light_light_reason="actual_single_original_light_environment_unavailable";return
	var sun:DirectionalLight3D=lights[0]
	var holder:WorldEnvironment=envs[0]
	var env:Environment=holder.environment
	if env==null or env.ambient_light_source!=Environment.AMBIENT_SOURCE_COLOR or not env.ambient_light_color.is_equal_approx(Color("#bcb8a6")) or not is_equal_approx(env.ambient_light_energy,.64) or not sun.rotation_degrees.is_equal_approx(Vector3(-55.,-33.,0.)) or not sun.light_color.is_equal_approx(Color.WHITE) or not is_equal_approx(sun.light_energy,1.03) or not sun.shadow_enabled or sun.directional_shadow_mode!=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS or not is_equal_approx(sun.directional_shadow_max_distance,100.):
		r142_light_light_reason="exact_original_native_light_held";return
	# Camera looking 45 degrees down; near opening ground depth 43–62 m.
	# The old sun projects behind the castle. Same single real light now
	# comes across the visible scene for legible lateral cast shadows.
	r142_light_light_prior=_r142_light_sample_lighting(sun,holder)
	var old_mask:int=sun.light_cull_mask
	# Exact already held private Web R402 only. Preserve the physical
	# key direction, shadows, caster set, cascade and terrain.
	r142_light_private_balanced=OS.has_feature("web") and r402_web_route_gate_valid(true)
	env.ambient_light_color=Color("#b8c1c6")
	env.ambient_light_energy=.64 if r142_light_private_balanced else .49
	sun.rotation_degrees=Vector3(-47.,40.,0.)
	sun.light_color=Color("#fff0df") if r142_light_private_balanced else Color("#ffe5c9")
	sun.light_energy=.94 if r142_light_private_balanced else 1.15
	# Two real shadow cascades instead of the prior four. Keep the original
	# 100m range/fade/blend/cull mask so far-zoom range doesn't regress.
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_split_1=.36
	# Modest bias reduction for contact. Never increase a pre-existing
	# lower bias, and keep the original shadow opacity and filtering.
	sun.shadow_bias=minf(sun.shadow_bias,.07)
	sun.shadow_normal_bias=minf(sun.shadow_normal_bias,1.25)
	if sun.light_cull_mask!=old_mask:r142_light_light_reason="actual_cull_mask_changed";return
	r142_light_sun=sun;r142_light_environment=holder;r142_light_light_model=sim.get_instance_id();r142_light_light_reason=""
func _r142_light_current_lighting_receipt()->Dictionary:
	var known:bool=ParallelScope.active_view(self) and sim.get_instance_id()==r142_light_light_model and is_instance_valid(r142_light_sun) and is_instance_valid(r142_light_environment) and r142_light_sun.get_parent()==world and r142_light_environment.get_parent()==world
	var actual:Dictionary=_r142_light_sample_lighting(r142_light_sun,r142_light_environment) if known else {}
	var active:bool=known and not actual.is_empty() and r142_light_sun.shadow_enabled and r142_light_sun.rotation_degrees.is_equal_approx(Vector3(-47.,40.,0.)) and r142_light_sun.light_color.is_equal_approx(Color("#fff0df") if r142_light_private_balanced else Color("#ffe5c9")) and is_equal_approx(r142_light_sun.light_energy,.94 if r142_light_private_balanced else 1.15) and r142_light_environment.environment.ambient_light_color.is_equal_approx(Color("#b8c1c6")) and is_equal_approx(r142_light_environment.environment.ambient_light_energy,.64 if r142_light_private_balanced else .49) and r142_light_sun.directional_shadow_mode==DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS and is_equal_approx(r142_light_sun.directional_shadow_split_1,.36) and is_equal_approx(r142_light_sun.directional_shadow_max_distance,float(r142_light_light_prior.get("shadow_max_distance",-1.))) and r142_light_sun.light_cull_mask==int(r142_light_light_prior.get("light_cull_mask",-1))
	var screen_shadow:Array=[]
	if active and is_instance_valid(camera):
		var ray:Vector3=-r142_light_sun.global_transform.basis.z.normalized()
		if ray.y<-.001:
			var offset:=ray/(-ray.y);offset.y=0.
			var center:Vector3=focus
			var shadow_delta:Vector2=camera.unproject_position(center+offset)-camera.unproject_position(center)
			screen_shadow=[shadow_delta.x,shadow_delta.y]
	return {"schema":R142_LIGHTING_PROFILE,"actual_current_light_properties_bound":active,"private_r402_balanced_photometric":active and r142_light_private_balanced and r402_web_route_gate_valid(false),"actual_live_light":actual,"actual_prior_light":r142_light_light_prior.duplicate(true),"actual_model_instance":str(r142_light_light_model) if known else null,"actual_ground_shadow_projection_per_world_height_logical_px":screen_shadow,"actual_projection_only_not_raster":true,"reason":r142_light_light_reason,"added_light_count":0,"changed_native_visibility_or_caster_set":false,"actual_raster_verified":false,"physical_phone_verified":false}


var title_new:Button
var session_seed:=6
var six_render_bridge
var web_readback_timer:Timer
var r122_native_readback_seq:int=0
var last_start:Dictionary={}
var r272_hold_model:int=0
var r272_hold_prior_unhandled:=false
var r272_hold_viewport:Viewport
var r272_route_release:Dictionary={}
const R402Gate=preload("res://frontier_r402_private_r102_gate.gd")
var r402_hold_model:int=0
var r402_hold_prior_unhandled:=false
var r402_hold_viewport:Viewport
var r402_route_release:Dictionary={}
var save_busy:bool=false
var pocket_busy:bool:
	get:return false

func _ready():
	realm_save_flow=ParallelSlotFence.new()
	super._ready()
	# No old JS API, no private storage access. Host mount has exact explicit
	# profile AND geometry gates; absent host leaves native canvas visible.
	if OS.has_feature("web"):
		web_readback_timer=Timer.new()
		web_readback_timer.wait_time=.5
		web_readback_timer.timeout.connect(_publish_web_readback)
		add_child(web_readback_timer)
		web_readback_timer.start()

# R289: compact observation of the genuine current native actor anchor, after
# the normal render refresh. No input injection/authority or stale retarget.
# R286 aimed at a worker's old position 5 native ticks before the touch.
var r289_aim_last_ms:int=-1000
var r289_aim_last_model:int=0
var r289_aim_previous:Dictionary={}
var r289_aim_sequence:int=0
func _r289_current_aim_ready()->bool:
	return not _r455_team_spectator_active() and OS.has_feature("web") and ((ParallelScope.Model.r272_web_requested() and r272_web_route_gate_valid(false)) or r402_web_route_gate_valid(false)) and not title_active and not transition_pending and not match_paused and not orientation_suspended and debrief==null and not match_menu_open() and not expanded_map_open() and not staff_overview and sim.winner<0 and is_processing() and is_processing_unhandled_input() and not get_viewport().gui_disable_input and is_instance_valid(camera)

func _process(delta:float):
	super._process(delta)
	# Current source and padded shadow envelope must be retired even if
	# another optional art job owns this frame. Native lanes are untouched.
	r293_woodland.r402_guarded_shadow_tick(self)
	if is_instance_valid(r420_ink) and not _r420_ui_scope():r420_ink.hide()
	# Clear while paused/menu/rotated as well; one post-refresh art pass.
	r249_six_bow.tick_six(self,delta)
	# Publish current native route/aim immediately after inherited native
	# simulation and refresh, before the two optional per-frame art stages.
	if _r289_current_aim_ready():
		var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
		if is_instance_valid(router):router.r328_publish_current_six(self)
	_r328_publish_current_aim()
	# Retire these optional own current-only market visuals even if a
	# later stage owns this frame. The retained original query is restored
	# before any other art work can return early.
	r116_market_hd.retire_six(self)
	r114_authored_market.retire_six(self)
	r121_paid_forge.retire_six(self)
	# Current-only local yard slots retire before any optional art-stage return.
	native_six_workyards.retire(self)
	# One newly authorised ridge texture frame, never alongside later
	# optional actor art. Simulation/input refresh already completed.
	if r142_ground.r373_tick(self):return
	if native_six_workyards.tick(self):return
	r293_woodland.refresh(self)
	r316_worker.tick(self)
	r359_spear.tick_six(self)
	r366_horse.tick_six(self)
	_r356_tick()
	r159_six_archer.tick(self,true)
	# Both are optional one-market native art jobs after gameplay/input.
	var art_frame:int=Engine.get_process_frames()
	var market_busy:bool=art_frame in [r142_keep.r296_frame,r293_woodland.forest_work_frame,r316_worker.r316_last_frame,r359_spear.r359_last_frame,r366_horse.r366_last_frame,r356_last_frame,r159_six_archer.frame]
	r114_authored_market.tick(self,market_busy)
	r116_market_hd.tick(self,market_busy)
	r121_paid_forge.tick(self,market_busy)


# R356 source-authenticated own paid house work presentation. Original
# native site remains sole authority. Cap three current unfinished houses;
# one mount OR one existing map load in a frame, never a second building.
var r356_construction:Dictionary={}
var r356_held:Dictionary={}
var r356_model_id:=0
var r356_daub=ConstructionArt.R356Civic.new()
var r356_daub_held:=false
var r356_last_frame:=-1

func _r356_clear(id:int):
	var row:Dictionary=r356_construction[id]
	if is_instance_valid(row.root):row.root.hide();row.root.queue_free()
	r356_construction.erase(id)

func _r356_reset():
	for id:int in r356_construction.keys():_r356_clear(id)
	r356_held.clear();r356_model_id=0;r356_daub.reset();r356_daub_held=false;r356_last_frame=-1

func _r356_tick():
	if not ParallelScope.active_view(self) or not ConstructionArt.r356_scope(self):
		if r356_model_id!=0:_r356_reset()
		return
	if r356_model_id!=sim.get_instance_id():_r356_reset();r356_model_id=sim.get_instance_id()
	var current:Dictionary={}
	for id:int in sim.sites.size():
		var d:Dictionary=ConstructionArt.r356_current(self,id)
		if not d.is_empty():current[id]=d
	for id:int in r356_construction.keys():
		if not current.has(id) or not is_instance_valid(r356_construction[id].root) or r356_construction[id].parent!=current[id].holder:_r356_clear(id)
	for id:int in r356_held.keys():
		if current.has(id) and current[id].holder.get_instance_id()!=r356_held[id]:r356_held.erase(id)
	var daub:Array=ConstructionArt.r356_daub_maps(r356_daub)
	for id:int in r356_construction:ConstructionArt.r356_present(r356_construction[id],current[id],daub)
	if match_paused or orientation_suspended or debrief!=null or match_menu_open() or expanded_map_open() or not touch.positions.is_empty():return
	var frame:int=Engine.get_process_frames()
	if frame==r356_last_frame or r142_keep.r296_frame==frame or r293_woodland.forest_work_frame==frame or r316_worker.r316_last_frame==frame:return
	var ids:Array=current.keys();ids.sort()
	if r356_construction.size()<3:
		for id:int in ids:
			if r356_construction.has(id) or r356_held.has(id):continue
			var maps:Dictionary=ConstructionArt.r356_existing_maps(self)
			if maps.is_empty():break
			r356_last_frame=frame
			var row:=ConstructionArt.r356_mount(self,current[id],maps)
			if row.is_empty():r356_held[id]=current[id].holder.get_instance_id()
			else:
				r356_construction[id]=row;ConstructionArt.r356_present(row,current[id],daub)
			return
	# Reuse the existing exact packed plaster diffuse/normal/ARM sources,
	# strictly one checked upload in a free art frame, and only for a real
	# current paid house with existing genuine frame underway.
	if not r356_daub_held and daub.is_empty() and ids.any(func(id):return r356_construction.has(id) and current[id].phase>=2):
		for key:String in ["daub_diff","daub_normal","daub_arm"]:
			if r356_daub.new_assets.has(key):continue
			r356_last_frame=frame
			if not r356_daub._load_one(key):r356_daub_held=true
			return

func r356_construction_receipt()->Dictionary:
	return {"schema":"vc-r356-six-current-paid-house-progress/1","actual_current_rows":ConstructionArt.r356_actual_rows(self,r356_construction) if ParallelScope.active_view(self) and ConstructionArt.r356_scope(self) else [],"held_mounts":r356_held.size(),"existing_authored_daub_ready":ConstructionArt.r356_daub_maps(r356_daub).size()==3,"existing_authored_daub_held":r356_daub_held,"max_current_houses":3,"native_cost_time_footprint_and_query_unchanged":true,"actual_raster_verified":false}

func _r328_publish_current_aim():
	if not _r289_current_aim_ready():
		if r289_aim_last_model!=0:
			r289_aim_last_model=0;r289_aim_previous.clear()
			JavaScriptBridge.eval("window.ValleyCrownR289CurrentAim=null",true)
		return
	var now:int=Time.get_ticks_msec()
	if now-r289_aim_last_ms<100:return
	r289_aim_last_ms=now
	var model:int=sim.get_instance_id()
	if model!=r289_aim_last_model:r289_aim_previous.clear()
	r289_aim_last_model=model
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	var vp:Rect2=get_viewport().get_visible_rect()
	var exclusions:Array=[]
	for node:Node in find_children("*","Control",true,false):
		var ui:=node as Control
		if not is_instance_valid(ui) or not ui.is_visible_in_tree() or (ui.mouse_filter!=Control.MOUSE_FILTER_STOP and not ui is Button):continue
		var clip:Rect2=ui.get_global_rect().intersection(vp)
		if clip.has_area():exclusions.append(clip)
	var rows:Array=[]
	var next:Dictionary={}
	for id:int in sim.people:
		var actor:Dictionary=sim._actor(seat,id)
		if actor.is_empty() or not units.has(id) or not is_instance_valid(units[id]) or not units[id].is_visible_in_tree() or not visible_now(actor.pos) or not sim._visible(seat,actor.pos):continue
		var anchor:Vector3=units[id].position+Vector3.UP*.52
		if camera.is_position_behind(anchor):continue
		var pt:Vector2=camera.unproject_position(anchor)
		if not vp.has_point(pt) or exclusions.any(func(r):return r.has_point(pt)):continue
		if preview_worker_tap_direct_id(pt)!=id or not preview_worker_tap_clear_ground(pt):continue
		var prior:Dictionary=r289_aim_previous.get(id,{})
		var still:bool=not prior.is_empty() and prior.tick<sim.ticks and prior.point.distance_to(pt)<.5
		# True only for consecutive samples across different simulation ticks;
		# not a forecast that the actor will stay here.
		next[id]={"tick":sim.ticks,"point":pt}
		rows.append({"id":id,"kind":actor.kind,"mode":actor.mode,"cargo":actor.cargo,"cell":[actor.pos.x,actor.pos.y],"point":[pt.x,pt.y],"stationary_across_ticks":still,"native_classifier_direct_id":id})
	r289_aim_previous=next
	r289_aim_sequence+=1
	# Tiny separate readback, no terrain/fog bitmap or hidden opponent data.
	var observation:Dictionary={"schema":"vc-r289-native-current-touch-aim/1","sequence":r289_aim_sequence,"model":str(model),"route_epoch":router.r122_route_epoch,"tick":sim.ticks,"native_ms":now,"viewport":[vp.position.x,vp.position.y,vp.size.x,vp.size.y],"picked":picked_units(),"pending":pending,"rows":rows}
	JavaScriptBridge.eval("window.ValleyCrownR289CurrentAim=Object.assign("+JSON.stringify(observation)+",{published_browser_ms:performance.now()})",true)

# R291: record actual native unhandled touch entry and the immediate
# result of the ORIGINAL dispatch, after native GUI arbitration. Neither
# this publication nor the older compact aim observer is an input API.
const R291_EVENT_HISTORY:=8
const R291_ACTOR_DETAIL_LIMIT:=12
var r291_event_serial:int=0
var r291_event_model:int=0
var r291_event_route:int=-1
var r291_event_rows:Array[Dictionary]=[]

func _r291_owned_actor_row(id:int)->Dictionary:
	var a:Dictionary=sim._actor(seat,id)
	if a.is_empty() or not units.has(id) or not is_instance_valid(units[id]) or not units[id].is_visible_in_tree() or not visible_now(a.pos) or not sim._visible(seat,a.pos):return {}
	var pos:Vector2i=a.pos
	var goal:Vector2i=a.goal
	return {"id":id,"kind":a.kind,"cell":[pos.x,pos.y],"goal":[goal.x,goal.y],"mode":a.mode,"cargo":a.cargo,"path_count":a.path.size(),"path_cursor":a.cursor}

# R312: read-only current own paid construction and production state,
# in the existing scoped native event-time observer. The native payment
# contract is a genuine appended owned site after _pay succeeds, not a
# bank-delta inference. Never expose the total (all-player) site count.
const R312_SITE_DETAIL_LIMIT:=4
func _r312_current_own_site(id:int)->Dictionary:
	if id<0 or id>=sim.sites.size():return {}
	var s:Dictionary=sim.sites[id]
	if s.owner!=seat or s.get("hp",1.)<=0. or not visible_now(s.pos) or not sim._visible(seat,s.pos):return {}
	var footprint:Array[Vector2i]=sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))
	if footprint.is_empty() or footprint.size()>128 or not footprint.all(func(c):return visible_now(c) and sim._visible(seat,c)):return {}
	var cells:Array=[]
	for c:Vector2i in footprint:cells.append([c.x,c.y])
	var spec:Dictionary=sim._building_spec(s.kind)
	var queue:Array=[]
	for q:Dictionary in s.queue:
		queue.append({"kind":q.kind,"remaining":q.left})
	var builder_id:int=int(s.get("builder",-1))
	var builder:Dictionary=_r291_owned_actor_row(builder_id) if builder_id>=0 else {}
	var assigned:bool=not builder.is_empty() and sim.people[builder_id].mode=="build" and sim.people[builder_id].job==id
	if not assigned:builder={}
	var rally_cell:Array=[]
	if s.has("rally") and visible_now(s.rally) and sim._visible(seat,s.rally):rally_cell=[s.rally.x,s.rally.y]
	return {"id":id,"owner":seat,"kind":s.kind,"cell":[s.pos.x,s.pos.y],"footprint":cells,"footprint_count":cells.size(),"legacy_pad":s.get("legacy_pad",false),"done":s.done,"work_remaining":s.remaining,"native_work_duration_spec":spec.get("seconds",null),"native_cost_spec":spec.get("cost",[]).duplicate(),"actual_current_visible_assigned_builder":builder,"queue":queue,"queue_count":queue.size(),"rally_set":s.has("rally"),"rally_current_visible_cell":rally_cell}

func _r312_native_paid_transition(prefix:Dictionary,prior_site_count:int)->Dictionary:
	# Original native handler was called exactly once. A real construction
	# acknowledgement is the native placement feedback's paid state AND
	# one genuinely new owned visible site appended by the original model
	# after its payment, not a guessed change in resources.
	if prefix.pressed or prefix.canceled or not prefix.same_native_tick or not placement_ui_kind(prefix.before.pending) or not prefix.after.pending.is_empty() or prefix.before.placement_state not in ["armed","rejected"] or prefix.after.placement_state!="paid" or prefix.after.placement_kind!=prefix.before.pending or sim.sites.size()!=prior_site_count+1:return {}
	var actual:Dictionary=_r312_current_own_site(prior_site_count)
	if actual.is_empty() or actual.kind!=prefix.before.pending or actual.done or actual.actual_current_visible_assigned_builder.is_empty() or actual.actual_current_visible_assigned_builder.id not in prefix.before.picked or actual.work_remaining!=actual.native_work_duration_spec:return {}
	var before_bank:Array=prefix.before.bank
	var after_bank:Array=prefix.after.bank
	var delta:Array=[]
	if before_bank.size()==after_bank.size() and before_bank.size()==3:
		for i:int in 3:delta.append(int(before_bank[i])-int(after_bank[i]))
	return {"native_paid_placement_ack":true,"actual_new_owned_site_append":true,"actual_placement_feedback_paid":true,"native_site":actual,"requested_current_visible_cell":prefix.native_current_visible_ground_cell,"requested_cell_equals_actual_site":prefix.native_current_visible_ground_cell==actual.cell,"observed_bank_before":before_bank,"observed_bank_after":after_bank,"observed_bank_delta":delta,"observed_bank_delta_matches_cost_spec":delta==actual.native_cost_spec,"payment_inferred_from_bank_delta":false,"actual_pay_function_traced":false,"native_payment_contract":"native _build_site appends this site only after _pay succeeds"}

# R316: exact current visible native placement footprint. Amber means
# locally clear only (not an approval); red marks actual known blockers.
# Pure presentation/readback, never reserves, searches, charges or moves.
const R316Footprint=preload("res://frontier_team_role_occupancy.gd")
class R316PlacementInk extends Node2D:
	var polygons:Array=[]
	func _draw():
		for row:Dictionary in polygons:
			var polygon:PackedVector2Array=row.polygon
			var blocked:bool=row.blocked
			var fill:=Color(.88,.19,.12,.32) if blocked else Color(.97,.73,.27,.17)
			var edge:=Color(1.,.31,.24,.94) if blocked else Color(.98,.81,.44,.90)
			draw_colored_polygon(polygon,fill)
			var outline:PackedVector2Array=polygon.duplicate();outline.append(polygon[0])
			draw_polyline(outline,edge,1.6,true)
var r316_ink:R316PlacementInk
var r316_attempt_kind:=""
var r316_attempt_cell:=Vector2i.ZERO
var r316_cache_key:Array=[]
var r316_cached_preview:Dictionary={}

func _r316_local_placement(kind:String,center:Vector2i,workers:Array)->Dictionary:
	if not _r289_current_aim_ready() or not placement_ui_kind(kind) or pending!=kind:return {}
	if not visible_now(center) or not sim._visible(seat,center):return {}
	# Exact reserved pads have different native footprint/authority.
	if kind in ["barracks","stable"] and center in sim.map.seats[seat].yards:return {}
	var footprint:Array[Vector2i]=sim.site_footprint(kind,center)
	if footprint.is_empty() or footprint.size()>128 or not footprint.all(func(c):return visible_now(c) and sim._visible(seat,c)):return {}
	var cells:Array=[];var road:Array=[];var blocked_count:int=0
	for c:Vector2i in footprint:
		var causes:Array[String]=[]
		if sim.map.artery_cells.has(c):causes.append("reserved_road");road.append([c.x,c.y])
		if not sim.map.can_walk(c):causes.append("terrain_or_stock")
		elif not sim._free(c) or sim.live_flag_stock_at(c):causes.append("fixture")
		for a:Dictionary in sim.r435_exposed_people():
			if a.hp>0. and a.pos==c:causes.append("occupied");break
		if not causes.is_empty():blocked_count+=1
		cells.append({"cell":[c.x,c.y],"blockers":causes})
	var reason:Dictionary=_r305_open_build_reason(kind,center,workers)
	# Objective collars and other-home protection are conservatively omitted
	# from suggested candidates; no hidden status/contested query.
	var public_guard:bool=false
	for flag:Dictionary in sim.outposts:
		if visible_now(flag.pos) and sim._visible(seat,flag.pos) and sim.map.distance(center-flag.pos)<=sim.map.yard_radius+2:public_guard=true;break
	for player:Dictionary in sim.players:
		if player.seat!=seat and visible_now(player.entry) and sim._visible(seat,player.entry) and sim.map.distance(center-player.entry)<=sim.map.yard_radius+1:public_guard=true;break
	var projection:Vector2=camera.unproject_position(where(center))
	return {"kind":kind,"cell":[center.x,center.y],"point":[projection.x,projection.y],"actual_native_footprint":cells,"footprint_count":cells.size(),"actual_static_road_cells":road,"known_blocked_cells":blocked_count,"known_reason_short":reason.get("short",""),"known_reason_detail":reason.get("detail",""),"native_local_clear_only":blocked_count==0 and reason.is_empty() and not public_guard,"full_current_visible":true,"native_legal_permission_claimed":false}

func _r316_update_placement_ink():
	if not _r289_current_aim_ready() or pending.is_empty() or pending!=r316_attempt_kind or touch.positions.size()>1:
		if is_instance_valid(r316_ink):r316_ink.hide()
		if pending!=r316_attempt_kind:r316_attempt_kind="";r316_cache_key.clear();r316_cached_preview.clear()
		return
	var key:Array=[sim.get_instance_id(),sim.ticks,pending,r316_attempt_cell,picked_units().duplicate()]
	if key!=r316_cache_key:
		r316_cache_key=key
		r316_cached_preview=_r316_local_placement(pending,r316_attempt_cell,picked_units())
	if r316_cached_preview.is_empty():
		if is_instance_valid(r316_ink):r316_ink.hide()
		return
	if not is_instance_valid(r316_ink):
		r316_ink=R316PlacementInk.new();r316_ink.name="R316NativePlacementFootprint";add_child(r316_ink)
	var tile:Array[Vector2]=R316Footprint.vertices(sim.map);var polygons:Array=[]
	for row:Dictionary in r316_cached_preview.actual_native_footprint:
		var c:=Vector2i(row.cell[0],row.cell[1]);var center:Vector3=where(c)
		var polygon:=PackedVector2Array()
		for v:Vector2 in tile:polygon.append(camera.unproject_position(center+Vector3(v.x,.03,v.y)))
		polygons.append({"polygon":polygon,"blocked":not row.blockers.is_empty()})
	r316_ink.polygons=polygons;r316_ink.show();r316_ink.queue_redraw()

func _r316_current_placement_candidates(exclusions:Array)->Dictionary:
	if not _r289_current_aim_ready() or not placement_ui_kind(pending):return {}
	var workers:Array=picked_units();var actor:Dictionary={}
	for id:int in workers:
		var a:Dictionary=sim._actor(seat,id,true)
		if not a.is_empty() and a.mode!="build":actor=a;break
	if actor.is_empty():return {}
	var origin:Vector2i=r316_attempt_cell if r316_attempt_kind==pending else actor.pos
	var candidates:Array=[];var vp:Rect2=get_viewport().get_visible_rect()
	# Tiny bounded current local scan. Every proposed cell still needs the
	# original authoritative build command; no path preflight or retries.
	for radius:int in [3,6,9]:
		for direction:Vector2i in sim.map.HEX_DIRS:
			var c:Vector2i=origin+direction*radius
			if not visible_now(c) or camera.is_position_behind(where(c)):continue
			var at:Vector2=camera.unproject_position(where(c))
			if not vp.has_point(at) or exclusions.any(func(r):return Rect2(r[0],r[1],r[2],r[3]).has_point(at)):continue
			var preview:Dictionary=_r316_local_placement(pending,c,workers)
			if preview.get("native_local_clear_only",false):candidates.append(preview)
			if candidates.size()>=3:break
		if candidates.size()>=3:break
	return {"schema":"vc-r316-visible-footprint-local-preview/1","tick":sim.ticks,"kind":pending,"actual_candidate_scan_limit":18,"candidates":candidates,"last_native_touch_preview":r316_cached_preview.duplicate(true),"native_legal_permission_claimed":false}

func _r291_native_touch_state(ids:Array)->Dictionary:
	var actual_picked:Array=picked_units().duplicate()
	var requested:Array=ids.duplicate()
	for id:int in actual_picked:
		if id not in requested:requested.append(id)
	var rows:Array=[]
	for id:int in requested:
		if rows.size()>=R291_ACTOR_DETAIL_LIMIT:break
		var row:Dictionary=_r291_owned_actor_row(id)
		if not row.is_empty():rows.append(row)
	var site_ids:Array=[]
	if selected_facility>=0:site_ids.append(selected_facility)
	for id:int in requested:
		var a:Dictionary=sim._actor(seat,id,true)
		if not a.is_empty() and a.mode=="build" and a.job not in site_ids:site_ids.append(a.job)
	var site_rows:Array=[]
	var visible_selected_facility:int=-1
	for id:int in site_ids:
		if site_rows.size()>=R312_SITE_DETAIL_LIMIT:break
		var site:Dictionary=_r312_current_own_site(id)
		if not site.is_empty():
			site_rows.append(site)
			if id==selected_facility:visible_selected_facility=id
	return {"tick":sim.ticks,"picked":actual_picked,"pending":pending,"actor_rows":rows,"requested_detail_count":requested.size(),"actor_detail_limit":R291_ACTOR_DETAIL_LIMIT,"touch_count":touch.positions.size(),"captured_worker_id":int(preview_worker_tap.get("worker",-1)),"bank":sim.bank(seat),"placement_state":placement_ui_feedback.get("state",""),"placement_kind":placement_ui_feedback.get("kind",""),"selected_facility":visible_selected_facility,"current_visible_own_sites":site_rows,"site_detail_limit":R312_SITE_DETAIL_LIMIT}

func _native_foundation_route()->bool:return ParallelScope.active_view(self) and sim.open_identity=="v102_parallel_fronts_equal_neutral_model_v1"
func _native_foundation_touch_scope()->bool:
	# Ordinary drag preview says release confirms. R420 expressly uses
	# two taps, so never show contradictory inherited release ink.
	return pending!=ParallelScope.Model.R420_HUB and super._native_foundation_touch_scope()
func _native_foundation_hud():return r301_battle_hud
func _native_foundation_reason(kind:String,center:Vector2i,ids:Array)->String:return str(_r305_open_build_reason(kind,center,ids).get("detail",""))

func _input(event:InputEvent):
	super._input(event)
	# R473 observes only the already tracked real pointer lifecycle.
	if OS.has_feature("web") and event is InputEventScreenTouch and event.device!=InputEvent.DEVICE_ID_EMULATION and r301_battle_hud!=null and r301_battle_hud.active(self):r301_battle_hud.r473_observe_raw(event)
	if event is InputEventScreenTouch and is_instance_valid(r420_ink) and (r_touch_raw_ids.size()>1 or touch.cancel_until_clear):r420_ink.hide()

func _unhandled_input(event:InputEvent):
	# All old routes and all other inputs call precisely the original handler.
	# Never intercept, consume, synthesize, retry, retarget or mutate an order.
	if not event is InputEventScreenTouch or event.device==InputEvent.DEVICE_ID_EMULATION or not _r289_current_aim_ready():
		super._unhandled_input(event)
		return
	var e:=event as InputEventScreenTouch
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	var model:int=sim.get_instance_id()
	var epoch:int=router.r122_route_epoch
	if r291_event_model!=model or r291_event_route!=epoch:r291_event_rows.clear()
	r291_event_model=model;r291_event_route=epoch
	r291_event_serial+=1
	var serial:int=r291_event_serial
	var entered_ms:int=Time.get_ticks_msec()
	var vp:Rect2=get_viewport().get_visible_rect()
	var pt:Vector2=e.position
	var candidate:int=preview_worker_tap_direct_id(pt) if vp.has_point(pt) else -1
	# Report only a real current visible own direct classifier witness.
	# This diagnostic is not a second selection and never exposes hostile IDs.
	var direct:Dictionary=_r291_owned_actor_row(candidate) if candidate>=0 else {}
	var related:Array=picked_units().duplicate()
	if not direct.is_empty() and candidate not in related:related.append(candidate)
	var captured:int=int(preview_worker_tap.get("worker",-1))
	if captured>=0 and captured not in related:related.append(captured)
	var prior_site_count:int=sim.sites.size() # Private count, never sent.
	var before:Dictionary=_r291_native_touch_state(related)
	var ground_cell:Array=[]
	if vp.has_point(pt):
		var c:Vector2i=cell_at(ground_on_screen(pt))
		if sim.map.distance(c)<sim.map.radius and visible_now(c) and sim._visible(seat,c):ground_cell=[c.x,c.y]
	var preview:Dictionary={}
	if not ground_cell.is_empty() and placement_ui_kind(pending) and not rally_mode and construction_retreat_actor<0:
		preview=_r316_local_placement(pending,Vector2i(ground_cell[0],ground_cell[1]),picked_units())
	var prefix:Dictionary={"serial":serial,"model":str(model),"route_epoch":epoch,"native_event_instance":str(e.get_instance_id()),"native_entered_ms":entered_ms,"index":e.index,"pressed":e.pressed,"canceled":e.canceled,"device":e.device,"logical_point":[pt.x,pt.y],"viewport":[vp.position.x,vp.position.y,vp.size.x,vp.size.y],"native_direct_own_id":candidate if not direct.is_empty() else -1,"native_direct_own_actor":direct,"native_current_visible_ground_cell":ground_cell,"before":before}
	# Ordinary base gameplay dispatch, exactly once, with the actual event.
	# No native model tick is advanced by the observer.
	super._unhandled_input(event)
	if not _r289_current_aim_ready() or sim.get_instance_id()!=model or router.r122_route_epoch!=epoch:return
	prefix["after"]=_r291_native_touch_state(related)
	prefix["native_finished_ms"]=Time.get_ticks_msec()
	prefix["same_native_tick"]=prefix.before.tick==prefix.after.tick
	prefix["r312_native_paid_transition"]=_r312_native_paid_transition(prefix,prior_site_count)
	prefix["r316_native_visible_placement_footprint"]=preview
	if placement_ui_kind(String(prefix.before.pending)):
		if e.canceled or pending.is_empty() or touch.positions.size()>1:
			r316_attempt_kind="";r316_cache_key.clear();r316_cached_preview.clear()
		elif not preview.is_empty() and (e.pressed or prefix.after.placement_state=="rejected"):
			r316_attempt_kind=prefix.before.pending;r316_attempt_cell=Vector2i(preview.cell[0],preview.cell[1]);r316_cache_key.clear()
		_r316_update_placement_ink()
		prefix["r316_actual_native_placement_feedback_detail"]=placement_ui_feedback.get("detail","")
	r291_event_rows.append(prefix)
	if r291_event_rows.size()>R291_EVENT_HISTORY:r291_event_rows.pop_front()
	var observation:Dictionary={"schema":"vc-r291-native-unhandled-touch-dispatch/1","model":str(model),"route_epoch":epoch,"last_serial":serial,"events":r291_event_rows,"actual_native_handler_observed":true,"actual_native_input_injected":false}
	JavaScriptBridge.eval("window.ValleyCrownR291NativeTouchDispatch=Object.assign("+JSON.stringify(observation)+",{published_browser_ms:performance.now()})",true)

# Explicit native direct scene only; no shared-title mutation, Web,
# existing six save namespace, or common router 337-row admission.
func _large_direct_variant()->bool:
	if not ParallelScope.Model.large_native_requested() or get_tree().current_scene!=self:return false
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	if ParallelScope.Model.large_save_native_requested():return router!=null and router.large_native_route_mount_allowed(self)
	return router==null or (not router.pending and router.current_count==4) or (router.has_method("large_native_route_mount_allowed") and router.large_native_route_mount_allowed(self))

# Only explicit direct native scene test, never the common router row,
# Web, saved session, URL or public route table.
func _r218_direct_variant()->bool:
	if not ParallelScope.Model.r218_native_requested():return false
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return router==null or (not router.pending and router.current_count==4)

# Web route only: exact pending router dispatch and actual current view.
# Native direct R218 retains its original explicit non-Web path.
func _r272_routed_variant()->bool:
	if not ParallelScope.Model.r272_web_requested():return false
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return is_instance_valid(router) and router.get_script()!=null and router.get_script().resource_path=="res://frontier_r121_native_match_router.gd" and router.has_method("r272_six_route_mount_allowed") and router.r272_six_route_mount_allowed(self)
func _r272_hold_web_route()->bool:
	var vp:Viewport=get_viewport()
	if not ParallelScope.active_view(self) or not sim.r218_identity() or sim.ticks!=0 or is_processing() or vp.gui_disable_input or vp.disable_3d or not is_processing_unhandled_input() or r272_hold_model!=0:return false
	r272_hold_model=sim.get_instance_id()
	r272_hold_prior_unhandled=is_processing_unhandled_input()
	r272_hold_viewport=vp
	set_process_unhandled_input(false);vp.gui_disable_input=true
	return true
func _r272_release_route_hold():
	if r272_hold_model!=0:
		if is_instance_valid(r272_hold_viewport):r272_hold_viewport.gui_disable_input=false
		set_process_unhandled_input(r272_hold_prior_unhandled)
	r272_hold_model=0;r272_hold_viewport=null
func r272_web_route_gate_valid(held:bool)->bool:
	if not ParallelScope.active_view(self) or not sim.r218_identity():return false
	if held:
		return r272_hold_model==sim.get_instance_id() and r272_hold_viewport==get_viewport() and get_viewport().gui_disable_input and not is_processing() and not is_processing_unhandled_input() and sim.ticks==0
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return is_instance_valid(router) and router.r272_private_six_requested() and not router.pending and router.current_count==6 and r272_hold_model==0 and r272_route_release.get("actual_model_instance","")==str(sim.get_instance_id()) and r272_route_release.get("actual_router_epoch",-1)==router.r122_route_epoch and r272_route_release.get("actual_tick_zero_at_router_release",false) and r272_route_release.get("actual_process_off_before_release",false) and r272_route_release.get("actual_gui_held_before_release",false) and r272_route_release.get("actual_unhandled_input_held_before_release",false) and r272_route_release.get("actual_process_running",false) and r272_route_release.get("actual_input_released",false)
func r272_confirm_web_route(router:Node)->bool:
	if router!=get_node_or_null("/root/R121NativeMatchRouter") or not is_instance_valid(router) or not router.r272_private_six_requested() or router.pending or router.current_count!=6 or not r272_web_route_gate_valid(true):return false
	r272_route_release={"actual_model_instance":str(sim.get_instance_id()),"actual_router_epoch":router.r122_route_epoch,"actual_tick_zero_at_router_release":sim.ticks==0,"actual_process_off_before_release":not is_processing(),"actual_gui_held_before_release":get_viewport().gui_disable_input,"actual_unhandled_input_held_before_release":not is_processing_unhandled_input()}
	_r272_release_route_hold();set_process(true)
	r272_route_release["actual_process_running"]=is_processing()
	r272_route_release["actual_input_released"]=not get_viewport().gui_disable_input and is_processing_unhandled_input()
	return r272_route_release.actual_process_running and r272_route_release.actual_input_released

# Separate private R102 fresh-only Web mount. Not a save or tech gate.
func _r402_routed_variant()->bool:
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return OS.has_feature("web") and is_instance_valid(router) and router.get_script()!=null and router.get_script().resource_path=="res://frontier_r121_native_match_router.gd" and router.has_method("r402_six_route_mount_allowed") and router.r402_six_route_mount_allowed(self)

func r402_web_model_admitted()->bool:
	if not OS.has_feature("web") or not ParallelScope.active_view(self) or sim.open_identity!=R402Gate.MODEL_ID or sim.map.mirror_layout_id!=R402Gate.GEOMETRY_ID:return false
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return is_instance_valid(router) and router.get_script()!=null and router.get_script().resource_path=="res://frontier_r121_native_match_router.gd" and router.has_method("r402_six_view_allowed") and router.r402_six_view_allowed(self)

func _r402_hold_web_route()->bool:
	var vp:Viewport=get_viewport()
	if not r402_web_model_admitted() or sim.ticks!=0 or is_processing() or vp.gui_disable_input or vp.disable_3d or not is_processing_unhandled_input() or r402_hold_model!=0 or r272_hold_model!=0:return false
	r402_hold_model=sim.get_instance_id()
	r402_hold_prior_unhandled=is_processing_unhandled_input()
	r402_hold_viewport=vp
	set_process_unhandled_input(false);vp.gui_disable_input=true
	return true

func _r402_release_route_hold():
	if r402_hold_model!=0:
		if is_instance_valid(r402_hold_viewport):r402_hold_viewport.gui_disable_input=false
		set_process_unhandled_input(r402_hold_prior_unhandled)
	r402_hold_model=0;r402_hold_viewport=null

func r402_web_route_gate_valid(held:bool)->bool:
	if not r402_web_model_admitted():return false
	if held:
		return r402_hold_model==sim.get_instance_id() and r402_hold_viewport==get_viewport() and get_viewport().gui_disable_input and not is_processing() and not is_processing_unhandled_input() and sim.ticks==0
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return is_instance_valid(router) and router.r402_private_six_requested() and not router.pending and router.current_count==6 and r402_hold_model==0 and r272_hold_model==0 and r402_route_release.get("actual_model_instance","")==str(sim.get_instance_id()) and r402_route_release.get("actual_router_epoch",-1)==router.r122_route_epoch and r402_route_release.get("actual_tick_zero_at_router_release",false) and r402_route_release.get("actual_process_off_before_release",false) and r402_route_release.get("actual_gui_held_before_release",false) and r402_route_release.get("actual_unhandled_input_held_before_release",false) and r402_route_release.get("actual_process_running",false) and r402_route_release.get("actual_input_released",false) and r402_route_release.get("actual_initial_resource_proof",{}).get("ok",false)

func r402_confirm_web_route(router:Node)->bool:
	if router!=get_node_or_null("/root/R121NativeMatchRouter") or not is_instance_valid(router) or not router.r402_private_six_requested() or router.pending or router.current_count!=6 or not r402_web_route_gate_valid(true):return false
	var proof:Dictionary=router.r402_fresh_model_proof(self)
	if proof.is_empty():return false
	r402_route_release={"actual_model_instance":str(sim.get_instance_id()),"actual_router_epoch":router.r122_route_epoch,"actual_tick_zero_at_router_release":sim.ticks==0,"actual_process_off_before_release":not is_processing(),"actual_gui_held_before_release":get_viewport().gui_disable_input,"actual_unhandled_input_held_before_release":not is_processing_unhandled_input(),"actual_initial_resource_proof":proof}
	_r402_release_route_hold();set_process(true)
	r402_route_release["actual_process_running"]=is_processing()
	r402_route_release["actual_input_released"]=not get_viewport().gui_disable_input and is_processing_unhandled_input()
	if r402_route_release.actual_process_running and r402_route_release.actual_input_released:_r441_gather_connect(router)
	return r402_route_release.actual_process_running and r402_route_release.actual_input_released

func _lab_scope()->bool:
	return lab_ready and lab_wide and lab_count==6 and ParallelScope.model(sim) and realm_difficulty=="normal"

# Private 389 uses the existing exact minimap dirty-cell reverse index.
# The actual current/explored fog arrays and both R8 textures stay unchanged;
# only the already-sampled 128x128 RGB minimap producer uses deltas.
# Normal 337, R218, Web and all older source gates retain parent behavior.
func _map_bitmap_delta_scope()->bool:
	if not OS.has_feature("web") and ParallelScope.scene(self) and sim!=null and sim.get_script()==ParallelScope.Model and sim.large_identity() and is_instance_valid(map_panel) and map_panel.realm_style:
		return true
	return super._map_bitmap_delta_scope()

# R337: the inherited final blank-ground dispatch already protects all
# actual actor/facility/keep/tower/resource/flag target picks. R46 lacked
# an override and deselected a production hall on a legitimate empty tap.
# Exact admitted R218 and native standard R102; retain explicit mode and
# input/placement/formation/paid training rule. No new model or saved state.
func _r337_direct_rally_eligible()->bool:
	if not ParallelScope.active_view(self) or get_tree().current_scene!=self or not is_processing_unhandled_input() or get_viewport().gui_disable_input or get_viewport().disable_3d:return false
	if not sim.r218_identity() and (OS.has_feature("web") or sim.open_identity!="v102_parallel_fronts_equal_neutral_model_v1"):return false
	if OS.has_feature("web") and not r272_web_route_gate_valid(false):return false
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
	if picked>=0 and picked<sim.sites.size() and _r420_site(sim.sites[picked]) and (not _r420_visible_site(picked) or sim.sites[picked].owner!=seat or not sim.sites[picked].done):return false
	var ok:bool=super.select_facility(picked)
	if ok and _r420_site(sim.sites[picked]):
		deck_facility_seen=picked;deck_category="train";status=_r420_local_summary(picked);refresh_deck();return true
	if ok and r410_wall_site(sim.sites[picked]):
		status="已選城門｜己方及盟軍通行，敵方不可通過。" if sim.sites[picked].kind==ParallelScope.Model.R411_GATE else "已選石牆｜防禦建築，沒有訓練。"
		var repair:Dictionary=sim.r414_fort_repair_quote(seat,picked)
		if not repair.is_empty():status="選村民點%s維修｜下次+%d耐久・%d木。"%[facility_name(sim.sites[picked].kind),ceili(repair.amount),repair.wood]
		return true
	if ok and _r337_direct_rally_eligible():
		status="已選%s｜點空地設定新兵集合點。" % facility_name(sim.sites[selected_facility].kind)
	return ok

func direct_production_rally_from_blank(screen:Vector2,cell:Vector2i)->bool:
	# Called exclusively by the real final native no-target branch at
	# actual tap/click. Never handle DOWN/drag/pinch, actor/stock picks or
	# alter existing queued production; native set_rally owns legality.
	if not _r337_direct_rally_eligible() or not touch.positions.is_empty():return false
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

# R345: actual contextual native ground order (ordinary point and semantic
# bridge) now arranges pure-military cohorts across a full frontage.
# Single, mixed civil/military, loaded, unknown, placement and older route
# orders still use the exact inherited dispatch. No save or actor schema.
const R345SixFormation=preload("res://frontier_r345_six_military_formation.gd")
var r345_formation_tick:=-1
var r345_formation_model_id:=0
var r345_formation_anchor:=Vector2i.ZERO
var r345_formation_goals:Dictionary={}

func _r474_private_formation_route()->bool:
	return OS.has_feature("web") and R402Gate.exact_args(OS.get_cmdline_user_args()) and r402_web_route_gate_valid(false) and not _r455_team_spectator_active()

func r345_formation_current_at(cell:Vector2i)->bool:
	return ParallelScope.active_view(self) and R345SixFormation.admitted(sim,_r474_private_formation_route()) and r345_formation_model_id==sim.get_instance_id() and r345_formation_tick==sim.ticks and r345_formation_anchor==cell and not r345_formation_goals.is_empty()

func r345_formation_expected_goal(id:int,cell:Vector2i)->Variant:
	# Only for the synchronous semantic order postcondition below. Does not
	# expose hidden targets or accept a client-provided formation slot.
	return r345_formation_goals.get(id,null) if r345_formation_current_at(cell) else null

func group_move(cell:Vector2i)->bool:
	r345_formation_tick=-1;r345_formation_model_id=0;r345_formation_goals.clear()
	var private_web:bool=_r474_private_formation_route()
	if not ParallelScope.active_view(self) or not R345SixFormation.admitted(sim,private_web) or get_tree().current_scene!=self or not is_processing_unhandled_input() or get_viewport().gui_disable_input or get_viewport().disable_3d:
		return super.group_move(cell)
	if OS.has_feature("web") and not private_web and not r272_web_route_gate_valid(false):return super.group_move(cell)
	if match_paused or orientation_suspended or transition_pending or match_menu_open() or expanded_map_open() or debrief!=null or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or selected_group.size()<2:
		return super.group_move(cell)
	var planned:Dictionary=R345SixFormation.issue(sim,seat,picked_units(),cell,visible_now,private_web)
	if planned.is_empty():return super.group_move(cell)
	if planned.ordered.is_empty():
		status="未能完整排列部隊｜原有指令保留，請揀另一片可見空地。"
		return false
	r345_formation_anchor=cell;r345_formation_tick=sim.ticks;r345_formation_model_id=sim.get_instance_id()
	for row:Dictionary in planned.orders:
		if row.id in planned.ordered:r345_formation_goals[row.id]=row.goal
	return true

# Idempotent contextual harvesting only after an actual same-source
# settled native worker is already earning load time. Retargeting,
# interrupted/path-blocked work, cargo delivery and other roles retain
# the original model gather API. No AI/model/resource rule is changed.
var repeated_home_work:int=0
var newly_issued_gather:int=0
func _preserve_repeated_home_work(id:int,node:int)->bool:
	if not ParallelScope.active_view(self) or sim.open_identity!="v102_parallel_fronts_equal_neutral_model_v1" or match_paused or orientation_suspended or transition_pending or match_menu_open() or expanded_map_open() or debrief!=null or staff_overview or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or not sim._can_order(seat):return false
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
# R441: a human's ordinary resource tap while carrying a home bundle
# records a replacement gather intent, never discards or pre-credits cargo.
# Only the exact fresh-only R402 Web route opts in. Nothing is serialized.
var r441_gather_after_delivery:Dictionary={}
var r441_gather_delivery_model:WeakRef
var r441_gather_delivery_signal:Callable
var r441_gather_point_active:bool=false
var r441_gather_deferred_count:int=0
var r441_gather_same_count:int=0
var r441_gather_target_kind:int=-1

func _r441_gather_scope()->bool:
	return OS.has_feature("web") and R402Gate.exact_args(OS.get_cmdline_user_args()) and r402_web_route_gate_valid(false) and not title_active and not transition_pending and not staff_overview and seat==0

func _r441_gather_disconnect():
	var model:RefCounted=(r441_gather_delivery_model.get_ref() if r441_gather_delivery_model!=null else null) as RefCounted
	if is_instance_valid(model) and r441_gather_delivery_signal.is_valid() and model.is_connected("resource_deposited",r441_gather_delivery_signal):model.disconnect("resource_deposited",r441_gather_delivery_signal)
	r441_gather_delivery_model=null
	r441_gather_delivery_signal=Callable()
	r441_gather_after_delivery.clear()
	r441_gather_point_active=false

func _r441_gather_connect(router:Node):
	_r441_gather_disconnect()
	if not _r441_gather_scope():return
	var cb:=Callable(self,"_r441_gather_delivered").bind(sim.get_instance_id(),router.r122_route_epoch)
	if sim.connect("resource_deposited",cb)!=OK:return
	r441_gather_delivery_model=weakref(sim)
	r441_gather_delivery_signal=cb

func _r441_gather_current()->bool:
	return _r441_gather_scope() and r441_gather_delivery_model!=null and is_same(r441_gather_delivery_model.get_ref(),sim) and r441_gather_delivery_signal.is_valid() and sim.is_connected("resource_deposited",r441_gather_delivery_signal)

func _r441_home_stock(id:int,require_left:bool=true)->Dictionary:
	if id<0 or id>=sim.stock.size() or id not in sim.players[seat].stocks:return {}
	var p:Dictionary=sim.stock[id]
	if p.id!=id or p.owner!=seat or p.source>=0 or p.kind not in [0,1,2] or p.has("farm_site") or p.has("woodlot_site") or (require_left and p.left<=0):return {}
	return p

func _r441_visible_target(id:int)->Dictionary:
	var p:=_r441_home_stock(id)
	return p if not p.is_empty() and visible_now(p.pos) and sim._visible(seat,p.pos) else {}

func _r441_gather_name(kind:int)->String:
	return ["糧食","木材","鐵礦"][kind]

func _r441_defer_gather(id:int,node:int)->bool:
	if not r441_gather_point_active or not _r441_gather_current() or id not in picked_units():return false
	var a:Dictionary=sim._actor(seat,id,true)
	if a.is_empty() or a.mode!="gather" or a.phase!="deliver" or a.cargo<=0 or not visible_now(a.pos) or not sim._visible(seat,a.pos):return false
	var origin:=_r441_home_stock(a.job,false)
	var target:=_r441_visible_target(node)
	if origin.is_empty() or target.is_empty() or origin.kind!=a.material:return false
	# The actual native contextual callback supplied this stock; validate
	# ordinary home-stock route from the existing delivery destination.
	# This is only a read-only route preflight; the real gather runs later.
	if node==a.job:
		r441_gather_after_delivery.erase(id)
		r441_gather_same_count+=1
		return true
	if sim._search(sim._deposit_target(a),sim.map.area(target.pos,3),sim._home_gather_route_seat(a,node),seat).is_empty():return false
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	r441_gather_after_delivery[id]={"model":sim.get_instance_id(),"epoch":router.r122_route_epoch,"origin":a.job,"material":a.material,"amount":a.cargo,"target":node,"kind":target.kind,"delivery_tick":-1}
	r441_gather_deferred_count+=1;r441_gather_target_kind=target.kind
	return true

func _r441_gather_delivered(owner:int,id:int,kind:int,amount:int,_crop:int,model:int,epoch:int):
	if owner!=seat or not _r441_gather_current() or sim.get_instance_id()!=model or not r441_gather_after_delivery.has(id):return
	var row:Dictionary=r441_gather_after_delivery[id]
	if row.model!=model or row.epoch!=epoch or row.delivery_tick>=0 or row.material!=kind or row.amount!=amount:return
	var a:Dictionary=sim._actor(seat,id,true)
	# Signal is emitted only after original bank credit and cargo clear, but
	# before _work_gather's own seek reset/requeue. Do not alter this callback.
	if a.is_empty() or a.mode!="gather" or a.phase!="deliver" or a.job!=row.origin or a.cargo!=0 or a.material!=-1:return
	row.delivery_tick=sim.ticks

func _r441_prune_gather():
	for id:int in r441_gather_after_delivery.keys():
		var row:Dictionary=r441_gather_after_delivery[id]
		var a:Dictionary=sim._actor(seat,id,true)
		var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
		if row.model!=sim.get_instance_id() or row.epoch!=router.r122_route_epoch or a.is_empty() or _r441_visible_target(row.target).is_empty() or a.mode!="gather" or a.phase!="deliver" or a.job!=row.origin or a.material!=row.material or a.cargo!=row.amount:
			r441_gather_after_delivery.erase(id)
			if id in picked_units():status="已取消交收後採集安排；原有有效指令保留。"

func advance_one():
	# Exactly one inherited native simulation tick first. It performs the
	# old cargo delivery and original work continuation before retargeting.
	if r441_gather_after_delivery.is_empty():super.advance_one();return
	if not _r441_gather_current():r441_gather_after_delivery.clear();super.advance_one();return
	_r441_prune_gather()
	var tick:int=sim.ticks
	super.advance_one()
	if sim.ticks!=tick+1:return
	if not _r441_gather_current():r441_gather_after_delivery.clear();return
	for id:int in r441_gather_after_delivery.keys():
		var row:Dictionary=r441_gather_after_delivery[id]
		if row.delivery_tick!=sim.ticks:continue
		# Consume exactly once, even if the new ordinary gather is rejected.
		r441_gather_after_delivery.erase(id)
		var a:Dictionary=sim._actor(seat,id,true)
		var target:=_r441_visible_target(row.target)
		if a.is_empty() or target.is_empty() or a.cargo!=0 or a.material!=-1 or a.mode not in ["gather","idle"] or a.phase!="seek":
			if id in picked_units():status="已完成交收；新採集目標已不可用。"
			continue
		var accepted:bool=super.player_gather(id,row.target)
		if accepted:
			if r301_battle_hud!=null:r301_battle_hud.opening_gather(id,row.target)
			if id in picked_units():status="已交收，村民出發採集%s。" % _r441_gather_name(row.kind)
		elif id in picked_units():status="已完成交收；新採集路徑不可用，保留原有效工作。"

func player_move(id:int,to:Vector2i)->bool:
	var accepted:bool=super.player_move(id,to)
	if accepted:r441_gather_after_delivery.erase(id)
	if accepted and r301_battle_hud!=null:r301_battle_hud.opening_move(id,to)
	return accepted

func player_gather(id:int,node:int)->bool:
	if _r441_defer_gather(id,node):return true
	if _preserve_repeated_home_work(id,node):
		repeated_home_work+=1
		# Current task acknowledged; native work/path/cargo stays byte-for-byte.
		show_order_feedback("gather",sim.stock[node].pos)
		if r301_battle_hud!=null:r301_battle_hud.opening_gather(id,node)
		return true
	var accepted:bool=super.player_gather(id,node)
	if accepted:
		r441_gather_after_delivery.erase(id)
		newly_issued_gather+=1
		if r301_battle_hud!=null:r301_battle_hud.opening_gather(id,node)
	return accepted

func point(screen:Vector2):
	if _r455_team_spectator_active():return
	if pending==R440_JOB_PENDING:_r440_point(screen);return
	if sim!=null and pending==ParallelScope.Model.R420_HUB:_r420_point(screen);return
	repeated_home_work=0;newly_issued_gather=0
	r441_gather_deferred_count=0;r441_gather_same_count=0;r441_gather_target_kind=-1
	r441_gather_point_active=_r441_gather_current() and not match_paused and not orientation_suspended and not match_menu_open() and not expanded_map_open() and debrief==null and pending.is_empty() and not rally_mode and construction_retreat_actor<0 and not get_viewport().gui_disable_input and not get_viewport().disable_3d
	super.point(screen)
	r441_gather_point_active=false
	if r441_gather_deferred_count>0:
		status="%d名村民先交收，再轉採%s；已出發%d名。" % [r441_gather_deferred_count,_r441_gather_name(r441_gather_target_kind),newly_issued_gather] if newly_issued_gather>0 else "%d名村民先交收，再轉採%s。" % [r441_gather_deferred_count,_r441_gather_name(r441_gather_target_kind)]
		return
	if r441_gather_same_count>0 and newly_issued_gather==0:
		status="村民先交收，再繼續原有採集。"
		return
	if repeated_home_work>0 and newly_issued_gather==0:
		status="村民繼續採集；原有工作進度保留。"

# In the exact current native route, an active military squad tapping known
# walkable empty ground must not attack solely because a hostile rig's
# 22px center halo overlaps it. Preserve the strict direct radius, the
# actual conservative rendered rig+equipment bounds plus a 3px margin.
# Unknown geometry, context structures, workers, unseen cells and Web stay
# with the old behavior. The base dispatch still owns actual attack/move.
func hostile_context_forgiving_hit(id:int,screen:Vector2,cell:Vector2i)->bool:
	if OS.has_feature("web") or not ParallelScope.active_view(self) or sim.open_identity!="v102_parallel_fronts_equal_neutral_model_v1" or get_tree().current_scene!=self or not is_processing_unhandled_input() or get_viewport().gui_disable_input or get_viewport().disable_3d:return true
	if match_paused or orientation_suspended or match_menu_open() or expanded_map_open() or debrief!=null or not pending.is_empty() or rally_mode or construction_retreat_actor>=0:return true
	var ids:Array=picked_units()
	if ids.is_empty():return true
	for own_id:int in ids:
		var a:Dictionary=sim._actor(seat,own_id)
		if a.is_empty() or a.kind not in ["spear","armour","horse","bow","siege_crew"] or not visible_now(a.pos) or not sim._visible(seat,a.pos):return true
	if not preview_worker_tap_clear_ground(screen) or not sim._free(cell):return true
	# Any occupied visible ground cell retains the original forgiving hit.
	for a:Dictionary in sim.r435_exposed_people():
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

func exact_open_pad_fallback_active()->bool:return _lab_scope() and not staff_overview
func preview_worker_tap_scope()->bool:return exact_open_pad_fallback_active()
# Match the existing native 2P/4P first-touch direct-body policy.
# Only initial single-finger TAP fallback uses this temporary flag;
# captured current worker intent and active contextual orders stay original.
func r98_native_first_touch_strict_actor()->bool:
	return ParallelScope.active_view(self) and preview_first_worker_tap_active()

func _show_lab_menu():
	_r441_gather_disconnect()
	if is_instance_valid(r420_ink):r420_ink.hide()
	r420_armed_flag=-1;r420_preview_active=false;r420_preview_confirmable=false;r420_armed_model=0
	_native_foundation_touch_hide()
	selected_paid_queue.reset()
	_r272_release_route_hold();r272_route_release.clear()
	_r402_release_route_hold();r402_route_release.clear()
	_r142_light_reset_lighting();r359_spear.reset();r366_horse.reset();r249_six_bow.reset();r159_six_archer.reset();r316_worker.reset();r293_woodland.reset();r121_paid_forge.reset();r116_market_hd.reset();r114_authored_market.reset();r142_keep.reset();native_six_workyards.reset();r142_ground.reset();r70_native_hd.reset()
	r86_tactical_camera_receipt.clear()
	set_process(false)
	lab_ready=false;title_active=true;lab_count=0;lab_wide=false;lab_new_pending=false;transition_pending=false
	if sim!=null and sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
	if is_instance_valid(world):
		remove_child(world);world.queue_free()
	for level in get_children():
		if level is CanvasLayer:
			remove_child(level);level.queue_free()
	world=null;pause_ui=null;debrief=null;bots=null;title_screen=null
	lab_menu=CanvasLayer.new();lab_menu.name="ParallelFrontsPrivateTitle";add_child(lab_menu)
	var bg:=ColorRect.new();bg.color=Color("#16251c");lab_menu.add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var center:=CenterContainer.new();bg.add_child(center);center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var column:=VBoxContainer.new();center.add_child(column);column.add_theme_constant_override("separation",16)
	var heading:=Label.new();locale.label(heading,"title");heading.text="霧谷王旗｜平行三路前線";heading.add_theme_font_size_override("font_size",36);heading.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;column.add_child(heading)
	var detail:=Label.new();locale.label(detail);detail.text="六人戰場 · 3 對 3\n獨立新戰場，暫不提供儲存或續局";detail.add_theme_font_size_override("font_size",25);detail.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;column.add_child(detail)
	title_new=Button.new();title_new.name="NewParallelFrontsSix";title_new.text="開始六人平行前線";locale.button(title_new);title_new.custom_minimum_size=Vector2(340,100);title_new.add_theme_font_size_override("font_size",28);column.add_child(title_new)
	title_new.pressed.connect(request_lab_new.bind(6,true))
	if _large_direct_variant():heading.text="六人廣域前線（私人）";title_new.text="開始大型六人戰場"
	elif _r218_direct_variant() or _r272_routed_variant():heading.text="六人均衡鐵礦前線（私人）";title_new.text="開始均衡鐵礦前線"
	lab_status=Label.new();locale.label(lab_status);lab_status.text=("同等鐵礦服務距離｜實際戰局待驗證" if (_r218_direct_variant() or _r272_routed_variant()) else "對稱初始路距｜AI 戰略尚未完整驗證");lab_status.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;column.add_child(lab_status)

func start_lab(count:int,wide:bool)->bool:
	if count!=6 or not wide or not title_active or transition_pending:return false
	var routed_web:bool=_r272_routed_variant()
	var routed_r102_web:bool=_r402_routed_variant()
	var routed_practice:bool=r_native_six_practice_mode()
	# No unadmitted standalone/direct six Web start or fallback to R102.
	if OS.has_feature("web") and (routed_web==routed_r102_web):return false
	var r:=ParallelEntry.start(ParallelScope.PRACTICE_PRESET if routed_practice else (ParallelScope.LARGE_PRESET if _large_direct_variant() else (ParallelScope.R218_PRESET if (_r218_direct_variant() or routed_web) else ParallelScope.PRESET)),count,session_seed)
	last_start={"entry":r.get("ok",false),"error":r.get("error",""),"controller":(ParallelScope.practice_controller(r.get("model"),r.get("bot")) if routed_practice else ParallelScope.controller(r.get("model"),r.get("bot"))),"difficulty_profile":("practice" if routed_practice else "normal"),"precinct":Precinct.ready(),"grand_controls":GrandControls.assets_ready(),"storehouse":StorehouseArt.prepare()}
	if not last_start.entry or not last_start.controller or not last_start.precinct or not last_start.grand_controls or not last_start.storehouse:
		if is_instance_valid(lab_status):lab_status.text="六人地圖未能建立｜未修改存檔"
		return false
	set_process(false)
	if sim!=null and sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
	sim=r.model;session_seed=r.seed;lab_count=6;lab_wide=true;lab_ready=true;lab_error="";realm_difficulty="normal"
	# Build real view with old controller selection and old save UI disabled.
	enable_bots=false
	var ok:=rebuild_map_view("grand_estates_realm","stronghold")
	last_start["rebuild"]=ok
	if not ok:
		_show_lab_menu();lab_status.text="未能重建六人戰場";return false
	bots=r.bot;enable_bots=true
	last_start["pause_mount"]=_mount_parallel_pause()
	last_start["bound_controller"]=ParallelScope.view_controller(self)
	last_start["view_scope"]=ParallelScope.active_view(self)
	last_start["no_legacy_save_button"]=is_instance_valid(pause_ui) and not is_instance_valid(pause_ui.save_button)
	if not last_start.pause_mount or not last_start.bound_controller or not last_start.view_scope or not last_start.no_legacy_save_button:
		_show_lab_menu();lab_status.text="未能建立獨立六人控制器";return false
	if is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text=_native_six_pause_mode_label()
	# Reuse existing native field-console hierarchy only after six route
	# controller + real no-save pause UI are bound. Old UI survives HOLD.
	if ParallelScope.active_view(self) and (sim.r218_identity() or not OS.has_feature("web") or routed_r102_web):
		r301_battle_hud=R301HUD.new()
		if not r301_battle_hud.mount(self):r301_battle_hud=null
		elif not routed_practice and not sim.large_identity() and not sim.r218_identity() and not OS.has_feature("web"):r301_battle_hud.fresh_opening(self)
		last_start["r301_native_hud_mounted"]=r301_battle_hud!=null
	if (routed_r102_web or routed_practice) and not last_start.get("r301_native_hud_mounted",false):
		_show_lab_menu();lab_status.text="六人原生介面未能建立";return false
	# Apply one actual native camera plan before first process tick.
	r86_tactical_camera_receipt=R86TacticalCamera.apply(self,true)
	# Hold only the already admitted R402 fresh scene before the same
	# synchronous art binding. The original router remains the sole
	# owner of tick-zero verification and subsequent input release.
	if routed_r102_web and not _r402_hold_web_route():
		_show_lab_menu();lab_status.text="六人 R102 戰場輸入保護未能建立";return false
	# Fresh 389 may now qualify the original-HD ground only. Keep/dressed
	# stone/ridge/lighting and post-save restored masks retain prior gates.
	r142_ground.bind(self)
	r142_keep.bind(self)
	if not sim.large_identity():
		_r142_light_apply_lighting()
	if routed_r102_web:return true
	if routed_web:
		# Router must confirm the actual alternate model, six keeps,
		# native five AIs, fog and no-save UI before the game clock/input.
		if not _r272_hold_web_route():
			_show_lab_menu();lab_status.text="六人戰場輸入保護未能建立";return false
		return true
	set_process(true)
	return true

# Preserve existing real pause-button geometry; mount actual no-save
# lifecycle with visible confirmation. No hidden or fabricated commands.
func _mount_parallel_pause()->bool:
	if not is_instance_valid(pause_ui):return false
	var old=pause_ui
	var parent:=old.get_parent() as Control
	if parent==null:return false
	var anchors:Array=[old.open_button.anchor_left,old.open_button.anchor_top,old.open_button.anchor_right,old.open_button.anchor_bottom]
	var offsets:Array=[old.open_button.offset_left,old.open_button.offset_top,old.open_button.offset_right,old.open_button.offset_bottom]
	parent.remove_child(old);old.queue_free()
	pause_ui=NativeSixManualPause.new(r_native_large_save_mode(),r_native_six_practice_mode()) if r_native_six_save_mode() else ParallelPause.new()
	pause_ui.mount_fresh(parent,locale,map_panel.back(false),realm_high_quality)
	pause_ui.open_button.anchor_left=anchors[0];pause_ui.open_button.anchor_top=anchors[1];pause_ui.open_button.anchor_right=anchors[2];pause_ui.open_button.anchor_bottom=anchors[3]
	pause_ui.open_button.offset_left=offsets[0];pause_ui.open_button.offset_top=offsets[1];pause_ui.open_button.offset_right=offsets[2];pause_ui.open_button.offset_bottom=offsets[3]
	pause_ui.toggle_requested.connect(toggle_match_pause)
	pause_ui.quality_requested.connect(toggle_realm_render_quality)
	pause_ui.return_requested.connect(_request_parallel_title)
	pause_ui.confirm_requested.connect(_confirm_parallel_title)
	if pause_ui is NativeSixManualPause:pause_ui.manual_save_requested.connect(r_native_six_request_manual_save)
	pause_ui.set_paused(match_paused,false)
	return not is_instance_valid(pause_ui.save_button) and is_instance_valid(pause_ui.find_child("ReturnPocketTitle",true,false))

func _request_parallel_title():
	if not save_busy and ParallelScope.active_view(self) and match_paused and pause_ui is ParallelPause:
		pause_ui.ask("title","返回主選單？未儲存進度不保留；可從六人核驗本機存檔恢復。" if r_native_six_save_mode() else "返回主選單？此戰局未提供儲存，進度將不保留。")
func _confirm_parallel_title(action:String):
	if not save_busy and action=="title" and ParallelScope.active_view(self) and match_paused and pause_ui is ParallelPause:
		_finish_parallel_title.call_deferred(sim.get_instance_id())
func _finish_parallel_title(model_id:int):
	if not save_busy and ParallelScope.active_view(self) and match_paused and sim.get_instance_id()==model_id:
		if not _r122_return_to_shared_title():
			if r_native_six_practice_mode() or (OS.has_feature("web") and (ParallelScope.Model.r272_web_requested() or r402_web_model_admitted())):
				if is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="返回主選單未能核對｜仍在暫停"
			else:_show_lab_menu()

func _publish_web_readback():
	# Combined native-only route: do not mount old optional Three transport.
	# The original native world and physical controls remain authoritative.
	if not OS.has_feature("web"):return
	var vp:=get_viewport().get_visible_rect()
	var buttons:Array=[]
	if title_active and is_instance_valid(title_new) and title_new.is_inside_tree() and title_new.is_visible_in_tree():
		var rect:=title_new.get_global_rect()
		var clip:=rect.intersection(vp)
		if clip.size.x>0. and clip.size.y>0.:
			buttons.append({"name":String(title_new.name),"enabled":not title_new.disabled,"rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"clip":[clip.position.x,clip.position.y,clip.size.x,clip.size.y]})
	var active:=ParallelScope.active_view(self)
	var result:Dictionary={"schema":"vc-r46-parallel-fronts-six-readback/1","viewport":[vp.size.x,vp.size.y],"title":title_active,"transition":transition_pending or lab_new_pending,"buttons":buttons,"active":active,"paused":match_paused if active else false,"tick":sim.ticks if active else -1,"seats":sim.players.size() if active else 0,"keep_nodes":keep_views.size() if active else 0,"fog_size":sight_now.size() if active else 0,"model_bound":active,"mount":last_start,"save_mode":"fresh_only_codec_unqualified"}
	r122_native_readback_seq+=1
	var active_web:bool=active and ParallelScope.Model.r272_web_requested() and sim.r218_identity()
	var active_r102_web:bool=active and r402_web_model_admitted()
	var input_ready:bool=active and r272_hold_model==0 and r402_hold_model==0 and (not active_r102_web or r402_web_route_gate_valid(false)) and not match_paused and not orientation_suspended and debrief==null and not match_menu_open() and not expanded_map_open() and sim.winner<0 and is_processing() and not get_viewport().gui_disable_input
	result.merge({"schema":"vc-r122-six-native-readback/1","profile":(R402Gate.PROFILE if active_r102_web else ("vc-r272-private-six-balanced-web/1" if active_web else ParallelScope.PROFILE)),"geometry":(sim.map.mirror_layout_id if active else ""),"model":(sim.open_identity if active else ""),"actual_model_instance":(str(sim.get_instance_id()) if active else ""),"sequence":r122_native_readback_seq,"native_canvas_only":true,"renderer_created":false,"native_draw_lease":false,"input_allowed":input_ready,"native_observed_ms":Time.get_ticks_msec(),"actual_route_release":(r402_route_release if active_r102_web else r272_route_release).duplicate(true)},true)
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	if router!=null:result["route_epoch"]=router.r122_route_epoch
	if active:
		result.merge(_r122_observe_current_native_input(input_ready),true)
		if input_ready:result["r316_native_local_placement"]=_r316_current_placement_candidates(result.get("world_input_exclusions",[]))
		result["r142_native_ground"]=r142_ground.receipt(self)
		result["r142_native_keep"]=r142_keep.receipt(self)
		result["r142_native_lighting"]=_r142_light_current_lighting_receipt()
		result["r301_native_hud"]=r301_battle_hud.receipt(self) if r301_battle_hud!=null else {"schema":"vc-r301-six-native-field-hud/1","actual_mounted":false}
		result["r293_native_woodland"]=r293_woodland.receipt(self)
		result["r402_mature_berry_thicket"]=PhotoBerry.mature_receipt(self)
		result["r316_native_worker_wool"]=r316_worker.receipt(self)
		result["r359_native_six_authored_spear"]=r359_spear.six_receipt(self)
		result["r366_native_six_authored_cavalry"]=r366_horse.six_receipt(self)
		result["r159_native_six_archer_wool"]=r159_six_archer.receipt(self,true)
		result["r350_native_home_ore"]=r350_six_ore_receipt()
		result["native_authored_market"]=r114_authored_market.receipt(self)
		result["native_market_semantic_hd"]=r116_market_hd.receipt(self)
		result["native_paid_forge_authored"]=r121_paid_forge.receipt(self)
		result["native_six_local_workyards"]=native_six_workyards.receipt(self)
		result["r356_native_paid_house_progress"]=r356_construction_receipt()
	JavaScriptBridge.eval("window.ValleyCrownR122SixNativeReadback=Object.assign("+JSON.stringify(result)+",{published_browser_ms:performance.now()})",true)

func set_match_paused(paused:bool,background:bool=false):
	if paused and is_instance_valid(r420_ink):r420_ink.hide()
	super.set_match_paused(paused,background)
	if _lab_scope() and is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text=_native_six_pause_mode_label()
# Legacy R334 deliberately hides unsupported rematches. Admit only the
# exact established native R102 six-player route, using its ordinary
# fresh model/controller and preserving every named save.
func _native_r102_rematch_ready()->bool:
	return not OS.has_feature("web") and not r_native_six_practice_mode() and r_native_six_save_mode() and _lab_scope() and ParallelScope.active_view(self) and sim.open_identity==ParallelScope.Model.PARALLEL_MODEL_ID and sim.winner>=0 and debrief!=null and not title_active and not transition_pending and not match_paused and not save_busy

func refresh_result():
	super.refresh_result()
	if not _native_r102_rematch_ready():return
	var again:=debrief.layer.find_child("DebriefRematch",true,false) as Button
	if is_instance_valid(again):again.text="再戰六人前線";again.show()

func command(action:String):
	if _r455_team_spectator_active() and action not in ["home","open_match_menu","close_match_menu"]:return
	if action=="r440_worker_rally":_r440_arm();return
	if action=="r440_clear_rally":_r440_clear();return
	if pending==R440_JOB_PENDING:_r440_cancel()
	if action=="r435_worker_refuge":_r435_issue_refuge();return
	if action=="r435_keep_exit":_r435_issue_exit();return
	if action=="r420_hub_build":_r420_arm();return
	if action=="r420_hub_hire":_r420_hire();return
	if action=="r410_wall_build":_r410_arm_wall();return
	if action=="r413_gate_build":_r413_arm_gate();return
	if action=="rematch" and _native_r102_rematch_ready():
		# Newer product parent may have an armed repeat-placement session.
		# Retire that UI state before leaving the old finished battlefield.
		if has_method("_native_repeat_clear"):call("_native_repeat_clear",true)
		native_six_last_manual.clear()
		native_six_last_restore.clear()
		_show_lab_menu()
		start_lab(6,true)
		return
	super.command(action)

func return_to_launch_title():
	if _lab_scope() and sim.winner>=0 and not _r122_return_to_shared_title():
		# Web direct six restarts are intentionally prohibited. Preserve the
		# genuine end-state rather than dropping into an unusable standalone title.
		if not (OS.has_feature("web") and (ParallelScope.Model.r272_web_requested() or r402_web_model_admitted())):_show_lab_menu()
# Block all inherited view save/restore entry points, even direct invocation.
func restore_lab_text(_text:String)->bool:return false
func restore_lab_witness(_w,_count:int,_sha:String)->bool:return false
func capture_realm_session()->Dictionary:return {"ok":false,"error":"parallel_codec_not_qualified"}
func _capture_realm_session_for_save(_tx)->Dictionary:return {"ok":false,"error":"parallel_codec_not_qualified"}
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
	_r441_gather_disconnect()
	selected_paid_queue.reset()
	_r272_release_route_hold()
	_r402_release_route_hold()
	_r142_light_reset_lighting();r359_spear.reset();r366_horse.reset();r249_six_bow.reset();r159_six_archer.reset();r316_worker.reset();r293_woodland.reset();r121_paid_forge.reset();r116_market_hd.reset();r114_authored_market.reset();r142_keep.reset();native_six_workyards.reset();r142_ground.reset();r70_native_hd.reset()
	if six_render_bridge!=null:
		six_render_bridge.dispose();six_render_bridge=null
	super._exit_tree()

# Existing native Home button still pans first; zoom only after explicit
# Home from broad view. Pinch/wheel, map jumps and manual closer zoom stay.
# Exact source-rendered 512px portraits already admitted on native 4P.
# The same source-role art applies to exact native six-player controls;
# the existing private Web R218 route remains separately gated.
const R301_PORTRAITS={"villager":{"path":"res://ui/portraits/r93/villager.png","sha":"e8e3df4b51be0e3c61ceb0531d1153ce2527a4aa3a5b389928cc72cd64beee45"},"archer":{"path":"res://ui/portraits/r93/archer.png","sha":"3e1bb84b89ec9b2cd4ba4f0bf3c63cd56516b7a6988aa59b706b13477d769afe"},"barracks":{"path":"res://ui/portraits/r104/barracks.png","sha":"bcf6ef672dfc29720e538027de8d15d8d030a37fb1eaf65a3c02728cb7abbd30"},"stable":{"path":"res://ui/portraits/r104/stable.png","sha":"4049070117a066b0984ab0c7bad5e93be7f6c77fd9e66d65cced2ebef0b20aec"},"house":{"path":"res://ui/portraits/r104/house.png","sha":"bce446013e6eb3ffff9e4787e799138b77425c45df3684b3dadee63145d8d8ac"},"farm":{"path":"res://ui/portraits/r104/farm.png","sha":"0bc6925311eb01849d3a4375a9de00d0553ee8aa83f0d576c29483356687b2df"},"storehouse":{"path":"res://ui/portraits/r104/storehouse.png","sha":"b4e55a9b8a33b03e694c0e9b50afbdbcc5960adca3fd0d9cc346eaf21fc05691"}}
func command_portrait(kind:String)->Texture2D:
	if kind in [ParallelScope.Model.R411_GATE,"r413_gate"] and ResourceLoader.exists(R413_GATE_ICON):return load(R413_GATE_ICON) as Texture2D
	if kind in [ParallelScope.Model.R410_WALL,"r410_wall"] and ResourceLoader.exists(R410_ICON):return load(R410_ICON) as Texture2D
	if _lab_scope() and (sim.r218_identity() or r402_web_model_admitted() or (not OS.has_feature("web") and not staff_overview)) and seat==0 and enable_art_portraits and R301_PORTRAITS.has(kind):
		var pin:Dictionary=R301_PORTRAITS[kind]
		var key:String="r301:"+kind
		if not portrait_textures.has(key):
			# Source PNG bytes are pinned in the build ledger; exported
			# PCK may contain only imported Texture2D, not raw PNG bytes.
			if ResourceLoader.exists(pin.path,"Texture2D"):
				var tex:=load(pin.path) as Texture2D
				if tex!=null and tex.resource_path==pin.path and tex.get_size()==Vector2(512,512):portrait_textures[key]=tex
		if portrait_textures.has(key):return portrait_textures[key]
	return super.command_portrait(kind)

func _r102_reflow():
	_r455_present_spectator()
	if r301_battle_hud!=null and is_instance_valid(r301_battle_hud.root) and r301_battle_hud.root.is_inside_tree():
		# During temporary staff/modal states never run old anchored layout
		# against already reparented controls. Resume on genuine active view.
		if r301_battle_hud.active(self):r301_battle_hud.reflow(self)
		return
	super._r102_reflow()

# The native R102 model retains defeated actor history; only the
# actual current view retires its visual nodes, exactly as R51 does.
# Keep Web/R218 candidate presentation and all actual living actors.
var native_r102_defeated_actor_visual_scope:bool=false
func actor_view_presentable(actor:Dictionary)->bool:
	return sim.r435_actor_exposed(actor.id) and (not native_r102_defeated_actor_visual_scope or sim._live(actor.seat))

# R455: the standard six-seat player's own keep has genuinely fallen,
# but the match still belongs to the living teams. One presentation
# reset per actual model; no new save field, fake death, early result,
# new fog/sight, or changes to original model/AI ticks.
const R455_SPECTATOR_TEXT="主城失守｜觀戰隊友，戰局尚未結束"
var r455_spectator_model:int=0
func _r455_team_spectator_active()->bool:
	if sim==null or not ParallelScope.active_view(self) or sim.open_identity!=ParallelScope.Model.PARALLEL_MODEL_ID or sim.r218_identity() or sim.large_identity() or r_native_six_practice_mode():return false
	if OS.has_feature("web") and not r402_web_route_gate_valid(false):return false
	return sim.winner<0 and sim.players[seat].hp<=0. and not sim._can_order(seat)

func _r455_clear_personal_orders():
	if not _r455_team_spectator_active() or r455_spectator_model==sim.get_instance_id():return
	r455_spectator_model=sim.get_instance_id()
	# Restore original GUI ownership of a reparented cancel button first.
	compact_grid_restore_target()
	if has_method("_native_repeat_clear"):call("_native_repeat_clear",false)
	selected=-1;selected_group.clear();selected_facility=-1
	clear_resource_inspection();_native_foundation_inspect_clear()
	pending="";rally_mode=false;construction_retreat_actor=-1;depot_abandon_confirm=false
	placement_ui_feedback.clear();r_guard_advance_selection.clear()
	r440_armed_source=-2;r440_armed_model=0
	r420_armed_model=0;r420_armed_flag=-1;r420_preview_active=false;r420_preview_confirmable=false
	r316_attempt_kind="";r316_cache_key.clear();r316_cached_preview.clear()
	r441_gather_after_delivery.clear();r441_gather_point_active=false
	if is_instance_valid(r420_ink):r420_ink.hide()
	if is_instance_valid(r316_ink):r316_ink.hide()
	r_touch_raw_ids.clear();preview_worker_tap.clear();touch.reset();_native_minimap_cancel_drag()
	r98_initial_touch_strict_actor=false
	if is_instance_valid(selection_box):selection_box.hide()
	order_feedback_remaining=0.
	if is_instance_valid(order_feedback_marker):order_feedback_marker.hide()
	if is_instance_valid(rally_marker):rally_marker.hide()
	selected_paid_queue.reset()
	compact_grid_want_open=false
	if r301_battle_hud!=null:r301_battle_hud.control_group_slots.clear()
	status=R455_SPECTATOR_TEXT
	# Web accessibility mirrors only the local truthful phase. Existing
	# finished-round announcement still owns actual team result.
	announce_round(R455_SPECTATOR_TEXT,"spectating")

func _r455_hide_paid_surface(control:Control):
	if not is_instance_valid(control):return
	for child:Node in control.find_children("*","Button",true,false):
		var b:=child as Button
		if b!=null:b.disabled=true
	var own_button:=control as Button
	if own_button!=null:own_button.disabled=true
	control.hide()

func _r455_present_spectator():
	if not _r455_team_spectator_active():return
	status=R455_SPECTATOR_TEXT
	# Reapply after the existing HUD refresh/reflow can repopulate buttons.
	# No signals replaced; actual navigation/minimap/pause and team debrief
	# are siblings of the retired paid command surface.
	_r455_hide_paid_surface(r102_command)
	if grand_controls!=null:
		for b:Button in grand_controls.buttons:_r455_hide_paid_surface(b)
		_r455_hide_paid_surface(grand_controls.economy_toggle)
		if is_instance_valid(grand_controls.caption):grand_controls.caption.text="主城失守"
	if r301_battle_hud!=null:
		for b in [r301_battle_hud.worker_button,r301_battle_hud.global_idle_button,r301_battle_hud.army_button]:
			if is_instance_valid(b):_r455_hide_paid_surface(b)
		for b:Button in r301_battle_hud.control_group_recalls:_r455_hide_paid_surface(b)
		for b:Button in r301_battle_hud.control_group_stores:_r455_hide_paid_surface(b)
		if is_instance_valid(r301_battle_hud.opening_guide):r301_battle_hud.opening_guide.hide()
	if is_instance_valid(realm_hud_title):realm_hud_title.text="觀戰"
	if is_instance_valid(realm_card):realm_card.hide()
	if is_instance_valid(selection_summary):selection_summary.hide()
	if is_instance_valid(native_muster_grid):native_muster_grid.hide()
	if is_instance_valid(hint_label):
		hint_label.text="主城失守｜觀戰隊友\n戰局尚未結束"
		hint_label.tooltip_text=R455_SPECTATOR_TEXT
		hint_label.show()
	if is_instance_valid(r102_feedback):r102_feedback.show()

func refresh(delta:float):
	_r455_clear_personal_orders()
	if pending==R440_JOB_PENDING and (not _r440_ui_scope() or r440_armed_model!=sim.get_instance_id()):_r440_cancel()
	native_r102_defeated_actor_visual_scope=not OS.has_feature("web") and ParallelScope.active_view(self) and sim._r341_r102_unit_pursuit()
	super.refresh(delta)
	selected_paid_queue.tick(self)
	r142_keep.r263_tick(self)
	_r316_update_placement_ink()
	_r420_update_ink()
	if pending==ParallelScope.Model.R420_HUB:
		for node in yard_nodes:node.hide()
	if _r420_ui_scope() and selected_facility>=0 and _r420_visible_site(selected_facility) and is_instance_valid(hint_label):hint_label.text=_r420_local_summary(selected_facility)
	if _r435_ui_scope() and _r435_keep_selected() and is_instance_valid(hint_label):hint_label.text=_r435_summary()
	_r455_present_spectator()

func focus_home():
	super.focus_home()
	if _lab_scope() and not title_active and not transition_pending and not match_paused and not orientation_suspended and pending.is_empty() and touch.positions.is_empty() and camera.size>=31.:
		var framed:Dictionary=R86TacticalCamera.apply(self,false)
		if framed.get("applied",false):r86_tactical_camera_receipt=framed

# Only called after the foregoing existing native pause confirmation/winner.
func _r122_return_to_shared_title()->bool:
	if sim!=null and sim.large_identity() and _large_direct_variant():
		_show_lab_menu();return true
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return router!=null and router.return_from_confirmed_match(self)

# Current native observational input data only. No synthetic input, no
# external authority, and no hidden enemy/stock export.
func _r122_observe_current_native_input(input_ready:bool)->Dictionary:
	var vp:Rect2=get_viewport().get_visible_rect()
	var exclusions:Array=[]
	if input_ready:
		for node:Node in find_children("*","Control",true,false):
			var ui:=node as Control
			if not is_instance_valid(ui) or not ui.is_visible_in_tree() or (ui.mouse_filter!=Control.MOUSE_FILTER_STOP and not ui is Button):continue
			var r:Rect2=ui.get_global_rect().intersection(vp)
			if r.has_area():exclusions.append([r.position.x,r.position.y,r.size.x,r.size.y])
	var rows:Array=[]
	if input_ready:
		for id:int in sim.players[seat].worker_ids:
			var a:Dictionary=sim._actor(seat,id,true)
			if a.is_empty() or not units.has(id) or not is_instance_valid(units[id]) or not units[id].is_visible_in_tree() or not visible_now(a.pos) or not sim._visible(seat,a.pos):continue
			var w:Vector3=units[id].position+Vector3.UP*.52
			if camera.is_position_behind(w):continue
			var at:Vector2=camera.unproject_position(w)
			if not vp.has_point(at) or exclusions.any(func(r):return Rect2(r[0],r[1],r[2],r[3]).has_point(at)):continue
			if preview_worker_tap_direct_id(at)!=id or not preview_worker_tap_clear_ground(at):continue
			rows.append({"id":id,"cell":[a.pos.x,a.pos.y],"point":[at.x,at.y],"mode":a.mode,"cargo":a.cargo,"native_classifier_direct_id":id,"actual_model_tick":sim.ticks})
	# Exact current native axial projection, not square substitution.
	var center:Vector2i=cell_at(ground_on_screen(vp.get_center()))
	var origin:Vector2=camera.unproject_position(where(center))
	var q:Vector2=camera.unproject_position(where(center+Vector2i.RIGHT))-origin
	var r:Vector2=camera.unproject_position(where(center+Vector2i.DOWN))-origin
	var picked:Array=picked_units()
	return {"width":sim.map.width,"radius":sim.map.radius,"hex":sim.map.hex,"current_b64":Marshalls.raw_to_base64(sight_now),"world_input_exclusions":exclusions,"own_current_worker_points":rows,"picked":picked,"pending":pending,"bank":sim.bank(seat),"ground":{"origin_cell":[center.x,center.y],"origin_point":[origin.x,origin.y],"q_axis":[q.x,q.y],"r_axis":[r.x,r.y]}}

const NativeSixCheckpoint=preload("res://frontier_native_six_view_checkpoint.gd")
const NativeSixSlot=preload("res://frontier_native_six_manual_slot.gd")
const NativeSixManualPause=preload("res://frontier_native_six_manual_pause.gd")
var native_six_last_manual:Dictionary={}
var native_six_last_restore:Dictionary={}
# Keep the old realm_difficulty rendering gate unchanged; exact route
# plus separate controller class is the authoritative native profile.
func r_native_six_practice_mode()->bool:
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return not OS.has_feature("web") and router!=null and router.has_method("practice_route_allowed") and router.practice_route_allowed(self)
func _native_six_pause_mode_label()->String:
	if r_native_six_practice_mode():return "練習｜較慢擴張・獨立存檔"
	return ("大型六人｜手動新增存檔及核驗續玩" if r_native_large_save_mode() else "六人｜手動新增存檔及核驗續玩") if r_native_six_save_mode() else "平行前線｜本次不儲存"
func r_native_large_save_mode()->bool:
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return ParallelScope.Model.large_save_native_requested() and router!=null and router.large_save_route_allowed(self)
func r_native_six_save_mode()->bool:
	if r_native_six_practice_mode():return NativeSixCheckpoint.new(false,true)._native_enabled()
	if ParallelScope.Model.large_native_requested():return r_native_large_save_mode()
	if not NativeSixCheckpoint.enabled():return false
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return router!=null and router.native_six_route_allowed(self)
func toggle_match_pause():
	if save_busy:return
	if pending==R440_JOB_PENDING:_r440_cancel()
	super.toggle_match_pause()
func r_native_six_request_manual_save():
	if save_busy or not NativeSixCheckpoint.new(r_native_large_save_mode(),r_native_six_practice_mode()).stable(self) or not pause_ui is NativeSixManualPause:return
	save_busy=true;pause_ui.set_manual_busy(true)
	_r_native_six_finish_save.call_deferred(sim.get_instance_id(),sim.ticks)
func _r_native_six_finish_save(model_id:int,tick:int):
	if not save_busy:return
	var result:Dictionary={"ok":false,"error":"save_changed_boundary"}
	if NativeSixCheckpoint.new(r_native_large_save_mode(),r_native_six_practice_mode()).stable(self) and sim.get_instance_id()==model_id and sim.ticks==tick and pause_ui is NativeSixManualPause:
		result=NativeSixSlot.new(r_native_large_save_mode(),r_native_six_practice_mode()).save_explicit(self)
	save_busy=false;native_six_last_manual=result
	if is_instance_valid(pause_ui) and pause_ui is NativeSixManualPause:
		pause_ui.set_manual_busy(false);pause_ui.report_saved(result)
func r_native_six_restore_from_router(router:Node)->bool:
	if not r_native_six_save_mode() or not title_active or transition_pending or staff_overview or _pocket_restoring or router!=get_node_or_null("/root/R121NativeMatchRouter"):return false
	var checked:Dictionary=router.take_six_resume_payload(self)
	if not checked.get("ok",false):return false
	var r:Dictionary=checked.payload
	if r.model.sites.any(func(site):return site.kind==ParallelScope.Model.R410_WALL and site.hp>0. and site.done) and not _r410_prepare_art():return false
	if r.model.sites.any(func(site):return site.kind==ParallelScope.Model.R411_GATE and site.hp>0. and site.done) and not _r413_prepare_gate_art():return false
	if not (ParallelScope.practice_controller(r.model,r.bot) if r_native_six_practice_mode() else ParallelScope.controller(r.model,r.bot)) or r.seed!=6 or not Precinct.ready() or not GrandControls.assets_ready() or not StorehouseArt.prepare():return false
	set_process(false)
	if sim!=null and sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
	sim=r.model;session_seed=r.seed;lab_count=6;lab_wide=true;lab_ready=true;lab_error="";realm_difficulty="normal"
	enable_bots=true;_pocket_restoring=true
	var rebuilt:bool=rebuild_map_view("grand_estates_realm","stronghold",r)
	_pocket_restoring=false
	if not rebuilt or not _mount_parallel_pause() or not ParallelScope.active_view(self) or not match_paused or not is_same(sim,r.model) or not is_same(bots,r.bot):return false
	r301_battle_hud=R301HUD.new()
	if not r301_battle_hud.mount(self):r301_battle_hud=null
	if not r.get("control_groups",{}).is_empty():
		if r_native_large_save_mode() or not is_instance_valid(r301_battle_hud) or not r301_battle_hud.control_group_restore_saved(r.control_groups):return false
	r86_tactical_camera_receipt.clear()
	if sim.large_identity():
		r142_ground.bind_restored_large(self,checked)
		r142_keep.bind(self)
	else:
		if not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and not r_native_six_practice_mode() and not sim.r218_identity() and sim.open_identity==ParallelScope.Model.PARALLEL_MODEL_ID:
			r142_ground.bind_restored_r102(self,checked)
		else:r142_ground.bind(self)
		r142_keep.bind(self)
		_r142_light_apply_lighting()
	var c:Dictionary=NativeSixCheckpoint.new(r_native_large_save_mode(),r_native_six_practice_mode()).capture(self)
	var equal:bool=c.get("ok",false) and c.tick==checked.tick and c.text.sha256_text()==checked.sha256 and sim.ticks==checked.tick and match_paused and is_instance_valid(r301_battle_hud) and r301_battle_hud.active(self)
	# Mount a genuine native HUD and keep paused; only ordinary Resume runs.
	native_six_last_restore={"ok":equal,"tick":sim.ticks,"canonical_match":equal,"paused":match_paused,"storage_write":false,"raster_verified":false}
	if not equal:return false
	pause_ui.mode_label.text="已恢復練習六人戰局｜撳繼續由存檔時間開始" if r_native_six_practice_mode() else ("已恢復大型六人戰局｜撳繼續由存檔時間開始" if r_native_large_save_mode() else "已恢復六人戰局｜撳繼續由存檔時間開始")
	set_process(true)
	return true

# Native R102 paid research tile uses actual selected hall and exact button identity.
var r401_research_button:Button
var r401_research_button_key:=""
func r401_offer()->Dictionary:
	if not ParallelScope.active_view(self) or not sim.r401_research_scope() or not is_instance_valid(compact_action_grid) or not touch.positions.is_empty() or match_paused or orientation_suspended or match_menu_open() or expanded_map_open() or debrief!=null or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or selected_facility<0 or deck_category!="train":return {}
	var row:Dictionary=sim.r401_research_offer(seat,selected_facility)
	if row.is_empty():return {}
	var site:Dictionary=sim.sites[selected_facility]
	if not visible_now(site.pos):return {}
	return row
func refresh_deck():
	super.refresh_deck()
	r401_refresh_research_tile()
	_r410_refresh_wall_tile()
	_r413_refresh_gate_tile()
	_r420_refresh_tiles()
	_r435_refresh_tiles()
	_r440_refresh_tiles()
func r401_refresh_research_tile():
	var row:=r401_offer()
	if row.is_empty() or not is_instance_valid(compact_action_grid):
		if is_instance_valid(r401_research_button):r401_research_button.hide()
		return
	var key:String="%d/%s/%d"%[row.facility,row.branch,row.level]
	if not is_instance_valid(r401_research_button) or r401_research_button.get_parent()!=compact_action_grid or r401_research_button_key!=key:
		if is_instance_valid(r401_research_button):
			r401_research_button.hide();r401_research_button.queue_free()
		var icon:String="res://ui/spearman.svg" if row.branch=="infantry" else "res://ui/cavalry.svg"
		r401_research_button=order_button("兵種研究","r401_military_research",icon)
		r401_research_button.name="R401MilitaryResearch"
		r401_research_button.custom_minimum_size=Vector2(150,116)
		compact_grid_add(r401_research_button,compact_action_grid)
		r401_research_button.add_theme_font_size_override("font_size",17)
		r401_research_button_key=key
		r401_research_button.pressed.disconnect(command.bind("r401_military_research"))
		r401_research_button.pressed.connect(r401_issue_research.bind(r401_research_button.get_instance_id(),key))
	var title:String="步兵操練" if row.branch=="infantry" else "騎兵操練"
	var job:Dictionary=row.pending
	r401_research_button.show()
	if row.complete:
		r401_research_button.text=title+" II\n研發完成"
		r401_research_button.tooltip_text="本兵種已完成兩級研究；只加快新訓練，不修改既有隊列。"
	elif not job.is_empty():
		var left:int=ceili(float(maxi(0,int(job.ready_tick)-sim.ticks))*sim.DT)
		r401_research_button.text=title+("\n研究中 %d秒"%left if job.branch==row.branch else "\n另一兵種研究中")
		r401_research_button.tooltip_text="每人同時最多一項軍事研究；原生計時，原有訓練隊列不變。"
	elif not row.age_ok:
		r401_research_button.text=title+(" I" if row.next==1 else " II")+"\n需時代"+("II" if row.required_age==2 else "III")
		r401_research_button.tooltip_text="先完成真正時代升級。"
	else:
		r401_research_button.text=title+(" I" if row.next==1 else " II")+"\n%d糧 %d木 %d鐵\n新訓練 -%d%%"%[row.cost[0],row.cost[1],row.cost[2],roundi((1.-float(row.factor))*100.)]
		r401_research_button.tooltip_text="%d秒研究；該兵種新訓練時間×%.2f；與全局軍事章程疊加時最低原時間65%%。"%[roundi(float(row.ticks)*sim.DT),row.factor]
	r401_research_button.disabled=not row.get("available",false)

func r401_issue_research(button_id:int,key:String):
	var row:=r401_offer()
	if row.is_empty() or not is_instance_valid(r401_research_button) or r401_research_button.get_instance_id()!=button_id or key!=r401_research_button_key or key!="%d/%s/%d"%[row.facility,row.branch,row.level] or not r401_research_button.is_visible_in_tree() or r401_research_button.disabled or not row.get("available",false):return
	if not sim.r401_begin_research(seat,row.facility):status="研究條件已改變，未付款。";return
	status="已付款開始%s級研究。"%("一" if row.next==1 else "二")
	refresh(0.0)

# Authentic single horizontal wall, exact native R102 only.
const R410_ICON="res://ui/r410_wall.svg"
var r410_wall_button:Button
var r410_wall_mesh:Mesh
var r410_wall_materials:Array[StandardMaterial3D]=[]
var r410_wall_transform:Transform3D
func r410_wall_site(s:Dictionary)->bool:
	return sim!=null and sim.has_method("r410_wall_scope") and sim.r410_wall_scope() and s.kind in [ParallelScope.Model.R410_WALL,ParallelScope.Model.R411_GATE]

func _r410_ui_scope()->bool:
	return ParallelScope.active_view(self) and sim.r410_wall_scope() and not title_active and not transition_pending and not orientation_suspended and not match_paused and not expanded_map_open() and not match_menu_open() and debrief==null and sim._can_order(seat) and is_processing_unhandled_input() and not get_viewport().gui_disable_input
func _r410_wall_workers()->Array:
	return picked_units().filter(func(id):
		var a:Dictionary=sim._actor(seat,id,true)
		return not a.is_empty() and a.cargo==0 and a.mode!="build" and visible_now(a.pos) and sim._visible(seat,a.pos))
func _r410_wall_count()->int:
	return sim.sites.filter(func(s):return s.kind==ParallelScope.Model.R410_WALL and s.owner==seat and s.hp>0.).size()
func _r410_prepare_art()->bool:
	if not ResourceLoader.exists(R410_ICON):return false
	if r410_wall_mesh!=null and r410_wall_materials.size()==2:return true
	if FileAccess.file_exists(CurtainCompound.DONOR) and FileAccess.get_sha256(CurtainCompound.DONOR)!="1611f9ab086942d0b2a97533e02a76a9c4b6423339cfc3534d41422515d061a2":return false
	var pack:PackedScene=load(CurtainCompound.DONOR)
	if pack==null:return false
	var donor:=pack.instantiate()
	var part:=donor.find_child(CurtainCompound.BACK,true,false) as MeshInstance3D
	if part==null or part.mesh==null or CurtainCompound.triangle_count(part.mesh)!=406 or part.mesh.get_surface_count()!=2:donor.free();return false
	var mesh:Mesh=part.mesh
	# Raw glTF is not included in normal exported PCKs. Pin actual imported
	# mesh vertex/index arrays as well, and reject mismatched data.
	var geom_hash:=HashingContext.new();geom_hash.start(HashingContext.HASH_SHA256)
	for index:int in mesh.get_surface_count():
		var arrays:Array=mesh.surface_get_arrays(index)
		geom_hash.update(var_to_bytes(arrays[Mesh.ARRAY_VERTEX]));geom_hash.update(var_to_bytes(arrays[Mesh.ARRAY_INDEX]))
	if geom_hash.finish().hex_encode()!="a880e61c0a877da2b791d4867142dec350a662be887d71808dc0430507becc20":donor.free();return false
	# Share existing exact 2K native masonry textures, no new binary asset.
	var diffuse:Texture2D=r70_native_hd.exact_texture("fort_wall_diff")
	for role:String in ["normal","arm"]:
		if not r142_keep.r263_textures.has(role) and not r142_keep._r263_load(role):donor.free();return false
	if diffuse==null:donor.free();return false
	var mats:Array[StandardMaterial3D]=[]
	for slot:int in mesh.get_surface_count():
		var original:=mesh.surface_get_material(slot) as StandardMaterial3D
		var role:=CurtainCompound.material_role(original)
		if role not in ["wall","trim"]:donor.free();return false
		var mat:=original.duplicate() as StandardMaterial3D
		mat.albedo_texture=diffuse;mat.normal_texture=r142_keep.r263_textures.normal;mat.normal_enabled=true
		mat.roughness_texture=r142_keep.r263_textures.arm;mat.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		mat.ao_texture=r142_keep.r263_textures.arm;mat.ao_enabled=true;mat.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
		mat.metallic=0.;mat.roughness=1.;mat.metallic_specular=.055
		mat.normal_scale=.30 if role=="wall" else .20
		mat.uv1_triplanar=true;mat.uv1_world_triplanar=true;mat.uv1_scale=Vector3.ONE*.43
		mat.albedo_color=Color(1.,1.,1.) if role=="wall" else Color(1.11,1.09,1.04)
		mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mats.append(mat)
	r410_wall_transform=CurtainCompound.fit(mesh,Vector3(.35,1.7,2.38),Vector3.ZERO,PI*.5)
	r410_wall_mesh=mesh;r410_wall_materials=mats;donor.free()
	return ResourceLoader.exists(R410_ICON)

func placement_ui_kind(kind:String)->bool:
	if kind==ParallelScope.Model.R420_HUB:return sim!=null and sim.has_method("r420_hub_scope") and sim.r420_hub_scope()
	return (kind in [ParallelScope.Model.R410_WALL,ParallelScope.Model.R411_GATE] and sim!=null and sim.has_method("r410_wall_scope") and sim.r410_wall_scope()) or super.placement_ui_kind(kind)
func facility_name(kind:String)->String:
	if kind==ParallelScope.Model.R420_HUB:return "前線村落"
	return "石牆" if kind==ParallelScope.Model.R410_WALL else ("城門" if kind==ParallelScope.Model.R411_GATE else super.facility_name(kind))
func compact_grid_armed_button()->Button:
	if pending==R440_JOB_PENDING and is_instance_valid(r440_set_button):return r440_set_button
	if pending==ParallelScope.Model.R420_HUB and is_instance_valid(r420_build_button):return r420_build_button
	if pending==ParallelScope.Model.R411_GATE and is_instance_valid(r413_gate_button):return r413_gate_button
	if pending==ParallelScope.Model.R410_WALL and is_instance_valid(r410_wall_button):return r410_wall_button
	return super.compact_grid_armed_button()

func _r410_refresh_wall_tile():
	if not _r410_ui_scope() or not is_instance_valid(compact_action_grid) or deck_category!="build" or selected_facility>=0 or (_r410_wall_workers().is_empty() and pending!=ParallelScope.Model.R410_WALL) or not _r410_prepare_art():
		if is_instance_valid(r410_wall_button) and r410_wall_button.visible:r410_wall_button.hide();_r102_reflow()
		return
	if not is_instance_valid(r410_wall_button):
		r410_wall_button=order_button("石牆","r410_wall_build",R410_ICON)
		r410_wall_button.name="R410WallBuild";r410_wall_button.custom_minimum_size=Vector2(132,116)
		bind_command_price(r410_wall_button,ParallelScope.Model.R410_WALL,sim.R410_WALL_SPEC.cost)
		compact_grid_add(r410_wall_button,compact_action_grid)
		_r102_reflow()
	var armed:bool=pending==ParallelScope.Model.R410_WALL
	var built:int=_r410_wall_count()
	var already:bool=built>=sim.R410_WALL_MAX
	r410_wall_button.text="取消石牆" if armed else ("石牆 %d/%d" % [built,sim.R410_WALL_MAX])
	r410_wall_button.tooltip_text="第一時代｜每段30木材｜12秒｜可逐段相接（最多%d段）｜保留全圖通路" % sim.R410_WALL_MAX
	r410_wall_button.disabled=not armed and (already or not pending.is_empty() or sim.bank(seat)[1]<30 or _r410_wall_workers().is_empty())
	if not r410_wall_button.visible:r410_wall_button.show();_r102_reflow()

func _r410_arm_wall():
	if not _r410_ui_scope() or not is_instance_valid(r410_wall_button) or not r410_wall_button.is_visible_in_tree() or r410_wall_button.disabled:return
	if pending==ParallelScope.Model.R410_WALL:
		pending="";status="已取消石牆，未付款。";placement_ui_cancel(ParallelScope.Model.R410_WALL);return
	if not pending.is_empty() or _r410_wall_workers().is_empty() or _r410_wall_count()>=sim.R410_WALL_MAX or sim.bank(seat)[1]<30 or not _r410_prepare_art():return
	if has_method("_native_repeat_clear"):call("_native_repeat_clear",true)
	rally_mode=false;construction_retreat_actor=-1;selected_facility=-1;pending=ParallelScope.Model.R410_WALL;deck_category="build"
	status="點可見空地建造一段石牆：30木材，未付款。";placement_ui_arm(pending)

func _point_original(screen:Vector2):
	if pending not in [ParallelScope.Model.R410_WALL,ParallelScope.Model.R411_GATE]:
		super._point_original(screen);return
	var is_gate:bool=pending==ParallelScope.Model.R411_GATE
	if not _r410_ui_scope() or not (_r413_prepare_gate_art() if is_gate else _r410_prepare_art()):return
	var cell:=cell_at(ground_on_screen(screen))
	var cells:Array=sim.site_footprint(pending,cell)
	if cells.all(func(c):return visible_now(c) and sim._visible(seat,c)):
		for id:int in _r410_wall_workers():
			if sim.build_open(seat,id,pending,cell):
				status="已付款，村民出發建造城門。" if is_gate else "已付30木材：石牆 %d/%d。再按石牆可接下一段。" % [_r410_wall_count(),sim.R410_WALL_MAX]
				grand_controls.build_site=sim.sites.size()-1;pending="";compact_grid_after_order()
				# Leave the build palette open for the next explicitly armed segment.
				# No automatic re-arm, drag gesture or new model command.
				if not is_gate:compact_grid_want_open=true
				return
	status="揀可見空地，保留通道；未付款。"

func _r410_wall_full_sight(s:Dictionary)->bool:
	return sim.site_footprint(s.kind,s.pos).all(func(c):return visible_now(c) and sim._visible(seat,c))
func _r410_wall_hit(i:int,ground:Vector3,ray:Vector3)->bool:
	var s:Dictionary=sim.sites[i]
	if not r410_wall_site(s) or s.hp<=0. or not _r410_wall_full_sight(s):return false
	if cell_at(ground) in sim.site_footprint(s.kind,s.pos):return true
	if s.kind==ParallelScope.Model.R411_GATE:return _r413_gate_mesh_hit(i,ground,ray)
	return s.done and facilities.has(i) and is_instance_valid(facilities[i].model) and facilities[i].model.visible and absf(ray.y)>.0001 and AABB(where(s.pos)+Vector3(-1.19,0.,-.175),Vector3(2.38,1.7,.35)).intersects_segment(ground,ground+ray*(1.7/ray.y))!=null

func facility_at(ground:Vector3,ray:Vector3)->int:
	var prior:int=super.facility_at(ground,ray)
	if prior>=0 and _r420_site(sim.sites[prior]) and not _r420_hit(prior,ground,ray):prior=-1
	for i:int in sim.sites.size():
		if sim.sites[i].owner==seat and sim.sites[i].done and _r420_hit(i,ground,ray):
			if prior<0 or where(sim.sites[i].pos).distance_squared_to(ground)<where(sim.sites[prior].pos).distance_squared_to(ground):prior=i
	for i:int in sim.sites.size():
		var s:Dictionary=sim.sites[i]
		if s.owner==seat and s.done and _r410_wall_hit(i,ground,ray):
			if prior<0 or where(s.pos).distance_squared_to(ground)<where(sim.sites[prior].pos).distance_squared_to(ground):prior=i
	return prior
func hostile_tower_at(ground:Vector3,ray:Vector3)->int:
	var prior:int=super.hostile_tower_at(ground,ray)
	for i:int in sim.sites.size():
		if not sim.allied(seat,sim.sites[i].owner) and _r420_hit(i,ground,ray):
			if prior<0 or where(sim.sites[i].pos).distance_squared_to(ground)<where(sim.sites[prior].pos).distance_squared_to(ground):prior=i
	for i:int in sim.sites.size():
		var s:Dictionary=sim.sites[i]
		if not sim.allied(seat,s.owner) and _r410_wall_hit(i,ground,ray):
			if prior<0 or where(s.pos).distance_squared_to(ground)<where(sim.sites[prior].pos).distance_squared_to(ground):prior=i
	return prior
func r410_present_wall_site(i:int)->bool:
	if _r420_present(i):return true
	var s:Dictionary=sim.sites[i]
	if not r410_wall_site(s):return false
	# Current full visibility only. Never update an unseen hostile wall or
	# preserve known enemy geometry outside current authorized cells.
	if s.hp<=0. or not _r410_wall_full_sight(s):
		seen_sites.erase(i)
		if selected_facility==i:selected_facility=-1;rally_mode=false
		if facilities.has(i):
			facilities[i].foundation.hide()
			if is_instance_valid(facilities[i].model):facilities[i].model.hide()
		return true
	seen_sites[i]=s.done
	if not facilities.has(i):
		var foundation:=HallArt.foundation(world,sim.map,sim.site_footprint(s.kind,s.pos))
		foundation.name="R413PaidGateFoundation" if s.kind==ParallelScope.Model.R411_GATE else "R410PaidWallFoundation"
		facilities[i]={"foundation":foundation,"model":null}
	var v:Dictionary=facilities[i]
	if s.done and not is_instance_valid(v.model):
		var is_gate:bool=s.kind==ParallelScope.Model.R411_GATE
		if not (_r413_prepare_gate_art() if is_gate else _r410_prepare_art()):v.foundation.hide();return true
		var holder:=Node3D.new();holder.name="R413ActualPaidGate" if is_gate else "R410ActualPaidWall";holder.position=where(s.pos);world.add_child(holder)
		var mesh:=MeshInstance3D.new();mesh.name="R413ExactGateSource" if is_gate else "R410ExactWallSource";mesh.mesh=r413_gate_mesh if is_gate else r410_wall_mesh;mesh.transform=r413_gate_transform if is_gate else r410_wall_transform;holder.add_child(mesh)
		var materials:Array[StandardMaterial3D]=r413_gate_materials if is_gate else r410_wall_materials
		for slot:int in materials.size():mesh.set_surface_override_material(slot,materials[slot])
		v.model=holder
	v.foundation.visible=not s.done
	if is_instance_valid(v.model):v.model.visible=s.done
	return true


const R413_GATE_ICON="res://ui/r413_gate.svg"
const R413_GATE_DONOR="res://art/fort/fort.gltf"
var r413_gate_button:Button
var r413_gate_mesh:Mesh
var r413_gate_materials:Array[StandardMaterial3D]=[]
var r413_gate_transform:Transform3D
func _r413_gate_count()->int:
	return sim.sites.filter(func(site):return site.kind==ParallelScope.Model.R411_GATE and site.owner==seat and site.hp>0.).size()
func _r413_prepare_gate_art()->bool:
	if not ResourceLoader.exists(R413_GATE_ICON):return false
	if r413_gate_mesh!=null and r413_gate_materials.size()==2:return true
	if FileAccess.file_exists(R413_GATE_DONOR) and FileAccess.get_sha256(R413_GATE_DONOR)!="5ceb58cd2ca03b48a00645dd38bcfdf5d8db8050e7b4d86324a6379d956f098e":return false
	var pack:PackedScene=load(R413_GATE_DONOR)
	if pack==null:return false
	var donor:=pack.instantiate()
	var part:=donor.find_child("wall_thin_gate_01",true,false) as MeshInstance3D
	if part==null or part.mesh==null or CurtainCompound.triangle_count(part.mesh)!=1368 or part.mesh.get_surface_count()!=2:donor.free();return false
	var mesh:Mesh=part.mesh
	var hash:=HashingContext.new();hash.start(HashingContext.HASH_SHA256)
	for index:int in mesh.get_surface_count():
		var arrays:Array=mesh.surface_get_arrays(index)
		hash.update(var_to_bytes(arrays[Mesh.ARRAY_VERTEX]));hash.update(var_to_bytes(arrays[Mesh.ARRAY_INDEX]))
	if hash.finish().hex_encode()!="18e84784f33e43b723c55527b593635c66f69421fcd487e3116ecdceb9ba5495":donor.free();return false
	var diffuse:Texture2D=r70_native_hd.exact_texture("fort_wall_diff")
	for role:String in ["normal","arm"]:
		if not r142_keep.r263_textures.has(role) and not r142_keep._r263_load(role):donor.free();return false
	if diffuse==null:donor.free();return false
	var materials:Array[StandardMaterial3D]=[]
	for index:int in mesh.get_surface_count():
		var original:=mesh.surface_get_material(index) as StandardMaterial3D
		var role:=CurtainCompound.material_role(original)
		if role not in ["wall","trim"]:donor.free();return false
		var mat:=original.duplicate() as StandardMaterial3D
		mat.albedo_texture=diffuse;mat.normal_texture=r142_keep.r263_textures.normal;mat.normal_enabled=true
		mat.roughness_texture=r142_keep.r263_textures.arm;mat.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		mat.ao_texture=r142_keep.r263_textures.arm;mat.ao_enabled=true;mat.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
		mat.metallic=0.;mat.roughness=1.;mat.metallic_specular=.055
		mat.normal_scale=.30 if role=="wall" else .20
		mat.uv1_triplanar=true;mat.uv1_world_triplanar=true;mat.uv1_scale=Vector3.ONE*.43
		mat.albedo_color=Color(1.,1.,1.) if role=="wall" else Color(1.11,1.09,1.04)
		mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		materials.append(mat)
	# Exact licensed arch, unmodified mesh; its small foundation threshold
	# is seated below the ground plane. Actual 61,560 barycentric samples
	# fit the 3-cell mask and 726 diagonal body-clearance rays pass.
	r413_gate_transform=CurtainCompound.fit(mesh,Vector3(.35,3.,2.38),Vector3(0.,-.10,0.),PI*.5)
	r413_gate_mesh=mesh;r413_gate_materials=materials;donor.free()
	return true

func _r413_refresh_gate_tile():
	if not _r410_ui_scope() or not is_instance_valid(compact_action_grid) or deck_category!="build" or selected_facility>=0 or (_r410_wall_workers().is_empty() and pending!=ParallelScope.Model.R411_GATE) or not _r413_prepare_gate_art():
		if is_instance_valid(r413_gate_button) and r413_gate_button.visible:r413_gate_button.hide();_r102_reflow()
		return
	if not is_instance_valid(r413_gate_button):
		r413_gate_button=order_button("城門","r413_gate_build",R413_GATE_ICON)
		r413_gate_button.name="R413GateBuild";r413_gate_button.custom_minimum_size=Vector2(132,116)
		bind_command_price(r413_gate_button,ParallelScope.Model.R411_GATE,sim.R411_GATE_SPEC.cost)
		compact_grid_add(r413_gate_button,compact_action_grid)
		_r102_reflow()
	var armed:bool=pending==ParallelScope.Model.R411_GATE
	var already:bool=_r413_gate_count()>=sim.R411_GATE_MAX
	r413_gate_button.text="取消城門" if armed else ("城門：已有" if already else "城門")
	r413_gate_button.tooltip_text="第一時代｜45木材｜15秒｜己方及盟軍通行｜敵方阻擋"
	r413_gate_button.disabled=not armed and (already or not pending.is_empty() or sim.bank(seat)[1]<45 or _r410_wall_workers().is_empty())
	if not r413_gate_button.visible:r413_gate_button.show();_r102_reflow()

func _r413_arm_gate():
	if not _r410_ui_scope() or not is_instance_valid(r413_gate_button) or not r413_gate_button.is_visible_in_tree() or r413_gate_button.disabled:return
	if pending==ParallelScope.Model.R411_GATE:
		pending="";status="已取消城門，未付款。";placement_ui_cancel(ParallelScope.Model.R411_GATE);return
	if not pending.is_empty() or _r410_wall_workers().is_empty() or _r413_gate_count()>=sim.R411_GATE_MAX or sim.bank(seat)[1]<45 or not _r413_prepare_gate_art():return
	if has_method("_native_repeat_clear"):call("_native_repeat_clear",true)
	rally_mode=false;construction_retreat_actor=-1;selected_facility=-1;pending=ParallelScope.Model.R411_GATE;deck_category="build"
	status="點可見空地建城門，未付款。";placement_ui_arm(pending)

func _r413_gate_mesh_hit(i:int,ground:Vector3,ray:Vector3)->bool:
	var site:Dictionary=sim.sites[i]
	if not site.done or not facilities.has(i) or not is_instance_valid(facilities[i].model) or not facilities[i].model.visible or absf(ray.y)<.0001:return false
	var base:Vector3=where(site.pos)
	var endpoint:Vector3=ground+ray*(3./ray.y)
	if AABB(base+Vector3(-1.19,0.,-.175),Vector3(2.38,2.9,.35)).intersects_segment(ground,endpoint)==null:return false
	# Test only genuine visible authored triangles, not a solid rectangle
	# over the arch aperture, for taps outside its occupied ground mask.
	for slot:int in r413_gate_mesh.get_surface_count():
		var ar:Array=r413_gate_mesh.surface_get_arrays(slot)
		var vertices:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var indices:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
		for j:int in range(0,indices.size(),3):
			if Geometry3D.segment_intersects_triangle(ground,endpoint,base+r413_gate_transform*vertices[indices[j]],base+r413_gate_transform*vertices[indices[j+1]],base+r413_gate_transform*vertices[indices[j+2]])!=null:return true
	return false


# Exact next paid repair interval, only after the actual existing worker
# command was accepted. Do not mislabel a rejected order or prepay.
func try_context_repair(kind:String,target:int)->bool:
	var ok:bool=super.try_context_repair(kind,target)
	if not ok or kind!="facility" or target<0 or target>=sim.sites.size() or not r410_wall_site(sim.sites[target]):return ok
	var quote:Dictionary=sim.r414_fort_repair_quote(seat,target)
	if quote.is_empty() or repair_feedback.get("target",-1)!=target or repair_feedback.get("kind","")!=kind:return ok
	var worker:int=repair_feedback.get("worker",-1)
	var active:Dictionary=sim.repair_own_state(seat,worker)
	if active.get("kind","")!=kind or active.get("target",-1)!=target:return ok
	var prefix:String="村民出發維修" if status.begins_with("村民出發維修") else "維修中"
	status="%s：3秒+%d耐久、%d木。"%[prefix,ceili(quote.amount),quote.wood]
	return ok

# R420 native-only explicit two-stage placement: choose an actual visible
# own secure outer flag, then preview an exact native footprint. Second
# tap on that same cell performs one original paid model command.
var r420_build_button:Button
var r420_local_button:Button
var r420_armed_model:int=0
var r420_armed_flag:int=-1
var r420_preview_cell:=Vector2i.ZERO
var r420_preview_active:=false
var r420_preview_confirmable:=false
var r420_ink:R316PlacementInk

func _r420_ui_scope()->bool:
	return _r410_ui_scope() and sim.has_method("r420_hub_scope") and sim.r420_hub_scope() and not r_native_six_practice_mode() and not staff_overview

func _r420_site(s:Dictionary)->bool:
	return sim!=null and sim.has_method("r420_hub_scope") and sim.r420_hub_scope() and s.kind==ParallelScope.Model.R420_HUB

func _r420_visible_site(i:int)->bool:
	if i<0 or i>=sim.sites.size():return false
	var s:Dictionary=sim.sites[i]
	return _r420_site(s) and s.hp>0. and _r410_wall_full_sight(s)

func _r420_founders(flag:int=-1)->Array:
	var ids:Array=[]
	for id:int in picked_units():
		var a:Dictionary=sim._actor(seat,id,true)
		if a.is_empty() or a.mode=="build" or a.cargo!=0 or not visible_now(a.pos) or not sim._visible(seat,a.pos):continue
		if flag>=0 and sim.map.distance(a.pos-sim.outposts[flag].pos)>sim.R420_FOUNDER_RADIUS:continue
		ids.append(id)
	return ids

func _r420_flag_visible_secure(flag:int)->bool:
	return flag>0 and flag<sim.outposts.size() and visible_now(sim.outposts[flag].pos) and sim._visible(seat,sim.outposts[flag].pos) and sim._r420_secure(seat,flag)

func _r420_build_reason()->String:
	if sim.players[seat].age<2:return "需第二時代"
	if not sim._r420_slot(seat):return "已有村落／舊址未確認"
	if _r420_founders().is_empty():return "選未載貨村民"
	if not range(1,sim.outposts.size()).any(func(f):return _r420_flag_visible_secure(f) and not _r420_founders(f).is_empty()):return "村民須靠近己方安全外圍據點"
	if not range(3).all(func(k):return sim.bank(seat)[k]>=sim.R420_HUB_SPEC.cost[k]):return "資源不足"
	return ""

func _r420_local_reason(i:int)->String:
	if not _r420_visible_site(i) or sim.sites[i].owner!=seat:return "村落不可用"
	var s:Dictionary=sim.sites[i]
	if not s.done:return "建造中"
	var row:Dictionary=sim.r420_hubs.get(i,{})
	if row.is_empty():return "村落資料不可用"
	if not _r420_flag_visible_secure(row.flag):return "據點受爭奪／失去控制或視野"
	if not row.local.is_empty():return "已有付費隊列"
	if sim.worker_population(seat)+int(sim.players[seat].worker_ready>0)+sim._r420_pending(seat)>=sim.worker_cap(seat):return "全局村民人口已預留滿"
	if not range(3).all(func(k):return sim.bank(seat)[k]>=sim.WORKER_COST[k]):return "資源不足"
	return ""

func _r420_local_summary(i:int)->String:
	if not _r420_visible_site(i) or sim.sites[i].owner!=seat:return ""
	var row:Dictionary=sim.r420_hubs.get(i,{})
	if row.is_empty():return ""
	var population:String="村民 %d/%d（待訓 %d）"%[sim.worker_population(seat),sim.worker_cap(seat),int(sim.players[seat].worker_ready>0)+sim._r420_pending(seat)]
	if not row.local.is_empty():
		var q:Dictionary=row.local
		var detail:String="待空位／人口" if q.left==0 else ("已付費｜餘%d秒"%ceili(q.left*sim.DT))
		if not _r420_flag_visible_secure(row.flag):detail="據點不安全｜隊列暫停"
		return population+"｜"+detail
	var reason:String=_r420_local_reason(i)
	return population+("｜可訓練" if reason.is_empty() else "｜"+reason)

func _r420_refresh_tiles():
	var changed:=false
	var active:bool=_r420_ui_scope() and is_instance_valid(compact_action_grid)
	var armed:bool=active and pending==ParallelScope.Model.R420_HUB
	var want_build:bool=active and deck_category=="build" and selected_facility<0 and (armed or picked_units().any(func(id):return not sim._actor(seat,id,true).is_empty()))
	if want_build:
		if not is_instance_valid(r420_build_button):
			r420_build_button=order_button("前線村落","r420_hub_build","res://ui/house.svg")
			r420_build_button.name="R420HubBuild";r420_build_button.custom_minimum_size=Vector2(148,116)
			bind_command_price(r420_build_button,ParallelScope.Model.R420_HUB,sim.R420_HUB_SPEC.cost)
			compact_grid_add(r420_build_button,compact_action_grid);changed=true
		var reason:String=_r420_build_reason()
		r420_build_button.text="取消村落" if armed else ("前線村落" if reason.is_empty() else "前線村落\n"+reason)
		r420_build_button.tooltip_text="50糧70木20鐵｜18秒｜每人一座｜先選安全外圍據點，再預覽地基並確認。"
		r420_build_button.disabled=not armed and (not pending.is_empty() or not reason.is_empty())
		if not r420_build_button.visible:r420_build_button.show();changed=true
	elif is_instance_valid(r420_build_button) and r420_build_button.visible:r420_build_button.hide();changed=true
	var want_local:bool=active and pending.is_empty() and selected_facility>=0 and _r420_visible_site(selected_facility) and sim.sites[selected_facility].owner==seat and sim.sites[selected_facility].done and deck_category=="train"
	if want_local:
		# Existing military buttons must not pretend to train at this hub.
		for b:Button in training_buttons:b.hide()
		if not is_instance_valid(r420_local_button):
			r420_local_button=order_button("訓練村民","r420_hub_hire","res://ui/house.svg")
			r420_local_button.name="R420LocalWorker";r420_local_button.custom_minimum_size=Vector2(156,116)
			bind_command_price(r420_local_button,"r420_local_worker",sim.WORKER_COST)
			compact_grid_add(r420_local_button,compact_action_grid);changed=true
		var row:Dictionary=sim.r420_hubs[selected_facility]
		var reason:String=_r420_local_reason(selected_facility)
		r420_local_button.text="訓練村民" if reason.is_empty() else ("付費訓練中" if not row.local.is_empty() else reason)
		r420_local_button.tooltip_text="35糧15木｜12秒｜與主城共用全局人口。"+_r420_local_summary(selected_facility)
		r420_local_button.disabled=not reason.is_empty()
		if not r420_local_button.visible:r420_local_button.show();changed=true
	elif is_instance_valid(r420_local_button) and r420_local_button.visible:r420_local_button.hide();changed=true
	if changed:_r102_reflow()

func _r420_arm():
	if not _r420_ui_scope() or not is_instance_valid(r420_build_button) or not r420_build_button.is_visible_in_tree() or r420_build_button.disabled:return
	if pending==ParallelScope.Model.R420_HUB:
		pending="";r420_armed_flag=-1;r420_preview_active=false;r420_preview_confirmable=false;status="已取消前線村落｜未付款。";placement_ui_cancel(ParallelScope.Model.R420_HUB);return
	if not pending.is_empty() or not _r420_build_reason().is_empty() or not StorehouseArt.prepare():return
	if has_method("_native_repeat_clear"):call("_native_repeat_clear",true)
	rally_mode=false;construction_retreat_actor=-1;selected_facility=-1;deck_category="build"
	pending=ParallelScope.Model.R420_HUB
	r420_armed_model=sim.get_instance_id();r420_armed_flag=-1;r420_preview_active=false;r420_preview_confirmable=false
	status="先點附近己方安全外圍據點｜未付款。";placement_ui_arm(pending)

func _r420_placement_reason(cell:Vector2i)->String:
	if r420_armed_flag<0 or not _r420_flag_visible_secure(r420_armed_flag):return "先選目前安全嘅己方外圍據點"
	if sim._r420_flag(seat,cell)!=r420_armed_flag:return "距所選據點4至7格"
	if _r420_founders(r420_armed_flag).is_empty():return "村民須靠近所選據點並先交貨"
	var reason:String=_r420_build_reason()
	if not reason.is_empty():return reason
	var basic:Dictionary=super._r305_open_build_reason(ParallelScope.Model.R420_HUB,cell,_r420_founders(r420_armed_flag))
	return basic.get("detail","")

func _r420_point(screen:Vector2):
	if not _r420_ui_scope() or r420_armed_model!=sim.get_instance_id():return
	_native_foundation_inspect_clear();r_guard_advance_selection.clear()
	var cell:=cell_at(ground_on_screen(screen))
	if r420_armed_flag<0:
		var flag:=-1
		var best:=3
		for i:int in range(1,sim.outposts.size()):
			var dist:int=sim.map.distance(cell-sim.outposts[i].pos)
			if dist<best and _r420_flag_visible_secure(i) and not _r420_founders(i).is_empty():flag=i;best=dist
		if flag<0:
			status="請點附近己方安全外圍據點｜未付款。";placement_ui_arm(pending);return
		r420_armed_flag=flag
		status="據點%d｜點4至7格外空地預覽；再點同一地基確認。"%[flag+1];placement_ui_arm(pending);return
	if not _r420_flag_visible_secure(r420_armed_flag):
		r420_armed_flag=-1;r420_preview_active=false;r420_preview_confirmable=false
		status="據點已不安全，請重新選擇｜未付款。";placement_ui_arm(pending);return
	var reason:String=_r420_placement_reason(cell)
	if not reason.is_empty():
		r420_preview_cell=cell;r420_preview_active=true;r420_preview_confirmable=false
		status=reason+"｜未付款。";placement_ui_feedback={"state":"rejected","kind":pending,"short":"未付款","detail":status};return
	if not r420_preview_active or not r420_preview_confirmable or r420_preview_cell!=cell:
		r420_preview_cell=cell;r420_preview_active=true;r420_preview_confirmable=true
		status="已預覽地基｜50糧70木20鐵；再點同一地基確認。";placement_ui_arm(pending);return
	var ids:Array=_r420_founders(r420_armed_flag)
	var before:int=sim.sites.size()
	# One physical confirmation, exactly one selected eligible worker.
	if not ids.is_empty() and sim.r420_found_hub(seat,ids[0],r420_armed_flag,cell):
		grand_controls.build_site=sim.sites.size()-1;pending="";r420_preview_active=false;r420_preview_confirmable=false;r420_armed_flag=-1
		status="已付款，村民出發建造前線村落。";placement_ui_attempt(ParallelScope.Model.R420_HUB,before);compact_grid_after_order();return
	status="地點未符合原生建造通路｜未付款。";placement_ui_feedback={"state":"rejected","kind":pending,"short":"未付款","detail":status}

func _r420_update_ink():
	if not _r420_ui_scope() or pending!=ParallelScope.Model.R420_HUB or r420_armed_model!=sim.get_instance_id() or r420_armed_flag<0 or not r420_preview_active or touch.positions.size()>1 or r_touch_raw_ids.size()>1 or touch.cancel_until_clear:
		if is_instance_valid(r420_ink):r420_ink.hide()
		if pending!=ParallelScope.Model.R420_HUB:r420_preview_active=false;r420_preview_confirmable=false;r420_armed_flag=-1
		return
	var cells:Array=sim.site_footprint(ParallelScope.Model.R420_HUB,r420_preview_cell)
	if cells.is_empty() or not cells.all(func(c):return visible_now(c) and sim._visible(seat,c)):
		if is_instance_valid(r420_ink):r420_ink.hide()
		return
	var blocked:bool=not _r420_placement_reason(r420_preview_cell).is_empty()
	if blocked:r420_preview_confirmable=false
	if not is_instance_valid(r420_ink):
		r420_ink=R316PlacementInk.new();r420_ink.name="R420ExactHubFootprint";add_child(r420_ink)
	var polygons:Array=[]
	for c:Vector2i in cells:
		var polygon:=PackedVector2Array()
		for v:Vector2 in R316Footprint.vertices(sim.map):polygon.append(camera.unproject_position(where(c)+Vector3(v.x,.03,v.y)))
		polygons.append({"polygon":polygon,"blocked":blocked})
	r420_ink.polygons=polygons;r420_ink.show();r420_ink.queue_redraw()

func _r420_hire():
	if not _r420_ui_scope() or not is_instance_valid(r420_local_button) or not r420_local_button.is_visible_in_tree() or r420_local_button.disabled or not pending.is_empty() or not _r420_local_reason(selected_facility).is_empty():return
	if sim.r420_hire_local_worker(seat,selected_facility):status="已付款，前線村落開始訓練村民。";_r420_refresh_tiles()

func _r420_present(i:int)->bool:
	var s:Dictionary=sim.sites[i]
	if not _r420_site(s):return false
	if not _r420_visible_site(i):
		seen_sites.erase(i)
		if selected_facility==i:selected_facility=-1
		if facilities.has(i):
			facilities[i].foundation.hide()
			if is_instance_valid(facilities[i].model):facilities[i].model.hide()
		return true
	seen_sites[i]=s.done
	if not facilities.has(i):
		var foundation:=HallArt.foundation(world,sim.map,sim.site_footprint(s.kind,s.pos))
		foundation.name="R420PaidHubFoundation";facilities[i]={"foundation":foundation,"model":null}
	var v:Dictionary=facilities[i]
	if s.done and not is_instance_valid(v.model):
		# Existing attributed storage donor, same real footprint. Separate
		# nameplate identifies its new role; no new asset/source claim.
		v.model=StorehouseArt.attach(world,where(s.pos),sim.players[s.owner].team)
		if is_instance_valid(v.model):
			v.model.name="R420PaidFrontierHub"
			var label:=Label3D.new();label.name="R420HubName";label.text="前線村落";label.font=locale.body;label.font_size=28;label.pixel_size=.015
			label.billboard=BaseMaterial3D.BILLBOARD_ENABLED;label.position.y=2.3;v.model.add_child(label)
	v.foundation.visible=not s.done or not is_instance_valid(v.model)
	if is_instance_valid(v.model):v.model.visible=s.done
	return true

func _r420_hit(i:int,ground:Vector3,ray:Vector3)->bool:
	if not _r420_visible_site(i):return false
	var s:Dictionary=sim.sites[i]
	return cell_at(ground) in sim.site_footprint(s.kind,s.pos) or (s.done and facilities.has(i) and is_instance_valid(facilities[i].model) and StorehouseArt.hit(facilities[i].model,ground,ray))

func try_resume_at(cell:Vector2i)->bool:
	if _r420_ui_scope():
		for i:int in sim.sites.size():
			if not _r420_visible_site(i):continue
			var s:Dictionary=sim.sites[i]
			if s.owner!=seat or s.done or cell not in sim.site_footprint(s.kind,s.pos):continue
			for id:int in _r420_founders(sim.r420_hubs[i].flag):
				if sim.resume_construction(seat,id,i):status="村民接手前線村落｜不用再付款。";return true
	return super.try_resume_at(cell)

# R435 exact native normal human commands in the existing retractable
# contextual action grid. No new touch handler, modal or artificial
# movement, no enemy refuge count or hidden worker state in presentation.
var r435_refuge_button:Button
var r435_exit_button:Button

func _r435_ui_scope()->bool:
	return _r420_ui_scope() and sim.has_method("r435_refuge_scope") and sim.r435_refuge_scope() and seat==0 and pending.is_empty() and not rally_mode and construction_retreat_actor<0 and touch.positions.is_empty() and is_instance_valid(compact_action_grid)

func _r435_keep_selected()->bool:
	return selected_facility<0 and selected<0 and picked_units().is_empty() and status=="已選主城。" and visible_now(sim.players[seat].keep) and sim._visible(seat,sim.players[seat].keep)

func _r435_owned_refuge(phase:String="")->Array:
	var ids:Array=[]
	# Only the human player's own roster. Never iterate rival occupants
	# or show a rival keep's internal population.
	for id:int in sim.players[seat].worker_ids:
		if not sim.r435_refuge.has(id):continue
		if phase.is_empty() or sim.r435_refuge[id].phase==phase:ids.append(id)
	return ids

func _r435_summary()->String:
	var inside:int=_r435_owned_refuge("inside").size()
	var moving:int=_r435_owned_refuge("approach").size()
	return "避難 %d/%d｜途中 %d｜共用村民人口"%[inside,sim.R435_REFUGE_CAP,moving] if moving==0 else "避難 %d｜途中 %d｜預留 %d/%d"%[inside,moving,inside+moving,sim.R435_REFUGE_CAP]

func _r435_selected_workers()->Array:
	var ids:Array=picked_units()
	if ids.is_empty() or selected_facility>=0:return []
	# Worker-only explicit selection. Mixed military group keeps original
	# command semantics; loaded/building/repairing workers cannot enter.
	if not ids.all(func(id):var a:Dictionary=sim._actor(seat,id,true);return not a.is_empty() and visible_now(a.pos) and sim._visible(seat,a.pos) and units.has(id) and is_instance_valid(units[id]) and units[id].is_visible_in_tree()):return []
	return ids

func _r435_eligible_workers()->Array:
	return _r435_selected_workers().filter(func(id):
		var a:Dictionary=sim._actor(seat,id,true)
		return a.cargo==0 and a.mode not in ["build","repair","depot_build"] and not sim.r435_refuge.has(id))

func _r435_exit_possible()->bool:
	for id:int in _r435_owned_refuge("inside"):
		# Native current legal contact authority, not an imagined free
		# square. Own visibility tested both model and current view.
		for c:Vector2i in sim.r435_refuge_contacts(seat):
			if visible_now(c) and sim._r435_contact_free(seat,id,c):return true
	return false

func _r435_tile_alive(b:Button)->bool:
	return is_instance_valid(b) and b.get_parent()==compact_action_grid

func _r435_refresh_tiles():
	var changed:=false
	var active:bool=_r435_ui_scope()
	var workers:Array=_r435_selected_workers() if active else []
	var want_worker:bool=active and not workers.is_empty()
	var want_keep:bool=active and _r435_keep_selected()
	if want_worker:
		if not _r435_tile_alive(r435_refuge_button):
			if is_instance_valid(r435_refuge_button):r435_refuge_button.hide();r435_refuge_button.queue_free()
			r435_refuge_button=order_button("主城避難","r435_worker_refuge","res://ui/house.svg")
			r435_refuge_button.name="R435WorkerRefuge"
			r435_refuge_button.custom_minimum_size=Vector2(152,116)
			compact_grid_add(r435_refuge_button,compact_action_grid);changed=true
		var available:int=maxi(0,sim.R435_REFUGE_CAP-sim.r435_refuge_count(seat))
		var eligible:Array=_r435_eligible_workers()
		var label:String="主城避難\n%d個空位"%available
		if available==0:label="避難位置已滿"
		elif eligible.is_empty():
			label="已在避難途中" if workers.all(func(id):return sim.r435_refuge.has(id)) else "先交貨／停工"
		r435_refuge_button.text=label
		r435_refuge_button.tooltip_text=_r435_summary()+"｜選空手村民，實際走到主城入口；抵達前仍會受攻擊。避難停止採集，無治療或額外兵力。"
		r435_refuge_button.disabled=available<=0 or eligible.is_empty()
		if not r435_refuge_button.visible:r435_refuge_button.show();changed=true
	elif is_instance_valid(r435_refuge_button) and r435_refuge_button.visible:r435_refuge_button.hide();changed=true
	if want_keep:
		if not _r435_tile_alive(r435_exit_button):
			if is_instance_valid(r435_exit_button):r435_exit_button.hide();r435_exit_button.queue_free()
			r435_exit_button=order_button("撤出村民","r435_keep_exit","res://ui/house.svg")
			r435_exit_button.name="R435KeepExit"
			r435_exit_button.custom_minimum_size=Vector2(154,116)
			compact_grid_add(r435_exit_button,compact_action_grid);changed=true
		var inside:int=_r435_owned_refuge("inside").size()
		var available:bool=inside>0 and _r435_exit_possible()
		r435_exit_button.text=("撤出一人\n城內%d"%inside) if available else ("入口受阻\n城內%d"%inside if inside>0 else "無城內村民")
		r435_exit_button.disabled=not available
		r435_exit_button.tooltip_text=_r435_summary()+"｜每次撤出一位到目前可見空置入口，生命值、角色編號與人口不變。"
		if not r435_exit_button.visible:r435_exit_button.show();changed=true
	elif is_instance_valid(r435_exit_button) and r435_exit_button.visible:r435_exit_button.hide();changed=true
	if changed:_r102_reflow()

func _r435_issue_refuge():
	if not _r435_ui_scope() or not _r435_tile_alive(r435_refuge_button) or not r435_refuge_button.is_visible_in_tree() or r435_refuge_button.disabled:return
	var ids:Array=_r435_eligible_workers()
	var count:=0
	for id:int in ids:
		if sim.r435_refuge_order(seat,id):count+=1
	status="%d位村民前往主城避難｜途中仍受攻擊。"%count if count>0 else "未能前往避難｜入口或條件已改變。"
	# Selected approaching actors remain ordinary visible selectable
	# workers; existing movement/stop/gather authority can redirect.
	refresh(0.)

func _r435_issue_exit():
	if not _r435_ui_scope() or not _r435_keep_selected() or not _r435_tile_alive(r435_exit_button) or not r435_exit_button.is_visible_in_tree() or r435_exit_button.disabled:return
	for id:int in _r435_owned_refuge("inside"):
		if not sim.r435_refuge_exit(seat,id):continue
		# Keep the actual own keep selected; repeated clicks release one
		# genuine worker at a time with fresh legal occupancy recheck.
		status="已選主城。";refresh(0.);return
	# Keep context remains valid; disabled reason reflects model result.
	status="已選主城。";refresh(0.)

# R440 independent worker-job rally. Native military ground rally remains
# exactly the original pathway. No armed worker order survives a title,
# pause, stale model or invalid source. Only an explicit resource tap can
# change the persistent preference, never an ordinary empty-ground tap.
const R440_JOB_PENDING="r440_worker_job"
var r440_set_button:Button
var r440_clear_button:Button
var r440_armed_source:=-2
var r440_armed_model:=0

func _r440_ui_scope()->bool:
	return _r420_ui_scope() and sim.has_method("r440_worker_rally_scope") and sim.r440_worker_rally_scope() and seat==0 and pending in ["",R440_JOB_PENDING] and not rally_mode and construction_retreat_actor<0 and is_instance_valid(compact_action_grid)

func _r440_source()->int:
	if not _r440_ui_scope():return -2
	if pending==R440_JOB_PENDING:return r440_armed_source if r440_armed_model==sim.get_instance_id() and sim.r440_rally_source_visible(seat,r440_armed_source) else -2
	if _r435_keep_selected() and sim.r440_rally_source_visible(seat,-1):return -1
	if selected_facility>=0 and _r420_visible_site(selected_facility) and sim.r440_rally_source_visible(seat,selected_facility):return selected_facility
	return -2

func _r440_restore_context(source:int):
	if source==-1:
		selected_facility=-1;selected=-1;selected_group.clear()
		status="已選主城。"
	elif source>=0 and sim.r440_rally_source_visible(seat,source):
		selected_facility=source;selected=-1;selected_group.clear()
		status="已選前線村落。"

func _r440_cancel():
	if pending!=R440_JOB_PENDING:return
	var source:int=r440_armed_source
	var same:bool=sim!=null and r440_armed_model==sim.get_instance_id()
	pending="";r440_armed_source=-2;r440_armed_model=0
	if same:_r440_restore_context(source)

func _r440_tile_alive(b:Button)->bool:
	return is_instance_valid(b) and b.get_parent() in [compact_action_grid,compact_grid_target_row]

func _r440_label(row:Dictionary)->String:
	if not row.get("configured",false):return "工作集合點\n未設定"
	if not row.get("available",false):return "工作集合點\n目前不可用"
	return "工作集合點\n"+["糧食","木材","鐵礦"][row.kind]

func _r440_refresh_tiles():
	var source:int=_r440_source()
	var armed:bool=pending==R440_JOB_PENDING and source>=-1
	var active:bool=source>=-1
	var changed:=false
	if active:
		var row:Dictionary=sim.r440_worker_rally_state(seat,source)
		if not _r440_tile_alive(r440_set_button):
			if is_instance_valid(r440_set_button):r440_set_button.hide();r440_set_button.queue_free()
			r440_set_button=order_button("工作集合點","r440_worker_rally","res://ui/farm.svg")
			r440_set_button.name="R440WorkerJobRally";r440_set_button.custom_minimum_size=Vector2(148,116)
			compact_grid_add(r440_set_button,compact_action_grid);changed=true
		r440_set_button.text="取消工作設定" if armed else _r440_label(row)
		r440_set_button.tooltip_text="點選目前可見己方資源。只影響新出生村民；按原生採集路線與工作位，不能採集時保持待命。不改現有村民或費用。"
		r440_set_button.disabled=false
		if not r440_set_button.visible:r440_set_button.show();changed=true
		if not armed and row.get("configured",false):
			if not _r440_tile_alive(r440_clear_button):
				if is_instance_valid(r440_clear_button):r440_clear_button.hide();r440_clear_button.queue_free()
				r440_clear_button=order_button("清除工作點","r440_clear_rally")
				r440_clear_button.name="R440ClearWorkerJob";r440_clear_button.custom_minimum_size=Vector2(148,116)
				compact_grid_add(r440_clear_button,compact_action_grid);changed=true
			r440_clear_button.disabled=false;r440_clear_button.tooltip_text="清除新村民工作偏好；已出生或已採集村民不會轉工。"
			if not r440_clear_button.visible:r440_clear_button.show();changed=true
		elif is_instance_valid(r440_clear_button) and r440_clear_button.visible:r440_clear_button.hide();changed=true
	else:
		if is_instance_valid(r440_set_button) and r440_set_button.visible:r440_set_button.hide();changed=true
		if is_instance_valid(r440_clear_button) and r440_clear_button.visible:r440_clear_button.hide();changed=true
	if changed:_r102_reflow()

func _r440_arm():
	if not _r440_ui_scope() or not _r440_tile_alive(r440_set_button) or not r440_set_button.is_visible_in_tree() or r440_set_button.disabled:return
	if pending==R440_JOB_PENDING:
		_r440_cancel();refresh(0.);return
	var source:int=_r440_source()
	if source< -1:return
	if has_method("_native_repeat_clear"):call("_native_repeat_clear",true)
	r440_armed_source=source;r440_armed_model=sim.get_instance_id();pending=R440_JOB_PENDING
	status="點己方可見資源｜新村民工作集合點｜未付款。"
	refresh(0.)

func _r440_clear():
	if not _r440_ui_scope() or not pending.is_empty() or not _r440_tile_alive(r440_clear_button) or not r440_clear_button.is_visible_in_tree() or r440_clear_button.disabled:return
	var source:int=_r440_source()
	if source>=-1 and sim.r440_clear_worker_rally(seat,source):
		_r440_restore_context(source);refresh(0.)

func _r440_point(screen:Vector2):
	if not _r440_ui_scope() or r440_armed_model!=sim.get_instance_id():_r440_cancel();return
	var source:int=_r440_source()
	if source< -1:_r440_cancel();return
	var ground:Vector3=ground_on_screen(screen)
	var cell:Vector2i=cell_at(ground)
	if not visible_now(cell) or not sim._visible(seat,cell):status="工作點需目前可見己方資源。";return
	# Respect original actor/building/keep/tower precedence. A farm or
	# woodlot actual facility hit is an intentional own resource target.
	var ray:Vector3=-camera.global_transform.basis.z
	var facility:int=facility_at(ground,ray)
	if preview_worker_tap_direct_id(screen)>=0 or stronghold_at(cell,ground,ray)>=0 or hostile_tower_at(ground,ray)>=0 or (sim.hall_combat_active() and hostile_hall_at(ground,ray)>=0):
		status="請點資源本身，工作點未更改。";return
	var target:=-1
	if facility>=0:
		var site:Dictionary=sim.sites[facility]
		if site.kind=="farm":target=int(site.get("crop",-1))
		elif site.kind=="woodlot":target=int(site.get("timber",-1))
	else:
		# Exact documented native stock/field masks, no nearest guessed
		# hidden or ambiguous resource. Model validates source/owner/sight.
		var hits:Array=[]
		for pile:Dictionary in sim.stock:
			if not visible_now(pile.pos) or not sim._visible(seat,pile.pos) or not sim.r440_rally_target_valid(seat,source,pile.id):continue
			if pile.has("farm_site") or pile.has("woodlot_site"):continue
			var mask:Array=sim.map.stock_mask.get(pile.pos,[])
			var inside:bool=cell in mask if not mask.is_empty() else sim.map.distance(cell-pile.pos)<=1
			if sim.satellite_fields.has(pile.id):inside=inside or cell in sim.satellite_contacts(pile.id)
			if inside:hits.append(pile.id)
		if hits.size()==1:target=hits[0]
	if target<0 or not sim.r440_set_worker_rally(seat,source,target):
		status="只可設定該主城／村落可見、有效嘅資源工作點。";return
	_r440_cancel();refresh(0.)
