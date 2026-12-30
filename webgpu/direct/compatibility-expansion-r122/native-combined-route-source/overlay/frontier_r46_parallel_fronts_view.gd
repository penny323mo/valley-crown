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
var title_new:Button
var session_seed:=6
var six_render_bridge
var web_readback_timer:Timer
var r122_native_readback_seq:int=0
var last_start:Dictionary={}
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

func _lab_scope()->bool:
	return lab_ready and lab_wide and lab_count==6 and ParallelScope.model(sim) and realm_difficulty=="normal"

func exact_open_pad_fallback_active()->bool:return _lab_scope() and not staff_overview
func preview_worker_tap_scope()->bool:return exact_open_pad_fallback_active()

func _show_lab_menu():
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
	lab_status=Label.new();locale.label(lab_status);lab_status.text="對稱初始路距｜AI 戰略尚未完整驗證";lab_status.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;column.add_child(lab_status)

func start_lab(count:int,wide:bool)->bool:
	if count!=6 or not wide or not title_active or transition_pending:return false
	var r:=ParallelEntry.start(ParallelScope.PRESET,count,session_seed)
	last_start={"entry":r.get("ok",false),"error":r.get("error",""),"controller":ParallelScope.controller(r.get("model"),r.get("bot")),"precinct":Precinct.ready(),"grand_controls":GrandControls.assets_ready(),"storehouse":StorehouseArt.prepare()}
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
	last_start["bound_controller"]=ParallelScope.controller(sim,bots)
	last_start["view_scope"]=ParallelScope.active_view(self)
	last_start["no_legacy_save_button"]=is_instance_valid(pause_ui) and not is_instance_valid(pause_ui.save_button)
	if not last_start.pause_mount or not last_start.bound_controller or not last_start.view_scope or not last_start.no_legacy_save_button:
		_show_lab_menu();lab_status.text="未能建立獨立六人控制器";return false
	if is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="平行前線｜本次不儲存"
	# Apply one actual native camera plan before first process tick.
	r86_tactical_camera_receipt=R86TacticalCamera.apply(self,true)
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
	pause_ui=ParallelPause.new()
	pause_ui.mount_fresh(parent,locale,map_panel.back(false),realm_high_quality)
	pause_ui.open_button.anchor_left=anchors[0];pause_ui.open_button.anchor_top=anchors[1];pause_ui.open_button.anchor_right=anchors[2];pause_ui.open_button.anchor_bottom=anchors[3]
	pause_ui.open_button.offset_left=offsets[0];pause_ui.open_button.offset_top=offsets[1];pause_ui.open_button.offset_right=offsets[2];pause_ui.open_button.offset_bottom=offsets[3]
	pause_ui.toggle_requested.connect(toggle_match_pause)
	pause_ui.quality_requested.connect(toggle_realm_render_quality)
	pause_ui.return_requested.connect(_request_parallel_title)
	pause_ui.confirm_requested.connect(_confirm_parallel_title)
	pause_ui.set_paused(match_paused,false)
	return not is_instance_valid(pause_ui.save_button) and is_instance_valid(pause_ui.find_child("ReturnPocketTitle",true,false))

func _request_parallel_title():
	if ParallelScope.active_view(self) and match_paused and pause_ui is ParallelPause:
		pause_ui.ask("title","返回主選單？此戰局未提供儲存，進度將不保留。")
func _confirm_parallel_title(action:String):
	if action=="title" and ParallelScope.active_view(self) and match_paused and pause_ui is ParallelPause:
		_finish_parallel_title.call_deferred(sim.get_instance_id())
func _finish_parallel_title(model_id:int):
	if ParallelScope.active_view(self) and match_paused and sim.get_instance_id()==model_id:
		if not _r122_return_to_shared_title():_show_lab_menu()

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
	var input_ready:bool=active and not match_paused and not orientation_suspended and debrief==null and not match_menu_open() and not expanded_map_open() and sim.winner<0
	result.merge({"schema":"vc-r122-six-native-readback/1","profile":ParallelScope.PROFILE,"geometry":ParallelScope.Geometry.CANDIDATE_ID,"model":ParallelScope.Model.PARALLEL_MODEL_ID,"sequence":r122_native_readback_seq,"native_canvas_only":true,"renderer_created":false,"native_draw_lease":false,"input_allowed":input_ready,"native_observed_ms":Time.get_ticks_msec()},true)
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	if router!=null:result["route_epoch"]=router.r122_route_epoch
	if active:
		result.merge(_r122_observe_current_native_input(input_ready),true)
	JavaScriptBridge.eval("window.ValleyCrownR122SixNativeReadback=Object.assign("+JSON.stringify(result)+",{published_browser_ms:performance.now()})",true)

func set_match_paused(paused:bool,background:bool=false):
	super.set_match_paused(paused,background)
	if _lab_scope() and is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="平行前線｜本次不儲存"
func return_to_launch_title():
	if _lab_scope() and sim.winner>=0 and not _r122_return_to_shared_title():_show_lab_menu()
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
	if six_render_bridge!=null:
		six_render_bridge.dispose();six_render_bridge=null
	super._exit_tree()

# Existing native Home button still pans first; zoom only after explicit
# Home from broad view. Pinch/wheel, map jumps and manual closer zoom stay.
func focus_home():
	super.focus_home()
	if _lab_scope() and not title_active and not transition_pending and not match_paused and not orientation_suspended and pending.is_empty() and touch.positions.is_empty() and camera.size>=31.:
		var framed:Dictionary=R86TacticalCamera.apply(self,false)
		if framed.get("applied",false):r86_tactical_camera_receipt=framed

# Only called after the foregoing existing native pause confirmation/winner.
func _r122_return_to_shared_title()->bool:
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
