extends "res://frontier_v9_pocket_flag_sight_view.gd"
## R008 exact new explicit fresh wide no-slot view only. No old routes.
const CameraFrame=preload("res://frontier_v9_pocket_camera_frame.gd")
var opening_frame_pending:=false
var opening_frame_receipt:Dictionary={}
func start_lab(count:int,wide:bool)->bool:
	opening_frame_receipt.clear();opening_frame_pending=false
	var ok:=super.start_lab(count,wide)
	if not ok or not wide or not _lab_scope() or sim.get_script()!=FlagModel:return ok
	# Same actual New setup, defer projection until real Control minimums
	# settle. No model ticks or raw input before camera decision.
	set_process(false);transition_pending=true;opening_frame_pending=true
	_finish_openlands_frame.call_deferred(sim,focus)
	return true
func _finish_openlands_frame(expected,base_focus:Vector3):
	await get_tree().process_frame
	await get_tree().process_frame
	if not opening_frame_pending:return
	var eligible:bool=is_same(sim,expected) and _lab_scope() and lab_wide and sim.get_script()==FlagModel and sim.ticks==0 and picked_units().is_empty() and not staff_overview and focus.is_equal_approx(base_focus) and is_equal_approx(camera.size,31.) and not compact_grid_want_open
	if eligible:
		var plan_:Dictionary=CameraFrame.plan(self)
		if plan_.get("qualified",false):
			var base_transform:Transform3D=camera.global_transform
			camera.size=float(plan_.size);pan(plan_.focus-focus);refresh(0.)
			var actual:Dictionary=CameraFrame.verify_applied(self,plan_)
			if actual.get("ok",false) and camera.global_transform.basis.is_equal_approx(base_transform.basis):
				opening_frame_receipt=plan_
				opening_frame_receipt["applied"]=actual;opening_frame_receipt["new_size"]=camera.size;opening_frame_receipt["new_focus"]=focus
			else:
				camera.size=31.;pan(base_focus-focus);refresh(0.)
				opening_frame_receipt={"qualified":false,"reason":"actual projection/angle failed, original31 restored","diagnostic":actual}
		else:opening_frame_receipt=plan_
	else:opening_frame_receipt={"qualified":false,"reason":"not exact untouched new wide match"}
	opening_frame_pending=false;transition_pending=false
	if _lab_scope():set_process(true)
