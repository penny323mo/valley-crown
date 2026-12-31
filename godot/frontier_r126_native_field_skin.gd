extends RefCounted
## Exact existing R70 native controls only. Field-console visual materials
## and icon presentation; no new controls, signals, input or game rules.
const ATLAS=preload("res://ui/folios/command-folio-atlas.png")
const VILLAGER=Rect2(404,259,88,122)
const BRASS=Color("#b8a17a")
const IVORY=Color("#efe3c6")
var icons:Dictionary={}
# R191: the actual top HUD is a game instrument rail, not a row of
# individual website cards. Backplate paints only actual same-row panel
# bounds. One noninteractive native CanvasItem below all actual controls.
class FieldRail extends Control:
	var groups:Array[Rect2]=[]
	func update_groups(rows:Array[Rect2])->void:
		if groups==rows:return
		groups=rows.duplicate();queue_redraw()
	func _draw()->void:
		for r:Rect2 in groups:
			if not r.has_area():continue
			var x:float=r.position.x
			var y:float=r.position.y
			var w:float=r.size.x
			var h:float=r.size.y
			var cut:float=minf(9.,minf(w,h)*.17)
			var outline:=PackedVector2Array([Vector2(x+cut,y),Vector2(x+w-cut,y),Vector2(x+w,y+cut),Vector2(x+w,y+h-cut),Vector2(x+w-cut,y+h),Vector2(x+cut,y+h),Vector2(x,y+h-cut),Vector2(x,y+cut)])
			draw_colored_polygon(outline,Color("#142219f7"))
			var ledge:=PackedVector2Array([Vector2(x+cut,y+1.),Vector2(x+w-cut,y+1.)])
			draw_polyline(ledge,Color("#9d8252"),1.2,true)
			draw_line(Vector2(x+cut,y+h-2.),Vector2(x+w-cut,y+h-2.),Color("#070e0b"),2.,true)
			draw_line(Vector2(x+cut,y+h-4.),Vector2(x+w-cut,y+h-4.),Color("#c1a573"),1.,true)
			for edge:float in [x+cut,x+w-cut]:
				draw_circle(Vector2(edge,y+h*.5),1.4,Color("#af9464"),true,-1.,true)
var rail:FieldRail
var roster:Label
var roster_values:Dictionary={}
var rail_groups:Array[Rect2]=[]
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
func _instrument_panel(margins:Vector4)->StyleBoxFlat:
	var s:=StyleBoxFlat.new()
	s.bg_color=Color("#14221966") # fallback soft surface on unusual layout
	s.set_corner_radius_all(0)
	s.content_margin_left=margins.x;s.content_margin_top=margins.y;s.content_margin_right=margins.z;s.content_margin_bottom=margins.w
	return s
func _instrument_button(b:Button,key:String,title:String,accent:Color=BRASS):
	# Same existing native Button and connection. Show the real glyph ABOVE
	# its short name rather than squeezing the icon beside CJK at 54px.
	button(b,key,title,accent)
	b.set_meta("r191_instrument_button",true)
	b.icon_alignment=HORIZONTAL_ALIGNMENT_CENTER
	b.vertical_icon_alignment=VERTICAL_ALIGNMENT_TOP
	b.alignment=HORIZONTAL_ALIGNMENT_CENTER
	b.add_theme_font_size_override("font_size",15)
	b.add_theme_constant_override("icon_max_width",22)
	b.add_theme_constant_override("h_separation",2)
	for state:String in ["normal","hover","pressed","disabled"]:
		var st:=StyleBoxFlat.new()
		st.bg_color=Color("#253b30f5") if state=="hover" else (Color("#526144f5") if state=="pressed" else (Color("#1b2821d5") if state=="disabled" else Color("#17292085")))
		st.border_color=accent if state=="hover" or state=="pressed" else Color("#58674c")
		st.border_width_bottom=2 if state=="pressed" else 1
		st.content_margin_left=4.;st.content_margin_right=4.;st.content_margin_top=2.;st.content_margin_bottom=2.
		b.add_theme_stylebox_override(state,st)
func mount_top(h,v):
	rail=FieldRail.new()
	rail.name="R191NativeFieldRail"
	rail.mouse_filter=Control.MOUSE_FILTER_IGNORE
	rail.set_anchors_preset(Control.PRESET_FULL_RECT)
	h.root.add_child(rail)
	h.root.move_child(rail,0)
	roster=Label.new()
	roster.name="R191ActualOwnRoster"
	roster.mouse_filter=Control.MOUSE_FILTER_IGNORE
	v.locale.label(roster)
	roster.add_theme_font_size_override("font_size",14)
	roster.add_theme_color_override("font_color",Color("#c6d9b8"))
	roster.tooltip_text="己方存活村民／待命村民；已部署及排隊軍隊／現有軍隊人口上限。與可點選範圍無關。"
	h.status_column.add_child(roster)
	update_roster(v)
	_instrument_button(h.worker_button,"villager","村民",Color("#9ab7a3"))
	# Actual authored 512 studio illustration already in the project, not a
	# crop enlarged from the earlier 88×122 atlas. Preserve the old asset
	# fallback and keep its provenance in the existing R93 credits.
	var exact:Texture2D=load("res://ui/portraits/r93/villager.png") if ResourceLoader.exists("res://ui/portraits/r93/villager.png") else null
	if exact!=null and exact.resource_path=="res://ui/portraits/r93/villager.png" and exact.get_size()==Vector2(512.,512.):h.worker_button.icon=exact
	_instrument_button(h.home,"home","主城")
	_instrument_button(h.menu,"menu","戰局")
	_instrument_button(h.pause,"pause","暫停")
	h.root.set_meta("r191_native_field_strip","vc-r191-native-tactical-instrument-rail/1")
func update_roster(v):
	if not is_instance_valid(roster) or v.sim==null or v.seat<0 or v.seat>=v.sim.players.size():return
	var g=v.sim
	var workers:int=g.worker_population(v.seat)
	var idle:int=0
	var troops:int=0
	var queued:int=0
	for id:int in g.players[v.seat].worker_ids:
		if g.people.has(id) and g.people[id].hp>0. and g.people[id].mode=="idle":idle+=1
	for id:int in g.players[v.seat].troop_ids:
		if g.people.has(id) and g.people[id].hp>0.:troops+=1
	for site:Dictionary in g.sites:
		if site.owner==v.seat:queued+=site.queue.size()
	var cap:int=g.troop_cap(v.seat)
	var label:String="村%d·閒%d  軍%d/%d"%[workers,idle,troops+queued,cap]
	if roster.text!=label:roster.text=label
	roster_values={"actual_worker_count":workers,"actual_idle_worker_count":idle,"actual_living_troops":troops,"actual_paid_queued_troops":queued,"actual_used_troop_capacity":troops+queued,"actual_native_troop_cap":cap}
func _group_rects(a:Rect2,b:Rect2,gap:float)->Array[Rect2]:
	var out:Array[Rect2]=[]
	# Join only adjacent same-height actual rectangles. Wrapped/narrow
	# layout retains independent instrument plates, never paints over map.
	if a.has_area() and b.has_area() and absf(a.position.y-b.position.y)<1. and absf(a.size.y-b.size.y)<1. and b.position.x>=a.end.x and b.position.x-a.end.x<=gap:
		out.append(a.merge(b));return out
	if a.has_area():out.append(a)
	if b.has_area():out.append(b)
	return out
func layout_top(h,safe:Rect2):
	if not is_instance_valid(rail):return
	var rows:Array[Rect2]=[]
	var proposed:Array[Rect2]=_group_rects(h.header.get_global_rect(),h.status_dock.get_global_rect(),8.)
	proposed.append_array(_group_rects(h.nav.get_global_rect(),h.pause.get_global_rect(),8.))
	for rect:Rect2 in proposed:
		if safe.encloses(rect):rows.append(rect)
	rail_groups=rows
	# Actual hierarchy/root is viewport-local on this exact native HUD.
	# Refuse decoration on unexpected transformed root, not geometry/input.
	if not h.root.get_global_transform().is_equal_approx(Transform2D.IDENTITY):rail.update_groups([]);return
	rail.update_groups(rows)
func top_receipt(h)->Dictionary:
	var rows:Array=[]
	for r:Rect2 in rail_groups:rows.append([r.position.x,r.position.y,r.size.x,r.size.y])
	var source:String=h.worker_button.icon.resource_path if is_instance_valid(h.worker_button) and h.worker_button.icon!=null else ""
	var dims:Array=[] 
	if is_instance_valid(h.worker_button) and h.worker_button.icon!=null:dims=[h.worker_button.icon.get_width(),h.worker_button.icon.get_height()]
	return {"schema":"vc-r191-native-tactical-instrument-rail/1","actual_rail_noninteractive":is_instance_valid(rail) and rail.mouse_filter==Control.MOUSE_FILTER_IGNORE,"actual_group_rects":rows,"actual_roster":roster_values.duplicate(true),"actual_roster_text":roster.text if is_instance_valid(roster) else "","actual_roster_visible":is_instance_valid(roster) and roster.is_visible_in_tree(),"actual_worker_portrait_source":source,"actual_worker_portrait_dimensions":dims,"actual_raster_verified":false}
func apply(h,v,tiles:Array):
	h.header.add_theme_stylebox_override("panel",_instrument_panel(Vector4(7,2,7,2)))
	h.status_dock.add_theme_stylebox_override("panel",_instrument_panel(Vector4(6,2,6,2)))
	h.nav.add_theme_stylebox_override("panel",_instrument_panel(Vector4(3,2,3,2)))
	h.commands.add_theme_stylebox_override("panel",plate(Color("#293c33ec"),BRASS,Vector4(4,3,4,3)))
	h.feedback.add_theme_stylebox_override("panel",plate(Color("#314439e3"),Color("#a39778"),Vector4(7,3,7,3)))
	var colors:Array=[Color("#d6b067"),Color("#b58d63"),Color("#93b8c6")]
	for i:int in tiles.size():
		var row:Array=tiles[i];var tile:PanelContainer=row[0];var heading:HBoxContainer=row[2];var value:Label=row[3];var legend:Label=row[4];var icon:TextureRect=row[5]
		var resource_plate:=_instrument_panel(Vector4(5,2,9,2))
		resource_plate.bg_color=Color.TRANSPARENT
		resource_plate.border_color=Color("#59624a")
		resource_plate.border_width_right=1 if i<tiles.size()-1 else 0
		tile.add_theme_stylebox_override("panel",resource_plate)
		heading.add_theme_constant_override("separation",5)
		icon.custom_minimum_size=Vector2(24,24)
		legend.add_theme_font_size_override("font_size",13)
		legend.add_theme_color_override("font_color",Color("#e1d9c1"))
		value.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
		value.custom_minimum_size.x=44.
		value.add_theme_font_size_override("font_size",25)
		value.add_theme_color_override("font_color",colors[i].lightened(.28))
	h.ledger.add_theme_constant_override("separation",3)
	v.realm_hud_title.add_theme_color_override("font_color",Color("#e8d4a1"))
	v.score_value.add_theme_color_override("font_color",IVORY)
	# Original live controls and signal bindings unchanged. Real licensed
	# villager atlas crop and generic navigational pictograms only.
	mount_top(h,v)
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
