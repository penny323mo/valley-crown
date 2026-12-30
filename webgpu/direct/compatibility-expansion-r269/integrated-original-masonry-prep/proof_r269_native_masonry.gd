extends SceneTree
## One actual normal native 4-player start; no artificial state, grants, or renderer substitution.
var failures:Array[String]=[]
var v
func _initialize():call_deferred("run")
func check(ok:bool,reason:String):
 if not ok:failures.append(reason);printerr("FAIL ",reason)
func _rows(k)->Array:
 var out:Array=[]
 for src:Dictionary in k.actual_stone:
  if not is_instance_valid(src.mesh) or not is_instance_valid(src.mat):continue
  var n:MeshInstance3D=src.mesh;var m:StandardMaterial3D=src.mat
  if n.get_active_material(0)!=m:continue
  out.append({"node":n,"slot":0,"mesh":n.mesh,"material":m,"pose":n.global_transform,"layers":n.layers,"shadow":n.cast_shadow,"diff":m.albedo_texture,"normal":m.normal_texture,"arm":m.ao_texture,"uv":m.uv1_scale,"normal_scale":m.normal_scale,"color":m.albedo_color,"triangles":int((n.mesh as ArrayMesh).surface_get_array_index_len(0)/3)})
 for src:Dictionary in k.curtain_rows:
  if not is_instance_valid(src.mesh) or not is_instance_valid(src.material):continue
  var n:MeshInstance3D=src.mesh;var m:StandardMaterial3D=src.material;var slot:int=src.slot
  if n.get_active_material(slot)!=m:continue
  out.append({"node":n,"slot":slot,"mesh":n.mesh,"material":m,"pose":n.global_transform,"layers":n.layers,"shadow":n.cast_shadow,"diff":m.albedo_texture,"normal":m.normal_texture,"arm":m.ao_texture,"uv":m.uv1_scale,"normal_scale":m.normal_scale,"color":m.albedo_color,"triangles":int((n.mesh as ArrayMesh).surface_get_array_index_len(slot)/3)})
 return out
func run():
 var p:=load("res://frontier_r51_spacing_view.tscn") as PackedScene
 v=p.instantiate();root.add_child(v);await process_frame
 check(v.start_lab(4,true),"actual four-player start")
 if not failures.is_empty():quit(1);return
 var model:int=v.sim.get_instance_id();var began:=Time.get_ticks_msec()
 var initial:Array=[];var initial_tick:int=-1;var result:Dictionary={}
 var before_query:Mesh;var before_query_pose:Transform3D
 while Time.get_ticks_msec()-began<42000 and v.sim.ticks<=160:
  await process_frame
  if v.sim.get_instance_id()!=model:break
  var k=v.r78_detailed_keep
  if initial.is_empty() and k.current_visible_detail(v):
   var rows:=_rows(k)
   if rows.size()==3 and rows.all(func(r):return r.normal!=null and r.arm!=null and r.normal.get_size()==Vector2(1024,1024) and r.arm.get_size()==Vector2(1024,1024) and r.diff.get_size()==Vector2(2048,2048)):
    initial=rows;initial_tick=v.sim.ticks;before_query=k.original.mesh;before_query_pose=k.original.global_transform
  result=k.receipt(v)
  if result.r263_original_fort_masonry.actual_current_bound or not result.r263_original_fort_masonry.error.is_empty():break
 v.set_process(false)
 var k=v.r78_detailed_keep
 var current:=_rows(k)
 var proof:Array=[];var total:int=0
 check(initial.size()==3,"actual prior 1K native masonry observed before change")
 check(current.size()==3 and result.get("r263_original_fort_masonry",{}).get("actual_current_bound",false),"actual upgraded three native material instances bound")
 check(v.sim.get_instance_id()==model and v.sim.ticks>=40 and initial_tick>=0,"actual same native model and ordinary elapsed battle tick")
 check(k.current_visible_detail(v) and k.original.mesh==before_query and k.original.global_transform.is_equal_approx(before_query_pose),"actual original query and visible own castle retained")
 if initial.size()==3 and current.size()==3:
  for j:int in range(3):
   var a:Dictionary=initial[j];var b:Dictionary=current[j]
   var n:Texture2D=b.normal;var arm:Texture2D=b.arm
   check(a.node==b.node and a.slot==b.slot and a.mesh==b.mesh and a.pose.is_equal_approx(b.pose) and a.layers==b.layers and a.shadow==b.shadow and a.diff==b.diff and a.uv.is_equal_approx(b.uv) and is_equal_approx(a.normal_scale,b.normal_scale) and a.color.is_equal_approx(b.color) and a.triangles==b.triangles and a.material!=b.material,"actual same mesh/pose/shadow/diff/UV/tint, new material "+str(j))
   var materials_ok:bool=n!=null and arm!=null and n.get_size()==Vector2(2048,2048) and arm.get_size()==Vector2(2048,2048) and n.resource_name.contains("86fbbf2cbac7dd3975860ed6a7805d6fcaddaa214de5336821e36f67b36bec0f") and arm.resource_name.contains("41b149fc7f1668a4e98d2bcd508c4fff445b64dc6a2681a7e61b5bb6fd9239de") and b.material.roughness_texture==arm and b.material.ao_texture==arm
   check(materials_ok,"actual current original 2K assigned normal and ARM "+str(j))
   total+=int(b.triangles)
   proof.append({"slot":b.slot,"triangles":b.triangles,"old_aux_pixels":[a.normal.get_width(),a.arm.get_width()],"current_dims":[b.diff.get_width(),n.get_width() if n!=null else 0,arm.get_width() if arm!=null else 0],"same_actual_mesh_pose_material_coordinates":materials_ok})
 check(total==9766,"actual main 7232 and curtain 2534 triangles")
 print("R269_NATIVE_MASONRY "+JSON.stringify({"schema":"vc-r269-actual-native-original-fort-masonry/1","pass":failures.is_empty(),"failures":failures,"initial_tick":initial_tick,"actual_final_tick":v.sim.ticks,"actual_model_same":v.sim.get_instance_id()==model,"actual_receipt":result,"actual_material_rows":proof,"actual_triangles":total,"actual_elapsed_ms":Time.get_ticks_msec()-began,"actual_raster":false,"phone_verified":false,"public":false,"actual_fixture_grants":false,"actual_fixture_position_change":false,"actual_fixture_fog_change":false}))
 if is_instance_valid(v):root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
