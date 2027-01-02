extends "res://frontier_r70_native_battle_hud_layout.gd"
## Reuse the qualified native 4P instrument and actual action containers
## in the exact fresh duel only. The existing native worker shortcut may
## be used in the explicitly admitted private Web duel, never via 4P bridge.
const Duel=preload("res://frontier_r62_duel_art_scope.gd")
const ParallelProduction=preload("res://frontier_r168_native_parallel_production.gd")
var parallel_production=ParallelProduction.new()
const PROFILE="vc-r239-duel-native-field-instrument/1"
var studio:Dictionary={}
var settled:Dictionary={}
# Touch-to-mouse emulation dispatches the GUI mouse release *before*
# the matching raw ScreenTouch release in Godot 4.6.3. Preserve the real
# native pressed signal, then validate once after raw cleanup. A second
# finger at any time during this exact button gesture invalidates it.
var duel_worker_press_token:int=0
var duel_worker_press_model:int=0
var duel_worker_press_active:=false
var duel_worker_press_blocked:=false
var duel_worker_press_pending:=false


# Exact private fresh duel, not legacy/default Web or any new admission.
# Use the existing native mounted route and actual original Button only.
func _private_duel_worker_admitted(v)->bool:
	if not OS.has_feature("web") or OS.get_cmdline_user_args()!=PackedStringArray(["--vc-four-startup-memory-probe"]) or not Duel.active_view(v) or not v.is_inside_tree() or v.get_tree().current_scene!=v:return false
	var router:Node=v.get_node_or_null("/root/R121NativeMatchRouter")
	return is_instance_valid(router) and router.get_script()!=null and router.get_script().resource_path=="res://frontier_r121_native_match_router.gd" and not router.pending and router.current_count==2

func active(v)->bool:
	return Duel.active_view(v) and super.active(v)
func mount(v)->bool:
	if not Duel.active_view(v) or v.grand_controls==null:return false
	# Release the old reversible fold before reusing its real live status
	# labels. R70 moves the real status column; GrandControls then uses
	# its existing no-fold action-grid path, not a duplicate city button.
	v.grand_controls._restore_unified_header()
	if not super.mount(v):return false
	if OS.has_feature("web"):
		worker_button.button_down.connect(_duel_worker_button_down)
		worker_button.button_up.connect(_duel_worker_button_up)
	if OS.has_feature("web") and not _private_duel_worker_admitted(v):
		worker_button.hide()
		worker_button.disabled=true
	reflow(v)
	return true
# R70 supplies the exact existing local-only selection callback and
# current visible owned worker query. In the duel, do not depend on the
# nonexistent 4P external renderer/bridge. Only the exact private duel
# can use this existing selection-only native callback on Web.
# The military shortcut remains local-only, unchanged.
func _army_shortcut_admitted(v)->bool:
	return not OS.has_feature("web") and Duel.active_view(v)

func _worker_scope()->bool:
	var mounted:bool=is_instance_valid(worker_button) and is_instance_valid(view) and active(view) and worker_button.is_visible_in_tree()
	var private_web:bool=mounted and _private_duel_worker_admitted(view)
	worker_scope_diagnostic={"mounted_visible_button":mounted,"native_local":not OS.has_feature("web"),"actual_exact_private_duel_web":private_web}
	if not mounted or (OS.has_feature("web") and not private_web):return false
	var v=view
	var g:Dictionary={"exact_active_native_duel_model":Duel.active_view(v),"actual_native_3d":not v.get_viewport().disable_3d,"actual_native_route":v.exact_open_pad_fallback_active(),"orientation_current":not v.orientation_suspended,"transition_clear":not v.transition_pending,"unpaused":not v.match_paused,"no_debrief":v.debrief==null,"no_match_menu":not v.match_menu_open(),"no_expanded_map":not v.expanded_map_open(),"match_active":v.sim.winner<0,"no_rally":not v.rally_mode,"no_pending":v.pending.is_empty(),"no_construction_retreat":v.construction_retreat_actor<0,"no_world_gesture":v.touch.positions.is_empty(),"no_realm_lobby":not is_instance_valid(v.realm_lobby.layer),"native_input_live":v.get_tree().current_scene==v and v.is_processing() and v.is_processing_unhandled_input() and not v.get_viewport().gui_disable_input}
	worker_scope_diagnostic.merge(g,true)
	var ok:bool=g.values().all(func(x):return bool(x))
	worker_scope_diagnostic["eligible_scope"]=ok
	return ok

func _worker_world_exclusions()->Array:
	# The actual duel owns the native canvas and its current clipped
	# STOP/Button hierarchy. Never instantiate or pretend a 4P bridge.
	if OS.has_feature("web"):
		return view._web72_exclusions() if is_instance_valid(view) and _private_duel_worker_admitted(view) else []
	return super._worker_world_exclusions()

func _duel_worker_button_down():
	if not is_instance_valid(view) or not _private_duel_worker_admitted(view):return
	duel_worker_press_token+=1
	duel_worker_press_model=view.sim.get_instance_id()
	duel_worker_press_active=true
	duel_worker_press_pending=false
	duel_worker_press_blocked=view.r_touch_raw_ids.size()>1 or not view.touch.positions.is_empty()

func _duel_worker_button_up():
	duel_worker_press_active=false

# Called only after the existing real R62 raw lifecycle observes an
# actual touch. Never consumes, redirects, synthesizes or initiates input.
func observe_private_duel_worker_raw(event:InputEventScreenTouch):
	if (not duel_worker_press_active and not duel_worker_press_pending) or not is_instance_valid(view) or not _private_duel_worker_admitted(view):return
	if view.r_touch_raw_ids.size()>1 or event.canceled:duel_worker_press_blocked=true

func _select_current_worker():
	if not OS.has_feature("web"):
		super._select_current_worker()
		return
	# Godot's emulated mouse pressed signal may precede the actual raw UP.
	# It remains the single authority. Do not select during button_down,
	# raw events or button_up; schedule at most one deferred completion.
	if not is_instance_valid(view) or not _private_duel_worker_admitted(view) or not duel_worker_press_active or duel_worker_press_pending or duel_worker_press_blocked or duel_worker_press_model!=view.sim.get_instance_id() or view.r_touch_raw_ids.size()>1:return
	duel_worker_press_pending=true
	_finish_duel_worker_pressed.call_deferred(duel_worker_press_token,duel_worker_press_model,worker_button.get_instance_id())

func _finish_duel_worker_pressed(token:int,model:int,button_id:int):
	if token!=duel_worker_press_token or not duel_worker_press_pending:return
	duel_worker_press_pending=false
	if duel_worker_press_active or duel_worker_press_blocked or not is_instance_valid(view) or not _private_duel_worker_admitted(view) or view.sim.get_instance_id()!=model or not is_instance_valid(worker_button) or worker_button.get_instance_id()!=button_id or not worker_button.is_visible_in_tree() or worker_button.disabled or not view.r_touch_raw_ids.is_empty() or not view.touch.positions.is_empty():return
	# Original callback rechecks today's actual current visible workers
	# and makes only its original selection-only presentation update.
	super._select_current_worker()

func _current_workers()->Array:
	var rows:Array=super._current_workers()
	if not is_instance_valid(view):return []
	# Require the same current native direct actor and clear world point
	# used by ordinary actual worker selection, never hidden/offscreen IDs.
	return rows.filter(func(r):return view.preview_worker_tap_direct_id(r.screen)==r.id and view.preview_worker_tap_clear_ground(r.screen))

func _r126_actual_command_held(v)->bool:
	# No four-player r123_command_trace access in this duel. Keep native
	# actual GUI pressed buttons and any real ongoing world touch stationary.
	if not v.touch.positions.is_empty() or (is_instance_valid(worker_button) and worker_button.visible and worker_button.is_pressed()) or (is_instance_valid(army_button) and army_button.visible and army_button.is_pressed()):return true
	for group in [v.compact_action_grid,v.compact_grid_target_row,v.compact_grid_tabs]:
		if not is_instance_valid(group):continue
		for child:Node in group.get_children():
			if child is Button and child.is_visible_in_tree() and not child.toggle_mode and child.is_pressed():return true
	return false

func _portrait_role(v,b:Button)->String:
	# Exact actual existing paid buttons, no guess from caption or position.
	if v.ordinary_build_buttons.size()>=2:
		if b==v.ordinary_build_buttons[0]:return "barracks"
		if b==v.ordinary_build_buttons[1]:return "stable"
	if b==v.storehouse_button:return "storehouse"
	return ""
func _studio_role(role:String)->Texture2D:
	if role.is_empty():return null
	if studio.has(role):return studio[role]
	var path:String="res://ui/portraits/r104/%s.png"%role
	var tex:Texture2D=load(path) if ResourceLoader.exists(path) else null
	if tex==null or tex.resource_path!=path or tex.get_size()!=Vector2(512.,512.):return null
	studio[role]=tex
	return tex
func _tile(v,b:Button,side:float,is_tab:bool)->void:
	var art:=b.get_node_or_null("ArtPortrait") as TextureRect
	var price:=b.get_node_or_null("CommandPrice") as HBoxContainer
	# Preserve the actual fallback icon and paid price nodes. Use the same
	# genuine 512 source rendered barracks/stable/storehouse role art (not a
	# claim of exact duel material appearance or enlarged legacy pixels).
	var role:String=_portrait_role(v,b)
	if art!=null and art.visible and not role.is_empty():
		var tex:=_studio_role(role)
		if tex!=null and art.texture!=tex:art.texture=tex
	var pictured:bool=art!=null and art.visible and art.texture!=null
	var priced:bool=price!=null and price.visible
	var key:Array=[side,is_tab,pictured,priced,b.text,deck_style(b),art.texture.get_instance_id() if pictured else 0]
	if b.get_meta("r239_tile_key",[])==key:return
	var scale:float=maxf(cached_css_scale,.001)
	var label_px:int=maxi(15,ceili(14./scale))
	var picture_px:float=ceilf(maxf(34.,30./scale))
	var price_px:float=ceilf(maxf(18.,16./scale))
	var horizontal:float=ceilf(maxf(92.,74./scale))
	var label_h:float=ceilf(float(label_px)*1.35*maxi(1,b.text.split("\n").size()))
	var vertical:float=side if is_tab else maxf(side,label_h+7.+(picture_px+3. if pictured else 0.)+(price_px+2. if priced else 0.))
	b.custom_minimum_size=Vector2(side if is_tab else horizontal,vertical)
	b.add_theme_font_size_override("font_size",label_px)
	b.text_overrun_behavior=TextServer.OVERRUN_NO_TRIMMING
	# Preserve hit area and real dynamic caption. Inherited Button minimum
	# grows if a long disabled/placement/cost caption requires it.
	if pictured:
		art.set_anchors_preset(Control.PRESET_CENTER_TOP)
		art.offset_left=-picture_px*.5;art.offset_right=picture_px*.5
		art.offset_top=2.;art.offset_bottom=picture_px+2.
		art.mouse_filter=Control.MOUSE_FILTER_IGNORE
	if priced:
		price.offset_top=-price_px-2.;price.offset_bottom=-2.
		for n:Node in price.find_children("*","Label",true,false):
			(n as Label).add_theme_font_size_override("font_size",maxi(14,ceili(12./scale)))
		for n:Node in price.find_children("*","TextureRect",true,false):
			(n as TextureRect).custom_minimum_size=Vector2(maxf(13.,11./scale),maxf(13.,11./scale))
	if priced:
		var price_min:Vector2=price.get_minimum_size()
		b.custom_minimum_size.x=maxf(b.custom_minimum_size.x,ceilf(price_min.x+4.))
	for state:String in ["normal","hover","pressed","disabled"]:
		var active:bool=state=="pressed" or state=="normal" and is_tab and b.button_pressed
		var fill:Color=Color("#4b6048") if active else (Color("#405147") if state=="hover" else (Color("#1b2822") if state=="disabled" else Color("#2b3931")))
		var st:=r126_field_skin.plate(fill,Color("#b8a17a") if active else Color("#676e56"),Vector4(4.,picture_px+4. if pictured else 3.,4.,price_px+3. if priced else 3.),false)
		b.add_theme_stylebox_override(state,st)
	# Style key includes live native tab state, not a separate command state.
	b.set_meta("r239_tile_key",[side,is_tab,pictured,priced,b.text,deck_style(b),art.texture.get_instance_id() if pictured else 0])
func deck_style(b:Button)->Array:
	var old:StyleBox=b.get_theme_stylebox("normal")
	return [old.get_instance_id(),b.button_pressed,b.disabled]

func reflow(v):
	if busy:return
	parallel_production.hide_if_inactive(v)
	if not active(v):return
	# Do not move a held actual button. Native safe-area invalidation may
	# still reflow after an actual resize, as inherited R70.
	if not safe_dirty and (_r126_actual_command_held(v) or (is_instance_valid(parallel_production.button) and parallel_production.button.is_pressed())):return
	# Route can finish mounting after the HUD: admit the actual existing
	# control only after router settlement, then run ordinary safe reflow.
	if OS.has_feature("web") and is_instance_valid(worker_button):
		var admitted:bool=_private_duel_worker_admitted(v)
		if worker_button.visible!=admitted:
			worker_button.visible=admitted
			worker_button.disabled=true
			safe_dirty=true
	var area:Rect2=_safe(v)
	if not area.has_area():return
	var side:float=ceilf(maxf(48.,44./maxf(cached_css_scale,.001)))
	for group in [v.compact_grid_tabs,v.compact_action_grid,v.compact_grid_target_row]:
		if not is_instance_valid(group):continue
		for node:Node in group.get_children():
			if node is Button and node.visible and node!=v.compact_grid_close:
				_tile(v,node,side,group==v.compact_grid_tabs)
	# Selection labels are existing live state; leave HP and cargo text
	# untouched. Lower visual height only, not the native button hit boxes.
	if is_instance_valid(v.compact_grid_heading):v.compact_grid_heading.add_theme_font_size_override("font_size",18)
	if is_instance_valid(v.compact_grid_target_label):v.compact_grid_target_label.add_theme_font_size_override("font_size",18)
	# Actual compact native money labels are not separate numbers. V7 can
	# change their size on game refresh; restore smaller readable instrument
	# type whenever this real layout runs.
	for label:Label in v.resource_values:
		label.add_theme_font_size_override("font_size",24 if label.text.length()<=4 else 20)
	super.reflow(v)
	parallel_production.refresh(v)
	var committed_safe:Rect2=root.get_meta("r70_hud_safe_rect",Rect2())
	settled={"schema":PROFILE,"actual_4p_layout_reused":true,"actual_duel_route":Duel.active_view(v),"actual_safe_rect":[committed_safe.position.x,committed_safe.position.y,committed_safe.size.x,committed_safe.size.y],"actual_geometry_hold":root.get_meta("r70_hud_geometry_hold",true),"actual_css_measured":cached_css_measured,"actual_scale":cached_css_scale,"actual_touch_min":touch_min,"actual_unsupported_worker_control_hidden":not worker_button.visible,"actual_worker_control_supported_native":not OS.has_feature("web") and worker_button.visible,"actual_private_duel_worker_control_supported":_private_duel_worker_admitted(v) and worker_button.visible,"actual_studio_roles":studio.keys(),"actual_raster_verified":false}

func receipt(v)->Dictionary:
	if not active(v):return {"schema":PROFILE,"actual_mounted":false}
	var result:=settled.duplicate(true)
	var rows:Array=[]
	var safe:Rect2=root.get_meta("r70_hud_safe_rect",Rect2())
	for group in [v.compact_grid_tabs,v.compact_action_grid,v.compact_grid_target_row]:
		if not is_instance_valid(group):continue
		for n:Node in group.get_children():
			if not n is Button or not n.is_visible_in_tree():continue
			var b:=n as Button
			var rect:=b.get_global_rect()
			var art:=b.get_node_or_null("ArtPortrait") as TextureRect
			rows.append({"name":str(b.name),"text":b.text,"actual_rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"actual_safe":safe.encloses(rect),"actual_physical_css_44":safe.encloses(rect) and cached_css_measured and minf(rect.size.x,rect.size.y)*cached_css_scale>=44.,"actual_callback_count":b.pressed.get_connections().size(),"actual_disabled":b.disabled,"actual_original_price_node":b.has_node("CommandPrice"),"actual_art":art.texture.resource_path if art!=null and art.texture!=null else ""})
	result["actual_mounted"]=true
	result["actual_controls"]=rows
	result["native_parallel_paid_production"]=parallel_production.receipt(v)
	return result
