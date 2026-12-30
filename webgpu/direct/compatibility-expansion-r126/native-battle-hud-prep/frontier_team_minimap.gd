extends Control
## Tactical map renders only the player's explored coverage and authorized markers.
signal destination_requested(ground:Vector2)
const IronworkHUD=preload("res://frontier_realm_ironwork_theme.gd")
const FieldFolio=preload("res://frontier_realm_field_folio.gd")
var field_folio:=false
var ironwork_style:=false
const RASTER:=56
const REALM_RASTER:=96
const MARGIN:=Vector2(9,24)
var bounds:=Rect2(-1,-1,2,2)
var texture_map:ImageTexture
var caption_font:Font
var marks:Array=[]
var focus:=Vector2.ZERO
var visible_box:=PackedVector2Array()
var realm_style:=false
var realm_hex:=false
var expanded_style:=false
var show_watchtower_legend:=false
var legend_only:=false

func _ready():
	mouse_filter=Control.MOUSE_FILTER_STOP
	custom_minimum_size=Vector2(190,144)

func set_realm_style(enabled:bool,hex_shape:bool):
	realm_style=enabled;realm_hex=hex_shape
	if realm_style:texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	queue_redraw()

func set_field_folio(enabled:bool):
	field_folio=enabled;queue_redraw()

func set_ironwork(enabled:bool):
	ironwork_style=enabled;queue_redraw()

func raster_size()->int:
	return REALM_RASTER if realm_style else RASTER

func set_frame(world_bounds:Rect2):
	bounds=world_bounds
	queue_redraw()

func set_bitmap(image:Image):
	if texture_map==null:texture_map=ImageTexture.create_from_image(image)
	else:texture_map.update(image)
	queue_redraw()

func update_marks(next_marks:Array,center_world:Vector2,coverage:PackedVector2Array):
	if next_marks==marks and focus.is_equal_approx(center_world) and visible_box==coverage:return
	marks=next_marks
	focus=center_world
	visible_box=coverage
	queue_redraw()

func area()->Rect2:
	var r:=Rect2(MARGIN,size-MARGIN-Vector2(9,9))
	if not expanded_style:return r
	# Preserve the public world aspect ratio in the expanded view, without
	# changing the collapsed transform or the authoritative raster.
	var factor:=minf(r.size.x/bounds.size.x,r.size.y/bounds.size.y)
	var fitted:=bounds.size*factor
	return Rect2(r.get_center()-fitted*0.5,fitted)

func screen_at(ground:Vector2)->Vector2:
	var r:=area()
	return r.position+(ground-bounds.position)/bounds.size*r.size

func _draw():
	if legend_only:_draw_legend();return
	if realm_style:_draw_realm();return
	var panel:=Rect2(Vector2.ZERO,size)
	draw_style_box(back(),panel)
	draw_string(caption_font if caption_font!=null else ThemeDB.fallback_font,Vector2(10,18),"戰術圖",HORIZONTAL_ALIGNMENT_LEFT,-1,16,Color("#ded1ae"))
	var r:=area()
	if texture_map!=null:draw_texture_rect(texture_map,r,false)
	draw_rect(r,Color("#73785a"),false,1.0)
	for mark in marks:
		var p:=screen_at(mark.where)
		if not r.has_point(p):continue
		if mark.kind=="keep":
			draw_rect(Rect2(p-Vector2.ONE*3.1,Vector2.ONE*6.2),mark.tint)
		elif mark.kind=="flag":
			draw_colored_polygon(PackedVector2Array([p+Vector2(0,-3.5),p+Vector2(3.5,0),p+Vector2(0,3.5),p+Vector2(-3.5,0)]),mark.tint)
		elif mark.kind=="stock":
			draw_rect(Rect2(p-Vector2.ONE*1.3,Vector2.ONE*2.6),mark.tint)
		else:draw_circle(p,1.7,mark.tint,true,-1.0,true)
	# Clip the actual ground-projected quadrilateral; avoid a false axis-aligned view.
	if visible_box.size()==4:
		var frame:=PackedVector2Array()
		for corner in visible_box:frame.append(screen_at(corner))
		var boundary:=PackedVector2Array([r.position,Vector2(r.end.x,r.position.y),r.end,Vector2(r.position.x,r.end.y)])
		for polygon in Geometry2D.intersect_polygons(frame,boundary):
			if polygon.size()<3:continue
			polygon.append(polygon[0])
			draw_polyline(polygon,Color("#e6d7a8"),1.0,true)
	# Only distinguish the existing authorized home marker; never add new info.
	for mark in marks:
		if mark.kind!="keep" or not mark.get("home",false):continue
		var p:=screen_at(mark.where)
		if not r.grow(-7.0).has_point(p):continue
		for x in [-1,1]:
			for y in [-1,1]:
				var corner:=p+Vector2(x,y)*5.5
				var bracket:=PackedVector2Array([corner-Vector2(3.5*x,0),corner,corner-Vector2(0,3.5*y)])
				draw_polyline(bracket,Color("#171b19"),3.0,true)
				draw_polyline(bracket,Color("#fff0be"),1.5,true)


# Public map domain only; no roads, ponds or enemy information in outline.
func realm_boundary(r:Rect2)->PackedVector2Array:
	var a:=r.position;var z:=r.end
	if not realm_hex:return PackedVector2Array([a,Vector2(z.x,a.y),z,Vector2(a.x,z.y),a])
	return PackedVector2Array([Vector2(z.x,r.get_center().y),Vector2(a.x+r.size.x*.75,z.y),Vector2(a.x+r.size.x*.25,z.y),Vector2(a.x,r.get_center().y),Vector2(a.x+r.size.x*.25,a.y),Vector2(a.x+r.size.x*.75,a.y),Vector2(z.x,r.get_center().y)])

func _realm_facility(mark:Dictionary,p:Vector2):
	var tint:Color=mark.tint
	if not mark.get("done",false):
		draw_rect(Rect2(p-Vector2.ONE*2.2,Vector2.ONE*4.4),Color("#d1c599"),false,1.)
		return
	match mark.role:
		"market":
			draw_colored_polygon(PackedVector2Array([p+Vector2(0,-3.6),p+Vector2(3.6,0),p+Vector2(0,3.6),p+Vector2(-3.6,0)]),Color("#e9c66e"))
			draw_circle(p,1.1,Color("#4e3921"))
		"siege_workshop":
			draw_colored_polygon(PackedVector2Array([p+Vector2(0,-3.7),p+Vector2(3.8,3),p+Vector2(-3.8,3)]),Color("#d28b59"))
			draw_line(p+Vector2(-1.7,1.3),p+Vector2(1.7,1.3),Color("#38291e"),1.)
		"farm":
			draw_rect(Rect2(p-Vector2(3.2,2.0),Vector2(6.4,4.0)),Color("#c8bd72"))
			draw_line(p+Vector2(-1.3,-1.5),p+Vector2(-1.3,1.5),Color("#736642"),1.)
			draw_line(p+Vector2(1.3,-1.5),p+Vector2(1.3,1.5),Color("#736642"),1.)
		"watchtower":
			draw_colored_polygon(PackedVector2Array([p+Vector2(-3,-3),p+Vector2(3,-3),p+Vector2(2,0),p+Vector2(2,3),p+Vector2(-2,3),p+Vector2(-2,0)]),tint.lightened(.30))
			draw_line(p+Vector2(-3,-4),p+Vector2(3,-4),Color("#eacb87"),1.)
		"housing":
			draw_colored_polygon(PackedVector2Array([p+Vector2(-2.9,2.9),p+Vector2(-2.9,-.5),p+Vector2(0,-3.4),p+Vector2(2.9,-.5),p+Vector2(2.9,2.9)]),tint.lightened(.23))
		_:
			draw_rect(Rect2(p-Vector2.ONE*2.6,Vector2.ONE*5.2),tint.lightened(.12))
			draw_rect(Rect2(p-Vector2.ONE*.95,Vector2.ONE*1.9),Color("#28363a"))

func _draw_legend():
	var f:Font=caption_font if caption_font!=null else ThemeDB.fallback_font
	var tint:=Color("#71a8bb")
	var roles:Array=["housing","farm","market","siege_workshop","barracks"]
	var labels:Array=["民居","農田","市集","工場","兵營"]
	if show_watchtower_legend:roles.append("watchtower");labels.append("瞭望塔")
	for i:int in roles.size():
		var p:=Vector2(12,16+i*(26 if show_watchtower_legend else 31))
		_realm_facility({"role":roles[i],"done":true,"tint":tint},p)
		draw_string(f,p+Vector2(18,6),labels[i],HORIZONTAL_ALIGNMENT_LEFT,-1,20,Color("#e2d6b9"))
	draw_circle(Vector2(12,171),3.4,tint,true,-1.,true)
	draw_arc(Vector2(12,171),6.0,0,TAU,20,Color("#eaf5ac"),1.5,true)
	draw_string(f,Vector2(30,177),"已選單位",HORIZONTAL_ALIGNMENT_LEFT,-1,20,Color("#eaf5ac"))

func _draw_realm():
	var r:=area()
	draw_style_box(back(),Rect2(Vector2.ZERO,size))
	var f:Font=caption_font if caption_font!=null else ThemeDB.fallback_font
	var themed:bool=bool(get_meta("r126_field_atlas",false))
	draw_string(f,Vector2(10,18),"戰術圖",HORIZONTAL_ALIGNMENT_LEFT,-1,16,Color("#f0e1b6") if themed else Color("#eadcbd"))
	draw_circle(Vector2(size.x-65,13),2.5,Color("#71a8bb"));draw_string(f,Vector2(size.x-59,18),"我",HORIZONTAL_ALIGNMENT_LEFT,-1,13,Color("#d8ded3"))
	draw_circle(Vector2(size.x-32,13),2.5,Color("#ca7266"));draw_string(f,Vector2(size.x-26,18),"敵",HORIZONTAL_ALIGNMENT_LEFT,-1,13,Color("#d8ded3"))
	draw_rect(r,Color("#1d2f33") if themed else Color("#121c20"))
	if texture_map!=null:draw_texture_rect(texture_map,r,false)
	draw_polyline(realm_boundary(r),Color("#b3ab88") if themed else Color("#8d9a76"),1.6 if themed else 1.2,true)
	# Lower-layer stock/facilities, existing visible contacts, then selection.
	for role in ["stock","facility","flag","unit","keep"]:
		for mark in marks:
			if mark.kind!=role:continue
			var p:=screen_at(mark.where)
			if not r.grow(-3.8).has_point(p):continue
			match role:
				"stock":draw_circle(p,1.55,mark.tint,true,-1.,true)
				"facility":_realm_facility(mark,p)
				"flag":draw_colored_polygon(PackedVector2Array([p+Vector2(0,-3.0),p+Vector2(3.0,0),p+Vector2(0,3.0),p+Vector2(-3.0,0)]),mark.tint)
				"unit":draw_circle(p,2.15 if themed else 1.85,mark.tint,true,-1.,true)
				"keep":
					draw_rect(Rect2(p-Vector2.ONE*3.2,Vector2.ONE*6.4),mark.tint)
					draw_rect(Rect2(p-Vector2.ONE*3.2,Vector2.ONE*6.4),Color("#e6d7a8"),false,1.)
	var selected:Array=[]
	for mark in marks:
		if mark.kind!="unit" or not mark.get("selected",false):continue
		var p:=screen_at(mark.where)
		if r.grow(-4.).has_point(p):selected.append(p)
	for p:Vector2 in selected:
		draw_arc(p,3.5,0,TAU,16,Color("#eaf5ac"),1.25,true)
	# Keep the existing true world-projected camera quadrilateral and boundary.
	if visible_box.size()==4:
		var frame:=PackedVector2Array()
		for corner in visible_box:frame.append(screen_at(corner))
		var boundary:=PackedVector2Array([r.position,Vector2(r.end.x,r.position.y),r.end,Vector2(r.position.x,r.end.y)])
		for polygon in Geometry2D.intersect_polygons(frame,boundary):
			if polygon.size()<3:continue
			polygon.append(polygon[0])
			draw_polyline(polygon,Color("#111613"),2.8,true)
			draw_polyline(polygon,Color("#f4deb2"),1.25,true)
	for mark in marks:
		if mark.kind!="keep" or not mark.get("home",false):continue
		var p:=screen_at(mark.where)
		if not r.grow(-7.).has_point(p):continue
		for x in [-1,1]:
			for y in [-1,1]:
				var corner:=p+Vector2(x,y)*5.5
				var bracket:=PackedVector2Array([corner-Vector2(3.5*x,0),corner,corner-Vector2(0,3.5*y)])
				draw_polyline(bracket,Color("#171b19"),3.,true)
				draw_polyline(bracket,Color("#fff0be"),1.5,true)

func back(allow_ironwork:bool=true)->StyleBox:
	var skin:=StyleBoxFlat.new()
	if bool(get_meta("r126_field_atlas",false)):
		skin.bg_color=Color("#293e35ee");skin.border_color=Color("#b8a17a")
		skin.set_corner_radius_all(3);skin.border_width_top=2;skin.border_width_bottom=3;skin.border_width_left=1;skin.border_width_right=1
		skin.shadow_size=3;skin.shadow_color=Color("#18211c70");skin.shadow_offset=Vector2(0,2)
		return skin
	skin.bg_color=Color("#151f21ed")
	skin.border_color=Color("#9d8b60")
	skin.set_corner_radius_all(7)
	skin.set_border_width_all(1)
	if field_folio and allow_ironwork:return FieldFolio.adapted("frame",skin)
	return IronworkHUD.adapted("frame",skin) if ironwork_style and allow_ironwork else skin

func world_at(local:Vector2)->Vector2:
	var r:=area()
	return bounds.position+(local-r.position)/r.size*bounds.size

func _gui_input(event:InputEvent):
	if event.device==InputEvent.DEVICE_ID_EMULATION:return
	var point=Vector2.INF
	if event is InputEventScreenTouch and event.pressed and not event.canceled and event.index==0:point=event.position
	if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:point=event.position
	if point.is_finite() and area().has_point(point):
		destination_requested.emit(world_at(point))
		accept_event()
