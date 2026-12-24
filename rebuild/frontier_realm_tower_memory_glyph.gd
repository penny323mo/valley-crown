extends Control
## A deliberately neutral screen-space marker, not a building silhouette.
## Only TeamView's existing authorized center memory can instantiate one.
## No world geometry, collision, pointer handling, completion or health.
const DISPLAY_EDGE:=10.0
var anchor:Vector3
var display_scale:=1.0

func _init():
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	focus_mode=Control.FOCUS_NONE

func place(camera:Camera3D,scale:float):
	if scale<=0.0:return
	var edge:=DISPLAY_EDGE/scale
	var desired:=Vector2.ONE*edge
	if size!=desired or display_scale!=scale:
		display_scale=scale
		size=desired
		queue_redraw()
	position=camera.unproject_position(anchor)-desired*.5

func _draw():
	var c:=size*.5
	# A dark outline under a warm neutral hollow diamond stays legible on
	# both explored grass and charcoal fog, without a team/health signal.
	var r:float=size.x*.5-.8/display_scale
	if r<=0.:return
	var p:=PackedVector2Array([c+Vector2(0,-r),c+Vector2(r,0),c+Vector2(0,r),c+Vector2(-r,0)])
	draw_colored_polygon(p,Color("#26312d"))
	var ring:=p.duplicate()
	ring.append(p[0])
	draw_polyline(ring,Color("#e9d3a1"),1.35/display_scale,true)
	draw_circle(c,.85/display_scale,Color("#e9d3a1"),true,-1.,true)
