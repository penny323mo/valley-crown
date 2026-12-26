extends SceneTree
## Exact current original Valley Crown sculpture/gait only. Real source
## factory and source phase sampling; no new gameplay, model or map.
const Units=preload("res://frontier_units.gd")
const Mount=preload("res://frontier_mount.gd")
var failures:Array=[]
var rows:Array=[]
func _initialize():run.call_deferred()
func ck(ok:bool,label:String)->bool:
 print("VC_ORIGINAL_CAVALRY ", "PASS " if ok else "HOLD ",label)
 if not ok:failures.append(label)
 return ok
func stable_names(n:Node,seq:Array):
 for c:Node in n.get_children():
  seq[0]+=1
  c.name="Part_%04d"%seq[0]+"_"+String(c.name).replace("@","_")
  stable_names(c,seq)
func collect(n:Node,out:Array):
 for c:Node in n.get_children():
  if c is Node3D:out.append(c)
  collect(c,out)
func native_mesh_evidence(actor:Node3D)->Dictionary:
 var tri:int=0
 var mats:Dictionary={}
 var meshes:int=0
 for c:Node in actor.find_children("*","MeshInstance3D",true,false):
  var n:MeshInstance3D=c
  if n.mesh==null:return {}
  meshes+=1
  for q:int in n.mesh.get_surface_count():
   var a:Array=n.mesh.surface_get_arrays(q)
   var idx=a[Mesh.ARRAY_INDEX]
   tri+=int(idx.size()/3) if idx is PackedInt32Array and not idx.is_empty() else int(a[Mesh.ARRAY_VERTEX].size()/3)
   var m:Material=n.get_active_material(q)
   if not m is StandardMaterial3D:return {}
   var sm:StandardMaterial3D=m
   mats[str(actor.get_path_to(n))+":"+str(q)]={"albedo":[sm.albedo_color.r,sm.albedo_color.g,sm.albedo_color.b,sm.albedo_color.a],"roughness":sm.roughness,"metallic":sm.metallic,"vertex_color":sm.vertex_color_use_as_albedo,"source_texture":sm.albedo_texture.resource_path if sm.albedo_texture!=null else ""}
 return {"triangles":tri,"meshes":meshes,"actual_material_rows":mats}
func pose_clip(actor:Node3D,nodes:Array,kind:String)->Animation:
 var a:=Animation.new()
 var duration:float=TAU/17.0 if kind=="walk" else 1.0
 a.length=duration
 a.loop_mode=Animation.LOOP_LINEAR if kind!="attack" else Animation.LOOP_NONE
 var steps:int=24 if kind=="walk" else 16
 var tracks:Array=[]
 for n:Node3D in nodes:
  var p:=NodePath(String(actor.get_path_to(n)))
  var it:int=a.add_track(Animation.TYPE_POSITION_3D);a.track_set_path(it,p)
  var ir:int=a.add_track(Animation.TYPE_ROTATION_3D);a.track_set_path(ir,p)
  var iscale:int=a.add_track(Animation.TYPE_SCALE_3D);a.track_set_path(iscale,p)
  tracks.append([it,ir,iscale])
 for step:int in steps+1:
  var u:float=float(step)/float(steps)
  var t:float=u*duration
  # Exactly sample published native Mount.pose; no fabricated action.
  Mount.pose(actor,kind=="walk",u*TAU if kind=="walk" else 0.,1.-u if kind=="attack" else 0.)
  for i:int in nodes.size():
   var n:Node3D=nodes[i];var tr:Array=tracks[i]
   a.position_track_insert_key(tr[0],t,n.position)
   a.rotation_track_insert_key(tr[1],t,n.quaternion)
   a.scale_track_insert_key(tr[2],t,n.scale)
 return a
func export_original(out:String,team:int)->bool:
 var holder:=Node3D.new();holder.name="ActualOriginalCavalry"+str(team);root.add_child(holder)
 var actor:Node3D=Units.build("horse",team,holder,"wardens" if team==0 else "riders",false,false,true,true)
 if not ck(is_instance_valid(actor) and actor.has_meta("mount_body") and actor.has_meta("mount_rider"),"actual original native horse factory"):return false
 for child:Node in actor.get_children():
  if child is MeshInstance3D and child.mesh is TorusMesh:actor.remove_child(child);child.queue_free()
 stable_names(actor,[0])
 Mount.pose(actor,false,0.,0.)
 var e:=native_mesh_evidence(actor)
 if not ck(not e.is_empty() and int(e.triangles)>0,"actual native original meshes/material source"):holder.queue_free();return false
 var nodes:Array=[]
 collect(actor,nodes)
 var lib:=AnimationLibrary.new()
 var clip_rows:Dictionary={}
 for k:String in ["idle","walk","attack"]:
  var clip:=pose_clip(actor,nodes,k)
  lib.add_animation(k,clip)
  clip_rows[k]={"actual_source":"frontier_mount.gd::pose","length":clip.length,"tracks":clip.get_track_count(),"source_phase_exact_samples":true}
 Mount.pose(actor,false,0.,0.)
 var ap:=AnimationPlayer.new();ap.name="ActualOriginalCavalrySourceSamplePlayer";actor.add_child(ap);ap.root_node=NodePath("..")
 ap.add_animation_library("",lib)
 # Record exact source body/rider/socket hierarchy paths for a later
 # separately qualified licensed mounted rider, never replace it here.
 var meta:Dictionary={}
 for k:String in ["mount_body","mount_rider","mount_grip","mount_lance"]:
  var n:Node3D=actor.get_meta(k)
  meta[k]=String(actor.get_path_to(n))
 var doc:=GLTFDocument.new();var state:=GLTFState.new()
 if not ck(doc.append_from_scene(holder,state)==OK,"actual original source GLTF scene"):holder.queue_free();return false
 var path:=out.path_join("original-horse-team"+str(team)+".glb")
 if not ck(doc.write_to_filesystem(state,path)==OK and FileAccess.file_exists(path),"actual source GLB write"):holder.queue_free();return false
 var f:=FileAccess.open(path,FileAccess.READ);var bytes:int=f.get_length();f.close()
 if not ck(bytes<=3000000,"bounded actual original horse GLB"):holder.queue_free();return false
 rows.append({"team":team,"file":path.get_file(),"bytes":bytes,"sha256":FileAccess.get_sha256(path),"native_geometry":e,"source_clips":clip_rows,"source_native_role":true,"source_node_paths":meta,"original_authored_sculpture":true,"licensed_external_horse_used":false,"new_rider_used":false,"actual_product_visual_qualified":false})
 holder.queue_free();await process_frame
 return true
func run():
 var out:=OS.get_environment("VC_ORIGINAL_HORSE_OUT")
 if out.is_empty() or not DirAccess.dir_exists_absolute(out):quit(2);return
 for team:int in [0,1]:
  if not await export_original(out,team):break
 var f:=FileAccess.open(out.path_join("original-horse-export-receipt.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"schema":"vc-actual-original-cavalry-source-export/1","rows":rows,"failures":failures,"source_role_only":true,"not_gameplay":true,"public":false}, "  "));f.close()
 quit(0 if failures.is_empty() and rows.size()==2 else 1)
