extends "res://frontier_v15_civic_crossroads_product_player_view.gd"
## Source-only visual refinement. Same tested R013 callbacks, codec, model,
## slot identity, menu lifecycle. No fake map or art screenshot.
const HomeProjection=preload("res://frontier_realm_home_frame.gd")
var hero_fit_qualified:=false
var hero_fit_receipt:Dictionary={}
var hero_pane:Control
var hero_route_pending:=""
var hero_requested_count:=0
var hero_fit_countdown:=0
var hero_fit_world_id:=0

func _show_lab_menu():
	cancel_hero_fit()
	super._show_lab_menu()
	hero_route_pending="";hero_requested_count=0;next_variant=Versions.NEW
	hero_fit_qualified=false;hero_fit_receipt={}
	for control:Node in lab_menu.get_children():
		lab_menu.remove_child(control);control.queue_free()
	var cover:=ColorRect.new();cover.color=Color("#101a1640");lab_menu.add_child(cover)
	cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);cover.mouse_filter=Control.MOUSE_FILTER_STOP
	var p:=Control.new();p.name="PocketWarTable";cover.add_child(p)
	p.set_anchors_preset(Control.PRESET_CENTER);p.offset_left=-450;p.offset_right=450;p.offset_top=-250;p.offset_bottom=250;p.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var gold:=Color("#c7aa72");var ivory:=Color("#f4e6c8");var muted:=Color("#c1cdc0")
	title_label(p,"PocketTitle","霧谷王旗",46,Vector2(14,6),Vector2(540,60),ivory,false,true)
	title_label(p,"PocketSubtitle","多路戰場｜3路攻防",28,Vector2(16,63),Vector2(540,38),gold)
	title_label(p,"PocketMode","2/4/6 人｜多路獨立存檔",23,Vector2(16,100),Vector2(540,32),muted)

	var backing:=Panel.new();backing.name="PocketMenuHost";p.add_child(backing);p.move_child(backing,0)
	backing.position=Vector2(0,0);backing.size=Vector2(568,500)
	backing.add_theme_stylebox_override("panel",title_style(Color("#132019eb"),Color("#c7aa72"),1));backing.mouse_filter=Control.MOUSE_FILTER_IGNORE
	hero_pane=Control.new();hero_pane.name="PocketRealCastlePane";p.add_child(hero_pane)
	hero_pane.position=Vector2(585,40);hero_pane.size=Vector2(315,405);hero_pane.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var hero_caption:=title_label(p,"PocketHeroCaption","霧谷王旗",22,Vector2(585,450),Vector2(315,34),ivory,true,true)
	hero_caption.add_theme_color_override("font_shadow_color",Color("#101815"));hero_caption.add_theme_constant_override("shadow_offset_x",2);hero_caption.add_theme_constant_override("shadow_offset_y",2)
	var enabled:=SaveScope.enabled()
	var counts:Array=[SaveScope.ordinary_count()] if SaveScope.ordinary_count() in [2,4,6] else [2,4,6]
	for i:int in counts.size():
		var n:int=counts[i];var half:int=n>>1;var y:=float(142+i*104)
		var row:=Panel.new();row.name="PocketModeRow"+str(n);p.add_child(row);row.position=Vector2(10,y);row.size=Vector2(548,94)
		row.add_theme_stylebox_override("panel",title_style(Color("#1b2b24"),Color("#796b4f"),1));row.mouse_filter=Control.MOUSE_FILTER_IGNORE
		title_label(row,"MatchMode","%d 對 %d"%[half,half],29,Vector2(8,8),Vector2(88,40),ivory,true,true)
		title_label(row,"MatchCount","%d 人"%n,22,Vector2(8,50),Vector2(88,32),muted,true)
		var mark:=TitleEmblem.new();mark.name="ActualTeamSchematic";row.add_child(mark)
		mark.position=Vector2(100,5);mark.size=Vector2(128,84);mark.setup(n)
		var b:=title_button(row,"NewPockets"+str(n),"新遊戲",Vector2(236,9),Vector2(144,76),true)
		b.disabled=not enabled;b.pressed.connect(show_new_variant_picker.bind(n))
		var info:Dictionary=title_slot_status(n)
		var can_load:bool=enabled and not info.available.is_empty()
		var label_:String=Versions.continue_text(info)
		var c:=title_button(row,"ContinuePockets"+str(n),label_,Vector2(388,9),Vector2(150,76),false)
		c.disabled=not can_load;c.pressed.connect(request_pocket_continue.bind(n))
	lab_status=title_label(p,"PocketSlotStatus","多路戰場｜手動儲存｜不自動覆蓋" if enabled else "此獨立存檔未啟用",23,Vector2(10,462),Vector2(548,34),muted,true)
	if SaveScope.ordinary_active_for(self):
		hero_caption.hide()
		var back:=title_button(p,"RegionalBackToMaps","返回地圖選擇",Vector2(620,420),Vector2(260,76),false)
		back.pressed.connect(request_regional_back)
	queue_hero_fit()

# A title can be destroyed just after Return, before its deferred camera
# fit would complete. Use cancellable one-shot frame callbacks, not
# suspended await stacks holding a soon-freed scene/Node argument.
func queue_hero_fit():
	cancel_hero_fit()
	if not is_instance_valid(world):return
	hero_fit_world_id=world.get_instance_id();hero_fit_countdown=2
	get_tree().process_frame.connect(_hero_fit_frame,CONNECT_ONE_SHOT)

func cancel_hero_fit():
	var tree:=get_tree()
	if tree!=null and tree.process_frame.is_connected(_hero_fit_frame):tree.process_frame.disconnect(_hero_fit_frame)
	hero_fit_countdown=0;hero_fit_world_id=0

func _hero_fit_frame():
	if hero_fit_world_id==0 or not title_active or not is_instance_valid(world) or world.get_instance_id()!=hero_fit_world_id:
		cancel_hero_fit();return
	hero_fit_countdown-=1
	if hero_fit_countdown>0:
		# A one-shot may still be connected while it is invoking the
		# callable. Reconnect after dispatch, not during signal iteration.
		_arm_hero_fit.call_deferred(hero_fit_world_id)
		return
	hero_fit_world_id=0
	fit_pocket_hero()

func _arm_hero_fit(expected_id:int):
	if hero_fit_countdown>0 and hero_fit_world_id==expected_id and title_active and is_inside_tree() and not get_tree().process_frame.is_connected(_hero_fit_frame):
		get_tree().process_frame.connect(_hero_fit_frame,CONNECT_ONE_SHOT)

func release_pocket_title_art():
	cancel_hero_fit()
	super.release_pocket_title_art()

func fit_pocket_hero():
	if not title_active or not is_instance_valid(world) or not is_instance_valid(hero_pane) or not pocket_title_art_ready:return
	var cam:Camera3D=pocket_title_diorama.camera
	var castle:Node3D=pocket_title_diorama.hero
	var original_transform:Transform3D=cam.global_transform
	var original_size:float=cam.size
	var safe:Rect2=hero_pane.get_global_rect().grow(-12.)
	var geometry:Dictionary=HomeProjection.geometry_rect(cam,[castle])
	if geometry.is_empty() or not safe.has_area():return
	var original:Rect2=geometry.box
	if not original.has_area():return
	var ratio:=minf(safe.size.x/original.size.x,safe.size.y/original.size.y)*.94
	cam.size=clampf(original_size/ratio,6.,22.)
	var scaled:Dictionary=HomeProjection.geometry_rect(cam,[castle])
	if scaled.is_empty():cam.size=original_size;return
	var scaled_box:Rect2=scaled.box
	var delta:=safe.get_center()-scaled_box.get_center()
	var pixels_per_world:=get_viewport().get_visible_rect().size.y/cam.size
	# Orthographic view-plane translation only; preserve actual angle.
	cam.global_position+=(-cam.global_basis.x*delta.x+cam.global_basis.y*delta.y)/pixels_per_world
	var final:Dictionary=HomeProjection.geometry_rect(cam,[castle])
	if not final.is_empty():
		var final_box:Rect2=final.box
		hero_fit_qualified=safe.encloses(final_box) and final_box.size.x>=safe.size.x*.70 and cam.global_basis.is_equal_approx(original_transform.basis)
		hero_fit_receipt={"before":original,"after":final_box,"safe":safe,"size":cam.size,"qualified":hero_fit_qualified}
	if not hero_fit_qualified:cam.global_transform=original_transform;cam.size=original_size

func mount_player_pause()->bool:
	if not super.mount_player_pause():return false
	# Real existing buttons/callback and hitboxes unchanged, prioritize
	# Resume with warmer contrast; Save remains outlined and explicit.
	pause_ui.resume_button.add_theme_stylebox_override("normal",title_style(Color("#354c3b"),Color("#e0c17e"),2))
	pause_ui.save_button.add_theme_stylebox_override("normal",title_style(Color("#25392f"),Color("#aa9464"),1))
	return true

func restore_lab_text(text:String)->bool:
	if not super.restore_lab_text(text):return false
	# Selection/transient armed orders are intentionally not serialized.
	# A freshly restored unselected match should begin with a clear field,
	# not unrelated expanded construction cards. No action or model data.
	if picked_units().is_empty() and selected_facility<0 and pending.is_empty() and not rally_mode and construction_retreat_actor<0:
		compact_grid_want_open=false
		compact_grid_present()
	return true

# The actual R014 native synthetic touch sent the emulated mouse release
# into a button whose CanvasLayer had synchronously been detached by its
# pressed signal (Godot can_process !is_inside_tree). Keep the emitter
# alive for the complete input dispatch. Only scene changes are deferred;
# no direct touch/mouse emulation or gameplay rules are changed.
func request_hero_new(count:int):
	if is_instance_valid(pocket_picker) or not hero_route_pending.is_empty() or pocket_busy or transition_pending or not title_active or not SaveScope.enabled() or not SaveScope.count_allowed(count):return
	hero_route_pending="new";hero_requested_count=count;pocket_busy=true
	for n:int in [2,4,6]:
		for prefix:String in ["NewPockets","ContinuePockets"]:
			var b:=find_child(prefix+str(n),true,false) as Button
			if is_instance_valid(b):b.disabled=true
	arm_hero_route.call_deferred()

func confirm_pocket_action(action:String):
	if action!="title":super.confirm_pocket_action(action);return
	if not hero_route_pending.is_empty() or pocket_busy or not Versions.live_view(self):return
	hero_route_pending="title";pocket_busy=true
	arm_hero_route.call_deferred()

func arm_hero_route():
	if not hero_route_pending.is_empty() and is_inside_tree() and not get_tree().process_frame.is_connected(finish_hero_route):
		get_tree().process_frame.connect(finish_hero_route,CONNECT_ONE_SHOT)

func finish_hero_route():
	# One-shot callback executes in the next frame, no suspended
	# coroutine retains the departing scene or a pending signal state.
	var route:=hero_route_pending;var count:=hero_requested_count
	hero_route_pending="";hero_requested_count=0;pocket_busy=false
	if route=="new" and title_active and SaveScope.enabled():start_lab(count,true)
	elif route=="title" and Versions.live_view(self):_show_lab_menu()

func _exit_tree():
	pocket_save_token.clear();pocket_picker=null;pocket_picker_count=0
	cancel_hero_fit()
	var tree:=get_tree()
	if tree!=null and tree.process_frame.is_connected(finish_hero_route):tree.process_frame.disconnect(finish_hero_route)
	hero_route_pending="";hero_requested_count=0
	# Preserve TeamView practice-guide and browser visibility callback cleanup.
	super._exit_tree()

func request_regional_back():
	if is_instance_valid(pocket_picker) or not SaveScope.ordinary_active_for(self) or not title_active or transition_pending or pocket_busy or not hero_route_pending.is_empty() or orientation_suspended:return
	var owner:=get_parent()
	if is_instance_valid(owner) and owner.has_method("request_crossroads_product_return"):owner.request_crossroads_product_return(self)

func show_new_variant_picker(count:int):
	if is_instance_valid(pocket_picker) or not hero_route_pending.is_empty() or pocket_busy or transition_pending or orientation_suspended or not title_active or not SaveScope.count_allowed(count):return
	pocket_picker_count=count
	pocket_picker=ColorRect.new();pocket_picker.name="CrossroadsNewVariantPicker";pocket_picker.color=Color("#0e1a17ee")
	lab_menu.add_child(pocket_picker);pocket_picker.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);pocket_picker.mouse_filter=Control.MOUSE_FILTER_STOP
	var panel:=Panel.new();pocket_picker.add_child(panel);panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.offset_left=-280;panel.offset_right=280;panel.offset_top=-240;panel.offset_bottom=240
	panel.add_theme_stylebox_override("panel",title_style(Color("#19271f"),Color("#c7aa72"),2));panel.mouse_filter=Control.MOUSE_FILTER_STOP
	title_label(panel,"NewVariantHeading","選擇 %d 人戰場｜資源數目相同"%count,32,Vector2(20,12),Vector2(520,65),Color("#f4e6c8"),true)
	if count==4:
		panel.offset_top=-255;panel.offset_bottom=255
		var basic:=title_button(panel,"CrossroadsNewStandard","開始標準｜糧食較近",Vector2(24,72),Vector2(512,92),true)
		var wood:=title_button(panel,"CrossroadsNewTimber","開始木材前線｜木材較近",Vector2(24,174),Vector2(512,92),false)
		var river:=title_button(panel,"CrossroadsNewRiverwood","開始河谷｜水路與高地",Vector2(24,276),Vector2(512,92),false)
		var cancel:=title_button(panel,"CrossroadsCancelPicker","返回",Vector2(24,378),Vector2(512,92),false)
		basic.pressed.connect(request_new_variant.bind(count,Versions.NEW));wood.pressed.connect(request_new_variant.bind(count,Versions.TIMBER));river.pressed.connect(request_new_variant.bind(count,Versions.RIVERWOOD));cancel.pressed.connect(request_cancel_picker)
		return
	var standard:=title_button(panel,"CrossroadsNewStandard","開始標準",Vector2(24,84),Vector2(512,80),true)
	title_label(panel,"StandardVariantDetail","標準｜糧食較近據點",22,Vector2(24,166),Vector2(512,32),Color("#c1cdc0"),true)
	var timber:=title_button(panel,"CrossroadsNewTimber","開始木材前線",Vector2(24,212),Vector2(512,80),false)
	title_label(panel,"TimberVariantDetail","木材較近據點｜糧食稍遠",22,Vector2(24,294),Vector2(512,32),Color("#c1cdc0"),true)
	var back:=title_button(panel,"CrossroadsCancelPicker","返回",Vector2(24,378),Vector2(512,80),false)
	standard.pressed.connect(request_new_variant.bind(count,Versions.NEW))
	timber.pressed.connect(request_new_variant.bind(count,Versions.TIMBER))
	back.pressed.connect(request_cancel_picker)

func request_new_variant(count:int,ver:int):
	if not is_instance_valid(pocket_picker) or pocket_picker.name!="CrossroadsNewVariantPicker" or pocket_picker_count!=count or pocket_busy or transition_pending or orientation_suspended or not title_active or not SaveScope.count_allowed(count) or ver not in [Versions.NEW,Versions.TIMBER,Versions.RIVERWOOD] or (ver==Versions.RIVERWOOD and count!=4):return
	pocket_busy=true
	for name_:String in ["CrossroadsNewStandard","CrossroadsNewTimber","CrossroadsNewRiverwood","CrossroadsCancelPicker"]:
		var b:=pocket_picker.find_child(name_,true,false) as Button
		if is_instance_valid(b):b.disabled=true
	_finish_new_variant.call_deferred(pocket_picker,count,ver)

func _finish_new_variant(expected,count:int,ver:int):
	await get_tree().process_frame
	if not is_instance_valid(expected) or not is_same(expected,pocket_picker) or not title_active or not pocket_busy:return
	expected.hide();expected.queue_free();pocket_picker=null;pocket_picker_count=0;pocket_busy=false
	if orientation_suspended or transition_pending or not SaveScope.count_allowed(count):return
	next_variant=ver
	request_hero_new(count)
