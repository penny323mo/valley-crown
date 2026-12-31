extends RefCounted
## Distinct opt-in R130 material prototype. Original 512 atlas UV0 and
## every source triangle/skin remain; exactly 349 leather faces split.
const ShaderSource=preload("res://frontier_r133_armored_leather_detail.gdshader")
const SHADER_SHA="4d638f8d997295f79c73a3651cb5f286202c1082e2e99b4d741330cbc5173060"
const PINS=[
 {"key":"color","path":"res://art/native-r115-worker-clothing/brown_leather_albedo_2k.jpg.bin","sha":"b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8","bytes":2137518},
 {"key":"normal","path":"res://art/native-r133-actor-leather/brown_leather_nor_gl_2k.jpg.bin","sha":"3386277290af50b4d464dc9a9f195bbf8dd6f137b9ae0274552397d2f0135c98","bytes":3030702},
 {"key":"rough","path":"res://art/native-r133-actor-leather/brown_leather_rough_2k.jpg.bin","sha":"8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2befe83","bytes":2801956}
]
# Source tile-local 4*UV0 actual median1.2237668 repeats/world metre
# at native real .68 rig scale; official physical leather tile .4m.
const PHYSICAL_UV_SCALE=2.042872868
const LEATHER_TRIS=349
var textures:Dictionary={}
var source_mesh:ArrayMesh
var actual_mesh:ArrayMesh
var exact_chainmail_downstream:ArrayMesh
var exact_woven_downstream:ArrayMesh
var actual_material:ShaderMaterial
var base_material:StandardMaterial3D
var constant_material:StandardMaterial3D
var finalized:=false
var failure:=""
var last_frame:=-1
var default_four_admitted:bool=false
func enabled()->bool:return default_four_admitted or "--r133-armored-leather-pilot" in OS.get_cmdline_user_args()
func reset():
 default_four_admitted=false
 textures.clear();source_mesh=null;actual_mesh=null;exact_chainmail_downstream=null;exact_woven_downstream=null;actual_material=null;base_material=null;constant_material=null
 finalized=false;failure="";last_frame=-1
func _hold(why:String)->ArrayMesh:
 failure=why;finalized=true
 return source_mesh
func _load_pin(pin:Dictionary)->bool:
 var bytes:=FileAccess.get_file_as_bytes(pin.path)
 if bytes.size()!=pin.bytes or FileAccess.get_sha256(pin.path)!=pin.sha:return false
 var im:=Image.new()
 if im.load_jpg_from_buffer(bytes)!=OK or im.get_size()!=Vector2i(2048,2048) or im.generate_mipmaps(pin.key=="normal")!=OK:return false
 var t:=ImageTexture.create_from_image(im)
 if t==null or t.get_width()!=2048 or t.get_height()!=2048:return false
 t.resource_name="R133 original 2K leather "+pin.key+" "+pin.sha
 textures[pin.key]=t
 return true
func _source_albedo_valid(src:StandardMaterial3D)->bool:
 if src==null or src.resource_name!="Mobile single PBR atlas" or src.albedo_texture==null or src.normal_texture==null or src.roughness_texture==null or src.metallic_texture==null:return false
 if not src.normal_enabled or src.roughness_texture!=src.metallic_texture or src.roughness_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_GREEN or src.metallic_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_BLUE:return false
 if src.vertex_color_use_as_albedo or src.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or src.cull_mode!=BaseMaterial3D.CULL_BACK:return false
 for t:Texture2D in [src.albedo_texture,src.normal_texture,src.roughness_texture]:
  if t.get_width()!=512 or t.get_height()!=512:return false
 return true
func _skin_array_same(a:Array,b:Array,slot:int)->bool:
 # Topology/skin exact, floats may repack at representation precision.
 for k:int in [Mesh.ARRAY_INDEX,Mesh.ARRAY_BONES]:
  if a[k]!=b[k]:return false
 for k:int in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TANGENT,Mesh.ARRAY_WEIGHTS]:
  if a[k]==b[k]:continue
  if a[k]==null or b[k]==null or a[k].size()!=b[k].size():return false
  for i:int in a[k].size():
   var delta:float=a[k][i].distance_to(b[k][i]) if k in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TEX_UV] else absf(a[k][i]-b[k][i])
   if delta>(.0006 if k in [Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT] else .00001):return false
 return true
func _in_source_tile(x:Vector2)->bool:
 var p:=x*512.
 # Offline all 349 triangle vertices are inside [388,508]×[4,73.2335].
 # Full conservative tile guard (>=2px from edge) admits exact count only.
 return p.x>=386. and p.x<=510. and p.y>=2. and p.y<=126.
func _build()->ArrayMesh:
 if source_mesh==null or source_mesh.get_surface_count()!=2 or source_mesh.surface_get_material(0)!=base_material or source_mesh.surface_get_material(1)!=constant_material:return _hold("actual R130 exact two-surface body mismatch")
 if ShaderSource.code.sha256_text()!=SHADER_SHA:return _hold("exact leather shader source mismatch")
 var a:Array=source_mesh.surface_get_arrays(0);var b:Array=source_mesh.surface_get_arrays(1)
 var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
 if ix.size()!=2949*3 or b[Mesh.ARRAY_INDEX].size()!=2384*3 or uv.size()!=10082:return _hold("exact R130 original geometry count mismatch")
 var kept:=PackedInt32Array();var leather:=PackedInt32Array()
 for i:int in range(0,ix.size(),3):
  var x:int=ix[i];var y:int=ix[i+1];var z:int=ix[i+2]
  if _in_source_tile(uv[x]) and _in_source_tile(uv[y]) and _in_source_tile(uv[z]):
   var u:=uv[y]-uv[x];var v:=uv[z]-uv[x]
   if absf(u.cross(v))<=1.0e-10:return _hold("unexpected degenerate leather UV")
   leather.append_array(PackedInt32Array([x,y,z]))
  else:kept.append_array(PackedInt32Array([x,y,z]))
 if leather.size()!=LEATHER_TRIS*3 or kept.size()!=(2949-LEATHER_TRIS)*3:return _hold("exact original leather semantic partition mismatch")
 var color:=base_material.albedo_texture
 var normal:=base_material.normal_texture
 var mr:=base_material.roughness_texture
 var m:=ShaderMaterial.new();m.shader=ShaderSource
 var map:Dictionary={"original_color":color,"original_normal":normal,"original_mr":mr,"leather_color":textures.color,"leather_normal":textures.normal,"leather_rough":textures.rough,"source_tint":Vector3(base_material.albedo_color.r,base_material.albedo_color.g,base_material.albedo_color.b),"source_roughness":base_material.roughness,"source_metallic":base_material.metallic,"source_normal_scale":base_material.normal_scale,"source_specular":base_material.metallic_specular}
 for k:String in map:m.set_shader_parameter(k,map[k])
 for k:String in map:
  if m.get_shader_parameter(k)!=map[k]:return _hold("actual exact new shader binding "+k)
 # Same authored UV0 and tangent orientation, one positive isotropic
 # affine UV2 transform; exact closure across shared vertices.
 var uv2:=PackedVector2Array();uv2.resize(uv.size())
 for i:int in uv.size():uv2[i]=(uv[i]*4.-Vector2(3.,0.))*PHYSICAL_UV_SCALE
 var keep_arr:Array=a.duplicate();keep_arr[Mesh.ARRAY_INDEX]=kept
 var leather_arr:Array=a.duplicate();leather_arr[Mesh.ARRAY_INDEX]=leather;leather_arr[Mesh.ARRAY_TEX_UV2]=uv2
 var out:=ArrayMesh.new()
 var arrays:=[keep_arr,b,leather_arr]
 var materials:=[base_material,constant_material,m]
 for i:int in arrays.size():
  out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays[i]);out.surface_set_material(i,materials[i])
  if not _skin_array_same(arrays[i],out.surface_get_arrays(i),i):return _hold("actual exact source skin/topology/UV0 changed in split")
 var returned:PackedVector2Array=out.surface_get_arrays(2)[Mesh.ARRAY_TEX_UV2]
 if returned.size()!=uv2.size():return _hold("actual physical UV2 missing")
 for i:int in returned.size():
  if returned[i].distance_to(uv2[i])>.00001:return _hold("actual physical UV2 mismatch")
 actual_material=m;actual_mesh=out;finalized=true
 return out
func step(mesh:ArrayMesh,src:StandardMaterial3D,constant:StandardMaterial3D)->ArrayMesh:
 if not enabled():return mesh
 if finalized:return actual_mesh if actual_mesh!=null else mesh
 if Engine.get_process_frames()==last_frame:return mesh
 last_frame=Engine.get_process_frames()
 if source_mesh==null:
  source_mesh=mesh;base_material=src;constant_material=constant
  if not _source_albedo_valid(src):return _hold("actual original authored 512 metal/rough material route differs")
 if source_mesh!=mesh:return _hold("original body source changed while staging")
 for pin:Dictionary in PINS:
  if textures.has(pin.key):continue
  if not _load_pin(pin):return _hold("exact photographic 2K source bytes/decode "+pin.key)
  return mesh
 return _build()
# Admit only exact known downstream chainmail split; existing 349 leather
# role and its source UV2/material remain byte-identical/representation exact.
func admit_exact_chainmail_downstream(mesh:ArrayMesh)->bool:
 if actual_mesh==null or mesh==null or actual_mesh.get_surface_count()!=3 or mesh.get_surface_count()!=4:return false
 for i:int in 3:
  if actual_mesh.surface_get_material(i)!=mesh.surface_get_material(i):return false
 var mail:=mesh.surface_get_material(3) as ShaderMaterial
 if mail==null or mail.shader==null or mail.shader.resource_path!="res://frontier_r140_armored_chainmail_detail.gdshader" or mail.shader.code.sha256_text()!="91fa6f4973b2edfc84c21198dfb1c5059b85c6741171678a34e80d2f8a6e18ab":return false
 for i:int in [1,2]:
  var before:Array=actual_mesh.surface_get_arrays(i);var after:Array=mesh.surface_get_arrays(i)
  if not _skin_array_same(before,after,i):return false
  if before[Mesh.ARRAY_TEX_UV2]!=after[Mesh.ARRAY_TEX_UV2]:
   if before[Mesh.ARRAY_TEX_UV2]==null or after[Mesh.ARRAY_TEX_UV2]==null or before[Mesh.ARRAY_TEX_UV2].size()!=after[Mesh.ARRAY_TEX_UV2].size():return false
   for j:int in before[Mesh.ARRAY_TEX_UV2].size():
    if before[Mesh.ARRAY_TEX_UV2][j].distance_to(after[Mesh.ARRAY_TEX_UV2][j])>.00001:return false
 var src:Array=actual_mesh.surface_get_arrays(0)
 var idx:PackedInt32Array=src[Mesh.ARRAY_INDEX];var uv:PackedVector2Array=src[Mesh.ARRAY_TEX_UV]
 var old:=PackedInt32Array();var moved:=PackedInt32Array()
 for i:int in range(0,idx.size(),3):
  var tri:PackedInt32Array=idx.slice(i,i+3)
  var inside:=true
  for q:int in tri:
   var p:=uv[q]*512.
   if p.x<386. or p.x>510. or p.y<130. or p.y>254.:inside=false;break
  if inside:moved.append_array(tri)
  else:old.append_array(tri)
 if moved.size()!=672*3 or old.size()!=1928*3:return false
 var original_rest:Array=src.duplicate();original_rest[Mesh.ARRAY_INDEX]=old
 var original_mail:Array=src.duplicate();original_mail[Mesh.ARRAY_INDEX]=moved
 if not _skin_array_same(original_rest,mesh.surface_get_arrays(0),0) or not _skin_array_same(original_mail,mesh.surface_get_arrays(3),3):return false
 exact_chainmail_downstream=mesh
 return true

func admit_exact_woven_downstream(mesh:ArrayMesh,prior:ArrayMesh)->bool:
 if prior==null or prior!=exact_chainmail_downstream or mesh==null or mesh.get_surface_count()!=5 or prior.get_surface_count()!=4 or mesh.surface_get_material(2)!=actual_material:return false
 var before:Array=prior.surface_get_arrays(2);var after:Array=mesh.surface_get_arrays(2)
 if not _skin_array_same(before,after,2):return false
 if before[Mesh.ARRAY_TEX_UV2]!=after[Mesh.ARRAY_TEX_UV2]:
  if before[Mesh.ARRAY_TEX_UV2]==null or after[Mesh.ARRAY_TEX_UV2]==null or before[Mesh.ARRAY_TEX_UV2].size()!=after[Mesh.ARRAY_TEX_UV2].size():return false
  for j:int in before[Mesh.ARRAY_TEX_UV2].size():
   if before[Mesh.ARRAY_TEX_UV2][j].distance_to(after[Mesh.ARRAY_TEX_UV2][j])>.00001:return false
 exact_woven_downstream=mesh
 return true
func receipt(mesh:ArrayMesh,current_rows:int)->Dictionary:
 var real:bool=actual_mesh!=null and mesh!=null and (mesh==actual_mesh and mesh.get_surface_count()==3 or mesh==exact_chainmail_downstream and mesh.get_surface_count()==4 or mesh==exact_woven_downstream and mesh.get_surface_count()==5) and actual_material!=null and mesh.surface_get_material(2)==actual_material
 if real:
  for key:String in ["color","normal","rough"]:
   if actual_material.get_shader_parameter("leather_"+key)!=textures.get(key):real=false
 return {"schema":"vc-r133-private-armored-leather/1","enabled":enabled(),"prepared_exact_mesh":real,"actual_current_bound":real and current_rows>0,"actual_current_rows":current_rows if real else 0,"actual_leather_triangles":LEATHER_TRIS if real else 0,"original_atlas_pixels":512 if real else 0,"actual_original_photo_detail_pixels":[2048,2048,2048] if real else [],"actual_original_source_sha256":PINS.map(func(p):return p.sha) if real else [],"physical_tile_m":.4,"source_dye_stitch_preserved":real,"exact_downstream_chainmail_mesh":real and (mesh==exact_chainmail_downstream or mesh==exact_woven_downstream),"held_source_roles":{"chainmail_triangles":0 if real and (mesh==exact_chainmail_downstream or mesh==exact_woven_downstream) else 672,"constant_steel_helmet_triangles":1840,"red_brigandine_triangles":355,"striped_armor_triangles":871,"woven_leg_triangles":0 if real and mesh==exact_woven_downstream else 454},"error":failure,"full_hd_atlas_claim":false,"actual_raster_qualified":false}
