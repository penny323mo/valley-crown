extends "res://frontier_r70_native_battle_hud_layout.gd"
## Port the existing proven 4P native instrument rail and actual bottom
## tactical atlas to exact six R218, with independently scoped actual
## touch/worker/command geometry. No synthetic pointer or order.
const ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const SixSkin=preload("res://frontier_r301_six_field_skin.gd")
var r301_original_action_signals:Dictionary={}
var r301_original_economy_mode:=false
var r301_layout_ready:=false

func _init():
	r126_field_skin=SixSkin.new()

func active(v)->bool:
	return ParallelScope.active_view(v) and v.sim.r218_identity() and super.active(v)

func mount(v)->bool:
	if not ParallelScope.active_view(v) or not v.sim.r218_identity() or v.grand_controls==null or not v.grand_controls.compact_grid_mode:return false
	# Old two-line GrandContextToggle is solely presentation. Its actual
	# city commands already belong to the real compact native grid.
	# Restore the old unified label container before the R70 reparenting:
	# otherwise the old fold's next refresh can reset the new header.
	var gc=v.grand_controls
	r301_original_economy_mode=gc.preview_fold_enabled
	gc._restore_unified_header()
	gc.preview_fold_enabled=false
	gc.refresh()
	if not super.mount(v):
		gc.preview_fold_enabled=r301_original_economy_mode
		gc.refresh()
		return false
	r301_layout_ready=true
	reflow(v)
	return true

func _worker_scope()->bool:
	var mounted:bool=is_instance_valid(worker_button) and is_instance_valid(view) and active(view) and worker_button.is_visible_in_tree()
	worker_scope_diagnostic={"mounted_visible_button":mounted}
	if not mounted:return false
	var v=view
	var route:bool=v._r289_current_aim_ready() if OS.has_feature("web") else v.exact_open_pad_fallback_active()
	var g:Dictionary={"exact_active_native_six_model":ParallelScope.active_view(v) and v.sim.r218_identity(),"actual_native_3d":not v.get_viewport().disable_3d,"actual_native_route":route,"orientation_current":not v.orientation_suspended,"transition_clear":not v.transition_pending,"unpaused":not v.match_paused,"no_debrief":v.debrief==null,"no_match_menu":not v.match_menu_open(),"no_expanded_map":not v.expanded_map_open(),"match_active":v.sim.winner<0,"no_rally":not v.rally_mode,"no_pending":v.pending.is_empty(),"no_construction_retreat":v.construction_retreat_actor<0,"no_world_gesture":v.touch.positions.is_empty(),"no_realm_lobby":not is_instance_valid(v.realm_lobby.layer),"native_input_live":v.is_processing() and v.is_processing_unhandled_input() and not v.get_viewport().gui_disable_input}
	worker_scope_diagnostic.merge(g,true)
	var ok:bool=g.values().all(func(x):return bool(x))
	worker_scope_diagnostic["eligible_scope"]=ok
	return ok

func _worker_world_exclusions()->Array:
	# Exact native visible STOP/Button and ancestor clip contract; six
	# never has the four-player external bridge/lease fields.
	var out:Array=[]
	var vp:Rect2=view.get_viewport().get_visible_rect()
	for node:Node in view.find_children("*","Control",true,false):
		var c:=node as Control
		if c==null or not c.is_visible_in_tree() or (c.mouse_filter!=Control.MOUSE_FILTER_STOP and not c is Button):continue
		var r:Rect2=c.get_global_rect().intersection(vp)
		var p:Node=c.get_parent()
		while is_instance_valid(p):
			if p is Control and p.clip_contents:r=r.intersection(p.get_global_rect())
			p=p.get_parent()
		if r.has_area():out.append([r.position.x,r.position.y,r.size.x,r.size.y])
	return out

func _current_workers()->Array:
	var rows:Array=super._current_workers()
	if not is_instance_valid(view):return []
	return rows.filter(func(r):return view.preview_worker_tap_direct_id(r.screen)==r.id and view.preview_worker_tap_clear_ground(r.screen))

func _r126_actual_command_held(v)->bool:
	if not v.touch.positions.is_empty():return true
	# Same actual native buttons and press states, no four-player pointer
	# instrumentation field. A held actual click freezes layout until up.
	for b:Button in _r301_buttons(v):
		if b.is_visible_in_tree() and b.is_pressed():return true
	return false

func _r301_buttons(v)->Array[Button]:
	var out:Array[Button]=[]
	for b in [home,menu,pause,expand,worker_button,v.compact_grid_reopen,v.compact_grid_close,v.compact_grid_target_button]:
		if is_instance_valid(b) and b is Button and b not in out:out.append(b)
	for group in [v.compact_action_grid,v.compact_grid_target_row,v.compact_grid_tabs]:
		if not is_instance_valid(group):continue
		for b in group.find_children("*","Button",true,false):
			if b not in out:out.append(b)
	return out

# R338 compact battlefield command rail. Actual native Button instances,
# current action identity, disabled/pressed style, genuine icon or portrait
# and original fee labels stay intact. No action renamed or invented.
# Use a side portrait and a short text/fee stack instead of portrait +
# text + fee stacked vertically as oversized mobile webpage cards.
func _r301_style_action(b:Button,target:float):
	var portrait:=b.get_node_or_null("ArtPortrait") as TextureRect
	var price:=b.get_node_or_null("CommandPrice") as HBoxContainer
	var pictured:bool=portrait!=null and portrait.visible and portrait.texture!=null
	var priced:bool=price!=null and price.visible
	var scale:float=maxf(.01,cached_css_scale)
	var font_size:int=ceili(maxf(15.,12./scale))
	var fee_font:int=ceili(maxf(13.,11./scale))
	var art:float=ceilf(maxf(28.,23./scale)) if pictured else 0.
	var icon_side:float=ceilf(maxf(22.,18./scale)) if not pictured and b.icon!=null else 0.
	var left:float=art+8. if pictured else 5.
	var fee_h:float=0.
	var fee_w:float=0.
	if priced:
		# The original CommandPrice label/symbol nodes remain the same,
		# including all three real resource amounts and enabled styles.
		for node:Node in price.find_children("*","Label",true,false):
			var label:=node as Label
			if label!=null and label.get_theme_font_size("font_size")!=fee_font:label.add_theme_font_size_override("font_size",fee_font)
		for node:Node in price.find_children("*","TextureRect",true,false):
			var icon:=node as TextureRect
			if icon==null:continue
			var symbol_size:=Vector2(ceilf(maxf(14.,12./scale)),ceilf(maxf(16.,12./scale)))
			if icon.custom_minimum_size!=symbol_size:icon.custom_minimum_size=symbol_size
		var fee_min:Vector2=price.get_combined_minimum_size()
		fee_h=ceilf(fee_min.y+2.)
		fee_w=ceilf(fee_min.x)
	var font:Font=b.get_theme_font("font")
	var sig:String="%s/%s/%s/%s/%s/%s/%s/%s"%[str(target),str(font_size),b.text,str(portrait.texture.get_instance_id() if pictured else -1),str(b.icon.get_instance_id() if icon_side>0. else -1),str(fee_w),str(fee_h),str(b.get_meta("compact_grid_style",""))]
	if b.get_meta("r301_compact_art_signature","")==sig and b.custom_minimum_size==b.get_meta("r301_last_min",Vector2.ZERO):return
	b.set_meta("r301_compact_art_signature",sig)
	b.add_theme_font_size_override("font_size",font_size)
	var line_h:float=font.get_height(font_size) if font!=null else float(font_size+5)
	var text_h:float=maxf(line_h,float(b.text.split("\n").size())*line_h)
	var width:float=0.
	if font!=null:
		for line:String in b.text.split("\n"):width=maxf(width,font.get_string_size(line,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size).x)
	else:width=float(b.text.length()*font_size)
	var body_width:float=maxf(width,fee_w)
	if icon_side>0.:
		b.expand_icon=true
		b.icon_alignment=HORIZONTAL_ALIGNMENT_LEFT
		b.vertical_icon_alignment=VERTICAL_ALIGNMENT_CENTER
		b.add_theme_constant_override("icon_max_width",ceili(icon_side))
		b.add_theme_constant_override("h_separation",3)
		body_width+=icon_side+4.
	var min_height:float=maxf(target,maxf(art+6.,text_h+fee_h+7.))
	var wanted:=Vector2(ceilf(maxf(target,left+body_width+6.)),ceilf(min_height))
	b.custom_minimum_size=wanted
	b.set_meta("r301_last_min",wanted)
	b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	b.alignment=HORIZONTAL_ALIGNMENT_CENTER
	if pictured:
		portrait.set_anchors_preset(Control.PRESET_CENTER_LEFT)
		portrait.offset_left=3.;portrait.offset_right=3.+art
		portrait.offset_top=-art*.5;portrait.offset_bottom=art*.5
		portrait.mouse_filter=Control.MOUSE_FILTER_IGNORE
	for state:String in ["normal","hover","pressed","disabled"]:
		var prior:StyleBox=b.get_theme_stylebox(state)
		if prior==null:continue
		var st:StyleBox=prior.duplicate()
		# Preserve actual paid/disabled/pressed coloration and art. Only
		# compact physical margins and flat rectangular segment shape.
		st.content_margin_left=left;st.content_margin_right=4.
		st.content_margin_top=3.;st.content_margin_bottom=fee_h+2. if priced else 3.
		if st is StyleBoxFlat:st.set_corner_radius_all(1)
		b.add_theme_stylebox_override(state,st)
	if priced:
		price.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
		price.offset_left=left+(icon_side+4. if icon_side>0. else 0.)
		price.offset_right=-4.;price.offset_top=-fee_h-1.;price.offset_bottom=-1.
		price.mouse_filter=Control.MOUSE_FILTER_IGNORE

func _r338_tab(b:Button,target:float):
	var font_size:int=ceili(maxf(16.,12./maxf(.01,cached_css_scale)))
	var font:Font=b.get_theme_font("font")
	var w:float=font.get_string_size(b.text,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size).x if font!=null else float(font_size*b.text.length())
	var h:float=font.get_height(font_size) if font!=null else float(font_size+4)
	var wanted:=Vector2(ceilf(maxf(target,w+10.)),ceilf(maxf(target,h+8.)))
	if b.custom_minimum_size==wanted and b.get_meta("r338_tab_font",-1)==font_size:return
	b.custom_minimum_size=wanted;b.set_meta("r338_tab_font",font_size)
	b.add_theme_font_size_override("font_size",font_size)
	for state:String in ["normal","hover","pressed","disabled"]:
		var prior:StyleBox=b.get_theme_stylebox(state)
		if prior==null:continue
		var st:StyleBox=prior.duplicate();st.content_margin_left=4.;st.content_margin_right=4.;st.content_margin_top=3.;st.content_margin_bottom=3.
		if st is StyleBoxFlat:st.set_corner_radius_all(1)
		b.add_theme_stylebox_override(state,st)

func _r301_prepare_touch(v,target:float):
	# Retain the exact native retract/reopen/cancel flow; no custom UI
	# overlay, action replication, hidden disabled button or new animation.
	var grid:GridContainer=v.compact_action_grid
	if grid.get_theme_constant("h_separation")!=3:grid.add_theme_constant_override("h_separation",3)
	if grid.get_theme_constant("v_separation")!=3:grid.add_theme_constant_override("v_separation",3)
	if v.r102_command_row.get_theme_constant("separation")!=3:v.r102_command_row.add_theme_constant_override("separation",3)
	if not commands.has_meta("r338_dock_skin"):
		commands.add_theme_stylebox_override("panel",_panel(Color("#142219f2"),Color("#b09a68"),Vector4(3.,2.,3.,2.)))
		commands.set_meta("r338_dock_skin",true)
	for node:Node in grid.get_children():
		if node is Button:_r301_style_action(node,target)
	if is_instance_valid(v.compact_grid_target_button):_r301_style_action(v.compact_grid_target_button,target)
	if is_instance_valid(v.compact_grid_tabs):
		if v.compact_grid_tabs.get_theme_constant("separation")!=3:v.compact_grid_tabs.add_theme_constant_override("separation",3)
		for node:Node in v.compact_grid_tabs.get_children():
			if node is Button and node!=v.compact_grid_close:_r338_tab(node,target)
	if is_instance_valid(v.compact_grid_heading):
		var heading_size:int=ceili(maxf(15.,12./maxf(.01,cached_css_scale)))
		if v.compact_grid_heading.get_theme_font_size("font_size")!=heading_size:v.compact_grid_heading.add_theme_font_size_override("font_size",heading_size)
		if v.compact_grid_heading.tooltip_text!=v.compact_grid_heading.text:v.compact_grid_heading.tooltip_text=v.compact_grid_heading.text
	if is_instance_valid(v.compact_grid_target_label):
		var target_size:int=ceili(maxf(16.,12./maxf(.01,cached_css_scale)))
		if v.compact_grid_target_label.get_theme_font_size("font_size")!=target_size:v.compact_grid_target_label.add_theme_font_size_override("font_size",target_size)
	r126_field_skin.resize_compact_dock(v,target,cached_css_scale)
	for b:Button in _r301_buttons(v):
		var id:int=b.get_instance_id()
		if not r301_original_action_signals.has(id):r301_original_action_signals[id]=b.pressed.get_connections().duplicate()

func reflow(v):
	if busy or not active(v):return
	# No layout mutation under active physical pointer/box/pinch/GUI press.
	if _r126_actual_command_held(v) and touch_min>0.:
		root.set_meta("r126_layout_held_for_actual_button",true);return
	var safe:Rect2=_safe(v)
	if not safe.has_area():return
	var target:float=minf(ceilf(maxf(54.,44./cached_css_scale)),floorf(minf(safe.size.x,safe.size.y)))
	_r301_prepare_touch(v,target)
	super.reflow(v)

# R341 additive readback of the existing native pressed-only worker
# shortcut. No re-scan, new signals, input, selection, order, pay or layout.
func _r341_worker_shortcut_observation(v)->Dictionary:
	if not is_instance_valid(worker_button):return {}
	var sig:Array=worker_button.pressed.get_connections()
	var button_id:int=worker_button.get_instance_id()
	var unchanged:bool=r301_original_action_signals.has(button_id) and r301_original_action_signals[button_id]==sig
	var exact:bool=sig.size()==1 and sig[0].get("callable",Callable())==Callable(self,"_select_current_worker")
	var model_id:String=str(v.sim.get_instance_id())
	return {"schema":"vc-r341-six-native-worker-shortcut-observer/1","actual_current_model_instance":model_id,"actual_button_name":String(worker_button.name),"actual_button_instance":str(button_id),"actual_original_pressed_connections_unchanged":unchanged,"actual_exact_existing_callback":exact,"actual_pressed_connections":sig.size(),"actual_last_native_selection":worker_receipt.duplicate(true),"actual_last_selection_current_model":not worker_receipt.is_empty() and worker_receipt.get("model_instance","")==model_id,"actual_observation_only":true}

func receipt(v)->Dictionary:
	if not active(v) or not r301_layout_ready:return {"schema":"vc-r301-six-native-field-hud/1","actual_mounted":false}
	var safe:Rect2=root.get_meta("r70_hud_safe_rect",Rect2())
	var rows:Array=[]
	var geometry_ok:=true;var signals_ok:=true;var visible_art:=0
	for b:Button in _r301_buttons(v):
		if not b.is_visible_in_tree():continue
		var rect:Rect2=b.get_global_rect();var clip:Rect2=rect.intersection(safe)
		var parent:Node=b.get_parent()
		while is_instance_valid(parent):
			if parent is Control and parent.clip_contents:clip=clip.intersection(parent.get_global_rect())
			parent=parent.get_parent()
		var physical:Vector2=clip.size*cached_css_scale
		var target_ok:bool=safe.encloses(rect) and minf(physical.x,physical.y)>=44.-.01
		geometry_ok=geometry_ok and target_ok
		var sig_same:bool=r301_original_action_signals.has(b.get_instance_id()) and r301_original_action_signals[b.get_instance_id()]==b.pressed.get_connections()
		signals_ok=signals_ok and sig_same
		var p:=b.get_node_or_null("ArtPortrait") as TextureRect
		var tex:Texture2D=p.texture if p!=null and p.visible else b.icon
		if tex!=null:visible_art+=1
		rows.append({"name":String(b.name),"text":b.text,"actual_rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"actual_css_hit_size":[physical.x,physical.y] if cached_css_measured else [],"actual_logical_hit_size":[clip.size.x,clip.size.y],"actual_44css_target_verified":cached_css_measured and target_ok,"actual_inside_safe":safe.encloses(rect),"actual_enabled":not b.disabled,"actual_native_pressed_signals_unchanged":sig_same,"actual_icon_source":tex.resource_path if tex!=null else "","actual_icon_size":[tex.get_width(),tex.get_height()] if tex!=null else []})
	var command_rect:Rect2=commands.get_global_rect()
	var viewport_rect:Rect2=v.get_viewport().get_visible_rect()
	var clipped:Rect2=command_rect.intersection(viewport_rect)
	var share:float=clipped.get_area()/viewport_rect.get_area() if viewport_rect.get_area()>0. else 0.
	return {"schema":"vc-r301-six-native-field-hud/1","actual_mounted":true,"r338_real_command_dock_rect":[command_rect.position.x,command_rect.position.y,command_rect.size.x,command_rect.size.y],"r338_actual_visible_viewport_area_share":share,"r338_actual_command_dock_css_size":[clipped.size.x*cached_css_scale,clipped.size.y*cached_css_scale] if cached_css_measured else [],"r338_actual_close_native_icon_only":is_instance_valid(v.compact_grid_close) and v.compact_grid_close.text.is_empty() and v.compact_grid_close.icon!=null,"r338_actual_layout_variant":"side_portrait_measured_native_command_rail","actual_safe_rect":[safe.position.x,safe.position.y,safe.size.x,safe.size.y],"actual_css_measurement":cached_css_measured,"actual_css_scale":cached_css_scale if cached_css_measured else null,"actual_all_visible_44css_targets":cached_css_measured and geometry_ok,"actual_geometry_hold":root.get_meta("r70_hud_geometry_hold",true) or not geometry_ok,"actual_all_native_pressed_signals_unchanged":signals_ok,"actual_visible_icon_buttons":visible_art,"actual_native_buttons":rows,"r341_native_worker_shortcut":_r341_worker_shortcut_observation(v),"r341_native_house_thatch":v.r341_house_thatch_receipt() if v.has_method("r341_house_thatch_receipt") else {},"r345_native_paid_barracks_masonry":v.r345_barracks_masonry_receipt() if v.has_method("r345_barracks_masonry_receipt") else {},"actual_original_command_grid":commands==v.r102_command,"actual_original_minimap":map==v.map_panel,"actual_original_pause":pause==v.pause_ui.open_button,"actual_city_actions_remain_native":v.grand_controls.compact_grid_mode and v.grand_controls.buttons.all(func(b):return b.get_parent()==v.compact_action_grid),"actual_instrument_skin":r126_field_skin_receipt(),"actual_raster_verified":false,"phone_verified":false}
