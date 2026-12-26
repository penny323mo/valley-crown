extends SceneTree
## Actual reusable role-only exporter. No live map, no players, hidden state,
## stock positions, terrain or match simulation loaded. Use admitted actual
## R180 official PCK or exact read-only native overlay. Root only engine.
const Units=preload("res://frontier_units.gd")
const Readability=preload("res://frontier_unit_readability.gd")
const Silhouette=preload("res://frontier_realm_unit_silhouette_art.gd")
const GEAR_SHA="2de8218694f55c225a4ad75d25edbabadda3b2cd19f0055833156b8dce2342b4"
var failed:Array=[]
var rows:Array=[]
var total_output:int=0
const MAX_ROLE_BYTES:int=4*1024*1024
const MAX_TOTAL_BYTES:int=12*1024*1024
func _initialize()->void:run.call_deferred()
func ck(ok:bool,label:String)->bool:
 print("R181 ROLE CATALOG ","PASS " if ok else "HOLD ",label)
 if not ok:failed.append(label)
 return ok
func normalized_material(m:Material)->Material:
 if m==null:return null
 if m is StandardMaterial3D:
  var copy=m.duplicate() as StandardMaterial3D
  # Procedural Godot triplanar semantics require explicit future Web port;
  # UV-less materials are not silently invented.
  if copy.uv1_triplanar:
   # Actual material textures preserved, only normalized source projection.
   copy.uv1_triplanar=false;copy.uv1_world_triplanar=false;copy.uv1_scale=Vector3.ONE;copy.uv1_offset=Vector3.ZERO
  return copy
 if m is ShaderMaterial and m.shader!=null and m.shader.code.sha256_text()==GEAR_SHA:
  # Preserve real source RGBA family attribute, opaque normalized fallback.
  # Actual Three role family shader later replaces by exact source marker.
  var mat=StandardMaterial3D.new();mat.resource_name="VC_ACTUAL_GEAR_FAMILY_NORMALIZED";mat.vertex_color_use_as_albedo=true
  mat.vertex_color_is_srgb=false;mat.transparency=BaseMaterial3D.TRANSPARENCY_DISABLED;mat.cull_mode=BaseMaterial3D.CULL_DISABLED
  mat.roughness=.9;mat.metallic=0.;return mat
 failed.append("unknown actual role material "+m.resource_path);return null
func triplanar_arrays(a:Array,src:StandardMaterial3D,node:MeshInstance3D)->Array:
 var ps:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
 var ns:PackedVector3Array=a[Mesh.ARRAY_NORMAL] if a[Mesh.ARRAY_NORMAL] is PackedVector3Array else PackedVector3Array()
 if ps.is_empty() or ns.size()!=ps.size():failed.append("actual triplanar mesh position/normal count");return []
 var before:=a.duplicate(true)
 var uv:=PackedVector2Array();uv.resize(ps.size())
 var tangents:=PackedFloat32Array();tangents.resize(ps.size()*4)
 var tr:Transform3D=node.global_transform if src.uv1_world_triplanar else Transform3D.IDENTITY
 var normal_basis:Basis=tr.basis.inverse().transposed()
 var scale:Vector3=src.uv1_scale;var off:Vector3=src.uv1_offset
 for i:int in ps.size():
  var p:Vector3=tr*ps[i]
  var n:Vector3=(normal_basis*ns[i]).normalized()
  var u:=Vector3.RIGHT;var v:=Vector3.UP
  if absf(n.y)>=maxf(absf(n.x),absf(n.z)):
   uv[i]=Vector2(p.x*scale.x+off.x,p.z*scale.z+off.z);v=Vector3.BACK
  elif absf(n.x)>=absf(n.z):
   uv[i]=Vector2(p.z*scale.z+off.z,p.y*scale.y+off.y);u=Vector3.BACK
  else:uv[i]=Vector2(p.x*scale.x+off.x,p.y*scale.y+off.y)
  var local_u:Vector3=tr.basis.inverse()*u
  var local_v:Vector3=tr.basis.inverse()*v
  var nn:Vector3=ns[i].normalized()
  var tangent:Vector3=(local_u-nn*nn.dot(local_u)).normalized()
  if tangent.length_squared()<.9 or not uv[i].is_finite():failed.append("actual triplanar tangent/UV invalid");return []
  tangents[i*4]=tangent.x;tangents[i*4+1]=tangent.y;tangents[i*4+2]=tangent.z;tangents[i*4+3]=1. if nn.cross(tangent).dot(local_v)>=0. else -1.
 a[Mesh.ARRAY_TEX_UV]=uv;a[Mesh.ARRAY_TANGENT]=tangents
 for i:int in a.size():
  if i!=Mesh.ARRAY_TEX_UV and i!=Mesh.ARRAY_TANGENT and a[i]!=before[i]:failed.append("actual role non-UV/tangent data changed");return []
 return a
func normalize_role(actor:Node3D)->Dictionary:
 var meshes:=0;var family_surfaces:=0;var skinned:=0;var triangles:=0;var normalized_triplanar:Array=[]
 for child:Node in actor.get_children():
  if child is MeshInstance3D and child.mesh is TorusMesh:
   actor.remove_child(child);child.queue_free()
 for child:Node in actor.find_children("*","MeshInstance3D",true,false):
  var node:=child as MeshInstance3D
  if node.mesh==null:continue
  meshes+=1
  if node.skin!=null:skinned+=1
  var original:Mesh=node.mesh;var needs_remap:=false
  for i:int in original.get_surface_count():
   var source:Material=node.get_active_material(i)
   if source is StandardMaterial3D and source.uv1_triplanar:needs_remap=true
  var mesh:Mesh=original.duplicate(true)
  if needs_remap:
   var rebuilt:=ArrayMesh.new()
   if original is ArrayMesh:
    rebuilt.blend_shape_mode=original.blend_shape_mode
    for b:int in original.get_blend_shape_count():rebuilt.add_blend_shape(original.get_blend_shape_name(b))
   mesh=rebuilt
  if mesh==null:failed.append("actual mesh duplicate missing");continue
  for i:int in original.get_surface_count():
   var a:Array=original.surface_get_arrays(i);var index=a[Mesh.ARRAY_INDEX]
   triangles+=int(index.size()/3) if index is PackedInt32Array and not index.is_empty() else int(a[Mesh.ARRAY_VERTEX].size()/3)
   var source:Material=node.get_active_material(i)
   if source is ShaderMaterial:
    var col=a[Mesh.ARRAY_COLOR]
    if not col is PackedColorArray or col.is_empty():failed.append("actual role RGBA family missing");continue
    family_surfaces+=1
   if needs_remap:
    if source is StandardMaterial3D and source.uv1_triplanar:
     a=triplanar_arrays(a,source,node)
     if a.is_empty():continue
     normalized_triplanar.append({"node":str(actor.get_path_to(node)),"surface":i,"source_material":source.resource_path,"world_triplanar":source.uv1_world_triplanar,"source_texture":source.albedo_texture.resource_path if source.albedo_texture!=null else "","vertices":a[Mesh.ARRAY_VERTEX].size(),"only_uv_and_tangent_changed":true,"source_shader_blend_equivalence":false,"godot_internal_lod_metadata_not_exported":true})
    var blend:Array[Array]=[]
    var lods:Dictionary={}
    var primitive:int=Mesh.PRIMITIVE_TRIANGLES
    if original is ArrayMesh:
     # Godot 4.6.3 actual ArrayMesh exposes source base arrays and blend
     # shapes; no surface_get_lods in runtime. GLB transports real base
     # geometry, not Godot-specific internal LOD metadata.
     blend=original.surface_get_blend_shape_arrays(i);primitive=original.surface_get_primitive_type(i)
    mesh.add_surface_from_arrays(primitive,a,blend,lods)
    if mesh.get_surface_count()!=i+1:failed.append("actual rebuilt surface count");continue
   var normalized:Material=normalized_material(source)
   if normalized!=null:
    if mesh is ArrayMesh:mesh.surface_set_material(i,normalized)
    else:node.set_surface_override_material(i,normalized)
  node.mesh=mesh
  if mesh is ArrayMesh:
   node.material_override=null
   for i:int in mesh.get_surface_count():node.set_surface_override_material(i,null)
 return {"meshes":meshes,"skinned_meshes":skinned,"family_surfaces":family_surfaces,"triangles":triangles,"actual_normalized_triplanar_surfaces":normalized_triplanar}
func export_role(out:String,role:String,team:int)->bool:
 var holder:=Node3D.new();holder.name="ReusableRole_"+role+"_"+str(team);root.add_child(holder)
 # Existing ordinary current weathered role factory flags; no new body model,
 # rig generation or source substitution. The current worker is licensed native Vinish.
 var native_farmer:bool=role=="worker"
 var actor:Node3D=Units.build("labor" if native_farmer else role,team,holder,"wardens" if team==0 else "riders",native_farmer,false,true,true,role=="bow")
 if not ck(is_instance_valid(actor),"actual role factory "+role+" team"+str(team)):holder.queue_free();return false
 Readability.apply(actor,role);Silhouette.apply(actor,role,team,true)
 var anim:AnimationPlayer=actor.get_meta("rig_anim",null)
 if not ck(is_instance_valid(anim),"actual role animation player "+role):holder.queue_free();return false
 var clips:Dictionary={}
 for clip:String in anim.get_animation_list():
  var a:Animation=anim.get_animation(clip)
  clips[clip]={"length":a.length,"tracks":a.get_track_count(),"loop":int(a.loop_mode)}
 var required:Array=["Idle","Walk","Run","build","repair","carry_walk","gather_food","gather_wood"] if native_farmer else ["idle","walk","attack"]
 for clip:String in required:
  if not ck(clips.has(clip) and clips[clip].tracks>0 and clips[clip].length>0,"actual source role clip "+role+"/"+clip):holder.queue_free();return false
 var geometry:=normalize_role(actor)
 if not ck(int(geometry.get("skinned_meshes",0))>0 and int(geometry.get("triangles",0))>0 and failed.is_empty(),"actual role geometry/rig normalized "+role):holder.queue_free();return false
 # Export every source clip via actual GLTFDocument; actual result parser
 # must independently confirm real skins, tracks, names and RGBA preservation.
 var doc:=GLTFDocument.new();var state:=GLTFState.new()
 var file:=out.path_join(role+"-team"+str(team)+".glb")
 if not ck(doc.append_from_scene(holder,state)==OK,"actual GLTF document role "+role):holder.queue_free();return false
 if not ck(doc.write_to_filesystem(state,file)==OK and FileAccess.file_exists(file),"actual reusable role GLB "+role):holder.queue_free();return false
 var f:=FileAccess.open(file,FileAccess.READ);var size:int=f.get_length();f.close()
 total_output+=size
 if not ck(size<=MAX_ROLE_BYTES and total_output<=MAX_TOTAL_BYTES,"actual role output bounded "+str(total_output)):
  holder.queue_free();return false
 rows.append({"role":role,"team":team,"file":file.get_file(),"bytes":size,"sha256":FileAccess.get_sha256(file),"source_clips":clips,"source_geometry":geometry,"source_native_farmer":native_farmer,"actual_role_factory":true,"whole_world_scene":false,"animation_export_validation_pending":true,"actual_material_equivalence":false})
 holder.queue_free();await process_frame
 return true
func run():
 var out:=OS.get_environment("VC_R181_EXPORT_DIR")
 if out.is_empty() or not DirAccess.dir_exists_absolute(out):quit(2);return
 for team:int in [0,1]:
  for role:String in ["worker","spear","bow"]:
   if not await export_role(out,role,team):
    var f0:=FileAccess.open(out.path_join("role-export-receipt.json"),FileAccess.WRITE);f0.store_string(JSON.stringify({"status":"HOLD","rows":rows,"failures":failed}));f0.close();quit(1);return
 var f:=FileAccess.open(out.path_join("role-export-receipt.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"status":"ACTUAL_ROLE_EXPORT_PENDING_INDEPENDENT_GLB_VALIDATION","rows":rows,"failures":failed,"no_live_world_geometry":true,"public":false},"  "));f.close();quit(0)
