extends Control
## Future common native title modal. Actual rows come ONLY from immutable
## router admissions; no disabled placeholder or stale browser data.
var title_art
var owner_view:Node
var router:Node
var layout_box:VBoxContainer
var menu_body:VBoxContainer
var close_button:Button
var action_buttons:Array[Button]=[]
var busy:=false

func mount(title,view:Node,route:Node)->bool:
	if not is_instance_valid(title) or not is_instance_valid(view) or not is_instance_valid(route) or not view.title_active or view.transition_pending:return false
	var rows:Array=route.admitted_rows()
	if rows.size()<2:return false
	title_art=title
	owner_view=view
	router=route
	name="R121ActualModeSelector"
	mouse_filter=Control.MOUSE_FILTER_STOP
	title.add_child(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var cover:=ColorRect.new()
	cover.color=Color("#101b16f8")
	cover.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(cover)
	cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layout_box=VBoxContainer.new()
	add_child(layout_box)
	layout_box.add_theme_constant_override("separation",12)
	var top:=HBoxContainer.new()
	layout_box.add_child(top)
	var heading:=Label.new()
	title_art.locale.label(heading,"title")
	heading.text="選擇戰場"
	heading.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	top.add_child(heading)
	close_button=Button.new()
	title_art.locale.button(close_button)
	close_button.text="返回"
	top.add_child(close_button)
	close_button.pressed.connect(_close)
	var scroll:=ScrollContainer.new()
	scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	layout_box.add_child(scroll)
	menu_body=VBoxContainer.new()
	menu_body.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	menu_body.add_theme_constant_override("separation",10)
	scroll.add_child(menu_body)
	for row:Dictionary in rows:
		var b:=Button.new()
		b.name="R121ActualMode"+str(row.count)
		title_art.locale.button(b)
		b.text=row.label+"\n"+row.detail
		b.alignment=HORIZONTAL_ALIGNMENT_LEFT
		b.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		b.add_theme_stylebox_override("normal",title_art._button_style(Color("#40543f"),Color("#c3a46c")))
		b.add_theme_stylebox_override("hover",title_art._button_style(Color("#58694e"),Color("#f2d69d")))
		menu_body.add_child(b)
		action_buttons.append(b)
		b.pressed.connect(_choose.bind(int(row.count)))
	resized.connect(_layout)
	_layout.call_deferred()
	return true

func _layout():
	if not is_instance_valid(title_art) or not is_instance_valid(layout_box):return
	var area:Dictionary=title_art._safe_logical()
	var safe:Rect2=area.rect
	var minimum:float=maxf(48.,44./float(area.px_per_logical))
	var margin:float=minf(12.,safe.size.x*.03)
	layout_box.position=safe.position+Vector2(margin,margin)
	layout_box.size=Vector2(maxf(1.,safe.size.x-margin*2.),maxf(1.,safe.size.y-margin*2.))
	close_button.custom_minimum_size=Vector2(maxf(minimum,90.),minimum)
	for b:Button in action_buttons:
		b.custom_minimum_size=Vector2(0.,maxf(minimum*1.6,80.))

func _choose(count:int):
	if busy or not is_instance_valid(owner_view) or not is_instance_valid(router):return
	busy=true
	# Actual router only consumes one explicit current native title choice.
	if router.request_mode(count,owner_view):
		for b:Button in action_buttons:b.disabled=true
		close_button.disabled=true
		if count==4:_close_after_native_request()
		return
	busy=false

func _close_after_native_request():
	queue_free()

func route_failed():
	busy=false
	for b:Button in action_buttons:b.disabled=false
	close_button.disabled=false

func _close():
	if not busy:queue_free()
