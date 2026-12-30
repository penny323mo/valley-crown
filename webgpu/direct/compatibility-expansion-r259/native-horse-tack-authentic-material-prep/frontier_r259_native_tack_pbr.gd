extends RefCounted
## Separate optional already-authored horse tack source chart only.
## Caller must load exact derivative, then call before or on admitted current
## R219 visible horse, not original source degenerate UV. No world mutation.
const ShaderSource=preload("res://frontier_r259_native_tack_pbr.gdshader")
const SHADER_SHA="ab1518440d1b67ec80742db341cfc02c6024f7e94d251e75f42b7cdf46475245"
const SOURCE_SHA="42102fcb3f5cacfe42faf730c414373dee8cdd8188bb044bc0a6405649b495a4"
const ROLE_CLOTH="VC_Original_Woven_Oxblood_Cloth"
const ROLE_LEATHER="VC_Original_Warm_Tanned_Leather"
const PINS={"cloth":{"color":"03ffdd6452d75298d3df48a0e48254ca45c29b80879200a6fcc939eb0a9f1d8f","normal":"0b74a2ddefc1c19fdb8c24abced8d3607a263a282af99bbcff9d340c67586666","rough":"da5f6b02805c5193079bcdce8d5c58ba3809259c5a7fb9e76099d7d309b0b02f"},"leather":{"color":"b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8","normal":"3386277290af50b4d464dc9a9f195bbf8dd6f137b9ae0274552397d2f0135c98","rough":"8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2befe83"}}
func _slot_geometry(mesh:Mesh,slot:int,count:int)->bool:
 var a:Array=mesh.surface_get_arrays(slot)
 var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
 var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
 var tan:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
 var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 if ix.size()!=count*3 or normals.size()!=uv.size() or tan.size()!=uv.size()*4:return false
 for i:int in uv.size():
  var t:=Vector3(tan[i*4],tan[i*4+1],tan[i*4+2])
  if not uv[i].is_finite() or not t.is_finite() or absf(t.length()-1.)>.015 or absf(t.dot(normals[i]))>.02 or absf(absf(tan[i*4+3])-1.)>.015:return false
 for i:int in range(0,ix.size(),3):
  if absf((uv[ix[i+1]]-uv[ix[i]]).cross(uv[ix[i+2]]-uv[ix[i]]))<1.e-7:return false
 return true

func _make(source:StandardMaterial3D,provider,key:String)->ShaderMaterial:
 if source==null or provider==null or not provider.error.is_empty():return null
 var m:=ShaderMaterial.new();m.shader=ShaderSource
 for role:String in ["color","normal","rough"]:
  var t:=provider.textures.get(role) as Texture2D
  if t==null or t.get_width()!=2048 or t.get_height()!=2048 or not String(t.resource_name).contains(String(PINS[key][role])):return null
  m.set_shader_parameter("donor_"+role,t)
  if m.get_shader_parameter("donor_"+role)!=t:return null
 m.set_shader_parameter("source_tint",Vector3(source.albedo_color.r,source.albedo_color.g,source.albedo_color.b))
 m.set_shader_parameter("source_rough",source.roughness)
 m.set_shader_parameter("donor_linear_median",.90466136 if key=="cloth" else .03611304)
 m.set_shader_parameter("normal_depth",.38 if key=="cloth" else .48)
 return m

func bind_exact_current(row:Dictionary,worker_owner,verified_candidate_raw_sha:String)->Dictionary:
 var out={"schema":"vc-r259-native-authored-tack-material-source/1","actual_tack_bound":false,"actual_source_chart_candidate":false,"reason":"held","actual_native_gameplay_mutation":false}
 if not "--r259-native-horse-tack-pilot" in OS.get_cmdline_user_args() or verified_candidate_raw_sha!=SOURCE_SHA or ShaderSource.code.sha256_text()!=SHADER_SHA:return out
 if worker_owner==null or not row.has("mesh") or not row.has("role_slots") or not row.has("cloth"):return out
 var mi:MeshInstance3D=row.mesh
 if not is_instance_valid(mi) or mi.mesh==null or mi.skin==null or mi.skin.get_bind_count()!=56:return out
 if not row.role_slots.has(ROLE_CLOTH) or not row.role_slots.has(ROLE_LEATHER):return out
 var cs:int=row.role_slots[ROLE_CLOTH];var ls:int=row.role_slots[ROLE_LEATHER]
 if not _slot_geometry(mi.mesh,cs,240) or not _slot_geometry(mi.mesh,ls,868):return out
 out.actual_source_chart_candidate=true
 var old_cloth:=row.cloth as StandardMaterial3D
 var old_leather:=mi.mesh.surface_get_material(ls) as StandardMaterial3D
 if old_cloth==null or old_leather==null or mi.get_active_material(cs)!=old_cloth or mi.get_active_material(ls)!=old_leather:return out
 if old_cloth.albedo_color!=Color("#526e7c") and old_cloth.albedo_color!=Color("#925b49"):return out
 # Reuse exact resident already decoded 2K worker material texture objects;
 # if unavailable retain original source material and never auto allocate.
 var cloth:=_make(old_cloth,worker_owner.r193_worker_wool,"cloth")
 var leather:=_make(old_leather,worker_owner.r224_worker_leather,"leather")
 if cloth==null or leather==null:
  out.reason="exact_current_shared_source_materials_not_ready";return out
 mi.set_surface_override_material(cs,cloth);mi.set_surface_override_material(ls,leather)
 if mi.get_active_material(cs)!=cloth or mi.get_active_material(ls)!=leather:
  mi.set_surface_override_material(cs,old_cloth);mi.set_surface_override_material(ls,null);return out
 # Existing native R219 receipt checks row.cloth by identity. Save actual
 # previous native source and update only this known presentation reference.
 row["r259_prior_cloth"]=old_cloth
 row["r259_tack_leather"]=leather
 row["cloth"]=cloth
 out.merge({"actual_tack_bound":true,"reason":"exact_current_shared_source_materials","actual_role_triangles":[240,868],"actual_existing_shared_source_maps_pixels":[2048,2048,2048],"actual_native_original_faction_tint_preserved":true,"actual_pose_or_raster_verified":false},true)
 return out
