extends RefCounted
## Exact 1840 source helmet triangles (1120 dome+288 brim+432 lip).
## Private opt-in on exact previous fifth-role source. No new mesh geometry.
const ShaderSource=preload("res://frontier_r170_helmet_detail.gdshader")
const SHADER_SHA="38bf39c5af2a875633d4e142a1c26149d3c3d4009c2b155b47d815659f33ccdf"
const RAW="res://art/native-r170-helmet/helmet-role-uv2-tangent.bin"
const RAW_SHA="6140083c31d539d932e36059a890c3d196ed6abe6eb44632f8096e27c51c3723"
const ROLE_SHA="6283cdaebb110ae18988cad3551bda62c342f830ab9e9288f886bd0b7d67a4c5"
const ROOT="res://art/native-r170-helmet/"
const PINS=[{"key":"color","name":"Metal053A_2K-JPG_Color.jpg.bin","sha":"60a0d63db9c2c3b47ff304d4c25e08de60081fce72357df33e89b5933d99350c","bytes":2474375},{"key":"normal","name":"Metal053A_2K-JPG_NormalGL.jpg.bin","sha":"9a5dcecbac6d8ff8d8f2e7f1d4f4f2d9698b75d6d2ecce22f1fcaed7df449bf7","bytes":1195811},{"key":"rough","name":"Metal053A_2K-JPG_Roughness.jpg.bin","sha":"d6f63e5522620485f83763c900d0ebe3600fa35f52e66650c8f1d75d55122138","bytes":1451017},{"key":"metal","name":"Metal053A_2K-JPG_Metalness.jpg.bin","sha":"cf972a463225331ad37419d873e5077bf0c5a9978eebd98f2bed2aacd5ee3bc4","bytes":123834}]
const CORNERS=5520
const TRIS=1840
var textures:Dictionary={}
var prior_mesh:ArrayMesh
var actual_mesh:ArrayMesh
var actual_material:ShaderMaterial
var finalized:=false
var failure:=""
var last_frame:=-1
var default_four_admitted:bool=false
func enabled()->bool:
 if default_four_admitted:return true
 var args:=OS.get_cmdline_user_args()
 return "--r130-armored-spear-pilot" in args and "--r133-armored-leather-pilot" in args and "--r140-armored-chainmail-pilot" in args and "--r145-armored-woven-pilot" in args and "--r170-armored-helmet-pilot" in args
func reset():
 default_four_admitted=false
 textures.clear();prior_mesh=null;actual_mesh=null;actual_material=null;finalized=false;failure="";last_frame=-1
func _hold(why:String)->ArrayMesh:
 failure=why;finalized=true
 return prior_mesh
func _load(pin:Dictionary)->bool:
 var path:String=ROOT+pin.name
 var raw:=FileAccess.get_file_as_bytes(path)
 if raw.size()!=pin.bytes or FileAccess.get_sha256(path)!=pin.sha:return false
 var im:=Image.new()
 if im.load_jpg_from_buffer(raw)!=OK or im.get_size()!=Vector2i(2048,2048) or im.generate_mipmaps(pin.key=="normal")!=OK:return false
 var tex:=ImageTexture.create_from_image(im)
 if tex==null or tex.get_width()!=2048 or tex.get_height()!=2048:return false
 tex.resource_name="R170 original CC0 2K iron "+pin.key+" "+pin.sha
 textures[pin.key]=tex
 return true
func _helmet_uv(uv:Vector2)->bool:return (uv*512.).distance_to(Vector2(260.,132.))<.002
func _head(i:int,b:PackedInt32Array,w:PackedFloat32Array)->bool:
 return b[i*4]==6 and w[i*4]>.999
func _digest(ix:PackedInt32Array)->String:
 var h:=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(ix.to_byte_array());return h.finish().hex_encode()
func _build(woven,leather,mail)->ArrayMesh:
 if prior_mesh==null or prior_mesh!=woven.actual_mesh or prior_mesh.get_surface_count()!=5 or prior_mesh.surface_get_material(4)!=woven.actual_material:return _hold("exact actual prior R145 fifth source mesh missing")
 if ShaderSource.code.sha256_text()!=SHADER_SHA:return _hold("exact helmet shader source mismatch")
 var src:=prior_mesh.surface_get_material(1) as StandardMaterial3D
 if src==null or src.resource_name!="Mobile single PBR atlas" or src.normal_enabled or src.albedo_texture==null or src.roughness_texture==null or src.metallic_texture!=src.roughness_texture or src.roughness_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_GREEN or src.metallic_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_BLUE:return _hold("exact prior original constant-UV source material mismatch")
 var a:Array=prior_mesh.surface_get_arrays(1)
 var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var normal:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
 var bones:PackedInt32Array=a[Mesh.ARRAY_BONES];var weights:PackedFloat32Array=a[Mesh.ARRAY_WEIGHTS];var tang:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
 if ix.size()!=2384*3 or p.size()!=10082 or uv.size()!=10082 or normal.size()!=10082 or bones.size()!=40328 or weights.size()!=40328 or tang.size()!=40328:return _hold("exact previous original slot topology mismatch")
 var keep:=PackedInt32Array();var selected:=PackedInt32Array()
 for j:int in range(0,ix.size(),3):
  var q:int=ix[j];var r:int=ix[j+1];var s:int=ix[j+2]
  if _helmet_uv(uv[q]) and _helmet_uv(uv[r]) and _helmet_uv(uv[s]):
   if not _head(q,bones,weights) or not _head(r,bones,weights) or not _head(s,bones,weights):return _hold("helmet source no longer rigid original Head")
   selected.append_array(PackedInt32Array([q,r,s]))
  else:keep.append_array(PackedInt32Array([q,r,s]))
 if selected.size()!=CORNERS or keep.size()!=544*3 or _digest(selected)!=ROLE_SHA:return _hold("exact authenticated 1840 original role index digest mismatch")
 var data:=FileAccess.get_file_as_bytes(RAW)
 if data.size()!=154572 or FileAccess.get_sha256(RAW)!=RAW_SHA or data.slice(0,8).get_string_from_ascii()!="VCST1700" or data.decode_u32(8)!=CORNERS:return _hold("exact geometric UV and tangent source invalid")
 var need:Dictionary={}
 for i:int in selected:need[i]=true
 if need.size()!=CORNERS:return _hold("exact source corners no longer unique")
 var copy_tang:=tang.duplicate()
 var uv2:=PackedVector2Array();uv2.resize(p.size())
 var seen:Dictionary={}
 for j:int in CORNERS:
  var off:int=12+j*28;var id:int=data.decode_s32(off)
  if not need.has(id) or seen.has(id):return _hold("exact geometry records index mismatch")
  seen[id]=true
  var tex:=Vector2(data.decode_float(off+4),data.decode_float(off+8))
  var t:=Vector3(data.decode_float(off+12),data.decode_float(off+16),data.decode_float(off+20));var side:float=data.decode_float(off+24)
  if not tex.is_finite() or not t.is_finite() or absf(t.length()-1.)>.001 or absf(t.dot(normal[id]))>.002 or absf(absf(side)-1.)>.0001:return _hold("exact geometric tangent invalid")
  uv2[id]=tex;copy_tang[id*4]=t.x;copy_tang[id*4+1]=t.y;copy_tang[id*4+2]=t.z;copy_tang[id*4+3]=side
 for j:int in range(0,selected.size(),3):
  var q:int=selected[j];var r:int=selected[j+1];var s:int=selected[j+2]
  if absf((uv2[r]-uv2[q]).cross(uv2[s]-uv2[q]))<=1.e-10:return _hold("actual new geometric UV degeneracy")
 var m:=ShaderMaterial.new();m.shader=ShaderSource
 var mapping:Dictionary={"original_color":src.albedo_texture,"original_mr":src.roughness_texture,"source_tint":Vector3(src.albedo_color.r,src.albedo_color.g,src.albedo_color.b),"source_roughness":src.roughness,"source_metallic":src.metallic,"source_specular":src.metallic_specular}
 for pin:Dictionary in PINS:mapping["steel_"+pin.key]=textures[pin.key]
 for key:String in mapping:m.set_shader_parameter(key,mapping[key])
 for key:String in mapping:
  if m.get_shader_parameter(key)!=mapping[key]:return _hold("exact current material map identity "+key)
 var hold:Array=a.duplicate();hold[Mesh.ARRAY_INDEX]=keep
 var helmet:Array=a.duplicate();helmet[Mesh.ARRAY_INDEX]=selected;helmet[Mesh.ARRAY_TEX_UV2]=uv2;helmet[Mesh.ARRAY_TANGENT]=copy_tang
 var out:=ArrayMesh.new()
 var arrays:=[prior_mesh.surface_get_arrays(0),hold,prior_mesh.surface_get_arrays(2),prior_mesh.surface_get_arrays(3),prior_mesh.surface_get_arrays(4),helmet]
 for i:int in 6:
  out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays[i]);out.surface_set_material(i,m if i==5 else prior_mesh.surface_get_material(i))
  if not leather._skin_array_same(arrays[i],out.surface_get_arrays(i),i) or not mail._same_uv2(arrays[i],out.surface_get_arrays(i)):return _hold("exact existing mesh arrays / new tangent/UV closure mismatch "+str(i))
 actual_material=m;actual_mesh=out;finalized=true
 return out
func step(mesh:ArrayMesh,woven,leather,mail)->ArrayMesh:
 if not enabled():return mesh
 if finalized:return actual_mesh if actual_mesh!=null else mesh
 if Engine.get_process_frames()==last_frame:return mesh
 last_frame=Engine.get_process_frames()
 if prior_mesh==null:
  prior_mesh=mesh
  if mesh==null or mesh!=woven.actual_mesh or not woven.finalized or not woven.failure.is_empty():return _hold("exact previous private R145 source missing")
 if mesh!=prior_mesh:return _hold("actual previous native mesh changed during staging")
 for pin:Dictionary in PINS:
  if textures.has(pin.key):continue
  if not _load(pin):return _hold("exact original 2K iron source decode "+pin.key)
  return mesh
 return _build(woven,leather,mail)
# Prior three material proof helpers keep their exact previous mesh identity
# contract. This witness resolves the prior only when the *actual current*
# six-role mesh was strictly admitted and every original role material object
# remains the direct same current surface material; no material inference.
func prior_for_receipt(mesh:ArrayMesh)->ArrayMesh:
 if actual_mesh==null or mesh!=actual_mesh or prior_mesh==null or mesh.get_surface_count()!=6 or mesh.surface_get_material(5)!=actual_material:return mesh
 for i:int in 5:
  if prior_mesh.surface_get_material(i)!=mesh.surface_get_material(i):return mesh
 return prior_mesh
func receipt(mesh:ArrayMesh,current_rows:int)->Dictionary:
 var real:bool=actual_mesh!=null and mesh==actual_mesh and prior_for_receipt(mesh)==prior_mesh and actual_material!=null
 if real:
  for pin:Dictionary in PINS:
   if actual_material.get_shader_parameter("steel_"+pin.key)!=textures.get(pin.key):real=false
 return {"schema":"vc-r170-private-authored-helmet/1","enabled":enabled(),"actual_current_bound":real and current_rows>0,"actual_current_rows":current_rows if real else 0,"actual_role_triangles":TRIS if real else 0,"actual_2k_original_color_normal_rough_metal_pixels":[2048,2048,2048,2048] if real else [],"actual_source_texture_sha256":PINS.map(func(p):return p.sha) if real else [],"actual_original_uv0_unchanged":real,"actual_current_prior_four_other_role_materials_direct_identity":real,"prior_material_receipt_basis":"same exact previous source material objects admitted on actual six-role mesh; prior source identity witness; not a separate current actor","actual_geometric_uv2_tangent_source":RAW_SHA if real else "","design_tile_m":.19,"physical_official_tile_m":null,"full_body_hd_claim":false,"actual_raster_qualified":false,"error":failure}
