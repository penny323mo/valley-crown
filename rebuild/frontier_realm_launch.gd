extends Node
## Product entry. Direct FrontierTeamView scene remains the explicit legacy
## compatibility path; title never calls a simulated game setup.
const Team=preload("res://frontier_team_view.tscn")
const Locale=preload("res://frontier_locale.gd")
var match_view:Node3D
var rotate_layer:CanvasLayer
var rotate_root:Control
var rotate_label:Label
var blocked:=false
var locale=Locale.new()

func _ready():
	var args:=OS.get_cmdline_user_args()
	if args==PackedStringArray(["--compact-v9-openlands-pocket-preview-ui"]):
		# Exact explicit fresh route only; never select old save or silently
		# fall back to another mode if its independently qualified scene fails.
		var wide:=load("res://frontier_v9_pocket_architecture_preview.tscn") as PackedScene
		if wide==null:
			push_error("Openlands private preview unavailable")
			return
		match_view=wide.instantiate()
		match_view.boot_title=false
	elif args==PackedStringArray(["--pocket-flag-save-lab"]):
		# Explicit saved Openlands route; keep the independently qualified
		# exact sole SaveScope argument and its typed pocket slot. The
		# earlier Openlands no-save route and all six older shells stay
		# distinct. A missing scene does not silently fall back.
		var saved:=load("res://frontier_v9_pocket_title_hero_parent_exit_preview.tscn") as PackedScene
		if saved==null:
			push_error("Openlands saved preview unavailable")
			return
		match_view=saved.instantiate()
		match_view.boot_title=false
	elif args==PackedStringArray(["--pocket-guarded-save-r018"]):
		# Same real Openlands product menu, new explicitly identified
		# guarded economy controller and independent storage.
		var guarded:=load("res://frontier_v9_pocket_guarded_title.tscn") as PackedScene
		if guarded==null:
			push_error("Openlands guarded save route unavailable")
			return
		match_view=guarded.instantiate()
		match_view.boot_title=false
	elif args==PackedStringArray(["--pocket-bounded-haul-save-v1"]):
		# Separate bounded follow-up economy policy, exact own typed slots.
		# No legacy or previous Openlands save may be selected by this route.
		var bounded:=load("res://frontier_v9_pocket_bounded_haul_title.tscn") as PackedScene
		if bounded==null:
			push_error("Openlands bounded supply route unavailable")
			return
		match_view=bounded.instantiate()
		match_view.boot_title=false
	elif args==PackedStringArray(["--pocket-opening-ready-save-v1"]):
		var ready:=load("res://frontier_v9_pocket_opening_ready_title.tscn") as PackedScene
		if ready==null:
			push_error("Openlands standard opening route unavailable")
			return
		match_view=ready.instantiate()
		match_view.boot_title=false
	elif args==PackedStringArray(["--pocket-outer-settlement-save-v1"]):
		var outer:=load("res://frontier_outer_settlement_title.tscn") as PackedScene
		if outer==null:
			push_error("Outer settlement route unavailable")
			return
		match_view=outer.instantiate()
		match_view.boot_title=false
	else:
		match_view=Team.instantiate()
		match_view.boot_title=not "--legacy-classic" in OS.get_cmdline_user_args()
	add_child(match_view)
	create_rotate_overlay()
	get_viewport().size_changed.connect(check_orientation)
	check_orientation()

func create_rotate_overlay():
	rotate_layer=CanvasLayer.new()
	rotate_layer.name="LandscapeOrientationGuide"
	rotate_layer.layer=100
	add_child(rotate_layer)
	rotate_root=Control.new()
	rotate_layer.add_child(rotate_root)
	rotate_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	rotate_root.mouse_filter=Control.MOUSE_FILTER_STOP
	var base:=ColorRect.new()
	base.color=Color("#10201ce8")
	rotate_root.add_child(base)
	base.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	base.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var card:=PanelContainer.new()
	var style:=StyleBoxFlat.new()
	style.bg_color=Color("#20352f")
	style.border_color=Color("#c6af7a")
	style.set_border_width_all(3)
	style.set_corner_radius_all(18)
	style.content_margin_left=36
	style.content_margin_right=36
	style.content_margin_top=46
	style.content_margin_bottom=46
	card.add_theme_stylebox_override("panel",style)
	rotate_root.add_child(card)
	card.set_anchors_preset(Control.PRESET_CENTER)
	card.offset_left=-382
	card.offset_right=382
	card.offset_top=-265
	card.offset_bottom=265
	card.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var column:=VBoxContainer.new()
	card.add_child(column)
	column.alignment=BoxContainer.ALIGNMENT_CENTER
	column.add_theme_constant_override("separation",22)
	column.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var device:=Control.new()
	device.custom_minimum_size=Vector2(0,116)
	device.mouse_filter=Control.MOUSE_FILTER_IGNORE
	column.add_child(device)
	var phone:=Panel.new()
	var outline:=StyleBoxFlat.new()
	outline.bg_color=Color("#142520")
	outline.border_color=Color("#d1b477")
	outline.set_border_width_all(5)
	outline.set_corner_radius_all(15)
	phone.add_theme_stylebox_override("panel",outline)
	device.add_child(phone)
	phone.set_anchors_preset(Control.PRESET_CENTER)
	phone.offset_left=-116
	phone.offset_right=116
	phone.offset_top=-56
	phone.offset_bottom=56
	phone.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var line:=ColorRect.new()
	line.color=Color("#c6af7a")
	phone.add_child(line)
	line.set_anchors_preset(Control.PRESET_CENTER_RIGHT)
	line.offset_left=-19;line.offset_right=-14;line.offset_top=-16;line.offset_bottom=16
	line.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_rotate_label(column,"VALLEY CROWN",30,Color("#d1b477"))
	add_rotate_label(column,"橫向遊玩",65,Color("#f5e6c2"),true)
	add_rotate_label(column,"請將手機轉為橫向",45,Color("#f0e4c5"))
	add_rotate_label(column,"完整戰場及操作區",34,Color("#bbcbbf"))
	rotate_label=add_rotate_label(column,"",32,Color("#bbcbbf"))
	rotate_root.hide()

func add_rotate_label(parent:Control,text:String,sz:int,c:Color,display:bool=false)->Label:
	var l:=Label.new()
	l.text=text
	locale.label(l,"title" if display else "body")
	l.add_theme_font_size_override("font_size",sz)
	l.add_theme_color_override("font_color",c)
	l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	l.mouse_filter=Control.MOUSE_FILTER_IGNORE
	parent.add_child(l)
	return l

func check_orientation():
	var size:=get_viewport().get_visible_rect().size
	var vertical:=size.x>0 and size.y>size.x
	if vertical==blocked:return
	blocked=vertical
	match_view.orientation_suspended=vertical
	rotate_root.visible=vertical
	if vertical:
		match_view.touch.reset()
		if is_instance_valid(match_view.selection_box):match_view.selection_box.hide()
		# Manual pause and save feedback are never overwritten. A running
		# qualified Realm remains paused on return, requiring explicit resume.
		var has_round:bool=not match_view.title_active and match_view.sim.winner<0
		rotate_label.text="戰局暫停" if has_round else "轉向後開始"
		if has_round and is_instance_valid(match_view.pause_ui) and not match_view.match_paused:
			match_view.set_match_paused(true,true)

func _input(event:InputEvent):
	if blocked and (event is InputEventMouse or event is InputEventScreenTouch or event is InputEventScreenDrag or event is InputEventKey or event is InputEventJoypadButton or event is InputEventJoypadMotion):
		get_viewport().set_input_as_handled()
