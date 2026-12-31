extends "res://frontier_compact_v5_title.gd"
## Private V8 presentation only. Actual existing title diorama, actions,
## flow, slots, fees and exact old routes unchanged. No gameplay scene.
const Emblem=preload("res://frontier_v7_match_emblem.gd")
const GOLD:=Color("#c7aa72")
const IVORY:=Color("#f4e6c8")
const MUTED:=Color("#b5c2b4")
const GREEN:=Color("#26362d")
var masked_title:Array=[]
func frame(fill:Color,edge:Color,width:int=1)->StyleBoxFlat:
	var s:=StyleBoxFlat.new();s.bg_color=fill;s.border_color=edge;s.set_border_width_all(width)
	s.set_corner_radius_all(3)
	s.content_margin_left=12.;s.content_margin_right=12.;s.content_margin_top=4.;s.content_margin_bottom=4.
	return s
func text(p:Control,id:String,value:String,font:int,ink:Color,at:Vector2,dims:Vector2,center:bool=false,display:bool=false)->Label:
	var l:Label=view.title_screen.label(value,font,ink,display)
	l.name=id;l.position=at;l.size=dims
	l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER if center else HORIZONTAL_ALIGNMENT_LEFT
	l.mouse_filter=Control.MOUSE_FILTER_IGNORE
	l.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	p.add_child(l);return l
func rect(p:Control,at:Vector2,dims:Vector2,col:Color):
	var n:=ColorRect.new();n.color=col;n.position=at;n.size=dims;n.mouse_filter=Control.MOUSE_FILTER_IGNORE;p.add_child(n)
func icon(p:Control,id:String,path:String,at:Vector2,dims:Vector2):
	# Configure intrinsic sizing BEFORE installing a 128x128 texture.
	# If texture is assigned first, its original minimum expands this
	# control; changing expand_mode later does not shrink its current size.
	var t:=TextureRect.new();t.name=id
	t.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.mouse_filter=Control.MOUSE_FILTER_IGNORE;t.clip_contents=true
	p.add_child(t)
	t.texture=load(path) as Texture2D
	t.position=at;t.custom_minimum_size=Vector2.ZERO;t.size=dims
func hide_underlying_title():
	# Only suppress the old menu lettering while this modal is open. The
	# real authored 3D diorama remains rendered. No callback, input target
	# identity or save presence is changed; inherited modal blocks input.
	masked_title.clear()
	for c:Control in [view.title_screen.menu_col,view.title_screen.credits_button,view.title_screen.legacy_import_button]:
		if not is_instance_valid(c):continue
		masked_title.append([c,c.modulate])
		var hidden:=c.modulate;hidden.a=0.;c.modulate=hidden
func close_selector():
	super.close_selector()
	for row:Array in masked_title:
		if is_instance_valid(row[0]):row[0].modulate=row[1]
	masked_title.clear()
func card_style(b:Button,main:bool):
	b.add_theme_stylebox_override("normal",frame(Color("#26382d") if main else Color("#182622"),GOLD,2 if main else 1))
	b.add_theme_stylebox_override("hover",frame(Color("#385043") if main else Color("#314539"),Color("#f0d998"),2))
	b.add_theme_stylebox_override("pressed",frame(Color("#405649"),Color("#f5da95"),2))
	b.add_theme_stylebox_override("focus",frame(Color("#00000000"),Color("#f1deaf"),2))
	b.add_theme_stylebox_override("disabled",frame(Color("#172520"),Color("#647267"),1))
	for state:String in ["font_color","font_hover_color","font_pressed_color","font_focus_color"]:
		b.add_theme_color_override(state,IVORY)
	b.add_theme_color_override("font_disabled_color",Color("#a2b0a3"))
func mount(v):
	super.mount(v)
	if not is_instance_valid(launcher):return
	launcher.name="TitleCompactV8";launcher.text="城區攻防 v8"
	# Actual existing title controls retain callbacks and hitboxes. Replace
	# flat solid action treatment with framed dark command surface.
	card_style(launcher,true)
	launcher.add_theme_font_size_override("font_size",31)
	launcher.add_theme_color_override("font_color",GOLD.lightened(.28))
	var accent:=ColorRect.new();accent.color=GOLD;accent.mouse_filter=Control.MOUSE_FILTER_IGNORE;launcher.add_child(accent)
	accent.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
	accent.offset_left=0.;accent.offset_right=5.;accent.offset_top=2.;accent.offset_bottom=-2.
	launcher.tooltip_text="2、4、6 人｜攻城 AI"
	var secondary:=view.title_screen.menu.find_child("TitlePractice",true,false) as Button
	if is_instance_valid(secondary):
		for b:Node in secondary.get_parent().get_children():
			if b is Button:card_style(b,false)
	# Authoritative authored 3D background/camera untouched; preserves
	# original saved-menu low-memory allocation and real title lifecycle.
func show_selector():
	if not view.compact_v8_ui_enabled() or not view.title_active or view.transition_pending or is_instance_valid(overlay):return
	hide_underlying_title()
	overlay=Control.new();overlay.name="CompactV8Selector";view.title_screen.menu.add_child(overlay)
	overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);overlay.mouse_filter=Control.MOUSE_FILTER_STOP
	var shade:=ColorRect.new();shade.color=Color("#101a16dd");overlay.add_child(shade)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);shade.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var p:=Control.new();p.name="WarTableContent";overlay.add_child(p)
	p.set_anchors_preset(Control.PRESET_CENTER);p.offset_left=-450.;p.offset_right=450.;p.offset_top=-264.;p.offset_bottom=264.;p.mouse_filter=Control.MOUSE_FILTER_IGNORE
	# 900x528 logical composition fits actual 960x540 phone canvas.
	# All interactive controls >=76 logical height => >=44.9px at 568.
	var back:=put(p,"CompactV8Back","返回",close_selector,false,Vector2(0,4),Vector2(135,76))
	back.custom_minimum_size=Vector2(135,76);back.size=Vector2(135,76);card_style(back,false)
	back.add_theme_font_size_override("font_size",26)
	text(p,"WarTableTitle","選擇戰場",42,IVORY,Vector2(149,1),Vector2(602,52),true,true)
	text(p,"WarTableSubtitle","城區攻防 v8｜先建攻城工場",21,MUTED,Vector2(149,53),Vector2(602,31),true)
	text(p,"WarTableLegend","隊伍示意",20,MUTED,Vector2(765,6),Vector2(135,76),true)
	rect(p,Vector2(0,91),Vector2(900,1),GOLD.darkened(.3))
	for i:int in 3:
		var n:int=[2,4,6][i];var half:int=n>>1
		var x:=float(i)*306.
		var b:=put(p,"CompactV8New%d"%n,"",func():view.request_compact_v8_new(n),true,Vector2(x,104),Vector2(288,250))
		b.custom_minimum_size=Vector2(288,250);b.size=Vector2(288,250);card_style(b,true)
		b.tooltip_text="%d 人｜%d 對 %d｜開始新局"%[n,half,half]
		text(b,"MatchMode","%d 對 %d"%[half,half],43,IVORY,Vector2(12,8),Vector2(264,52),true,true)
		text(b,"MatchCount","%d 人戰場"%n,22,MUTED,Vector2(12,57),Vector2(264,31),true)
		var emblem:=Emblem.new();emblem.name="TeamSchematic";emblem.position=Vector2(55,87);emblem.size=Vector2(178,111);emblem.setup(n);b.add_child(emblem)
		rect(b,Vector2(13,201),Vector2(262,1),GOLD.darkened(.25))
		text(b,"MatchStart","開始新局",26,GOLD.lightened(.25),Vector2(12,206),Vector2(264,39),true)
		var hint:Dictionary=view.compact_v8_continue_hint(n)
		var resume_text:="未有存檔" if hint.is_empty() else "繼續 %d 人\n讀取時檢查"%n
		var c:=put(p,"CompactV8Continue%d"%n,resume_text,func():view.request_compact_v8_continue(n,hint.get("sha","")),false,Vector2(x,364),Vector2(288,80))
		c.custom_minimum_size=Vector2(288,80);c.size=Vector2(288,80);c.disabled=hint.is_empty();card_style(c,false)
		c.add_theme_font_size_override("font_size",22)
	# Actual existing portrait art, not decorative generated gameplay.
	# Rule statement unchanged: ordinary 40%, siege full 100%; no promise
	# additional difficulty tiers or multiplayer networking.
	var footer:=Panel.new();footer.name="FortifiedRuleStrip";p.add_child(footer)
	footer.position=Vector2(0,456);footer.size=Vector2(900,72);footer.mouse_filter=Control.MOUSE_FILTER_IGNORE;footer.clip_contents=true
	footer.add_theme_stylebox_override("panel",frame(Color("#16211e"),GOLD.darkened(.4)))
	icon(footer,"OrdinaryKeepPortrait","res://ui/portraits/spearman.png",Vector2(13,5),Vector2(57,62))
	text(footer,"OrdinaryKeepRule","普通兵攻主城 40%",24,IVORY,Vector2(76,4),Vector2(360,64))
	rect(footer,Vector2(449,10),Vector2(1,52),GOLD.darkened(.45))
	icon(footer,"SiegeKeepPortrait","res://ui/portraits/siege_crew.png",Vector2(466,5),Vector2(64,62))
	text(footer,"SiegeKeepRule","攻城兵 100%",24,IVORY,Vector2(542,4),Vector2(344,64))
