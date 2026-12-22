extends Control
## Tactical map renders only the player's explored coverage and authorized markers.
signal destination_requested(ground:Vector2)
const RASTER:=56
const MARGIN:=Vector2(9,24)
var bounds:=Rect2(-1,-1,2,2)
var texture_map:ImageTexture
var caption_font:Font
var marks:Array=[]
var focus:=Vector2.ZERO
var visible_box:=Vector2.ONE

func _ready():
	mouse_filter=Control.MOUSE_FILTER_STOP
	custom_minimum_size=Vector2(190,144)

func set_frame(world_bounds:Rect2):
	bounds=world_bounds
	queue_redraw()

func set_bitmap(image:Image):
	if texture_map==null:texture_map=ImageTexture.create_from_image(image)
	else:texture_map.update(image)
	queue_redraw()

func update_marks(next_marks:Array,center_world:Vector2,coverage:Vector2):
	if next_marks==marks and focus.is_equal_approx(center_world) and visible_box.is_equal_approx(coverage):return
	marks=next_marks
	focus=center_world
	visible_box=coverage
	queue_redraw()

func area()->Rect2:
	return Rect2(MARGIN,size-MARGIN-Vector2(9,9))

func screen_at(ground:Vector2)->Vector2:
	var r:=area()
	return r.position+(ground-bounds.position)/bounds.size*r.size

func _draw():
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
	var frame:=Rect2(screen_at(focus-visible_box*0.5),visible_box/bounds.size*r.size).intersection(r)
	if frame.has_area():draw_rect(frame,Color("#e6d7a8"),false,1.0)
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


func back()->StyleBoxFlat:
	var skin:=StyleBoxFlat.new()
	skin.bg_color=Color("#151f21ed")
	skin.border_color=Color("#9d8b60")
	skin.set_corner_radius_all(7)
	skin.set_border_width_all(1)
	return skin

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
