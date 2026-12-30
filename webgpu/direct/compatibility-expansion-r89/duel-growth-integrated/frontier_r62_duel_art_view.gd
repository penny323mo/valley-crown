extends "res://frontier_v15_civic_crossroads_product_preview_view.gd"
## Standalone native 2P Crossroads duel candidate, fresh-only.
## Existing authoritative battlefield, camera, touch, selection, paid
## command buttons, fog, simulation and AI; no old PCK default changes.
const DuelEntry=preload("res://frontier_r88_duel_growth_entry.gd")
const DuelScope=preload("res://frontier_r62_duel_art_scope.gd")
const DuelSlotFence=preload("res://frontier_r47_duel_slot_fence.gd")
const DuelPause=preload("res://frontier_r47_duel_pause.gd")
const DuelBridge=preload("res://frontier_r62_duel_art_bridge.gd")
const R72HousePlacement=preload("res://frontier_r72_duel_house_placement.gd")
const R67Materials=preload("res://frontier_r67_duel_product_materials.gd")
var duel_product_materials=R67Materials.new()
const R83DetailedKeep=preload("res://frontier_r83_duel_detailed_keep.gd")
var duel_detailed_keep=R83DetailedKeep.new()
const R87DuelCamera=preload("res://frontier_r87_duel_tactical_camera.gd")
var r87_tactical_camera_receipt:Dictionary={}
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

func _lab_scope()->bool:
	return lab_ready and lab_wide and lab_count==2 and DuelScope.model(sim) and realm_difficulty=="normal"

func exact_open_pad_fallback_active()->bool:return _lab_scope() and not staff_overview
func preview_worker_tap_scope()->bool:return exact_open_pad_fallback_active()

func _show_lab_menu():
	if OS.has_feature("web"):JavaScriptBridge.eval("window.ValleyCrownR89DuelAimReadback=null",true)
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
	if is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="雙人木材前線｜本次不儲存"
	duel_detailed_keep.refresh(self)
	last_start["duel_art_mounted"]=r62_refresh_actual_landscape()
	duel_product_materials.refresh(self)
	# One native camera plan after actual donor/material/HUD mount.
	r87_tactical_camera_receipt=R87DuelCamera.apply(self,true)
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
# R89 read-only compact live touch observation. Full evidence readback
# remains separate. Neither this publication nor its DOM notification is
# a gesture, command, model mutation, or selection. Existing native input
# keeps its exact direct-hit, clear-ground and down/up ownership checks.
var r89_aim_sequence:int=0
var r89_aim_last_ms:int=-100000
func r89_publish_current_aim():
	if not OS.has_feature("web"):return
	var now:int=Time.get_ticks_msec()
	if now-r89_aim_last_ms<100:return
	r89_aim_last_ms=now
	r89_aim_sequence+=1
	var active:bool=DuelScope.active_view(self)
	var ready:bool=active and preview_first_worker_tap_active()
	var vp:Rect2=get_viewport().get_visible_rect()
	var rows:Array=[]
	if ready:
		var exclusions:Array=_web72_exclusions()
		for id:int in sim.players[seat].worker_ids:
			var a:Dictionary=sim._actor(seat,id,true)
			var p:Dictionary=r84_pose.get(id,{})
			if a.is_empty() or p.is_empty() or not r84_own_worker(id) or a.cargo!=0 or a.mode=="build" or p.tick!=sim.ticks:continue
			var at:Vector2=p.at
			if not vp.has_point(at) or exclusions.any(func(x):return Rect2(x[0],x[1],x[2],x[3]).has_point(at)):continue
			if preview_worker_tap_direct_id(at)!=id or not preview_worker_tap_clear_ground(at):continue
			var stable:int=maxi(0,int(p.sample_ms)-int(p.since))
			rows.append({"id":id,"point":[at.x,at.y],"cargo":a.cargo,"mode":a.mode,"stable_ms":stable,"actual_native_direct_id":id,"actual_tick":sim.ticks})
	var result:Dictionary={"schema":"vc-r89-duel-light-current-aim/1","private":true,"public":false,"observation_only":true,"profile":DuelScope.PROFILE,"sequence":r89_aim_sequence,"full_readback_sequence":web72_publish_seq,"model_instance":sim.get_instance_id() if active else 0,"tick":sim.ticks if active else -1,"viewport":[vp.size.x,vp.size.y],"active":active,"ready":ready,"picked":picked_units() if active else [],"workers":rows,"native_ms":now}
	# A small origin-local data event lets the browser observe the actual
	# publication before the heavyweight full fog/material receipt. It has
	# no listeners in the native input/command path and cannot send action.
	JavaScriptBridge.eval("{const p=Object.assign("+JSON.stringify(result)+",{published_browser_ms:performance.now()});window.ValleyCrownR89DuelAimReadback=p;window.dispatchEvent(new CustomEvent('valley-crown-r89-current-aim',{detail:p}));}",true)

func r84_own_worker(id:int)->bool:
	if id<0 or not DuelScope.active_view(self):return false
	var a:Dictionary=sim._actor(seat,id,true)
	return not a.is_empty() and units.has(id) and is_instance_valid(units[id]) and units[id].visible and visible_now(a.pos) and sim._visible(seat,a.pos)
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
	super._unhandled_input(event)
	var after:Array=picked_units().duplicate() if DuelScope.active_view(self) else []
	var captured:int=int(preview_worker_tap.get("worker",-1))
	r84_touch_trace.append({"index":event.index,"down":event.pressed,"canceled":event.canceled,"screen":[screen.x,screen.y],"actual_model":sim.get_instance_id(),"native_tick_before":before_tick,"native_tick_after":sim.ticks,"native_ms":now,"readback_sequence":web72_publish_seq,"first_pick_eligible":eligible,"clear_ground":clear,"own_direct_candidate":point_row,"owned_intent_before":intent_before,"owned_intent_after":captured if r84_own_worker(captured) else -1,"picked_before":before,"picked_after":after,"pending_after":pending})
	if r84_touch_trace.size()>16:r84_touch_trace.pop_front()
func _publish_web_readback():
	if not OS.has_feature("web"):return
	var vp:Rect2=get_viewport().get_visible_rect()
	var active:bool=DuelScope.active_view(self)
	var rows:Array=[]
	if title_active:_web72_button(title_new,"new_duel",rows)
	var input_ready:bool=active and not match_paused and not orientation_suspended and debrief==null and not match_menu_open() and not expanded_map_open() and sim.winner<0
	web72_publish_seq+=1
	var result:Dictionary={"schema":"vc-r89-duel-native-web-readback/1","private":true,"public":false,"native_canvas_only":true,"renderer_created":false,"native_draw_lease":false,"save_mode":"fresh_only_codec_unqualified","profile":DuelScope.PROFILE,"opponent_policy":"vc-r88-exact-duel-paid-economy-growth/1","geometry":DuelScope.GEOMETRY_ID,"model":DuelScope.MODEL_ID,"viewport":[vp.size.x,vp.size.y],"title":title_active,"transition":transition_pending or lab_new_pending,"buttons":rows,"active":active,"model_bound":active,"sequence":web72_publish_seq,"input_allowed":input_ready}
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
		result.merge({"tick":sim.ticks,"seats":sim.players.size(),"width":sim.map.width,"radius":sim.map.radius,"hex":sim.map.hex,"keep_nodes":keep_views.size(),"fog_size":sight_now.size(),"ground":ground,"current_b64":Marshalls.raw_to_base64(sight_now),"world_input_exclusions":exclusions,"own_current_worker_points":actors,"picked":picked_units(),"pending":pending,"bank":sim.bank(seat),"sites":sites,"paid_event":web72_paid_event,"material_bindings":duel_product_materials.receipt(self),"native_detailed_keep":duel_detailed_keep.receipt(self),"native_tactical_camera":r87_tactical_camera_receipt.duplicate(true),"actual_native_world_touch_trace":r84_touch_trace,"native_observed_ms":Time.get_ticks_msec(),"mount":last_start},true)
	JavaScriptBridge.eval("window.ValleyCrownR89NativeReadback=Object.assign("+JSON.stringify(result)+",{published_browser_ms:performance.now()})",true)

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
	_r62_release_landscape()
	if duel_render_bridge!=null:
		duel_render_bridge.dispose();duel_render_bridge=null
	super._exit_tree()


# Exact 197-square regional native mesh, fresh-only. Source producer installs
# actual same shader/ground resources on this scene, never on old R47.
const R62Terrain=preload("res://frontier_v15_civic_crossroads_product_terrain.gd")
const R62Forecourt=preload("res://frontier_r62_duel_gate_forecourt.gd")
var product_landscape
var r62_landscape_attempted:=false
func draw_ground(town_court:bool=false):
	if not DuelScope.model(sim) or staff_overview:
		super.draw_ground(town_court);return
	terrain_art=R62Terrain.new()
	world.add_child(terrain_art.build(sim.map,CELL,sight_texture,true,true,true,true,true,false,true,true))

func _r62_release_landscape():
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

func refresh(delta:float):
	super.refresh(delta)
	if DuelScope.active_view(self):
		duel_detailed_keep.refresh(self)
		r62_refresh_actual_landscape()
		duel_product_materials.refresh(self)
		r84_sample_actual_pose()
		r89_publish_current_aim()

## Actual touch/click still reaches the existing authoritative point handler.
## Just refine the visible rejection reason for this exact 2P housing route.
func point(screen:Vector2):
	var inspect_house:bool=DuelScope.active_view(self) and not match_paused and debrief==null and pending=="housing" and not rally_mode and construction_retreat_actor<0
	var center:Vector2i=cell_at(ground_on_screen(screen)) if inspect_house else Vector2i.ZERO
	var workers:Array=picked_units().duplicate() if inspect_house else []
	var before:int=sim.sites.size() if inspect_house else -1
	var bank_before:Array=sim.bank(seat) if inspect_house and OS.has_feature("web") else []
	super.point(screen)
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
