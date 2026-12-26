extends Node
## Product entry. Direct FrontierTeamView scene remains the explicit legacy
## compatibility path; title never calls a simulated game setup.
const Team=preload("res://frontier_team_view.tscn")
const RoyalRoute=preload("res://frontier_v10_regional_royal_product_route_gate.gd")
const RegionalRoute=preload("res://frontier_v10_regional_product_route_gate.gd")
const MeanderingRoute=preload("res://frontier_v12_meandering_product_route_gate.gd")
const HighMarchesRoute=preload("res://frontier_v13_high_marches_product_route_gate.gd")
const CivicRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const CrossroadsRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const HighMarchesFrontierRoute=preload("res://frontier_v13_high_marches_frontier_settlement_product_route_gate.gd")
const Locale=preload("res://frontier_locale.gd")
const WebEntryTitleBridge=preload("res://frontier_v23_crossroads_entry_title_bridge.gd")
var _web_entry_title_bridge
var _web_entry_title_checked:=false
var _web_entry_title_mount_frames:=0
var match_view:Node3D
var rotate_layer:CanvasLayer
var rotate_root:Control
var rotate_label:Label
var blocked:=false
var locale=Locale.new()
var _regional_product_transition:=false
var _regional_product_ticket:RefCounted
var _regional_product_active_ticket:RefCounted
var _meandering_product_transition:=false
var _meandering_product_ticket:RefCounted
var _meandering_product_active_ticket:RefCounted
var _high_marches_product_transition:=false
var _high_marches_product_ticket:RefCounted
var _high_marches_product_active_ticket:RefCounted
var _civic_product_transition:=false
var _crossroads_route_pending:=false
var _civic_product_ticket:RefCounted
var _civic_product_active_ticket:RefCounted
var _high_marches_frontier_product_transition:=false
var _high_marches_frontier_product_ticket:RefCounted
var _high_marches_frontier_product_active_ticket:RefCounted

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
	elif args==PackedStringArray([HighMarchesFrontierRoute.ARG]):
		var frontier:=load("res://frontier_v13_high_marches_frontier_settlement_product_title.tscn") as PackedScene
		if frontier==null:
			push_error("High Marches frontier product route unavailable")
			return
		match_view=frontier.instantiate()
		match_view.boot_title=false
	elif args==PackedStringArray([HighMarchesRoute.ARG]):
		var marches:=load("res://frontier_v13_high_marches_product_title.tscn") as PackedScene
		if marches==null:
			push_error("High Marches product route unavailable")
			return
		match_view=marches.instantiate()
		match_view.boot_title=false
	elif args==PackedStringArray([RoyalRoute.ARG]):
		var royal:=load("res://frontier_v10_regional_royal_product_title.tscn") as PackedScene
		if royal==null:
			push_error("Regional Royal product route unavailable")
			return
		match_view=royal.instantiate()
		match_view.boot_title=false
	elif args==PackedStringArray([RegionalRoute.ARG]):
		var regional:=load("res://frontier_v10_regional_product_title.tscn") as PackedScene
		if regional==null:
			push_error("Regional product route unavailable")
			return
		match_view=regional.instantiate()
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
	_queue_web_entry_title_mount()

func _queue_web_entry_title_mount():
	if not OS.has_feature("web") or _web_entry_title_checked or _web_entry_title_bridge!=null or blocked:return
	_web_entry_title_mount_frames=4
	if not get_tree().process_frame.is_connected(_try_web_entry_title_mount):
		get_tree().process_frame.connect(_try_web_entry_title_mount,CONNECT_ONE_SHOT)
func _try_web_entry_title_mount():
	if _web_entry_title_checked or _web_entry_title_bridge!=null or blocked:return
	_web_entry_title_mount_frames-=1
	var candidate=WebEntryTitleBridge.new(self)
	var st:String=candidate.state()
	if st in ["primary","map_selector","civic_title"] and not candidate._rows(st).is_empty():
		_web_entry_title_checked=true
		if candidate.mount_web():_web_entry_title_bridge=candidate
		return
	if _web_entry_title_mount_frames>0 and is_inside_tree() and not get_tree().process_frame.is_connected(_try_web_entry_title_mount):
		get_tree().process_frame.connect(_try_web_entry_title_mount,CONNECT_ONE_SHOT)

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
	if not is_instance_valid(match_view):return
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
	else:
		_queue_web_entry_title_mount()
		if match_view.has_method("_queue_web_title_bridge_mount"):match_view._queue_web_title_bridge_mount()

func _input(event:InputEvent):
	if blocked and (event is InputEventMouse or event is InputEventScreenTouch or event is InputEventScreenDrag or event is InputEventKey or event is InputEventJoypadButton or event is InputEventJoypadMotion):
		get_viewport().set_input_as_handled()

# Existing no-args primary Compact V5 selector only. No compatibility
# lobby or explicit mode gets this extra product route.
func offer_regional_product(v,selector)->bool:
	return OS.get_cmdline_user_args().is_empty() and not blocked and not _regional_product_transition and is_instance_valid(v) and is_same(match_view,v) and v.get_script()!=null and v.get_script().resource_path=="res://frontier_team_view.gd" and v.title_active and not v.transition_pending and v.compact_v5_ui_enabled() and is_same(v.compact_v5_title,selector) and is_instance_valid(selector.overlay)
func request_regional_product(v,selector)->void:
	if not offer_regional_product(v,selector) or not is_instance_valid(selector.regional_button) or selector.regional_button.disabled or not selector.regional_button.is_visible_in_tree():return
	_regional_product_transition=true;_regional_product_ticket=RefCounted.new();v.transition_pending=true;selector.regional_button.disabled=true
	_finish_regional_product.call_deferred(v,selector,_regional_product_ticket)
func _cancel_regional_product(v,selector,ticket:RefCounted)->void:
	if not is_same(ticket,_regional_product_ticket):return
	_regional_product_transition=false;_regional_product_ticket=null
	if is_instance_valid(v) and is_same(match_view,v):
		v.transition_pending=false
		if is_same(v.compact_v5_title,selector) and is_instance_valid(selector.regional_button):selector.regional_button.disabled=false
func _finish_regional_product(v,selector,ticket:RefCounted)->void:
	if not _regional_product_transition or not is_same(ticket,_regional_product_ticket) or not is_instance_valid(v) or not is_same(match_view,v) or not v.title_active or not v.transition_pending or not is_same(v.compact_v5_title,selector) or not is_instance_valid(selector.overlay) or blocked:
		_cancel_regional_product(v,selector,ticket);return
	var scene:=load("res://frontier_v10_regional_royal_product_title.tscn") as PackedScene
	if scene==null:
		_cancel_regional_product(v,selector,ticket);return
	var next:=scene.instantiate() as Node3D
	if next==null or next.get_script()==null or next.get_script().resource_path!=RoyalRoute.PRODUCT:
		if is_instance_valid(next):next.queue_free()
		_cancel_regional_product(v,selector,ticket);return
	# Bind exact pending view before its _ready creates scoped controls.
	match_view=next
	if not RoyalRoute.bind(self,next,ticket,0):
		match_view=v;next.queue_free();_cancel_regional_product(v,selector,ticket);return
	_regional_product_active_ticket=ticket
	selector.close_selector();v.set_process(false);remove_child(v);v.queue_free()
	next.boot_title=false;add_child(next);next.orientation_suspended=blocked;check_orientation()
	_regional_product_transition=false;_regional_product_ticket=null
func request_regional_product_return(v)->void:
	if _regional_product_transition or not _regional_any_active(v) or not is_same(v,match_view) or not v.title_active or v.transition_pending or v.pocket_busy or not v.hero_route_pending.is_empty() or blocked:return
	_regional_product_transition=true;_regional_product_ticket=RefCounted.new();v.transition_pending=true
	_finish_regional_product_return.call_deferred(v,_regional_product_ticket)
func _finish_regional_product_return(v,ticket:RefCounted)->void:
	if not _regional_product_transition or not is_same(ticket,_regional_product_ticket) or not _regional_any_active(v) or not is_same(v,match_view) or not v.title_active or not v.transition_pending or v.pocket_busy or not v.hero_route_pending.is_empty() or blocked:
		if is_same(ticket,_regional_product_ticket):
			_regional_product_transition=false;_regional_product_ticket=null
			if is_instance_valid(v) and is_same(v,match_view):v.transition_pending=false
		return
	_regional_product_active_ticket=null
	RegionalRoute.clear(self,v);RoyalRoute.clear(self,v);v.set_process(false);remove_child(v);v.queue_free()
	match_view=Team.instantiate();match_view.boot_title=true;add_child(match_view);match_view.orientation_suspended=blocked;check_orientation()
	_regional_product_transition=false;_regional_product_ticket=null
	if not blocked and match_view.title_active and match_view.compact_v5_title!=null:match_view.compact_v5_title.show_selector()
func offer_river_product(v,selector)->bool:
	return OS.get_cmdline_user_args().is_empty() and not blocked and not _meandering_product_transition and not _regional_product_transition and is_instance_valid(v) and is_same(match_view,v) and v.get_script()!=null and v.get_script().resource_path=="res://frontier_team_view.gd" and v.title_active and not v.transition_pending and v.compact_v5_ui_enabled() and is_same(v.compact_v5_title,selector) and is_instance_valid(selector.overlay)
func request_river_product(v,selector)->void:
	if not offer_river_product(v,selector) or not is_instance_valid(selector.meandering_button) or selector.meandering_button.disabled or not selector.meandering_button.is_visible_in_tree():return
	_meandering_product_transition=true;_meandering_product_ticket=RefCounted.new();v.transition_pending=true;selector.meandering_button.disabled=true
	_finish_river_product.call_deferred(v,selector,_meandering_product_ticket)
func _cancel_river_product(v,selector,ticket:RefCounted)->void:
	if not is_same(ticket,_meandering_product_ticket):return
	_meandering_product_transition=false;_meandering_product_ticket=null
	if is_instance_valid(v) and is_same(match_view,v):
		v.transition_pending=false
		if is_same(v.compact_v5_title,selector) and is_instance_valid(selector.meandering_button):selector.meandering_button.disabled=false
func _finish_river_product(v,selector,ticket:RefCounted)->void:
	if not _meandering_product_transition or not is_same(ticket,_meandering_product_ticket) or not is_instance_valid(v) or not is_same(match_view,v) or not v.title_active or not v.transition_pending or not is_same(v.compact_v5_title,selector) or not is_instance_valid(selector.overlay) or blocked:
		_cancel_river_product(v,selector,ticket);return
	var scene:=load("res://frontier_v12_meandering_product_title.tscn") as PackedScene
	if scene==null:
		_cancel_river_product(v,selector,ticket);return
	var next:=scene.instantiate() as Node3D
	if next==null or next.get_script()==null or next.get_script().resource_path!=MeanderingRoute.PRODUCT:
		if is_instance_valid(next):next.queue_free()
		_cancel_river_product(v,selector,ticket);return
	# Bind exact pending view before its _ready creates scoped controls.
	match_view=next
	if not MeanderingRoute.bind(self,next,ticket,0):
		match_view=v;next.queue_free();_cancel_river_product(v,selector,ticket);return
	_meandering_product_active_ticket=ticket
	selector.close_selector();v.set_process(false);remove_child(v);v.queue_free()
	next.boot_title=false;add_child(next);next.orientation_suspended=blocked;check_orientation()
	_meandering_product_transition=false;_meandering_product_ticket=null
func request_meandering_product_return(v)->void:
	if _meandering_product_transition or not MeanderingRoute.ordinary_active_for(v) or not is_same(v,match_view) or not v.title_active or v.transition_pending or v.pocket_busy or not v.hero_route_pending.is_empty() or blocked:return
	_meandering_product_transition=true;_meandering_product_ticket=RefCounted.new();v.transition_pending=true
	_finish_meandering_product_return.call_deferred(v,_meandering_product_ticket)
func _finish_meandering_product_return(v,ticket:RefCounted)->void:
	if not _meandering_product_transition or not is_same(ticket,_meandering_product_ticket) or not MeanderingRoute.ordinary_active_for(v) or not is_same(v,match_view) or not v.title_active or not v.transition_pending or v.pocket_busy or not v.hero_route_pending.is_empty() or blocked:
		if is_same(ticket,_meandering_product_ticket):
			_meandering_product_transition=false;_meandering_product_ticket=null
			if is_instance_valid(v) and is_same(v,match_view):v.transition_pending=false
		return
	_meandering_product_active_ticket=null
	MeanderingRoute.clear(self,v);v.set_process(false);remove_child(v);v.queue_free()
	match_view=Team.instantiate();match_view.boot_title=true;add_child(match_view);match_view.orientation_suspended=blocked;check_orientation()
	_meandering_product_transition=false;_meandering_product_ticket=null
	if not blocked and match_view.title_active and match_view.compact_v5_title!=null:match_view.compact_v5_title.show_selector()
func offer_high_marches_product(v,selector)->bool:
	return OS.get_cmdline_user_args().is_empty() and not blocked and not _high_marches_product_transition and not _regional_product_transition and not _meandering_product_transition and is_instance_valid(v) and is_same(match_view,v) and v.get_script()!=null and v.get_script().resource_path=="res://frontier_team_view.gd" and v.title_active and not v.transition_pending and v.compact_v5_ui_enabled() and is_same(v.compact_v5_title,selector) and is_instance_valid(selector.overlay)
func request_high_marches_product(v,selector)->void:
	if not offer_high_marches_product(v,selector) or not is_instance_valid(selector.high_marches_button) or selector.high_marches_button.disabled or not selector.high_marches_button.is_visible_in_tree():return
	_high_marches_product_transition=true;_high_marches_product_ticket=RefCounted.new();v.transition_pending=true;selector.high_marches_button.disabled=true
	_finish_high_marches_product.call_deferred(v,selector,_high_marches_product_ticket)
func _cancel_high_marches_product(v,selector,ticket:RefCounted)->void:
	if not is_same(ticket,_high_marches_product_ticket):return
	_high_marches_product_transition=false;_high_marches_product_ticket=null
	if is_instance_valid(v) and is_same(match_view,v):
		v.transition_pending=false
		if is_same(v.compact_v5_title,selector) and is_instance_valid(selector.high_marches_button):selector.high_marches_button.disabled=false
func _finish_high_marches_product(v,selector,ticket:RefCounted)->void:
	if not _high_marches_product_transition or not is_same(ticket,_high_marches_product_ticket) or not is_instance_valid(v) or not is_same(match_view,v) or not v.title_active or not v.transition_pending or not is_same(v.compact_v5_title,selector) or not is_instance_valid(selector.overlay) or blocked:
		_cancel_high_marches_product(v,selector,ticket);return
	var scene:=load("res://frontier_v13_high_marches_product_title.tscn") as PackedScene
	if scene==null:
		_cancel_high_marches_product(v,selector,ticket);return
	var next:=scene.instantiate() as Node3D
	if next==null or next.get_script()==null or next.get_script().resource_path!=HighMarchesRoute.PRODUCT or next.scene_file_path!="res://frontier_v13_high_marches_product_title.tscn":
		if is_instance_valid(next):next.queue_free()
		_cancel_high_marches_product(v,selector,ticket);return
	# Bind exact pending view before its _ready creates scoped controls.
	match_view=next
	if not HighMarchesRoute.bind(self,next,ticket,0):
		match_view=v;next.queue_free();_cancel_high_marches_product(v,selector,ticket);return
	_high_marches_product_active_ticket=ticket
	selector.close_selector();v.set_process(false);remove_child(v);v.queue_free()
	next.boot_title=false;add_child(next);next.orientation_suspended=blocked;check_orientation()
	_high_marches_product_transition=false;_high_marches_product_ticket=null
func request_high_marches_product_return(v)->void:
	if _high_marches_product_transition or not HighMarchesRoute.ordinary_active_for(v) or not is_same(v,match_view) or not v.title_active or v.transition_pending or v.pocket_busy or not v.hero_route_pending.is_empty() or blocked:return
	_high_marches_product_transition=true;_high_marches_product_ticket=RefCounted.new();v.transition_pending=true
	_finish_high_marches_product_return.call_deferred(v,_high_marches_product_ticket)
func _finish_high_marches_product_return(v,ticket:RefCounted)->void:
	if not _high_marches_product_transition or not is_same(ticket,_high_marches_product_ticket) or not HighMarchesRoute.ordinary_active_for(v) or not is_same(v,match_view) or not v.title_active or not v.transition_pending or v.pocket_busy or not v.hero_route_pending.is_empty() or blocked:
		if is_same(ticket,_high_marches_product_ticket):
			_high_marches_product_transition=false;_high_marches_product_ticket=null
			if is_instance_valid(v) and is_same(v,match_view):v.transition_pending=false
		return
	_high_marches_product_active_ticket=null
	HighMarchesRoute.clear(self,v);v.set_process(false);remove_child(v);v.queue_free()
	match_view=Team.instantiate();match_view.boot_title=true;add_child(match_view);match_view.orientation_suspended=blocked;check_orientation()
	_high_marches_product_transition=false;_high_marches_product_ticket=null
	if not blocked and match_view.title_active and match_view.compact_v5_title!=null:match_view.compact_v5_title.show_selector()
func offer_civic_product(v,selector)->bool:
	return OS.get_cmdline_user_args().is_empty() and not blocked and not _civic_product_transition and not _regional_product_transition and not _meandering_product_transition and not _high_marches_product_transition and not _high_marches_frontier_product_transition and is_instance_valid(v) and is_same(match_view,v) and v.get_script()!=null and v.get_script().resource_path=="res://frontier_team_view.gd" and v.title_active and not v.transition_pending and v.compact_v5_ui_enabled() and is_same(v.compact_v5_title,selector) and is_instance_valid(selector.overlay)
func request_civic_product(v,selector)->void:
	if not offer_civic_product(v,selector) or not is_instance_valid(selector.civic_button) or selector.civic_button.disabled or not selector.civic_button.is_visible_in_tree():return
	_civic_product_transition=true;_civic_product_ticket=RefCounted.new();v.transition_pending=true;selector.civic_button.disabled=true
	_finish_civic_product.call_deferred(v,selector,_civic_product_ticket)
func _cancel_civic_product(v,selector,ticket:RefCounted)->void:
	if not is_same(ticket,_civic_product_ticket):return
	_civic_product_transition=false;_civic_product_ticket=null
	if is_instance_valid(v) and is_same(match_view,v):
		v.transition_pending=false
		if is_same(v.compact_v5_title,selector) and is_instance_valid(selector.civic_button):selector.civic_button.disabled=false
func _finish_civic_product(v,selector,ticket:RefCounted)->void:
	if not _civic_product_transition or not is_same(ticket,_civic_product_ticket) or not is_instance_valid(v) or not is_same(match_view,v) or not v.title_active or not v.transition_pending or not is_same(v.compact_v5_title,selector) or not is_instance_valid(selector.overlay) or blocked:
		_cancel_civic_product(v,selector,ticket);return
	var scene:=load("res://frontier_v14_civic_product_title.tscn") as PackedScene
	if scene==null:
		_cancel_civic_product(v,selector,ticket);return
	var next:=scene.instantiate() as Node3D
	if next==null or next.get_script()==null or next.get_script().resource_path!=CivicRoute.PRODUCT or next.scene_file_path!="res://frontier_v14_civic_product_title.tscn":
		if is_instance_valid(next):next.queue_free()
		_cancel_civic_product(v,selector,ticket);return
	# Bind exact pending view before its _ready creates scoped controls.
	match_view=next
	if not CivicRoute.bind(self,next,ticket,0):
		match_view=v;next.queue_free();_cancel_civic_product(v,selector,ticket);return
	_civic_product_active_ticket=ticket
	selector.close_selector();v.set_process(false);remove_child(v);v.queue_free()
	next.boot_title=false;add_child(next);next.orientation_suspended=blocked;check_orientation()
	_civic_product_transition=false;_civic_product_ticket=null
func request_civic_product_return(v)->void:
	if _civic_product_transition or not CivicRoute.ordinary_active_for(v) or not is_same(v,match_view) or not v.title_active or v.transition_pending or v.pocket_busy or not v.hero_route_pending.is_empty() or blocked:return
	_civic_product_transition=true;_civic_product_ticket=RefCounted.new();v.transition_pending=true
	_finish_civic_product_return.call_deferred(v,_civic_product_ticket)
func _finish_civic_product_return(v,ticket:RefCounted)->void:
	if not _civic_product_transition or not is_same(ticket,_civic_product_ticket) or not CivicRoute.ordinary_active_for(v) or not is_same(v,match_view) or not v.title_active or not v.transition_pending or v.pocket_busy or not v.hero_route_pending.is_empty() or blocked:
		if is_same(ticket,_civic_product_ticket):
			_civic_product_transition=false;_civic_product_ticket=null
			if is_instance_valid(v) and is_same(v,match_view):v.transition_pending=false
		return
	_civic_product_active_ticket=null
	CivicRoute.clear(self,v);v.set_process(false);remove_child(v);v.queue_free()
	match_view=Team.instantiate();match_view.boot_title=true;add_child(match_view);match_view.orientation_suspended=blocked;check_orientation()
	_civic_product_transition=false;_civic_product_ticket=null
	if not blocked and match_view.title_active and match_view.compact_v5_title!=null:match_view.compact_v5_title.show_selector()

func _crossroads_source(v,button)->bool:
	return OS.get_cmdline_user_args().is_empty() and not blocked and is_instance_valid(v) and is_same(match_view,v) and CivicRoute.ordinary_active_for(v) and v.get_script()!=null and v.get_script().resource_path==CivicRoute.PRODUCT and v.title_active and not v.pocket_busy and v.hero_route_pending.is_empty() and is_instance_valid(button) and button is Button and is_same(v.find_child("OpenCrossroads",true,false),button) and button.is_visible_in_tree()
func request_crossroads_product(v,button)->void:
	if _civic_product_transition or _crossroads_route_pending or not _crossroads_source(v,button) or v.transition_pending or button.disabled:return
	_civic_product_transition=true;_crossroads_route_pending=true
	_civic_product_ticket=RefCounted.new();v.transition_pending=true;button.disabled=true
	_finish_crossroads_product.call_deferred(v,button,_civic_product_ticket)
func _cancel_crossroads_product(v,button,ticket:RefCounted)->void:
	if not is_same(ticket,_civic_product_ticket):return
	_civic_product_transition=false;_crossroads_route_pending=false;_civic_product_ticket=null
	if is_instance_valid(v) and is_same(match_view,v):
		v.transition_pending=false
		if is_instance_valid(button) and is_same(v.find_child("OpenCrossroads",true,false),button):button.disabled=false
func _finish_crossroads_product(v,button,ticket:RefCounted)->void:
	if not _civic_product_transition or not _crossroads_route_pending or not is_same(ticket,_civic_product_ticket) or not _crossroads_source(v,button) or not v.transition_pending or not button.disabled:
		_cancel_crossroads_product(v,button,ticket);return
	var scene:=load("res://frontier_v15_civic_crossroads_product_title.tscn") as PackedScene
	if scene==null:_cancel_crossroads_product(v,button,ticket);return
	var next:=scene.instantiate() as Node3D
	if next==null or next.get_script()==null or next.get_script().resource_path!=CrossroadsRoute.PRODUCT or next.scene_file_path!="res://frontier_v15_civic_crossroads_product_title.tscn":
		if is_instance_valid(next):next.queue_free()
		_cancel_crossroads_product(v,button,ticket);return
	match_view=next
	if not CrossroadsRoute.bind(self,next,ticket,0):
		match_view=v;next.queue_free();_cancel_crossroads_product(v,button,ticket);return
	CivicRoute.clear(self,v)
	_civic_product_active_ticket=ticket
	v.set_process(false);remove_child(v);v.queue_free()
	next.boot_title=false;add_child(next);next.orientation_suspended=blocked;check_orientation()
	_civic_product_transition=false;_crossroads_route_pending=false;_civic_product_ticket=null
func request_crossroads_product_return(v)->void:
	if _civic_product_transition or _crossroads_route_pending or not CrossroadsRoute.ordinary_active_for(v) or not is_same(v,match_view) or not v.title_active or v.transition_pending or v.pocket_busy or not v.hero_route_pending.is_empty() or blocked:return
	_civic_product_transition=true;_civic_product_ticket=RefCounted.new();v.transition_pending=true
	_finish_crossroads_product_return.call_deferred(v,_civic_product_ticket)
func _finish_crossroads_product_return(v,ticket:RefCounted)->void:
	if not _civic_product_transition or _crossroads_route_pending or not is_same(ticket,_civic_product_ticket) or not CrossroadsRoute.ordinary_active_for(v) or not is_same(v,match_view) or not v.title_active or not v.transition_pending or v.pocket_busy or not v.hero_route_pending.is_empty() or blocked:
		if is_same(ticket,_civic_product_ticket):
			_civic_product_transition=false;_civic_product_ticket=null
			if is_instance_valid(v) and is_same(match_view,v):v.transition_pending=false
		return
	_civic_product_active_ticket=null
	CrossroadsRoute.clear(self,v);v.set_process(false);remove_child(v);v.queue_free()
	match_view=Team.instantiate();match_view.boot_title=true;add_child(match_view);match_view.orientation_suspended=blocked;check_orientation()
	_civic_product_transition=false;_civic_product_ticket=null
	if not blocked and match_view.title_active and match_view.compact_v5_title!=null:match_view.compact_v5_title.show_selector()

func _exit_tree():
	if is_inside_tree() and get_tree().process_frame.is_connected(_try_web_entry_title_mount):get_tree().process_frame.disconnect(_try_web_entry_title_mount)
	if _web_entry_title_bridge!=null:_web_entry_title_bridge.dispose()
	_web_entry_title_bridge=null
	_crossroads_route_pending=false
	CrossroadsRoute.clear(self,match_view)
	_regional_product_active_ticket=null
	RegionalRoute.clear(self,match_view)
	RoyalRoute.clear(self,match_view)
	_meandering_product_active_ticket=null
	MeanderingRoute.clear(self,match_view)
	_high_marches_product_active_ticket=null
	HighMarchesRoute.clear(self,match_view)
	_high_marches_frontier_product_active_ticket=null
	HighMarchesFrontierRoute.clear(self,match_view)
	_civic_product_active_ticket=null
	CivicRoute.clear(self,match_view)

func _regional_any_active(v)->bool:return RegionalRoute.ordinary_active_for(v) or RoyalRoute.ordinary_active_for(v)

## Only the real ordinary V4 Regional title exposes a legacy V3 menu.
## Do not read or deserialize V3 saves while V4 scene has authority.
func request_regional_legacy(v)->void:
	if _regional_product_transition or not RoyalRoute.ordinary_active_for(v) or not is_same(v,match_view) or not v.title_active or v.transition_pending or v.pocket_busy or not v.hero_route_pending.is_empty() or blocked:return
	_regional_product_transition=true;_regional_product_ticket=RefCounted.new();v.transition_pending=true
	_finish_regional_legacy.call_deferred(v,_regional_product_ticket)
func _finish_regional_legacy(v,ticket:RefCounted)->void:
	if not _regional_product_transition or not is_same(ticket,_regional_product_ticket) or not RoyalRoute.ordinary_active_for(v) or not is_same(v,match_view) or not v.title_active or not v.transition_pending or v.pocket_busy or not v.hero_route_pending.is_empty() or blocked:
		if is_same(ticket,_regional_product_ticket):
			_regional_product_transition=false;_regional_product_ticket=null
			if is_instance_valid(v) and is_same(match_view,v):v.transition_pending=false
		return
	var scene:=load("res://frontier_v10_regional_product_title.tscn") as PackedScene
	var next:Node3D=scene.instantiate() as Node3D if scene!=null else null
	if next==null or next.get_script()==null or next.get_script().resource_path!=RegionalRoute.PRODUCT:
		if is_instance_valid(next):next.queue_free()
		_regional_product_transition=false;_regional_product_ticket=null;v.transition_pending=false;return
	match_view=next
	if not RegionalRoute.bind(self,next,ticket,0):
		match_view=v;next.queue_free();_regional_product_transition=false;_regional_product_ticket=null;v.transition_pending=false;return
	RoyalRoute.clear(self,v)
	_regional_product_active_ticket=ticket
	v.set_process(false);remove_child(v);v.queue_free()
	next.boot_title=false;add_child(next);next.orientation_suspended=blocked;check_orientation()
	_regional_product_transition=false;_regional_product_ticket=null

# Independent V2/V3 titles. Only a current ordinary title may request a swap.
func request_high_marches_frontier_product(v)->void:
	_request_marches_title_swap(v,true)
func request_high_marches_frontier_product_return(v)->void:
	_request_marches_title_swap(v,false)
func _marches_title_swap_source(v,to_frontier:bool)->bool:
	if not OS.get_cmdline_user_args().is_empty() or blocked or not is_instance_valid(v) or not is_same(match_view,v) or not v.title_active or v.orientation_suspended or v.pocket_busy or not v.hero_route_pending.is_empty():return false
	return HighMarchesRoute.ordinary_active_for(v) if to_frontier else HighMarchesFrontierRoute.ordinary_active_for(v)
func _request_marches_title_swap(v,to_frontier:bool)->void:
	if _high_marches_product_transition or _high_marches_frontier_product_transition or _regional_product_transition or _meandering_product_transition or not _marches_title_swap_source(v,to_frontier) or v.transition_pending:return
	var b:=v.find_child("FrontierSettlementTitle" if to_frontier else "RegionalBackToMaps",true,false) as Button
	if not is_instance_valid(b) or b.disabled or not b.is_visible_in_tree():return
	var ticket:=RefCounted.new()
	_high_marches_product_transition=true;_high_marches_frontier_product_transition=true
	_high_marches_product_ticket=ticket;_high_marches_frontier_product_ticket=ticket
	v.transition_pending=true;b.disabled=true
	_finish_marches_title_swap.call_deferred(v,to_frontier,ticket)
func _finish_marches_title_swap(v,to_frontier:bool,ticket:RefCounted)->void:
	if not is_same(ticket,_high_marches_product_ticket) or not is_same(ticket,_high_marches_frontier_product_ticket):return
	if not _high_marches_product_transition or not _high_marches_frontier_product_transition or not _marches_title_swap_source(v,to_frontier) or not v.transition_pending:
		_cancel_marches_title_swap(v,to_frontier,ticket);return
	var b:=v.find_child("FrontierSettlementTitle" if to_frontier else "RegionalBackToMaps",true,false) as Button
	if not is_instance_valid(b) or not b.disabled or not b.is_visible_in_tree():
		_cancel_marches_title_swap(v,to_frontier,ticket);return
	var path:String="res://frontier_v13_high_marches_frontier_settlement_product_title.tscn" if to_frontier else "res://frontier_v13_high_marches_product_title.tscn"
	var product:String=HighMarchesFrontierRoute.PRODUCT if to_frontier else HighMarchesRoute.PRODUCT
	var scene:=load(path) as PackedScene
	if scene==null:
		_cancel_marches_title_swap(v,to_frontier,ticket);return
	var next:=scene.instantiate() as Node3D
	if next==null or next.get_script()==null or next.get_script().resource_path!=product or next.scene_file_path!=path:
		if is_instance_valid(next):next.queue_free()
		_cancel_marches_title_swap(v,to_frontier,ticket);return
	match_view=next
	var bound:bool=HighMarchesFrontierRoute.bind(self,next,ticket,0) if to_frontier else HighMarchesRoute.bind(self,next,ticket,0)
	if not bound:
		match_view=v;next.queue_free();_cancel_marches_title_swap(v,to_frontier,ticket);return
	if to_frontier:
		_high_marches_product_active_ticket=null;HighMarchesRoute.clear(self,v)
		_high_marches_frontier_product_active_ticket=ticket
	else:
		_high_marches_frontier_product_active_ticket=null;HighMarchesFrontierRoute.clear(self,v)
		_high_marches_product_active_ticket=ticket
	v.set_process(false);remove_child(v);v.queue_free()
	next.boot_title=false;add_child(next);next.orientation_suspended=blocked;check_orientation()
	_high_marches_product_transition=false;_high_marches_frontier_product_transition=false
	_high_marches_product_ticket=null;_high_marches_frontier_product_ticket=null
func _cancel_marches_title_swap(v,to_frontier:bool,ticket:RefCounted)->void:
	if not is_same(ticket,_high_marches_product_ticket) or not is_same(ticket,_high_marches_frontier_product_ticket):return
	_high_marches_product_transition=false;_high_marches_frontier_product_transition=false
	_high_marches_product_ticket=null;_high_marches_frontier_product_ticket=null
	if is_instance_valid(v) and is_same(match_view,v):
		v.transition_pending=false
		var b:=v.find_child("FrontierSettlementTitle" if to_frontier else "RegionalBackToMaps",true,false) as Button
		if is_instance_valid(b):b.disabled=false
