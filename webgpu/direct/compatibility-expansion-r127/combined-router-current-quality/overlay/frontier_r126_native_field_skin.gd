extends RefCounted
## Exact existing R70 native controls only. Field-console visual materials
## and icon presentation; no new controls, signals, input or game rules.
const ATLAS=preload("res://ui/folios/command-folio-atlas.png")
const VILLAGER=Rect2(404,259,88,122)
const BRASS=Color("#b8a17a")
const IVORY=Color("#efe3c6")
var icons:Dictionary={}
func plate(fill:Color,edge:Color,margins:Vector4,shadow:=true)->StyleBoxFlat:
	var s:=StyleBoxFlat.new()
	s.bg_color=fill;s.border_color=edge
	s.set_corner_radius_all(3)
	s.border_width_top=2;s.border_width_bottom=3;s.border_width_left=1;s.border_width_right=1
	s.content_margin_left=margins.x;s.content_margin_top=margins.y;s.content_margin_right=margins.z;s.content_margin_bottom=margins.w
	s.shadow_size=3 if shadow else 0;s.shadow_color=Color("#18211c70");s.shadow_offset=Vector2(0,2)
	return s
func _svg_glyph(key:String)->Texture2D:
	if icons.has(key):return icons[key]
	var p:Dictionary={
		"home":"<path d='M5 27V13h5V8h5v5h10V8h5v5h5v14h-8v-9H13v9z' fill='none' stroke='#e9d7a7' stroke-width='2.5' stroke-linejoin='round'/><path d='M4 30h32' stroke='#b5a17b' stroke-width='2.5'/>",
		"menu":"<path d='M5 8h30v23H5z' fill='none' stroke='#e9d7a7' stroke-width='2.3'/><path d='M9 14h22M9 20h16M9 26h19' stroke='#e9d7a7' stroke-width='2.3' stroke-linecap='round'/>",
		"pause":"<path d='M11 7h6v26h-6zM23 7h6v26h-6z' fill='#e9d7a7'/>",
		"map":"<path d='M5 10l10-5 10 5 10-5v25l-10 5-10-5-10 5zM15 5v25M25 10v25' fill='none' stroke='#e9d7a7' stroke-width='2.2' stroke-linejoin='round'/>",
		"deck":"<path d='M5 6h12v12H5zM23 6h12v12H23zM5 24h12v12H5zM23 24h12v12H23z' fill='#cdbb91'/><path d='M8 9h6v6H8zM26 9h6v6h-6zM8 27h6v6H8zM26 27h6v6h-6z' fill='#354b40'/>",
		"close":"<path d='M7 25l13-13 13 13' fill='none' stroke='#e9d7a7' stroke-width='3.8' stroke-linecap='round' stroke-linejoin='round'/>"}
	if not p.has(key):return null
	var img:=Image.new()
	if img.load_svg_from_string("<svg xmlns='http://www.w3.org/2000/svg' width='40' height='40' viewBox='0 0 40 40'>"+str(p[key])+"</svg>")!=OK:return null
	var tex:=ImageTexture.create_from_image(img);icons[key]=tex;return tex
func _villager()->Texture2D:
	if icons.has("villager"):return icons.villager
	var t:=AtlasTexture.new();t.atlas=ATLAS;t.region=VILLAGER
	icons["villager"]=t;return t
func button(b:Button,key:String,title:String,accent:Color=BRASS):
	if not is_instance_valid(b):return
	b.text=title
	b.icon=_villager() if key=="villager" else _svg_glyph(key)
	b.expand_icon=true;b.add_theme_constant_override("icon_max_width",25)
	b.add_theme_constant_override("h_separation",5)
	b.add_theme_color_override("font_color",IVORY)
	b.add_theme_color_override("font_hover_color",Color("#fff3d1"))
	b.add_theme_color_override("font_pressed_color",Color("#fff0bf"))
	b.add_theme_color_override("font_disabled_color",Color("#8d9589"))
	b.add_theme_stylebox_override("normal",plate(Color("#35483eea"),accent,Vector4(6,4,6,4),false))
	b.add_theme_stylebox_override("hover",plate(Color("#465d4bed"),Color("#e4cb99"),Vector4(6,4,6,4),false))
	b.add_theme_stylebox_override("pressed",plate(Color("#68754fe9"),Color("#f2d8a0"),Vector4(6,4,6,4),false))
	b.add_theme_stylebox_override("disabled",plate(Color("#303c35d9"),Color("#6c7567"),Vector4(6,4,6,4),false))
func apply(h,v,tiles:Array):
	h.header.add_theme_stylebox_override("panel",plate(Color("#293e35ee"),BRASS,Vector4(4,2,4,2)))
	h.status_dock.add_theme_stylebox_override("panel",plate(Color("#293e35ee"),BRASS,Vector4(5,2,5,2)))
	h.nav.add_theme_stylebox_override("panel",plate(Color("#293e35ee"),BRASS,Vector4(3,2,3,2)))
	h.commands.add_theme_stylebox_override("panel",plate(Color("#293c33ec"),BRASS,Vector4(4,3,4,3)))
	h.feedback.add_theme_stylebox_override("panel",plate(Color("#314439e3"),Color("#a39778"),Vector4(7,3,7,3)))
	var colors:Array=[Color("#d6b067"),Color("#b58d63"),Color("#93b8c6")]
	for i:int in tiles.size():
		var row:Array=tiles[i];var tile:PanelContainer=row[0];var heading:HBoxContainer=row[2];var value:Label=row[3];var legend:Label=row[4];var icon:TextureRect=row[5]
		var rail:=plate(Color("#384b40e0"),colors[i],Vector4(6,2,6,2),false)
		rail.border_width_left=3;rail.border_width_right=0;rail.border_width_top=0;rail.border_width_bottom=0
		tile.add_theme_stylebox_override("panel",rail)
		heading.add_theme_constant_override("separation",5)
		icon.custom_minimum_size=Vector2(26,26)
		legend.add_theme_font_size_override("font_size",14)
		legend.add_theme_color_override("font_color",Color("#e1d9c1"))
		value.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
		value.custom_minimum_size.x=44.
		value.add_theme_font_size_override("font_size",27)
		value.add_theme_color_override("font_color",colors[i].lightened(.28))
	h.ledger.add_theme_constant_override("separation",3)
	v.realm_hud_title.add_theme_color_override("font_color",Color("#e8d4a1"))
	v.score_value.add_theme_color_override("font_color",IVORY)
	# Original live controls and signal bindings unchanged. Real licensed
	# villager atlas crop and generic navigational pictograms only.
	button(h.worker_button,"villager","村民",Color("#9ab7a3"))
	button(h.home,"home","主城")
	button(h.menu,"menu","戰局")
	button(h.pause,"pause","暫停")
	button(h.expand,"map","大圖")
	button(v.compact_grid_reopen,"deck","指令")
	button(v.compact_grid_close,"close","收起")
	h.map.set_meta("r126_field_atlas",true);h.map.queue_redraw()
	h.root.set_meta("r126_native_field_skin","vc-r126-tactical-field-console/1")
func resize_dock(v,side:float):
	# Collapsed actual command entry compact, measured >=44 physical.
	if is_instance_valid(v.compact_grid_reopen):
		v.compact_grid_reopen.custom_minimum_size=Vector2(maxf(112.,side*1.8),side)
	if is_instance_valid(v.compact_grid_close):
		v.compact_grid_close.custom_minimum_size=Vector2(maxf(110.,side*1.7),side)
