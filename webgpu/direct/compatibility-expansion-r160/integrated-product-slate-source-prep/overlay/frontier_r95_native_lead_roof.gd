extends RefCounted
## R154: same native Tevy 94-triangle central pitched roof, genuine matched
## CC0 slate photo/PBR, slope-aligned UV only on the render donor. Old native
## query body, unchanged donor positions/normals, bounds and visibility retained.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Architecture=preload("res://frontier_r82_native_architecture.gd")
const PROFILE="vc-r154-native-pitched-slate-roof-private/1"
const REPEAT_PER_NATIVE_METRE=.55
const PINS={
 "diff":{"sha":"5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4","size":2048},
 "normal":{"sha":"aa776f439d73918958eb7e33700fb8423232d56272edfe14508b97ceb3a23b5b","size":1024},
 "arm":{"sha":"057f0be2136690ea9cc141829a56f144021f004337662bd877a636e1434d0568","size":1024}}
var textures:Dictionary={}
var model_id:int=0
var last_frame:int=-1
var failure:=""
var node:MeshInstance3D
var original:StandardMaterial3D
var original_override:Material
var replacement:StandardMaterial3D
var mesh:Mesh
var original_mesh:Mesh
var pose:Transform3D
var uv_repeat:float=0.
var committed_geometry_equal:=false
var actual_slope_area_fraction:=0.
var actual_uv_vertices:=0

func reset():
 if is_instance_valid(node) and node.mesh==mesh and node.get_active_material(0)==replacement:
  node.mesh=original_mesh
  node.set_surface_override_material(0,original_override)
 node=null;original=null;original_override=null;replacement=null;mesh=null;original_mesh=null
 textures.clear();model_id=0;last_frame=-1;failure="";uv_repeat=0.;committed_geometry_equal=false;actual_slope_area_fraction=0.;actual_uv_vertices=0

func _eligible(v)->MeshInstance3D:
 if not Scope.active_view(v) or v.staff_overview:return null
 if not v.r78_detailed_keep.current_expected_detail(v,"111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42",15600):return null
 var donor:Node3D=v.r78_detailed_keep.donor
 if not is_instance_valid(donor):return null
 var target:=donor.find_child("body_lead",true,false) as MeshInstance3D
 if target==null or not target.is_visible_in_tree() or target.mesh==null or target.mesh.get_surface_count()!=1:return null
 if not target.mesh is ArrayMesh or (target.mesh as ArrayMesh).surface_get_array_index_len(0)!=94*3:return null
 if v.camera.is_position_behind(target.global_position) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(target.global_position)):return null
 return target

func _old_exact(n:MeshInstance3D)->bool:
 var m:=n.get_active_material(0) as StandardMaterial3D
 if m==null or m!=n.mesh.surface_get_material(0) or m.resource_name!="lead_l1" or m.uv1_triplanar or not m.uv1_scale.is_equal_approx(Vector3.ONE):return false
 if m.albedo_texture==null or m.normal_texture==null or m.roughness_texture==null or m.metallic_texture==null or not m.normal_enabled:return false
 if m.roughness_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_GREEN or m.metallic_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_BLUE:return false
 for t:Texture2D in [m.albedo_texture,m.normal_texture,m.roughness_texture,m.metallic_texture]:
  if t.get_width()!=128 or t.get_height()!=128:return false
 return true

func _share_qualified(v)->bool:
 # Existing architecture cache owns exact source bytes/texture instances.
 # One upload maximum per actual shared native upload frame, never decode
 # a second roof copy or introduce a new source file.
 var owner=v.r82_native_architecture
 for role:String in ["diff","normal","arm"]:
  var k:String="roof_"+role
  var expected:Dictionary=PINS[role]
  if Architecture.PINS[k].sha!=expected.sha or Architecture.PINS[k].size!=expected.size:return false
  var tex:Texture2D=owner.textures.get(k)
  if tex==null:
   if not owner._load_one("roof"):return false
   return true
  if tex.get_width()!=expected.size or tex.get_height()!=expected.size or not tex.resource_name.contains(expected.sha):return false
  textures[role]=tex
 return true

func _remap(n:MeshInstance3D,mat:StandardMaterial3D)->ArrayMesh:
 var a:Array=n.mesh.surface_get_arrays(0)
 var positions:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
 var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
 var colors:PackedColorArray=a[Mesh.ARRAY_COLOR]
 var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 if positions.size()!=94 or normals.size()!=positions.size() or colors.size()!=positions.size() or ids.size()!=282:return null
 var sc:Vector3=n.global_transform.basis.get_scale()
 if not is_equal_approx(sc.x,sc.y) or not is_equal_approx(sc.x,sc.z) or sc.x<=0.:return null
 var new_v:=PackedVector3Array();var new_n:=PackedVector3Array()
 var new_c:=PackedColorArray();var new_uv:=PackedVector2Array()
 var new_t:=PackedFloat32Array();var new_i:=PackedInt32Array()
 var slope_area:=0.
 var total_area:=0.
 for k:int in range(0,ids.size(),3):
  var i0:int=ids[k];var i1:int=ids[k+1];var i2:int=ids[k+2]
  var e1:Vector3=positions[i1]-positions[i0];var e2:Vector3=positions[i2]-positions[i0]
  var cross:Vector3=e1.cross(e2)
  var area:float=cross.length()*.5
  var avg:Vector3=normals[i0]+normals[i1]+normals[i2]
  # The exact supplied GLB has eight zero-area triangles and a small
  # downward ridge detail. Preserve every original index occurrence, even
  # degenerates, instead of dropping geometry to manufacture a pass.
  var face:Vector3=cross.normalized() if area>.00000001 else (avg.normalized() if avg.length_squared()>.000001 else Vector3.UP)
  if face.dot(avg)<0.:face=-face
  var pitch:float=rad_to_deg(acos(clampf(absf(face.y),0.,1.)))
  total_area+=area
  if pitch>=20. and pitch<40.:slope_area+=area
  # Four actual roof planes use cardinal eave axes. Same planar UV
  # frame across each pitched side; V runs downhill. Source slopes
  # vary 20–40°, so use a common 30° metric rather than per-triangle
  # UV rotations (which would create visible slate discontinuities).
  var down:=Vector3.FORWARD
  var across:=Vector3.RIGHT
  var v_metric:=1.
  if pitch>=10.:
   down=Vector3(signf(face.x),0.,0.) if absf(face.x)>=absf(face.z) else Vector3(0.,0.,signf(face.z))
   across=down.cross(Vector3.UP).normalized()
   if pitch<50.:v_metric=1./cos(deg_to_rad(30.))
  for j:int in range(3):
   var i:int=ids[k+j]
   var at:Vector3=positions[i]*sc.x
   var nrm:Vector3=normals[i]
   if nrm.length_squared()<.000001:return null
   var normal_unit:=nrm.normalized()
   var tangent:Vector3=across-normal_unit*normal_unit.dot(across)
   if tangent.length_squared()<.000001:tangent=down-normal_unit*normal_unit.dot(down)
   if tangent.length_squared()<.000001:return null
   tangent=tangent.normalized()
   var hand:float=1. if normal_unit.cross(tangent).dot(down)>=0. else -1.
   new_i.append(new_v.size());new_v.append(positions[i]);new_n.append(nrm);new_c.append(colors[i])
   new_uv.append(Vector2(at.dot(across),at.dot(down)*v_metric)*REPEAT_PER_NATIVE_METRE)
   new_t.append(tangent.x);new_t.append(tangent.y);new_t.append(tangent.z);new_t.append(hand)
 if total_area<=0. or slope_area/total_area<.90:return null
 var arrays:Array=[];arrays.resize(Mesh.ARRAY_MAX)
 arrays[Mesh.ARRAY_VERTEX]=new_v;arrays[Mesh.ARRAY_NORMAL]=new_n;arrays[Mesh.ARRAY_COLOR]=new_c
 arrays[Mesh.ARRAY_TEX_UV]=new_uv;arrays[Mesh.ARRAY_TANGENT]=new_t;arrays[Mesh.ARRAY_INDEX]=new_i
 var next:=ArrayMesh.new();next.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
 if next.get_surface_count()!=1:return null
 next.surface_set_material(0,mat)
 var b:Array=next.surface_get_arrays(0)
 var pp:PackedVector3Array=b[Mesh.ARRAY_VERTEX]
 var nn:PackedVector3Array=b[Mesh.ARRAY_NORMAL]
 var cc:PackedColorArray=b[Mesh.ARRAY_COLOR]
 var ii:PackedInt32Array=b[Mesh.ARRAY_INDEX]
 var tt:PackedFloat32Array=b[Mesh.ARRAY_TANGENT]
 if ii.size()!=ids.size() or tt.size()!=pp.size()*4 or not next.get_aabb().position.is_equal_approx(n.mesh.get_aabb().position) or not next.get_aabb().size.is_equal_approx(n.mesh.get_aabb().size):return null
 # Exact same indexed triangle position/normal/color ordering. UV/tangent
 # continuity can split seam vertices; no new triangles or draw surface.
 for k:int in range(ids.size()):
  if not pp[ii[k]].is_equal_approx(positions[ids[k]]) or not nn[ii[k]].is_equal_approx(normals[ids[k]]) or not cc[ii[k]].is_equal_approx(colors[ids[k]]):return null
 committed_geometry_equal=true;actual_slope_area_fraction=slope_area/total_area;actual_uv_vertices=pp.size()
 return next

func _bind(v,n:MeshInstance3D)->bool:
 if not _old_exact(n):return false
 var repeat:float=v.r82_native_architecture._r93_uv_repeats(n,0)
 if repeat<3.8 or repeat>4.6:return false
 var src:=n.get_active_material(0) as StandardMaterial3D
 var m:=src.duplicate() as StandardMaterial3D
 if m==null:return false
 m.albedo_texture=textures.diff;m.normal_texture=textures.normal;m.normal_enabled=true;m.normal_scale=.55
 m.roughness_texture=textures.arm;m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN;m.roughness=1.
 m.ao_texture=textures.arm;m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED;m.ao_enabled=true;m.ao_light_affect=.25
 m.metallic=0.;m.metallic_texture=null;m.metallic_specular=.28
 m.albedo_color=Color(.72,.76,.80)
 m.uv1_scale=Vector3.ONE
 m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
 var old_override:=n.get_surface_override_material(0)
 var old_mesh:=n.mesh
 var old_pose:=n.global_transform
 var remap:=_remap(n,m)
 if remap==null:return false
 n.mesh=remap;n.set_surface_override_material(0,m)
 if n.get_active_material(0)!=m or n.mesh!=remap or n.global_transform!=old_pose or not committed_geometry_equal:
  n.mesh=old_mesh;n.set_surface_override_material(0,old_override);return false
 node=n;original=src;original_override=old_override;replacement=m;mesh=remap;original_mesh=old_mesh;pose=old_pose;uv_repeat=repeat
 return true

func tick(v):
 if not Scope.active_view(v) or v.staff_overview or v.sim.ticks<40:return
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 if not failure.is_empty() or replacement!=null:return
 var prior:Dictionary=v.r82_native_architecture.receipt(v)
 if prior.get("current_onscreen_castle_roles",[]).size()!=3:return
 var n:=_eligible(v)
 if n==null:return
 if not _old_exact(n):failure="existing exact lead material mismatch";return
 var frame:int=Engine.get_process_frames()
 if frame==last_frame:return
 last_frame=frame
 if not _share_qualified(v):failure="exact shared CC0 slate source unavailable";return
 if textures.size()!=3:return
 if not _bind(v,n):failure="actual original roof geometry/UV closure held"

func receipt(v)->Dictionary:
 var n:=_eligible(v)
 var ready:bool=n!=null and n==node and is_instance_valid(node) and model_id==v.sim.get_instance_id() and replacement!=null and node.mesh==mesh and node.global_transform==pose and node.get_active_material(0)==replacement and committed_geometry_equal
 if ready:
  var owner=v.r82_native_architecture
  ready=replacement.albedo_texture==owner.textures.get("roof_diff") and replacement.normal_texture==owner.textures.get("roof_normal") and replacement.ao_texture==owner.textures.get("roof_arm") and replacement.roughness_texture==replacement.ao_texture and is_zero_approx(replacement.metallic) and replacement.uv1_scale.is_equal_approx(Vector3.ONE)
 return {"schema":PROFILE,"actual_bound":ready,"actual_role":"lead_l1" if ready else "","actual_surface_finish":"cc0_roof_slates_02" if ready else "","triangles":94 if ready else 0,"old_map_dimensions":[128,128,128] if ready else [],"actual_diffuse_normal_arm_dims":[2048,1024,1024] if ready else [],"source_photo_sha256":PINS.diff.sha if ready else "","same_original_metal_roughness":false,"actual_exact_surface_positions_normals_colors_retained":ready,"actual_original_query_retained":ready and v.r78_detailed_keep.current_visible_detail(v),"actual_original_mesh_retained_for_restore":ready and original_mesh!=null,"actual_slope_fraction_20_40_deg":actual_slope_area_fraction if ready else null,"actual_uv_vertex_count":actual_uv_vertices if ready else null,"actual_uv_repeats_before":uv_repeat if ready else null,"actual_uv_repeats_after":REPEAT_PER_NATIVE_METRE if ready else null,"photo_license":"CC0-1.0","aux_license":"CC0-1.0","error":failure,"actual_raster":false,"phone_verified":false}
