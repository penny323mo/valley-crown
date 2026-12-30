extends "res://frontier_v15_civic_crossroads_product_preview_view.gd"
## Standalone native 2P Crossroads duel candidate, fresh-only.
## Existing authoritative battlefield, camera, touch, selection, paid
## command buttons, fog, simulation and AI; no old PCK default changes.
const DuelEntry=preload("res://frontier_r47_duel_private.gd")
const DuelScope=preload("res://frontier_r47_duel_scope.gd")
const DuelSlotFence=preload("res://frontier_r47_duel_slot_fence.gd")
const DuelPause=preload("res://frontier_r47_duel_pause.gd")
const DuelBridge=preload("res://frontier_r47_duel_render_bridge.gd")
const DuelOrders=preload("res://frontier_r53_duel_orders.gd")
var duel_orders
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
	# No old JS API, no private storage access. Host mount has exact explicit
	# profile AND geometry gates; absent host leaves native canvas visible.
	if OS.has_feature("web"):
		web_readback_timer=Timer.new()
		web_readback_timer.wait_time=.5
		web_readback_timer.timeout.connect(_publish_web_readback)
		add_child(web_readback_timer)
		web_readback_timer.start()

func _lab_scope()->bool:
	return lab_ready and lab_wide and lab_count==2 and DuelScope.model(sim) and realm_difficulty=="normal"

func exact_open_pad_fallback_active()->bool:return _lab_scope() and not staff_overview
func preview_worker_tap_scope()->bool:return exact_open_pad_fallback_active()

func _show_lab_menu():
	duel_orders=null # native UI is retired with its CanvasLayer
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
	if is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="雙人木材前線｜本次不儲存"
	_mount_duel_orders() # optional native presentation only, never block the existing match
	set_process(true)
	return true

func _mount_duel_orders():
	if not DuelScope.active_view(self):return
	var header:=find_child("TeamHeader",true,false) as Control
	if not is_instance_valid(header):return
	var root:=header.get_parent() as Control
	if not is_instance_valid(root):return
	var candidate=DuelOrders.new()
	if candidate.mount_for(self,root):duel_orders=candidate
	else:candidate.free()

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
	pause_ui=DuelPause.new()
	pause_ui.mount_fresh(parent,locale,map_panel.back(false),realm_high_quality)
	pause_ui.open_button.anchor_left=anchors[0];pause_ui.open_button.anchor_top=anchors[1];pause_ui.open_button.anchor_right=anchors[2];pause_ui.open_button.anchor_bottom=anchors[3]
	pause_ui.open_button.offset_left=offsets[0];pause_ui.open_button.offset_top=offsets[1];pause_ui.open_button.offset_right=offsets[2];pause_ui.open_button.offset_bottom=offsets[3]
	pause_ui.toggle_requested.connect(toggle_match_pause)
	pause_ui.quality_requested.connect(toggle_realm_render_quality)
	pause_ui.return_requested.connect(_request_duel_title)
	pause_ui.confirm_requested.connect(_confirm_duel_title)
	pause_ui.set_paused(match_paused,false)
	return not is_instance_valid(pause_ui.save_button) and is_instance_valid(pause_ui.find_child("ReturnPocketTitle",true,false))

func _request_duel_title():
	if DuelScope.active_view(self) and match_paused and pause_ui is DuelPause:
		pause_ui.ask("title","返回主選單？此戰局未提供儲存，進度將不保留。")
func _confirm_duel_title(action:String):
	if action=="title" and DuelScope.active_view(self) and match_paused and pause_ui is DuelPause:
		_finish_duel_title.call_deferred(sim.get_instance_id())
func _finish_duel_title(model_id:int):
	if DuelScope.active_view(self) and match_paused and sim.get_instance_id()==model_id:
		_show_lab_menu()

func _publish_web_readback():
	if duel_render_bridge==null:
		var candidate=DuelBridge.new(self)
		if candidate.mount_web():duel_render_bridge=candidate
		else:candidate.dispose()
	var vp:=get_viewport().get_visible_rect()
	var buttons:Array=[]
	if title_active and is_instance_valid(title_new) and title_new.is_inside_tree() and title_new.is_visible_in_tree():
		var rect:=title_new.get_global_rect()
		var clip:=rect.intersection(vp)
		if clip.size.x>0. and clip.size.y>0.:
			buttons.append({"name":String(title_new.name),"enabled":not title_new.disabled,"rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"clip":[clip.position.x,clip.position.y,clip.size.x,clip.size.y]})
	var active:=DuelScope.active_view(self)
	var result:Dictionary={"schema":"vc-r47-crossroads-duel-two-readback/1","viewport":[vp.size.x,vp.size.y],"title":title_active,"transition":transition_pending or lab_new_pending,"buttons":buttons,"active":active,"paused":match_paused if active else false,"tick":sim.ticks if active else -1,"seats":sim.players.size() if active else 0,"keep_nodes":keep_views.size() if active else 0,"fog_size":sight_now.size() if active else 0,"model_bound":active,"mount":last_start,"save_mode":"fresh_only_codec_unqualified"}
	# Native readback is observational. Existing Web host never calls actions.
	result["duel_hud"]=duel_orders.readback() if active and is_instance_valid(duel_orders) else {"schema":DuelOrders.PROFILE,"active":false}
	JavaScriptBridge.eval("window.ValleyCrownDuelReadback="+JSON.stringify(result),true)

func set_match_paused(paused:bool,background:bool=false):
	super.set_match_paused(paused,background)
	if _lab_scope() and is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="雙人木材前線｜本次不儲存"
func return_to_launch_title():
	if _lab_scope() and sim.winner>=0:_show_lab_menu()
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
	if duel_render_bridge!=null:
		duel_render_bridge.dispose();duel_render_bridge=null
	super._exit_tree()
