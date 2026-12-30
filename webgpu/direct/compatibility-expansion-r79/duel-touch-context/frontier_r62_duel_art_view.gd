extends "res://frontier_v15_civic_crossroads_product_preview_view.gd"
## Standalone native 2P Crossroads duel candidate, fresh-only.
## Existing authoritative battlefield, camera, touch, selection, paid
## command buttons, fog, simulation and AI; no old PCK default changes.
const DuelEntry=preload("res://frontier_r47_duel_private.gd")
const DuelScope=preload("res://frontier_r62_duel_art_scope.gd")
const DuelSlotFence=preload("res://frontier_r47_duel_slot_fence.gd")
const DuelPause=preload("res://frontier_r47_duel_pause.gd")
const DuelBridge=preload("res://frontier_r62_duel_art_bridge.gd")
const R72HousePlacement=preload("res://frontier_r72_duel_house_placement.gd")
const R67Materials=preload("res://frontier_r67_duel_product_materials.gd")
var duel_product_materials=R67Materials.new()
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
	last_start["duel_art_mounted"]=r62_refresh_actual_landscape()
	duel_product_materials.refresh(self)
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
# R79: real selection owns the native construction tray. The inherited
# pocket console deliberately opened only building selection; this duel
# route explicitly opens on a fresh single owned current-visible worker.
# Do not change direct ground commands, gesture arbitration or payment.
func r79_context_worker()->int:
	if not DuelScope.active_view(self) or match_paused or orientation_suspended or debrief!=null or match_menu_open() or expanded_map_open() or sim.winner>=0 or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or selected_facility>=0:return -1
	var ids:Array=picked_units()
	if ids.size()!=1:return -1
	var id:int=ids[0]
	var a:Dictionary=sim._actor(seat,id,true)
	if a.is_empty() or not units.has(id) or not is_instance_valid(units[id]) or not units[id].visible or not visible_now(a.pos) or not sim._visible(seat,a.pos):return -1
	return id

func compact_grid_after_selection():
	super.compact_grid_after_selection()
	if r79_context_worker()<0 or not compact_grid_retract_enabled():return
	deck_category="build"
	compact_grid_want_open=true
	# Only presentation intent on this explicit freshly selected worker.
	# Existing GrandControls.refresh still owns actual visibility/enabled
	# tests, affordability, build action, cancel and exact resource debit.
	if grand_controls!=null:grand_controls.fold_open=true
	console_page=0
	console_signature.clear()

func present_console_page():
	# The existing actual GrandAction node, not a clone, occupies the first
	# construction page for workers. Preserve all other original buttons,
	# paging, category, disabled state, triggers and normal order elsewhere.
	var house:Button
	if r79_context_worker()>=0 and deck_category=="build" and grand_controls!=null:
		var i:int=grand_controls.actions.find("grand_house")
		if i>=0 and i<grand_controls.buttons.size():
			var actual:Button=grand_controls.buttons[i]
			if is_instance_valid(actual) and actual.visible and actual in console_commands:house=actual
	if not is_instance_valid(house):
		super.present_console_page()
		return
	var original:Array[Button]=console_commands.duplicate()
	console_commands.erase(house)
	console_commands.push_front(house)
	super.present_console_page()
	console_commands=original

func compact_grid_present():
	super.compact_grid_present()
	if not DuelScope.active_view(self) or not is_instance_valid(compact_grid_reopen):return
	# Manual close remains possible and is not undone on refresh. The
	# existing reopen button always identifies the active command context.
	compact_grid_reopen.text=("建造 +" if deck_category=="build" else ("軍事 +" if deck_category=="train" else "資源 +")) if r79_context_worker()>=0 else "指令 +"
	compact_grid_reopen.tooltip_text="開啟目前選取單位的原生指令"

func _web79_deck_state(b)->Dictionary:
	if not is_instance_valid(b) or not b is Button:return {"exists":false}
	var r:Rect2=_web72_clip(b)
	return {"exists":true,"name":String(b.name),"caption":b.text,"visible_in_tree":b.is_visible_in_tree(),"disabled":b.disabled,"clip":_web72_rect(r),"callback_count":b.pressed.get_connections().size()}

func _publish_web_readback():
	if not OS.has_feature("web"):return
	var vp:Rect2=get_viewport().get_visible_rect()
	var active:bool=DuelScope.active_view(self)
	var rows:Array=[]
	if title_active:_web72_button(title_new,"new_duel",rows)
	var input_ready:bool=active and not match_paused and not orientation_suspended and debrief==null and not match_menu_open() and not expanded_map_open() and sim.winner<0
	web72_publish_seq+=1
	var result:Dictionary={"schema":"vc-r79-duel-native-web-readback/1","private":true,"public":false,"native_canvas_only":true,"renderer_created":false,"native_draw_lease":false,"save_mode":"fresh_only_codec_unqualified","profile":DuelScope.PROFILE,"geometry":DuelScope.GEOMETRY_ID,"model":DuelScope.MODEL_ID,"viewport":[vp.size.x,vp.size.y],"title":title_active,"transition":transition_pending or lab_new_pending,"buttons":rows,"active":active,"model_bound":active,"sequence":web72_publish_seq,"input_allowed":input_ready}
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
			actors.append({"id":id,"point":[at.x,at.y],"kind":"worker","cargo":a.cargo,"mode":a.mode})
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
			_web72_button(console_prev,"page_prev",rows)
			_web72_button(console_next,"page_next",rows)
			_web72_button(actual_house,"grand_house",rows)
			if grand_controls!=null:_web72_button(grand_controls.economy_toggle,"civic_toggle",rows)
		result["native_deck"]={"category":String(deck_category),"want_open":compact_grid_want_open,"actual_grid_visible":is_instance_valid(compact_action_grid) and compact_action_grid.is_visible_in_tree(),"actual_target_row_visible":is_instance_valid(compact_grid_target_row) and compact_grid_target_row.is_visible_in_tree(),"current_worker":r79_context_worker(),"page":console_page,"deck_open":_web79_deck_state(compact_grid_reopen),"deck_close":_web79_deck_state(compact_grid_close),"build_tab":_web79_deck_state(deck_build_tab),"house":_web79_deck_state(actual_house),"page_next":_web79_deck_state(console_next),"page_prev":_web79_deck_state(console_prev)}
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
		result.merge({"tick":sim.ticks,"seats":sim.players.size(),"width":sim.map.width,"radius":sim.map.radius,"hex":sim.map.hex,"keep_nodes":keep_views.size(),"fog_size":sight_now.size(),"ground":ground,"current_b64":Marshalls.raw_to_base64(sight_now),"world_input_exclusions":exclusions,"own_current_worker_points":actors,"picked":picked_units(),"pending":pending,"bank":sim.bank(seat),"sites":sites,"paid_event":web72_paid_event,"material_bindings":duel_product_materials.receipt(self),"mount":last_start},true)
	JavaScriptBridge.eval("window.ValleyCrownR79NativeReadback="+JSON.stringify(result),true)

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
		r62_refresh_actual_landscape()
		duel_product_materials.refresh(self)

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
