extends SceneTree
const GroundCheck=preload("res://r96_four_ground_check.gd")
var v
var failures:Array[String]=[]
func _initialize():call_deferred("run")
func check(ok:bool,reason:String):
 if not ok:failures.append(reason);printerr("FAIL ",reason)
func run():
 v=load("res://frontier_r51_spacing_view.tscn").instantiate();root.add_child(v);await process_frame
 check(v.start_lab(4,true),"actual exact four start")
 v.set_process(false)
 check(v.r53_refresh_actual_landscape(),"actual existing native district forecourt mount, missing in prior fixture")
 v.refresh(0.)
 var ground:Dictionary=GroundCheck.verify(v)
 check(ground.pass,"actual terrain relief and native atlas bindings: "+str(ground.get("error","")))
 var court:Dictionary=v.r89_courtyard.receipt(v,true)
 check(court.actual_current_retired_paving.any(func(r):return r.seat==0 and r.actual_legacy_square_hidden and r.actual_occupied_cells==81 and r.actual_original_query_body_retained),"actual current occupied court with native query")
 print("R97_NATIVE_RELIEF_COURTYARD "+JSON.stringify({"schema":"vc-r97-native-relief-courtyard-actual/1","pass":failures.is_empty(),"failures":failures,"actual_ground_binding":ground,"actual_courtyard":court,"actual_runtime":true,"actual_raster":false,"phone":false,"public":false}))
 if is_instance_valid(v):root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
