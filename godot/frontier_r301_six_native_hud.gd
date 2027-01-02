extends "res://frontier_r70_native_battle_hud_layout.gd"
## Port the existing proven 4P native instrument rail and actual bottom
## tactical atlas to exact native six routes (R218 private Web unchanged), with independently scoped actual
## touch/worker/command geometry. No synthetic pointer or order.
const ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const SixSkin=preload("res://frontier_r301_six_field_skin.gd")
var r301_original_action_signals:Dictionary={}
var r301_original_economy_mode:=false
var r301_layout_ready:=false
# R359 exact six BATCH: one explicit, priced player command; original
# native training buttons, right-click/touch and authority are unchanged.
const R359_BATCH_ACTION="r359_six_batch_training"
const R359_BATCH_LIMIT:=3
const R359_BATCH_ART={"spear":"spearman","bow":"archer","horse":"cavalry","armour":"armour"}
var r359_batch_button:Button
var r359_batch_display:Dictionary={}
var r359_batch_last:Dictionary={}
var r359_batch_model:=0
var r467_cancel_button:Button
var r467_cancel_display:Dictionary={}
var r467_cancel_model:=0

# R473 uses the original native army selection and current visible roster.
# Only the new exact private Web button must wait for raw touch release.
var r473_press_token:=0
var r473_press_model:=0
var r473_press_epoch:=-1
var r473_press_active:=false
var r473_press_pending:=false
var r473_press_blocked:=false
var r473_press_geometry:Array=[]

# R477 selected current worker Stop, exact released R402 only.
var r477_worker_stop_button:Button
var r477_press_token:=0
var r477_press_model:=0
var r477_press_epoch:=-1
var r477_press_actor:=-1
var r477_press_active:=false
var r477_press_pending:=false
var r477_press_blocked:=false
var r477_press_geometry:Array=[]

func _r477_offer(v)->Dictionary:
	if not _r473_live(v) or not r301_layout_ready or not active(v) or not v.sim._can_order(v.seat) or not is_instance_valid(v.compact_action_grid) or not v.compact_action_grid.is_visible_in_tree() or not v.compact_grid_retract_enabled() or not v.pending.is_empty() or v.rally_mode or v.construction_retreat_actor>=0 or v.selected_facility>=0 or v.selected_resource>=0 or not v.touch.positions.is_empty() or is_instance_valid(v.realm_lobby.layer):return {}
	var ids:Array=v.picked_units()
	if ids.size()!=1:return {}
	var id:int=ids[0]
	var a:Dictionary=v.sim._actor(v.seat,id,true)
	if a.is_empty() or not v.visible_now(a.pos) or not v.units.has(id) or not is_instance_valid(v.units[id]) or not v.units[id].is_visible_in_tree():return {}
	return v.sim.r477_worker_stop_offer(v.seat,id,v)

func _r477_refresh(v):
	var offer:Dictionary=_r477_offer(v)
	if offer.is_empty():
		if is_instance_valid(r477_worker_stop_button):r477_worker_stop_button.disabled=true;r477_worker_stop_button.hide()
		return
	if not is_instance_valid(r477_worker_stop_button) or r477_worker_stop_button.get_parent()!=v.compact_action_grid:
		if is_instance_valid(r477_worker_stop_button):r477_worker_stop_button.hide();r477_worker_stop_button.queue_free()
		var b:Button=v.order_button("停止村民","r477_worker_stop")
		var links:Array=b.pressed.get_connections()
		if links.size()!=1:b.free();return
		var original:Callable=links[0].callable
		if original.get_object()!=v or original.get_method()!="command" or original.get_bound_arguments()!=["r477_worker_stop"]:b.free();return
		b.pressed.disconnect(original)
		b.name="R477StopSelectedWorker"
		b.icon=v._r348_stop_icon()
		b.expand_icon=true
		b.add_theme_constant_override("icon_max_width",27)
		b.button_down.connect(_r477_down.bind(b.get_instance_id()))
		b.button_up.connect(_r477_up.bind(b.get_instance_id()))
		b.pressed.connect(_r477_pressed.bind(b.get_instance_id()))
		r477_worker_stop_button=b
		v.compact_grid_add(b,v.compact_action_grid)
	var title:String="停止村民" if offer.enabled else ("搬運中" if offer.reason=="delivery" else ("工作中" if offer.reason=="paid_work" else "已待命"))
	if r477_worker_stop_button.text!=title:r477_worker_stop_button.text=title
	r477_worker_stop_button.tooltip_text="只停止未搬貨的採集／移動。已裝貨、建造或維修不會被取消。"
	r477_worker_stop_button.disabled=not offer.enabled
	r477_worker_stop_button.show()

func _r477_geometry()->Array:
	return [r477_worker_stop_button.get_global_rect(),view.get_viewport().get_visible_rect()]

func _r477_safe(instance:int)->bool:
	var b:=r477_worker_stop_button
	if not is_instance_valid(b) or b.get_instance_id()!=instance or b.get_parent()!=view.compact_action_grid or not b.is_visible_in_tree() or b.disabled or not cached_css_measured or not is_instance_valid(root) or root.get_meta("r70_hud_geometry_hold",true):return false
	var safe:Rect2=root.get_meta("r70_hud_safe_rect",Rect2())
	var rect:Rect2=b.get_global_rect()
	var clip:Rect2=rect.intersection(safe)
	var parent:Node=b.get_parent()
	while is_instance_valid(parent):
		if parent is Control and parent.clip_contents:clip=clip.intersection(parent.get_global_rect())
		parent=parent.get_parent()
	if clip!=rect or not safe.encloses(rect) or minf(clip.size.x,clip.size.y)*cached_css_scale<44.-.01:return false
	for other:Button in _r301_buttons(view):
		if other!=b and other.is_visible_in_tree() and rect.intersects(other.get_global_rect()):return false
	var links:Array=b.pressed.get_connections()
	if links.size()!=1:return false
	var cb:Callable=links[0].callable
	return cb.get_object()==self and cb.get_method()=="_r477_pressed" and cb.get_bound_arguments()==[instance]

func _r477_down(instance:int):
	var row:Dictionary=_r477_offer(view)
	if row.is_empty() or not row.enabled or not _r477_safe(instance):return
	r477_press_token+=1
	r477_press_model=view.sim.get_instance_id()
	r477_press_epoch=view.get_node("/root/R121NativeMatchRouter").r122_route_epoch
	r477_press_actor=row.id
	r477_press_active=true
	r477_press_pending=false
	r477_press_blocked=view.r_touch_raw_ids.size()>1 or not view.touch.positions.is_empty()
	r477_press_geometry=_r477_geometry()

func _r477_up(instance:int):
	if is_instance_valid(r477_worker_stop_button) and r477_worker_stop_button.get_instance_id()==instance:r477_press_active=false

func _r477_pressed(instance:int):
	if not r477_press_active or r477_press_pending or r477_press_blocked or not _r473_live(view) or not _r477_safe(instance) or view.sim.get_instance_id()!=r477_press_model or view.r_touch_raw_ids.size()>1 or r477_press_geometry!=_r477_geometry():return
	r477_press_pending=true
	_r477_finish.call_deferred(r477_press_token,instance)

func _r477_finish(token:int,instance:int):
	if token!=r477_press_token or not r477_press_pending:return
	r477_press_pending=false
	if r477_press_active or r477_press_blocked or not _r473_live(view) or view.sim.get_instance_id()!=r477_press_model or view.get_node("/root/R121NativeMatchRouter").r122_route_epoch!=r477_press_epoch or not _r477_safe(instance) or not view.r_touch_raw_ids.is_empty() or not view.touch.positions.is_empty() or r477_press_geometry!=_r477_geometry():return
	var row:Dictionary=_r477_offer(view)
	if row.is_empty() or row.id!=r477_press_actor or not row.enabled:return
	if not view.sim.r477_stop_worker(view.seat,row.id,view):return
	view.status="村民已待命｜可重新下令。"
	view.compact_grid_want_open=true
	view.refresh(0.)

func _init():
	r126_field_skin=SixSkin.new()

# Both exact native six identities use the same real hierarchy. The
# existing private Web route and its R218-specific batch stay unchanged.
static func route_scope(v)->bool:
	return ParallelScope.active_view(v) and (v.sim.r218_identity() or not OS.has_feature("web") or v.r402_web_model_admitted())

func active(v)->bool:
	return route_scope(v) and super.active(v)

func mount(v)->bool:
	if not route_scope(v) or v.grand_controls==null or not v.grand_controls.compact_grid_mode:return false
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

# Mount is allowed during the existing authentic private route rebuild.
# Selection remains disabled until the actual held model is released.
func _r473_web_army_mount(v)->bool:
	return OS.has_feature("web") and is_instance_valid(v) and v.get_script()!=null and v.get_script().resource_path=="res://frontier_r46_parallel_fronts_view.gd" and route_scope(v) and v.r402_web_model_admitted()

func _army_shortcut_admitted(v)->bool:
	return (not OS.has_feature("web") and route_scope(v) and v.sim.open_identity=="v102_parallel_fronts_equal_neutral_model_v1") or _r473_web_army_mount(v)

func _mount_army_shortcut(v):
	super._mount_army_shortcut(v)
	if not _r473_web_army_mount(v) or not is_instance_valid(army_button):return
	army_button.button_down.connect(_r473_army_down)
	army_button.button_up.connect(_r473_army_up)

func _r473_live(v)->bool:
	return _r473_web_army_mount(v) and v.r402_web_route_gate_valid(false) and v._r289_current_aim_ready() and v.get_tree().current_scene==v

func _r473_army_safe()->bool:
	if not is_instance_valid(army_button) or not army_button.is_visible_in_tree() or not cached_css_measured or not is_instance_valid(root) or root.get_meta("r70_hud_geometry_hold",true):return false
	var safe:Rect2=root.get_meta("r70_hud_safe_rect",Rect2())
	var rect:Rect2=army_button.get_global_rect()
	var clip:Rect2=rect.intersection(safe)
	var parent:Node=army_button.get_parent()
	while is_instance_valid(parent):
		if parent is Control and parent.clip_contents:clip=clip.intersection(parent.get_global_rect())
		parent=parent.get_parent()
	if clip!=rect or not safe.encloses(rect) or minf(clip.size.x,clip.size.y)*cached_css_scale<44.-.01:return false
	for obstacle:Control in [header,nav,pause,map,expand,commands,feedback,worker_button]:
		if is_instance_valid(obstacle) and obstacle.is_visible_in_tree() and rect.intersects(obstacle.get_global_rect()):return false
	return true

func _army_scope()->bool:
	if not super._army_scope():return false
	return not OS.has_feature("web") or (_r473_live(view) and _r473_army_safe())

func _r473_geometry()->Array:
	return [army_button.get_global_rect(),view.get_viewport().get_visible_rect()]

func _r473_army_down():
	if not _r473_live(view) or not _army_scope() or army_button.disabled:return
	var router:Node=view.get_node_or_null("/root/R121NativeMatchRouter")
	r473_press_token+=1
	r473_press_model=view.sim.get_instance_id()
	r473_press_epoch=router.r122_route_epoch
	r473_press_active=true
	r473_press_pending=false
	r473_press_blocked=view.r_touch_raw_ids.size()>1 or not view.touch.positions.is_empty()
	r473_press_geometry=_r473_geometry()

func _r473_army_up():
	r473_press_active=false

func r473_observe_raw(event:InputEventScreenTouch):
	if (r477_press_active or r477_press_pending) and (view.r_touch_raw_ids.size()>1 or event.canceled):r477_press_blocked=true
	if (not r473_press_active and not r473_press_pending) or not _r473_live(view):return
	if view.r_touch_raw_ids.size()>1 or event.canceled:r473_press_blocked=true

func _select_current_army():
	if not OS.has_feature("web"):
		super._select_current_army()
		return
	# Only the original mounted pressed callback may queue local selection.
	if not _r473_live(view) or not _army_scope() or army_button.disabled or not r473_press_active or r473_press_pending or r473_press_blocked or r473_press_model!=view.sim.get_instance_id() or view.r_touch_raw_ids.size()>1 or r473_press_geometry!=_r473_geometry():return
	r473_press_pending=true
	_r473_finish_army.call_deferred(r473_press_token,r473_press_model,r473_press_epoch,army_button.get_instance_id())

func _r473_finish_army(token:int,model:int,epoch:int,button_id:int):
	if token!=r473_press_token or not r473_press_pending:return
	r473_press_pending=false
	if r473_press_active or r473_press_blocked or not _r473_live(view) or not _army_scope() or view.sim.get_instance_id()!=model or army_button.get_instance_id()!=button_id or army_button.disabled or not view.r_touch_raw_ids.is_empty() or not view.touch.positions.is_empty() or r473_press_geometry!=_r473_geometry():return
	var router:Node=view.get_node_or_null("/root/R121NativeMatchRouter")
	if router.r122_route_epoch!=epoch:return
	super._select_current_army()

func _worker_scope()->bool:
	var mounted:bool=is_instance_valid(worker_button) and is_instance_valid(view) and active(view) and worker_button.is_visible_in_tree()
	worker_scope_diagnostic={"mounted_visible_button":mounted}
	if not mounted:return false
	var v=view
	var route:bool=v._r289_current_aim_ready() if OS.has_feature("web") else v.exact_open_pad_fallback_active()
	var g:Dictionary={"exact_active_native_six_model":route_scope(v),"actual_native_3d":not v.get_viewport().disable_3d,"actual_native_route":route,"orientation_current":not v.orientation_suspended,"transition_clear":not v.transition_pending,"unpaused":not v.match_paused,"no_debrief":v.debrief==null,"no_match_menu":not v.match_menu_open(),"no_expanded_map":not v.expanded_map_open(),"match_active":v.sim.winner<0,"no_rally":not v.rally_mode,"no_pending":v.pending.is_empty(),"no_construction_retreat":v.construction_retreat_actor<0,"no_world_gesture":v.touch.positions.is_empty(),"no_realm_lobby":not is_instance_valid(v.realm_lobby.layer),"native_input_live":v.is_processing() and v.is_processing_unhandled_input() and not v.get_viewport().gui_disable_input}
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
	if r477_press_active or r477_press_pending:return true
	if _r473_web_army_mount(v) and is_instance_valid(army_button) and (r473_press_active or r473_press_pending):return true
	for b:Button in control_group_recalls:
		if is_instance_valid(b) and b.visible and b.is_pressed():return true
	if not v.touch.positions.is_empty() or (is_instance_valid(global_idle_button) and global_idle_button.visible and global_idle_button.is_pressed()) or (is_instance_valid(army_button) and army_button.visible and army_button.is_pressed()):return true
	# Same actual native buttons and press states, no four-player pointer
	# instrumentation field. A held actual click freezes layout until up.
	for b:Button in _r301_buttons(v):
		if b.is_visible_in_tree() and b.is_pressed():return true
	return false

func _r301_buttons(v)->Array[Button]:
	var out:Array[Button]=[]
	if _r473_web_army_mount(v) and is_instance_valid(army_button):out.append(army_button)
	for b in [home,menu,pause,expand,worker_button,global_idle_button,v.compact_grid_reopen,v.compact_grid_close,v.compact_grid_target_button]:
		if is_instance_valid(b) and b is Button and b not in out:out.append(b)
	for b:Button in control_group_recalls:
		if is_instance_valid(b) and b not in out:out.append(b)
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
# Exact released R402 private six route, no native/legacy Web admission.
func _r450_r402_dossier_scope(v)->bool:
	if not OS.has_feature("web") or not is_instance_valid(v) or not active(v) or not cached_css_measured or not v.r402_web_route_gate_valid(false):return false
	return v.sim.open_identity=="v102_parallel_fronts_equal_neutral_model_v1" and v.get_tree().current_scene==v and not v.staff_overview

# Consolidate selection/context and its actual command deck into one
# right-hand dossier. Keep the real minimap on the left and the existing
# controller/feedback nodes untouched. Only adopt the side-by-side plan
# when both existing minima fit; compact portrait and stacked fallback
# keep exactly the original safe planner for narrow/short displays.
func _footer_plan(safe:Rect2,side:bool,map_size:Vector2,expand_size:Vector2,fs:Vector2,ds:Vector2)->Dictionary:
	var old:Dictionary=super._footer_plan(safe,side,map_size,expand_size,fs,ds)
	if not _r450_r402_dossier_scope(view) or not side or safe.size.x<safe.size.y*1.35 or not old.width_ok:return old
	var deck:Rect2=old.deck
	var atlas:Rect2=old.map
	var open_map:Rect2=old.expand
	var gap:float=ceilf(2./cached_css_scale)
	var proposed:=Rect2(Vector2(deck.position.x-gap-fs.x,safe.end.y-fs.y),fs)
	var atlas_right:float=maxf(atlas.end.x,open_map.end.x)
	if proposed.position.x<atlas_right+GAP or not safe.encloses(proposed) or proposed.intersects(deck) or proposed.intersects(atlas) or proposed.intersects(open_map):return old
	old.feedback=proposed
	old.clear_y=minf(minf(atlas.position.y,open_map.position.y),minf(proposed.position.y,deck.position.y))
	return old

func _r301_style_action(b:Button,target:float):
	var portrait:=b.get_node_or_null("ArtPortrait") as TextureRect
	var price:=b.get_node_or_null("CommandPrice") as HBoxContainer
	var pictured:bool=portrait!=null and portrait.visible and portrait.texture!=null
	var priced:bool=price!=null and price.visible
	var scale:float=maxf(.01,cached_css_scale)
	var font_size:int=ceili(maxf(15.,12./scale))
	var fee_font:int=ceili(maxf(13.,11./scale))
	# Keep the actual distinct role art legible at normal mobile scales;
	# source textures, names, fee rows and native callbacks stay unchanged.
	# Native R102 only; private R218/Web keeps the previously admitted rail.
	var native_product:bool=(not OS.has_feature("web") and is_instance_valid(view) and view.sim.open_identity=="v102_parallel_fronts_equal_neutral_model_v1") or _r450_r402_dossier_scope(view)
	var art:float=ceilf(maxf(42.,32./scale) if native_product else maxf(28.,23./scale)) if pictured else 0.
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
	var sig:String="%s/%s/%s/%s/%s/%s/%s/%s/%s"%[str(target),str(font_size),str(art),b.text,str(portrait.texture.get_instance_id() if pictured else -1),str(b.icon.get_instance_id() if icon_side>0. else -1),str(fee_w),str(fee_h),str(b.get_meta("compact_grid_style",""))]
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
	if _r450_r402_dossier_scope(v) and is_instance_valid(v.realm_card_icon) and is_instance_valid(v.realm_card_value):
		# Original portrait texture/health value; resize only the same UI
		# controls so the native selection reads at mobile CSS size.
		var portrait_size:=Vector2(ceilf(34./cached_css_scale),ceilf(32./cached_css_scale))
		if v.realm_card_icon.custom_minimum_size!=portrait_size:v.realm_card_icon.custom_minimum_size=portrait_size
		var hp_font:int=ceili(maxf(13.,12./cached_css_scale))
		if v.realm_card_value.get_theme_font_size("font_size")!=hp_font:v.realm_card_value.add_theme_font_size_override("font_size",hp_font)
		if is_instance_valid(v.realm_card_health):
			var hp_size:=Vector2(portrait_size.x,ceilf(15./cached_css_scale))
			if v.realm_card_health.custom_minimum_size!=hp_size:v.realm_card_health.custom_minimum_size=hp_size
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
	_r359_refresh_batch(v)
	_r467_cancel_refresh(v)
	_r477_refresh(v)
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

func _r450_dossier_receipt(v,safe:Rect2)->Dictionary:
	if not _r450_r402_dossier_scope(v):return {}
	var deck:Rect2=commands.get_global_rect()
	var info:Rect2=feedback.get_global_rect()
	var atlas:Rect2=map.get_global_rect()
	var full_map:Rect2=expand.get_global_rect()
	var portrait:TextureRect=v.realm_card_icon
	var health:ProgressBar=v.realm_card_health
	var selected:bool=is_instance_valid(v.realm_card) and v.realm_card.is_visible_in_tree()
	var actual_gap:float=(deck.position.x-info.end.x)*cached_css_scale
	var adjacent:bool=absf(deck.end.y-info.end.y)*cached_css_scale<1. and actual_gap>=0. and actual_gap<4.
	return {"schema":"vc-r450-private-r402-native-selection-dossier/1","actual_current_model":str(v.sim.get_instance_id()),"actual_selected":selected,"actual_feedback_command_adjacent":adjacent,"actual_feedback_command_gap_css":actual_gap if adjacent else null,"actual_feedback_rect":[info.position.x,info.position.y,info.size.x,info.size.y],"actual_command_rect":[deck.position.x,deck.position.y,deck.size.x,deck.size.y],"actual_nonoverlap_safe":safe.encloses(info) and safe.encloses(deck) and not info.intersects(deck) and not info.intersects(atlas) and not info.intersects(full_map) and not deck.intersects(atlas) and not deck.intersects(full_map),"actual_original_feedback":feedback==v.r102_feedback,"actual_original_command":commands==v.r102_command,"actual_selected_portrait_css":[portrait.size.x*cached_css_scale,portrait.size.y*cached_css_scale] if selected and is_instance_valid(portrait) and portrait.is_visible_in_tree() else [],"actual_selected_portrait_source":portrait.texture.resource_path if selected and is_instance_valid(portrait) and portrait.is_visible_in_tree() and portrait.texture!=null else "","actual_health_value":v.realm_card_value.text if selected and is_instance_valid(health) and health.is_visible_in_tree() else "","actual_raster_verified":false,"phone_verified":false}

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
	return {"schema":"vc-r301-six-native-field-hud/1","actual_mounted":true,"r450_private_selection_dossier":_r450_dossier_receipt(v,safe),"r338_real_command_dock_rect":[command_rect.position.x,command_rect.position.y,command_rect.size.x,command_rect.size.y],"r338_actual_visible_viewport_area_share":share,"r338_actual_command_dock_css_size":[clipped.size.x*cached_css_scale,clipped.size.y*cached_css_scale] if cached_css_measured else [],"r338_actual_close_native_icon_only":is_instance_valid(v.compact_grid_close) and v.compact_grid_close.text.is_empty() and v.compact_grid_close.icon!=null,"r338_actual_layout_variant":"side_portrait_measured_native_command_rail","actual_safe_rect":[safe.position.x,safe.position.y,safe.size.x,safe.size.y],"actual_css_measurement":cached_css_measured,"actual_css_scale":cached_css_scale if cached_css_measured else null,"actual_all_visible_44css_targets":cached_css_measured and geometry_ok,"actual_geometry_hold":root.get_meta("r70_hud_geometry_hold",true) or not geometry_ok,"actual_all_native_pressed_signals_unchanged":signals_ok,"actual_visible_icon_buttons":visible_art,"actual_native_buttons":rows,"r341_native_worker_shortcut":_r341_worker_shortcut_observation(v),"r341_native_house_thatch":v.r341_house_thatch_receipt() if v.has_method("r341_house_thatch_receipt") else {},"r345_native_paid_barracks_masonry":v.r345_barracks_masonry_receipt() if v.has_method("r345_barracks_masonry_receipt") else {},"r359_paid_batch_training":_r359_batch_receipt(v),"actual_original_command_grid":commands==v.r102_command,"actual_original_minimap":map==v.map_panel,"actual_original_pause":pause==v.pause_ui.open_button,"actual_city_actions_remain_native":v.grand_controls.compact_grid_mode and v.grand_controls.buttons.all(func(b):return b.get_parent()==v.compact_action_grid),"actual_instrument_skin":r126_field_skin_receipt(),"actual_raster_verified":false,"phone_verified":false}

func _r359_batch_scope(v)->bool:
	# Preserve the qualified R218 behavior. Admit only the exact default
	# R102 native route as well; no new Web or legacy admission.
	if not route_scope(v):return false
	var r102_native:bool=not OS.has_feature("web") and v.sim.open_identity=="v102_parallel_fronts_equal_neutral_model_v1" and v.get_tree().current_scene==v
	if not v.sim.r218_identity() and not r102_native:return false
	if not r301_layout_ready or not active(v) or not is_instance_valid(root) or not is_instance_valid(v.compact_action_grid) or not v.compact_action_grid.is_visible_in_tree() or not v.compact_grid_retract_enabled():return false
	var native_route:bool=v._r289_current_aim_ready() if OS.has_feature("web") else v.exact_open_pad_fallback_active()
	return native_route and v.deck_category=="train" and not v.get_viewport().disable_3d and not v.get_viewport().gui_disable_input and v.is_processing() and v.is_processing_unhandled_input() and not v.orientation_suspended and not v.match_paused and not v.transition_pending and not v.title_active and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and not v.staff_overview and v.pending.is_empty() and not v.rally_mode and v.construction_retreat_actor<0 and not is_instance_valid(v.realm_lobby.layer) and v.sim.winner<0 and v.sim._can_order(v.seat)

func _r359_batch_hall(v,id:int,kind:String)->bool:
	var g=v.sim
	if id<0 or id>=g.sites.size() or not v.facilities.has(id):return false
	var site:Dictionary=g.sites[id]
	if site.owner!=v.seat or site.kind!=kind or not site.done or site.hp<=0. or not g._live_hall_site(site):return false
	if not v.visible_now(site.pos) or not g._visible(v.seat,site.pos):return false
	var mask:Array=g.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
	if mask.is_empty() or not mask.all(func(c):return v.visible_now(c) and g._visible(v.seat,c)):return false
	var model:Node3D=v.facilities[id].get("model") as Node3D
	return is_instance_valid(model) and model.is_visible_in_tree()

func _r359_batch_offer(v)->Dictionary:
	if not _r359_batch_scope(v):return {}
	var g=v.sim
	var source:int=v.selected_facility
	if source<0 or source>=g.sites.size():return {}
	var site:Dictionary=g.sites[source]
	if site.kind not in ["barracks","stable"] or not _r359_batch_hall(v,source,site.kind) or site.queue.is_empty():return {}
	# The selected hall's actual last already paid queue item identifies
	# the player's chosen role; not an invented preference or hidden hall.
	var role:String=String(site.queue[-1].get("kind",""))
	if not R359_BATCH_ART.has(role):return {}
	if role=="armour" and (not g.armory_enabled() or g.players[v.seat].age<2):return {}
	var spec:Dictionary=g.unit_spec(role)
	if spec.is_empty() or spec.facility!=site.kind:return {}
	var fee:Array=spec.cost
	if fee.size()!=3 or fee.any(func(x):return not x is int or x<0) or fee.all(func(x):return x==0):return {}
	var population:=0
	for id:int in g.players[v.seat].troop_ids:
		if g.people.has(id) and g.people[id].hp>0.:population+=1
	for other:Dictionary in g.sites:
		if other.owner==v.seat:population+=other.queue.size()
	var cap:int=g.troop_cap(v.seat)
	var count:int=mini(R359_BATCH_LIMIT,maxi(0,cap-population))
	var bank:Array=g.bank(v.seat)
	if bank.size()!=3:return {}
	for i:int in 3:
		if fee[i]>0:count=mini(count,floori(float(bank[i])/float(fee[i])))
	if count<2:return {} # ordinary one-unit Button remains available
	var queues:Dictionary={}
	var halls:Array[int]=[]
	for id:int in g.sites.size():
		if _r359_batch_hall(v,id,site.kind) and g.sites[id].queue.size()<4:
			halls.append(id);queues[id]=g.sites[id].queue.size()
	var original_queues:Dictionary=queues.duplicate()
	var plan:Array[int]=[]
	# Fill the shortest currently visible compatible hall queue first.
	# On equal queue length, selected hall first, then stable native ID.
	# One visible hall can fill its own queue; multiple halls can train
	# concurrently. These projected counts carry no authority.
	for step:int in count:
		var best:int=-1
		for id:int in halls:
			if queues[id]>=4:continue
			if best<0 or queues[id]<queues[best] or (queues[id]==queues[best] and (id==source or (best!=source and id<best))):best=id
		if best<0:break
		plan.append(best);queues[best]+=1
	if plan.size()<2:return {}
	var total:Array=[]
	for i:int in 3:total.append(int(fee[i])*plan.size())
	var distinct:Array[int]=[]
	for id:int in plan:
		if id not in distinct:distinct.append(id)
	var key:String=JSON.stringify([g.get_instance_id(),source,site.kind,role,original_queues,plan,fee,total]).sha256_text()
	return {"key":key,"model":g.get_instance_id(),"source":source,"kind":site.kind,"role":role,"plan":plan,"halls":distinct,"cost":fee.duplicate(),"total":total,"prior_queue_counts":original_queues,"population":population,"population_cap":cap}

func _r359_batch_cost_text(cost:Array)->String:
	var words:Array[String]=[]
	for i:int in 3:
		if cost[i]>0:words.append("%d%s"%[cost[i],["糧","木","鐵"][i]])
	return " ".join(words)

func _r359_hide_batch():
	r359_batch_display.clear()
	if is_instance_valid(r359_batch_button):
		r359_batch_button.disabled=true;r359_batch_button.hide()

func _r359_refresh_batch(v):
	if not is_instance_valid(v.sim):_r359_hide_batch();return
	var model:int=v.sim.get_instance_id()
	if model!=r359_batch_model:
		r359_batch_model=model;r359_batch_last.clear();_r359_hide_batch()
	var fresh:Dictionary=_r359_batch_offer(v)
	if fresh.is_empty():_r359_hide_batch();return
	if not is_instance_valid(r359_batch_button) or r359_batch_button.get_parent()!=v.compact_action_grid:
		if is_instance_valid(r359_batch_button):r359_batch_button.hide();r359_batch_button.queue_free()
		var b:Button=v.order_button("加訓",R359_BATCH_ACTION)
		var connections:Array=b.pressed.get_connections()
		if connections.size()!=1:
			b.free();return
		var original:Callable=connections[0].callable
		if original.get_object()!=v or original.get_method()!="command" or original.get_bound_arguments()!=[R359_BATCH_ACTION]:
			b.free();return
		# Only this new Button changes its factory signal. It does NOT
		# route through the native default command fallback or replace any
		# original training action. One pressed signal, once per real tap.
		b.pressed.disconnect(original)
		b.name="R359SixNativePaidBatch"
		b.pressed.connect(_r359_issue_batch.bind(v,b.get_instance_id()))
		if b.pressed.get_connections().size()!=1:
			b.free();return
		r359_batch_button=b
		v.compact_grid_add(b,v.compact_action_grid)
	r359_batch_display=fresh
	var art:Texture2D=v.command_portrait(R359_BATCH_ART[fresh.role])
	if art!=r359_batch_button.icon:r359_batch_button.icon=art
	r359_batch_button.expand_icon=true
	var label:String="加訓%s×%d
%s"%[v.unit_name(fresh.role),fresh.plan.size(),_r359_batch_cost_text(fresh.total)]
	if r359_batch_button.text!=label:r359_batch_button.text=label
	r359_batch_button.tooltip_text="新增 %d 名（%d 座同類軍事建築），依現有隊列長度分配。合計 %s。原先已付費項目保留。"%[fresh.plan.size(),fresh.halls.size(),_r359_batch_cost_text(fresh.total)]
	r359_batch_button.disabled=false;r359_batch_button.show()

func _r359_batch_button_safe(v)->bool:
	if not _r359_batch_scope(v) or not is_instance_valid(r359_batch_button) or r359_batch_button.get_parent()!=v.compact_action_grid or not r359_batch_button.is_visible_in_tree() or r359_batch_button.disabled or not v.touch.positions.is_empty():return false
	var safe:Rect2=root.get_meta("r70_hud_safe_rect",Rect2())
	if not safe.has_area() or root.get_meta("r70_hud_geometry_hold",true):return false
	if OS.has_feature("web") and not cached_css_measured:return false
	var rect:Rect2=r359_batch_button.get_global_rect()
	var clip:Rect2=rect.intersection(safe)
	var parent:Node=r359_batch_button.get_parent()
	while is_instance_valid(parent):
		if parent is Control and parent.clip_contents:clip=clip.intersection(parent.get_global_rect())
		parent=parent.get_parent()
	return safe.encloses(rect) and minf(clip.size.x,clip.size.y)*cached_css_scale>=44.-.01

func _r359_issue_batch(v,instance:int):
	if not _r359_batch_button_safe(v) or r359_batch_button.get_instance_id()!=instance:return
	var connections:Array=r359_batch_button.pressed.get_connections()
	if connections.size()!=1 or connections[0].callable!=Callable(self,"_r359_issue_batch").bind(v,instance):return
	var fresh:Dictionary=_r359_batch_offer(v)
	# Stale role, queue, quantity, cost, visible facilities or route:
	# never silently substitute or charge for a new undisplayed plan.
	if fresh.is_empty() or r359_batch_display.get("key","")!=fresh.key or r359_batch_display.get("model",0)!=fresh.model:
		v.status="批量訓練條件已改變，未付款。";v.refresh(0.);return
	var g=v.sim
	var before:Array=g.bank(v.seat)
	var tick:int=g.ticks
	var accepted:Array[int]=[]
	var rows:Array=[]
	var failed:int=-1
	var audit:=true
	for id:int in fresh.plan:
		if not _r359_batch_hall(v,id,fresh.kind) or g.sites[id].queue.size()>=4:
			failed=id;break
		var prior:Array=g.sites[id].queue.duplicate(true)
		var prior_bank:Array=g.bank(v.seat)
		if not g.train(v.seat,id,fresh.role):
			audit=audit and g.bank(v.seat)==prior_bank and g.sites[id].queue==prior
			failed=id;break
		accepted.append(id)
		var actual:Array=g.sites[id].queue
		var bank:Array=g.bank(v.seat)
		var exact:bool=actual.size()==prior.size()+1 and actual.slice(0,prior.size())==prior and actual[-1].kind==fresh.role
		var delta:Array=[]
		for i:int in 3:
			delta.append(int(prior_bank[i])-int(bank[i]))
			exact=exact and delta[i]==int(fresh.cost[i])
		rows.append({"site":id,"actual_native_role":fresh.role,"actual_queue_before":prior.size(),"actual_queue_after":actual.size(),"actual_native_fee_delta":delta,"actual_exact_paid_append":exact})
		audit=audit and exact
		if not exact:failed=id;break
	var total:Array=[]
	for i:int in 3:
		total.append(int(before[i])-int(g.bank(v.seat)[i]));audit=audit and total[i]==int(fresh.cost[i])*accepted.size()
	audit=audit and g.ticks==tick and v.selected_facility==fresh.source
	r359_batch_last={"model":g.get_instance_id(),"actual_native_tick":tick,"source":fresh.source,"role":fresh.role,"actual_displayed_plan":fresh.plan.duplicate(),"actual_displayed_total":fresh.total.duplicate(),"actual_accepted_sites":accepted,"actual_fee_delta":total,"actual_step_rows":rows,"actual_stopped_on_first_failure":failed>=0,"actual_failed_site":failed,"actual_native_consistency":audit}
	if accepted.is_empty():v.status="批量訓練未新增；請檢查資源同人口。"
	elif accepted.size()==fresh.plan.size() and audit:v.status="已加訓 %s ×%d，合計 %s。"%[v.unit_name(fresh.role),accepted.size(),_r359_batch_cost_text(total)]
	else:v.status="已加訓 %s ×%d；其餘未新增。"%[v.unit_name(fresh.role),accepted.size()]
	# Reflow current paid native queue after one actual button callback.
	v.refresh(0.)

func _r359_batch_receipt(v)->Dictionary:
	var fresh:Dictionary=_r359_batch_offer(v)
	var mounted:bool=not fresh.is_empty() and is_instance_valid(r359_batch_button) and r359_batch_button.is_visible_in_tree() and r359_batch_display.get("key","")==fresh.key
	var offer:Dictionary={}
	if mounted:
		var rect:Rect2=r359_batch_button.get_global_rect()
		offer={"source":fresh.source,"role":fresh.role,"actual_displayed_native_plan":fresh.plan.duplicate(),"actual_compatible_halls":fresh.halls.duplicate(),"actual_displayed_fee":fresh.total.duplicate(),"actual_current_button_press_safe":_r359_batch_button_safe(v),"actual_rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"actual_pressed_signal_count":r359_batch_button.pressed.get_connections().size()}
	return {"schema":"vc-r359-six-native-paid-batch/1","actual_button_mounted":mounted,"offer":offer,"actual_last_native_order":r359_batch_last.duplicate(true) if is_instance_valid(v.sim) and v.sim.get_instance_id()==r359_batch_model else {},"native_train_only":true,"native_batch_limit":R359_BATCH_LIMIT,"existing_queue_and_price_preserved":true,"actual_raster_verified":false,"phone_verified":false}

# R467 separate exact normal R102 queue correction action; old R218 and
# legacy routes retain their original buttons and logic.
func _r467_cancel_offer(v)->Dictionary:
	# The real model and native GUI are verified; keep this new surface
	# out of Web until a genuine private R402 refund touch qualifies.
	if OS.has_feature("web"):return {}
	if not route_scope(v) or v.sim.open_identity!="v102_parallel_fronts_equal_neutral_model_v1" or v.realm_difficulty!="normal" or not r301_layout_ready or not active(v) or not is_instance_valid(root) or not is_instance_valid(v.compact_action_grid) or not v.compact_action_grid.is_visible_in_tree() or not v.compact_grid_retract_enabled():return {}
	var live:bool=v.r402_web_route_gate_valid(false) if OS.has_feature("web") else v.exact_open_pad_fallback_active()
	if not live or v.deck_category!="train" or v.get_viewport().disable_3d or v.get_viewport().gui_disable_input or not v.is_processing() or not v.is_processing_unhandled_input() or v.orientation_suspended or v.match_paused or v.transition_pending or v.title_active or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or v.staff_overview or not v.pending.is_empty() or v.rally_mode or v.construction_retreat_actor>=0 or is_instance_valid(v.realm_lobby.layer) or v.sim.winner>=0 or not v.sim._can_order(v.seat):return {}
	var id:int=v.selected_facility
	if id<0 or id>=v.sim.sites.size() or not _r359_batch_hall(v,id,v.sim.sites[id].kind):return {}
	return v.sim.r467_cancel_tail_offer(v.seat,id)

func _r467_cancel_refresh(v):
	if not is_instance_valid(v.sim):return
	var fresh:Dictionary=_r467_cancel_offer(v)
	if fresh.is_empty():
		r467_cancel_display.clear()
		if is_instance_valid(r467_cancel_button):r467_cancel_button.disabled=true;r467_cancel_button.hide()
		return
	if not is_instance_valid(r467_cancel_button) or r467_cancel_button.get_parent()!=v.compact_action_grid:
		if is_instance_valid(r467_cancel_button):r467_cancel_button.hide();r467_cancel_button.queue_free()
		var b:Button=v.order_button("取消末列","r467_cancel_paid_tail")
		var connections:Array=b.pressed.get_connections()
		if connections.size()!=1:b.free();return
		var original:Callable=connections[0].callable
		if original.get_object()!=v or original.get_method()!="command" or original.get_bound_arguments()!=["r467_cancel_paid_tail"]:b.free();return
		b.pressed.disconnect(original)
		b.name="R467CancelPaidTail"
		b.pressed.connect(_r467_cancel_issue.bind(v,b.get_instance_id()))
		r467_cancel_button=b
		v.compact_grid_add(b,v.compact_action_grid)
	r467_cancel_display=fresh.duplicate(true)
	r467_cancel_model=v.sim.get_instance_id()
	var art:Texture2D=v.command_portrait(R359_BATCH_ART[fresh.kind])
	if r467_cancel_button.icon!=art:r467_cancel_button.icon=art
	r467_cancel_button.expand_icon=true
	var label:String="取消末列%s\n退%s"%[v.unit_name(fresh.kind),_r359_batch_cost_text(fresh.fee)]
	if r467_cancel_button.text!=label:r467_cancel_button.text=label
	r467_cancel_button.tooltip_text="只取消最後一名尚未開始訓練的單位，退回原有費用。正在訓練的首項不受影響。"
	r467_cancel_button.disabled=false;r467_cancel_button.show()

func _r467_cancel_issue(v,instance:int):
	if not is_instance_valid(r467_cancel_button) or r467_cancel_button.get_instance_id()!=instance or r467_cancel_button.get_parent()!=v.compact_action_grid or not r467_cancel_button.is_visible_in_tree() or r467_cancel_button.disabled or not v.touch.positions.is_empty() or not is_instance_valid(v.sim) or v.sim.get_instance_id()!=r467_cancel_model:return
	var safe:Rect2=root.get_meta("r70_hud_safe_rect",Rect2())
	if not safe.has_area() or root.get_meta("r70_hud_geometry_hold",true) or (OS.has_feature("web") and not cached_css_measured):return
	var rect:Rect2=r467_cancel_button.get_global_rect()
	var clip:Rect2=rect.intersection(safe)
	var parent:Node=r467_cancel_button.get_parent()
	while is_instance_valid(parent):
		if parent is Control and parent.clip_contents:clip=clip.intersection(parent.get_global_rect())
		parent=parent.get_parent()
	if not safe.encloses(rect) or minf(clip.size.x,clip.size.y)*cached_css_scale<44.-.01:return
	var connections:Array=r467_cancel_button.pressed.get_connections()
	if connections.size()!=1 or connections[0].callable!=Callable(self,"_r467_cancel_issue").bind(v,instance):return
	var fresh:Dictionary=_r467_cancel_offer(v)
	if fresh.is_empty() or fresh!=r467_cancel_display:
		v.status="隊列已改變，未取消。";v.refresh(0.);return
	if v.sim.r467_cancel_paid_tail(v.seat,fresh.facility,fresh):
		v.status="已取消末列%s，退%s。"%[v.unit_name(fresh.kind),_r359_batch_cost_text(fresh.fee)]
	else:v.status="未取消，請檢查隊列。"
	v.refresh(0.)
