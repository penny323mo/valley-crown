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
   failed.append("actual role triplanar source unsupported");return null
  return copy
 if m is ShaderMaterial and m.shader!=null and m.shader.code.sha256_text()==GEAR_SHA:
  # Preserve real source RGBA family attribute, opaque normalized fallback.
  # Actual Three role family shader later replaces by exact source marker.
  var mat=StandardMaterial3D.new();mat.resource_name="VC_ACTUAL_GEAR_FAMILY_NORMALIZED";mat.vertex_color_use_as_albedo=true
  mat.vertex_color_is_srgb=false;mat.transparency=BaseMaterial3D.TRANSPARENCY_DISABLED;mat.cull_mode=BaseMaterial3D.CULL_DISABLED
  mat.roughness=.9;mat.metallic=0.;return mat
 failed.append("unknown actual role material "+m.resource_path);return null
func normalize_role(actor:Node3D)->Dictionary:
 var meshes:=0;var family_surfaces:=0;var skinned:=0;var triangles:=0
 # UI allegiance/selection torus are presentation, not part of reusable real
 # source art; exclude these exact direct role root markers exclusively.
 for child:Node in actor.get_children():
  if child is MeshInstance3D and child.mesh is TorusMesh:
   actor.remove_child(child);child.queue_free()
 for child:Node in actor.find_children("*","MeshInstance3D",true,false):
  var node:=child as MeshInstance3D
  if node.mesh==null:continue
  meshes+=1
  if node.skin!=null:skinned+=1
  var original:Mesh=node.mesh
  var mesh:Mesh=original.duplicate(true)
  if mesh==null:failed.append("actual mesh duplicate missing");continue
  for i:int in original.get_surface_count():
   var a:Array=original.surface_get_arrays(i);var index=a[Mesh.ARRAY_INDEX]
   triangles+=int(index.size()/3) if index is PackedInt32Array and not index.is_empty() else int(a[Mesh.ARRAY_VERTEX].size()/3)
   var source:Material=node.get_active_material(i)
   if source is ShaderMaterial:
    var col=a[Mesh.ARRAY_COLOR]
    if not col is PackedColorArray or col.is_empty():failed.append("actual role RGBA family missing");continue
    family_surfaces+=1
   var normalized:Material=normalized_material(source)
   if normalized!=null:
    if mesh is ArrayMesh:mesh.surface_set_material(i,normalized)
    else:node.set_surface_override_material(i,normalized)
  node.mesh=mesh
  # All exact real selected mesh surface materials mounted on mesh resource
  # for GLTF exporter; no runtime scene-wide shader references retained.
  if mesh is ArrayMesh:
   node.material_override=null
   for i:int in mesh.get_surface_count():node.set_surface_override_material(i,null)
 return {"meshes":meshes,"skinned_meshes":skinned,"family_surfaces":family_surfaces,"triangles":triangles}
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
 if not ck(geometry.skinned_meshes>0 and geometry.triangles>0 and failed.is_empty(),"actual role geometry/rig normalized "+role):holder.queue_free();return false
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
