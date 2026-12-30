extends SceneTree
## External private fixture. Existing native pose evaluation, no new gameplay
## commands or timing; binary sample output is NOT a screenshot or GPU raster.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const CLIPS=["Idle","Run","Walk","build","carry_walk","gather_food","gather_wood","repair"]
const PHASES=[0.,.25,.5,.75,.99]
var g
var failures:Array[String]=[]
var evidence:Dictionary={}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func finish():
 evidence.merge({"schema":"vc-r103-native-worker-apron-motion-external/1","pass":failures.is_empty(),"failures":failures,"actual_native_fixture_pose_sampling":true,"actual_gameplay_clip_execution_proven":false,"actual_raster":false,"public":false,"visual_quality_admitted":false})
 print("R103_APRON_NATIVE_POSE_SAMPLES "+JSON.stringify(evidence))
 if is_instance_valid(g) and g.is_inside_tree():root.remove_child(g);g.queue_free()
 quit(0 if failures.is_empty() else 1)
func _skin_vertices(arr:Array,matrices:Array)->PackedFloat32Array:
 var verts:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
 var bones:PackedInt32Array=arr[Mesh.ARRAY_BONES]
 var weights:PackedFloat32Array=arr[Mesh.ARRAY_WEIGHTS]
 var out:=PackedFloat32Array()
 if bones.size()!=verts.size()*4 or weights.size()!=bones.size():return out
 out.resize(verts.size()*3)
 for i:int in verts.size():
  var p:=Vector3.ZERO
  var wsum:=0.
  for k:int in 4:
   var weight:float=weights[i*4+k]
   var bone:int=bones[i*4+k]
   if weight<=0.:continue
   if bone<0 or bone>=matrices.size():return PackedFloat32Array()
   var x:Transform3D=matrices[bone]
   p+=(x*verts[i])*weight
   wsum+=weight
  if absf(wsum-1.)>.001 or not p.is_finite():return PackedFloat32Array()
  out[i*3]=p.x;out[i*3+1]=p.y;out[i*3+2]=p.z
 return out
func _skin_matrices(body:MeshInstance3D,sk:Skeleton3D)->Array:
 var result:Array=[]
 for i:int in body.skin.get_bind_count():
  var name:StringName=body.skin.get_bind_name(i)
  var bone:int=body.skin.get_bind_bone(i) if name.is_empty() else sk.find_bone(name)
  if bone<0 or bone>=sk.get_bone_count():return []
  result.append(sk.get_bone_global_pose(bone)*body.skin.get_bind_pose(i))
 return result
func run():
 var args:PackedStringArray=OS.get_cmdline_user_args()
 if not check(args.size()==1 and args[0].begins_with("/"),"explicit external output folder argument"):finish();return
 var dst:String=args[0]
 if not check(DirAccess.dir_exists_absolute(dst) and not FileAccess.file_exists(dst+"/pose-vertices.f32le") and not FileAccess.file_exists(dst+"/topology.i32le"),"new empty external proof output"):finish();return
 g=Scene.instantiate();root.add_child(g);await process_frame
 if not check(g.start_lab(4,true),"exact native four-player lab"):finish();return
 g.set_process(false)
 g.refresh(0.)
 # Bounded, real normal native sim ticks and refreshes to allow existing
 # current/prior native art loaders to bind; no actors/resources invented.
 var helper=g.r83_worker_detail
 for i:int in range(24):
  if not helper.bound.is_empty() and helper.apron_mesh!=null:break
  g.sim.advance_ticks(1)
  await process_frame
  g.refresh(0.)
 var receipt:Dictionary=helper.receipt(g)
 evidence["actual_worker_detail"]=receipt
 var row:Dictionary={}
 var actor_id:int=-1
 for rec:Dictionary in receipt.get("current_onscreen_worker_rows",[]):
  var id:int=rec.id
  if rec.team!=g.sim.players[g.seat].team or not rec.get("r102_private_apron",{}).get("actual_bound",false) or not helper.bound.has(id):continue
  var actor:Dictionary=g.sim._actor(g.seat,id,true)
  if actor.is_empty() or actor.kind!="worker" or actor.hp<=0. or not g.visible_now(actor.pos):continue
  row=helper.bound[id];actor_id=id;break
 if not check(actor_id>=0 and not row.is_empty(),"actual visible controlled worker with imported fitted apron"):finish();return
 var b:MeshInstance3D=row.body
 var sk:=b.get_node_or_null(b.skeleton) as Skeleton3D
 var anim:AnimationPlayer=row.anim
 if not check(is_instance_valid(sk) and is_instance_valid(anim) and b.skin==row.skin and b.skeleton==row.skeleton and b.transform==row.pose and b.get_active_material(9)==row.tools and b.mesh==helper.detail_mesh and b.mesh.get_surface_count()==11 and helper._triangles(b.mesh,10)==884,"actual existing native skeleton, tool, and appended apron identity"):finish();return
 var apron_mat:=b.get_active_material(10) as StandardMaterial3D
 if not check(apron_mat!=null and apron_mat==helper.apron_mesh.surface_get_material(0) and apron_mat.albedo_texture!=null and apron_mat.resource_name=="Leather_Tan","actual authored leather apron material"):finish();return
 for clip:String in CLIPS:
  if not check(anim.has_animation(clip),"actual existing native clip "+clip):finish();return
 # The fixture directly evaluates the EXISTING animations only. Never claims
 # these direct seeks were actual player orders or native work transitions.
 var old_clip:String=anim.current_animation
 var old_phase:float=anim.current_animation_position
 var old_body_transform:Transform3D=b.transform
 var old_actor_transform:Transform3D=row.actor.transform
 var people:Dictionary=g.sim.people.duplicate(true)
 var stocks:Array=g.sim.stock.duplicate(true)
 var bank:Array=g.sim.bank(g.seat).duplicate()
 var tick:int=g.sim.ticks
 var topo:=FileAccess.open(dst+"/topology.i32le",FileAccess.WRITE)
 var pose:=FileAccess.open(dst+"/pose-vertices.f32le",FileAccess.WRITE)
 if not check(topo!=null and pose!=null,"actual external proof output handles"):finish();return
 var surface_rows:Array=[]
 var surface_arr:Array=[]
 var vertex_count:int=0
 var index_count:int=0
 for slot:int in b.mesh.get_surface_count():
  var arr:Array=b.mesh.surface_get_arrays(slot)
  var verts:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
  var ix:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
  if ix.is_empty():
   for j:int in verts.size():ix.append(j)
  var valid_indices:bool=true
  for index:int in ix:
   if index<0 or index>=verts.size():valid_indices=false;break
  if not check(verts.size()>0 and ix.size()>0 and ix.size()%3==0 and valid_indices,"actual surface topology "+str(slot)):finish();return
  topo.store_buffer(ix.to_byte_array())
  surface_rows.append({"slot":slot,"role":"native_tools" if slot==9 else "Leather_Tan" if slot==10 else str(helper.body_material_slots[slot]),"vertex_offset":vertex_count,"vertex_count":verts.size(),"index_offset":index_count,"index_count":ix.size()})
  surface_arr.append(arr);vertex_count+=verts.size();index_count+=ix.size()
 topo.close()
 var frames:Array=[]
 var matrix_signatures:Dictionary={}
 for clip:String in CLIPS:
  var source:Animation=anim.get_animation(clip)
  if not check(source!=null and source.length>0. and source.get_track_count()>0,"actual native clip nonempty "+clip):finish();return
  anim.play(clip,0.)
  for phase:float in PHASES:
   var t:float=source.length*phase
   anim.seek(t,true)
   sk.force_update_all_bone_transforms()
   if not check(anim.current_animation==clip and absf(anim.current_animation_position-t)<.002,"actual native animation seek "+clip):finish();return
   var matrices:=_skin_matrices(b,sk)
   if not check(matrices.size()==20,"actual 20 bind poses "+clip):finish();return
   # The pose signature comes from actual Skeleton3D transforms, not phase label.
   var hash_context:=HashingContext.new()
   hash_context.start(HashingContext.HASH_SHA256)
   for x:Transform3D in matrices:
    hash_context.update(var_to_bytes(x))
   var signature:String=hash_context.finish().hex_encode()
   matrix_signatures[signature]=true
   var frame_offset:int=pose.get_position()
   for arr:Array in surface_arr:
    var packed:=_skin_vertices(arr,matrices)
    if not check(packed.size()==arr[Mesh.ARRAY_VERTEX].size()*3,"actual weighted native mesh pose "+clip):finish();return
    pose.store_buffer(packed.to_byte_array())
   frames.append({"clip":clip,"source_length_seconds":source.length,"phase":phase,"seek_seconds":anim.current_animation_position,"actual_pose_sha256":signature,"byte_offset":frame_offset})
 pose.close()
 if not old_clip.is_empty() and anim.has_animation(old_clip):
  anim.play(old_clip,0.);anim.seek(old_phase,true);sk.force_update_all_bone_transforms()
 # Frozen sim and real native ownership/skin/tool stay intact. Fixture-only
 # direct clip evaluation has no hidden economic/combat state mutation.
 check(g.sim.ticks==tick and g.sim.people==people and g.sim.stock==stocks and g.sim.bank(g.seat)==bank and b.skin==row.skin and b.skeleton==row.skeleton and b.transform==old_body_transform and row.actor.transform==old_actor_transform and b.get_active_material(9)==row.tools,"native authority and original tool retained")
 check(frames.size()==40 and matrix_signatures.size()>8,"actual varied native sampled poses")
 evidence.merge({"actual_worker_id":actor_id,"actual_topology_sha256":FileAccess.get_sha256(dst+"/topology.i32le"),"actual_pose_data_sha256":FileAccess.get_sha256(dst+"/pose-vertices.f32le"),"actual_pose_frame_bytes":vertex_count*12,"actual_vertex_count":vertex_count,"actual_index_count":index_count,"actual_surface_rows":surface_rows,"actual_frames":frames,"actual_unique_pose_count":matrix_signatures.size(),"skin_math":"CPU skin sample using actual native Skeleton3D global pose × actual Skin inverse bind on same body mesh; no renderer readback"})
 finish()
