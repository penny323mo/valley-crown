extends Control
## Fog-gated presentation and camera input only. The overview never issues
## gameplay orders or itself contributes to scouting.
signal recenter(board_point:Vector2)
const ShaderSource=preload("res://frontier_overview.gdshader")
const Scout=preload("res://frontier_scout.gd")
const Grid=preload("res://frontier_grid.gd")
const Frame=Vector2(208,142)
const Chart=Rect2(10,29,188,105.75)
const PAGE=Color("#161c1beb")
const FRAME_LINE=Color("#857857")
const ALLY=Color("#90ddd0")
const FOE=Color("#ec8270")
const NEUTRAL=Color("#e7d5a3")
static var terrain:ImageTexture
var camera_rect=Rect2()
var markers:Array=[]
var touches:Dictionary={}
var start=Vector2.INF
var touch_tap=false
var mouse_start=Vector2.INF

func setup(observer:ImageTexture,grid:RefCounted,locale:RefCounted,match_bounds:Rect2,caption:String):
	mouse_filter=MOUSE_FILTER_IGNORE
	size=Frame
	var map:=TextureRect.new()
	map.mouse_filter=MOUSE_FILTER_IGNORE
	map.position=Chart.position;map.size=Chart.size
	map.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	map.stretch_mode=TextureRect.STRETCH_SCALE
	map.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	map.show_behind_parent=true
	if terrain==null:terrain=build_terrain(grid,match_bounds)
	map.texture=terrain
	var material:=ShaderMaterial.new()
	material.shader=ShaderSource
	material.set_shader_parameter("sight",observer)
	map.material=material
	add_child(map)
	var title:=Label.new()
	title.mouse_filter=MOUSE_FILTER_IGNORE
	title.position=Vector2(11,3);title.text=caption
	title.add_theme_color_override("font_color",NEUTRAL)
	title.add_theme_font_size_override("font_size",16)
	locale.label(title)
	add_child(title)
	hide()

func build_terrain(grid:RefCounted,match_bounds:Rect2)->ImageTexture:
	# Bake the actual grid once, at the same texel centers as the sight map.
	var img:=Image.create_empty(Scout.SIZE.x,Scout.SIZE.y,false,Image.FORMAT_RGB8)
	for y in Scout.SIZE.y:
		for x in Scout.SIZE.x:
			var p:Vector2=(Vector2(x,y)+Vector2(0.5,0.5))*Scout.FIELD/Vector2(Scout.SIZE)
			var ink=Color("#64734f")
			if not match_bounds.has_point(p):ink=Color("#414f3e")
			if grid.channel(p):
				ink=Color("#486c73")
				if not grid.is_water(p):ink=Color("#b29b69")
			img.set_pixel(x,y,ink)
	return ImageTexture.create_from_image(img)

func anchor(frame_size:Vector2):
	position=Vector2(frame_size.x-19.0-Frame.x,77.0)

func set_active(active:bool):
	if visible==active:return
	visible=active
	if not active:reset_input()

func reset_input():
	touches.clear()
	touch_tap=false
	start=Vector2.INF
	mouse_start=Vector2.INF

func photo(local_point:Vector2)->Vector2:
	return Chart.position+local_point/Scout.FIELD*Chart.size

func page_board(global_point:Vector2)->Vector2:
	return (global_point-global_position-Chart.position)/Chart.size*Scout.FIELD

func include_at(point:Vector2)->bool:
	return Rect2(global_position+Chart.position,Chart.size).has_point(point)

func mark_camera(world_rect:Rect2):
	camera_rect=world_rect.intersection(Rect2(Vector2.ZERO,Scout.FIELD))
	queue_redraw()

func inspect(scene:Node):
	# Do not keep stale foe locations: memory is camps only, never units.
	markers.clear()
	for i in scene.Match.SITES.size():
		var p:Vector2=scene.Match.SITES[i]
		if scene.scout.state(p)==Scout.UNKNOWN:continue
		markers.append({"kind":"keep" if i in [0,4] else "camp","team":scene.known_owners[i],"point":p})
	if scene.scout.state(Grid.FORD)!=Scout.UNKNOWN:
		markers.append({"kind":"ford","team":-1,"point":Grid.FORD})
	for u in scene.m.troops:
		if u.hp<=0.0 or (u.team!=0 and scene.scout.state(u.pos)!=Scout.VISIBLE):continue
		markers.append({"kind":"unit","team":u.team,"point":u.pos})
	if scene.labor!=null:
		for worker in scene.labor.units:
			if worker.team!=0 and scene.scout.state(worker.pos)!=Scout.VISIBLE:continue
			markers.append({"kind":"worker","team":worker.team,"point":worker.pos})
	queue_redraw()

func feed_input(e:InputEvent)->bool:
	if e is InputEventScreenTouch:
		if e.pressed:
			if touches.is_empty():
				if not visible or not get_global_rect().has_point(e.position):return false
				touch_tap=include_at(e.position)
				start=e.position
			else:touch_tap=false
			touches[e.index]=true
			return true
		if not touches.has(e.index):return false
		touches.erase(e.index)
		if touches.is_empty():
			if touch_tap and visible and not e.canceled and include_at(e.position) and start.distance_to(e.position)<14.0:
				recenter.emit(page_board(e.position))
			touch_tap=false;start=Vector2.INF
		return true
	if e is InputEventScreenDrag:
		if not touches.has(e.index):return false
		if e.position.distance_to(start)>=14.0:touch_tap=false
		return true
	if not visible:return false
	if e is InputEventMouseButton:
		var over=get_global_rect().has_point(e.position)
		if e.device==InputEvent.DEVICE_ID_EMULATION:return over or not touches.is_empty()
		if e.button_index!=MOUSE_BUTTON_LEFT:return over
		if e.pressed:
			if not over:return false
			mouse_start=e.position
			return true
		if not mouse_start.is_finite():return over
		if include_at(mouse_start) and include_at(e.position) and mouse_start.distance_to(e.position)<14.0:
			recenter.emit(page_board(e.position))
		mouse_start=Vector2.INF
		return true
	return false

func _draw():
	draw_rect(Rect2(0,0,Frame.x,Chart.position.y),PAGE)
	draw_rect(Rect2(0,Chart.position.y,Chart.position.x,Chart.size.y),PAGE)
	draw_rect(Rect2(Chart.end.x,Chart.position.y,Frame.x-Chart.end.x,Chart.size.y),PAGE)
	draw_rect(Rect2(0,Chart.end.y,Frame.x,Frame.y-Chart.end.y),PAGE)
	draw_rect(Rect2(Vector2.ZERO,Frame),FRAME_LINE,false,1.0)
	draw_rect(Chart,FRAME_LINE.darkened(0.18),false,1.0)
	if camera_rect.has_area():
		var bounds=Rect2(photo(camera_rect.position),camera_rect.size/Scout.FIELD*Chart.size)
		draw_rect(bounds,Color("#eed7a312"),true)
		draw_rect(bounds,Color("#eed7a3ca"),false,1.3)
	for item in markers:
		var point=photo(item.point)
		var ink:=ALLY if item.team==0 else (FOE if item.team==1 else NEUTRAL)
		match item.kind:
			"keep":
				var outline=PackedVector2Array([point+Vector2(0,-6),point+Vector2(5,0),point+Vector2(0,6),point+Vector2(-5,0)])
				draw_colored_polygon(outline,ink.darkened(0.22))
				outline.append(outline[0]);draw_polyline(outline,ink,1.4,true)
			"camp":
				draw_rect(Rect2(point-Vector2(3,3),Vector2(6,6)),ink,true)
			"ford":
				draw_line(point+Vector2(-5,0),point+Vector2(5,0),NEUTRAL,1.9,true)
			"worker":
				draw_circle(point,1.65,ink.darkened(0.16))
			"unit":
				draw_circle(point,3.3,PAGE)
				draw_circle(point,2.45,ink)
