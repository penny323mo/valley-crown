extends RefCounted
## Current own visible Tevy Keep v2 lead role, actual Cologne lead photo
## and genuine same-source LOD0 256 auxiliary maps, no inferred 2K PBR.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const FOLDER="res://art/native-r95-lead/"
const PINS={
 "diff":{"file":"cologne-lead-photo-diff-2048.png.bin","bytes":4574003,"sha":"76381656476ede2a9b31e58c8c260871e8e8ca9eb776176788c78d1715d5193d","size":2048},
 "normal":{"file":"tevy-castle-lead-lod0-normal-256.png.bin","bytes":42203,"sha":"caf7fb55f9716b2ac3d1653f20336bffd7fbc89f3e35fe14f0d0749ed0c1684f","size":256},
 "arm":{"file":"tevy-castle-lead-lod0-arm-256.png.bin","bytes":54495,"sha":"d091f953bd05d916fe52d19b6c50d52e2f85f67faba69afe8e5383140c02ed85","size":256}}
const CAMERA_UV_SCALE:=.24
var textures:Dictionary={}
var model_id:int=0
var last_frame:int=-1
var failure:=""
var node:MeshInstance3D
var original:StandardMaterial3D
var original_override:Material
var replacement:StandardMaterial3D
var mesh:Mesh
var pose:Transform3D
var uv_repeat:float=0.

func reset():
 if is_instance_valid(node) and node.mesh==mesh and node.get_active_material(0)==replacement:node.set_surface_override_material(0,original_override)
 node=null;original=null;original_override=null;replacement=null;mesh=null
 textures.clear();model_id=0;last_frame=-1;failure="";uv_repeat=0.

func _eligible(v)->MeshInstance3D:
 if not Scope.active_view(v) or v.staff_overview:return null
 if not v.r78_detailed_keep.current_expected_detail(v,"111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42",15600):return null
 var donor:Node3D=v.r78_detailed_keep.donor
 if not is_instance_valid(donor):return null
 var target:=donor.find_child("body_lead",true,false) as MeshInstance3D
 if target==null or not target.is_visible_in_tree() or target.mesh==null or target.mesh.get_surface_count()!=1:return null
 # Exact ArrayMesh index count is already available without copying
 # every vertex/normal/UV/index array on periodic readback.
 if target.mesh is ArrayMesh:
  if (target.mesh as ArrayMesh).surface_get_array_index_len(0)!=94*3:return null
 else:
  var a:Array=target.mesh.surface_get_arrays(0)
  if a[Mesh.ARRAY_INDEX]==null or a[Mesh.ARRAY_INDEX].size()!=94*3:return null
 if v.camera.is_position_behind(target.global_position) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(target.global_position)):return null
 return target

func _load(role:String)->bool:
 var p:Dictionary=PINS[role]
 var path:String=FOLDER+p.file
 var bytes:=FileAccess.get_file_as_bytes(path)
 if bytes.size()!=p.bytes or FileAccess.get_sha256(path)!=p.sha:return false
 var im:=Image.new()
 if im.load_png_from_buffer(bytes)!=OK or im.get_width()!=p.size or im.get_height()!=p.size or im.generate_mipmaps(role=="normal")!=OK:return false
 var tex:=ImageTexture.create_from_image(im)
 if tex==null or tex.get_width()!=p.size or tex.get_height()!=p.size:return false
 tex.resource_name="R95 genuine lead "+role+" "+str(p.sha)
 textures[role]=tex
 return true

func _old_exact(n:MeshInstance3D)->bool:
 var m:=n.get_active_material(0) as StandardMaterial3D
 if m==null or m!=n.mesh.surface_get_material(0) or m.resource_name!="lead_l1" or m.uv1_triplanar or not m.uv1_scale.is_equal_approx(Vector3.ONE):return false
 if m.albedo_texture==null or m.normal_texture==null or m.roughness_texture==null or m.metallic_texture==null or not m.normal_enabled:return false
 if m.roughness_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_GREEN or m.metallic_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_BLUE:return false
 for t:Texture2D in [m.albedo_texture,m.normal_texture,m.roughness_texture,m.metallic_texture]:
  if t.get_width()!=128 or t.get_height()!=128:return false
 return true

func _bind(v,n:MeshInstance3D)->bool:
 if not _old_exact(n):return false
 var repeat:float=v.r82_native_architecture._r93_uv_repeats(n,0)
 # Same exact native source GLB measured in R93 UV area audit. Photo
 # panel dimensions are artistic scale, not measured physical size.
 if repeat<3.8 or repeat>4.6:return false
 var src:=n.get_active_material(0) as StandardMaterial3D
 var m:=src.duplicate() as StandardMaterial3D
 if m==null:return false
 m.albedo_texture=textures.diff
 m.normal_texture=textures.normal
 m.roughness_texture=textures.arm
 m.metallic_texture=textures.arm
 if src.ao_enabled and src.ao_texture!=null:
  m.ao_texture=textures.arm
  m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
 # Original lead scalar/packed channels. Photo seams are color detail,
 # not invented mesh relief; auxiliary source isn't calibrated to photo.
 m.uv1_scale=Vector3(CAMERA_UV_SCALE,CAMERA_UV_SCALE,1.)
 m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
 var old_override:=n.get_surface_override_material(0)
 var old_mesh:=n.mesh
 var old_pose:=n.global_transform
 n.set_surface_override_material(0,m)
 if n.get_active_material(0)!=m or n.mesh!=old_mesh or n.global_transform!=old_pose or m.metallic!=src.metallic or m.roughness!=src.roughness:
  n.set_surface_override_material(0,old_override);return false
 node=n;original=src;original_override=old_override;replacement=m;mesh=old_mesh;pose=old_pose;uv_repeat=repeat
 return true

func tick(v):
 if not Scope.active_view(v) or v.staff_overview or v.sim.ticks<40:return
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 if not failure.is_empty() or replacement!=null:return
 # No extra early upload while existing broad architecture is loading.
 var prior:Dictionary=v.r82_native_architecture.receipt(v)
 if prior.get("current_onscreen_castle_roles",[]).size()!=3:return
 var n:=_eligible(v)
 if n==null:return
 if not _old_exact(n):failure="existing exact lead material mismatch";return
 var frame:int=Engine.get_process_frames()
 if frame==last_frame:return
 for role:String in ["normal","arm","diff"]:
  if textures.has(role):continue
  last_frame=frame
  if not _load(role):failure="exact lead map source/size failed "+role
  return
 last_frame=frame
 if not _bind(v,n):failure="actual original lead mesh/material/UV closure held"

func receipt(v)->Dictionary:
 var n:=_eligible(v)
 var ready:bool=n!=null and n==node and is_instance_valid(node) and model_id==v.sim.get_instance_id() and replacement!=null and node.mesh==mesh and node.global_transform==pose and node.get_active_material(0)==replacement
 if ready:
  ready=replacement.albedo_texture==textures.get("diff") and replacement.normal_texture==textures.get("normal") and replacement.roughness_texture==textures.get("arm") and replacement.metallic_texture==textures.get("arm") and replacement.metallic==original.metallic and replacement.roughness==original.roughness and replacement.uv1_scale.is_equal_approx(Vector3(CAMERA_UV_SCALE,CAMERA_UV_SCALE,1.))
 return {"schema":"vc-r95-native-authentic-lead-photo/1","actual_bound":ready,"actual_role":"lead_l1" if ready else "","triangles":94 if ready else 0,"old_map_dimensions":[128,128,128] if ready else [],"actual_diffuse_normal_arm_dims":[2048,256,256] if ready else [],"source_photo_sha256":PINS.diff.sha if ready else "","same_original_metal_roughness":ready,"actual_uv_repeats_before":uv_repeat if ready else null,"actual_uv_repeats_after":uv_repeat*CAMERA_UV_SCALE if ready else null,"photo_license":"CC-BY-SA-4.0","aux_license":"CC0-1.0","error":failure,"actual_raster":false,"phone_verified":false}
