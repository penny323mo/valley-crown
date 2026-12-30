extends RefCounted
## Future hidden R240 qualification only. Exact source author chainmail
## atlas role from same 672 source triangles as actual R140 native donor.
## Never attaches/hides/changes actor, grip, lance, selection or visibility.
const ShaderSource=preload("res://frontier_r140_armored_chainmail_detail.gdshader")
const SOURCE="res://art/native-r256-rider/warden-rider-chainmail-role-source.glb"
const SOURCE_SHA="42b5f4a79b86414638615d2dddf721c8f1480a5cd690e2187632d6f34be11ebc"
const SHADER_SHA="91fa6f4973b2edfc84c21198dfb1c5059b85c6741171678a34e80d2f8a6e18ab"
const ROLE="R256 exact original chainmail role 672"
const ORIGINAL="Mobile single PBR atlas"
const PHYSICAL_UV_SCALE=1.661476
const SOURCE_COUNT=5993
const ROLE_COUNT=672
# Exact 2K donor references are shared from already qualified current R140
# object if present. Never silently decode a second independent set.
const PINS={"color":"f655ebd708a5d06959dac95a3ff060b2b234fb881123aad111fbc939ae095b7d","normal":"193cfb9877797d92b31fe4bac045268a74f869218a399f3fec26dd8263e713ce","rmo":"78124decb42d09f50fb84649f5b7a6423e1e0a6ccd67018775811d02a3c8e5bb"}
func _same_atlas(a:StandardMaterial3D,b:StandardMaterial3D)->bool:
 if a==null or b==null:return false
 if a.albedo_texture!=b.albedo_texture or a.normal_texture!=b.normal_texture or a.roughness_texture!=b.roughness_texture or a.metallic_texture!=b.metallic_texture:return false
 if not a.normal_enabled or not b.normal_enabled:return false
 for t:Texture2D in [a.albedo_texture,a.normal_texture,a.roughness_texture]:
  if t==null or t.get_width()!=512 or t.get_height()!=512:return false
 return true

func apply_to_hidden_candidate(hidden_root:Node3D,mi:MeshInstance3D,shared_r140)->Dictionary:
 var out={"schema":"vc-r256-hidden-rider-chainmail/1","actual_role_bound":false,"actual_rider_visible":false,"reason":"held","actual_gameplay_mutation":false,"actual_full_body_hd":false}
 if not "--r256-hidden-rider-chainmail-pilot" in OS.get_cmdline_user_args():return out
 if hidden_root==null or mi==null or hidden_root.visible or mi.is_visible_in_tree() or not hidden_root.is_ancestor_of(mi):return out
 if mi.skin==null or mi.skin.get_bind_count()!=17 or mi.mesh==null or mi.mesh.get_surface_count()!=2:return out
 if not FileAccess.file_exists(SOURCE) or FileAccess.get_sha256(SOURCE)!=SOURCE_SHA:return out
 if ShaderSource.code.sha256_text()!=SHADER_SHA:return out
 var slots:Dictionary={}
 for i:int in 2:
  var mat:=mi.mesh.surface_get_material(i) as StandardMaterial3D
  if mat==null or slots.has(mat.resource_name):return out
  slots[mat.resource_name]=i
 if not slots.has(ROLE) or not slots.has(ORIGINAL):return out
 var old_slot:int=slots[ORIGINAL];var role_slot:int=slots[ROLE]
 var old:=mi.mesh.surface_get_material(old_slot) as StandardMaterial3D
 var role:=mi.mesh.surface_get_material(role_slot) as StandardMaterial3D
 if not _same_atlas(old,role):return out
 var a:Array=mi.mesh.surface_get_arrays(old_slot)
 var b:Array=mi.mesh.surface_get_arrays(role_slot)
 if a[Mesh.ARRAY_INDEX].size()!=(SOURCE_COUNT-ROLE_COUNT)*3 or b[Mesh.ARRAY_INDEX].size()!=ROLE_COUNT*3:return out
 var uv:PackedVector2Array=b[Mesh.ARRAY_TEX_UV]
 var uv2:PackedVector2Array=b[Mesh.ARRAY_TEX_UV2]
 var normals:PackedVector3Array=b[Mesh.ARRAY_NORMAL]
 var tangent:PackedFloat32Array=b[Mesh.ARRAY_TANGENT]
 var ix:PackedInt32Array=b[Mesh.ARRAY_INDEX]
 if uv.size()!=uv2.size() or uv.size()!=normals.size() or tangent.size()!=uv.size()*4:return out
 var used:Dictionary={}
 for i:int in ix:used[i]=true
 for i:int in used:
  var q:Vector2=uv[i]*512.
  if q.x<385.9 or q.x>510.1 or q.y<129.9 or q.y>254.1:return out
  var j:Vector2=uv[i]*4.-Vector2(3.,1.)
  if uv2[i].distance_to(Vector2(-j.y,j.x)*PHYSICAL_UV_SCALE)>.001:return out
  var t:=Vector3(tangent[i*4],tangent[i*4+1],tangent[i*4+2])
  if not t.is_finite() or absf(t.length()-1.)>.015 or absf(t.dot(normals[i]))>.015 or absf(absf(tangent[i*4+3])-1.)>.015:return out
 for j:int in range(0,ix.size(),3):
  if absf((uv[ix[j+1]]-uv[ix[j]]).cross(uv[ix[j+2]]-uv[ix[j]]))<=1.e-10:return out
 # Exact current existing R140 provider pin/decoder source. Require actual
 # existing finalized material; cannot claim a fresh texture object from
 # path/name alone, and never create an eager duplicate.
 if shared_r140==null or not shared_r140.finalized or shared_r140.actual_material==null:return out
 for key:String in PINS:
  var tex:=shared_r140.textures.get(key) as Texture2D
  if tex==null or tex.get_width()!=2048 or tex.get_height()!=2048 or not String(tex.resource_name).contains(String(PINS[key])):return out
  if shared_r140.actual_material.get_shader_parameter("mail_"+key)!=tex:return out
 if shared_r140.actual_material.shader!=ShaderSource:return out
 if mi.get_surface_override_material(role_slot)!=null or mi.get_surface_override_material(old_slot)!=null:return out
 mi.set_surface_override_material(role_slot,shared_r140.actual_material)
 if mi.get_active_material(role_slot)!=shared_r140.actual_material or mi.get_active_material(old_slot)!=old:
  mi.set_surface_override_material(role_slot,null);return out
 out.merge({"actual_role_bound":true,"reason":"hidden_source_role_material_only","actual_role_triangles":ROLE_COUNT,"actual_remaining_original_512_triangles":SOURCE_COUNT-ROLE_COUNT,"actual_source_2k_shared_texture_objects":true,"actual_existing_original_UV0_and_imported_tangent_checked":true},true)
 return out
