extends SceneTree
## Actual native material binding only. No raster/phone claim, no gameplay grants.
const Scene=preload("res://frontier_r62_duel_art_view.tscn")
const Scope=preload("res://frontier_r62_duel_art_scope.gd")
var failures:Array[String]=[]
var result:Dictionary={"schema":"vc-r93-duel-ground-relief-native/1","actual_raster_verified":false,"pass":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func finish():
 result.merge({"pass":failures.is_empty(),"failures":failures},true)
 print("R93_DUEL_GROUND_RELIEF_PROOF ",JSON.stringify(result));quit(0 if failures.is_empty() else 1)
func native_state(v)->Array:
 var g=v.sim
 return [g.ticks,g.bank(0),g.bank(1),g.people.hash(),g.sites.hash(),g.map.artery_cells.hash(),hash(v.sight_now),hash(v.sight_then)]
func run():
 root.size=Vector2i(1168,540)
 var v=Scene.instantiate();root.add_child(v);await process_frame
 v.title_new.pressed.emit()
 for i:int in 8:
  await process_frame
  if Scope.active_view(v):break
 v.set_process(false)
 if not check(Scope.active_view(v),"actual exact native duel scene"):finish();return
 v.refresh(0.)
 for i:int in 3:await process_frame
 var r:Dictionary=v.duel_product_materials.receipt(v)
 result["material"]=r
 if not check(r.actual_ground_bound and r.actual_ground_normals_bound and r.ground_sizes==[2048,2048] and r.ground_normal_sizes==[2048,2048],"actual original 2K diffuse and normal textures"):finish();return
 var m:ShaderMaterial=v.product_landscape.material
 var surf:MeshInstance3D=v.world.find_child("ContinuousLandscape",true,false)
 if not check(surf!=null and surf.material_override==m and m.get_shader_parameter("sight_cells")==v.sight_texture,"actual ground mesh and authoritative same sight texture"):finish();return
 var normal_a:Texture2D=m.get_shader_parameter("r93_meadow_normal")
 var normal_b:Texture2D=m.get_shader_parameter("r93_track_normal")
 result["normal_mips"]=[normal_a.get_image().get_mipmap_count(),normal_b.get_image().get_mipmap_count()]
 if not check(result.normal_mips==[11,11],"actual mip chain from originals"):finish();return
 var geometry:Mesh=surf.mesh
 var before:Array=native_state(v)
 var masks:Array=[m.get_shader_parameter("sight_cells"),m.get_shader_parameter("civic_legal"),m.get_shader_parameter("mature_road_atlas"),m.get_shader_parameter("projected_wheel_atlas"),m.get_shader_parameter("paid_court_authority"),m.get_shader_parameter("timber_gate_authority")]
 m.set_shader_parameter("r93_ground_photo_relief",false)
 var off:Dictionary=v.duel_product_materials.receipt(v)
 m.set_shader_parameter("r93_ground_photo_relief",true)
 var on:Dictionary=v.duel_product_materials.receipt(v)
 result["fallback_and_rebind"]=not off.actual_ground_normals_bound and off.actual_ground_bound and on.actual_ground_normals_bound
 result["authority_unchanged"]=native_state(v)==before and surf.mesh==geometry and masks==[m.get_shader_parameter("sight_cells"),m.get_shader_parameter("civic_legal"),m.get_shader_parameter("mature_road_atlas"),m.get_shader_parameter("projected_wheel_atlas"),m.get_shader_parameter("paid_court_authority"),m.get_shader_parameter("timber_gate_authority")]
 check(result.fallback_and_rebind and result.authority_unchanged,"material toggle preserves exact native state, masks and geometry")
 v.queue_free();await process_frame
 finish()
