extends RefCounted
## Distinct third private pilot. Actual role-specific 2K chainmail source
## on only 672 authored collar faces. Prior R133 leather remains bound.
const ShaderSource=preload("res://frontier_r140_armored_chainmail_detail.gdshader")
const SHADER_SHA="91fa6f4973b2edfc84c21198dfb1c5059b85c6741171678a34e80d2f8a6e18ab"
const PINS=[
 {"key":"color","name":"Chainmail004_2K-JPG_Color.jpg.bin","sha":"f655ebd708a5d06959dac95a3ff060b2b234fb881123aad111fbc939ae095b7d","bytes":3574363,"png":false},
 {"key":"normal","name":"Chainmail004_2K-JPG_NormalGL.jpg.bin","sha":"193cfb9877797d92b31fe4bac045268a74f869218a399f3fec26dd8263e713ce","bytes":4923342,"png":false},
 {"key":"rmo","name":"Chainmail004_2K_Roughness-Metalness-Opacity.png.bin","sha":"78124decb42d09f50fb84649f5b7a6423e1e0a6ccd67018775811d02a3c8e5bb","bytes":3293247,"png":true}
]
const SOURCE_ARCHIVE="8af19064c4a59409ebd044463b37a5ebf3f53fe57e4cc9af3a10f5eee9e5cf92"
const ROOT="res://art/native-r140-chainmail/"
const MAIL_TRIANGLES=672
# Official source physical dimensions missing (metadata zero). This is a
# calibrated design tile .08700494m from original old ring frequency +
# actual source preview ring periodicity, not official metre metadata.
# 0.68 actual actor scale, original tile-local median6.010147/m.
const PHYSICAL_UV_SCALE=1.912365775
var textures:Dictionary={}
var prior_mesh:ArrayMesh
var actual_mesh:ArrayMesh
var exact_woven_downstream:ArrayMesh
var actual_material:ShaderMaterial
var finalized:=false
var failure:=""
var last_frame:=-1
var default_four_admitted:bool=false
func enabled()->bool:
 if default_four_admitted:return true
 var args:=OS.get_cmdline_user_args()
 return "--r130-armored-spear-pilot" in args and "--r133-armored-leather-pilot" in args and "--r140-armored-chainmail-pilot" in args
func reset():
 default_four_admitted=false
 textures.clear();prior_mesh=null;actual_mesh=null;exact_woven_downstream=null;actual_material=null;finalized=false;failure="";last_frame=-1
func _hold(message:String)->ArrayMesh:
 failure=message;finalized=true
 return prior_mesh
func _load_pin(pin:Dictionary)->bool:
 var path:String=ROOT+pin.name
 var bytes:=FileAccess.get_file_as_bytes(path)
 if bytes.size()!=pin.bytes or FileAccess.get_sha256(path)!=pin.sha:return false
 var im:=Image.new()
 var read:Error=im.load_png_from_buffer(bytes) if pin.png else im.load_jpg_from_buffer(bytes)
 if read!=OK or im.get_size()!=Vector2i(2048,2048) or im.generate_mipmaps(pin.key=="normal")!=OK:return false
 var tex:=ImageTexture.create_from_image(im)
 if tex==null or tex.get_width()!=2048 or tex.get_height()!=2048:return false
 tex.resource_name="R140 exact Chainmail004 2K "+pin.key+" "+pin.sha
 textures[pin.key]=tex;return true
func _mail_uv(p:Vector2)->bool:
 var q:=p*512.
 # Source exact [388,508]×[132,252], all source nondegenerate.
 return q.x>=386. and q.x<=510. and q.y>=130. and q.y<=254.
func _same_uv2(a:Array,b:Array)->bool:
 var x=a[Mesh.ARRAY_TEX_UV2];var y=b[Mesh.ARRAY_TEX_UV2]
 if x==y:return true
 if x==null or y==null or x.size()!=y.size():return false
 for i:int in x.size():
  if x[i].distance_to(y[i])>.00001:return false
 return true
func _build(leather)->ArrayMesh:
 if prior_mesh==null or prior_mesh!=leather.actual_mesh or prior_mesh.get_surface_count()!=3 or prior_mesh.surface_get_material(2)!=leather.actual_material:return _hold("actual exact existing R133 source leather missing")
 if ShaderSource.code.sha256_text()!=SHADER_SHA:return _hold("exact chainmail shader source mismatch")
 var a:Array=prior_mesh.surface_get_arrays(0);var b:Array=prior_mesh.surface_get_arrays(1);var c:Array=prior_mesh.surface_get_arrays(2)
 var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
 if ix.size()!=2600*3 or b[Mesh.ARRAY_INDEX].size()!=2384*3 or c[Mesh.ARRAY_INDEX].size()!=349*3 or uv.size()!=10082:return _hold("actual current R133 source slot topology differs")
 var kept:=PackedInt32Array();var mail:=PackedInt32Array()
 for i:int in range(0,ix.size(),3):
  var x:int=ix[i];var y:int=ix[i+1];var z:int=ix[i+2]
  if _mail_uv(uv[x]) and _mail_uv(uv[y]) and _mail_uv(uv[z]):
   if absf((uv[y]-uv[x]).cross(uv[z]-uv[x]))<=1.0e-10:return _hold("actual chainmail crossed/degenerate source UV")
   mail.append_array(PackedInt32Array([x,y,z]))
  else:kept.append_array(PackedInt32Array([x,y,z]))
 if mail.size()!=MAIL_TRIANGLES*3 or kept.size()!=(2600-MAIL_TRIANGLES)*3:return _hold("actual exact 672 chainmail source faces not isolated")
 var m:=ShaderMaterial.new();m.shader=ShaderSource
 for pin:Dictionary in PINS:
  var key:String=pin.key;m.set_shader_parameter("mail_"+key,textures[key])
  if m.get_shader_parameter("mail_"+key)!=textures[key]:return _hold("actual source material binding "+key)
 # Same original native UV0 and tangent basis; rotated positive-scale
 # UV2 texture chart preserves actual source welded UV consistency.
 var uv2:=PackedVector2Array();uv2.resize(uv.size())
 for i:int in uv.size():
  var q:Vector2=uv[i]*4.-Vector2(3.,1.)
  uv2[i]=Vector2(-q.y,q.x)*PHYSICAL_UV_SCALE
 var old_arr:Array=a.duplicate();old_arr[Mesh.ARRAY_INDEX]=kept
 var mail_arr:Array=a.duplicate();mail_arr[Mesh.ARRAY_INDEX]=mail;mail_arr[Mesh.ARRAY_TEX_UV2]=uv2
 var out:=ArrayMesh.new()
 var arrays:=[old_arr,b,c,mail_arr]
 var mats:=[prior_mesh.surface_get_material(0),prior_mesh.surface_get_material(1),prior_mesh.surface_get_material(2),m]
 for i:int in arrays.size():
  out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays[i]);out.surface_set_material(i,mats[i])
  var actual:Array=out.surface_get_arrays(i)
  if not leather._skin_array_same(arrays[i],actual,i) or not _same_uv2(arrays[i],actual):return _hold("actual old skin/topology/UV role "+str(i)+" changed")
 # Existing exact leather must admit this distinct downstream source
 # before declaring successful body material composition.
 if not leather.admit_exact_chainmail_downstream(out):return _hold("actual previous R133 leather identity not retained")
 actual_material=m;actual_mesh=out;finalized=true
 return out
func step(mesh:ArrayMesh,leather)->ArrayMesh:
 if not enabled():return mesh
 if finalized:return actual_mesh if actual_mesh!=null else mesh
 if Engine.get_process_frames()==last_frame:return mesh
 last_frame=Engine.get_process_frames()
 if prior_mesh==null:
  prior_mesh=mesh
  if mesh==null or mesh!=leather.actual_mesh or not leather.finalized or not leather.failure.is_empty():return _hold("prior actual R133 paid material pilot not prepared")
 if prior_mesh!=mesh:return _hold("prior body changed while staging exact source")
 for pin:Dictionary in PINS:
  if textures.has(pin.key):continue
  if not _load_pin(pin):return _hold("exact original 2K Chainmail004 source bytes/decode "+pin.key)
  return mesh
 return _build(leather)
func admit_exact_woven_downstream(mesh:ArrayMesh,leather)->bool:
 if actual_mesh==null or mesh==null or actual_mesh.get_surface_count()!=4 or mesh.get_surface_count()!=5:return false
 for i:int in 4:
  if actual_mesh.surface_get_material(i)!=mesh.surface_get_material(i):return false
 var woven:=mesh.surface_get_material(4) as ShaderMaterial
 if woven==null or woven.shader==null or woven.shader.resource_path!="res://frontier_r145_armored_woven_detail.gdshader" or woven.shader.code.sha256_text()!="556024611317854d7953f31d65875232a0f98bf3c5d986292b9d76ad850fc7ed":return false
 for i:int in [1,2,3]:
  var a:Array=actual_mesh.surface_get_arrays(i);var b:Array=mesh.surface_get_arrays(i)
  if not leather._skin_array_same(a,b,i) or not _same_uv2(a,b):return false
 var src:Array=actual_mesh.surface_get_arrays(0)
 var ix:PackedInt32Array=src[Mesh.ARRAY_INDEX];var uv:PackedVector2Array=src[Mesh.ARRAY_TEX_UV]
 var old:=PackedInt32Array();var moved:=PackedInt32Array()
 for i:int in range(0,ix.size(),3):
  var tri:PackedInt32Array=ix.slice(i,i+3)
  var inside:=true
  for q:int in tri:
   var p:=uv[q]*512.
   if p.x<130. or p.x>254. or p.y<258. or p.y>382.:inside=false;break
  if inside:moved.append_array(tri)
  else:old.append_array(tri)
 if moved.size()!=454*3 or old.size()!=1474*3:return false
 var original_rest:Array=src.duplicate();original_rest[Mesh.ARRAY_INDEX]=old
 var original_woven:Array=src.duplicate();original_woven[Mesh.ARRAY_INDEX]=moved
 if not leather._skin_array_same(original_rest,mesh.surface_get_arrays(0),0) or not leather._skin_array_same(original_woven,mesh.surface_get_arrays(4),4):return false
 if not leather.admit_exact_woven_downstream(mesh,actual_mesh):return false
 exact_woven_downstream=mesh
 return true
func receipt(mesh:ArrayMesh,current_rows:int)->Dictionary:
 var real:bool=actual_mesh!=null and (mesh==actual_mesh and mesh.get_surface_count()==4 or mesh==exact_woven_downstream and mesh.get_surface_count()==5) and actual_material!=null and mesh.surface_get_material(3)==actual_material
 if real:
  for pin:Dictionary in PINS:
   var key:String=pin.key
   if actual_material.get_shader_parameter("mail_"+key)!=textures.get(key):real=false
 return {"schema":"vc-r140-private-authored-chainmail/1","enabled":enabled(),"prepared_exact_mesh":real,"actual_current_bound":real and current_rows>0,"actual_current_rows":current_rows if real else 0,"actual_source_chainmail_triangles":MAIL_TRIANGLES if real else 0,"actual_bound_original_color_normal_and_packed_rmo_pixels":[2048,2048,2048] if real else [],"source_archive_sha256":SOURCE_ARCHIVE,"actual_source_texture_sha256":PINS.map(func(p):return p.sha) if real else [],"source_scalar_channels":"R roughness, G metalness, B opacity, exact original 2K decoded scalar channel pack","actual_opaque_existing_backing":real,"actual_original_skin_and_uv0_retained":real,"calibrated_tile_m":.08700494,"official_physical_tile_m":null,"full_body_hd_claim":false,"actual_raster_qualified":false,"error":failure}
