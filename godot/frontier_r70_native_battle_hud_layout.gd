extends RefCounted
## R70 exact 4P native presentation layout, no gameplay data or command logic.
## Retain all actual controls, their signal connections, visibility/disabled
## state, pending cancel, art/price nodes and native world exclusion discovery.
const SafeConsole=preload("res://frontier_v9_pocket_tactical_console.gd")
const GAP:=7.
const FourPalette=preload("res://frontier_r66_command_art_hud.gd")
const R126FieldSkin=preload("res://frontier_r126_native_field_skin.gd")
var r126_field_skin=R126FieldSkin.new()
const OpeningGuide=preload("res://frontier_native_opening_guide.gd")
var opening_guide
func fresh_opening(v):
	if OS.has_feature("web") or not active(v) or v.practice_guide!=null or v.realm_difficulty!="normal":return
	var path:String=v.get_script().resource_path
	var normal_four:bool=path=="res://frontier_r51_spacing_view.gd" and v.sim.players.size()==4 and v.sim.open_identity=="v17_civic_crossroads_timber_model_4p_v1"
	var normal_six:bool=path=="res://frontier_r46_parallel_fronts_view.gd" and v.sim.players.size()==6 and v.sim.open_identity=="v102_parallel_fronts_equal_neutral_model_v1" and not v.r_native_six_practice_mode() and not v.sim.large_identity() and not v.sim.r218_identity()
	if not normal_four and not normal_six:return
	if is_instance_valid(opening_guide):return
	opening_guide=OpeningGuide.new();opening_guide.mount(v,self);reflow(v)
func opening_gather(id:int,node:int):
	if is_instance_valid(opening_guide):opening_guide.note_gather(id,node)
func opening_move(id:int,to:Vector2i):
	if is_instance_valid(opening_guide):opening_guide.note_move(id,to)
var root:Control
var header:PanelContainer
var ledger:HBoxContainer
var status_dock:PanelContainer
var status_row:BoxContainer
var status_column:VBoxContainer
var worker_button:Button
# Exact private native-only 4P worker button. Godot's emulated mouse
# release precedes original raw ScreenTouch UP; keep one real pressed
# authority and finish only after raw cleanup. All other routes retain
# the existing immediate callback.
var four_worker_press_token:int=0
var four_worker_press_model:int=0
var four_worker_press_active:=false
var four_worker_press_blocked:=false
var four_worker_press_pending:=false
var four_worker_press_geometry:Array=[]
var global_idle_button:Button
var global_idle_cycle:=-1
var global_idle_receipt:Dictionary={}
var army_button:Button
# Exact private 4P GUI release, separate from the existing R119 worker token.
var four_army_press_token:int=0
var four_army_press_model:int=0
var four_army_press_epoch:int=-1
var four_army_press_active:=false
var four_army_press_blocked:=false
var four_army_press_pending:=false
var four_army_press_geometry:Array=[]
var four_army_late_mount_attempted:=false
var control_group_recalls:Array[Button]=[]
var control_group_stores:Array[Button]=[]
var control_group_slots:Dictionary={}
var control_group_model:=0
var control_group_receipt:Dictionary={}
var army_receipt:Dictionary={}
var worker_receipt:Dictionary={}
var worker_cycle:=-1
var worker_refresh_ms:=-100000
var worker_scope_diagnostic:Dictionary={}
var worker_eligibility_diagnostic:Array=[]
var nav:PanelContainer
var home:Button
var menu:Button
var pause:Button
var map:Control
var expand:Button
var commands:PanelContainer
var feedback:PanelContainer
var view
var busy:=false
var safe_dirty:=true
var cached_safe:=Rect2()
var cached_size:=Vector2.ZERO
var touch_min:=0.
# Layout reference is deliberately not a CSS measurement when headless or
# when physical window/canvas metrics cannot actually be read.
var cached_css_scale:=1.
var cached_css_measured:=false
var cached_scale_source:="native_logical_reference"
var cached_device_size:=Vector2.ZERO
var cached_css_viewport:=Vector2.ZERO
var viewport_signal:Viewport
var top_geometry_hold:=false
var touch_reference_hold:=false
var nav_row:BoxContainer


func _panel(fill:Color,edge:Color,margins:Vector4)->StyleBoxFlat:
	var skin:=StyleBoxFlat.new()
	skin.bg_color=fill
	skin.border_color=edge
	skin.set_border_width_all(1)
	skin.set_corner_radius_all(0)
	# A single understated brass lower edge, not nested gold webpage boxes.
	skin.border_width_left=0
	skin.border_width_right=0
	skin.border_width_top=0
	skin.border_width_bottom=1
	skin.content_margin_left=margins.x
	skin.content_margin_top=margins.y
	skin.content_margin_right=margins.z
	skin.content_margin_bottom=margins.w
	skin.shadow_size=3
	skin.shadow_color=Color("#050e0b80")
	skin.shadow_offset=Vector2(0.,1.)
	return skin

func active(v)->bool:
	return is_instance_valid(root) and root.is_inside_tree() and is_instance_valid(commands) and v.r102_command==commands and v.map_panel==map and is_instance_valid(v.pause_ui) and v.pause_ui.open_button==pause and v._lab_scope() and not v.title_active

func mount(v)->bool:
	# All actual hierarchy checks precede any mutation; no guessed alternate
	# controls or generic replacement. Unknown route keeps original layout.
	if not v._console_active() or not v.compact_grid_retract_enabled() or not v.r102_command_row is VBoxContainer:return false
	if not is_instance_valid(v.r102_command) or not is_instance_valid(v.r102_feedback) or not is_instance_valid(v.map_panel) or not is_instance_valid(v.map_expand_button) or not is_instance_valid(v.pause_ui):return false
	var parent:=v.r102_command.get_parent() as Control
	if parent==null:return false
	var h:=parent.get_node_or_null("TeamHeader") as PanelContainer
	var d:=parent.get_node_or_null("RealmNavigationDock") as PanelContainer
	if h==null or d==null:return false
	var l:=h.find_child("RealmResourceLedger",true,false) as HBoxContainer
	var c:=h.find_child("RealmMatchStatusColumn",true,false) as VBoxContainer
	var hb:=d.find_child("TeamHome",true,false) as Button
	var mb:=d.find_child("RealmMatchMenu",true,false) as Button
	var pb:=v.pause_ui.open_button as Button
	if l==null or c==null or hb==null or mb==null or pb==null or c.get_parent()!=l or v.resource_values.size()!=3:return false
	if not hb.get_parent() is BoxContainer or hb.get_parent()!=mb.get_parent():return false
	if not is_instance_valid(v.realm_hud_title) or not is_instance_valid(v.score_value):return false
	var tiles:Array=[]
	for k in 3:
		var tile:=l.get_node_or_null("ResourceLedger%d"%k) as PanelContainer
		if tile==null or tile.get_child_count()!=1:return false
		var pair:=tile.get_child(0) as VBoxContainer
		var value:=tile.find_child("ResourceAmount",true,false) as Label
		var legend:=tile.find_child("ResourceName",true,false) as Label
		var icon:=tile.find_child("ResourceSymbol",true,false) as TextureRect
		if pair==null or value==null or legend==null or icon==null:return false
		var heading:=legend.get_parent() as HBoxContainer
		if heading==null or heading.get_parent()!=pair or icon.get_parent()!=heading or value.get_parent()!=pair or value!=v.resource_values[k]:return false
		tiles.append([tile,pair,heading,value,legend,icon])
	root=parent
	view=v
	header=h
	ledger=l
	nav=d
	nav_row=hb.get_parent() as BoxContainer
	home=hb
	menu=mb
	pause=pb
	map=v.map_panel
	expand=v.map_expand_button
	commands=v.r102_command
	feedback=v.r102_feedback
	# Genuine bank labels move into one compact resource rail. No duplicate
	# labels or values; base refresh still writes the same native labels.
	for row:Array in tiles:
		var tile:PanelContainer=row[0]
		var pair:VBoxContainer=row[1]
		var heading:HBoxContainer=row[2]
		var value:Label=row[3]
		var legend:Label=row[4]
		var icon:TextureRect=row[5]
		value.reparent(heading,false)
		heading.move_child(value,heading.get_child_count()-1)
		heading.add_theme_constant_override("separation",4)
		legend.add_theme_font_size_override("font_size",15)
		icon.custom_minimum_size=Vector2(24.,24.)
		# Original vector symbols and the live numeric labels remain the same nodes.
		legend.add_theme_color_override("font_color",Color("#d3c8b3"))
		tile.custom_minimum_size=Vector2.ZERO
		pair.custom_minimum_size=Vector2.ZERO
		tile.add_theme_stylebox_override("panel",_panel(Color.TRANSPARENT,Color.TRANSPARENT,Vector4(5.,0.,5.,0.)))
	ledger.add_theme_constant_override("separation",4)
	header.add_theme_stylebox_override("panel",_panel(Color("#171e1bed"),Color("#c9a76c"),Vector4(5.,1.,5.,1.)))
	# Actual match/age/score/pop labels and hidden status remain intact.
	status_dock=PanelContainer.new()
	status_dock.name="R70ActualMatchStatusDock"
	status_dock.mouse_filter=Control.MOUSE_FILTER_STOP
	status_dock.add_theme_stylebox_override("panel",_panel(Color("#13231eea"),Color("#b3a06c"),Vector4(7.,2.,7.,2.)))
	root.add_child(status_dock)
	root.move_child(status_dock,header.get_index()+1) # behind actual pause/map modals
	status_row=BoxContainer.new()
	status_row.name="R119ActualStatusAndWorker"
	status_row.add_theme_constant_override("separation",5)
	status_dock.add_child(status_row)
	status_column=c
	c.reparent(status_row,false)
	worker_button=Button.new()
	worker_button.name="R119SelectVisibleWorker"
	worker_button.text="選村民"
	worker_button.tooltip_text="選取目前畫面內的己方村民；優先待命村民"
	v.locale.button(worker_button)
	worker_button.mouse_filter=Control.MOUSE_FILTER_STOP
	worker_button.focus_mode=Control.FOCUS_NONE
	worker_button.add_theme_stylebox_override("normal",v.panel_skin(Color("#273c35"),Color("#b9a273")))
	worker_button.add_theme_stylebox_override("hover",v.panel_skin(Color("#3b5147"),Color("#e4c78f")))
	worker_button.add_theme_stylebox_override("pressed",v.panel_skin(Color("#576248"),Color("#e6cb86")))
	worker_button.pressed.connect(_select_current_worker)
	if OS.has_feature("web") and v.get_script()!=null and v.get_script().resource_path=="res://frontier_r51_spacing_view.gd" and OS.get_cmdline_user_args()==PackedStringArray(["--vc-four-startup-memory-probe"]):
		worker_button.button_down.connect(_four_worker_button_down)
		worker_button.button_up.connect(_four_worker_button_up)
	worker_button.disabled=true
	status_row.add_child(worker_button)
	c.custom_minimum_size.x=0.
	c.add_theme_constant_override("separation",0)
	v.realm_hud_title.add_theme_font_size_override("font_size",17)
	v.score_value.add_theme_font_size_override("font_size",16)
	nav.add_theme_stylebox_override("panel",_panel(Color("#13231eea"),Color("#b3a06c"),Vector4(3.,2.,3.,2.)))
	commands.add_theme_stylebox_override("panel",_panel(Color("#171d19eb"),Color("#a68554"),Vector4(4.,3.,4.,3.)))
	feedback.add_theme_stylebox_override("panel",_panel(Color("#13231ee6"),Color("#9e8d60"),Vector4(6.,3.,6.,3.)))
	r126_field_skin.apply(self,v,tiles)
	if _army_shortcut_admitted(v):_mount_army_shortcut(v)
	if _global_idle_admitted(v):
		_mount_global_idle(v)
		_mount_control_groups(v)
	# Preserve all actual command cell art/minimums and original hint/status.
	if is_instance_valid(v.hint_label):v.hint_label.add_theme_font_size_override("font_size",16)
	# Positions only. Real pause remains a child of its pause owner; modal
	# visibility and native bridge exclusion discovery continue unchanged.
	for node:Control in [header,status_dock,nav,pause,map,expand,commands,feedback]:
		node.set_anchors_preset(Control.PRESET_TOP_LEFT)
		node.grow_horizontal=Control.GROW_DIRECTION_END
		node.grow_vertical=Control.GROW_DIRECTION_END
	# Signal updates deferred so actual native minimum changes get a reflow.
	root.resized.connect(_invalidate,CONNECT_DEFERRED)
	viewport_signal=root.get_viewport()
	viewport_signal.size_changed.connect(_invalidate,CONNECT_DEFERRED)
	root.tree_exiting.connect(_detach_viewport_signal,CONNECT_ONE_SHOT)
	for node:Control in [header,status_dock,nav,pause,expand,worker_button]:
		node.minimum_size_changed.connect(_request_reflow,CONNECT_DEFERRED)
	if is_instance_valid(army_button):army_button.minimum_size_changed.connect(_request_reflow,CONNECT_DEFERRED)
	if is_instance_valid(global_idle_button):global_idle_button.minimum_size_changed.connect(_request_reflow,CONNECT_DEFERRED)
	for b:Button in control_group_recalls:b.minimum_size_changed.connect(_request_reflow,CONNECT_DEFERRED)
	_request_reflow()
	reflow(v)
	return true

func _invalidate():
	safe_dirty=true
	_request_reflow()

func _request_reflow():
	if is_instance_valid(root) and active(view):reflow(view)

func _detach_viewport_signal():
	if is_instance_valid(viewport_signal) and viewport_signal.size_changed.is_connected(_invalidate):
		viewport_signal.size_changed.disconnect(_invalidate)

func _valid_measurement(p:Vector2)->bool:
	return p.is_finite() and p.x>0. and p.y>0.

func _safe(v)->Rect2:
	var device_size:=Vector2.ZERO
	if DisplayServer.get_name()!="headless" and is_instance_valid(root.get_window()):device_size=Vector2(root.get_window().size)
	if not safe_dirty and root.size==cached_size and device_size==cached_device_size:return cached_safe
	cached_size=root.size
	cached_device_size=device_size
	cached_css_scale=1.
	cached_css_measured=false
	cached_scale_source="native_logical_reference_headless" if DisplayServer.get_name()=="headless" else "native_logical_reference_invalid_window"
	cached_css_viewport=Vector2.ZERO
	# Never interpret a headless stretch transform (actual R72 value 0.1)
	# as physical CSS scale, and never apply two 80px insets to that viewport.
	# The native/invalid-measurement reference is a logical 1.0, not a device
	# claim; all safe bounds are intersected with the actual viewport/root.
	var bounds:Rect2=v.get_viewport().get_visible_rect()
	var actual_root:=root.get_global_rect()
	if actual_root.has_area() and actual_root.intersects(bounds):bounds=bounds.intersection(actual_root)
	var safe:=bounds
	if DisplayServer.get_name()!="headless" and not OS.has_feature("web") and _valid_measurement(device_size) and device_size.x>=44. and device_size.y>=44. and _valid_measurement(bounds.size):
		var measured:=minf(device_size.x/root.size.x,device_size.y/root.size.y)
		if is_finite(measured) and measured>0.:
			cached_css_scale=measured
			cached_scale_source="native_window_pixels"
			if OS.get_name() in ["iOS","Android"]:
				var native:=DisplayServer.get_display_safe_area()
				var inv:Transform2D=v.get_viewport().get_screen_transform().affine_inverse()
				var a:=inv*Vector2(native.position)
				var z:=inv*Vector2(native.end)
				var native_safe:=Rect2(a,z-a)
				if native_safe.has_area() and native_safe.intersects(safe):safe=safe.intersection(native_safe)
	# Actual Web CSS measurement takes precedence over native window scaling.
	# Read only canvas bounds and env insets on resize; no match or storage.
	if OS.has_feature("web") and DisplayServer.get_name()!="headless":
		cached_scale_source="web_logical_reference_invalid_canvas"
		var raw=JavaScriptBridge.eval("""(()=>{const c=document.getElementById('canvas');if(!c)return '';const r=c.getBoundingClientRect();if(!r.width||!r.height)return '';const d=document.createElement('div');d.style.cssText='position:fixed;pointer-events:none;visibility:hidden;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)';document.body.appendChild(d);const s=getComputedStyle(d);const q=[r.width,r.height,parseFloat(s.paddingTop)||0,parseFloat(s.paddingRight)||0,parseFloat(s.paddingBottom)||0,parseFloat(s.paddingLeft)||0];d.remove();return JSON.stringify(q)})()""",true)
		if raw is String:
			var values=JSON.parse_string(raw)
			if values is Array and values.size()==6 and values.all(func(x):return (typeof(x) in [TYPE_INT,TYPE_FLOAT]) and is_finite(float(x)) and float(x)>=0.) and float(values[0])>0. and float(values[1])>0. and _valid_measurement(root.size):
				var rx:=root.size.x/float(values[0])
				var ry:=root.size.y/float(values[1])
				var actual_scale:=1./maxf(rx,ry)
				var l:=float(values[5])*rx
				var t:=float(values[2])*ry
				var r:=float(values[3])*rx
				var b:=float(values[4])*ry
				var css:=Rect2(actual_root.position+Vector2(l,t),Vector2(root.size.x-l-r,root.size.y-t-b))
				if is_finite(actual_scale) and actual_scale>0. and css.has_area() and safe.intersects(css):
					cached_css_scale=actual_scale
					cached_css_measured=true
					cached_scale_source="actual_web_canvas_css"
					cached_css_viewport=Vector2(float(values[0]),float(values[1]))
					safe=safe.intersection(css)
	# Reference margin is explicit logical units; measured Web/native margins
	# use scale but are bounded to the *actual* remaining safe rectangle.
	var inset:=14. if cached_scale_source.begins_with("native_logical_reference") or cached_scale_source=="web_logical_reference_invalid_canvas" else 6.+8./cached_css_scale
	inset=minf(inset,minf(safe.size.x,safe.size.y)*.075)
	cached_safe=safe.grow(-inset) if safe.size.x>inset*2. and safe.size.y>inset*2. else safe
	safe_dirty=false
	return cached_safe

func _button_touch(b:Button,side:float):
	b.custom_minimum_size=Vector2(side,side)
	var instrument:bool=bool(b.get_meta("r191_instrument_button",false))
	b.add_theme_font_size_override("font_size",ceili(side*.27) if instrument else 20)
	if instrument:b.add_theme_constant_override("icon_max_width",floori(side*.42))
	for state:String in ["normal","hover","pressed","disabled"]:
		var s:StyleBox=b.get_theme_stylebox(state).duplicate()
		s.content_margin_left=4. if instrument else 6.
		s.content_margin_right=4. if instrument else 6.
		s.content_margin_top=2. if instrument else 4.
		s.content_margin_bottom=2. if instrument else 4.
		b.add_theme_stylebox_override(state,s)

func _place(c:Control,r:Rect2):
	# All panels are actual viewport-root children, except the real pause
	# open button; keep that control attached to its real pause parent.
	var p:=c.get_parent() as Control
	var local:=r.position if p==null else p.get_global_transform().affine_inverse()*r.position
	if not c.position.is_equal_approx(local):c.position=local
	if not c.size.is_equal_approx(r.size):c.size=r.size

func _minimum(c:Control)->Vector2:
	var m:=c.get_combined_minimum_size()
	return Vector2(ceilf(m.x),ceilf(m.y))

func _top_layout(safe:Rect2)->float:
	r126_field_skin.update_roster(view)
	var hm:=_minimum(header)
	var status_pad:Vector2=status_dock.get_theme_stylebox("panel").get_minimum_size()
	var status_horizontal:=_minimum(status_column).x+_minimum(worker_button).x+float(status_row.get_theme_constant("separation"))+status_pad.x
	if is_instance_valid(army_button) and army_button.visible:status_horizontal+=_minimum(army_button).x+float(status_row.get_theme_constant("separation"))
	if is_instance_valid(global_idle_button) and global_idle_button.visible:status_horizontal+=_minimum(global_idle_button).x+float(status_row.get_theme_constant("separation"))
	for b:Button in control_group_recalls:
		if is_instance_valid(b) and b.visible:status_horizontal+=_minimum(b).x+float(status_row.get_theme_constant("separation"))
	status_row.vertical=status_horizontal>safe.size.x
	var sm:=_minimum(status_dock)
	var home_min:=_minimum(home)
	var menu_min:=_minimum(menu)
	var pm:=_minimum(pause)
	var nav_skin:Vector2=nav.get_theme_stylebox("panel").get_minimum_size()
	var nav_gap:=float(nav_row.get_theme_constant("separation"))
	var vertical_nav:=home_min.x+menu_min.x+nav_gap+nav_skin.x>safe.size.x
	if nav_row.vertical!=vertical_nav:nav_row.vertical=vertical_nav
	var nm:=Vector2(maxf(home_min.x,menu_min.x),home_min.y+menu_min.y+nav_gap)+nav_skin if vertical_nav else Vector2(home_min.x+menu_min.x+nav_gap,maxf(home_min.y,menu_min.y))+nav_skin
	nm=nm.ceil()
	top_geometry_hold=maxf(maxf(hm.x,sm.x),maxf(nm.x,pm.x))>safe.size.x
	var right_w:=nm.x+GAP+pm.x
	var right_h:=maxf(nm.y,pm.y)
	var left_w:=hm.x
	var left_h:=hm.y
	var y:=safe.position.y
	_place(header,Rect2(Vector2(safe.position.x,y),hm))
	# Real extremely narrow Web safe width: separate Pause below nav; never
	# position the nav at a negative x, never hide either command.
	if right_w>safe.size.x:
		var ny:=y+left_h+GAP
		var right_x:=maxf(safe.position.x,safe.end.x-nm.x)
		_place(nav,Rect2(Vector2(right_x,ny),nm))
		var py:=ny+nm.y+GAP
		_place(pause,Rect2(Vector2(maxf(safe.position.x,safe.end.x-pm.x),py),pm))
		var sy:=py+pm.y+GAP
		_place(status_dock,Rect2(Vector2(safe.position.x,sy),sm))
		return sy+sm.y
	var right_x:=safe.end.x-right_w
	var same_right:=left_w+GAP+right_w<=safe.size.x
	var ry:=y if same_right else y+left_h+GAP
	_place(nav,Rect2(Vector2(right_x,ry),nm))
	_place(pause,Rect2(Vector2(safe.end.x-pm.x,ry),pm))
	var status_x:=safe.position.x+left_w+GAP
	if same_right and status_x+sm.x+GAP<=right_x:
		# Same exact actual children/hit controls; a shared height (already
		# reserved by top_bottom) lets the field plate be one coherent slab.
		var rail_h:float=maxf(left_h,sm.y)
		_place(header,Rect2(Vector2(safe.position.x,y),Vector2(hm.x,rail_h)))
		_place(status_dock,Rect2(Vector2(status_x,y),Vector2(sm.x,rail_h)))
		return y+maxf(rail_h,right_h)
	if not same_right and safe.position.x+sm.x+GAP<=right_x:
		_place(status_dock,Rect2(Vector2(safe.position.x,ry),sm))
		return ry+maxf(right_h,sm.y)
	var sy:=maxf(y+left_h,ry+right_h)+GAP
	_place(status_dock,Rect2(Vector2(safe.position.x,sy),sm))
	return sy+sm.y

func _grid_minimum(grid:GridContainer,planned_cols:int=0)->Vector2:
	var cells:Array[Vector2]=[]
	for c:Node in grid.get_children():
		if c is Control and c.visible:cells.append(c.get_combined_minimum_size())
	if cells.is_empty():return Vector2.ZERO
	var cols:=mini(maxi(1,planned_cols if planned_cols>0 else grid.columns),cells.size())
	var rows:=ceili(float(cells.size())/float(cols))
	var widths:PackedFloat32Array=PackedFloat32Array()
	var heights:PackedFloat32Array=PackedFloat32Array()
	widths.resize(cols)
	heights.resize(rows)
	for j in cells.size():
		var col:=j%cols
		var row:=floori(float(j)/float(cols))
		widths[col]=maxf(widths[col],cells[j].x)
		heights[row]=maxf(heights[row],cells[j].y)
	var x:=float(cols-1)*grid.get_theme_constant("h_separation")
	var y:=float(rows-1)*grid.get_theme_constant("v_separation")
	for a:float in widths:x+=a
	for b:float in heights:y+=b
	return Vector2(x,y)

# Calculate visible native VBox min without waiting for its deferred container
# layout after grid column changes. All values from the real visible controls.
func _deck_min(v,narrowest:bool,planned_cols:int=0)->Vector2:
	var row:BoxContainer=v.r102_command_row
	var skin:StyleBox=commands.get_theme_stylebox("panel")
	var width:=0.
	var height:=0.
	var count:=0
	for n:Node in row.get_children():
		if not n is Control or not n.visible:continue
		var m:Vector2=n.get_combined_minimum_size()
		if n==v.compact_action_grid:
			if narrowest:
				m=Vector2.ZERO
				for c:Node in n.get_children():
					if c is Control and c.visible:m.x=maxf(m.x,c.get_combined_minimum_size().x)
			else:m=_grid_minimum(n,planned_cols)
		width=maxf(width,m.x)
		height+=m.y
		count+=1
	height+=float(maxi(count-1,0))*row.get_theme_constant("separation")
	return (Vector2(width,height)+skin.get_minimum_size()).ceil()

# Pure candidate layout. Same genuine button minima and gaps as the
# inherited compact_grid_fit_columns, but no trial mutation of live
# GridContainer.columns. A deferred sort can only see the final decision.
func _r137_fit_columns(v,available:float)->int:
	var grid:GridContainer=v.compact_action_grid
	if not is_instance_valid(grid):return 1
	if not grid.visible:return grid.columns
	var widths:Array[float]=[]
	for child:Node in grid.get_children():
		if child is Button and child.visible:widths.append(child.get_combined_minimum_size().x)
	if widths.is_empty():return grid.columns
	var gap:=float(grid.get_theme_constant("h_separation"))
	for cols:int in range(widths.size(),0,-1):
		var column:Array[float]=[];column.resize(cols);column.fill(0.)
		for i:int in widths.size():column[i%cols]=maxf(column[i%cols],widths[i])
		var total:=gap*float(cols-1)
		for width:float in column:total+=width
		if total<=available:return cols
	return 1

func _footer_plan(safe:Rect2,side:bool,map_size:Vector2,expand_size:Vector2,fs:Vector2,ds:Vector2)->Dictionary:
	var vertical_dock:=map_size.x+GAP+expand_size.x>safe.size.x
	var dock_w:=maxf(map_size.x,expand_size.x) if vertical_dock else map_size.x+GAP+expand_size.x
	var dock_h:=map_size.y+GAP+expand_size.y if vertical_dock else maxf(map_size.y,expand_size.y)
	var bottom:=safe.end.y
	var deck_r:=Rect2(Vector2(safe.end.x-ds.x,bottom-ds.y),ds)
	var my:=bottom-dock_h if side else deck_r.position.y-GAP-dock_h
	var mx:=safe.position.x
	var fx:=mx+dock_w+GAP
	var fy:=bottom-fs.y if side else my+dock_h-fs.y
	if side and fx+fs.x+GAP>deck_r.position.x:
		fx=safe.end.x-fs.x
		fy=deck_r.position.y-GAP-fs.y
	elif not side and fx+fs.x>safe.end.x:
		fx=safe.position.x
		fy=my-GAP-fs.y
	var map_r:=Rect2(Vector2(mx,my+dock_h-map_size.y),map_size)
	var expand_r:=Rect2(Vector2(mx,my),expand_size) if vertical_dock else Rect2(Vector2(mx+map_size.x+GAP,my+dock_h-expand_size.y),expand_size)
	var feedback_r:=Rect2(Vector2(fx,fy),fs)
	return {"deck":deck_r,"map":map_r,"expand":expand_r,"feedback":feedback_r,"clear_y":minf(minf(my,fy),deck_r.position.y),"width_ok":ds.x<=safe.size.x and fs.x<=safe.size.x and dock_w<=safe.size.x}

# Avoid reflow moving a real held momentary command target while native
# pointer is down. No input interception or model/visibility changes;
# resize invalidation may still legitimately require new safe bounds.
func _r126_actual_command_held(v)->bool:
	if _private_four_worker_admitted(v) and is_instance_valid(worker_button) and worker_button.visible and (worker_button.is_pressed() or four_worker_press_active or four_worker_press_pending):return true
	for b:Button in control_group_recalls:
		if is_instance_valid(b) and b.visible and b.is_pressed():return true
	if is_instance_valid(global_idle_button) and global_idle_button.visible and global_idle_button.is_pressed():return true
	if is_instance_valid(army_button) and army_button.visible and (army_button.is_pressed() or (_private_four_worker_admitted(v) and (four_army_press_active or four_army_press_pending))):return true
	# Root passive observation can freeze layout before Godot GUI dispatch
	# establishes BaseButton.is_pressed; it never replaces actual input.
	if is_instance_valid(v.r123_command_trace) and v.r123_command_trace.layout_held(v):return true
	for group in [v.compact_action_grid,v.compact_grid_target_row,v.compact_grid_tabs]:
		if not is_instance_valid(group):continue
		for node:Node in group.get_children():
			if node is Button and not node.toggle_mode and node.is_visible_in_tree() and node.is_pressed():return true
	return false

func reflow(v):
	if busy or not active(v):return
	if not safe_dirty and root.size==cached_size and _r126_actual_command_held(v):
		root.set_meta("r126_layout_held_for_actual_button",true)
		return
	root.set_meta("r126_layout_held_for_actual_button",false)
	busy=true
	var safe:=_safe(v)
	if not safe.has_area():
		busy=false
		return
	var desired_target:=ceilf(maxf(54.,44./cached_css_scale))
	# A physically impossibly small viewport is a real HOLD, not a silently
	# reduced touch-target claim or a negative/off-screen control rect.
	touch_reference_hold=desired_target>minf(safe.size.x,safe.size.y)
	var target:=minf(desired_target,floorf(minf(safe.size.x,safe.size.y)))
	# R51 builds HUD while process is deliberately held. Exact private
	# route admission only becomes true after ordinary startup release.
	# Mount its existing native shortcut once on the actual live reflow,
	# never during raw/world input or on an old/alternate route.
	if not is_instance_valid(army_button) and not four_army_late_mount_attempted and _private_four_worker_admitted(v) and v.r_touch_raw_ids.is_empty() and v.touch.positions.is_empty() and is_instance_valid(status_row):
		four_army_late_mount_attempted=true
		_mount_army_shortcut(v)
		if is_instance_valid(army_button):
			army_button.minimum_size_changed.connect(_request_reflow,CONNECT_DEFERRED)
			# Existing refresh target may already be cached; size this new
			# native button explicitly before normal top-layout calculation.
			_button_touch(army_button,target)
	if not is_equal_approx(touch_min,target):
		touch_min=target
		for b:Button in [home,menu,pause,expand,worker_button]:_button_touch(b,target)
		if is_instance_valid(army_button):_button_touch(army_button,target)
		if is_instance_valid(global_idle_button):_button_touch(global_idle_button,target)
		for b:Button in control_group_recalls:
			if is_instance_valid(b):_button_touch(b,target)
		r126_field_skin.resize_dock(v,target)
	_refresh_control_groups(v,target)
	FourPalette.prepare_native_four(v,target,cached_css_scale)
	var top_bottom:=_top_layout(safe)
	r126_field_skin.layout_top(self,safe)
	# Larger actual collapsed atlas on ordinary landscape; fit width/height
	# and physical scale on portrait/short displays. Native geometry hold
	# remains truthful if the actual controls cannot coexist.
	var map_w:=minf(maxf(184.,110./cached_css_scale),minf(240.,minf(safe.size.x*.34,safe.size.y*.39)))
	# Preserve physical minimap map aspect: base margins are (9,24) and
	# (9,9); width-18 equals height-33. Existing live mapping is unchanged.
	map_w=maxf(map_w,136.)
	var map_size:=Vector2(ceilf(map_w),ceilf(map_w+15.))
	var expand_size:=_minimum(expand)
	var map_dock_width:=maxf(map_size.x,expand_size.x) if map_size.x+GAP+expand_size.x>safe.size.x else map_size.x+GAP+expand_size.x
	var fmin:=_minimum(feedback)
	var fs:=Vector2(maxf(225.,fmin.x),fmin.y)
	var reserved:=safe.size.x-map_dock_width-GAP
	var side:=reserved>=maxf(_deck_min(v,true).x,fs.x)
	var deck_space:=reserved if side else safe.size.x
	var pad:Vector2=commands.get_theme_stylebox("panel").get_minimum_size()
	var planned_cols:=_r137_fit_columns(v,maxf(1.,deck_space-pad.x))
	var ds:=_deck_min(v,false,planned_cols)
	# Compute all alternatives in memory. Never queue intermediate sorts.
	if side and ds.x>deck_space:
		side=false
		planned_cols=_r137_fit_columns(v,maxf(1.,safe.size.x-pad.x))
		ds=_deck_min(v,false,planned_cols)
	var plan:=_footer_plan(safe,side,map_size,expand_size,fs,ds)
	if side and float(plan.clear_y)<top_bottom+GAP:
		var wide_cols:=_r137_fit_columns(v,maxf(1.,safe.size.x-pad.x))
		var wide_ds:=_deck_min(v,false,wide_cols)
		var wide_plan:=_footer_plan(safe,false,map_size,expand_size,fs,wide_ds)
		if float(wide_plan.clear_y)>float(plan.clear_y):
			side=false
			planned_cols=wide_cols
			plan=wide_plan
	var old_cols:int=v.compact_action_grid.columns
	var changed_cols:bool=v.compact_action_grid.visible and old_cols!=planned_cols
	if changed_cols:v.compact_action_grid.columns=planned_cols
	root.set_meta("r137_command_grid_commit",{"schema":"vc-r137-native-single-grid-commit/1","previous_columns":old_cols,"final_columns":v.compact_action_grid.columns,"actual_visible":v.compact_action_grid.visible,"changed_columns":changed_cols,"trial_grid_writes":0,"actual_writes_this_reflow":1 if changed_cols else 0})
	# Bottom-left atlas dock, actual expand button remains outside its map.
	if map.custom_minimum_size!=map_size:map.custom_minimum_size=map_size
	_place(map,plan.map)
	_place(expand,plan.expand)
	_place(commands,plan.deck)
	_place(feedback,plan.feedback)
	# Expose diagnostic only; keep all real commands visible. This flag is
	# never used to grant a different model/authority or disable gestures.
	root.set_meta("r70_hud_safe_rect",safe)
	root.set_meta("r70_hud_geometry_hold",top_geometry_hold or touch_reference_hold or not plan.width_ok or float(plan.clear_y)<top_bottom+GAP)
	root.set_meta("r74_layout_scale_source",cached_scale_source)
	root.set_meta("r74_layout_css_measured",cached_css_measured)
	root.set_meta("r74_layout_scale",cached_css_scale)
	root.set_meta("r74_touch_target_logical",touch_min)
	root.set_meta("r70_hud_layout","bottom_corner_side" if side else "bottom_corner_above_command")
	if is_instance_valid(opening_guide):
		var obstacles:Array[Rect2]=[header.get_global_rect(),status_dock.get_global_rect(),nav.get_global_rect(),pause.get_global_rect(),map.get_global_rect(),expand.get_global_rect(),plan.deck,plan.feedback]
		opening_guide.layout(safe,target,obstacles)
	# Eligibility recollection is presentation only and bounded to 5 Hz;
	# actual button press always revalidates fresh model/geometry.
	var now:=Time.get_ticks_msec()
	if is_instance_valid(army_button) and not _army_scope():army_button.disabled=true
	if is_instance_valid(global_idle_button) and not _global_idle_scope():global_idle_button.disabled=true
	if now-worker_refresh_ms>=200:
		worker_refresh_ms=now
		worker_button.disabled=_current_workers().is_empty()
		if is_instance_valid(army_button):army_button.disabled=_army_current_ids().is_empty()
		if is_instance_valid(global_idle_button):_update_global_idle()
	busy=false

# Two local tactical control groups: capture the exact current pure military
# selection and recall only its still-living own members, even off camera.
# View-only state; exact native 4/6 manual checkpoint may preserve it.
func _mount_control_groups(v):
	control_group_recalls.clear()
	control_group_stores.clear()
	control_group_slots.clear()
	control_group_model=v.sim.get_instance_id()
	control_group_receipt.clear()
	for i:int in 2:
		var slot:int=i+1
		var recall:=Button.new()
		recall.name="NativeRecallSquad%d"%slot
		v.locale.button(recall)
		recall.mouse_filter=Control.MOUSE_FILTER_STOP;recall.focus_mode=Control.FOCUS_NONE
		r126_field_skin._instrument_button(recall,"deck","隊%d"%slot,Color("#c1a77a"))
		recall.tooltip_text="選取已編組隊%d並定位；不發出命令。"%slot
		recall.disabled=true;recall.hide()
		recall.pressed.connect(_recall_control_group.bind(slot))
		status_row.add_child(recall);control_group_recalls.append(recall)
		var save:=Button.new()
		save.name="NativeStoreSquad%d"%slot
		v.locale.button(save)
		save.mouse_filter=Control.MOUSE_FILTER_STOP;save.focus_mode=Control.FOCUS_NONE
		v.hud_decorate(save)
		save.text="編隊 %d"%slot
		save.icon=r126_field_skin._svg_glyph("deck")
		save.expand_icon=true;save.add_theme_constant_override("icon_max_width",24)
		save.tooltip_text="把目前選取嘅己方軍隊儲存為隊%d；會覆蓋原編組。"%slot
		save.disabled=true;save.hide()
		save.pressed.connect(_store_control_group.bind(slot))
		v.compact_action_grid.add_child(save);control_group_stores.append(save)

func _control_group_scope()->bool:
	return is_instance_valid(view) and _global_idle_admitted(view) and _army_scope() and is_instance_valid(view.camera) and view.sim._can_order(view.seat)

func _control_group_alive(slot:int)->Array[int]:
	var out:Array[int]=[]
	if not is_instance_valid(view) or not is_instance_valid(view.sim) or control_group_model!=view.sim.get_instance_id():return out
	for id:int in control_group_slots.get(slot,[]):
		var a:Dictionary=view.sim._actor(view.seat,id)
		if not a.is_empty() and id in view.sim.players[view.seat].troop_ids and a.kind in ["spear","bow","horse","armour","siege_crew"]:out.append(id)
	return out

# Store only living own military, in the exact original slot order. No
# selection, camera, command, bank or model mutation during checkpoint capture.
func control_group_saved()->Dictionary:
	var result:Dictionary={}
	if not is_instance_valid(view) or not _global_idle_admitted(view) or control_group_model!=view.sim.get_instance_id():return result
	for slot:int in [1,2]:
		var live:=_control_group_alive(slot)
		if not live.is_empty():result[str(slot)]=live
	return result

static func control_group_saved_valid(model,groups:Variant)->bool:
	if OS.has_feature("web") or not groups is Dictionary or groups.is_empty() or groups.size()>2 or model==null or model.players.size() not in [4,6]:return false
	for slot:Variant in groups:
		if not slot is String or slot not in ["1","2"]:return false
		var ids:Variant=groups[slot]
		if not ids is Array or ids.is_empty() or ids.size()>64:return false
		var seen:Dictionary={}
		for id:Variant in ids:
			if not id is int or seen.has(id) or not id in model.players[0].troop_ids or not model.people.has(id):return false
			var a:Dictionary=model.people[id]
			if a.seat!=0 or a.hp<=0. or a.kind not in ["spear","bow","horse","armour","siege_crew"]:return false
			seen[id]=true
	return true

func control_group_restore_saved(groups:Dictionary)->bool:
	if not is_instance_valid(view) or not _global_idle_admitted(view) or control_group_model!=view.sim.get_instance_id() or control_group_recalls.size()!=2:return false
	if not groups.is_empty() and not control_group_saved_valid(view.sim,groups):return false
	control_group_slots.clear();control_group_receipt.clear()
	for slot:String in groups:
		var ids:Array[int]=[];ids.assign(groups[slot])
		control_group_slots[int(slot)]=ids
	_request_reflow()
	return control_group_saved()==groups

func _control_group_current()->Array[int]:
	var result:Array[int]=[]
	if not _control_group_scope():return result
	var row:Dictionary=view.r348_military_command_context()
	if row.is_empty() or row.ids.size()>64:return result
	result.assign(row.ids)
	return result

func _control_group_button_safe(b:Button,recall:bool)->bool:
	if not _control_group_scope() or not is_instance_valid(b) or b.disabled or not b.is_visible_in_tree():return false
	var rr:Rect2=b.get_global_rect()
	var safe:Rect2=root.get_meta("r70_hud_safe_rect",Rect2())
	if not safe.encloses(rr):return false
	var clip:Rect2=rr
	var parent:Node=b.get_parent()
	while is_instance_valid(parent):
		if parent is Control and parent.clip_contents:clip=clip.intersection(parent.get_global_rect())
		parent=parent.get_parent()
	if minf(clip.size.x,clip.size.y)*cached_css_scale<44.-.01:return false
	var checks:Array=[header,nav,pause,map,expand,feedback,commands if recall else status_dock]
	for other in checks:
		if is_instance_valid(other) and other.is_visible_in_tree() and other.get_global_rect().intersects(rr):return false
	return true

func _refresh_control_groups(v,target:float):
	if control_group_recalls.size()!=2 or control_group_stores.size()!=2:return
	if control_group_model!=v.sim.get_instance_id():
		control_group_model=v.sim.get_instance_id();control_group_slots.clear();control_group_receipt.clear()
	var current:Array[int]=_control_group_current()
	var scope:bool=_control_group_scope()
	for i:int in 2:
		var slot:int=i+1
		var recall:Button=control_group_recalls[i]
		var save:Button=control_group_stores[i]
		var live:=_control_group_alive(slot)
		control_group_slots[slot]=live
		recall.disabled=not scope or live.is_empty()
		recall.visible=not live.is_empty()
		var caption:String="隊%d %d"%[slot,live.size()]
		if recall.text!=caption:recall.text=caption
		if not is_instance_valid(save) or save.get_parent()!=v.compact_action_grid:continue
		save.disabled=current.is_empty()
		save.visible=not current.is_empty()
		if not save.is_pressed() and (not save.has_meta("control_group_sized") or (v.sim.players.size()==4 and save.get_meta("control_group_sized")!=target)):
			save.custom_minimum_size=Vector2(maxf(96.,target),target)
			save.add_theme_font_size_override("font_size",17)
			save.set_meta("control_group_sized",target)

func _store_control_group(slot:int):
	if slot<1 or slot>control_group_stores.size() or not _control_group_button_safe(control_group_stores[slot-1],false):return
	var ids:=_control_group_current()
	if ids.is_empty():return
	var v=view
	control_group_slots[slot]=ids.duplicate()
	control_group_receipt={"action":"store","slot":slot,"ids":ids.duplicate(),"tick":v.sim.ticks}
	v.status="已編隊 %d｜%d 名部隊。"%[slot,ids.size()]
	_request_reflow()

func _recall_control_group(slot:int):
	if slot<1 or slot>control_group_recalls.size() or not _control_group_button_safe(control_group_recalls[slot-1],true):return
	var v=view
	var ids:=_control_group_alive(slot)
	if ids.is_empty():return
	# Validate the complete saved live group before changing selection.
	for id:int in ids:
		var a:Dictionary=v.sim._actor(v.seat,id)
		if a.is_empty() or not v.visible_now(a.pos) or not v.sim._visible(v.seat,a.pos) or not v.units.has(id) or not is_instance_valid(v.units[id]) or not v.units[id].is_visible_in_tree():return
	var leader:Dictionary=v.sim._actor(v.seat,ids[0])
	var old_focus:Vector3=v.focus
	v.depot_abandon_confirm=false
	v.clear_resource_inspection()
	if v.placement_ui_active():v.placement_ui_feedback.clear()
	v.selected_facility=-1
	v.selected_group.assign(ids)
	v.selected=ids[0]
	v.status="已選隊 %d｜%d 名部隊。"%[slot,ids.size()]
	v.compact_grid_after_selection()
	v.pan(v.where(leader.pos)-v.focus)
	control_group_receipt={"action":"recall","slot":slot,"ids":ids.duplicate(),"tick":v.sim.ticks,"before_focus":old_focus,"after_focus":v.focus}

# Local-only global idle-worker camera cycle. Existing visible-worker
# shortcut and ordinary touch/order dispatch remain independent.
func _global_idle_admitted(v)->bool:
	if OS.has_feature("web") or not is_instance_valid(v) or v.seat!=0 or not v._lab_scope():return false
	var source:String=v.get_script().resource_path
	return (source=="res://frontier_r51_spacing_view.gd" and v.sim.players.size()==4 and v.sim.open_identity=="v17_civic_crossroads_timber_model_4p_v1") or (source=="res://frontier_r46_parallel_fronts_view.gd" and v.sim.players.size()==6 and v.sim.open_identity=="v102_parallel_fronts_equal_neutral_model_v1")

func _mount_global_idle(v):
	global_idle_button=Button.new()
	global_idle_button.name="NativeLocateIdleWorker"
	v.locale.button(global_idle_button)
	global_idle_button.mouse_filter=Control.MOUSE_FILTER_STOP
	global_idle_button.focus_mode=Control.FOCUS_NONE
	r126_field_skin._instrument_button(global_idle_button,"map","待命 0",Color("#d7c18d"))
	global_idle_button.tooltip_text="定位全地圖己方待命村民；重複點選輪流定位。不下令、不扣費。"
	global_idle_button.disabled=true
	global_idle_button.pressed.connect(_locate_global_idle)
	status_row.add_child(global_idle_button)
	global_idle_cycle=-1
	global_idle_receipt.clear()

func _global_idle_scope()->bool:
	if not is_instance_valid(global_idle_button) or not global_idle_button.is_visible_in_tree() or not is_instance_valid(view) or not _global_idle_admitted(view) or not _worker_scope():return false
	return view.get_tree().current_scene==view and view.is_processing() and view.is_processing_unhandled_input() and not view.get_viewport().gui_disable_input and view.sim._can_order(view.seat) and is_instance_valid(view.camera)

func _global_idle_ids()->Array[int]:
	var result:Array[int]=[]
	if not _global_idle_scope():return result
	var v=view
	for id:int in v.sim.players[v.seat].worker_ids:
		var a:Dictionary=v.sim._actor(v.seat,id,true)
		if a.is_empty() or a.mode!="idle" or a.cargo!=0 or not v.visible_now(a.pos) or not v.sim._visible(v.seat,a.pos) or not v.units.has(id) or not is_instance_valid(v.units[id]) or not v.units[id].is_visible_in_tree():continue
		result.append(id)
	result.sort()
	return result

func _update_global_idle():
	var ids:=_global_idle_ids()
	var caption:="待命 %d"%ids.size()
	if global_idle_button.text!=caption:global_idle_button.text=caption
	global_idle_button.disabled=ids.is_empty()

func _locate_global_idle():
	if not _global_idle_scope() or global_idle_button.disabled:return
	# Recheck actual target geometry and current roster at the moment of
	# the native press. A layout HOLD elsewhere does not grant an unsafe target.
	var rr:Rect2=global_idle_button.get_global_rect()
	var safe:Rect2=root.get_meta("r70_hud_safe_rect",Rect2())
	if not safe.encloses(rr) or minf(rr.size.x,rr.size.y)*cached_css_scale<44.-.01:return
	for obstacle in [header,nav,pause,map,expand,commands,feedback,worker_button,army_button]:
		if is_instance_valid(obstacle) and obstacle.is_visible_in_tree() and obstacle.get_global_rect().intersects(rr):return
	var ids:=_global_idle_ids()
	if ids.is_empty():return
	var index:int=ids.find(global_idle_cycle)
	var id:int=ids[(index+1)%ids.size()]
	var v=view
	var a:Dictionary=v.sim._actor(v.seat,id,true)
	var bank:Array=v.sim.bank(v.seat)
	var actor:Dictionary=a.duplicate(true)
	var tick:int=v.sim.ticks
	var old_focus:Vector3=v.focus
	var old_screen:Vector2=v.camera.unproject_position(v.units[id].position+Vector3.UP*.52)
	v.depot_abandon_confirm=false
	v.clear_resource_inspection()
	if v.placement_ui_active():v.placement_ui_feedback.clear()
	v.selected_facility=-1
	v.selected=id
	v.selected_group.clear()
	v.status="已定位待命村民 #%d"%id
	v.compact_grid_after_selection()
	v.pan(v.where(a.pos)-v.focus)
	global_idle_cycle=id
	global_idle_receipt={"actor":id,"ids":ids,"before_focus":old_focus,"after_focus":v.focus,"old_screen":old_screen,"new_screen":v.camera.unproject_position(v.units[id].position+Vector3.UP*.52),"same_bank":bank==v.sim.bank(v.seat),"same_actor":actor==v.sim._actor(v.seat,id,true),"same_tick":tick==v.sim.ticks,"same_selection":v.picked_units()==[id],"native_button":true}


# Explicit one-touch military group selection for the exact active
# native four product and its exact existing private Web route (six
# retains its own admission). No legacy scene, teleport/order/payment.
func _army_shortcut_admitted(v)->bool:
	return _private_four_worker_admitted(v) or (not OS.has_feature("web") and v.get_script().resource_path=="res://frontier_r51_spacing_view.gd" and v._lab_scope() and v.sim.players.size()==4 and v.seat==0)

func _mount_army_shortcut(v):
	var exact:Texture2D=load("res://ui/portraits/r93/archer.png") if ResourceLoader.exists("res://ui/portraits/r93/archer.png") else null
	if exact==null or exact.resource_path!="res://ui/portraits/r93/archer.png" or exact.get_size()!=Vector2(512.,512.):return
	army_button=Button.new()
	army_button.name="NativeSelectVisibleArmy"
	army_button.tooltip_text="選取目前畫面內可見的己方部隊（不包括村民）"
	v.locale.button(army_button)
	army_button.mouse_filter=Control.MOUSE_FILTER_STOP
	army_button.focus_mode=Control.FOCUS_NONE
	r126_field_skin._instrument_button(army_button,"menu","部隊",Color("#c1a77a"))
	army_button.icon=exact
	army_button.disabled=true
	army_button.pressed.connect(_select_current_army)
	if _private_four_worker_admitted(v):
		army_button.button_down.connect(_four_army_down)
		army_button.button_up.connect(_four_army_up)
	status_row.add_child(army_button)

func _four_army_safe()->bool:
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
	return (not _private_four_worker_admitted(view) or _four_army_safe()) and is_instance_valid(army_button) and army_button.is_visible_in_tree() and is_instance_valid(view) and _army_shortcut_admitted(view) and _worker_scope() and view.get_tree().current_scene==view and view.is_processing() and view.is_processing_unhandled_input() and not view.get_viewport().gui_disable_input

func _army_current_ids()->Array[int]:
	var ids:Array[int]=[]
	if not _army_scope():return ids
	var v=view
	var vp:Rect2=v.get_viewport().get_visible_rect()
	var exclusions:Array=_worker_world_exclusions()
	for id:int in v.sim.players[v.seat].troop_ids:
		var a:Dictionary=v.sim._actor(v.seat,id)
		if a.is_empty() or a.kind not in ["spear","armour","horse","bow","siege_crew"] or not v.visible_now(a.pos) or not v.sim._visible(v.seat,a.pos) or not v.units.has(id):continue
		var model:Node3D=v.units[id]
		if not is_instance_valid(model) or not model.is_visible_in_tree():continue
		var world_at:Vector3=model.position+Vector3.UP*.52
		if v.camera.is_position_behind(world_at):continue
		var screen:Vector2=v.camera.unproject_position(world_at)
		if not vp.has_point(screen) or exclusions.any(func(x):return Rect2(x[0],x[1],x[2],x[3]).has_point(screen)):continue
		ids.append(id)
	return ids if ids.size()<=64 else []

func _four_army_geometry()->Array:
	return [army_button.get_global_rect(),view.get_viewport().get_visible_rect(),army_button.get_parent().get_instance_id()]

func _four_army_down():
	if not _private_four_worker_admitted(view) or not _army_scope() or army_button.disabled:return
	var router:Node=view.get_node_or_null("/root/R121NativeMatchRouter")
	if not is_instance_valid(router):return
	four_army_press_token+=1
	four_army_press_model=view.sim.get_instance_id()
	four_army_press_epoch=router.r122_route_epoch
	four_army_press_active=true
	four_army_press_pending=false
	four_army_press_blocked=view.r_touch_raw_ids.size()>1 or not view.touch.positions.is_empty()
	four_army_press_geometry=_four_army_geometry()

func _four_army_up():
	four_army_press_active=false

func _select_current_army():
	if not _private_four_worker_admitted(view):
		# A mounted private 4P button must never fall through to immediate
		# native selection if its exact route becomes invalid mid-touch.
		if OS.has_feature("web") and is_instance_valid(view) and view.get_script()!=null and view.get_script().resource_path=="res://frontier_r51_spacing_view.gd":return
		_select_current_army_original()
		return
	if not is_instance_valid(army_button) or not _army_scope() or army_button.disabled or not four_army_press_active or four_army_press_pending or four_army_press_blocked or four_army_press_model!=view.sim.get_instance_id() or view.r_touch_raw_ids.size()>1 or four_army_press_geometry!=_four_army_geometry():return
	four_army_press_pending=true
	_finish_four_army_pressed.call_deferred(four_army_press_token,four_army_press_model,four_army_press_epoch,army_button.get_instance_id())

func _finish_four_army_pressed(token:int,model:int,epoch:int,button_id:int):
	if token!=four_army_press_token or not four_army_press_pending:return
	four_army_press_pending=false
	if four_army_press_active or four_army_press_blocked or not _private_four_worker_admitted(view) or not _army_scope() or view.sim.get_instance_id()!=model or not is_instance_valid(army_button) or army_button.get_instance_id()!=button_id or army_button.disabled or not view.r_touch_raw_ids.is_empty() or not view.touch.positions.is_empty() or four_army_press_geometry!=_four_army_geometry():return
	var router:Node=view.get_node_or_null("/root/R121NativeMatchRouter")
	if not is_instance_valid(router) or router.r122_route_epoch!=epoch:return
	_select_current_army_original()

func _select_current_army_original():
	var ids:=_army_current_ids()
	if ids.is_empty() or army_button.disabled:return
	var v=view
	# Same local selection effects as the native rectangle, with a pure
	# military roster instead of accidentally selecting nearby villagers.
	v.depot_abandon_confirm=false
	v.clear_resource_inspection()
	if v.placement_ui_active():v.placement_ui_feedback.clear()
	v.selected_facility=-1
	v.selected_group.assign(ids)
	v.selected=ids[0]
	v.status="已選 %d 名部隊。"%ids.size()
	v.compact_grid_after_selection()
	army_receipt={"model_instance":str(v.sim.get_instance_id()),"actual_tick":v.sim.ticks,"selected":v.picked_units().duplicate(),"authority":"native_local_selection_only"}

func _private_four_worker_admitted(v)->bool:
	return OS.has_feature("web") and is_instance_valid(v) and v.get_script()!=null and v.get_script().resource_path=="res://frontier_r51_spacing_view.gd" and v.has_method("private_four_worker_no_bridge_scope") and bool(v.call("private_four_worker_no_bridge_scope"))

func _worker_scope()->bool:
	var mounted:=is_instance_valid(worker_button) and is_instance_valid(view) and active(view) and worker_button.is_visible_in_tree()
	worker_scope_diagnostic={"mounted_visible_button":mounted,"web_runtime":OS.has_feature("web"),"native_local":not OS.has_feature("web")}
	if not mounted:return false
	var v=view
	var private_four:bool=_private_four_worker_admitted(v)
	var g:Dictionary={"exact_active_native_model":v.exact_open_pad_fallback_active(),"actual_native_3d":not v.get_viewport().disable_3d,"actual_private_four_native_no_bridge":private_four,"actual_native_surface_web":(private_four or v.r90_compact_aim.native_surface(v)) if OS.has_feature("web") else true,"actual_native_local_no_external_bridge_required":not OS.has_feature("web"),"native_local_bridge_not_external":v.spacing_render_bridge==null or v.spacing_render_bridge.transition_state=="native","orientation_current":not v.orientation_suspended,"transition_clear":not v.transition_pending,"unpaused":not v.match_paused,"no_debrief":v.debrief==null,"no_match_menu":not v.match_menu_open(),"no_expanded_map":not v.expanded_map_open(),"match_active":v.sim.winner<0,"no_rally":not v.rally_mode,"no_pending":v.pending.is_empty(),"no_construction_retreat":v.construction_retreat_actor<0,"no_world_gesture":v.touch.positions.is_empty(),"no_realm_lobby":not is_instance_valid(v.realm_lobby.layer)}
	worker_scope_diagnostic.merge(g,true)
	# On Web require existing strict live native surface/lease; on native
	# require the genuine exact active local route and enabled viewport,
	# not any fabricated Web bridge. An existing non-native lease fails both.
	var ok:bool=g.exact_active_native_model and g.actual_native_3d and g.actual_native_surface_web and g.native_local_bridge_not_external and g.orientation_current and g.transition_clear and g.unpaused and g.no_debrief and g.no_match_menu and g.no_expanded_map and g.match_active and g.no_rally and g.no_pending and g.no_construction_retreat and g.no_world_gesture and g.no_realm_lobby
	worker_scope_diagnostic["eligible_scope"]=ok
	return ok

func _worker_world_exclusions()->Array:
	var v=view
	if OS.has_feature("web") and not _private_four_worker_admitted(v):
		# Existing actual current native bridge, never create a test bridge.
		return v.spacing_render_bridge._world_input_exclusions()
	# Same actual visible GUI STOP/Button and ancestor clip contract used by
	# frontier_v21_crossroads_webgpu_bridge, executed against the real
	# locally mounted native control hierarchy (no bridge or fake geometry).
	var out:Array=[]
	var vp:Rect2=v.get_viewport().get_visible_rect()
	for node:Node in v.find_children("*","Control",true,false):
		var c:=node as Control
		if c==null or not c.is_visible_in_tree():continue
		if c.mouse_filter!=Control.MOUSE_FILTER_STOP and not c is Button:continue
		var r:Rect2=c.get_global_rect().intersection(vp)
		var p:Node=c.get_parent()
		while is_instance_valid(p):
			if p is Control and p.clip_contents:r=r.intersection(p.get_global_rect())
			p=p.get_parent()
		if r.has_area():out.append([r.position.x,r.position.y,r.size.x,r.size.y])
	return out

func _current_workers()->Array:
	var rows:Array=[]
	worker_eligibility_diagnostic.clear()
	if not _worker_scope():return rows
	var v=view
	var vp:Rect2=v.get_viewport().get_visible_rect()
	var exclusions:Array=_worker_world_exclusions()
	var private_four:bool=_private_four_worker_admitted(v)
	for id:int in v.sim.players[v.seat].worker_ids:
		var row:Dictionary={"id":id,"eligible":false,"reason":"actor_missing"}
		worker_eligibility_diagnostic.append(row)
		var a:Dictionary=v.sim._actor(v.seat,id,true)
		if a.is_empty():continue
		row.reason="model_missing"
		if not v.units.has(id) or not is_instance_valid(v.units[id]):continue
		var model:Node3D=v.units[id]
		row.reason="current_visibility"
		if not model.is_visible_in_tree() or not v.visible_now(a.pos) or not v.sim._visible(v.seat,a.pos):continue
		var pos:Vector3=model.position+Vector3.UP*.52
		row.reason="behind_camera"
		if v.camera.is_position_behind(pos):continue
		var screen:Vector2=v.camera.unproject_position(pos)
		row.reason="outside_viewport"
		if not vp.has_point(screen):continue
		row.reason="actual_hud_exclusion"
		if exclusions.any(func(x):return Rect2(x[0],x[1],x[2],x[3]).has_point(screen)):continue
		row.reason="cargo_or_active_construction"
		if a.cargo!=0 or a.mode=="build":continue
		# Same current strict direct/clear context used by qualified 2P
		# and 6P mobile shortcut; no off-camera/historical actor target.
		if private_four and (v.preview_worker_tap_direct_id(screen)!=id or not v.preview_worker_tap_clear_ground(screen)):
			row.reason="native_context";continue
		row.reason="eligible";row.eligible=true
		rows.append({"id":id,"screen":screen,"mode":a.mode,"tier":0 if a.mode=="idle" else 1,"cargo":a.cargo})
	rows.sort_custom(func(a,b):return a.tier<b.tier if a.tier!=b.tier else a.id<b.id)
	return rows

func _four_worker_geometry()->Array:
	return [worker_button.get_global_rect(),view.get_viewport().get_visible_rect()]

func _four_worker_button_down():
	if not _private_four_worker_admitted(view) or not is_instance_valid(worker_button):return
	four_worker_press_token+=1
	four_worker_press_model=view.sim.get_instance_id()
	four_worker_press_active=true
	four_worker_press_pending=false
	four_worker_press_blocked=view.r_touch_raw_ids.size()>1 or not view.touch.positions.is_empty()
	four_worker_press_geometry=_four_worker_geometry()

func _four_worker_button_up():
	four_worker_press_active=false

func observe_private_four_worker_raw(event:InputEventScreenTouch):
	if (four_army_press_active or four_army_press_pending) and _private_four_worker_admitted(view) and (view.r_touch_raw_ids.size()>1 or event.canceled):four_army_press_blocked=true
	if (not four_worker_press_active and not four_worker_press_pending) or not _private_four_worker_admitted(view):return
	if view.r_touch_raw_ids.size()>1 or event.canceled:four_worker_press_blocked=true

func _select_current_worker():
	if not _private_four_worker_admitted(view):
		_select_current_worker_original()
		return
	if not is_instance_valid(worker_button) or not four_worker_press_active or four_worker_press_pending or four_worker_press_blocked or four_worker_press_model!=view.sim.get_instance_id() or view.r_touch_raw_ids.size()>1 or four_worker_press_geometry!=_four_worker_geometry():return
	four_worker_press_pending=true
	_finish_four_worker_pressed.call_deferred(four_worker_press_token,four_worker_press_model,worker_button.get_instance_id())

func _finish_four_worker_pressed(token:int,model:int,button_id:int):
	if token!=four_worker_press_token or not four_worker_press_pending:return
	four_worker_press_pending=false
	if four_worker_press_active or four_worker_press_blocked or not _private_four_worker_admitted(view) or view.sim.get_instance_id()!=model or not is_instance_valid(worker_button) or worker_button.get_instance_id()!=button_id or not worker_button.is_visible_in_tree() or worker_button.disabled or not view.r_touch_raw_ids.is_empty() or not view.touch.positions.is_empty() or four_worker_press_geometry!=_four_worker_geometry():return
	_select_current_worker_original()

func _select_current_worker_original():
	# Triggered only by the actual native Button.pressed signal. No bridge
	# command token, no model order, no synthetic touch or historical aim.
	var rows:=_current_workers()
	if rows.is_empty() or worker_button.disabled:return
	var tier:int=rows[0].tier
	var candidates:Array=rows.filter(func(r):return r.tier==tier)
	var i:=-1
	for j:int in candidates.size():
		if candidates[j].id==worker_cycle:i=j;break
	var row:Dictionary=candidates[(i+1)%candidates.size()]
	var v=view
	var id:int=row.id
	var a:Dictionary=v.sim._actor(v.seat,id,true)
	if a.is_empty() or not v.visible_now(a.pos) or not v.sim._visible(v.seat,a.pos) or a.cargo!=0 or a.mode=="build":return
	var bank_before:Array=v.sim.bank(v.seat)
	var tick_before:int=v.sim.ticks
	var actor_before:Dictionary=a.duplicate(true)
	var selected_before:Array=v.picked_units().duplicate()
	# Exact same local presentation effects as the existing direct worker
	# selection. No simulation mutation/order, camera movement or payment.
	v.depot_abandon_confirm=false
	v.clear_resource_inspection()
	if v.placement_ui_active():v.placement_ui_feedback.clear()
	v.selected_facility=-1
	v.selected=id
	v.selected_group.clear()
	v.status="已選取 %s #%d" % [v.unit_name(a.kind),id]
	v.compact_grid_after_selection()
	worker_cycle=id
	worker_receipt={"model_instance":str(v.sim.get_instance_id()),"actual_pressed":true,"actor":id,"actual_current_projected_point":[row.screen.x,row.screen.y],"actual_own_visible_at_press":true,"actual_cargo":row.cargo,"actual_mode":row.mode,"native_tick_before":tick_before,"native_tick_after":v.sim.ticks,"actual_selected_before":selected_before,"actual_selected_after":v.picked_units().duplicate(),"actual_bank_unchanged":bank_before==v.sim.bank(v.seat),"actual_actor_unchanged":actor_before==v.sim._actor(v.seat,id,true),"authority":"native_local_selection_only"}

func worker_selection_receipt()->Dictionary:
	if not is_instance_valid(worker_button) or not active(view):return {}
	var r:Rect2=worker_button.get_global_rect()
	var rows:Array=_current_workers()
	return {"schema":"vc-r119-native-current-fixed-worker-selection/1","actual_name":String(worker_button.name),"actual_rect":[r.position.x,r.position.y,r.size.x,r.size.y],"actual_visible":worker_button.is_visible_in_tree(),"actual_enabled":not worker_button.disabled,"actual_pressed_connections":worker_button.pressed.get_connections().size(),"actual_current_eligible_ids":rows.map(func(row):return row.id),"actual_scope_diagnostic":worker_scope_diagnostic.duplicate(true),"actual_per_worker_eligibility":worker_eligibility_diagnostic.duplicate(true),"actual_last_native_selection":worker_receipt.duplicate(true),"native_world_tap_box_pan_unchanged":true,"bridge_action_added":false}


# Future actual native/browser witness; call from existing R70 HUD receipt
# only. Does not claim raster quality or iPhone performance.
func r126_field_skin_receipt()->Dictionary:
	if not active(view):return {"schema":"vc-r126-tactical-field-console/1","actual_mounted":false}
	var actual_icons:Dictionary={}
	for pair:Array in [["worker",worker_button],["home",home],["menu",menu],["pause",pause],["expand",expand],["command_open",view.compact_grid_reopen],["command_close",view.compact_grid_close]]:
		var b:Button=pair[1]
		if not is_instance_valid(b):continue
		var actual:Dictionary={"actual_icon":b.icon!=null,"actual_visible":b.is_visible_in_tree(),"actual_pressed_connections":b.pressed.get_connections().size(),"actual_rect":[b.get_global_rect().position.x,b.get_global_rect().position.y,b.get_global_rect().size.x,b.get_global_rect().size.y]}
		if b.icon is AtlasTexture:actual["actual_atlas_source"]=b.icon.atlas.resource_path;actual["actual_atlas_region"]=[b.icon.region.position.x,b.icon.region.position.y,b.icon.region.size.x,b.icon.region.size.y]
		actual_icons[pair[0]]=actual
	var area:Rect2=map.area()
	return {"schema":"vc-r126-tactical-field-console/1","actual_mounted":root.get_meta("r126_native_field_skin","")=="vc-r126-tactical-field-console/1","actual_map_skin":map.get_meta("r126_field_atlas",false),"actual_map_area":[area.position.x,area.position.y,area.size.x,area.size.y],"actual_native_icons":actual_icons,"actual_layout_held_for_button":root.get_meta("r126_layout_held_for_actual_button",false),"actual_map_square":is_equal_approx(area.size.x,area.size.y),"actual_map_original":map==view.map_panel,"actual_commands_original":commands==view.r102_command,"r191_native_instrument_strip":r126_field_skin.top_receipt(self),"actual_raster_verified":false}
