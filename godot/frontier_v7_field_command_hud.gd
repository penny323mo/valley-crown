extends RefCounted
## V7-only restrained field command surfaces. No model, signal, camera,
## ownership, fog, action or cost logic. Existing real controls are retained.
const GOLD:=Color("#c8ad73")
const IVORY:=Color("#f2e5cb")
const MUTED:=Color("#bcc8bf")
static func active(v)->bool:
	return v.compact_v7_slot_active() and v.r109_command_folio()
static func style(role:String,margins:Vector4)->StyleBoxFlat:
	var fill:=Color("#202d28");var edge:=Color("#756b54");var width:=1
	match role:
		"frame":fill=Color("#141f1b");edge=Color("#847352")
		"resource":fill=Color("#1b2923");edge=Color("#86734f")
		"side":fill=Color("#18251f");edge=Color("#a08355")
		"active":fill=Color("#51432d");edge=GOLD;width=2
		"hover":fill=Color("#35483b");edge=Color("#cdb47e")
		"pressed":fill=Color("#3e503e");edge=Color("#e2c38a")
		"disabled":fill=Color("#202824");edge=Color("#46534c")
		"deck":fill=Color.TRANSPARENT;edge=Color.TRANSPARENT;width=0
	var s:=StyleBoxFlat.new();s.bg_color=fill;s.border_color=edge;s.set_border_width_all(width);s.set_corner_radius_all(4)
	s.content_margin_left=margins.x;s.content_margin_top=margins.y;s.content_margin_right=margins.z;s.content_margin_bottom=margins.w
	if role!="deck":
		s.shadow_color=Color("#00000050");s.shadow_size=2;s.shadow_offset=Vector2(0,2)
	return s
static func tile(role:String="normal")->StyleBoxFlat:
	return style(role,Vector4(3.,1.,3.,1.) if role=="resource" else Vector4(12.,5.,12.,5.))
static func frame()->StyleBoxFlat:return style("frame",Vector4(12.,5.,12.,5.))
static func adapted(role:String,prior:StyleBox)->StyleBoxFlat:
	return style(role,Vector4(prior.get_content_margin(SIDE_LEFT),prior.get_content_margin(SIDE_TOP),prior.get_content_margin(SIDE_RIGHT),prior.get_content_margin(SIDE_BOTTOM)))
static func deck()->StyleBoxFlat:
	return style("deck",Vector4(4.,0.,4.,0.))
static func decorate(b:Button):
	for state:String in ["normal","hover","pressed","disabled"]:b.add_theme_stylebox_override(state,tile(state))
	b.add_theme_color_override("font_color",IVORY)
	b.add_theme_color_override("font_hover_color",Color("#fff8e9"))
	b.add_theme_color_override("font_pressed_color",GOLD.lightened(.35))
	b.add_theme_color_override("font_disabled_color",Color("#a7b5ab"))
# Dedicated three real resource cards; exactly same existing resource_values
# labels are registered in bank order. No new polling/amount model.
static func resource(v,parent:Control,kind:int):
	var tile_node:=PanelContainer.new();tile_node.name="ResourceLedger%d"%kind
	tile_node.custom_minimum_size=Vector2(120.,64.);tile_node.mouse_filter=Control.MOUSE_FILTER_IGNORE
	tile_node.add_theme_stylebox_override("panel",style("resource",Vector4(5,2,5,2)));parent.add_child(tile_node)
	var pair:=VBoxContainer.new();pair.mouse_filter=Control.MOUSE_FILTER_IGNORE;pair.add_theme_constant_override("separation",0);tile_node.add_child(pair)
	var heading:=HBoxContainer.new();heading.mouse_filter=Control.MOUSE_FILTER_IGNORE;heading.alignment=BoxContainer.ALIGNMENT_CENTER
	heading.add_theme_constant_override("separation",5);pair.add_child(heading)
	var icon:=TextureRect.new();icon.name="ResourceSymbol";icon.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED;icon.custom_minimum_size=Vector2(24,22)
	icon.mouse_filter=Control.MOUSE_FILTER_IGNORE;icon.texture=v.command_resource_symbol(kind)
	var tone:Color=[Color("#e6c98b"),Color("#d5ad83"),Color("#abc9d3")][kind]
	icon.modulate=tone;heading.add_child(icon)
	var descriptor:=Label.new();descriptor.name="ResourceName";v.locale.label(descriptor)
	descriptor.text=["糧食","木材","鐵礦"][kind];descriptor.add_theme_font_size_override("font_size",18)
	descriptor.add_theme_color_override("font_color",MUTED);descriptor.mouse_filter=Control.MOUSE_FILTER_IGNORE;heading.add_child(descriptor)
	var value:=Label.new();value.name="ResourceAmount";v.locale.label(value)
	value.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;value.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	value.add_theme_font_size_override("font_size",31);value.add_theme_color_override("font_color",tone)
	value.mouse_filter=Control.MOUSE_FILTER_IGNORE;pair.add_child(value);v.resource_values.append(value)
static func resource_value(value:Label,amount:int):
	var content:=str(amount)
	if value.text!=content:value.text=content
	var size:=31 if content.length()<=4 else (26 if content.length()<=6 else 22)
	if value.get_theme_font_size("font_size")!=size:value.add_theme_font_size_override("font_size",size)
