extends Control
signal world_tap(point:Vector2)
signal world_box(rect:Rect2)
signal camera_gesture(delta:Vector2, ratio:float, center:Vector2)
signal action_requested(id:String)
const DRAG=15.0
var fingers={}
var origin=Vector2.ZERO
var latest=Vector2.ZERO
var two=false
var selecting=false
var dock:HBoxContainer
var actions={}
var screen_safe=Rect2()
var command_view:String=""
const SECTIONS={"build":["cottage","barracks","stable"],"army":["spear","bow","horse","camp","age"],"labor":["labor_food","labor_wood","labor_iron"]}

func set_command_view(view:String):
	if command_view==view:return
	command_view=view
	for id in actions:
		actions[id].visible=id in SECTIONS.get(view,[])
	dock.queue_sort()
	dock.reset_size()
	layout.call_deferred()
const SILHOUETTES={
	"spear":'<path d="M8 39 34 13l7-5-3 9-5 1L10 41z"/>',
	"bow":'<path d="M13 8c25 5 28 22 13 33l-2-4c12-8 10-19-10-25zM14 8l13 32 3-1L17 8z"/>',
	"horse":'<path d="m6 37 6-9 8-4 5-12 5-5 4 5 6 3 2 12-6 4-6-4-2 8 4 6H8z"/>',
	"cottage":'<path d="M6 22 24 8l18 14-4 2-14-11-14 11zM13 24l11-8 11 8v16H13zm7 16h8V29h-8z" fill-rule="evenodd"/>',
	"barracks":'<path d="M7 40V15h7v6h7v-6h6v6h7v-6h7v25H7zm12 0h10V29H19z" fill-rule="evenodd"/>',
	"stable":'<path d="M6 24 24 9l18 15-5 2-13-11-13 11zM12 27l12-10 12 10v13H12zm8 13h9V29h-9z" fill-rule="evenodd"/>',
	"camp":'<path d="M9 40 24 12l15 28zm10-3h11l-6-12zM25 12V7h14l-4 4 4 5H27z" fill-rule="evenodd"/>',
	"age":'<path d="m24 9 14 14-4 4-7-7v20h-6V20l-7 7-4-4z"/>'
}
func icon_for(id:String)->Texture2D:
	if not SILHOUETTES.has(id):return null
	var img=Image.new()
	var svg='<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48"><g fill="#ead6a2">'+SILHOUETTES[id]+'</g></svg>'
	if img.load_svg_from_string(svg)!=OK:return null
	return ImageTexture.create_from_image(img)
func tracks_finger(index:int)->bool:return fingers.has(index)
func _ready():
	mouse_filter=MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	set_process_input(false)
	resized.connect(layout)
	layout()
func layout():
	if dock==null:return
	var pad=Vector2(12,10)
	var safe=screen_safe if screen_safe.has_area() else Rect2(Vector2.ZERO,size)
	dock.position=Vector2(safe.end.x-dock.size.x-pad.x,safe.end.y-dock.size.y-pad.y)
func set_safe_rect(rect:Rect2):
	screen_safe=rect
	layout()
func install_actions(entries:Array):
	if is_instance_valid(dock):remove_child(dock);dock.queue_free()
	actions.clear()
	dock=HBoxContainer.new()
	dock.add_theme_constant_override("separation",5)
	dock.mouse_filter=MOUSE_FILTER_IGNORE
	add_child(dock)
	for entry in entries:
		var b=Button.new()
		b.text=entry.get("label","")
		b.icon=entry.get("icon",icon_for(entry.id))
		b.tooltip_text=entry.get("hint",b.text)
		b.custom_minimum_size=Vector2(102,75)
		b.add_theme_constant_override("icon_max_width",22)
		var id:String=entry.id
		b.pressed.connect(func():action_requested.emit(id))
		actions[id]=b
		dock.add_child(b)
	dock.resized.connect(layout)
	call_deferred("layout")
func set_action_available(id:String, enabled:bool, reason:String=""):
	if actions.has(id):
		actions[id].disabled=not enabled
		if not reason.is_empty():actions[id].tooltip_text=reason
func reset_gesture():
	fingers.clear()
	two=false
	selecting=false
	queue_redraw()
func feed_touch(event:InputEvent)->bool:
	if event is InputEventScreenTouch:
		var i=event.index
		if event.pressed:
			if fingers.is_empty():
				origin=event.position
				latest=origin
			else:
				two=true
				selecting=false
			fingers[i]=event.position
		elif fingers.has(i):
			fingers.erase(i)
			if fingers.is_empty():
				if not two and not event.canceled:
					if origin.distance_to(event.position)>=DRAG:world_box.emit(Rect2(origin,event.position-origin).abs())
					else:world_tap.emit(event.position)
				reset_gesture()
		queue_redraw()
		return true
	if event is InputEventScreenDrag and fingers.has(event.index):
		var prev:Vector2=fingers[event.index]
		fingers[event.index]=event.position
		if fingers.size()==2:
			var other:Vector2=fingers[fingers.keys()[1] if fingers.keys()[0]==event.index else fingers.keys()[0]]
			var ratio=event.position.distance_to(other)/maxf(prev.distance_to(other),8.0)
			camera_gesture.emit((event.position-prev)*0.5,clampf(ratio,0.85,1.18),(event.position+other)*0.5)
		elif fingers.size()==1 and not two:
			latest=event.position
			selecting=origin.distance_to(latest)>=DRAG
		queue_redraw()
		return true
	return false
func _draw():
	if selecting:
		var rect=Rect2(origin,latest-origin).abs()
		draw_rect(rect,Color(0.9,0.74,0.36,0.12))
		draw_rect(rect,Color(0.95,0.78,0.42),false,1.5,true)
