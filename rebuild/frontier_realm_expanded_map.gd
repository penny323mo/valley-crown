extends Control
## One player-visible modal view of the existing tactical-map raster/marks.
## It owns no simulation, sight, or resource data.
const TacticalMap=preload("res://frontier_team_minimap.gd")
signal requested(ground:Vector2)
signal dismissed
signal pause_requested
var map:Control
var exit_button:Button
var pause_button:Button
var legend:Control
var selected_label:Label

func mount(parent:Control,source:Control,locale:RefCounted):
	name="ExpandedTacticalMap"
	parent.add_child(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_STOP
	var shade:=ColorRect.new()
	shade.color=Color("#101717d9")
	add_child(shade);shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var panel:=Panel.new()
	add_child(panel);panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.offset_left=-450;panel.offset_right=450;panel.offset_top=-252;panel.offset_bottom=252
	panel.add_theme_stylebox_override("panel",source.back())
	panel.mouse_filter=Control.MOUSE_FILTER_IGNORE
	map=TacticalMap.new()
	map.name="ExpandedMap"
	map.expanded_style=true
	map.set_realm_style(true,source.realm_hex)
	map.set_ironwork(source.ironwork_style)
	map.set_frame(source.bounds)
	map.caption_font=locale.body
	panel.add_child(map)
	map.position=Vector2(12,12);map.size=Vector2(598,480)
	map.destination_requested.connect(func(ground:Vector2):requested.emit(ground))
	legend=Control.new();legend.mouse_filter=Control.MOUSE_FILTER_IGNORE
	panel.add_child(legend);legend.position=Vector2(625,20);legend.size=Vector2(250,450)
	add_label(locale,"戰術圖",Vector2(0,0),30,Color("#f5d9a2"))
	add_label(locale,"點地圖移動",Vector2(0,42),21,Color("#d1c7b3"))
	# The map uses the actual same icon drawing for the right-hand legend.
	var symbols:=TacticalMap.new()
	symbols.name="FacilityLegend";symbols.legend_only=true;symbols.caption_font=locale.body;symbols.show_watchtower_legend=source.show_watchtower_legend
	legend.add_child(symbols);symbols.position=Vector2(0,84);symbols.size=Vector2(246,200)
	symbols.mouse_filter=Control.MOUSE_FILTER_IGNORE
	selected_label=add_label(locale,"已選 0",Vector2(0,295),23,Color("#eaf5ac"))
	add_label(locale,"對局進行中",Vector2(0,330),18,Color("#b4c7b2"))
	exit_button=Button.new();exit_button.name="ExpandedMapReturn";locale.button(exit_button)
	exit_button.text="返回";exit_button.add_theme_font_size_override("font_size",27)
	exit_button.add_theme_stylebox_override("normal",source.back())
	exit_button.custom_minimum_size=Vector2(119,76)
	legend.add_child(exit_button);exit_button.position=Vector2(127,370);exit_button.size=Vector2(119,76)
	exit_button.pressed.connect(func():dismissed.emit())
	pause_button=Button.new();pause_button.name="ExpandedMapPause";locale.button(pause_button)
	pause_button.text="暫停";pause_button.add_theme_font_size_override("font_size",27)
	pause_button.add_theme_stylebox_override("normal",source.back())
	pause_button.custom_minimum_size=Vector2(119,76)
	legend.add_child(pause_button);pause_button.position=Vector2(0,370);pause_button.size=Vector2(119,76)
	pause_button.pressed.connect(func():pause_requested.emit())
	hide()

func add_label(locale:RefCounted,value:String,at:Vector2,font_size:int,tint:Color)->Label:
	var node:=Label.new()
	locale.label(node);node.text=value
	node.position=at;node.add_theme_font_size_override("font_size",font_size)
	node.add_theme_color_override("font_color",tint)
	node.mouse_filter=Control.MOUSE_FILTER_IGNORE
	legend.add_child(node)
	return node

func sync(source:Control):
	if not visible:return
	map.texture_map=source.texture_map
	map.queue_redraw()
	map.update_marks(source.marks,source.focus,source.visible_box)
	var count:int=source.marks.filter(func(mark):return mark.kind=="unit" and mark.get("selected",false)).size()
	selected_label.text="已選 %d"%count
