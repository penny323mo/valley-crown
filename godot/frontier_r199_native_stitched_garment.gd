extends RefCounted
## Only 727 exact original stitched padded-garment faces (tile x0 y2).
## Red/gold brigandine, shield, other original cloth and props left alone.
const ShaderSource=preload("res://frontier_r199_stitched_garment.gdshader")
const SHADER_SHA="72eb0354317640a92c53745e2d853e9a69247274f359f4494523521bbded51bc"
const ROLE_SHA="3c0dc8e74b9ea4815d25e008912cb6a5009aca2650f8736a3b044c12f994fc81"
const TRIS=727
# Original exact tile-local median1.610494/m at native .68 scale.
# .16m design tile (source physical metadata absent), no chart scaling
# relative to source pose or animation; same authored orientation.
const PHYSICAL_UV_SCALE=3.8807964942
const SOURCE_MAPS={
 "color":"03ffdd6452d75298d3df48a0e48254ca45c29b80879200a6fcc939eb0a9f1d8f",
 "normal":"0b74a2ddefc1c19fdb8c24abced8d3607a263a282af99bbcff9d340c67586666",
 "rough":"da5f6b02805c5193079bcdce8d5c58ba3809259c5a7fb9e76099d7d309b0b02f"}
var prior_mesh:ArrayMesh
var actual_mesh:ArrayMesh
var actual_material:ShaderMaterial
var textures:Dictionary={}
var finalized:=false
var failure:=""
var last_frame:=-1
var default_four_admitted:bool=false
func enabled()->bool:
 if default_four_admitted:return true
 var args:=OS.get_cmdline_user_args()
 return "--r130-armored-spear-pilot" in args and "--r133-armored-leather-pilot" in args and "--r140-armored-chainmail-pilot" in args and "--r145-armored-woven-pilot" in args and "--r170-armored-helmet-pilot" in args and "--r199-armored-stitched-garment-pilot" in args
func reset():
 default_four_admitted=false
 prior_mesh=null;actual_mesh=null;actual_material=null;textures.clear();finalized=false;failure="";last_frame=-1
func _hold(why:String)->ArrayMesh:
 failure=why;finalized=true
 return prior_mesh
func _match_uv(uv:Vector2)->bool:
 var q:=uv*512.
 return q.x>=2. and q.x<=126. and q.y>=258. and q.y<=382.
func _digest(ix:PackedInt32Array)->String:
 var h:=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(ix.to_byte_array());return h.finish().hex_encode()
func _build(helmet,woven,leather,mail)->ArrayMesh:
 if prior_mesh==null or prior_mesh!=helmet.actual_mesh or prior_mesh.get_surface_count()!=6 or prior_mesh.surface_get_material(5)!=helmet.actual_material or helmet.prior_for_receipt(prior_mesh)!=woven.actual_mesh:return _hold("actual prior exact six-role source missing")
 if ShaderSource.code.sha256_text()!=SHADER_SHA:return _hold("exact stitched garment shader source mismatch")
 var src:=prior_mesh.surface_get_material(0) as StandardMaterial3D
 if not leather._source_albedo_valid(src):return _hold("actual original 512 role color/normal/metal atlas missing")
 # The already admitted exact genuine R145 original source map objects
 # are shared (not another source decode/upload, not an upscaled atlas).
 for key:String in SOURCE_MAPS:
  var tex:Texture2D=woven.textures.get(key)
  if tex==null or tex.get_width()!=2048 or tex.get_height()!=2048 or not tex.resource_name.contains(SOURCE_MAPS[key]):return _hold("actual exact prior shared wool map missing "+key)
  textures[key]=tex
 var a:Array=prior_mesh.surface_get_arrays(0)
 var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
 if ix.size()!=1474*3 or uv.size()!=10082:return _hold("actual current original textured remainder topology mismatch")
 var rest:=PackedInt32Array();var garment:=PackedInt32Array()
 for j:int in range(0,ix.size(),3):
  var x:int=ix[j];var y:int=ix[j+1];var z:int=ix[j+2]
  if _match_uv(uv[x]) and _match_uv(uv[y]) and _match_uv(uv[z]):
   if absf((uv[y]-uv[x]).cross(uv[z]-uv[x]))<=1.e-10:return _hold("authenticated stitched role degenerate UV")
   garment.append_array(PackedInt32Array([x,y,z]))
  else:rest.append_array(PackedInt32Array([x,y,z]))
 if garment.size()!=TRIS*3 or rest.size()!=747*3 or _digest(garment)!=ROLE_SHA:return _hold("actual exact stitched role source split mismatch")
 var m:=ShaderMaterial.new();m.shader=ShaderSource
 var mapping:Dictionary={"original_color":src.albedo_texture,"original_normal":src.normal_texture,"original_mr":src.roughness_texture,"source_tint":Vector3(src.albedo_color.r,src.albedo_color.g,src.albedo_color.b),"source_roughness":src.roughness,"source_metallic":src.metallic,"source_normal_scale":src.normal_scale,"source_specular":src.metallic_specular,"weave_color":textures.color,"weave_normal":textures.normal,"weave_rough":textures.rough}
 for key:String in mapping:m.set_shader_parameter(key,mapping[key])
 for key:String in mapping:
  if m.get_shader_parameter(key)!=mapping[key]:return _hold("actual exact stitched garment map identity "+key)
 var uv2:=PackedVector2Array();uv2.resize(uv.size())
 for i:int in uv.size():uv2[i]=(uv[i]*4.-Vector2(0.,2.))*PHYSICAL_UV_SCALE
 var a0:Array=a.duplicate();a0[Mesh.ARRAY_INDEX]=rest
 var cloth:Array=a.duplicate();cloth[Mesh.ARRAY_INDEX]=garment;cloth[Mesh.ARRAY_TEX_UV2]=uv2
 var out:=ArrayMesh.new()
 var arrays:=[a0,prior_mesh.surface_get_arrays(1),prior_mesh.surface_get_arrays(2),prior_mesh.surface_get_arrays(3),prior_mesh.surface_get_arrays(4),prior_mesh.surface_get_arrays(5),cloth]
 for i:int in 7:
  out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays[i]);out.surface_set_material(i,m if i==6 else prior_mesh.surface_get_material(i))
  if not leather._skin_array_same(arrays[i],out.surface_get_arrays(i),i) or not mail._same_uv2(arrays[i],out.surface_get_arrays(i)):return _hold("actual exact previous / current source geometry, skin, UV role "+str(i))
 actual_material=m;actual_mesh=out;finalized=true
 return out
func step(mesh:ArrayMesh,helmet,woven,leather,mail)->ArrayMesh:
 if not enabled():return mesh
 if finalized:return actual_mesh if actual_mesh!=null else mesh
 if Engine.get_process_frames()==last_frame:return mesh
 last_frame=Engine.get_process_frames()
 if prior_mesh==null:prior_mesh=mesh
 if mesh!=prior_mesh:return _hold("prior mesh changed during exact staged source")
 return _build(helmet,woven,leather,mail)
func prior_for_receipt(mesh:ArrayMesh)->ArrayMesh:
 # Resolve prior six-role identity only when the actual current seven-role
 # mesh and all six original material objects remain exact direct binding.
 if actual_mesh==null or mesh!=actual_mesh or prior_mesh==null or mesh.get_surface_count()!=7 or mesh.surface_get_material(6)!=actual_material:return mesh
 for i:int in 6:
  if mesh.surface_get_material(i)!=prior_mesh.surface_get_material(i):return mesh
 return prior_mesh
func receipt(mesh:ArrayMesh,current_rows:int)->Dictionary:
 var real:bool=actual_mesh!=null and mesh==actual_mesh and prior_for_receipt(mesh)==prior_mesh and actual_material!=null
 if real:
  for key:String in SOURCE_MAPS:
   if actual_material.get_shader_parameter("weave_"+key)!=textures.get(key):real=false
 return {"schema":"vc-r199-native-authored-stitched-garment/1","enabled":enabled(),"actual_current_bound":real and current_rows>0,"actual_current_rows":current_rows if real else 0,"actual_stitched_padded_garment_triangles":TRIS if real else 0,"actual_original_2k_shared_weave_color_normal_rough_pixels":[2048,2048,2048] if real else [],"actual_original_source_sha256":SOURCE_MAPS if real else {},"actual_same_tan_dye_dark_stitch_and_original_stripe_normal":real,"actual_original_skin_uv0":real,"actual_original_atlas_pixels":512 if real else 0,"actual_prior_six_role_material_direct_identity":real,"red_gold_brigandine_source_retained":true,"shield_source_retained":true,"source_2k_full_atlas_claim":false,"physical_tile_design_m":.16,"official_physical_tile_m":null,"error":failure,"actual_raster_qualified":false}
