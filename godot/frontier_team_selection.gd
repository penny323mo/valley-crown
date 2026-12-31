extends RefCounted
## Gesture discriminator in viewport coordinates. A second finger suppresses
## all box/tap commands until the gesture is entirely released.
const DRAG_MIN_SCREEN_PIXELS:=12.0
var positions:Dictionary={}
var start:=Vector2.ZERO
var current:=Vector2.ZERO
var boxing:=false
var cancel_until_clear:=false

func reset():
	positions.clear()
	start=Vector2.ZERO
	current=Vector2.ZERO
	boxing=false
	cancel_until_clear=false

func begin(id:int,p:Vector2):
	if positions.is_empty():
		start=p
		current=p
		boxing=false
		cancel_until_clear=false
	else:
		cancel_until_clear=true
		boxing=false
	positions[id]=p

func drag(id:int,p:Vector2,pixels_per_unit:float=1.0)->Dictionary:
	if not positions.has(id):return {"kind":"none"}
	var old:Vector2=positions[id]
	positions[id]=p
	current=p
	if positions.size()==2:
		var other:=Vector2.ZERO
		for k in positions:
			if k!=id:other=positions[k]
		return {"kind":"camera","center_delta":(p-old)*0.5,
			"previous_center":(old+other)*0.5,"current_center":(p+other)*0.5,
			"scale":maxf(1.0,old.distance_to(other))/maxf(1.0,p.distance_to(other))}
	if cancel_until_clear:return {"kind":"none"}
	if start.distance_to(p)*maxf(0.01,pixels_per_unit)>=DRAG_MIN_SCREEN_PIXELS:boxing=true
	return {"kind":"box_preview","rect":Rect2(start,p-start).abs()} if boxing else {"kind":"none"}

func finish(id:int,p:Vector2,pixels_per_unit:float=1.0,canceled:bool=false)->Dictionary:
	if not positions.has(id):return {"kind":"none"}
	positions.erase(id)
	if canceled:cancel_until_clear=true
	if not positions.is_empty():return {"kind":"none"}
	var blocked:=cancel_until_clear
	var drag_end:=boxing or start.distance_to(p)*maxf(0.01,pixels_per_unit)>=DRAG_MIN_SCREEN_PIXELS
	var box:=Rect2(start,p-start).abs()
	reset()
	if blocked:return {"kind":"none"}
	if drag_end:return {"kind":"box","rect":box}
	return {"kind":"tap","at":p}


static func pick(rect:Rect2,local_seat:int,projected:Array)->Array[int]:
	## Callers provide projected centers only, never see-through silhouettes.
	## Stable ID order avoids choosing a different primary due to Dictionary order.
	var result:Array[int]=[]
	for unit in projected:
		if unit.seat==local_seat and unit.alive and unit.visible and rect.has_point(unit.screen):
			result.append(unit.id)
	result.sort()
	return result
