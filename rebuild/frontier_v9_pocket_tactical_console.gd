extends RefCounted
## Scoped tactical UI geometry and materials; physical pixels translated to
## actual viewport logical space. No game, input, fog, camera or save writes.
const INK:=Color("#161916")
const GOLD:=Color("#b8a075")
const IVORY:=Color("#f2e5c9")
const MUTED:=Color("#bac5bb")
const STONE=preload("res://art/strongholds/stone-keep-compound_ashlar.jpg")
static func flat(fill:Color,edge:Color,margin:float=2.,weight:int=1)->StyleBoxFlat:
	var s:=StyleBoxFlat.new()
	s.bg_color=fill;s.border_color=edge;s.set_border_width_all(weight);s.set_corner_radius_all(3)
	s.content_margin_left=margin;s.content_margin_right=margin;s.content_margin_top=margin;s.content_margin_bottom=margin
	return s
static func crust(parent:Control,name_:String)->Panel:
	var shell:=Panel.new();shell.name=name_;shell.mouse_filter=Control.MOUSE_FILTER_IGNORE;parent.add_child(shell)
	shell.add_theme_stylebox_override("panel",flat(INK,GOLD,0.,2))
	var t:=TextureRect.new();t.name="AuthenticAshlarTexture";t.texture=STONE;t.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;t.stretch_mode=TextureRect.STRETCH_SCALE
	t.modulate=Color(.23,.24,.21,.44);t.mouse_filter=Control.MOUSE_FILTER_IGNORE;shell.add_child(t);t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);t.offset_left=3.;t.offset_right=-3.;t.offset_top=3.;t.offset_bottom=-3.
	return shell
static func place(c:Control,r:Rect2):
	c.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	c.position=r.position;c.size=r.size
static func text_label(l:Label,font_px:float,scale:Vector2,color:Color=IVORY):
	l.add_theme_font_size_override("font_size",maxi(16,roundi(font_px/scale.y)));l.add_theme_color_override("font_color",color)
	l.mouse_filter=Control.MOUSE_FILTER_IGNORE
static func control(b:Button,at:Vector2,scale:Vector2,active:bool=false):
	if not is_instance_valid(b):return
	b.custom_minimum_size=at
	b.add_theme_font_size_override("font_size",maxi(17,roundi(13./scale.y)))
	b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	b.add_theme_color_override("font_color",IVORY);b.add_theme_color_override("font_disabled_color",Color("#a3aaa3"))
	var edge:=GOLD if active else Color("#6f6654")
	var fill:=Color("#57482f") if active else Color("#252b24")
	b.add_theme_stylebox_override("normal",flat(fill,edge,3.,2 if active else 1))
	b.add_theme_stylebox_override("hover",flat(fill.lightened(.15),GOLD,3.,2))
	b.add_theme_stylebox_override("pressed",flat(fill.lightened(.20),GOLD,3.,2))
	b.add_theme_stylebox_override("disabled",flat(Color("#1d221f"),Color("#50584e"),3.))
static func safe_area(v:Node)->Rect2:
	var viewport:Viewport=v.get_viewport();var bounds:Rect2=viewport.get_visible_rect()
	var scale:Vector2=viewport.get_stretch_transform().get_scale().abs()
	if scale.x<=0. or scale.y<=0.:return Rect2()
	var inset:=Vector2(8./scale.x,8./scale.y)
	var safe:=Rect2(bounds.position+inset,bounds.size-inset*2.)
	if DisplayServer.get_name()!="headless" and OS.get_name() in ["iOS","Android"]:
		var native:=DisplayServer.get_display_safe_area()
		var inv:Transform2D=viewport.get_screen_transform().affine_inverse()
		var a:Vector2=inv*Vector2(native.position);var z:Vector2=inv*Vector2(native.end)
		var real:=Rect2(a,z-a)
		if real.has_area() and safe.intersects(real):safe=safe.intersection(real)
	return safe
static func layout(v:Node)->Dictionary:
	var scale:Vector2=v.get_viewport().get_stretch_transform().get_scale().abs()
	var safe:=safe_area(v)
	# Exact scoped Regional Product Web only: use measured browser CSS
	# pixels for battle-console dimensions, never change world projection.
	# Old/native routes execute the exact existing scale/safe calculations.
	if v.has_method("regional_css_battle_metrics"):
		var measured:Dictionary=v.regional_css_battle_metrics()
		if measured.get("mode","")=="web-css-pending":return {}
		if measured.get("mode","")=="web-css":
			if not measured.get("ok",false):return {}
			scale=measured.scale
			var bounds:Rect2=measured.logical_bounds
			var inset:=Vector2(8./scale.x,8./scale.y)
			safe=Rect2(bounds.position+inset,bounds.size-inset*2.)
	if not safe.has_area():return {}
	var w:=safe.size.x*scale.x;var h:=safe.size.y*scale.y
	# These are actual physical minima. A smaller/portrait viewport retains
	# original full legacy layout until a measured landscape range exists.
	if w<515. or h<275.:return {}
	var wide:=w>=740.;var gap:=4.
	# Only the exact new bounded child opts in. All other view plans retain
	# the original dictionary, geometry and control hierarchy.
	var mature:bool=v.has_method("bounded_battle_console_v2") and v.bounded_battle_console_v2()
	var bank_w:=clampf(floorf(w*(.148 if wide else .127)),66.,112.)
	var nav_w:=maxf(44.,floorf(w*(.066 if wide else .080)))
	var status_w:=w-3.*bank_w-4.*nav_w-7.*gap
	if status_w<100.:return {}
	var top_h:=62. if wide else 50.
	var map_w:=136. if wide else 100.;var map_h:=106. if wide else 84.
	var info_w:=204. if wide else 130.
	if mature:
		map_w=144. if wide else 108.;map_h=112. if wide else 88.
		info_w=230. if wide else 164.
	var deck_w:=w-map_w-info_w-12.
	if deck_w<(256. if mature else 292.):return {}
	var cards:=4 if wide else 3
	var header:=Rect2(safe.position,Vector2(w,top_h)/scale)
	var footer_y:=safe.end.y
	var map_rect:=Rect2(Vector2(safe.position.x,footer_y-map_h/scale.y),Vector2(map_w,map_h)/scale)
	var info_h:=98. if wide else 84. if mature else 72.
	if not mature:info_h=88. if wide else 72.
	var info_rect:=Rect2(Vector2(map_rect.end.x+6./scale.x,footer_y-info_h/scale.y),Vector2(info_w,info_h)/scale)
	var deck_h:=149.
	var deck:=Rect2(Vector2(info_rect.end.x+6./scale.x,footer_y-deck_h/scale.y),Vector2(deck_w,deck_h)/scale)
	var central:=Rect2(Vector2(safe.position.x+(map_w+8.)/scale.x,header.end.y+2./scale.y),Vector2(w-map_w-16.,(deck.position.y-header.end.y)*scale.y-4.)/scale)
	if central.size.x*scale.x<180. or central.size.y*scale.y<100.:return {}
	var slots:Array[Rect2]=[];var x:=0.
	for pw:float in [bank_w,bank_w,bank_w,status_w,nav_w,nav_w,nav_w,nav_w]:
		slots.append(Rect2(safe.position+Vector2(x,0.)/scale,Vector2(pw,top_h)/scale));x+=pw+gap
	var result:Dictionary={"safe":safe,"scale":scale,"header":header,"slots":slots,"map":map_rect,"info":info_rect,"deck":deck,"central":central,"cards":cards,"wide":wide}
	if mature:result["battle_console_v2"]=true
	return result

static func action_card(b:Button,dimensions:Vector2,scale:Vector2):
	# Explicit physical rows: actual donor portrait, caption, actual price.
	# Same Button and price-node/deficit markers, not an imitation.
	var pic:=b.get_node_or_null("ArtPortrait") as TextureRect
	var price:=b.get_node_or_null("CommandPrice") as HBoxContainer
	var pictured:=is_instance_valid(pic) and pic.visible and pic.texture!=null
	var priced:=is_instance_valid(price) and price.visible
	b.custom_minimum_size=dimensions
	b.add_theme_font_size_override("font_size",maxi(16,roundi(13./scale.y)))
	b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	if pictured:
		pic.set_anchors_preset(Control.PRESET_CENTER_TOP)
		pic.offset_left=-26./scale.x;pic.offset_right=26./scale.x
		pic.offset_top=2./scale.y;pic.offset_bottom=32./scale.y
		pic.mouse_filter=Control.MOUSE_FILTER_IGNORE
	if is_instance_valid(price):
		price.offset_top=-21./scale.y;price.offset_bottom=-2./scale.y
		for label:Node in price.find_children("*","Label",true,false):
			text_label(label,12.,scale,IVORY)
		for symbol:Node in price.find_children("*","TextureRect",true,false):
			symbol.custom_minimum_size=Vector2(12.,13.)/scale
	for state:String in ["normal","hover","pressed","disabled"]:
		var fill:=Color("#263129");var edge:=Color("#837353")
		if state=="hover":fill=Color("#384537");edge=GOLD
		elif state=="pressed":fill=Color("#544630");edge=GOLD
		elif state=="disabled":fill=Color("#1d221f");edge=Color("#535b51")
		var skin:=flat(fill,edge,2.)
		skin.content_margin_top=(34. if pictured else 3.)/scale.y
		skin.content_margin_bottom=(22. if priced else 3.)/scale.y
		b.add_theme_stylebox_override(state,skin)
