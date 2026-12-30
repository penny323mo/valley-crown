extends SceneTree
## Future separate proof only. Native asset/mask bindings, no actual pixels.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
var failures:Array[String]=[]
var view
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish(r:Dictionary):
	print("R82_NATIVE_ENVIRONMENT_PROOF "+JSON.stringify({"schema":"vc-r82-native-environment-proof/1","pass":failures.is_empty(),"failures":failures,"actual":r,"browser":false,"actual_raster":false,"phone":false}))
	quit(0 if failures.is_empty() else 1)
func run():
	view=Scene.instantiate();root.add_child(view);await process_frame
	if not check(view.start_lab(4,true),"actual R51 starts"):finish({});return
	view.set_process(false)
	var stock:Array=view.sim.stock.duplicate(true)
	var geometry:Dictionary=view.sim.map.stock_mask.duplicate(true)
	var visible:PackedByteArray=view.sight_now.duplicate()
	var units:Dictionary=view.sim.people.duplicate(true)
	var bank:Array=view.sim.bank(view.seat).duplicate(true)
	view.refresh(0.)
	var r:Dictionary=view.r82_native_environment_receipt()
	check(r.actual_normal_maps_bound and r.normal_source_pixels==[1024,1024],"actual genuine normal maps bound to exact native land")
	check(view.r70_native_hd_receipt().native_ground_actual_bound,"original 2K diffuse land and sight retained")
	check(r.actual_active_grove_count>=1 and r.actual_active_grove_count<=6,"actual current authentic grove fitted")
	for row:Dictionary in r.actual_current_groves:
		check(row.triangles==6404 and row.trees==3 and row.surface_count==5,"actual authored tree geometry")
	check(view.sim.stock==stock and view.sim.map.stock_mask==geometry and view.sight_now==visible and view.sim.people==units and view.sim.bank(view.seat)==bank,"unchanged stock/masks/visibility/entities/bank")
	finish(r)
