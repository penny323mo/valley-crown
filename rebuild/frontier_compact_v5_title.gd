extends RefCounted
## One ordinary unified product launcher. Older actual slots are optional history.
var overlay:Control
var view
var launcher:Button
var regional_button:Button
var meandering_button:Button
var high_marches_button:Button
var civic_button:Button
var btns:Array[Button]=[]
func mount(v):
	view=v
	# Promote unified product into the actual existing primary New position.
	# Preserve old standard New's original pressed callback, moving only its
	# existing Button to the secondary row and labeling the compatibility path.
	var old:=v.title_screen.menu.find_child("TitleNewMatch",true,false) as Button
	var classic:=v.title_screen.menu.find_child("TitleClassic",true,false) as Button
	if old==null or classic==null or old.get_parent()!=v.title_screen.menu_col or not classic.get_parent() is HBoxContainer:
		push_error("Unified product primary menu donor missing");return
	var index:int=old.get_index()
	var col:VBoxContainer=v.title_screen.menu_col
	var secondary:=classic.get_parent() as HBoxContainer
	old.reparent(secondary,false)
	old.text="舊版戰場";old.custom_minimum_size=Vector2(170,88)
	old.add_theme_font_size_override("font_size",26)
	old.add_theme_color_override("font_color",Color("#eee1bc"))
	old.add_theme_color_override("font_hover_color",Color("#fff2ce"))
	old.add_theme_color_override("font_pressed_color",Color("#fff2ce"))
	old.add_theme_stylebox_override("normal",v.title_screen.skin(Color("#202c29"),Color("#887854")))
	old.add_theme_stylebox_override("hover",v.title_screen.skin(Color("#354840"),Color("#efdaa2")))
	old.add_theme_stylebox_override("pressed",v.title_screen.skin(Color("#41554a"),Color("#f0d5a1")))
	launcher=v.title_screen.action(col,"TitleCompactV5","城區攻防",show_selector,true,350.)
	col.move_child(launcher,index)
	v.title_screen.layout_menu.call_deferred()
func panel(heading:String,description:String)->Control:
	overlay=Control.new();overlay.name="CompactV5Selector";view.title_screen.menu.add_child(overlay)
	overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);overlay.mouse_filter=Control.MOUSE_FILTER_STOP
	var shade=ColorRect.new();shade.color=Color("#101818f0");overlay.add_child(shade);shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);shade.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var centre=Panel.new();overlay.add_child(centre);centre.set_anchors_preset(Control.PRESET_CENTER)
	centre.offset_left=-390;centre.offset_right=390;centre.offset_top=-238;centre.offset_bottom=238
	centre.add_theme_stylebox_override("panel",view.title_screen.skin(Color("#202d28"),Color("#bd9b61")))
	var title=view.title_screen.label(heading,36,Color("#f5e6c2"),true);centre.add_child(title);title.position=Vector2(24,16)
	var desc=view.title_screen.label(description,22,Color("#b6c4b7"));centre.add_child(desc);desc.name="SelectorDescription";desc.position=Vector2(24,70)
	return centre
func put(p:Control,id:String,label:String,callback:Callable,primary:bool,at:Vector2,dims:Vector2)->Button:
	var b:Button=view.title_screen.action(p,id,label,callback,primary,dims.x)
	b.position=at;b.size=dims;btns.append(b);return b
func show_selector():
	if not view.compact_v5_ui_enabled() or not view.title_active or view.transition_pending or is_instance_valid(overlay):return
	var p=panel("城區攻防","擴張領土 · 採集建造 · 攻陷敵方主城")
	for i:int in range(3):
		var count:int=[2,4,6][i];var x:=24.+float(i)*247.
		put(p,"CompactV5New%d"%count,"%d 人新局\n%d 對 %d"%[count,count>>1,count>>1],func():view.request_compact_v5_new(count),true,Vector2(x,140),Vector2(236,88))
		var hint:Dictionary=view.compact_v5_continue_hint(count)
		# Presence is only a transport-header hint, not a valid checkpoint.
		# Pressing the real action performs one complete typed decode.
		var b:=put(p,"CompactV5Continue%d"%count,"繼續 %d 人\n讀取時檢查"%count,func():view.request_compact_v5_continue(count,hint.get("sha","")),false,Vector2(x,241),Vector2(236,88));b.disabled=hint.is_empty()
	var host=view.get_parent()
	var regional_ok:bool=is_instance_valid(host) and host.has_method("offer_regional_product") and host.offer_regional_product(view,self)
	var river_ok:bool=regional_ok and host.has_method("offer_river_product") and host.offer_river_product(view,self)
	if regional_ok and host.has_method("offer_high_marches_product") and host.offer_high_marches_product(view,self):
		high_marches_button=put(p,"CompactV5HighMarchesProduct","大型戰場\n6 人",request_high_marches_choice,false,Vector2(580,16),Vector2(174,88))
	if regional_ok and host.has_method("offer_civic_product") and host.offer_civic_product(view,self):
		var desc:=p.get_node_or_null("SelectorDescription") as Label
		if is_instance_valid(desc):desc.position=Vector2(24,107)
		civic_button=put(p,"CompactV5CivicProduct","大型城區\n2/4/6 人",request_civic_choice,false,Vector2(396,16),Vector2(174,88))
	if river_ok:
		put(p,"CompactV5Back","返回",close_selector,false,Vector2(24,355),Vector2(174,88))
		regional_button=put(p,"CompactV5RegionalProduct","大地戰場\n加大地圖",request_regional_choice,false,Vector2(210,355),Vector2(174,88))
		meandering_button=put(p,"CompactV5MeanderingProduct","河道戰區\n標準對局",request_meandering_choice,false,Vector2(396,355),Vector2(174,88))
		if view.compact_v5_history_present():put(p,"CompactV5History","舊存檔",show_history,false,Vector2(582,355),Vector2(174,88))
	elif regional_ok:
		put(p,"CompactV5Back","返回",close_selector,false,Vector2(24,355),Vector2(236,88))
		regional_button=put(p,"CompactV5RegionalProduct","大地戰場\n加大地圖",request_regional_choice,false,Vector2(271,355),Vector2(236,88))
		if view.compact_v5_history_present():put(p,"CompactV5History","舊存檔",show_history,false,Vector2(518,355),Vector2(236,88))
	else:
		put(p,"CompactV5Back","返回",close_selector,false,Vector2(24,355),Vector2(360,88))
		if view.compact_v5_history_present():put(p,"CompactV5History","舊存檔",show_history,false,Vector2(396,355),Vector2(360,88))
func show_history():
	close_selector()
	var p=panel("舊存檔","沿用原本版本，不會轉換或覆蓋")
	for ver:int in [2,3,4]:
		for i:int in range(3):
			var count:int=[2,4,6][i];var meta:Dictionary=view.compact_history_descriptor(ver,count)
			var b:=put(p,"CompactHistory%dContinue%d"%[ver,count],"v%d · %d 人"%[ver,count],func():view.request_compact_history_continue(ver,count,meta.get("sha","")),false,Vector2(24.+i*247.,119.+(ver-2)*79.),Vector2(236,72));b.disabled=meta.is_empty()
	put(p,"CompactV5HistoryBack","返回",return_selector,false,Vector2(24,367),Vector2(732,76))
func return_selector():
	close_selector();show_selector()
func close_selector():
	regional_button=null
	meandering_button=null
	high_marches_button=null
	civic_button=null
	for b in btns:view.title_screen.buttons.erase(b)
	btns.clear()
	if is_instance_valid(overlay):overlay.hide();overlay.queue_free()
	overlay=null

func request_regional_choice():
	if not is_instance_valid(regional_button) or regional_button.disabled:return
	var host=view.get_parent()
	if is_instance_valid(host) and host.has_method("request_regional_product"):host.request_regional_product(view,self)

func request_meandering_choice():
	if not is_instance_valid(meandering_button) or meandering_button.disabled:return
	var host=view.get_parent()
	if is_instance_valid(host) and host.has_method("request_river_product"):host.request_river_product(view,self)

func request_high_marches_choice():
	if not is_instance_valid(high_marches_button) or high_marches_button.disabled:return
	var host=view.get_parent()
	if is_instance_valid(host) and host.has_method("request_high_marches_product"):host.request_high_marches_product(view,self)

func request_civic_choice():
	if not is_instance_valid(civic_button) or civic_button.disabled:return
	var host=view.get_parent()
	if is_instance_valid(host) and host.has_method("request_civic_product"):host.request_civic_product(view,self)
