extends "res://frontier_v15_civic_crossroads_product_preview_view.gd"
## Separate native entry, explicit scene only; uses the real inherited 3D
## battlefield, selection, point orders, camera, paid controls, fog and AI.
const FoodEntry=preload("res://frontier_v36_civic_crossroads_food_access_private.gd")
const FoodScope=preload("res://frontier_v37_food_access_scope.gd")
const FoodSlot=preload("res://frontier_v37_food_access_slot.gd")
const FoodView=preload("res://frontier_v37_food_access_view_checkpoint.gd")
const FoodPause=preload("res://frontier_v9_pocket_player_pause.gd")
const LegacySlotFence=preload("res://frontier_v37_food_access_legacy_slot_fence.gd")
const RouteBridge=preload("res://frontier_v37_food_access_title_bridge.gd")
const EntryCount:=6
var session_seed:=6
var title_new:Button
var title_continue:Button
var title_row:BoxContainer
var title_note:Label
var title_heading:Label
var title_detail:Label
var title_column:VBoxContainer
var title_status_label:Label
const SixRenderBridge=preload("res://frontier_r39_six_render_bridge.gd")
var six_render_bridge
var pocket_busy:bool:
	get:return save_busy
var web_readback_timer:Timer
var route_bridge
var title_status:Dictionary={}
var save_token:Dictionary={}
var save_busy:=false
var last_save:Dictionary={}
var last_load:Dictionary={}
var last_start:Dictionary={}

func _ready():
	realm_save_flow=LegacySlotFence.new()
	route_bridge=RouteBridge.new(self)
	super._ready()
	get_viewport().size_changed.connect(_resize_private_title)
	_resize_private_title.call_deferred()
	# Standalone direct native Web route only. Readback carries actual UI
	# bounds and local lifecycle/tick status; no JS input or state commands.
	if OS.has_feature("web"):
		web_readback_timer=Timer.new()
		web_readback_timer.wait_time=0.5
		web_readback_timer.timeout.connect(_publish_web_readback)
		add_child(web_readback_timer);web_readback_timer.start()

func _lab_scope()->bool:
	return lab_ready and lab_wide and lab_count==EntryCount and FoodScope.model(sim) and realm_difficulty=="normal"

func exact_open_pad_fallback_active()->bool:return _lab_scope() and not staff_overview
func preview_worker_tap_scope()->bool:return exact_open_pad_fallback_active()

func _title_button(parent:Control,name_:String,caption:String)->Button:
	var b:=Button.new();b.name=name_;b.text=caption;locale.button(b);b.add_theme_font_size_override("font_size",26);b.custom_minimum_size=Vector2(280,70);parent.add_child(b);return b

func _show_lab_menu():
	set_process(false);lab_ready=false;title_active=true;lab_count=0;lab_wide=false;lab_new_pending=false;transition_pending=false
	save_busy=false;save_token.clear()
	if is_instance_valid(world):remove_child(world);world.queue_free()
	for level in get_children():
		if level is CanvasLayer:remove_child(level);level.queue_free()
	world=null;pause_ui=null;debrief=null;bots=null
	lab_menu=CanvasLayer.new();lab_menu.name="FoodAccessPrivateTitle";add_child(lab_menu)
	var bg:=ColorRect.new();bg.color=Color("#14251d");lab_menu.add_child(bg);bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var center:=CenterContainer.new();bg.add_child(center);center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var box:=VBoxContainer.new();title_column=box;center.add_child(box);box.add_theme_constant_override("separation",14)
	var title:=Label.new();title_heading=title;locale.label(title,"title");title.text="霧谷王旗｜六人南北前線";title.add_theme_font_size_override("font_size",36);title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;box.add_child(title)
	var detail:=Label.new();title_detail=detail;locale.label(detail);detail.text="3 對 3 · 木材與糧食前線\n單人領軍、五名原生 AI · 獨立存檔";detail.add_theme_font_size_override("font_size",23);detail.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;box.add_child(detail)
	var row:=BoxContainer.new();title_row=row;row.add_theme_constant_override("separation",14);row.alignment=BoxContainer.ALIGNMENT_CENTER;box.add_child(row)
	title_new=_title_button(row,"NewFoodAccessSix","開始六人戰場");title_new.pressed.connect(request_lab_new.bind(EntryCount,true))
	title_continue=_title_button(row,"ContinueFoodAccessSix","繼續上次六人戰局");title_continue.pressed.connect(request_private_continue)
	# Header/transport only, strict decode is performed once on Continue and
	# never overwrites an unreadable slot. Old storage is not enumerated.
	title_status=FoodSlot.new().read_slot()
	title_continue.disabled=not title_status.get("ok",false) or title_status.get("text","").is_empty()
	lab_status=Label.new();title_status_label=lab_status;locale.label(lab_status);lab_status.text="已保留獨立存檔" if not title_continue.disabled else ("獨立存檔未能讀取｜原資料保留" if not title_status.ok else "未有存檔｜手動儲存")
	lab_status.add_theme_font_size_override("font_size",20);lab_status.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;box.add_child(lab_status)
	var note:=Label.new();title_note=note;locale.label(note);note.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;box.add_child(note)
	_resize_private_title()

func _resize_private_title():
	if not title_active or not is_instance_valid(title_row) or not title_row.is_inside_tree():return
	var viewport_size:=get_viewport().get_visible_rect().size
	var narrow:bool=viewport_size.x<viewport_size.y
	title_row.vertical=narrow
	title_row.add_theme_constant_override("separation",20 if narrow else 18)
	title_column.add_theme_constant_override("separation",22 if narrow else 14)
	var button_size:=Vector2(720,144) if narrow else Vector2(340,100)
	for b:Button in [title_new,title_continue]:
		b.custom_minimum_size=button_size
		b.add_theme_font_size_override("font_size",40 if narrow else 27)
	title_heading.add_theme_font_size_override("font_size",48 if narrow else 36)
	title_detail.add_theme_font_size_override("font_size",32 if narrow else 23)
	title_status_label.add_theme_font_size_override("font_size",32 if narrow else 20)
	title_note.add_theme_font_size_override("font_size",28 if narrow else 18)
	title_note.text="獨立存檔，不修改四人戰局\n戰場建議橫向顯示" if narrow else "獨立開發場景 · 不會修改四人戰局或舊存檔"

func _readback_button(button:Button)->Dictionary:
	if not is_instance_valid(button) or not button.is_inside_tree() or not button.is_visible_in_tree():return {}
	var full:=button.get_global_rect()
	var clip:=full.intersection(get_viewport().get_visible_rect())
	if clip.size.x<=0 or clip.size.y<=0:return {}
	return {"name":String(button.name),"enabled":not button.disabled,"rect":[full.position.x,full.position.y,full.size.x,full.size.y],"clip":[clip.position.x,clip.position.y,clip.size.x,clip.size.y]}

func _publish_web_readback():
	if six_render_bridge==null:
		var candidate=SixRenderBridge.new(self)
		if candidate.mount_web():six_render_bridge=candidate
		else:candidate.dispose()
	# No positions, enemy-unit data, storage data, input dispatch or bypass.
	var viewport_size:=get_viewport().get_visible_rect().size
	var buttons:Array=[]
	var pool:Array=[title_new,title_continue] if title_active else []
	if not title_active and is_instance_valid(pause_ui):
		pool=[pause_ui.open_button,pause_ui.resume_button,pause_ui.save_button,pause_ui.confirmed_button,pause_ui.cancel_button,pause_ui.find_child("ReturnPocketTitle",true,false)]
	for button in pool:
		if button is Button:
			var row:=_readback_button(button)
			if not row.is_empty():buttons.append(row)
	var active:=_lab_scope() and not title_active
	var result:Dictionary={"schema":"vc-r38-direct-native-six-readback/1","viewport":[viewport_size.x,viewport_size.y],"title":title_active,"transition":transition_pending or lab_new_pending,"buttons":buttons,"active":active,"paused":match_paused if active else false,
		"tick":sim.ticks if active else -1,"seats":sim.players.size() if active else 0,"keep_nodes":keep_views.size() if active else 0,"fog_size":sight_now.size() if active else 0,"model_bound":FoodScope.controller(sim,bots) if active else false,
		"mount":last_start,"save":last_save,"load":last_load,"save_busy":save_busy}
	JavaScriptBridge.eval("window.ValleyCrownSixPrivateReadback="+JSON.stringify(result),true)

func _mount_match(r:Dictionary,restored:bool)->bool:
	last_start={"entry":r.get("ok",false),"entry_error":r.get("error",""),"controller":FoodScope.controller(r.get("model"),r.get("bot")),"precinct":Precinct.ready(),"grand_controls":GrandControls.assets_ready(),"storehouse":StorehouseArt.prepare(),"restored":restored}
	if not last_start.entry or not last_start.controller or not last_start.precinct or not last_start.grand_controls or not last_start.storehouse:return false
	set_process(false)
	if sim!=null and sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
	sim=r.model;session_seed=r.seed;lab_count=EntryCount;lab_wide=true;lab_ready=true;lab_error="";realm_difficulty="normal"
	enable_bots=false
	_pocket_restoring=restored
	var ok:=rebuild_map_view("grand_estates_realm","stronghold",r if restored else {})
	_pocket_restoring=false
	last_start["rebuild"]=ok
	if not ok:
		_show_lab_menu();lab_status.text="未能重建六人戰場";return false
	bots=r.bot;enable_bots=true
	last_start["bound_controller"]=FoodScope.controller(sim,bots);last_start["view_scope"]=_lab_scope()
	last_start["pause_mount"]=_mount_private_pause() if last_start.bound_controller and last_start.view_scope else false
	if not last_start.pause_mount:
		_show_lab_menu();lab_status.text="未能建立六人獨立存檔控制";return false
	if restored and (not match_paused or sight_now!=r.current or sight_then!=r.explored or not focus.is_equal_approx(Vector3(r.memory.focus[0],0,r.memory.focus[1])) or not is_equal_approx(camera.size,r.memory.zoom)):
		_show_lab_menu();lab_status.text="未能重建原有視野及鏡頭；存檔保留";return false
	if restored:
		pause_ui.show_load_result()
	set_process(true)
	return true

func start_lab(count:int,wide:bool)->bool:
	if not title_active or transition_pending or count!=EntryCount or not wide:return false
	var actual:=FoodEntry.start(FoodEntry.PRESET,EntryCount,session_seed)
	if not _mount_match(actual,false):
		if is_instance_valid(lab_status):lab_status.text="六人地圖未能建立｜原資料保留"
		return false
	return true

func restore_lab_text(text:String)->bool:
	if not title_active or transition_pending or staff_overview:return false
	var r:=FoodView.new().decode(text)
	return _mount_match(r,true)
func restore_lab_witness(_w,_count:int,_sha:String)->bool:return false
func request_private_continue():
	if not title_active or transition_pending or lab_new_pending or not is_instance_valid(title_continue) or title_continue.disabled:return
	var raw:=FoodSlot.new().read_slot()
	if not raw.ok or raw.text.is_empty():lab_status.text="存檔未能讀取，原資料保留";return
	var expected:String=raw.text.sha256_text();transition_pending=true
	title_new.disabled=true;title_continue.disabled=true
	_finish_private_continue.call_deferred(expected)
func _finish_private_continue(expected:String):
	await get_tree().process_frame
	if not title_active or not transition_pending:return
	transition_pending=false
	var raw:=FoodSlot.new().read_slot()
	last_load={"ok":false,"error":"slot_changed_or_invalid"}
	if raw.ok and not raw.text.is_empty() and raw.text.sha256_text()==expected and restore_lab_text(raw.text):
		last_load={"ok":true,"sha":expected,"tick":sim.ticks}
	else:
		_show_lab_menu();lab_status.text="讀取失敗，原存檔保留"

func _mount_private_pause()->bool:
	if not is_instance_valid(pause_ui):return false
	var old=pause_ui
	var parent:=old.get_parent() as Control
	if parent==null:return false
	var anchors:Array=[old.open_button.anchor_left,old.open_button.anchor_top,old.open_button.anchor_right,old.open_button.anchor_bottom]
	var offsets:Array=[old.open_button.offset_left,old.open_button.offset_top,old.open_button.offset_right,old.open_button.offset_bottom]
	parent.remove_child(old);old.queue_free()
	var raw:=FoodSlot.new().read_slot()
	pause_ui=FoodPause.new()
	pause_ui.mount_pocket(parent,locale,map_panel.back(false),raw.ok and not raw.get("text","").is_empty(),realm_high_quality)
	pause_ui.open_button.anchor_left=anchors[0];pause_ui.open_button.anchor_top=anchors[1];pause_ui.open_button.anchor_right=anchors[2];pause_ui.open_button.anchor_bottom=anchors[3]
	pause_ui.open_button.offset_left=offsets[0];pause_ui.open_button.offset_top=offsets[1];pause_ui.open_button.offset_right=offsets[2];pause_ui.open_button.offset_bottom=offsets[3]
	pause_ui.toggle_requested.connect(toggle_match_pause)
	pause_ui.quality_requested.connect(toggle_realm_render_quality)
	pause_ui.save_requested.connect(request_realm_save_slot)
	pause_ui.return_requested.connect(_request_private_title)
	pause_ui.confirm_requested.connect(_confirm_private_action)
	pause_ui.cancel_button.pressed.connect(func():save_token.clear())
	pause_ui.set_paused(match_paused,false)
	return is_instance_valid(pause_ui.save_button)
func set_match_paused(paused:bool,background:bool=false):
	if save_busy:return
	if not paused:save_token.clear()
	super.set_match_paused(paused,background)
	if _lab_scope() and pause_ui is FoodPause and match_paused:pause_ui.mode_label.text="六人南北前線｜手動儲存"
func request_realm_save_slot():
	if save_busy or not FoodScope.live_view(self) or not pause_ui is FoodPause:return
	var raw:=FoodSlot.new().read_slot()
	if not raw.ok:pause_ui.mode_label.text="未能確認原存檔，不會覆蓋";return
	var old_sha:String=raw.text.sha256_text() if not raw.text.is_empty() else ""
	save_token={"sha":old_sha,"model":sim.get_instance_id(),"bot":bots.get_instance_id()}
	pause_ui.ask("save","儲存六人戰局？" if old_sha.is_empty() else "確認覆蓋本六人存檔？")
func _request_private_title():
	if not save_busy and FoodScope.live_view(self) and pause_ui is FoodPause:
		save_token.clear();pause_ui.ask("title","返回主選單？未儲存進度不會保留。")
func _valid_token()->bool:
	return FoodScope.live_view(self) and not save_token.is_empty() and save_token.model==sim.get_instance_id() and save_token.bot==bots.get_instance_id()
func _confirm_private_action(action:String):
	if save_busy or not FoodScope.live_view(self):return
	if action=="title":_show_lab_menu();return
	if action!="save" or not _valid_token():return
	save_busy=true;pause_ui.save_button.disabled=true;pause_ui.resume_button.disabled=true;pause_ui.quality_button.disabled=true
	pause_ui.mode_label.text="正在儲存獨立戰局..."
	finish_realm_save_slot.call_deferred()
func finish_realm_save_slot():
	await get_tree().process_frame
	if not save_busy or not _valid_token() or not pause_ui is FoodPause:
		save_token.clear();save_busy=false;return
	var slot:=FoodSlot.new()
	var raw:=slot.read_slot()
	var old_sha:String=raw.get("text","").sha256_text() if not raw.get("text","").is_empty() else ""
	last_save={"ok":false,"error":"slot_changed_or_invalid"}
	if raw.ok and old_sha==save_token.sha:
		# Validate an existing slot completely before overwrite; corrupted old
		# bytes remain intact even after confirmation.
		var old_valid:bool=old_sha.is_empty() or slot.read_verified().ok
		if old_valid:
			var captured:=FoodView.new().capture(self)
			last_save=slot.write_slot(captured.text) if captured.ok else captured
			if last_save.ok:last_save["sha"]=captured.text.sha256_text()
	save_token.clear();save_busy=false
	pause_ui.show_save_result(last_save.ok,not old_sha.is_empty())
	pause_ui.save_button.disabled=false;pause_ui.resume_button.disabled=false;pause_ui.quality_button.disabled=false


# This private 6P direct native canvas does not grant the 4P renderer
# viewport recovery/disable lease. Standard native pause and input remain.
func external_viewport_recovery_active()->bool:return false
func external_viewport_resume_ready()->bool:return false
func external_viewport_recovery_snapshot()->Dictionary:return {}
func external_viewport_resume_from_bridge()->bool:return false
func _exit_tree():
	if six_render_bridge!=null:six_render_bridge.dispose();six_render_bridge=null
	super._exit_tree()
