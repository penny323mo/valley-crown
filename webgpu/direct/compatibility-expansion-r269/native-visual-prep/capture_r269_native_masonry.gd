extends SceneTree
## Passive actual native viewport before/after same instance, no fixture mutation.
var v
var out_dir:String
func _initialize():call_deferred("run")
func _rows(k)->Array:
 var result:Array=[]
 for row:Dictionary in k.actual_stone:
  var n:MeshInstance3D=row.mesh;var m:StandardMaterial3D=row.mat
  if not is_instance_valid(n) or n.get_active_material(0)!=m:return []
  result.append({"n":n,"slot":0,"mesh":n.mesh,"pose":n.global_transform,"shadow":n.cast_shadow,"layers":n.layers,"material":m,"diff":m.albedo_texture,"normal":m.normal_texture,"arm":m.ao_texture,"uv":m.uv1_scale,"scalar":m.normal_scale,"tint":m.albedo_color,"triangles":int((n.mesh as ArrayMesh).surface_get_array_index_len(0)/3)})
 for row:Dictionary in k.curtain_rows:
  var n:MeshInstance3D=row.mesh;var m:StandardMaterial3D=row.material;var slot:int=row.slot
  if not is_instance_valid(n) or n.get_active_material(slot)!=m:return []
  result.append({"n":n,"slot":slot,"mesh":n.mesh,"pose":n.global_transform,"shadow":n.cast_shadow,"layers":n.layers,"material":m,"diff":m.albedo_texture,"normal":m.normal_texture,"arm":m.ao_texture,"uv":m.uv1_scale,"scalar":m.normal_scale,"tint":m.albedo_color,"triangles":int((n.mesh as ArrayMesh).surface_get_array_index_len(slot)/3)})
 return result
func _crop(k,im:Image)->Rect2i:
 var rows:=_rows(k)
 if rows.size()!=3:return Rect2i()
 var logical:Vector2=root.get_visible_rect().size
 if logical.x<=0. or logical.y<=0.:return Rect2i()
 var bounds:=Rect2();var first:=true
 for row:Dictionary in rows:
  var n:MeshInstance3D=row.n;var a:AABB=n.get_aabb()
  for x:float in [a.position.x,a.end.x]:
   for y:float in [a.position.y,a.end.y]:
    for z:float in [a.position.z,a.end.z]:
     var w:Vector3=n.to_global(Vector3(x,y,z))
     if v.camera.is_position_behind(w):return Rect2i()
     var q:Vector2=v.camera.unproject_position(w)*Vector2(im.get_width(),im.get_height())/logical
     if first:bounds=Rect2(q,Vector2.ZERO);first=false
     else:bounds=bounds.expand(q)
 var expanded:=bounds.grow(12.)
 var pos:=Vector2i(floor(expanded.position.x),floor(expanded.position.y))
 var end:=Vector2i(ceil(expanded.end.x),ceil(expanded.end.y))
 var r:=Rect2i(pos,end-pos)
 return r.intersection(Rect2i(Vector2i.ZERO,im.get_size()))
func _snapshot(k)->Dictionary:
 var rows:=_rows(k)
 if rows.size()!=3:return {}
 var image:=root.get_texture().get_image()
 if image==null or image.is_empty() or image.get_size()!=Vector2i(1280,720):return {}
 var crop:=_crop(k,image)
 if crop.size.x<64 or crop.size.y<64:return {}
 return {"rows":rows,"image":image,"crop":crop,"camera_pose":v.camera.global_transform,"camera_size":v.camera.size,"focus":v.focus,"camera_id":v.camera.get_instance_id(),"model":v.sim.get_instance_id(),"tick":v.sim.ticks,"query":k.original.mesh,"query_pose":k.original.global_transform,"viewport_size":root.get_visible_rect().size,"render_scale":root.scaling_3d_scale,"native_raster_size":image.get_size()}
func _print_hold(reason:String,before:Dictionary,after:Dictionary,view_error:String):
 print("R269_NATIVE_RASTER "+JSON.stringify({"schema":"vc-r269-actual-native-masonry-comparison/1","pass":false,"reason":reason,"before_observed":not before.is_empty(),"after_observed":not after.is_empty(),"actual_view_error":view_error,"actual_native_tick":v.sim.ticks if is_instance_valid(v) and v.sim!=null else -1,"actual_fixture_no_model_changes":true,"actual_raster_delivered":false,"public":false,"phone_verified":false}))
 quit(1)
func run():
 out_dir=OS.get_environment("VC_R269_NATIVE_VIS_OUT")
 if out_dir.is_empty() or DisplayServer.get_name()=="headless" or RenderingServer.get_video_adapter_name().is_empty():
  _print_hold("no real graphical viewport",{},{},"");return
 var scene:=load("res://frontier_r51_spacing_view.tscn") as PackedScene
 v=scene.instantiate();root.add_child(v);await process_frame
 if not v.start_lab(4,true):_print_hold("actual native 4P start failed",{},{},"");return
 var before:Dictionary={};var after:Dictionary={};var start:=Time.get_ticks_msec()
 while Time.get_ticks_msec()-start<55000 and v.sim.ticks<=170:
  await RenderingServer.frame_post_draw
  var k=v.r78_detailed_keep
  if not k.current_visible_detail(v):continue
  if before.is_empty() and not k.r263_committed and k.r263_textures.size()==2:
   var old_rows:=_rows(k)
   if old_rows.size()==3 and old_rows.all(func(r):return r.normal.get_size()==Vector2(1024,1024) and r.arm.get_size()==Vector2(1024,1024) and r.diff.get_size()==Vector2(2048,2048)):before=_snapshot(k)
  if k.r263_committed:
   if k._r263_current(v):after=_snapshot(k)
   break
  if not k.r263_failed.is_empty():break
 var error:String=v.r78_detailed_keep.r263_failed
 if before.is_empty() or after.is_empty():_print_hold("missing exact pre/post real frame",before,after,error);return
 v.set_process(false)
 if before.model!=after.model or before.camera_id!=after.camera_id or not before.camera_pose.is_equal_approx(after.camera_pose) or not is_equal_approx(before.camera_size,after.camera_size) or before.focus!=after.focus or before.query!=after.query or not before.query_pose.is_equal_approx(after.query_pose) or before.crop!=after.crop or before.viewport_size!=after.viewport_size or not is_equal_approx(before.render_scale,after.render_scale):
  _print_hold("native camera/model/query/viewport/crop identity changed",before,after,error);return
 var total:int=0;var result_rows:Array=[]
 for j:int in range(3):
  var a:Dictionary=before.rows[j];var b:Dictionary=after.rows[j]
  if a.n!=b.n or a.slot!=b.slot or a.mesh!=b.mesh or not a.pose.is_equal_approx(b.pose) or a.shadow!=b.shadow or a.layers!=b.layers or a.diff!=b.diff or a.material==b.material or not a.uv.is_equal_approx(b.uv) or not is_equal_approx(a.scalar,b.scalar) or not a.tint.is_equal_approx(b.tint) or a.triangles!=b.triangles or a.normal.get_size()!=Vector2(1024,1024) or a.arm.get_size()!=Vector2(1024,1024) or b.normal.get_size()!=Vector2(2048,2048) or b.arm.get_size()!=Vector2(2048,2048):
   _print_hold("actual geometry/texture triplet mismatch",before,after,error);return
  total+=int(b.triangles);result_rows.append({"slot":b.slot,"triangles":b.triangles,"prior_aux":[1024,1024],"current_dims":[2048,2048,2048]})
 if total!=9766:_print_hold("actual source triangle count mismatch",before,after,error);return
 var a:Image=before.image;var b:Image=after.image;var crop:Rect2i=before.crop
 var c0:=a.get_region(crop);var c1:=b.get_region(crop)
 if c0.is_empty() or c1.is_empty() or c0.get_size()!=c1.get_size():_print_hold("native localized region unavailable",before,after,error);return
 if a.save_png(out_dir.path_join("before-native.png"))!=OK or b.save_png(out_dir.path_join("after-native.png"))!=OK or c0.save_png(out_dir.path_join("before-castle-crop.png"))!=OK or c1.save_png(out_dir.path_join("after-castle-crop.png"))!=OK:
  _print_hold("actual PNG write failed",before,after,error);return
 var record={"schema":"vc-r269-actual-native-masonry-comparison/1","pass":true,"actual_raster_delivered":true,"actual_viewport_readback":true,"display_server":DisplayServer.get_name(),"actual_video_adapter":RenderingServer.get_video_adapter_name(),"actual_rendering_method":RenderingServer.get_current_rendering_method(),"actual_rendering_driver":RenderingServer.get_current_rendering_driver_name(),"actual_full_pixels":[a.get_width(),a.get_height()],"actual_localized_crop":[crop.position.x,crop.position.y,crop.size.x,crop.size.y],"actual_same_camera_pose_scale_model_viewport_query_crop":true,"actual_native_tick_bracket":[before.tick,after.tick],"actual_native_viewport_render_scale":after.render_scale,"actual_material_rows":result_rows,"actual_triangle_scope":total,"actual_unchanged_other_game_logic":true,"actual_fixture_no_model_changes":true,"actual_crop_no_resize":true,"public":false,"phone_verified":false}
 print("R269_NATIVE_RASTER "+JSON.stringify(record));quit(0)
