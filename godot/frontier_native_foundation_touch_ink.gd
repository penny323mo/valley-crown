extends Node2D
## Native foundation preview canvas. Presentation only; no input or authority.
var polygons:Array=[]
var hint:String=""
var font:Font
var anchor:=Vector2.ZERO
var host:Node
func _draw():
	for row:Dictionary in polygons:
		var poly:PackedVector2Array=row.polygon
		var blocked:bool=row.blocked
		draw_colored_polygon(poly,Color(.88,.19,.12,.34) if blocked else Color(.97,.73,.27,.19))
		var edge:PackedVector2Array=poly.duplicate();edge.append(poly[0])
		draw_polyline(edge,Color(1.,.31,.24,.94) if blocked else Color(.98,.81,.44,.9),1.6,true)
	if font!=null and not hint.is_empty():
		var size:Vector2=font.get_string_size(hint,HORIZONTAL_ALIGNMENT_LEFT,-1.,16)+Vector2(12,10)
		var bounds:Rect2=get_viewport_rect()
		var pos:=Vector2(clampf(anchor.x-size.x*.5,bounds.position.x,maxf(bounds.position.x,bounds.end.x-size.x)),clampf(anchor.y-size.y-38.,bounds.position.y,maxf(bounds.position.y,bounds.end.y-size.y)))
		draw_rect(Rect2(pos,size),Color("#17251eea"))
		draw_string(font,pos+Vector2(6,20),hint,HORIZONTAL_ALIGNMENT_LEFT,-1.,16,Color("#f2dfad"))
func _process(_delta:float):
	# Active ink also retires if the parent cannot refresh (pause,
	# orientation change, native input suspension or title transition).
	if not is_instance_valid(host):
		hide();polygons.clear();set_process(false)
	elif not host._native_foundation_touch_scope():
		host._native_foundation_touch_hide()

