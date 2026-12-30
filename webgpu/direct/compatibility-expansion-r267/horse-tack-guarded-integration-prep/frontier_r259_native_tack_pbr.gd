extends RefCounted
## Optional exact R267 compact R259 chart with shared existing coat resources only.
## Caller must load exact derivative, then call before or on admitted current
## R219 visible horse, not original source degenerate UV. No world mutation.
const ShaderSource=preload("res://frontier_r259_native_tack_pbr.gdshader")
const SHADER_SHA="ab1518440d1b67ec80742db341cfc02c6024f7e94d251e75f42b7cdf46475245"
const SOURCE_SHA="8b0e3077831790eb904939470d34ca46e138172e6ee3eb07295f345bb7c22310"
const ROLE_CLOTH="VC_Original_Woven_Oxblood_Cloth"
const ROLE_LEATHER="VC_Original_Warm_Tanned_Leather"
const PINS={"cloth":{"color":"03ffdd6452d75298d3df48a0e48254ca45c29b80879200a6fcc939eb0a9f1d8f","normal":"0b74a2ddefc1c19fdb8c24abced8d3607a263a282af99bbcff9d340c67586666","rough":"da5f6b02805c5193079bcdce8d5c58ba3809259c5a7fb9e76099d7d309b0b02f"},"leather":{"color":"b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8","normal":"3386277290af50b4d464dc9a9f195bbf8dd6f137b9ae0274552397d2f0135c98","rough":"8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2befe83"}}
func _slot_geometry(mesh:Mesh,slot:int,count:int)->bool:
 var a:Array=mesh.surface_get_arrays(slot)
 var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
 var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
 var tan:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
 var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 var positions:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
 var bones:PackedInt32Array=a[Mesh.ARRAY_BONES]
 var weights:PackedFloat32Array=a[Mesh.ARRAY_WEIGHTS]
 if ix.size()!=count*3 or positions.size()!=uv.size() or normals.size()!=uv.size() or tan.size()!=uv.size()*4 or bones.size()!=uv.size()*4 or weights.size()!=bones.size():return false
 for id:int in ix:
  if id<0 or id>=uv.size():return false
 for j:int in uv.size():
  var total:=0.
  if not positions[j].is_finite() or not normals[j].is_finite():return false
  for k:int in range(j*4,j*4+4):
   if bones[k]<0 or bones[k]>=56 or not is_finite(weights[k]) or weights[k]<0. or weights[k]>1.:return false
   total+=weights[k]
  if absf(total-1.)>.015:return false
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

# No cache warming, original texture redecoding or upload from this helper.
# The existing actual worker providers own both material caches.
func providers_ready(owner)->bool:
 if owner==null or not owner.error.is_empty():return false
 for key:String in ["cloth","leather"]:
  var p=owner.r193_worker_wool if key=="cloth" else owner.r224_worker_leather
  if not p.enabled() or not p.error.is_empty():return false
  for role:String in ["color","normal","rough"]:
   var t:=p.textures.get(role) as Texture2D
   if t==null or t.get_width()!=2048 or t.get_height()!=2048 or not String(t.resource_name).contains(String(PINS[key][role])):return false
 return true

func imported_candidate_geometry(row:Dictionary)->bool:
 var mi:=row.get("mesh") as MeshInstance3D
 if not is_instance_valid(mi) or mi.mesh==null or mi.skin==null or mi.skin.get_bind_count()!=56:return false
 if not row.has("role_slots") or not row.role_slots.has(ROLE_CLOTH) or not row.role_slots.has(ROLE_LEATHER):return false
 return _slot_geometry(mi.mesh,int(row.role_slots[ROLE_CLOTH]),240) and _slot_geometry(mi.mesh,int(row.role_slots[ROLE_LEATHER]),868)

func _material_current(m:ShaderMaterial,source:StandardMaterial3D,p,key:String)->bool:
 if m==null or source==null or m.shader!=ShaderSource:return false
 if m.get_shader_parameter("source_tint")!=Vector3(source.albedo_color.r,source.albedo_color.g,source.albedo_color.b):return false
 if absf(float(m.get_shader_parameter("source_rough"))-source.roughness)>.00001:return false
 for role:String in ["color","normal","rough"]:
  if m.get_shader_parameter("donor_"+role)!=p.textures.get(role):return false
 return true

func current(row:Dictionary,owner)->bool:
 if not row.has("r259_binding") or not providers_ready(owner):return false
 var mi:=row.get("mesh") as MeshInstance3D
 var b:Dictionary=row.r259_binding
 if not is_instance_valid(mi) or mi.mesh!=b.mesh or mi.skin!=b.skin:return false
 if mi.get_active_material(b.cs)!=b.cloth or mi.get_active_material(b.ls)!=b.leather or row.cloth!=b.cloth:return false
 return _material_current(b.cloth,b.old_cloth,owner.r193_worker_wool,"cloth") and _material_current(b.leather,b.old_leather,owner.r224_worker_leather,"leather")

func restore(row:Dictionary)->void:
 if not row.has("r259_binding"):return
 var mi:=row.get("mesh") as MeshInstance3D
 var b:Dictionary=row.r259_binding
 if is_instance_valid(mi) and mi.mesh==b.mesh and mi.skin==b.skin:
  if mi.get_active_material(b.cs)==b.cloth:mi.set_surface_override_material(b.cs,b.old_cloth)
  if mi.get_active_material(b.ls)==b.leather:mi.set_surface_override_material(b.ls,b.old_leather_override)
 if row.cloth==b.cloth:row.cloth=b.old_cloth
 row.erase("r259_binding")

func bind_exact_current(row:Dictionary,owner,verified_candidate_raw_sha:String)->bool:
 if not "--r259-native-horse-tack-pilot" in OS.get_cmdline_user_args() or verified_candidate_raw_sha!=SOURCE_SHA or ShaderSource.code.sha256_text()!=SHADER_SHA:return false
 if not providers_ready(owner) or not imported_candidate_geometry(row) or row.has("r259_binding"):return false
 var mi:MeshInstance3D=row.mesh
 var cs:int=row.role_slots[ROLE_CLOTH];var ls:int=row.role_slots[ROLE_LEATHER]
 var old_cloth:=row.cloth as StandardMaterial3D
 var old_leather:=mi.mesh.surface_get_material(ls) as StandardMaterial3D
 var prior_leather_override:=mi.get_surface_override_material(ls)
 if old_cloth==null or old_leather==null or mi.get_active_material(cs)!=old_cloth or mi.get_active_material(ls)!=old_leather or prior_leather_override!=null:return false
 if old_cloth.albedo_color!=Color("#526e7c") and old_cloth.albedo_color!=Color("#925b49"):return false
 var cloth:=_make(old_cloth,owner.r193_worker_wool,"cloth")
 var leather:=_make(old_leather,owner.r224_worker_leather,"leather")
 if cloth==null or leather==null:return false
 row["r259_binding"]={"cs":cs,"ls":ls,"mesh":mi.mesh,"skin":mi.skin,"old_cloth":old_cloth,"old_leather":old_leather,"old_leather_override":prior_leather_override,"cloth":cloth,"leather":leather}
 mi.set_surface_override_material(cs,cloth);mi.set_surface_override_material(ls,leather)
 row["cloth"]=cloth
 if not current(row,owner):
  restore(row);return false
 return true
