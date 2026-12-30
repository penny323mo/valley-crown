extends SceneTree
## Future one actual isolated native art binding proof, no browser raster claim.
const Scene=preload("res://frontier_r62_duel_art_view.tscn")
const Scope=preload("res://frontier_r62_duel_art_scope.gd")
const Precinct=preload("res://frontier_stronghold_precinct.gd")
var failures:Array[String]=[]
var result:Dictionary={"schema":"vc-r83-duel-native-keep-proof/1","pass":false,"browser":false,"raster":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func finish():
 result.merge({"pass":failures.is_empty(),"failures":failures},true)
 print("R83_DUEL_NATIVE_KEEP_PROOF ",JSON.stringify(result));quit(0 if failures.is_empty() else 1)
func ray_grid(v,old:MeshInstance3D)->Array:
 var b:AABB=old.mesh.get_aabb()
 var ray:Vector3=-v.camera.global_transform.basis.z
 var out:Array=[]
 for x:int in 9:
  for z:int in 9:
   var at:Vector3=old.to_global(Vector3(lerpf(b.position.x,b.end.x,float(x)/8.),b.position.y,lerpf(b.position.z,b.end.z,float(z)/8.)))
   out.append([Precinct.ray_hit(old.get_parent(),at,ray),v.stronghold_at(v.cell_at(at),at,ray)])
 return out
func run():
 var v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.has_method("start_lab") and v.get("duel_detailed_keep")!=null,"actual R83 script loaded"):finish();return
 v.title_new.pressed.emit()
 for i:int in 8:
  await process_frame
  if Scope.active_view(v):break
 v.set_process(false)
 if not check(Scope.active_view(v),"actual 197-square two-player native scope"):finish();return
 var g=v.sim;var h:Node3D=v.keep_views[0]
 var old:=h.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
 if not check(is_instance_valid(old) and old.mesh!=null,"actual old native query body"):finish();return
 var initial:Dictionary=v.duel_detailed_keep.receipt(v)
 result["initial"]=initial
 if not check(initial.actual_visible_detail and initial.original_query_retained and initial.actual_materials.size()==4,"actual new native 15600 tri model, three real HD roles bound"):finish();return
 var mesh:Mesh=old.mesh;var pose:Transform3D=old.global_transform
 var before:=ray_grid(v,old)
 var bank:Array=g.bank(0);var tick:int=g.ticks;var sites:int=g.sites.size()
 var mask:PackedByteArray=v.sight_now.duplicate();var blocker:Dictionary=g.blockers.duplicate(true)
 v.duel_detailed_keep.reset()
 if not check(old.mesh==mesh and old.layers!=0 and old.global_transform.is_equal_approx(pose) and ray_grid(v,old)==before,"original actual native query and visibility restored"):finish();return
 v.duel_detailed_keep.refresh(v)
 var now:Dictionary=v.duel_detailed_keep.receipt(v);result["rebound"]=now
 if not check(now.actual_visible_detail and now.source_triangles==15600 and now.actual_current_occupied_samples>0 and now.original_query_retained and ray_grid(v,old)==before,"exact fitted actual donor retains 81 real query ray results"):finish();return
 if not check(old.mesh==mesh and old.global_transform.is_equal_approx(pose) and g.bank(0)==bank and g.ticks==tick and g.sites.size()==sites and v.sight_now==mask and g.blockers==blocker,"no model, fog, occupancy, tick, resource or geometry authority change"):finish();return
 if not check(now.actual_materials.all(func(r):return r.diffuse_pixels==2048 and r.normal_pixels==1024 and r.arm_pixels==1024),"four actual HD surface bindings"):finish();return
 result["actual_query_ray_samples"]=before.size()
 finish()
