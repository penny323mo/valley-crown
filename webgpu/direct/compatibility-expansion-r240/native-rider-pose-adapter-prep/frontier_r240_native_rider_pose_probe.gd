extends RefCounted
## Hidden, opt-in source rig qualification only. Never hides native art or
## changes native model. The authored source has NO seated animation.
const SOURCE="res://art/native-r238-rider/warden-rider-body-only.glb"
const SOURCE_SHA="ccc9a788d52d7df647839b5eade88b84899f850ad123cb2727b16779ae84bf96"
const SOURCE_BYTES=1528392
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const BONES=["Hips","Spine","Chest","Neck","Head","UpperArm_L","LowerArm_L","Hand_L","UpperArm_R","LowerArm_R","Hand_R","UpperLeg_L","LowerLeg_L","Foot_L","UpperLeg_R","LowerLeg_R","Foot_R"]
const PELVIS=Vector3(0,.04,-.012)
const SCALE=.589
const RING_Y=.89163536-1.57760138
const FORMER_SHAFT_AXIS=Vector3(.5853846,.80601186,.08757745)
var pack:PackedScene
var probe:Node3D
var last:Dictionary={}
var game_id:int=0

func clear():
 if is_instance_valid(probe):
  if probe.get_parent()!=null:probe.get_parent().remove_child(probe)
  probe.queue_free()
 probe=null

func reset():
 clear()
 pack=null
 game_id=0
 last={}

func _eligible(v,id:int)->Dictionary:
 if not "--r219-native-authored-horse-pilot" in OS.get_cmdline_user_args() or not "--r240-native-rider-pose-probe" in OS.get_cmdline_user_args():return {}
 if not Scope.active_view(v) or v.staff_overview or not v.r219_horse_detail.bound.has(id):return {}
 var current:Dictionary=v.r219_horse_detail._current(v,id)
 var r:Dictionary=v.r219_horse_detail.bound[id]
 if current.is_empty() or current.team!=0:return {}
 for key:String in ["actor","body","rider","grip","lance","selection"]:
  if current[key]!=r[key]:return {}
 if not is_instance_valid(r.root) or not is_instance_valid(r.socket) or not r.root.is_visible_in_tree():return {}
 # Existing horse already measured actual current saddle registration.
 if float(r.get("actual_saddle_native_rider_distance",1.))>.055:return {}
 return r

func _load()->bool:
 if FileAccess.file_exists(SOURCE):
  if FileAccess.get_file_as_bytes(SOURCE).size()!=SOURCE_BYTES or FileAccess.get_sha256(SOURCE)!=SOURCE_SHA:return false
 elif not OS.has_feature("web"):return false
 if not ResourceLoader.exists(SOURCE,"PackedScene"):return false
 pack=ResourceLoader.load(SOURCE,"PackedScene") as PackedScene
 return pack!=null

func _at(sk:Skeleton3D,bone:int)->Vector3:
 return sk.to_global(sk.get_bone_global_pose(bone).origin)

func _basis(sk:Skeleton3D,bone:int)->Basis:
 return (sk.global_basis*sk.get_bone_global_pose(bone).basis).orthonormalized()

func _set_basis(sk:Skeleton3D,bone:int,wanted:Basis):
 var parent:int=sk.get_bone_parent(bone)
 var parent_basis:Basis=sk.global_basis.orthonormalized() if parent<0 else _basis(sk,parent)
 sk.set_bone_pose_rotation(bone,(parent_basis.inverse()*wanted).orthonormalized().get_rotation_quaternion())
 sk.force_update_all_bone_transforms()

func _point(sk:Skeleton3D,one:int,two:int,target:Vector3)->bool:
 var origin:Vector3=_at(sk,one)
 var old:Vector3=(_at(sk,two)-origin).normalized()
 var next:Vector3=(target-origin).normalized()
 if old.length_squared()<.99 or next.length_squared()<.99 or old.dot(next)<-.9999:return false
 _set_basis(sk,one,Basis(Quaternion(old,next))*_basis(sk,one))
 return true

func _solve(sk:Skeleton3D,a:int,b:int,c:int,target:Vector3,bend:Vector3)->bool:
 var origin:Vector3=_at(sk,a)
 var l1:float=_at(sk,b).distance_to(origin)
 var l2:float=_at(sk,c).distance_to(_at(sk,b))
 var vec:Vector3=target-origin
 var d:float=vec.length()
 if d<=absf(l1-l2)+.001 or d>=l1+l2-.001:return false
 var axis:Vector3=vec/d
 var h:float=(l1*l1-l2*l2+d*d)/(2.*d)
 var side:Vector3=bend-axis*bend.dot(axis)
 if side.length_squared()<.000001:return false
 var knee:Vector3=origin+axis*h+side.normalized()*sqrt(maxf(0.,l1*l1-h*h))
 return _point(sk,a,b,knee) and _point(sk,b,c,target) and _at(sk,c).distance_to(target)<.006

func _restore_rest(sk:Skeleton3D):
 for i:int in sk.get_bone_count():
  sk.reset_bone_pose(i)
 sk.force_update_all_bone_transforms()

func _name(sk:Skeleton3D,x:String)->int:return sk.find_bone(x)

func _world_axis(rider:Node3D,axis:Vector3)->Vector3:return (rider.global_basis*axis).normalized()

func _skin_vertex(sk:Skeleton3D,mi:MeshInstance3D,verts:PackedVector3Array,indices:PackedInt32Array,weights:PackedFloat32Array,i:int,n:int)->Vector3:
 var p:=Vector3.ZERO
 var total:float=0.
 for j:int in n:
  var w:float=weights[i*n+j]
  if w<=0.:continue
  var bind:int=indices[i*n+j]
  if bind<0 or bind>=mi.skin.get_bind_count():return Vector3.INF
  var bone:int=mi.skin.get_bind_bone(bind)
  if bone<0:bone=sk.find_bone(mi.skin.get_bind_name(bind))
  if bone<0:return Vector3.INF
  p+=(sk.get_bone_global_pose(bone)*mi.skin.get_bind_pose(bind)*verts[i])*w
  total+=w
 if absf(total-1.)>.008:return Vector3.INF
 return sk.to_global(p)

func _sample_sole(sk:Skeleton3D,mi:MeshInstance3D,foot:int,frame:Node3D)->Dictionary:
 var ar:Array=mi.mesh.surface_get_arrays(0)
 if not ar[Mesh.ARRAY_VERTEX] is PackedVector3Array or not ar[Mesh.ARRAY_BONES] is PackedInt32Array or not ar[Mesh.ARRAY_WEIGHTS] is PackedFloat32Array:return {}
 var verts:PackedVector3Array=ar[Mesh.ARRAY_VERTEX]
 var bind:PackedInt32Array=ar[Mesh.ARRAY_BONES]
 var weights:PackedFloat32Array=ar[Mesh.ARRAY_WEIGHTS]
 var triangles:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
 if verts.is_empty() or bind.size()!=weights.size() or bind.size()%verts.size()!=0:return {}
 var n:int=bind.size()/verts.size()
 if n!=4 and n!=8:return {}
 var used:Dictionary={}
 for i:int in triangles:used[i]=true
 var min_y:float=INF
 var lo:=Vector3.INF
 var hi:=-Vector3.INF
 var count:int=0
 for i:int in used:
  var contribution:float=0.
  for j:int in n:
   var idx:int=bind[i*n+j]
   if idx<0 or idx>=mi.skin.get_bind_count():return {}
   var k:int=mi.skin.get_bind_bone(idx)
   if k<0:k=sk.find_bone(mi.skin.get_bind_name(idx))
   if k==foot:contribution+=weights[i*n+j]
  if contribution<.4:continue
  var point:Vector3=frame.to_local(_skin_vertex(sk,mi,verts,bind,weights,i,n))
  if not point.is_finite():return {}
  min_y=minf(min_y,point.y);lo=lo.min(point);hi=hi.max(point);count+=1
 if count<3:return {}
 return {"count":count,"min_y":min_y,"min":lo,"max":hi}

func evaluate_hidden_current(v,id:int)->Dictionary:
 var result:Dictionary=_evaluate(v,id)
 clear()
 return result

func _evaluate(v,id:int)->Dictionary:
 clear()
 last={"schema":"vc-r240-hidden-native-rider-pose-probe/1","actual_candidate_visible":false,"actual_native_authority_mutation":false,"actual_source_seated_clip":false,"actual_512_source_atlas_only":true,"gate":"eligible"}
 if game_id!=v.sim.get_instance_id():pack=null;game_id=v.sim.get_instance_id()
 var r:=_eligible(v,id)
 if r.is_empty():return last
 last.gate="source"
 if pack==null and not _load():return last
 var rider:Node3D=r.rider
 var socket:Node3D=r.socket
 var grip:Node3D=r.grip
 var lance:Node3D=r.lance
 var root:=pack.instantiate() as Node3D
 if root==null:return last
 probe=Node3D.new();probe.name="R240HiddenRiderPoseProbe";probe.visible=false;rider.add_child(probe)
 probe.add_child(root)
 probe.rotation.y=PI
 # Import may distribute the original scene scale across nodes. Measure
 # actual source skeletal size instead of assuming parser hierarchy.
 var mi:MeshInstance3D
 for x:MeshInstance3D in root.find_children("*","MeshInstance3D",true,false):
  if x.skin==null:continue
  if mi!=null:return last
  mi=x
 if mi==null or mi.mesh==null or mi.skin.get_bind_count()!=17 or mi.mesh.get_surface_count()!=1:return last
 var sk:=mi.get_node_or_null(mi.skeleton) as Skeleton3D
 if sk==null or sk.get_bone_count()!=17:return last
 for name:String in BONES:
  if _name(sk,name)<0:return last
 var material:=mi.mesh.surface_get_material(0) as StandardMaterial3D
 if material==null or material.resource_name!="Mobile single PBR atlas" or not material.normal_enabled:return last
 for tex:Texture2D in [material.albedo_texture,material.normal_texture,material.roughness_texture]:
  if tex==null or tex.get_width()!=512 or tex.get_height()!=512:return last
 var arrays:Array=mi.mesh.surface_get_arrays(0)
 if arrays[Mesh.ARRAY_INDEX].size()!=17979:return last
 # No source animation plays; reset actual imported rest, verify measured
 # source skeletal length and scale uniformity before fitting.
 var animation:=root.find_child("AnimationPlayer",true,false) as AnimationPlayer
 if animation==null:return last
 animation.stop()
 for clip:String in ["Attack","Idle","Run","Walk"]:
  if not animation.has_animation(clip):return last
 _restore_rest(sk)
 var hips:int=_name(sk,"Hips")
 var a:int=_name(sk,"UpperLeg_R")
 var b:int=_name(sk,"LowerLeg_R")
 var original_length:float=rider.to_local(_at(sk,a)).distance_to(rider.to_local(_at(sk,b)))
 if absf(original_length-.78*.4273312)>.004:return last
 probe.scale=Vector3.ONE*(SCALE/.78)
 probe.force_update_transform();sk.force_update_all_bone_transforms()
 probe.position+=_pelvis_offset(rider,sk,hips)
 probe.force_update_transform()
 var hip_error:float=rider.to_local(_at(sk,hips)).distance_to(PELVIS)
 if hip_error>.006:return last
 last.gate="arms"
 var hand_r:int=_name(sk,"Hand_R")
 var hand_l:int=_name(sk,"Hand_L")
 var target_r:Vector3=grip.global_position
 var target_l:Vector3=rider.to_global(Vector3(-.132,.160,-.282))
 var solved:bool=false
 var lean:int=0
 for i:int in range(0,48):
  _restore_rest(sk)
  var spine:int=_name(sk,"Spine")
  var q:Quaternion=sk.get_bone_pose_rotation(spine)
  sk.set_bone_pose_rotation(spine,Quaternion(Vector3.RIGHT,deg_to_rad(float(i)))*q)
  sk.force_update_all_bone_transforms()
  if _solve(sk,_name(sk,"UpperArm_R"),_name(sk,"LowerArm_R"),hand_r,target_r,_world_axis(rider,Vector3(1,-.5,0))) and _solve(sk,_name(sk,"UpperArm_L"),_name(sk,"LowerArm_L"),hand_l,target_l,_world_axis(rider,Vector3(-1,-.5,0))):
   lean=i;solved=true;break
 if not solved:return last
 # Current actual native shaft, never removed or retargeted. Actual
 # source former weapon axis is used for wrist orientation only.
 var shaft_axis:Vector3=(lance.to_global(Vector3(0,0,-.79))-lance.to_global(Vector3(0,0,.39))).normalized()
 var source_axis:Vector3=(_basis(sk,hand_r)*FORMER_SHAFT_AXIS).normalized()
 if shaft_axis.length_squared()<.99 or source_axis.dot(shaft_axis)<-.9999:return last
 _set_basis(sk,hand_r,Basis(Quaternion(source_axis,shaft_axis))*_basis(sk,hand_r))
 last.gate="feet"
 var feet:Array=[]
 for side:String in ["R","L"]:
  var sign:float=1. if side=="R" else -1.
  var foot:int=_name(sk,"Foot_"+side)
  var rest_basis:Basis=_basis(sk,foot)
  var old_sole:=_sample_sole(sk,mi,foot,socket)
  if old_sole.is_empty():return last
  var joint:Vector3=socket.to_local(_at(sk,foot))
  var off:float=joint.y-float(old_sole.min_y)
  if off<.01 or off>.25:return last
  # Socket source coordinate measured from same byte-identical horse;
  # anatomical R -> source negative X after native Y PI.
  var ring:=Vector3(-sign*.29919237,RING_Y,.0025)
  var target:Vector3=socket.to_global(ring+Vector3.UP*(off+.004/.62))
  if not _solve(sk,_name(sk,"UpperLeg_"+side),_name(sk,"LowerLeg_"+side),foot,target,_world_axis(rider,Vector3(sign,0,-.13))):return last
  _set_basis(sk,foot,rest_basis)
  var sole:=_sample_sole(sk,mi,foot,socket)
  if sole.is_empty():return last
  var err:float=absf(float(sole.min_y)-ring.y-.004/.62)
  if err>.035:return last
  feet.append({"side":side,"actual_socket_source_sole_height_error":err,"actual_bound_sample_count":sole.count})
 last.merge({"gate":"HOLD_unqualified_physical_hand_mesh_and_horse_intersection","actual_source_triangle_count":5993,"actual_source_joint_count":17,"actual_source_lean_degrees":lean,"actual_hip_error_rider_local":hip_error,"actual_right_hand_joint_error":_at(sk,hand_r).distance_to(target_r),"actual_feet":feet,"actual_native_grip_identity":grip.get_instance_id(),"actual_native_lance_identity":lance.get_instance_id(),"actual_native_selection_identity":r.selection.get_instance_id(),"actual_native_tick":v.sim.ticks,"actual_source_no_seated_animation":true})
 return last

func _pelvis_offset(rider:Node3D,sk:Skeleton3D,hips:int)->Vector3:
 return PELVIS-rider.to_local(_at(sk,hips))
