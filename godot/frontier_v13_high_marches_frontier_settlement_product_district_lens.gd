extends RefCounted
## Wire only to an explicit camera button; never called by refresh/process.
## Own model instance pins previous camera. Rebuild/load must discard helper.
const Frame=preload("res://frontier_v13_high_marches_frontier_settlement_product_district_frame.gd")
var previous:Dictionary={}
var receipt:Dictionary={}
func _same(v)->bool:
	return not previous.is_empty() and is_same(previous.model,v.sim) and is_instance_valid(v.camera)
func active(v)->bool:return _same(v)
func apply(v)->bool:
	if _same(v):return restore(v)
	if not previous.is_empty():previous.clear()
	if v.staff_overview or v.transition_pending or v.title_active or not is_instance_valid(v.camera):return false
	var planned:=Frame.plan(v)
	if not planned.get("qualified",false):receipt=planned;return false
	var old:Dictionary={"model":v.sim,"focus":v.focus,"size":v.camera.size,"basis":v.camera.global_transform.basis}
	v.camera.size=float(planned.size)
	v.pan(Vector3(planned.focus)-v.focus)
	v.refresh(0.)
	if not Frame.verify(v,planned) or not v.camera.global_transform.basis.is_equal_approx(old.basis):
		v.camera.size=old.size;v.pan(Vector3(old.focus)-v.focus);v.refresh(0.)
		receipt={"qualified":false,"reason":"actual applied projection failed; exact previous camera restored"}
		return false
	previous=old;receipt=planned
	return true
func restore(v)->bool:
	if not _same(v) or v.transition_pending or v.title_active:return false
	var old:=previous
	v.camera.size=float(old.size);v.pan(Vector3(old.focus)-v.focus);v.refresh(0.)
	var same:bool=v.focus.is_equal_approx(old.focus) and is_equal_approx(v.camera.size,float(old.size)) and v.camera.global_transform.basis.is_equal_approx(old.basis)
	previous.clear()
	return same
