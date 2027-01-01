extends RefCounted
## Existing licensed original continuous horse coat/tack + actual CC0 rig
## source. Only present current own mounted horse at bounded close range.
## Original native rider, pose/body, reins/lance/grip, actor, commands,
## selection and combat remain exactly authoritative; no fake horse rider.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Anatomy=preload("res://frontier_horse_sculpt.gd")
const SOURCE="res://art/native-r219-mounted/original-author-horse-lod1.glb"
const SOURCE_SHA="50289db2b257cb0f9f433f69e39444f48c62969bc09332fafd7049468d65ae70"
const SOURCE_BYTES=3813704
# R267 optional compact R259 variant; the only three coat texture resources
# are exact existing R219 authored images, not copied or enlarged.
const Tack=preload("res://frontier_r259_native_tack_pbr.gd")
const TACK_SOURCE="res://art/native-r267-mounted/native-r267-horse-tack-shared-coat.glb"
const TACK_SHA="8b0e3077831790eb904939470d34ca46e138172e6ee3eb07295f345bb7c22310"
const TACK_BYTES=871924
const COAT_PINS={
 "basecolor":{"path":"res://art/native-r219-mounted/original-author-horse-lod1_authored-coat-basecolor.png","sha":"a21a240903f2a25ed1b8be174e8aa1085d47ea89ccb063c4734b188454f384e6","bytes":707914},
 "normal":{"path":"res://art/native-r219-mounted/original-author-horse-lod1_authored-coat-normal.png","sha":"de653298e8adc7d4e5cb7e2ad7280d8762ef0c152e6152686c030464c0143475","bytes":1579631},
 "rough":{"path":"res://art/native-r219-mounted/original-author-horse-lod1_authored-coat-rough-metal.png","sha":"1fc78c678f88e57479b71f75f080d00fe07e9d12852998f756954c75409f7e06","bytes":731052}}
const CAP=2
const MIN_PROJECTED=24.
const SCALE=.62
const ROLES={"VC_Original_Mature_Anatomical_Coat_PBR":8808,"VC_Original_Woven_Oxblood_Cloth":240,"VC_Original_Warm_Tanned_Leather":868,"VC_Original_Dark_Oak_Saddle_Frame":344,"VC_Original_Aged_Steel_Fittings":184}
const SOURCE_BONES=["root","hips","back_leg_pelvis_l","back_leg_upper_l","back_leg_lower_l","back_leg_ankle_l","back_leg_foot_l","back_leg_toe_l","back_leg_leaf_l","back_leg_pelvis_r","back_leg_upper_r","back_leg_lower_r","back_leg_ankle_r","back_leg_foot_r","back_leg_toe_r","back_leg_leaf_r","spine_1","spine_2","spine_3","ribcage_middle","ribcage_leaf","spine_4","front_scapula_l","front_humerus_l","front_leg_upper_l","front_leg_lower_l","front_leg_ankle_l","front_leg_foot_l","front_leg_leaf_l","front_scapula_r","front_humerus_r","front_leg_upper_r","front_leg_lower_r","front_leg_ankle_r","front_leg_foot_r","front_leg_leaf_r","ribcage_front","ribcage_front_leaf","spine_5","spine_6","head","ear_1_l","ear_2_l","ear_leaf_l","ear_1_r","ear_2_r","ear_leaf_r","nose","head_leaf","mouth","mouth_tip","tail_1","tail_2","tail_3","tail_4","tail_leaf"]
const CLIPS=["Idle","Walk","Trot","Run","Rear","Death"]
const DURATIONS={"Idle":2.63333344,"Walk":.93333334}
# Offline actual source skin pose samples at 60Hz, used only for bounded
# estimated ground compensation. Not native physics or measured GPU feet.
const GROUND_IDLE=[-0.00856107,-0.00889706,-0.00923289,-0.00947582,-0.00971871,-0.00987403,-0.01002916,-0.01018411,-0.01033888,-0.01033977,-0.01034037,-0.01034067,-0.01034068,-0.01055771,-0.01077423,-0.01099023,-0.01120572,-0.01132766,-0.0114489,-0.01157063,-0.01169888,-0.01177687,-0.01185384,-0.01188724,-0.01191978,-0.01188575,-0.01185053,-0.01177443,-0.01169724,-0.01167868,-0.01165878,-0.01146473,-0.01127168,-0.0111445,-0.01101579,-0.01084218,-0.01066707,-0.01056619,-0.01046355,-0.01031169,-0.0101581,-0.01002538,-0.00989094,-0.00977247,-0.00965186,-0.00952771,-0.00940137,-0.00924362,-0.00908356,-0.00895957,-0.0088328,-0.00867891,-0.00852198,-0.00837431,-0.00822285,-0.00816516,-0.00810259,-0.00803693,-0.00796408,-0.00788148,-0.00778154,-0.0077668,-0.00774737,-0.00770107,-0.00765395,-0.00770569,-0.00775659,-0.00776682,-0.00777643,-0.00772976,-0.00768247,-0.00759006,-0.00749719,-0.00757157,-0.00764549,-0.00766982,-0.00769389,-0.00789551,-0.00809677,-0.00807625,-0.00805558,-0.0078558,-0.00765593,-0.00749022,-0.00732447,-0.00728233,-0.00724017,-0.00727369,-0.00730719,-0.00722649,-0.00714575,-0.00713754,-0.00712922,-0.00724006,-0.00735065,-0.00734116,-0.00733124,-0.00741428,-0.00749691,-0.00730626,-0.00711484,-0.00694234,-0.0067691,-0.00670263,-0.0066351,-0.00656702,-0.00650193,-0.00654177,-0.00658034,-0.00657061,-0.00652577,-0.00661871,-0.00670245,-0.00677514,-0.00684163,-0.00692921,-0.00701218,-0.00712515,-0.0072341,-0.00737387,-0.00751038,-0.00762243,-0.00773141,-0.00787673,-0.00801945,-0.00811796,-0.00821391,-0.0083631,-0.0085101,-0.00862169,-0.00873107,-0.00889507,-0.00905717,-0.00907736,-0.00909559,-0.00920546,-0.00931376,-0.0092643,-0.00921312,-0.00923267,-0.00925099,-0.00909383,-0.00893512,-0.00884825,-0.00876035,-0.00870621,-0.00865102,-0.00867583,-0.00869997,-0.00857558,-0.00845055,-0.00852926,-0.00860759,-0.00856052,-0.00851307,-0.00857499,-0.00863674,-0.00857211,-0.00850737]
const GROUND_WALK=[-0.00276301,-0.00399475,-0.00520461,-0.00810716,-0.01084299,-0.01268902,-0.01045107,-0.01035507,-0.00884449,-0.00850713,-0.00707861,-0.00682238,-0.0056209,-0.00567481,-0.00488863,-0.00459922,-0.00359413,-0.00432932,-0.00447004,-0.00557188,-0.00594066,-0.007602,-0.0075961,-0.00871487,-0.00491224,0.00063676,0.00196874,-0.00607659,-0.01148697,-0.01124249,0.0019108,0.00138022,-0.00444809,-0.01248672,-0.01879785,-0.02379122,-0.0236062,-0.01963671,-0.00978017,-0.00770804,-0.00375175,-0.00454921,-0.00426966,-0.00424864,-0.00331586,-0.00416861,-0.0040101,-0.00471951,-0.0042817,-0.00494961,-0.00405874,-0.00518522,-0.0024506,0.00085921,0.0042353,-0.0224752,-0.02816014]
var pack:PackedScene
var bound:Dictionary={}
var session:=0
var last_load_frame:=-1
var source_raw_verified:=false
var error:=""
var tack=Tack.new()
var tack_pack_active:=false
var tack_error:=""

# R366 six-only exact original authored mount, prior actual packed imports.
const R366ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const DuelHorseScope=preload("res://frontier_r62_duel_art_scope.gd")
const R366_NATIVE_AUTH:Array[Dictionary]=[
 {"path":"res://art/native-r219-mounted/original-author-horse-lod1.glb","bytes":3813704,"sha":"50289db2b257cb0f9f433f69e39444f48c62969bc09332fafd7049468d65ae70"},
 {"path":"res://art/native-r219-mounted/original-author-horse-lod1_authored-coat-basecolor.png","bytes":707914,"sha":"a21a240903f2a25ed1b8be174e8aa1085d47ea89ccb063c4734b188454f384e6"},
 {"path":"res://art/native-r219-mounted/original-author-horse-lod1_authored-coat-normal.png","bytes":1579631,"sha":"de653298e8adc7d4e5cb7e2ad7280d8762ef0c152e6152686c030464c0143475"},
 {"path":"res://art/native-r219-mounted/original-author-horse-lod1_authored-coat-rough-metal.png","bytes":731052,"sha":"1fc78c678f88e57479b71f75f080d00fe07e9d12852998f756954c75409f7e06"},
]
const R366_WEB_AUTH:Array[Dictionary]=[
 {"path":"res://art/native-r219-mounted/original-author-horse-lod1.glb.import","bytes":187,"sha":"820550546c33d252b259d1b3ddd6a55090d70d0c9c586e55060a80dd1c599090"},
 {"path":"res://.godot/imported/original-author-horse-lod1.glb-6c79d06d4920e38f125c67b92b67f281.scn","bytes":428444,"sha":"bcf54567960b66a105548886de6303a68efc2dc6aff207f8200d58b4e57a42a8"},
 {"path":"res://art/native-r219-mounted/original-author-horse-lod1_authored-coat-basecolor.png.import","bytes":306,"sha":"697c3f141b8c9c3ed0c6111f180c0123c45d17f10066d136823aad44c4f51038"},
 {"path":"res://.godot/imported/original-author-horse-lod1_authored-coat-basecolor.png-04ead86a8eb3426a51a1f00097cfa8e2.ctex","bytes":899546,"sha":"058763140bbdd1ce5bd11ed8a740edf58a107a7211ec4e373dcba7deefdcdeef"},
 {"path":"res://art/native-r219-mounted/original-author-horse-lod1_authored-coat-normal.png.import","bytes":302,"sha":"8101cdb270bb78c98bd21fae51940293a934496c322f9ecc666b3b16450b0cff"},
 {"path":"res://.godot/imported/original-author-horse-lod1_authored-coat-normal.png-e5b87fab3aa2ceca17199dded9093ee1.ctex","bytes":1734262,"sha":"fc56ffa8f36c6a8967bf927268d0ee6a8c6d5061ba044ebcc3859c6b06623205"},
 {"path":"res://art/native-r219-mounted/original-author-horse-lod1_authored-coat-rough-metal.png.import","bytes":307,"sha":"91a49aab13930c56a2a5d8b3208b40c8ba59b14f8f46201031ad667f11220be2"},
 {"path":"res://.godot/imported/original-author-horse-lod1_authored-coat-rough-metal.png-e680ef6e950c474481c296ec255d8104.ctex","bytes":861100,"sha":"d2e17668fabb993912f99fb9bb6f6970148b98518c39e94707e9fcb922b33643"},
]
var r366_auth_index:int=0
var r366_auth_verified:Dictionary={}
var r366_last_frame:int=-1
var r366_first_bound_tick:int=-1
var r366_reason:="not_started"
func _tack_requested()->bool:return "--r259-native-horse-tack-pilot" in OS.get_cmdline_user_args()
func enabled()->bool:return "--r219-native-authored-horse-pilot" in OS.get_cmdline_user_args()
func _default_native_four(v)->bool:
 # Use exact existing original sources on canonical native R51; don't
 # broaden old private Web or separate R267 tack chart flags.
 return not OS.has_feature("web") and Scope.active_view(v) and not enabled() and not _tack_requested() and not v.orientation_suspended
func _tris(mesh:Mesh,slot:int)->int:
 # ArrayMesh exposes the exact existing index count without unpacking
 # positions, UVs, weights, normals or index arrays on every role check.
 # Retain the original path for any non-indexed or non-ArrayMesh source.
 if mesh is ArrayMesh:
  var count:int=(mesh as ArrayMesh).surface_get_array_index_len(slot)
  if count>0:return int(count/3)
 var a:Array=mesh.surface_get_arrays(slot)
 return int(a[Mesh.ARRAY_INDEX].size()/3)
func _restore(r:Dictionary):
 for q:Dictionary in r.hidden:
  if is_instance_valid(q.node):q.node.visible=q.was_visible
 if is_instance_valid(r.root):
  if r.root.get_parent()!=null:r.root.get_parent().remove_child(r.root)
  r.root.queue_free()
func reset():
 for r:Dictionary in bound.values():_restore(r)
 bound.clear();pack=null;session=0;last_load_frame=-1;source_raw_verified=false;error="";tack_pack_active=false;tack_error=""
 r366_auth_index=0;r366_auth_verified.clear();r366_last_frame=-1;r366_first_bound_tick=-1;r366_reason="not_started"
func _load()->bool:
 # Native source/import candidate checks exact original bytes. Godot Web
 # export may only retain imported resource remap, not original GLB bytes.
 # Do not duplicate the GLB or claim runtime raw verification without it.
 if FileAccess.file_exists(SOURCE):
  if FileAccess.get_file_as_bytes(SOURCE).size()!=SOURCE_BYTES or FileAccess.get_sha256(SOURCE)!=SOURCE_SHA:return false
  source_raw_verified=true
 elif not OS.has_feature("web"):return false
 # Optional candidate is fail-closed: actual raw candidate and exact
 # existing coat source bytes required. Remap-only Web export cannot assert
 # this; it uses ordinary proven R219. No source raw duplication.
 if _tack_requested():
  if source_raw_verified and FileAccess.file_exists(TACK_SOURCE) and FileAccess.get_file_as_bytes(TACK_SOURCE).size()==TACK_BYTES and FileAccess.get_sha256(TACK_SOURCE)==TACK_SHA and _tack_coat_raw():
   if ResourceLoader.exists(TACK_SOURCE,"PackedScene"):
    pack=ResourceLoader.load(TACK_SOURCE,"PackedScene") as PackedScene
    if pack!=null:tack_pack_active=true;return true
   tack_error="exact compact chart import unavailable; original retained"
  else:tack_error="exact raw compact chart or original coat unavailable; original retained"
 return _load_original()
func _load_original()->bool:
 tack_pack_active=false
 if not ResourceLoader.exists(SOURCE,"PackedScene"):return false
 pack=ResourceLoader.load(SOURCE,"PackedScene") as PackedScene
 return pack!=null
func _tack_coat_raw()->bool:
 for p:Dictionary in COAT_PINS.values():
  if not FileAccess.file_exists(p.path) or FileAccess.get_file_as_bytes(p.path).size()!=p.bytes or FileAccess.get_sha256(p.path)!=p.sha:return false
 return true
func _tack_original_coat(coat:StandardMaterial3D)->bool:
 if coat==null:return false
 var existing:Dictionary={"basecolor":coat.albedo_texture,"normal":coat.normal_texture,"rough":coat.roughness_texture}
 for role:String in existing:
  var t:=existing[role] as Texture2D
  if t==null or t.resource_path!=COAT_PINS[role].path or t.get_width()!=2048 or t.get_height()!=2048 or ResourceLoader.load(COAT_PINS[role].path)!=t:return false
 return coat.metallic_texture==coat.roughness_texture
func _fallback_tack(why:String)->bool:
 # One-way fallback for this native session. If a chart mount/pose fails,
 # restore all authoritative original presentations before ordinary R219.
 for r:Dictionary in bound.values():_restore(r)
 bound.clear();tack_error=why
 return _load_original()
func _tack_owner(v):
 var owner=v.r83_worker_detail
 return owner if owner.model_id==v.sim.get_instance_id() else null
func _update_tack(v,row:Dictionary)->void:
 if not tack_pack_active:return
 var owner=_tack_owner(v)
 if row.has("r259_binding"):
  if not tack.current(row,owner):
   tack.restore(row)
   row["tack_reason"]="exact current shared cache no longer current; flat source restored"
  return
 # No allocate or retry failed binding, no new provider load. A new actor
 # gets one opportunity only after original same-live-model caches ready.
 if bool(row.get("tack_attempted",false)) or not tack.providers_ready(owner):return
 row["tack_attempted"]=true
 var c:=_current(v,int(row.id))
 if c.is_empty() or c.actor!=row.actor or c.body!=row.body or c.rider!=row.rider or c.grip!=row.grip or c.lance!=row.lance or c.selection!=row.selection:return
 var held:bool=not tack.bind_exact_current(row,owner,TACK_SHA)
 row["tack_reason"]="actual original shared maps bound" if not held else "exact imported material binding held; flat source retained"

func _old_parts(actor:Node3D,body:Node3D)->Array:
 var coat:=body.get_node_or_null("SculptedHorse") as MeshInstance3D
 if coat==null or coat.mesh!=Anatomy.coat():return []
 var legs:Array=actor.get_meta("mount_legs",[])
 if legs.size()!=4:return []
 var out:Array=[coat]
 for leg:Dictionary in legs:
  var up:=leg.get("upper") as MeshInstance3D;var lo:=leg.get("lower") as MeshInstance3D;var hoof:=leg.get("hoof") as MeshInstance3D
  if up==null or lo==null or hoof==null or up.get_parent()!=body or lo.get_parent()!=body or hoof.get_parent()!=body or up.mesh!=Anatomy.limb("upper") or lo.mesh!=Anatomy.limb("lower") or hoof.mesh!=Anatomy.hoof():return []
  out.append_array([up,lo,hoof])
 var saddles:Array=[]
 for child in body.get_children():
  if not child is MeshInstance3D or child in out:continue
  var m:=child as MeshInstance3D
  if m.name=="CompactFieldSaddleCloth":
   if m.mesh==null or m.mesh.get_surface_count()!=1 or _tris(m.mesh,0)!=24:return []
   out.append(m);continue
  if not m.mesh is SphereMesh:return []
  if m.position.distance_to(Vector3(0,.85,.05))<.001 and m.scale.distance_to(Vector3(.253,.064,.245))<.001:saddles.append(m)
  elif m.position.distance_to(Vector3(0,.915,.07))<.001 and m.scale.distance_to(Vector3(.151,.087,.194))<.001:saddles.append(m)
  else:return []
 if saddles.size()!=2:return []
 out.append_array(saddles)
 return out
func _current(v,id:int)->Dictionary:
 if not v.units.has(id) or not v.sim.people.has(id):return {}
 var d:Dictionary=v.sim.people[id]
 if d.seat!=v.seat or d.kind!="horse" or d.hp<=0. or not v.visible_now(d.pos) or not v.sim._visible(v.seat,d.pos):return {}
 var actor:Node3D=v.units[id]
 if not is_instance_valid(actor) or not actor.is_visible_in_tree():return {}
 var body:=actor.get_meta("mount_body",null) as Node3D
 var rider:=actor.get_meta("mount_rider",null) as Node3D
 var grip:=actor.get_meta("mount_grip",null) as Node3D
 var lance:=actor.get_meta("mount_lance",null) as Node3D
 var sel:=actor.get_node_or_null("Selection") as MeshInstance3D
 if body==null or rider==null or grip==null or lance==null or sel==null or body.get_parent()!=actor or rider.get_parent()!=body or grip.get_parent()!=rider or lance.get_parent()!=grip:return {}
 if not body.is_visible_in_tree() or not rider.is_visible_in_tree() or not grip.is_visible_in_tree() or not lance.is_visible_in_tree():return {}
 var at:=actor.global_position+Vector3.UP*.8
 if v.camera.is_position_behind(at) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(at)):return {}
 var height:float=v.camera.unproject_position(actor.global_position+Vector3.UP*1.55).distance_to(v.camera.unproject_position(actor.global_position))
 if height<MIN_PROJECTED:return {}
 var parts:=_old_parts(actor,body)
 if parts.is_empty():return {}
 return {"id":id,"actor":actor,"body":body,"rider":rider,"grip":grip,"lance":lance,"selection":sel,"parts":parts,"team":v.sim.players[d.seat].team,"height":height,"rank":v.camera.unproject_position(at).distance_to(v.get_viewport().get_visible_rect().get_center())}
func _validate_tree(root:Node3D,team:int)->Dictionary:
 var mesh:MeshInstance3D
 for x:MeshInstance3D in root.find_children("*","MeshInstance3D",true,false):
  if x.skin!=null:
   if mesh!=null:return {}
   mesh=x
 if mesh==null or mesh.mesh==null or mesh.mesh.get_surface_count()!=5 or mesh.skin.get_bind_count()!=56:return {}
 var sk:=mesh.get_node_or_null(mesh.skeleton) as Skeleton3D
 if sk==null or sk.get_bone_count()!=56:return {}
 for name:String in SOURCE_BONES:
  if sk.find_bone(name)<0:return {}
 var anim:=root.find_child("AnimationPlayer",true,false) as AnimationPlayer
 var socket:=root.find_child("VC_RiderSocket",true,false) as Node3D
 if anim==null or socket==null:return {}
 for clip:String in CLIPS:
  if not anim.has_animation(clip) or anim.get_animation(clip)==null or anim.get_animation(clip).get_track_count()<=0:return {}
 for clip:String in DURATIONS:
  if absf(anim.get_animation(clip).length-float(DURATIONS[clip]))>.065:return {}
 var rows:Dictionary={};var coat:StandardMaterial3D
 for i:int in mesh.mesh.get_surface_count():
  var m:=mesh.mesh.surface_get_material(i) as StandardMaterial3D
  if m==null or not ROLES.has(m.resource_name) or rows.has(m.resource_name) or _tris(mesh.mesh,i)!=ROLES[m.resource_name]:return {}
  rows[m.resource_name]=i
  if m.resource_name=="VC_Original_Mature_Anatomical_Coat_PBR":
   if m.albedo_texture==null or m.normal_texture==null or m.roughness_texture==null or m.metallic_texture!=m.roughness_texture or not m.normal_enabled:return {}
   for tex:Texture2D in [m.albedo_texture,m.normal_texture,m.roughness_texture]:
    if tex.get_width()!=2048 or tex.get_height()!=2048:return {}
   coat=m
 if rows.size()!=5 or coat==null:return {}
 var cloth_slot:int=rows["VC_Original_Woven_Oxblood_Cloth"]
 var cloth:=mesh.mesh.surface_get_material(cloth_slot).duplicate() as StandardMaterial3D
 if cloth==null:return {}
 # Preserve native player/faction cue on the authored new saddle cloth;
 # real source coat and full existing geometry untouched.
 cloth.albedo_color=Color("#526e7c") if team==0 else Color("#925b49")
 mesh.set_surface_override_material(cloth_slot,cloth)
 return {"mesh":mesh,"sk":sk,"anim":anim,"socket":socket,"role_slots":rows,"coat":coat,"cloth":cloth,"cloth_slot":cloth_slot}
func _ground_sample(clip:String,phase:float)->float:
 var samples:Array=GROUND_IDLE if clip=="Idle" else GROUND_WALK
 var x:float=clampf(phase/float(DURATIONS[clip]),0.,1.)*float(samples.size()-1)
 var a:int=floori(x);var b:int=mini(samples.size()-1,a+1)
 return lerpf(float(samples[a]),float(samples[b]),x-float(a))
func _pose(v,r:Dictionary)->bool:
 var actor:Node3D=r.actor;var rider:Node3D=r.rider;var root:Node3D=r.root;var socket:Node3D=r.socket;var anim:AnimationPlayer=r.anim
 var now:int=Time.get_ticks_msec()
 var moving:bool=int(actor.get_meta("rig_motion_until",-1))>=now
 # Reuse the actual native rider motion decision within this same frame,
 # even if other view/art work exceeded its 100ms wall-clock envelope.
 # No inferred path, hidden target, or prior-frame replay.
 if _default_native_r102(v) or (_default_native_four(v) and OS.get_cmdline_user_args().is_empty()):
  var sample:Dictionary=actor.get_meta("r102_native_mount_motion",{})
  if int(sample.get("frame",-1))==Engine.get_process_frames():moving=bool(sample.get("moving",false))
 var clip:String=String(r.clip) if v.match_paused and not String(r.clip).is_empty() else ("Walk" if moving else "Idle")
 # Current observed native movement only: no synthetic combat, mount speed,
 # animation equivalence, or reconstructed source pose from model order.
 if r.clip!=clip:
  anim.play(clip,0.);anim.pause();r.clip=clip;r.phase=0.
 elif not v.match_paused:
  r.phase=fmod(float(r.phase)+clampf(float(now-int(r.last_ms))*.001,0.,.10),float(DURATIONS[clip]))
 r.last_ms=now
 anim.seek(float(r.phase),true)
 if anim.assigned_animation!=clip or absf(anim.current_animation_position-float(r.phase))>.015:return false
 root.force_update_transform();socket.force_update_transform()
 var actual_socket:Vector3=actor.to_local(socket.global_position)
 var target:Vector3=actor.to_local(rider.global_position)
 var translation:Vector3=root.position+target-actual_socket
 if not translation.is_finite() or absf(translation.x)>.15 or absf(translation.z)>.20:return false
 # Actual offline source pose ground estimate; preserve native rider root
 # untouched. Clamp apparent source hoof support to <=.035 estimated gap,
 # and fail closed on unacceptable actual saddle/rider separation.
 var ground:float=_ground_sample(clip,float(r.phase))*SCALE
 translation.y=clampf(translation.y,-ground-.012,-ground+.035)
 root.position=translation
 root.force_update_transform();socket.force_update_transform()
 var final_socket:Vector3=actor.to_local(socket.global_position)
 var seat_error:float=final_socket.distance_to(target)
 if not is_finite(seat_error) or seat_error>.055:return false
 r["actual_saddle_native_rider_distance"]=seat_error
 r["source_ground_estimate_only"]=root.position.y+ground
 r["actual_observed_moving"]=moving
 return true
func _install(v,row:Dictionary,six_exact:bool=false)->bool:
 if pack==null:return false
 var root:=pack.instantiate() as Node3D
 if root==null:return false
 root.name="R219AuthoredNativeHorseVisual";root.visible=false
 row.actor.add_child(root)
 root.scale=Vector3.ONE*SCALE;root.rotation.y=PI
 var art:=_validate_tree(root,row.team)
 if art.is_empty() or (six_exact and not _tack_original_coat(art.coat)):root.queue_free();return false
 if tack_pack_active and (not tack.imported_candidate_geometry(art) or not _tack_original_coat(art.coat)):
  root.queue_free();return false
 row.merge(art)
 row["root"]=root;row["clip"]="";row["phase"]=0.;row["last_ms"]=Time.get_ticks_msec()
 row["hidden"]=[]
 for node:MeshInstance3D in row.parts:row.hidden.append({"node":node,"was_visible":node.visible})
 # Actual source imported rest socket must fit previous proven .62 native
 # alignment before any original visual is hidden.
 var rest:Vector3=row.actor.to_local(row.socket.global_position)
 if absf(rest.y-.978113)>.055 or absf(rest.z+.0093)>.055 or absf(rest.x)>.03 or not _pose(v,row):
  row.root.queue_free();return false
 if tack_pack_active:
  row["tack_reason"]="waiting for existing shared current worker source maps"
  _update_tack(v,row)
 for q:Dictionary in row.hidden:q.node.hide()
 root.show();bound[row.id]=row
 return true
func tick(v):
 if _default_native_four(v):
  _tick_original_exact(v,true);return
 if not enabled() or not Scope.active_view(v) or v.staff_overview:
  if not bound.is_empty() or (not enabled() and session!=0):reset()
  return
 if session!=v.sim.get_instance_id():reset();session=v.sim.get_instance_id()
 if v.sim.ticks<26 or not error.is_empty():return
 var candidates:Array=[]
 for id:int in v.units:
  var row:=_current(v,id)
  if not row.is_empty():candidates.append(row)
 candidates.sort_custom(func(a,b):return a.id<b.id if is_equal_approx(a.rank,b.rank) else a.rank<b.rank)
 var chosen:Array=candidates.slice(0,CAP)
 var ids:Array=chosen.map(func(r):return r.id)
 for id:int in bound.keys():
  if id not in ids:_restore(bound[id]);bound.erase(id)
 if chosen.is_empty():return
 for id:int in bound.keys():
  if not _pose(v,bound[id]):
   if tack_pack_active:
    if not _fallback_tack("actual chart saddle registration held; original R219 restored"):error="original R219 fallback load held"
   else:
    _restore(bound[id]);bound.erase(id);error="actual native source saddle registration held; original restored"
   return
  _update_tack(v,bound[id])
 var frame:int=Engine.get_process_frames()
 if last_load_frame==frame:return
 if pack==null:
  last_load_frame=frame
  if not _load():error="exact existing authored horse source held"
  return
 for row:Dictionary in chosen:
  if bound.has(row.id):continue
  last_load_frame=frame
  if not _install(v,row):
   if tack_pack_active:
    if not _fallback_tack("exact chart import geometry/coat/socket/material held; original R219 restored"):error="original R219 fallback load held"
   else:error="actual exact source horse rig/socket/material held; original remains"
  return
func receipt(v)->Dictionary:
 var rows:Array=[]
 if (enabled() or _default_native_four(v)) and Scope.active_view(v) and session==v.sim.get_instance_id():
  for id:int in bound:
   var r:Dictionary=bound[id];var c:=_current(v,id)
   if _default_native_four(v) and (not _r366_authenticated() or not _r366_row_current(r,c)):continue
   if c.is_empty() or c.actor!=r.actor or c.body!=r.body or c.rider!=r.rider or c.grip!=r.grip or c.lance!=r.lance or c.selection!=r.selection or not r.root.is_visible_in_tree():continue
   if r.mesh.get_active_material(r.role_slots["VC_Original_Mature_Anatomical_Coat_PBR"])!=r.coat or r.mesh.get_active_material(r.cloth_slot)!=r.cloth:continue
   if not r.hidden.all(func(q):return is_instance_valid(q.node) and not q.node.visible):continue
   rows.append({"id":id,"actual_source_triangles":10444,"actual_current_imported_horse_bind_count":r.mesh.skin.get_bind_count(),"actual_source_clip":str(r.anim.assigned_animation),"actual_source_phase":r.anim.current_animation_position,"actual_observed_native_motion":r.actual_observed_moving,"actual_coat_maps_pixels":[2048,2048,2048],"actual_same_existing_native_rider_body_lance_grip_selection_objects":true,"actual_source_socket_native_rider_distance":r.actual_saddle_native_rider_distance,"offline_source_ground_estimate_only":r.source_ground_estimate_only,"actual_native_gait_pose_equivalence":false,"human_rider_art_upgraded":false,"actual_native_gameplay_mutation":false})
 var result={"schema":"vc-r219-native-authored-mounted-horse/1","enabled":enabled(),"actual_default_native_four_admission":_default_native_four(v),"actual_default_original_source_auth_count":r366_auth_index if _default_native_four(v) else 0,"actual_default_first_bound_tick":r366_first_bound_tick if _default_native_four(v) else -1,"actual_current_rows":rows,"expected_source_sha256":SOURCE_SHA,"actual_native_raw_source_verified":source_raw_verified,"actual_web_original_bytes_may_be_remapped":OS.has_feature("web") and not source_raw_verified,"current_cap":CAP,"error":error,"actual_raster_verified":false,"actual_phone_verified":false}
 if _tack_requested():
  var active:Array=[]
  var hold:Array=[]
  var owner=_tack_owner(v)
  if enabled() and Scope.active_view(v) and session==v.sim.get_instance_id():
   for row:Dictionary in rows:
    var r:Dictionary=bound[int(row.id)]
    if tack_pack_active and tack.current(r,owner):
     active.append({"id":row.id,"actual_tack_triangles":[240,868],"actual_existing_shared_source_2k_pixels":[2048,2048,2048],"actual_native_original_faction_tint_uniform_preserved":true,"actual_raster_verified":false})
    else:hold.append({"id":row.id,"reason":r.get("tack_reason",tack_error)})
  result["native_tack_r267_private"]={"schema":"vc-r267-native-tack-runtime/1","tack_pack_active_exact_raw":tack_pack_active,"candidate_sha256":TACK_SHA,"current_bound_rows":active,"held_rows":hold,"reason":tack_error,"actual_gameplay_mutation":false,"actual_raster_verified":false,"actual_phone_verified":false}
 return result

# Separate exact 6P route. Reuse the prior authored horse visual only; no
# experimental chart, no raw remap claim on Web, no changes to native rider.
func _r366_scope(v)->bool:
 return enabled() and R366ParallelScope.active_view(v) and v.sim.r218_identity() and not v.orientation_suspended

func _default_native_r102(v)->bool:
 return not OS.has_feature("web") and R366ParallelScope.active_view(v) and not v.sim.r218_identity() and v.sim.open_identity=="v102_parallel_fronts_equal_neutral_model_v1" and not enabled() and not _tack_requested() and not v.orientation_suspended

# Independent exact no-flag native Duel route. No optional tack-chart,
# imported Web remaps or old 4P/6P admission changes.
func _default_native_duel(v)->bool:
 return not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and DuelHorseScope.active_view(v) and v.get_tree().current_scene==v and not v.orientation_suspended

func _r366_auth_pins()->Array:
 return R366_WEB_AUTH if OS.has_feature("web") else R366_NATIVE_AUTH

func _r366_authenticated()->bool:
 return r366_auth_index==_r366_auth_pins().size() and r366_auth_verified.size()==_r366_auth_pins().size()

func _r366_auth_step()->bool:
 var pins:Array=_r366_auth_pins()
 if r366_auth_index>=pins.size():return false
 var pin:Dictionary=pins[r366_auth_index]
 var f:=FileAccess.open(pin.path,FileAccess.READ)
 if f==null:return false
 var n:=f.get_length();f.close()
 if n!=int(pin.bytes) or FileAccess.get_sha256(pin.path)!=pin.sha:return false
 r366_auth_verified[pin.path]=pin.sha;r366_auth_index+=1
 return true

func _r366_actor(v,id:int)->Dictionary:
 var own:Dictionary=v.sim._actor(v.seat,id,false)
 if own.is_empty() or own.kind!="horse":return {}
 return _current(v,id)

func _r366_same_actor(r:Dictionary,c:Dictionary)->bool:
 return not c.is_empty() and c.actor==r.actor and c.body==r.body and c.rider==r.rider and c.grip==r.grip and c.lance==r.lance and c.selection==r.selection and c.parts==r.parts

func _r366_row_current(r:Dictionary,c:Dictionary)->bool:
 if not _r366_same_actor(r,c) or not is_instance_valid(r.root) or not r.root.is_visible_in_tree() or r.root.get_parent()!=r.actor or not is_instance_valid(r.mesh) or not is_instance_valid(r.sk) or not is_instance_valid(r.anim):return false
 if r.mesh.skin==null or r.mesh.skin.get_bind_count()!=56 or r.mesh.get_node_or_null(r.mesh.skeleton)!=r.sk:return false
 if r.mesh.get_active_material(r.role_slots["VC_Original_Mature_Anatomical_Coat_PBR"])!=r.coat or r.mesh.get_active_material(r.cloth_slot)!=r.cloth or not _tack_original_coat(r.coat):return false
 return r.hidden.all(func(q):return is_instance_valid(q.node) and not q.node.visible)

func _r366_hold(why:String):
 for row:Dictionary in bound.values():_restore(row)
 bound.clear();error=why;r366_reason="held"

func tick_six(v):
 _tick_original_exact(v,false)

func tick_duel(v,house_job:bool):
 _tick_original_exact(v,false,house_job)

func _tick_original_exact(v,default_four:bool,duel_house_job:bool=false):
 var default_duel:bool=not default_four and _default_native_duel(v)
 var default_r102:bool=not default_four and _default_native_r102(v)
 if not (_default_native_four(v) if default_four else (_r366_scope(v) or default_r102 or default_duel)):
  if session!=0:reset()
  return
 if session!=v.sim.get_instance_id():reset();session=v.sim.get_instance_id()
 if v.sim.ticks<26 or not error.is_empty():return
 var candidates:Array=[]
 for id:int in (v.sim.players[v.seat].troop_ids if (default_four or default_r102 or default_duel) else v.units.keys()):
  var row:=_r366_actor(v,id)
  if not row.is_empty():candidates.append(row)
 candidates.sort_custom(func(x,y):return x.id<y.id if is_equal_approx(x.rank,y.rank) else x.rank<y.rank)
 var chosen:Array=candidates.slice(0,CAP)
 var ids:Array=chosen.map(func(r):return r.id)
 for id:int in bound.keys():
  if id not in ids:
   _restore(bound[id]);bound.erase(id);continue
  var r:Dictionary=bound[id]
  if not _r366_row_current(r,_r366_actor(v,id)):
   _r366_hold("exact current six mounted identity/material held; original restored");return
  if not _pose(v,r):
   _r366_hold("exact current native rider/socket registration held; original restored");return
 if chosen.is_empty():r366_reason="awaiting_close_current_own_cavalry";return
 # Paused/hidden menus may keep existing stable visual, never load new art.
 if v.match_paused or v.match_menu_open() or v.expanded_map_open() or v.debrief!=null:return
 var frame:int=Engine.get_process_frames()
 if r366_last_frame==frame:return
 if default_four:
  if not v.touch.positions.is_empty() or not v.pending.is_empty():return
  if v.r82_environment.forest_work_frame==frame or v.r82_native_architecture.last_upload_frame==frame or v.r83_worker_detail.last_load_frame==frame or v.r159_archer_wool.frame==frame or v.r130_armored_spear.r195_last_action_frame==frame:return
 if default_r102:
  if not v.touch.positions.is_empty() or not v.pending.is_empty():return
  if v.r293_woodland.forest_work_frame==frame or v.r142_keep.r296_frame==frame or v.r316_worker.r316_last_frame==frame or v.r359_spear.r359_last_frame==frame:return
  if v.r350_six_ore!=null and v.r350_six_ore.last_frame==frame:return
 if default_duel:
  if duel_house_job or not v.touch.positions.is_empty() or not v.pending.is_empty():return
  if v.duel_detailed_keep.full_aux_frame==frame or v.r316_duel_worker.r316_last_frame==frame or v.duel_product_materials.duel_ore.last_frame==frame or v.duel_product_materials.duel_spear.r359_last_frame==frame:return
 if not _r366_authenticated():
  r366_last_frame=frame;r366_reason="exact_original_source_or_actual_prior_packed_import"
  if not _r366_auth_step():_r366_hold("exact six mounted source/import bytes held")
  return
 if pack==null:
  r366_last_frame=frame;r366_reason="loading_original_authored_mount"
  source_raw_verified=not OS.has_feature("web")
  if not _load_original():_r366_hold("exact original authored mount scene held")
  return
 for r:Dictionary in chosen:
  if bound.has(r.id):continue
  r366_last_frame=frame
  if not _install(v,r,true):_r366_hold("exact original mount coat/rig/socket held; native original remains");return
  if r366_first_bound_tick<0:r366_first_bound_tick=v.sim.ticks
  r366_reason="actual_native_candidate_bound";return
 r366_reason="current_native_candidates_settled"

func six_receipt(v)->Dictionary:
 var rows:Array=[]
 var native_r102:bool=_default_native_r102(v)
 if (_r366_scope(v) or native_r102) and v.sim.get_instance_id()==session and _r366_authenticated():
  for id:int in bound:
   var r:Dictionary=bound[id]
   if not _r366_row_current(r,_r366_actor(v,id)):continue
   rows.append({"id":id,"current_exact_authored_roles":ROLES.duplicate(),"actual_source_triangles":10444,"actual_original_coat_role_triangles":8808,"actual_original_coat_map_pixels":[2048,2048,2048],"actual_original_coat_texture_paths_exact":true,"actual_source_clip":str(r.anim.assigned_animation),"actual_source_phase":r.anim.current_animation_position,"actual_source_socket_native_rider_distance":r.actual_saddle_native_rider_distance,"actual_same_native_rider_body_lance_grip_selection_objects":true,"offline_source_ground_estimate_only":r.source_ground_estimate_only,"actual_native_gameplay_mutation":false,"full_cavalry_hd_claim":false,"human_rider_art_upgraded":false,"tack_high_resolution_claim":false})
 return {"schema":"vc-r366-six-exact-original-authored-cavalry/1","current_rows":rows,"actual_default_native_r102":native_r102 and session==v.sim.get_instance_id() and _r366_authenticated(),"actual_original_auth_verified":_r366_authenticated(),"actual_original_raw_source_verified":source_raw_verified,"actual_packed_import_verified":OS.has_feature("web") and _r366_authenticated(),"actual_source_auth_count":r366_auth_index,"first_bound_tick":r366_first_bound_tick,"reason":r366_reason,"error":error,"current_cap":CAP,"actual_raster_verified":false,"actual_phone_verified":false}

func duel_receipt(v)->Dictionary:
 var rows:Array=[]
 var native_duel:bool=_default_native_duel(v)
 if native_duel and v.sim.get_instance_id()==session and _r366_authenticated():
  for id:int in bound:
   var r:Dictionary=bound[id]
   if not _r366_row_current(r,_r366_actor(v,id)):continue
   rows.append({"id":id,"current_exact_authored_roles":ROLES.duplicate(),"actual_source_triangles":10444,"actual_original_coat_role_triangles":8808,"actual_original_coat_map_pixels":[2048,2048,2048],"actual_original_coat_texture_paths_exact":true,"actual_source_clip":str(r.anim.assigned_animation),"actual_source_phase":r.anim.current_animation_position,"actual_source_socket_native_rider_distance":r.actual_saddle_native_rider_distance,"actual_same_native_rider_body_lance_grip_selection_objects":true,"offline_source_ground_estimate_only":r.source_ground_estimate_only,"actual_native_gameplay_mutation":false,"full_cavalry_hd_claim":false,"human_rider_art_upgraded":false,"tack_high_resolution_claim":false})
 return {"schema":"vc-duel-exact-original-authored-cavalry/1","current_rows":rows,"actual_default_native_duel":native_duel and session==v.sim.get_instance_id() and _r366_authenticated(),"actual_original_auth_verified":_r366_authenticated(),"actual_original_raw_source_verified":source_raw_verified,"actual_packed_import_verified":OS.has_feature("web") and _r366_authenticated(),"actual_source_auth_count":r366_auth_index,"first_bound_tick":r366_first_bound_tick,"reason":r366_reason,"error":error,"current_cap":CAP,"actual_raster_verified":false,"actual_phone_verified":false}
