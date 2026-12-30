extends RefCounted
## R218 six beech rendering only. Real retained mesh arrays, exact native
## source morph/UV/normal/alpha and source luminance remain authoritative.
## No mesh building, new geometry, wind, lights, shadows, or asset upload.
const ShaderSource=preload("res://frontier_r338_beech_crown.gdshader")
const SHADER_SHA="bde71c419dee3ae8d415f630787b2b7a7350693d5197b04777cab3d479378243"
const MESH_PREFIX="tevy-european-beech-lod2-standard_"
const SOURCE_NORMAL="res://art/native-r96-forest/tevy-european-beech-lod2-standard_beech_leaves_normal.png"
const ROLES={
 "branches_lod2":{"vertices":1496,"indices":4410,"colors_sha":"020ab8d52cfc8db92e10a9a2ef71ca9a2a8358aa3cdaa8552b43eca2fcf3944f","material":"beech_bark_lod2"},
 "leaves_lod2":{"vertices":5109,"indices":11790,"colors_sha":"8a9ffbfbd95fbef111cff4a31e44f4d11099554d4f52c90093c01f19bec6d909","material":"beech_leaves_lod2"},
 "trunk_lod2":{"vertices":232,"indices":924,"colors_sha":"916346c7109fb9535340e65bd4e3fd616c5cdcfaa454ac0953a3eb9cd1785484","material":"beech_bark_lod2"}}
var attempted:=false
var ready:=false
var error:=""
var replacements:Dictionary={}
var live_rows:Dictionary={}
var source_rows:Dictionary={}
func reset():
 attempted=false;ready=false;error="";replacements.clear();live_rows.clear();source_rows.clear()
func _role(mesh:Mesh)->String:
 if mesh==null or not mesh.resource_name.begins_with(MESH_PREFIX):return ""
 return mesh.resource_name.trim_prefix(MESH_PREFIX)
func _source(owner,row:Dictionary)->bool:
 var mesh:Mesh=row.mesh
 var role:String=_role(mesh)
 if role.is_empty() or not ROLES.has(role) or source_rows.has(role) or not mesh is ArrayMesh or mesh.get_surface_count()!=1 or row.slot!=0:return false
 var spec:Dictionary=ROLES[role];var a:Array=mesh.surface_get_arrays(0)
 if mesh.surface_get_material(0)==null or mesh.surface_get_material(0).resource_name!=spec.material:return false
 if a[Mesh.ARRAY_VERTEX].size()!=spec.vertices or a[Mesh.ARRAY_NORMAL].size()!=spec.vertices or a[Mesh.ARRAY_TANGENT].size()!=spec.vertices*4 or a[Mesh.ARRAY_TEX_UV].size()!=spec.vertices or a[Mesh.ARRAY_INDEX].size()!=spec.indices:return false
 var colors:PackedColorArray=a[Mesh.ARRAY_COLOR]
 if colors.size()!=spec.vertices:return false
 var bytes:=PackedByteArray();bytes.resize(colors.size()*4)
 for i:int in colors.size():
  var c:Color=colors[i]
  if not is_equal_approx(c.r,c.g) or not is_equal_approx(c.r,c.b) or not is_equal_approx(c.a,1.):return false
  for j:int in 4:bytes[i*4+j]=clampi(roundi(c[j]*255.),0,255)
 if not owner._r113_hash_matches(bytes,spec.colors_sha):return false
 source_rows[role]={"mesh":mesh,"colors_sha":spec.colors_sha,"vertices":spec.vertices,"triangles":int(spec.indices/3)}
 return true
func _leaf(owner,prior:StandardMaterial3D)->ShaderMaterial:
 if prior==null or prior.albedo_texture==null or prior.albedo_texture!=owner.leaf_textures.get("beech") or prior.albedo_texture.get_size()!=Vector2(2048,2048) or prior.emission_texture!=prior.albedo_texture or prior.vertex_color_use_as_albedo or not prior.normal_enabled or prior.normal_texture==null or prior.normal_texture.resource_path!=SOURCE_NORMAL or prior.normal_texture.get_size()!=Vector2(512,512) or prior.transparency!=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR or not is_equal_approx(prior.alpha_scissor_threshold,.36) or prior.cull_mode!=BaseMaterial3D.CULL_DISABLED:return null
 if prior.shading_mode!=BaseMaterial3D.SHADING_MODE_PER_PIXEL or prior.diffuse_mode!=BaseMaterial3D.DIFFUSE_LAMBERT_WRAP or not is_equal_approx(prior.normal_scale,.32):return null
 var m:=ShaderMaterial.new();m.shader=ShaderSource
 var params:Dictionary={"leaf_color":prior.albedo_texture,"leaf_normal":prior.normal_texture,"original_leaf_tint":Vector3(prior.albedo_color.r,prior.albedo_color.g,prior.albedo_color.b),"original_leaf_fill":Vector3(prior.emission.r,prior.emission.g,prior.emission.b),"original_alpha_cutoff":prior.alpha_scissor_threshold}
 for k:String in params:m.set_shader_parameter(k,params[k])
 for k:String in params:
  if m.get_shader_parameter(k)!=params[k]:return null
 live_rows[m]={"prior":prior,"params":params,"kind":"leaf"}
 return m
func _bark(owner,prior:StandardMaterial3D)->StandardMaterial3D:
 if prior==null or prior.albedo_texture==null or prior.normal_texture==null or prior.albedo_texture!=owner.bark_textures.get("beech") or prior.albedo_texture.get_size()!=Vector2(1024,2048) or prior.normal_texture!=owner.r208_bark_normals.get("beech") or prior.normal_texture.get_size()!=Vector2(512,1024) or not prior.normal_enabled or prior.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or not is_zero_approx(prior.metallic):return null
 var m:=prior.duplicate() as StandardMaterial3D
 if m==null:return null
 # Actual silver-grey beech source remains unchanged. Reduce the
 # imported specular lobe and broaden roughness, rather than tint bark
 # brown or invent a higher-resolution normal/roughness texture.
 m.metallic_specular=minf(prior.metallic_specular,.15)
 m.roughness=maxf(prior.roughness,.88)
 if m.albedo_texture!=prior.albedo_texture or m.normal_texture!=prior.normal_texture or m.albedo_color!=prior.albedo_color or m.vertex_color_use_as_albedo!=prior.vertex_color_use_as_albedo or m.normal_scale!=prior.normal_scale:return null
 live_rows[m]={"prior":prior,"kind":"bark"}
 return m
func prepare(owner)->bool:
 if attempted:return ready
 attempted=true
 if not owner._r299_source_authenticated() or ShaderSource.code.sha256_text()!=SHADER_SHA or not owner.species.has("beech"):
  error="exact source or shader unavailable";return false
 var rows:Array=owner.species.beech.rows
 if rows.size()!=3:
  error="exact authored three mesh roles held";return false
 for row:Dictionary in rows:
  if not _source(owner,row):
   error="actual source vertex-color/geometry closure held";return false
 for row:Dictionary in rows:
  var prior:=row.material as StandardMaterial3D
  if prior==null:
   error="actual existing qualified source material held";return false
  if replacements.has(prior):continue
  var m:Material=_leaf(owner,prior) if _role(row.mesh)=="leaves_lod2" else _bark(owner,prior)
  if m==null:
   error="exact prior beech PBR role held";return false
  replacements[prior]=m
 var shade:=_leaf(owner,owner.beech_shade)
 if shade==null:
  error="exact existing alternate crown material held";return false
 replacements[owner.beech_shade]=shade
 ready=source_rows.size()==3 and replacements.size() in [3,4]
 return ready
func pick(prior:StandardMaterial3D)->Material:
 return replacements.get(prior,prior) if ready else prior
func current(owner,node:MeshInstance3D,slot:int)->Dictionary:
 if not ready or not is_instance_valid(node) or not node.is_visible_in_tree() or slot!=0:return {}
 var role:String=_role(node.mesh)
 if not source_rows.has(role) or source_rows[role].mesh!=node.mesh:return {}
 var m:Material=node.get_active_material(slot)
 if not live_rows.has(m):return {}
 var row:Dictionary=live_rows[m];var prior:StandardMaterial3D=row.prior;var source:Dictionary=source_rows[role]
 var info:Dictionary={}
 if row.kind=="leaf" and role=="leaves_lod2" and m is ShaderMaterial:
  if m.shader!=ShaderSource:return {}
  for k:String in row.params:
   if m.get_shader_parameter(k)!=row.params[k]:return {}
  if m.get_shader_parameter("leaf_color")!=owner.leaf_textures.get("beech") or m.get_shader_parameter("leaf_normal")!=prior.normal_texture:return {}
  info={"actual_map_pixels":[2048,2048],"actual_normal_pixels":[512,512],"actual_alpha_scissor":true,"r338_actual_source_luminance_lighting":true,"r338_source_luminance_proxy_range":[87,237],"r338_actual_original_alpha_cutoff":prior.alpha_scissor_threshold,"r338_actual_shader_sha256":SHADER_SHA}
 elif row.kind=="bark" and role!="leaves_lod2" and m is StandardMaterial3D:
  if m.albedo_texture!=owner.bark_textures.get("beech") or m.normal_texture!=owner.r208_bark_normals.get("beech") or m.albedo_color!=prior.albedo_color or m.vertex_color_use_as_albedo!=prior.vertex_color_use_as_albedo or m.normal_scale!=prior.normal_scale or not is_equal_approx(m.metallic_specular,minf(prior.metallic_specular,.15)) or not is_equal_approx(m.roughness,maxf(prior.roughness,.88)):return {}
  info={"actual_map_pixels":[1024,2048],"actual_normal_pixels":[512,1024],"actual_alpha_scissor":false,"r338_actual_bark_photo_pbr":true,"r338_original_source_tint_retained":true,"r338_old_specular":prior.metallic_specular,"r338_current_specular":m.metallic_specular,"r338_old_roughness":prior.roughness,"r338_current_roughness":m.roughness}
 else:return {}
 info.merge({"triangles":source.triangles,"actual_source_role":node.mesh.surface_get_material(0).resource_name,"actual_albedo_bound":true,"r338_actual_same_mesh_and_source_vertices":true,"r338_actual_imported_color_sha256":source.colors_sha},true)
 return info
