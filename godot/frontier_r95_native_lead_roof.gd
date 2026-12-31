extends RefCounted
## R154: same native Tevy 94-triangle central pitched roof, genuine matched
## CC0 slate photo/PBR, projected UV in a shader on the identical imported
## ArrayMesh. Old native query, original geometry/normal/color/LOD/shadow bytes untouched.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Architecture=preload("res://frontier_r82_native_architecture.gd")
const PROFILE="vc-r194-native-pitched-slate-original-mesh-private/1"
const Slate=preload("res://frontier_r194_slate_pitched_roof.gdshader")
const EXPECTED_FORMAT=0x82000101f
const REPEAT_PER_NATIVE_METRE=.55
const PINS={
 "diff":{"sha":"5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4","size":2048},
 "normal":{"sha":"aa776f439d73918958eb7e33700fb8423232d56272edfe14508b97ceb3a23b5b","size":1024},
 "arm":{"sha":"057f0be2136690ea9cc141829a56f144021f004337662bd877a636e1434d0568","size":1024}}
# The same original photo maps are already licensed/tracked by R82 paid
# architecture. Keep historical 1K fallback and share exact 2K objects.
const ORIGINAL_AUX_KEYS={"normal":"barracks_original_roof_normal","arm":"barracks_original_roof_arm"}
var roof_aux:Dictionary={}
var roof_aux_bound:=false
var roof_aux_uploads:=0
var roof_aux_error:=""
var textures:Dictionary={}
var model_id:int=0
var last_frame:int=-1
var failure:=""
var node:MeshInstance3D
var original:StandardMaterial3D
var original_override:Material
var replacement:ShaderMaterial
var mesh:Mesh
var pose:Transform3D
var uv_repeat:float=0.
var committed_geometry_equal:=false
var actual_slope_area_fraction:=0.
var actual_uv_vertices:=0
var actual_original_format:int=0
var actual_original_shadow_mesh:Mesh
var actual_native_scale:float=0.

func reset():
 if is_instance_valid(node) and node.mesh==mesh and node.get_active_material(0)==replacement:
  node.set_surface_override_material(0,original_override)
 node=null;original=null;original_override=null;replacement=null;mesh=null;actual_original_shadow_mesh=null;actual_original_format=0;actual_native_scale=0.
 roof_aux.clear();roof_aux_bound=false;roof_aux_uploads=0;roof_aux_error=""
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

func _validate_original(n:MeshInstance3D)->bool:
 var m:=n.mesh as ArrayMesh
 if m==null or m.resource_name!="tevy-castle-keep-lod1-standard_body_lead" or m.surface_get_array_len(0)!=94 or m.surface_get_array_index_len(0)!=282 or int(m.surface_get_format(0))!=EXPECTED_FORMAT:
  failure="actual imported original roof format/name/count held";return false
 var a:Array=m.surface_get_arrays(0)
 var positions:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
 var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
 var colors:PackedColorArray=a[Mesh.ARRAY_COLOR]
 var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 if positions.size()!=94 or normals.size()!=94 or colors.size()!=94 or ids.size()!=282:
  failure="actual imported original roof arrays held";return false
 var box:AABB=m.get_aabb()
 if not box.position.is_equal_approx(Vector3(-1.,-.25907161831855774,-1.)) or not box.size.is_equal_approx(Vector3(2.,.5181432366371155,2.)):
  failure="actual imported source bounds held";return false
 var sc:Vector3=n.global_transform.basis.get_scale()
 if not is_equal_approx(sc.x,sc.y) or not is_equal_approx(sc.x,sc.z) or sc.x<=0.:
  failure="actual source roof uniform native fit held";return false
 var total:=0.
 var slopes:=0.
 for k:int in range(0,ids.size(),3):
  var i0:int=ids[k];var i1:int=ids[k+1];var i2:int=ids[k+2]
  if mini(i0,mini(i1,i2))<0 or maxi(i0,maxi(i1,i2))>=positions.size():failure="actual roof source index held";return false
  var cross:Vector3=(positions[i1]-positions[i0]).cross(positions[i2]-positions[i0])
  var area:float=cross.length()*.5
  total+=area
  if area>.00000001:
   var pitch:float=rad_to_deg(acos(clampf(absf(cross.normalized().y),0.,1.)))
   if pitch>=20. and pitch<40.:slopes+=area
 if total<=0. or slopes/total<.90:
  failure="actual imported original roof slope fraction held";return false
 # Actual imported named source compressed mesh remains as-is. No
 # ArrayMesh rebuild or secondary octahedral normal/color quantization.
 actual_original_format=int(m.surface_get_format(0))
 actual_original_shadow_mesh=m.shadow_mesh
 actual_native_scale=sc.x
 actual_slope_area_fraction=slopes/total
 actual_uv_vertices=positions.size()
 return true

func _bind(v,n:MeshInstance3D)->bool:
 if not _old_exact(n):failure="existing exact lead material mismatch";return false
 var repeat:float=v.r82_native_architecture._r93_uv_repeats(n,0)
 if repeat<3.8 or repeat>4.6:failure="actual original roof UV repeat held: "+str(repeat);return false
 if not _validate_original(n):return false
 var src:=n.get_active_material(0) as StandardMaterial3D
 var m:=ShaderMaterial.new();m.shader=Slate
 m.set_shader_parameter("slate_diff",textures.diff)
 m.set_shader_parameter("slate_normal",textures.normal)
 m.set_shader_parameter("slate_arm",textures.arm)
 m.set_shader_parameter("source_native_scale",actual_native_scale)
 m.set_shader_parameter("repeats_per_native_metre",REPEAT_PER_NATIVE_METRE)
 m.set_shader_parameter("retain_vertex_color",src.vertex_color_use_as_albedo)
 var old_override:=n.get_surface_override_material(0)
 var old_mesh:=n.mesh
 var old_pose:=n.global_transform
 n.set_surface_override_material(0,m)
 if n.get_active_material(0)!=m or n.mesh!=old_mesh or n.global_transform!=old_pose or (n.mesh as ArrayMesh).shadow_mesh!=actual_original_shadow_mesh:
  n.set_surface_override_material(0,old_override);failure="actual source mesh/pose/shadow identity changed";return false
 node=n;original=src;original_override=old_override;replacement=m;mesh=old_mesh;pose=old_pose;uv_repeat=repeat
 committed_geometry_equal=true
 return true

func _promote_original_aux(v):
 if roof_aux_bound or not roof_aux_error.is_empty() or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.touch.positions.is_empty() or not v.pending.is_empty():return
 var current:=_eligible(v)
 if current==null or current!=node or not is_instance_valid(node) or node.mesh!=mesh or node.global_transform!=pose or node.get_active_material(0)!=replacement or replacement.shader!=Slate:return
 if replacement.get_shader_parameter("slate_diff")!=textures.diff or replacement.get_shader_parameter("slate_normal")!=textures.normal or replacement.get_shader_parameter("slate_arm")!=textures.arm:return
 var owner=v.r82_native_architecture
 var frame:int=Engine.get_process_frames()
 if frame==owner.last_upload_frame or frame==v.r82_environment.forest_work_frame:return
 for role:String in ORIGINAL_AUX_KEYS:
  var key:String=ORIGINAL_AUX_KEYS[role]
  if not Architecture.BARRACKS_AUX_PINS.has(key):roof_aux_error="exact original roof source missing";return
  var pin:Dictionary=Architecture.BARRACKS_AUX_PINS[key]
  var tex:Texture2D=owner.textures.get(key)
  if tex==null:
   owner.last_upload_frame=frame
   var raw:=FileAccess.get_file_as_bytes(pin.path)
   var image:=Image.new()
   if raw.size()!=pin.bytes or FileAccess.get_sha256(pin.path)!=pin.sha or image.load_jpg_from_buffer(raw)!=OK or image.get_size()!=Vector2i(2048,2048) or image.generate_mipmaps(role=="normal")!=OK:
    roof_aux_error="exact original roof auxiliary held: "+key;return
   raw.clear()
   tex=ImageTexture.create_from_image(image)
   if tex==null or tex.get_size()!=Vector2(2048,2048):roof_aux_error="original roof auxiliary upload held";return
   tex.resource_name="R95 exact original 2K central roof "+key+" "+str(pin.sha)
   owner.textures[key]=tex
   roof_aux_uploads+=1
   roof_aux[role]=tex
   return
  if not owner._barracks_aux_texture_exact(key,tex):
   roof_aux_error="shared original roof auxiliary mismatch "+key;return
  roof_aux[role]=tex
 if roof_aux.size()!=2:return
 # Both maps ready and current visible. Change only these shader uniforms;
 # retain the same shader object, geometry, UV projection and fallback.
 replacement.set_shader_parameter("slate_normal",roof_aux.normal)
 replacement.set_shader_parameter("slate_arm",roof_aux.arm)
 if replacement.get_shader_parameter("slate_normal")!=roof_aux.normal or replacement.get_shader_parameter("slate_arm")!=roof_aux.arm or node.get_active_material(0)!=replacement or node.mesh!=mesh or node.global_transform!=pose:
  replacement.set_shader_parameter("slate_normal",textures.normal)
  replacement.set_shader_parameter("slate_arm",textures.arm)
  roof_aux_error="actual original roof auxiliary assignment held";return
 roof_aux_bound=true

func tick(v):
 if not Scope.active_view(v) or v.staff_overview or v.sim.ticks<40:return
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 if not failure.is_empty():return
 if replacement!=null:
  _promote_original_aux(v)
  return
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
 if not _bind(v,n) and failure.is_empty():failure="actual original roof material commit held"

func receipt(v)->Dictionary:
 var n:=_eligible(v)
 var ready:bool=n!=null and n==node and is_instance_valid(node) and model_id==v.sim.get_instance_id() and replacement!=null and node.mesh==mesh and node.global_transform==pose and node.get_active_material(0)==replacement and committed_geometry_equal and (node.mesh as ArrayMesh).shadow_mesh==actual_original_shadow_mesh and int((node.mesh as ArrayMesh).surface_get_format(0))==actual_original_format
 if ready:
  var owner=v.r82_native_architecture
  ready=replacement.shader==Slate and replacement.get_shader_parameter("slate_diff")==owner.textures.get("roof_diff") and replacement.get_shader_parameter("slate_normal")==owner.textures.get(ORIGINAL_AUX_KEYS.normal if roof_aux_bound else "roof_normal") and replacement.get_shader_parameter("slate_arm")==owner.textures.get(ORIGINAL_AUX_KEYS.arm if roof_aux_bound else "roof_arm") and is_equal_approx(float(replacement.get_shader_parameter("repeats_per_native_metre")),REPEAT_PER_NATIVE_METRE) and is_equal_approx(float(replacement.get_shader_parameter("source_native_scale")),actual_native_scale)
 return {"schema":PROFILE,"actual_bound":ready,"actual_role":"lead_l1" if ready else "","actual_surface_finish":"cc0_roof_slates_02" if ready else "","triangles":94 if ready else 0,"old_map_dimensions":[128,128,128] if ready else [],"actual_diffuse_normal_arm_dims":([2048,2048,2048] if roof_aux_bound else [2048,1024,1024]) if ready else [],"actual_original_2k_aux_bound":ready and roof_aux_bound,"actual_original_2k_aux_pins":{"normal":Architecture.BARRACKS_AUX_PINS[ORIGINAL_AUX_KEYS.normal],"arm":Architecture.BARRACKS_AUX_PINS[ORIGINAL_AUX_KEYS.arm]} if ready and roof_aux_bound else {},"actual_roof_new_aux_uploads":roof_aux_uploads,"roof_aux_error":roof_aux_error,"source_photo_sha256":PINS.diff.sha if ready else "","same_original_metal_roughness":false,"actual_exact_surface_positions_normals_colors_retained":ready,"actual_same_original_imported_mesh":ready,"actual_same_original_shadow_mesh":ready,"actual_original_compressed_format":actual_original_format if ready else null,"actual_native_source_scale":actual_native_scale if ready else null,"actual_original_query_retained":ready and v.r78_detailed_keep.current_visible_detail(v),"actual_original_mesh_retained_for_restore":ready,"actual_slope_fraction_20_40_deg":actual_slope_area_fraction if ready else null,"actual_uv_vertex_count":actual_uv_vertices if ready else null,"actual_uv_repeats_before":uv_repeat if ready else null,"actual_uv_repeats_after":REPEAT_PER_NATIVE_METRE if ready else null,"actual_projected_uv_shader_bound":ready,"actual_render_mesh_rebuilt":false,"photo_license":"CC0-1.0","aux_license":"CC0-1.0","error":failure,"actual_raster":false,"phone_verified":false}
