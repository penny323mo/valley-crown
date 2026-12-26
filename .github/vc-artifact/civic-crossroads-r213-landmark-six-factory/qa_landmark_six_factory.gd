extends SceneTree
## Actual authorized authored landmark source factory prototypes only.
## No game, owner, position, fog, stock or simulation is manufactured.
const Landmark=preload("res://frontier_team_landmark.gd")
const View=preload("res://frontier_team_view.gd")
const SOURCE_SHA:="bf98686dfbfecc850610823c9a91368f162b7b64725f4ca8e7ae129efb279ca2"
var checks:=0
var failures:Array=[]
var rows:Array=[]
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1
 if not ok:failures.append(msg);print("R213 HOLD ",msg)
 return ok
func digest(b:PackedByteArray)->String:
 var h:=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func rgba(c:Color)->Array:return [c.r,c.g,c.b,c.a]
func emit(out:String):
 var f:=FileAccess.open(out.path_join("receipt.json"),FileAccess.WRITE)
 if f==null:quit(4);return
 f.store_string(JSON.stringify({"schema":"vc-r213-actual-authored-flag-factory/1","checks":checks,"failures":failures,"rows":rows,"actual_world_geometry":false,"actual_simulation":false,"asset_only":true,"public":false},"  ",true));f.close();quit(0 if failures.is_empty() else 1)
func run():
 var out:=OS.get_environment("VC_ASSET_OUT")
 if DisplayServer.get_name()!="headless" or not out.is_absolute_path() or not DirAccess.dir_exists_absolute(out) or FileAccess.file_exists(out.path_join("receipt.json")):quit(2);return
 var palette: Array=[Color("#d3bd87"),View.TEAMS[0],View.TEAMS[1]]
 if not ck(palette==[Color("#d3bd87"),Color("#71a8bb"),Color("#ca7266")],"actual source native team palette"):
  emit(out);return
 var factory:=Landmark.new();var reference:Dictionary={}
 for central:bool in [true,false]:
  var shape:="central" if central else "outer"
  for team:int in [-1,0,1]:
   var tint:Color=palette[team+1]
   var original:=factory.create(central,Vector2.ZERO)
   factory.set_color(original,tint)
   var target:=Node3D.new();target.name="ActualReusableLocalStatic"
   var source_geometry:Array=[];var materials:Array=[];var triangles:=0
   if not ck(original.transform==Transform3D.IDENTITY and original.get_child_count()==2,"actual local source geometry only"):
    original.free();target.free();emit(out);return
   for i:int in 2:
    var node:=original.get_child(i) as MeshInstance3D
    var mesh:=node.mesh as ArrayMesh;var mat:=node.get_active_material(0) as StandardMaterial3D
    if not ck(mesh!=null and mat!=null and node.transform==Transform3D.IDENTITY and mesh.get_surface_count()==1 and mesh.surface_get_primitive_type(0)==Mesh.PRIMITIVE_TRIANGLES and mat.vertex_color_use_as_albedo and mat.vertex_color_is_srgb and not mat.uv1_triplanar and mat.albedo_texture==null,"actual authored triangle arrays and source PBR"):
     original.free();target.free();emit(out);return
    var arr:Array=mesh.surface_get_arrays(0);var ix:Variant=arr[Mesh.ARRAY_INDEX];var count:int=ix.size() if ix is PackedInt32Array and not ix.is_empty() else arr[Mesh.ARRAY_VERTEX].size()
    if not ck(count>0 and count%3==0 and arr[Mesh.ARRAY_VERTEX].size()==arr[Mesh.ARRAY_NORMAL].size() and arr[Mesh.ARRAY_VERTEX].size()==arr[Mesh.ARRAY_COLOR].size(),"actual exact complete vertex/normal/color triangles"):
     original.free();target.free();emit(out);return
    triangles+=int(count/3);source_geometry.append({"source_node":str(node.name),"arrays_sha256":digest(var_to_bytes(arr)),"triangles":int(count/3)})
    materials.append({"source_node":str(node.name),"albedo_srgb":rgba(mat.albedo_color),"albedo_linear":rgba(mat.albedo_color.srgb_to_linear()),"roughness":mat.roughness,"metallic":mat.metallic,"cull_mode":int(mat.cull_mode),"vertex_color_use_as_albedo":mat.vertex_color_use_as_albedo,"vertex_color_is_srgb":mat.vertex_color_is_srgb})
    var duplicate:=ArrayMesh.new();duplicate.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr);duplicate.surface_set_material(0,mat.duplicate(false))
    var child:=MeshInstance3D.new();child.name="ActualStaticMesh_%03d"%i;child.mesh=duplicate;target.add_child(child)
   ck(triangles==(748 if central else 174),"actual central/outer triangle count equals prior observed native asset")
   ck(materials[0].albedo_srgb==[1.0,1.0,1.0,1.0] and materials[1].albedo_srgb==rgba(tint) and materials[0].cull_mode==0 and materials[1].cull_mode==2,"actual factory only Pennant differs by tint")
   if reference.has(shape):ck(reference[shape]==source_geometry,"exact source mesh arrays unchanged across all ownership styles")
   else:reference[shape]=source_geometry
   original.free()
   var doc:=GLTFDocument.new();var state:=GLTFState.new()
   if not ck(doc.append_from_scene(target,state)==OK,"actual Godot GLB source factory export"):
    target.free();emit(out);return
   var b:=doc.generate_buffer(state);target.free()
   var owner:="neutral" if team<0 else str(team);var key:="flag:"+shape+":team:"+owner;var file:=key.replace(":","-")+".glb"
   if not ck(not b.is_empty() and b.size()<150000 and not FileAccess.file_exists(out.path_join(file)),"actual bounded unique GLB prototype"):
    emit(out);return
   var f:=FileAccess.open(out.path_join(file),FileAccess.WRITE)
   if not ck(f!=null,"actual prototype output writable"):emit(out);return
   f.store_buffer(b);f.close()
   rows.append({"key":key,"category":"static","file":file,"bytes":b.size(),"sha256":digest(b),"flag_shape":shape,"flag_owner_team":team,"flag_tint_hex":"#"+tint.to_html(false),"triangles":triangles,"source_geometry":source_geometry,"source_materials":materials,"actual_reusable_audit":false,"actual_flag_source_factory_audit":false,"source_license_pins":[{"path":"rebuild/frontier_team_landmark.gd","sha256":SOURCE_SHA,"bytes":9094,"scope":"actual authored presentation source no third-party mesh"}],"world_geometry":false,"dynamic_pose_required":true})
 ck(rows.size()==6,"six distinct actual reusable flag prototypes complete")
 emit(out)
