extends Control
## Decorative vector team schematic only; real contiguous team assignment
## and equal seat ring spacing. NOT a terrain screenshot or gameplay map.
var count:=2
const GOLD:=Color("#b7a06a")
const BLUE:=Color("#7bb5ca")
const RED:=Color("#d38975")
func setup(n:int):
	count=n
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	queue_redraw()
func _ready():
	resized.connect(queue_redraw)
func closed_poly(points:PackedVector2Array,col:Color,width:float):
	var line:=points.duplicate();line.append(points[0]);draw_polyline(line,col,width,true)
func shield(at:Vector2,team:int):
	var hull:=PackedVector2Array([at+Vector2(-13,-12),at+Vector2(13,-12),at+Vector2(13,3),at+Vector2(0,15),at+Vector2(-13,3)])
	var ink:Color=BLUE if team==0 else RED
	draw_colored_polygon(hull,ink.darkened(.64))
	closed_poly(hull,ink,2.)
	# Distinct marks, not color alone: team A vertical bar, team B cross.
	if team==0:draw_line(at+Vector2(0,-6),at+Vector2(0,7),ink,3.,true)
	else:
		draw_line(at+Vector2(-5,-5),at+Vector2(5,5),ink,2.5,true)
		draw_line(at+Vector2(-5,5),at+Vector2(5,-5),ink,2.5,true)
func _draw():
	if count not in [2,4,6] or size.x<50. or size.y<50.:return
	var c:=size*.5
	var r:=minf(size.y*.34,size.x*.2)
	var ring:=PackedVector2Array()
	var sides:=6 if count==6 else 4
	for i:int in sides:
		ring.append(c+Vector2.RIGHT.rotated(TAU*float(i)/float(sides))*(r+18.))
	draw_colored_polygon(ring,Color("#1b2924"))
	closed_poly(ring,GOLD.darkened(.38),1.5)
	for i:int in count:
		var at:=c+Vector2.RIGHT.rotated(TAU*float(i)/float(count))*r
		draw_line(c,at,GOLD.darkened(.45),1.5,true)
	var core:=PackedVector2Array([c+Vector2(0,-9),c+Vector2(9,0),c+Vector2(0,9),c+Vector2(-9,0)])
	draw_colored_polygon(core,GOLD.darkened(.45));closed_poly(core,GOLD,1.5)
	for i:int in count:
		var at:=c+Vector2.RIGHT.rotated(TAU*float(i)/float(count))*r
		shield(at,0 if 2*i<count else 1)
