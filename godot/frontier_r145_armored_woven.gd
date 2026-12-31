extends RefCounted
## Exact current woven leg role only. Private fourth material opt-in.
const ShaderSource=preload("res://frontier_r145_armored_woven_detail.gdshader")
const SHADER_SHA="556024611317854d7953f31d65875232a0f98bf3c5d986292b9d76ad850fc7ed"
const PINS=[
 {"key":"color","path":"res://art/native-r145-woven/Fabric019_2K-JPG_Color.jpg.bin","sha":"03ffdd6452d75298d3df48a0e48254ca45c29b80879200a6fcc939eb0a9f1d8f","bytes":1872742},
 {"key":"normal","path":"res://art/native-r145-woven/Fabric019_2K-JPG_NormalGL.jpg.bin","sha":"0b74a2ddefc1c19fdb8c24abced8d3607a263a282af99bbcff9d340c67586666","bytes":8118019},
 {"key":"rough","path":"res://art/native-r145-woven/Fabric019_2K-JPG_Roughness.jpg.bin","sha":"da5f6b02805c5193079bcdce8d5c58ba3809259c5a7fb9e76099d7d309b0b02f","bytes":1492264}
]
const PHYSICAL_UV_SCALE=3.7108023167
const WOVEN_TRIS=454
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
 return "--r130-armored-spear-pilot" in args and "--r133-armored-leather-pilot" in args and "--r140-armored-chainmail-pilot" in args and "--r145-armored-woven-pilot" in args
func reset():
 default_four_admitted=false
 textures.clear();prior_mesh=null;actual_mesh=null;actual_material=null;finalized=false;failure="";last_frame=-1
func _hold(why:String)->ArrayMesh:
 failure=why;finalized=true
 return prior_mesh
func _load_pin(pin:Dictionary)->bool:
 var bytes:=FileAccess.get_file_as_bytes(pin.path)
 if bytes.size()!=pin.bytes or FileAccess.get_sha256(pin.path)!=pin.sha:return false
 var im:=Image.new()
 if im.load_jpg_from_buffer(bytes)!=OK or im.get_size()!=Vector2i(2048,2048) or im.generate_mipmaps(pin.key=="normal")!=OK:return false
 var t:=ImageTexture.create_from_image(im)
 if t==null or t.get_width()!=2048 or t.get_height()!=2048:return false
 t.resource_name="R145 original 2K woven wool "+pin.key+" "+pin.sha
 textures[pin.key]=t
 return true
func _source_albedo_valid(src:StandardMaterial3D)->bool:
 if src==null or src.resource_name!="Mobile single PBR atlas" or src.albedo_texture==null or src.normal_texture==null or src.roughness_texture==null or src.metallic_texture==null:return false
 if not src.normal_enabled or src.roughness_texture!=src.metallic_texture or src.roughness_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_GREEN or src.metallic_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_BLUE:return false
 if src.vertex_color_use_as_albedo or src.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or src.cull_mode!=BaseMaterial3D.CULL_BACK:return false
 for t:Texture2D in [src.albedo_texture,src.normal_texture,src.roughness_texture]:
  if t.get_width()!=512 or t.get_height()!=512:return false
 return true
func _woven_uv(p:Vector2)->bool:
 var q:=p*512.
 return q.x>=130. and q.x<=254. and q.y>=258. and q.y<=382.
func _build(leather,chainmail)->ArrayMesh:
 if prior_mesh==null or prior_mesh!=chainmail.actual_mesh or prior_mesh.get_surface_count()!=4 or prior_mesh.surface_get_material(3)!=chainmail.actual_material:return _hold("actual exact previous R140 source missing")
 var src:=prior_mesh.surface_get_material(0) as StandardMaterial3D
 if not _source_albedo_valid(src) or ShaderSource.code.sha256_text()!=SHADER_SHA:return _hold("exact original authored 512 material or woven shader source mismatch")
 var a:Array=prior_mesh.surface_get_arrays(0)
 var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
 if ix.size()!=1928*3 or uv.size()!=10082:return _hold("exact actual R140 role topology mismatch")
 var kept:=PackedInt32Array();var woven:=PackedInt32Array()
 for i:int in range(0,ix.size(),3):
  var x:int=ix[i];var y:int=ix[i+1];var z:int=ix[i+2]
  if _woven_uv(uv[x]) and _woven_uv(uv[y]) and _woven_uv(uv[z]):
   if absf((uv[y]-uv[x]).cross(uv[z]-uv[x]))<=1.0e-10:return _hold("actual woven degenerate source UV")
   woven.append_array(PackedInt32Array([x,y,z]))
  else:kept.append_array(PackedInt32Array([x,y,z]))
 if woven.size()!=WOVEN_TRIS*3 or kept.size()!=1474*3:return _hold("exact original woven semantic partition mismatch")
 var m:=ShaderMaterial.new();m.shader=ShaderSource
 var map:Dictionary={"original_color":src.albedo_texture,"original_normal":src.normal_texture,"original_mr":src.roughness_texture,"woven_color":textures.color,"woven_normal":textures.normal,"woven_rough":textures.rough,"source_tint":Vector3(src.albedo_color.r,src.albedo_color.g,src.albedo_color.b),"source_roughness":src.roughness,"source_metallic":src.metallic,"source_normal_scale":src.normal_scale,"source_specular":src.metallic_specular}
 for k:String in map:m.set_shader_parameter(k,map[k])
 for k:String in map:
  if m.get_shader_parameter(k)!=map[k]:return _hold("actual exact new shader binding "+k)
 var uv2:=PackedVector2Array();uv2.resize(uv.size())
 for i:int in uv.size():uv2[i]=(uv[i]*4.-Vector2(1.,2.))*PHYSICAL_UV_SCALE
 var old_arr:Array=a.duplicate();old_arr[Mesh.ARRAY_INDEX]=kept
 var woven_arr:Array=a.duplicate();woven_arr[Mesh.ARRAY_INDEX]=woven;woven_arr[Mesh.ARRAY_TEX_UV2]=uv2
 var arrays:=[old_arr,prior_mesh.surface_get_arrays(1),prior_mesh.surface_get_arrays(2),prior_mesh.surface_get_arrays(3),woven_arr]
 var mats:=[src,prior_mesh.surface_get_material(1),prior_mesh.surface_get_material(2),prior_mesh.surface_get_material(3),m]
 var out:=ArrayMesh.new()
 for i:int in arrays.size():
  out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays[i]);out.surface_set_material(i,mats[i])
  if not leather._skin_array_same(arrays[i],out.surface_get_arrays(i),i) or not chainmail._same_uv2(arrays[i],out.surface_get_arrays(i)):return _hold("actual exact role topology/skin/UV mismatch "+str(i))
 if not chainmail.admit_exact_woven_downstream(out,leather):return _hold("actual prior leather/chainmail material closure not retained")
 actual_material=m;actual_mesh=out;finalized=true
 return out
func step(mesh:ArrayMesh,leather,chainmail)->ArrayMesh:
 if not enabled():return mesh
 if finalized:return actual_mesh if actual_mesh!=null else mesh
 if Engine.get_process_frames()==last_frame:return mesh
 last_frame=Engine.get_process_frames()
 if prior_mesh==null:
  prior_mesh=mesh
  if mesh==null or mesh!=chainmail.actual_mesh or not chainmail.finalized or not chainmail.failure.is_empty():return _hold("prior actual R140 exact current source missing")
 if prior_mesh!=mesh:return _hold("prior body changed while staging exact woven source")
 for pin:Dictionary in PINS:
  if textures.has(pin.key):continue
  if not _load_pin(pin):return _hold("exact original woven 2K bytes/decode "+pin.key)
  return mesh
 return _build(leather,chainmail)
func receipt(mesh:ArrayMesh,current_rows:int)->Dictionary:
 var real:bool=actual_mesh!=null and mesh==actual_mesh and actual_material!=null and mesh.get_surface_count()==5 and mesh.surface_get_material(4)==actual_material
 if real:
  for pin:Dictionary in PINS:
   var key:String=pin.key
   if actual_material.get_shader_parameter("woven_"+key)!=textures.get(key):real=false
 return {"schema":"vc-r145-private-woven-leg/1","enabled":enabled(),"prepared_exact_mesh":real,"actual_current_bound":real and current_rows>0,"actual_current_rows":current_rows if real else 0,"actual_source_woven_leg_triangles":WOVEN_TRIS if real else 0,"original_atlas_pixels":512 if real else 0,"actual_2k_detail_pixels":[2048,2048,2048] if real else [],"actual_original_source_sha256":PINS.map(func(p):return p.sha) if real else [],"actual_original_dye_pattern_skin_retained":real,"design_tile_m":.16,"official_tile_m":null,"full_body_hd_claim":false,"actual_raster_qualified":false,"error":failure}
