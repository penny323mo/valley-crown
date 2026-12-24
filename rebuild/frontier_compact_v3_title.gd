extends RefCounted
## Explicit v3 route, independent of old v1/v2 saves and selectors.
var overlay:Control
var view
var launcher:Button
var selector_buttons:Array[Button]=[]

func mount(v):
	view=v
	launcher=v.title_screen.action(v.title_screen.menu,"TitleCompactV3","城區攻防" if v.compact_v3_product_entry_enabled() else "城區攻防 v3",show_selector,false,236.)
	launcher.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	launcher.offset_left=-260.;launcher.offset_right=-24.
	launcher.offset_top=18.;launcher.offset_bottom=94.
	launcher.custom_minimum_size=Vector2(236,76)

func show_selector():
	if not view.compact_v3_ui_enabled() or not view.title_active or view.transition_pending or is_instance_valid(overlay):return
	overlay=Control.new();overlay.name="CompactV3Selector";view.title_screen.menu.add_child(overlay)
	overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	overlay.mouse_filter=Control.MOUSE_FILTER_STOP
	var shade=ColorRect.new();shade.color=Color("#101818f0");overlay.add_child(shade);shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);shade.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var centre=Panel.new();overlay.add_child(centre);centre.set_anchors_preset(Control.PRESET_CENTER)
	centre.offset_left=-330;centre.offset_right=330;centre.offset_top=-238;centre.offset_bottom=238
	centre.add_theme_stylebox_override("panel",view.title_screen.skin(Color("#202d28"),Color("#bd9b61")))
	var heading=view.title_screen.label("城區攻防" if view.compact_v3_product_entry_enabled() else "城區攻防 v3",36,Color("#f5e6c2"),true);centre.add_child(heading);heading.position=Vector2(24,16)
	var desc=view.title_screen.label("林場經濟 · 王國征服 · 分開存檔" if view.compact_v3_product_entry_enabled() else "AI 林場 · 分開存檔",22,Color("#b6c4b7"));centre.add_child(desc);desc.position=Vector2(24,70)
	for i in range(3):
		var count=[2,4,6][i]
		var x=24.+float(i)*207.
		var new_label:String="%d 人新局"%count
		if view.compact_v3_product_entry_enabled():new_label+="\n%d 對 %d"%[count>>1,count>>1]
		var fresh=view.title_screen.action(centre,"CompactV3New%d"%count,new_label,func():view.request_compact_v3_new(count),true,196.)
		fresh.position=Vector2(x,140);fresh.size=Vector2(196,88);selector_buttons.append(fresh)
		var meta=view.compact_v3_descriptor(count)
		var read=view.title_screen.action(centre,"CompactV3Continue%d"%count,"繼續 %d 人"%count,func():view.request_compact_v3_continue(count,meta.get("sha","")),false,196.)
		read.position=Vector2(x,242);read.size=Vector2(196,88);read.disabled=meta.is_empty();selector_buttons.append(read)
	var back=view.title_screen.action(centre,"CompactV3Back","返回",close_selector,false,612.)
	back.position=Vector2(24,355);back.size=Vector2(612,88);selector_buttons.append(back)

func close_selector():
	for b in selector_buttons:view.title_screen.buttons.erase(b)
	selector_buttons.clear()
	if is_instance_valid(overlay):overlay.hide();overlay.queue_free()
	overlay=null
