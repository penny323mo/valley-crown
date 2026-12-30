extends SceneTree
## Source-only external proof recipe. One actual current native title, same button
## observation helper used by Web, no game start, no model creation/injection.
const Router=preload("res://frontier_r121_native_match_router.gd")
const Title=preload("res://frontier_r122_cinematic_direct_title.gd")
var failures:Array[String]=[]
var result:Dictionary={"schema":"vc-r222-actual-native-concrete-title-observer/1","actual_web":false,"actual_raster":false,"actual_physical_touch":false,"actual_model_started":false,"actual_public":false}
func _initialize():call_deferred("run")
func check(ok:bool,why:String)->bool:
	if not ok:failures.append(why)
	return ok
func finish():
	result["failures"]=failures;result["pass"]=failures.is_empty()
	print("R222_NATIVE_CONCRETE_TITLE_OBSERVER "+JSON.stringify(result))
	quit(0 if failures.is_empty() else 1)
func valid_snapshot(row:Dictionary,count:int)->bool:
	var d:Dictionary=row.title_observation
	var r:Dictionary=row.get("title_modes",{})
	if not d.actual_current_hub or d.actual_observed_script!=d.actual_expected_script or not d.actual_owner_bound or not d.actual_real_button_callbacks or not d.actual_selected_button_consistent or not d.actual_live_safe_geometry or r.get("actual_selected_count",0)!=count:return false
	if r.get("actual_router_admitted_modes",[])!=[2,4,6] or row.buttons.size()!=4:return false
	for b:Dictionary in row.buttons:
		if b.pressed_connections!=1 or not b.actual_exact_connected_callback or b.actual_instance.is_empty() or b.clip[2]<44. or b.clip[3]<44.:return false
	return true
func run():
	root.size=Vector2i(1168,540)
	var router:Node=root.get_node_or_null("R121NativeMatchRouter")
	if not check(is_instance_valid(router) and router.get_script()==Router and Router.WEB_ADMITTED=={2:true,4:true} and Router.NATIVE_ADMITTED=={2:true,4:true,6:true},"exact current native and private Web admission"):finish();return
	if not check(change_scene_to_file(Router.HUB)==OK,"actual current native hub"):finish();return
	await scene_changed
	var v:Node=current_scene
	var row:Dictionary={}
	for frame:int in range(40):
		await process_frame
		if router._current_hub(v):
			row=router._r222_title_observation(v,v.get_viewport().get_visible_rect())
			if valid_snapshot(row,4):break
	if not check(not row.is_empty() and valid_snapshot(row,4),"actual concrete native title default four, real live mode and primary callbacks"):result["last"]=row;finish();return
	var title:Node=v.title_new.get_parent()
	if not check(title.get_script()==Title and title==v.r118_title_records.get_parent(),"actual concrete cinematic subclass; prior base script path would not match"):finish();return
	result["before"]=row
	var mode:Button=title.r158_modes.buttons[2]
	# The existing connected callable is the production selection handler.
	# No physical Web touch is claimed, and no match is started.
	var callback:Callable=mode.pressed.get_connections()[0].callable
	callback.call()
	await process_frame
	row=router._r222_title_observation(v,v.get_viewport().get_visible_rect())
	result["after"]=row
	check(valid_snapshot(row,2),"actual real selected two and matching native primary identity")
	check(router._current_hub(v) and not router.pending and router.current_count==4 and v.title_active,"observer and actual mode selection start no match")
	finish()
