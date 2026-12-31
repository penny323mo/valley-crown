extends RefCounted
## PRIVATE OPT-IN source-fit prototype; no production art qualification.
## Actual old actor, 25-bone Skin, animation, movement and selection unchanged.
## Original donor authored body on two render-only mesh children; old actual
## mesh remains untouched and restores atomically. No donor sword/scabbard.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const DONOR="res://art/frontier_donor/man-at-arms.glb"
const RAW="res://art/native-r130-actor-body/man-at-arms-skinned-body.bin"
const RAW_SHA="b81c8f076dd469fee2b28d55035171651de9cf034c78a358148d62ba9a661cc6"
const RIGS=["res://art/frontier_units/spearman.glb","res://art/frontier_units/spearman-role-art.glb"]
const NAMES=["root","pelvis","spine_01","spine_02","spine_03","neck_01","Head","clavicle_l","upperarm_l","lowerarm_l","hand_l","prop_shield","clavicle_r","upperarm_r","lowerarm_r","hand_r","prop_spear","thigh_l","calf_l","foot_l","ball_l","thigh_r","calf_r","foot_r","ball_r"]
const REST=[Vector3(0.00000000,0.00000000,-0.00000000),Vector3(-0.00000000,0.94909996,-0.04299998),Vector3(0.00000000,1.07200003,-0.00690005),Vector3(0.00000000,1.17780006,0.00389996),Vector3(0.00000000,1.31090009,0.00689991),Vector3(-0.00000000,1.52050006,-0.04140006),Vector3(-0.00000000,1.59980011,-0.01740006),Vector3(0.03140000,1.49530029,0.03349994),Vector3(0.19189999,1.45550025,-0.06540004),Vector3(0.44289985,1.45550048,-0.07300007),Vector3(0.68319976,1.45550025,-0.06540013),Vector3(0.68319976,1.45550025,-0.06540013),Vector3(-0.03140000,1.49530005,0.03349994),Vector3(-0.19189997,1.45550013,-0.06540006),Vector3(-0.44289982,1.45550013,-0.07300009),Vector3(-0.68319976,1.45550013,-0.06540013),Vector3(-0.68319982,1.45550025,-0.06540013),Vector3(0.09060001,0.97119993,-0.03600001),Vector3(0.09059999,0.54239976,-0.03610016),Vector3(0.09059998,0.08649962,-0.08750026),Vector3(0.09059997,0.01519968,0.05469948),Vector3(-0.09060000,0.97119993,-0.03600001),Vector3(-0.09060001,0.54239982,-0.03610014),Vector3(-0.09059999,0.08649966,-0.08750026),Vector3(-0.09059999,0.01519971,0.05469949)]
const CLIPS=["attack","death","hit","idle","walk"]
const VERTICES=10082
const TEXTURED=2949
const CONSTANT_UV=2384
const CAP=3
const R359_WEB_AUTH:Array[Dictionary]=[
 {"path":"res://art/frontier_donor/man-at-arms.glb.import","sha":"7ad2d6b3944bdd81508ed82fbfd977e7a51493c21ba3403bd0c4605e6d54f97e","bytes":172},
 {"path":"res://art/frontier_donor/man-at-arms_base.png.import","sha":"89b38a0eab30954dae65fc6623fd71728faadcdb1e68d6c2e94901969c7e03a5","bytes":272},
 {"path":"res://art/frontier_donor/man-at-arms_metal-rough.png.import","sha":"2a561b7b6580caf920b7c7fa07d1e414fdce83cc8a218a01fbd7cad23153af97","bytes":279},
 {"path":"res://art/frontier_donor/man-at-arms_normal.png.import","sha":"3f2821b7e89e4253ddb059d25cca95f9a5ab284abf1ec205507ed234430175f8","bytes":274},
 {"path":"res://art/frontier_units/spearman.glb.import","sha":"8b1590ea47875a8fb66319eaddfcee7afbca04cbdbdaebed58f74960c7862491","bytes":170},
 {"path":"res://art/frontier_units/spearman_spearman_atlas.png.import","sha":"0008c1e4aa88172cb9f7d89a25c13af436a769b9f55c3d730d2c4beffe3d5b57","bytes":212},
 {"path":"res://.godot/imported/man-at-arms.glb-049aa2eb5a5d1412eb5face30847ff8c.scn","sha":"569fe9e588ece6252e06252d18ff77522dc8241ce6c758a2d939dd00f077db8d","bytes":215156},
 {"path":"res://.godot/imported/man-at-arms_base.png-96560d0c899f363a9c50d4cbb9879cdd.ctex","sha":"e5a0c5219ffb1bd2047799e5e6df255b62aced6ab8ac2e69f935e0f4b5f6a5c3","bytes":193576},
 {"path":"res://.godot/imported/man-at-arms_metal-rough.png-b6a0befa84b68acecc6bc3ba6e67819c.ctex","sha":"31100ddc471d114ab1cca958251434a976a982e862b2bcec9858975520828310","bytes":1010},
 {"path":"res://.godot/imported/man-at-arms_normal.png-9f6512aa6fad07e9ecb8e2208672bfc1.ctex","sha":"8a6ee73643c653b3ac7b8241f35c304754cb744313a06d119f14c770e823ad4f","bytes":280756},
 {"path":"res://.godot/imported/spearman.glb-6d8fc654d0604964fd63a219c57e5ca5.scn","sha":"fe3ef5f6bebd1109651a90fc0e3a2b64ec7760b7169c52103c679c62752fafc8","bytes":210310},
 {"path":"res://.godot/imported/spearman_spearman_atlas.png-97d470087cc0bf69a3e73b40fcdbc74c.ctex","sha":"d3bc9ea26549692d58f9b7f4ba32e95bd4552318a5b58f75abff5eface0f0200","bytes":361330},
]
const R359_NATIVE_AUTH:Array[Dictionary]=[
 {"path":"res://art/frontier_units/spearman.glb","sha":"b8c3771d00fe23903a1626f3b6f07ccc32157425c8a00b4f6eceb59a0e4bddc1","bytes":998968},
 {"path":"res://art/frontier_units/spearman_spearman_atlas.png","sha":"138cccee93845e4d50a7198ac83df872539affe3bdb226aec9b5a20b1a946d7b","bytes":545176},
 {"path":"res://art/frontier_donor/man-at-arms.glb","sha":"bfb7b378f58570a6fc6cbc8c41f45e7937f88dff9e734e25a84f53def3a97468","bytes":1255176},
 {"path":"res://art/frontier_donor/man-at-arms_base.png","sha":"1e7d0e33fee32b16c630f9528c965acc6ac003e43d8830c310ce5969ed13697d","bytes":241485},
 {"path":"res://art/frontier_donor/man-at-arms_normal.png","sha":"f40cd1b72bac836317c8b48711601b0ba0458e987c083395da8ae0d477893e4f","bytes":251493},
 {"path":"res://art/frontier_donor/man-at-arms_metal-rough.png","sha":"a3c3d0b01b5e8cf57c74bd54b96d754885674232bed616ec63462496007cd792","bytes":1541},
]
# Distinct native 6P art-only adapter. Do not widen legacy 4P flag/scope.
const R359ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const DuelSpearScope=preload("res://frontier_r62_duel_art_scope.gd")
const R359_SIX_CAP:=2
const R359_MIN_PROJECTED:=18.
const R359_HOLD_PROJECTED:=16.
const R359_AUTH_FRAME_FILES:=6
const R359_AUTH_FRAME_BYTES:=256*1024
var r359_auth_index:int=0
var r359_verified:Dictionary={}
var r359_last_frame:int=-1
var r359_next_tick:int=0
var r359_first_bound_tick:int=-1
var r359_reason:="not_started"
var r359_shared_maps:Dictionary={}
const R133Leather=preload("res://frontier_r133_armored_leather.gd")
var r133_leather=R133Leather.new()
const R140Chainmail=preload("res://frontier_r140_armored_chainmail.gd")
var r140_chainmail=R140Chainmail.new()
const R145Woven=preload("res://frontier_r145_armored_woven.gd")
var r145_woven=R145Woven.new()
const R170Helmet=preload("res://frontier_r170_native_helmet.gd")
var r170_helmet=R170Helmet.new()
const R199Garment=preload("res://frontier_r199_native_stitched_garment.gd")
var r199_garment=R199Garment.new()
var detail:ArrayMesh
var raw_material:StandardMaterial3D
var held_material:StandardMaterial3D
var bound:Dictionary={}
var preserved_meshes:Dictionary={}
var exact_skins:Dictionary={}
var error:=""
var model_id:=0
var next_tick:=0
# R195: retain normal current actor recheck cadence when idle; while an
# eligible native actor awaits its source material chain, allow one exact
# source step per genuine distinct process frame instead of 13 sim ticks.
var r195_progress_live:=false
var r195_last_action_frame:=-1
var r195_last_scan_tick:=-1
var r195_last_eligible_count:=0
var r195_reason:="not_started"
func _r195_pending()->bool:
 return detail==null or (r133_leather.enabled() and not r133_leather.finalized) or (r140_chainmail.enabled() and not r140_chainmail.finalized) or (r145_woven.enabled() and not r145_woven.finalized) or (r170_helmet.enabled() and not r170_helmet.finalized) or (r199_garment.enabled() and not r199_garment.finalized)
func _r195_action(frame:int,reason:String):
 r195_last_action_frame=frame;r195_reason=reason
func _r195_receipt(v)->Dictionary:
 var live:bool=Scope.active_view(v) and model_id==v.sim.get_instance_id()
 return {"schema":"vc-r195-native-source-stage-cadence/1","same_current_model":live,"last_native_candidate_scan_tick":r195_last_scan_tick if live else -1,"last_native_eligible_actor_count":r195_last_eligible_count if live else 0,"pending_exact_source":_r195_pending() if live else false,"actual_distinct_process_frame_action":r195_last_action_frame if live else -1,"last_stage_reason":r195_reason if live else "unmounted","decoded_exact_source_texture_objects":{"leather":r133_leather.textures.size(),"mail":r140_chainmail.textures.size(),"woven":r145_woven.textures.size(),"helmet":r170_helmet.textures.size()} if live else {},"actual_gpu_completion_verified":false}

func enabled()->bool:return "--r130-armored-spear-pilot" in OS.get_cmdline_user_args()
func _default_native_four(v)->bool:
 if OS.has_feature("web") or not Scope.active_view(v):return false
 for flag:String in ["--r130-armored-spear-pilot","--r133-armored-leather-pilot","--r140-armored-chainmail-pilot","--r145-armored-woven-pilot","--r170-armored-helmet-pilot","--r199-armored-stitched-garment-pilot"]:
  if flag in OS.get_cmdline_user_args():return false
 return true

func _default_native_r102(v)->bool:
 # Only current default native six; no Web or R218 flag admission change.
 if OS.has_feature("web") or not R359ParallelScope.active_view(v) or v.sim.r218_identity() or v.sim.open_identity!="v102_parallel_fronts_equal_neutral_model_v1":return false
 for flag:String in ["--r130-armored-spear-pilot","--r133-armored-leather-pilot","--r140-armored-chainmail-pilot","--r145-armored-woven-pilot","--r170-armored-helmet-pilot","--r199-armored-stitched-garment-pilot"]:
  if flag in OS.get_cmdline_user_args():return false
 return true

# Exact no-flag native Duel only; independent of R102/R218/Web.
func _default_native_duel(v)->bool:
 return not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and DuelSpearScope.active_view(v) and v.get_tree().current_scene==v

func _r359_pins(default_four:bool)->Array:
 if not default_four:return R359_WEB_AUTH if OS.has_feature("web") else R359_NATIVE_AUTH
 var pins:=R359_NATIVE_AUTH.duplicate()
 pins[0]={"path":"res://art/frontier_units/spearman-role-art.glb","sha":"3fcaa584746aab8b6819324c23cd0cf63d6e4f85dd03a3d32f3d3b6492ae59ef","bytes":998968}
 pins[1]={"path":"res://art/frontier_units/spearman-role-art_spearman_atlas.png","sha":"138cccee93845e4d50a7198ac83df872539affe3bdb226aec9b5a20b1a946d7b","bytes":545176}
 return pins
func _tris(mesh:Mesh,slot:int)->int:
 # ArrayMesh exposes the exact existing index count without unpacking
 # positions, UVs, weights, normals or index arrays on every role check.
 # Retain the original path for any non-indexed or non-ArrayMesh source.
 if mesh is ArrayMesh:
  var count:int=(mesh as ArrayMesh).surface_get_array_index_len(slot)
  if count>0:return int(count/3)
 var a:Array=mesh.surface_get_arrays(slot)
 return int(a[Mesh.ARRAY_INDEX].size()/3)
func _restore(row:Dictionary):
 var old:MeshInstance3D=row.old
 for n:MeshInstance3D in [row.new_body,row.preserved]:
  if is_instance_valid(n):
   if n.get_parent()!=null:n.get_parent().remove_child(n)
   n.queue_free()
 if is_instance_valid(old) and old.mesh==row.old_mesh:old.visible=row.old_visible
 for slot:Dictionary in row.hidden:
  if is_instance_valid(slot.node):slot.node.visible=slot.was_visible
func reset():
 for row:Dictionary in bound.values():_restore(row)
 r199_garment.reset()
 r170_helmet.reset()
 r145_woven.reset()
 r140_chainmail.reset()
 r133_leather.reset()
 bound.clear();preserved_meshes.clear();exact_skins.clear()
 detail=null;raw_material=null;held_material=null
 model_id=0;next_tick=0;error=""
 r195_progress_live=false;r195_last_action_frame=-1;r195_last_scan_tick=-1;r195_last_eligible_count=0;r195_reason="not_started"
 r359_auth_index=0;r359_verified.clear();r359_last_frame=-1;r359_next_tick=0;r359_first_bound_tick=-1;r359_reason="not_started";r359_shared_maps.clear()

func _source_material()->bool:
 var pack:=load(DONOR) as PackedScene
 if pack==null:error="original signed licensed donor import unavailable";return false
 var node:=pack.instantiate()
 var found:MeshInstance3D
 for m:MeshInstance3D in node.find_children("*","MeshInstance3D",true,false):
  if m.skin!=null and m.skin.get_bind_count()==17 and m.mesh!=null and m.mesh.get_surface_count()==1 and _tris(m.mesh,0)==6199:
   if found!=null:node.free();error="ambiguous donor";return false
   found=m
 if found==null:node.free();error="exact resident 6199tri donor import missing";return false
 var orig:=found.mesh.surface_get_material(0) as StandardMaterial3D
 if orig==null or orig.resource_name!="Mobile single PBR atlas" or orig.albedo_texture==null or orig.normal_texture==null or orig.roughness_texture==null or orig.metallic_texture==null:
  node.free();error="exact original donor atlas missing";return false
 for t:Texture2D in [orig.albedo_texture,orig.normal_texture,orig.roughness_texture,orig.metallic_texture]:
  if t.get_width()!=512 or t.get_height()!=512:node.free();error="actual original 512 PBR dimensions differ";return false
 raw_material=orig.duplicate() as StandardMaterial3D
 held_material=orig.duplicate() as StandardMaterial3D
 node.free()
 if raw_material==null or held_material==null:error="actual donor material clone absent";return false
 # Original diffuse/roughness/metal remain actual; no fabrication of
 # tangent detail on source constant/degenerate atlas regions.
 held_material.normal_enabled=false
 raw_material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
 held_material.texture_filter=raw_material.texture_filter
 return true

func _load()->bool:
 if not _source_material():return false
 var bytes:=FileAccess.get_file_as_bytes(RAW)
 if bytes.size()!=870576 or FileAccess.get_sha256(RAW)!=RAW_SHA or bytes.slice(0,8).get_string_from_ascii()!="VCRIG130" or bytes.decode_u32(8)!=VERTICES or bytes.decode_u32(12)!=TEXTURED*3 or bytes.decode_u32(16)!=CONSTANT_UV*3:
  error="exact source-derived 25-bind geometry bytes mismatch";return false
 var c:=20
 var pf:=bytes.slice(c,c+VERTICES*12).to_float32_array();c+=VERTICES*12
 var nf:=bytes.slice(c,c+VERTICES*12).to_float32_array();c+=VERTICES*12
 var uf:=bytes.slice(c,c+VERTICES*8).to_float32_array();c+=VERTICES*8
 var tangent:=bytes.slice(c,c+VERTICES*16).to_float32_array();c+=VERTICES*16
 var bones:=bytes.slice(c,c+VERTICES*16).to_int32_array();c+=VERTICES*16
 var weights:=bytes.slice(c,c+VERTICES*16).to_float32_array();c+=VERTICES*16
 var it:=bytes.slice(c,c+TEXTURED*12).to_int32_array();c+=TEXTURED*12
 var ic:=bytes.slice(c).to_int32_array()
 var p:=PackedVector3Array();var n:=PackedVector3Array();var uv:=PackedVector2Array()
 p.resize(VERTICES);n.resize(VERTICES);uv.resize(VERTICES)
 for k:int in VERTICES:
  p[k]=Vector3(pf[k*3],pf[k*3+1],pf[k*3+2]);n[k]=Vector3(nf[k*3],nf[k*3+1],nf[k*3+2]);uv[k]=Vector2(uf[k*2],uf[k*2+1])
  var w:=0.0
  for q:int in 4:
   var b:int=bones[k*4+q];var x:float=weights[k*4+q]
   if b<0 or b>=25 or x<0.:error="invalid retarget native bind";return false
   w+=x
  if absf(w-1.)>.001 or not p[k].is_finite() or not n[k].is_finite() or not uv[k].is_finite():error="invalid source geometry data";return false
 var ar:Array=[];ar.resize(Mesh.ARRAY_MAX)
 ar[Mesh.ARRAY_VERTEX]=p;ar[Mesh.ARRAY_NORMAL]=n;ar[Mesh.ARRAY_TEX_UV]=uv;ar[Mesh.ARRAY_TANGENT]=tangent;ar[Mesh.ARRAY_BONES]=bones;ar[Mesh.ARRAY_WEIGHTS]=weights
 var mesh:=ArrayMesh.new()
 for row:Dictionary in [{"ix":it,"mat":raw_material,"tris":TEXTURED},{"ix":ic,"mat":held_material,"tris":CONSTANT_UV}]:
  ar[Mesh.ARRAY_INDEX]=row.ix
  mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,ar)
  var slot:int=mesh.get_surface_count()-1
  if _tris(mesh,slot)!=row.tris:error="actual skinned source surface mismatch";return false
  mesh.surface_set_material(slot,row.mat)
 if mesh.get_surface_count()!=2:error="actual complete body surface count";return false
 detail=mesh
 return true

func _skin_names(s:Skin,sk:Skeleton3D)->Array:
 if s==null or s.get_bind_count()!=25 or sk.get_bone_count()!=25:return []
 var a:Array=[]
 for i:int in 25:
  var name:StringName=s.get_bind_name(i)
  if name.is_empty() and s.get_bind_bone(i)>=0:name=sk.get_bone_name(s.get_bind_bone(i))
  if str(name)!=NAMES[i] or sk.find_bone(name)!=i or sk.get_bone_global_rest(i).origin.distance_to(REST[i])>.002:return []
  a.append(s.get_bind_pose(i))
 return a
func _actual_prior_body(rig:Node3D)->MeshInstance3D:
 var found:MeshInstance3D
 for m:MeshInstance3D in rig.find_children("*","MeshInstance3D",true,false):
  if m.name in ["PrivateR130AuthoredBody","PrivateR130NativeHandsProps"]:continue
  if m.skin==null or m.mesh==null or m.mesh.get_surface_count()!=2 or _tris(m.mesh,0)!=4981 or _tris(m.mesh,1)!=44:continue
  if found!=null:return null
  found=m
 return found
func _exact_import_skin(path:String)->Array:
 if exact_skins.has(path):return exact_skins[path]
 var pack:=load(path) as PackedScene
 if pack==null:return []
 var rig:=pack.instantiate() as Node3D
 if rig==null:return []
 var rows:Array=[]
 for m:MeshInstance3D in rig.find_children("*","MeshInstance3D",true,false):
  if m.skin==null or m.mesh==null or m.mesh.get_surface_count()!=2 or _tris(m.mesh,0)!=4981 or _tris(m.mesh,1)!=88:continue
  var sk:=m.get_node_or_null(m.skeleton) as Skeleton3D
  if sk!=null:rows.append(_skin_names(m.skin,sk))
 rig.free()
 if rows.size()!=1 or rows[0].size()!=25:return []
 exact_skins[path]=rows[0];return rows[0]
func _same_skin(old:MeshInstance3D,sk:Skeleton3D,path:String)->bool:
 var prior:=_skin_names(old.skin,sk);var exact:=_exact_import_skin(path)
 if prior.size()!=25 or exact.size()!=25:return false
 for i:int in 25:
  if not prior[i].is_equal_approx(exact[i]):return false
 return true

func _dominant(i:int,b:PackedInt32Array,w:PackedFloat32Array)->int:
 var best:float=-1.;var result:int=-1
 for j:int in 4:
  var k:int=i*4+j
  if w[k]>best:best=w[k];result=b[k]
 return result
func _keep_native(i:int,p:PackedVector3Array,b:PackedInt32Array,w:PackedFloat32Array)->bool:
 var bone:int=_dominant(i,b,w);var x:Vector3=p[i]
 if bone in [11,16]:return true
 return absf(x.x)>=.659 and x.y>=1.34 and x.y<=1.51 and absf(x.z)<.16 and bone in [9,10,14,15]
func _actual_native_retained(old:MeshInstance3D)->ArrayMesh:
 var key:int=old.mesh.get_instance_id()
 if preserved_meshes.has(key):return preserved_meshes[key]
 var a:Array=old.mesh.surface_get_arrays(0)
 var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var b:PackedInt32Array=a[Mesh.ARRAY_BONES];var w:PackedFloat32Array=a[Mesh.ARRAY_WEIGHTS];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 if p.size()*4!=b.size() or b.size()!=w.size() or ix.size()!=4981*3:return null
 var kept:=PackedInt32Array();var spear_count:=0
 for k:int in range(0,ix.size(),3):
  var tri:PackedInt32Array=ix.slice(k,k+3)
  if not (_keep_native(tri[0],p,b,w) and _keep_native(tri[1],p,b,w) and _keep_native(tri[2],p,b,w)):continue
  if _dominant(tri[0],b,w)==11 and _dominant(tri[1],b,w)==11 and _dominant(tri[2],b,w)==11:continue
  if _dominant(tri[0],b,w)==16 and _dominant(tri[1],b,w)==16 and _dominant(tri[2],b,w)==16:spear_count+=1
  kept.append_array(tri)
 if kept.size()!=736*3 or spear_count!=88:return null
 a[Mesh.ARRAY_INDEX]=kept
 var result:=ArrayMesh.new();result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
 if result.get_surface_count()!=1 or _tris(result,0)!=736:return null
 result.surface_set_material(0,old.mesh.surface_get_material(0))
 preserved_meshes[key]=result
 return result

func _current(v,id:int)->Dictionary:
 if not v.units.has(id) or not v.sim.people.has(id):return {}
 var data:Dictionary=v.sim.people[id]
 if data.hp<=0. or data.kind!="spear" or data.seat!=v.seat or v.sim.players[data.seat].team!=0 or not v.visible_now(data.pos) or not v.sim._visible(v.seat,data.pos):return {}
 var actor:Node3D=v.units[id]
 if not is_instance_valid(actor) or not actor.is_visible_in_tree() or actor.get_meta("visual_faction","")!="wardens":return {}
 var at:=actor.global_position+Vector3.UP*.6
 if v.camera.is_position_behind(at) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(at)):return {}
 var rig:=actor.get_meta("rig_mesh",null) as Node3D
 var anim:=actor.get_meta("rig_anim",null) as AnimationPlayer
 var selection:=actor.get_node_or_null("Selection") as MeshInstance3D
 if rig==null or anim==null or selection==null or not selection.mesh is TorusMesh or rig.scene_file_path not in RIGS:return {}
 for clip:String in CLIPS:
  if not anim.has_animation(clip):return {}
 var old:=_actual_prior_body(rig)
 if old==null or old.get_parent()==null:return {}
 var sk:=old.get_node_or_null(old.skeleton) as Skeleton3D
 if sk==null or not _same_skin(old,sk,rig.scene_file_path):return {}
 if actor.get_meta("wardens_replaced_board_triangles",0)!=44:return {}
 var shield:=sk.get_node_or_null("AuthenticVinishCurvedShield")
 if shield==null:shield=sk.get_node_or_null("WardensHeaterShield")
 if shield==null or not shield.is_visible_in_tree():return {}
 return {"actor":actor,"rig":rig,"old":old,"sk":sk,"anim":anim,"selection":selection,"shield":shield,"rank":v.camera.unproject_position(at).distance_to(v.get_viewport().get_visible_rect().get_center())}
func _child(old:MeshInstance3D,mesh:Mesh,label:String)->MeshInstance3D:
 var n:=MeshInstance3D.new();n.name=label;n.mesh=mesh;n.skin=old.skin;n.skeleton=old.skeleton;n.transform=old.transform
 n.cast_shadow=old.cast_shadow;n.layers=old.layers;n.extra_cull_margin=old.extra_cull_margin;n.visible=false
 old.get_parent().add_child(n)
 return n
func _install(r:Dictionary)->bool:
 var old:MeshInstance3D=r.old
 if not old.visible:return false
 var retain:=_actual_native_retained(old)
 if retain==null:error="exact actual original 648 hand and 88 spear triangle split unavailable";return false
 var original_mat:=old.get_active_material(0)
 if original_mat==null:return false
 var fresh:=_child(old,detail,"PrivateR130AuthoredBody")
 var hands:=_child(old,retain,"PrivateR130NativeHandsProps")
 hands.set_surface_override_material(0,original_mat)
 if fresh.get_node_or_null(fresh.skeleton)!=r.sk or hands.get_node_or_null(hands.skeleton)!=r.sk or fresh.skin!=old.skin or hands.skin!=old.skin or fresh.transform!=old.transform or hands.transform!=old.transform or hands.get_active_material(0)!=original_mat:
  fresh.queue_free();hands.queue_free();error="cannot bind same live native rig";return false
 # Hide only known old overlapping procedural wardrobe; keep shield/actual
 # grip attached unchanged. Old actor/rig/animation/selection stay untouched.
 var hidden:Array=[]
 for label:String in ["Wardrobe_Head","Wardrobe_spine_03","WardensSurcoatLeft","WardensSurcoatRight"]:
  var n:=r.sk.get_node_or_null(label) as Node3D
  if n!=null:hidden.append({"node":n,"was_visible":n.visible})
 r["old_mesh"]=old.mesh;r["old_visible"]=old.visible;r["hidden"]=hidden
 r["new_body"]=fresh;r["preserved"]=hands;r["native_material"]=original_mat
 for row:Dictionary in hidden:row.node.hide()
 old.hide();fresh.show();hands.show()
 bound[r.id]=r
 return true
func tick(v):
 if _default_native_four(v):
  _tick_original_exact(v,true);return
 if not enabled() or not Scope.active_view(v) or v.staff_overview:
  if not bound.is_empty() or (not enabled() and model_id!=0):reset()
  return
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 if not error.is_empty() or v.sim.ticks<26:return
 # A real currently eligible actor can keep its staged source advancing
 # even when native simulation ticks progress slowly on software/mobile.
 # No timer, forced redraw or inferred GPU completion.
 var frame:int=Engine.get_process_frames()
 if frame==r195_last_action_frame:return
 if not r195_progress_live and v.sim.ticks<next_tick:return
 r195_last_scan_tick=v.sim.ticks
 var candidates:Array=[]
 for id:int in v.units:
  var row:=_current(v,id)
  if not row.is_empty():row["id"]=id;candidates.append(row)
 candidates.sort_custom(func(a,b):return a.id<b.id if is_equal_approx(a.rank,b.rank) else a.rank<b.rank)
 var chosen:Array=candidates.slice(0,CAP)
 var ids:Array=chosen.map(func(x):return x.id)
 for id:int in bound.keys():
  if id not in ids:_restore(bound[id]);bound.erase(id)
 r195_last_eligible_count=chosen.size()
 if chosen.is_empty():
  r195_progress_live=false;next_tick=v.sim.ticks+13;r195_reason="waiting_actual_visible_actor"
  return
 r195_progress_live=true
 if detail==null:
  _r195_action(frame,"exact_authored_body_source");_load();return
 if r133_leather.enabled() and not r133_leather.finalized:
  _r195_action(frame,"exact_leather_stage")
  detail=r133_leather.step(detail,raw_material,held_material)
  return
 if r140_chainmail.enabled() and not r140_chainmail.finalized:
  _r195_action(frame,"exact_chainmail_stage")
  detail=r140_chainmail.step(detail,r133_leather)
  return
 if r145_woven.enabled() and not r145_woven.finalized:
  _r195_action(frame,"exact_woven_stage")
  detail=r145_woven.step(detail,r133_leather,r140_chainmail)
  return
 if r170_helmet.enabled() and not r170_helmet.finalized:
  _r195_action(frame,"exact_helmet_stage")
  detail=r170_helmet.step(detail,r145_woven,r133_leather,r140_chainmail)
  return
 if r199_garment.enabled() and not r199_garment.finalized:
  _r195_action(frame,"exact_stitched_garment_stage")
  detail=r199_garment.step(detail,r170_helmet,r145_woven,r133_leather,r140_chainmail)
  return
 # After each completed material chain, attach at most one exact current
 # actor on a fresh process frame. No primitive substitute or partial body.
 for r:Dictionary in chosen:
  if not bound.has(r.id):
   _r195_action(frame,"actual_current_actor_mount")
   if not _install(r) and error.is_empty():
    # An eligibility race must not reattempt every frame.
    r195_progress_live=false;next_tick=v.sim.ticks+13;r195_reason="current_mount_held"
   return
 r195_progress_live=false;next_tick=v.sim.ticks+13;r195_reason="current_actor_scan_settled"
func _r359_scope(v)->bool:
 return R359ParallelScope.active_view(v) and v.sim.r218_identity() and enabled() and r133_leather.enabled() and r140_chainmail.enabled() and r145_woven.enabled() and r170_helmet.enabled() and r199_garment.enabled()

func _r359_authenticated(default_four:bool=false)->bool:
 var pins:Array=_r359_pins(default_four)
 return r359_auth_index==pins.size() and r359_verified.size()==pins.size()

func _r359_auth_step(default_four:bool=false)->bool:
 var pins:Array=_r359_pins(default_four)
 var count:int=0;var bytes:int=0
 while r359_auth_index<pins.size() and count<R359_AUTH_FRAME_FILES:
  var pin:Dictionary=pins[r359_auth_index]
  if count>0 and bytes+int(pin.bytes)>R359_AUTH_FRAME_BYTES:break
  var f:=FileAccess.open(pin.path,FileAccess.READ)
  if f==null:return false
  var size:int=f.get_length()
  f.close()
  if size!=int(pin.bytes) or FileAccess.get_sha256(pin.path)!=pin.sha:return false
  r359_verified[pin.path]=pin.sha;r359_auth_index+=1
  count+=1;bytes+=size
  if bytes>=R359_AUTH_FRAME_BYTES:break
 return count>0

func _r359_visible_candidate(v,id:int,hold:bool,default_four:bool=false)->bool:
 # Before touching the art/rig, require the exact current owned roster,
 # native visibility, actual live view, viewport and projected native body.
 if not v.units.has(id) or not v.sim.people.has(id):return false
 var d:Dictionary=v.sim.people[id]
 if d.seat!=v.seat or d.kind!="spear" or d.hp<=0. or not v.visible_now(d.pos) or not v.sim._visible(v.seat,d.pos):return false
 var actor:Node3D=v.units[id]
 if not is_instance_valid(actor) or not actor.is_visible_in_tree() or actor.get_meta("visual_faction","")!="wardens":return false
 var rig:=actor.get_meta("rig_mesh",null) as Node3D
 if rig==null or rig.scene_file_path!=("res://art/frontier_units/spearman-role-art.glb" if default_four else "res://art/frontier_units/spearman.glb") or not rig.scale.is_equal_approx(Vector3.ONE*.68):return false
 var p:Vector3=actor.global_position;var head:Vector3=p+Vector3.UP*(1.8*.68)
 if v.camera.is_position_behind(p) or v.camera.is_position_behind(head):return false
 var a:Vector2=v.camera.unproject_position(p);var b:Vector2=v.camera.unproject_position(head)
 return v.get_viewport().get_visible_rect().has_point((a+b)*.5) and a.distance_to(b)>=(R359_HOLD_PROJECTED if hold else R359_MIN_PROJECTED)

func _r359_actor(v,id:int,hold:bool,default_four:bool=false)->Dictionary:
 if not _r359_authenticated(default_four) or not _r359_visible_candidate(v,id,hold,default_four):return {}
 return _current(v,id)

func _r359_share(worker_provider:Dictionary,our:Dictionary,pins:Array)->bool:
 # Existing worker provider accepts exact uploaded original role images.
 # Reuse actual texture identity, never copy/upscale. Only share absent
 # maps; if either incumbent hash differs, fail closed without editing it.
 for pin:Dictionary in pins:
  var k:String=pin.key
  var a:Texture2D=worker_provider.get(k);var b:Texture2D=our.get(k)
  for t:Texture2D in [a,b]:
   if t!=null and (t.get_width()!=2048 or t.get_height()!=2048 or not t.resource_name.contains(pin.sha)):return false
  if a!=null and b!=null:
   if a==b:r359_shared_maps[pin.sha]=true
   continue
  if a!=null:
   our[k]=a;r359_shared_maps[pin.sha]=true
  elif b!=null:
   worker_provider[k]=b;r359_shared_maps[pin.sha]=true
 return true

func _r359_hold(why:String)->void:
 # No partially HD body or repeated identical auth failure. Original
 # native spear render remains (or is restored if ever mounted).
 for row:Dictionary in bound.values():_restore(row)
 bound.clear();error=why;r359_reason="held"

func tick_six(v)->void:
 _tick_original_exact(v,false)

func tick_duel(v,house_job:bool)->void:
 _tick_original_exact(v,false,house_job)

func _tick_original_exact(v,default_four:bool,duel_house_job:bool=false)->void:
 var default_duel:bool=not default_four and _default_native_duel(v)
 var default_r102:bool=not default_four and _default_native_r102(v)
 var role_art:bool=default_four or default_r102 or default_duel
 if not (_default_native_four(v) if default_four else (_r359_scope(v) or default_r102 or default_duel)):
  if model_id!=0:reset()
  return
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 if default_four or default_r102 or default_duel:
  # Historical helper member name, per-instance native-only admission.
  # This instance is separate from the inherited R51 and explicit R218.
  for stage in [r133_leather,r140_chainmail,r145_woven,r170_helmet,r199_garment]:stage.default_four_admitted=true
 if v.orientation_suspended:
  for row:Dictionary in bound.values():_restore(row)
  bound.clear();r359_reason="orientation_held";return
 # Restore current ownership/visibility/geometry immediately, including
 # modal frames. Old native object remains authoritative throughout.
 for id:int in bound.keys():
  var row:Dictionary=bound[id]
  var actual:=_r359_actor(v,id,true,role_art)
  if actual.is_empty() or actual.actor!=row.actor or actual.old!=row.old or actual.sk!=row.sk or not is_instance_valid(row.new_body) or row.new_body.mesh!=detail:
   _restore(row);bound.erase(id)
 if not error.is_empty():return
 if v.sim.ticks<3 or v.sim.ticks<r359_next_tick:return
 if v.match_paused or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.touch.positions.is_empty() or not v.pending.is_empty():
  r359_reason="input_or_modal_held";return
 var frame:int=Engine.get_process_frames()
 if r359_last_frame==frame:return
 # Do not collocate this heavy source stage with the existing actual
 # worker stage in the same frame.
 if default_four:
  if v.r82_environment.forest_work_frame==frame or v.r82_native_architecture.last_upload_frame==frame or v.r83_worker_detail.last_load_frame==frame:return
 elif default_duel:
  # This distinct Duel instance runs after the real deferred ore stage.
  if duel_house_job or v.duel_detailed_keep.full_aux_frame==frame or v.r316_duel_worker.r316_last_frame==frame or v.duel_product_materials.duel_ore.last_frame==frame:return
 elif v.r316_worker.r316_last_frame==frame:return
 if default_r102 and (v.r293_woodland.forest_work_frame==frame or v.r142_keep.r296_frame==frame):return
 if default_r102 and v.r350_six_ore!=null and v.r350_six_ore.last_frame==frame:return
 var candidates:Array=[];var visible_count:int=0
 var picked:Array=v.picked_units()
 for id:int in v.sim.players[v.seat].troop_ids:
  if not _r359_visible_candidate(v,id,bound.has(id),role_art):continue
  visible_count+=1
  var priority:float=-100000. if id in picked else (-10000. if bound.has(id) else 0.)
  if _r359_authenticated(role_art):
   var row:=_r359_actor(v,id,bound.has(id),role_art)
   if not row.is_empty():row["id"]=id;row["rank"]=float(row.rank)+priority;candidates.append(row)
  else:
   candidates.append({"id":id,"rank":v.camera.unproject_position(v.units[id].global_position+Vector3.UP*.6).distance_to(v.get_viewport().get_visible_rect().get_center())+priority})
 if visible_count>0 and _r359_authenticated(role_art) and candidates.is_empty():
  _r359_hold("six actual close spear exact source skin/board/animation eligibility held");return
 candidates.sort_custom(func(a,b):return int(a.id)<int(b.id) if is_equal_approx(a.rank,b.rank) else a.rank<b.rank)
 var chosen:Array=candidates.slice(0,R359_SIX_CAP)
 var ids:Array=chosen.map(func(x):return x.id)
 for id:int in bound.keys():
  if id not in ids:_restore(bound[id]);bound.erase(id)
 if chosen.is_empty():
  r359_reason="awaiting_exact_current_close_spear";r359_next_tick=v.sim.ticks+13;return
 r359_last_frame=frame
 if default_four:r195_last_action_frame=frame
 if not _r359_authenticated(role_art):
  r359_reason="exact_original_packed_donor_and_native_rig"
  if not _r359_auth_step(role_art):_r359_hold("six exact original donor/native rig source auth held")
  return
 if detail==null:
  r359_reason="exact_authored_body_source"
  if not _load():_r359_hold(error if not error.is_empty() else "six original authored body held")
  return
 # Staged source; one inherited exact source decode/build per process frame.
 # Worker materials and warrior material identity can be shared because
 # both original role loaders bind the same bytes and check the same hash.
 if not r133_leather.finalized:
  r359_reason="exact_original_2k_leather"
  var provider:Dictionary=v.r83_worker_detail.r224_worker_leather.textures if default_four else (v.r316_duel_worker.r224_worker_leather.textures if default_duel else v.r316_worker.r224_worker_leather.textures)
  if not _r359_share(provider,r133_leather.textures,R133Leather.PINS):_r359_hold("six leather shared source identity held");return
  detail=r133_leather.step(detail,raw_material,held_material)
  if not _r359_share(provider,r133_leather.textures,R133Leather.PINS) or not r133_leather.failure.is_empty():_r359_hold("six exact leather source held: "+r133_leather.failure)
  return
 if not r140_chainmail.finalized:
  r359_reason="exact_original_2k_chainmail"
  detail=r140_chainmail.step(detail,r133_leather)
  if not r140_chainmail.failure.is_empty():_r359_hold("six exact chainmail source held: "+r140_chainmail.failure)
  return
 if not r145_woven.finalized:
  r359_reason="exact_original_2k_woven"
  var provider:Dictionary=v.r83_worker_detail.r193_worker_wool.textures if default_four else (v.r316_duel_worker.r193_worker_wool.textures if default_duel else v.r316_worker.r193_worker_wool.textures)
  if not _r359_share(provider,r145_woven.textures,R145Woven.PINS):_r359_hold("six woven shared source identity held");return
  detail=r145_woven.step(detail,r133_leather,r140_chainmail)
  if not _r359_share(provider,r145_woven.textures,R145Woven.PINS) or not r145_woven.failure.is_empty():_r359_hold("six exact woven source held: "+r145_woven.failure)
  return
 if not r170_helmet.finalized:
  r359_reason="exact_original_2k_helmet"
  detail=r170_helmet.step(detail,r145_woven,r133_leather,r140_chainmail)
  if not r170_helmet.failure.is_empty():_r359_hold("six exact helmet source held: "+r170_helmet.failure)
  return
 if not r199_garment.finalized:
  r359_reason="exact_original_2k_stitched_garment"
  detail=r199_garment.step(detail,r170_helmet,r145_woven,r133_leather,r140_chainmail)
  if not r199_garment.failure.is_empty():_r359_hold("six exact stitched garment source held: "+r199_garment.failure)
  return
 if detail!=r199_garment.actual_mesh or detail.get_surface_count()!=7:
  _r359_hold("six final seven-slot authentic role mesh held");return
 for actor:Dictionary in chosen:
  if bound.has(actor.id):continue
  r359_reason="mount_current_native_spear"
  if not _install(actor):
   _r359_hold(error if not error.is_empty() else "six exact live spear mount held")
  elif r359_first_bound_tick<0:r359_first_bound_tick=v.sim.ticks
  return
 r359_reason="current_native_spear_art_ready";r359_next_tick=v.sim.ticks+13

func six_receipt(v)->Dictionary:
 var is_r102:bool=_default_native_r102(v)
 var ready:bool=(_r359_scope(v) or is_r102) and _r359_authenticated(is_r102) and model_id==v.sim.get_instance_id()
 var base:Dictionary=receipt(v) if ready else {}
 var rows:Array=base.get("current_rows",[])
 var roles:Array=[base.get("native_leather_semantic_source",{}),base.get("native_chainmail_semantic_source",{}),base.get("native_woven_semantic_source",{}),base.get("native_helmet_semantic_source",{}),base.get("native_stitched_garment_semantic_source",{})]
 var complete:bool=not rows.is_empty()
 for role:Dictionary in roles:
  if not role.get("actual_current_bound",false):complete=false
 return {"schema":"vc-r359-six-native-authored-spear/1","current_source_scope":ready,"actual_default_native_r102":ready and is_r102,"actual_original_source_auth_files":r359_verified.size(),"actual_current_rows":rows if complete else [],"role_receipts":roles if ready else [],"original2k_role_triangles_per_current_actor":4042 if complete else 0,"original_author_body_triangles_per_current_actor":5333 if complete else 0,"retained_512_role_triangles_per_current_actor":1291 if complete else 0,"actual_shared_original_texture_objects":r359_shared_maps.size(),"actual_first_successful_native_bind_tick":r359_first_bound_tick,"max_bound":R359_SIX_CAP,"actual_source_role_complete":complete,"stage":r359_reason,"error":error,"full_body_hd_claim":false,"actual_raster_verified":false,"actual_phone_verified":false}

func duel_receipt(v)->Dictionary:
 var ready:bool=_default_native_duel(v) and model_id==v.sim.get_instance_id() and _r359_authenticated(true)
 var base:Dictionary=receipt(v) if ready else {}
 var rows:Array=base.get("current_rows",[])
 var roles:Array=[base.get("native_leather_semantic_source",{}),base.get("native_chainmail_semantic_source",{}),base.get("native_woven_semantic_source",{}),base.get("native_helmet_semantic_source",{}),base.get("native_stitched_garment_semantic_source",{})]
 var complete:bool=not rows.is_empty()
 for role:Dictionary in roles:
  if not role.get("actual_current_bound",false):complete=false
 return {"schema":"vc-native-duel-authored-spear/1","actual_default_native_duel":ready,"actual_original_source_auth_files":r359_verified.size(),"actual_current_rows":rows if complete else [],"role_receipts":roles if ready else [],"original2k_role_triangles_per_current_actor":4042 if complete else 0,"original_author_body_triangles_per_current_actor":5333 if complete else 0,"retained_512_role_triangles_per_current_actor":1291 if complete else 0,"actual_shared_original_texture_objects":r359_shared_maps.size(),"actual_first_successful_native_bind_tick":r359_first_bound_tick,"actual_source_role_complete":complete,"max_bound":R359_SIX_CAP,"stage":r359_reason,"error":error,"full_body_hd_claim":false,"actual_raster_verified":false,"actual_phone_verified":false}

func receipt(v)->Dictionary:
 var rows:Array=[]
 var current_six_receipt_mesh:ArrayMesh=r199_garment.prior_for_receipt(detail)
 var prior_receipt_mesh:ArrayMesh=r170_helmet.prior_for_receipt(current_six_receipt_mesh)
 var helmet_active:bool=current_six_receipt_mesh!=null and current_six_receipt_mesh==r170_helmet.actual_mesh and prior_receipt_mesh!=current_six_receipt_mesh
 var native_four:bool=_default_native_four(v) and _r359_authenticated(true)
 var native_r102:bool=_default_native_r102(v) and _r359_authenticated(true)
 var native_duel:bool=_default_native_duel(v) and _r359_authenticated(true)
 if ((Scope.active_view(v) and enabled()) or (_r359_scope(v) and _r359_authenticated()) or native_four or native_r102 or native_duel) and model_id==v.sim.get_instance_id():
  for id:int in bound:
   var r:Dictionary=bound[id];var n:=_r359_actor(v,id,true,native_four or native_r102 or native_duel) if native_four or native_r102 or native_duel or _r359_scope(v) else _current(v,id)
   if n.is_empty() or n.actor!=r.actor or n.old!=r.old or n.anim!=r.anim or n.sk!=r.sk or n.selection!=r.selection or n.shield!=r.shield:continue
   if not r.new_body.is_visible_in_tree() or not r.preserved.is_visible_in_tree() or r.old.visible or r.old.mesh!=r.old_mesh or r.new_body.mesh!=detail or r.new_body.skin!=r.old.skin or r.preserved.skin!=r.old.skin:continue
   rows.append({"id":id,"actual_author_body_triangles":TEXTURED+CONSTANT_UV,"actual_source_uv_normal_triangles":TEXTURED,"actual_constant_uv_no_normal_triangles":544 if helmet_active else CONSTANT_UV,"original_constant_uv_source_triangles":CONSTANT_UV,"actual_new_geometric_helmet_uv2_triangles":1840 if helmet_active else 0,"actual_native_hand_and_prop_triangles":736,"actual_same_native_skin_animation_selection_shield":true,"actual_old_mesh_preserved_hidden":true,"actual_clip":str(r.anim.current_animation),"actual_clip_phase":r.anim.current_animation_position,"original_512_pbr_atlas":true,"full_hd_body_texture_claim":false})
 return {"schema":"vc-r130-private-authored-body-retarget/1","private_enabled":enabled(),"actual_default_native_four_admission":native_four,"actual_default_auth_files":r359_verified.size() if native_four else 0,"actual_default_stage":r359_reason if _default_native_four(v) else "unmounted","actual_default_shared_original_texture_objects":r359_shared_maps.size() if native_four else 0,"current_rows":rows,"error":error,"actual_runtime_visual_qualified":false,"actual_raster_verified":false,"native_leather_semantic_source":r133_leather.receipt(prior_receipt_mesh,rows.size()),"native_chainmail_semantic_source":r140_chainmail.receipt(prior_receipt_mesh,rows.size()),"native_woven_semantic_source":r145_woven.receipt(prior_receipt_mesh,rows.size()),"native_helmet_semantic_source":r170_helmet.receipt(current_six_receipt_mesh,rows.size()),"native_stitched_garment_semantic_source":r199_garment.receipt(detail,rows.size()),"r195_native_stage_cadence":_r195_receipt(v)}
