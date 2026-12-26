extends RefCounted
## Exact current paid Warden barracks native geometry, unique texture storage.
## No full world, no source shader substitution, no geometry reduction.
const SCHEMA:="vc-r196-native-barracks-local/1"
const ROLE_SHADER_SHA:="bcfdaf9f64103d31e26549f6ce3f0f1df9865696ab05596641e2eeb99757404f"
const IMAGE_CAP:int=10*1024*1024
const GEOMETRY_CAP:int=2*1024*1024
const TRI_CAP:int=12000
var out:String=""
var geometry:=PackedByteArray()
var texture_rows:Dictionary={}
var material_rows:Array=[]
var material_keys:Dictionary={}
var surface_rows:Array=[]
var nodes:Array=[]
var texture_bytes:int=0
var triangles:int=0
var why:String=""
func _hash(b:PackedByteArray)->String:
 var ctx:=HashingContext.new()
 ctx.start(HashingContext.HASH_SHA256);ctx.update(b);return ctx.finish().hex_encode()
func _v3(v:Vector3)->Array:return [v.x,v.y,v.z]
func _color(c:Color)->Array:return [c.r,c.g,c.b,c.a]
func _matrix(t:Transform3D)->Array:
 return [t.basis.x.x,t.basis.x.y,t.basis.x.z,0.,t.basis.y.x,t.basis.y.y,t.basis.y.z,0.,t.basis.z.x,t.basis.z.y,t.basis.z.z,0.,t.origin.x,t.origin.y,t.origin.z,1.]
func _current(v,c:Vector2i)->bool:return v.visible_now(c) and v.sim._visible(v.seat,c)
func _write(file:String,b:PackedByteArray)->bool:
 var p:String=out.path_join(file)
 if FileAccess.file_exists(p):return false
 var f:=FileAccess.open(p,FileAccess.WRITE)
 if f==null:return false
 f.store_buffer(b);f.close()
 return FileAccess.get_sha256(p)==_hash(b)
func _tex(t:Texture2D)->String:
 if t==null:return ""
 var image:Image=t.get_image()
 if image==null or image.is_empty():why="actual visible material image unreadable";return ""
 if image.is_compressed() and image.decompress()!=OK:why="actual visible material compressed image decode failed";return ""
 if image.get_width()>2048 or image.get_height()>2048:why="actual unique image dimension cap";return ""
 image.clear_mipmaps()
 var original_format:int=image.get_format()
 var original_pixels:String=_hash(image.get_data())
 image.convert(Image.FORMAT_RGBA8)
 var rgba:PackedByteArray=image.get_data()
 var h:String=_hash(rgba)
 var key:String=str(image.get_width())+"x"+str(image.get_height())+"-"+h
 var source:Dictionary={"resource_path":t.resource_path,"original_top_format":original_format,"original_top_pixel_sha256":original_pixels}
 if texture_rows.has(key):
  if source not in texture_rows[key].sources:texture_rows[key].sources.append(source)
  return key
 var png:PackedByteArray=image.save_png_to_buffer()
 if png.is_empty() or texture_bytes+png.size()>IMAGE_CAP:why="actual unique texture bytes cap";return ""
 var file:String="texture-"+key+".png"
 if not _write(file,png):why="actual unique texture write failed";return ""
 texture_rows[key]={"file":file,"bytes":png.size(),"sha256":_hash(png),"width":image.get_width(),"height":image.get_height(),"decoded_rgba_sha256":h,"sources":[source]}
 texture_bytes+=png.size()
 return key
func _material(m:Material)->int:
 if m==null:why="actual surface material missing";return -1
 var id:int=m.get_instance_id()
 if material_keys.has(id):return material_keys[id]
 var r:Dictionary={"resource_path":m.resource_path,"resource_name":m.resource_name}
 var maps:Dictionary={}
 if m is StandardMaterial3D:
  var s:=m as StandardMaterial3D
  if s.transparency not in [0,1,2] or s.shading_mode!=BaseMaterial3D.SHADING_MODE_PER_PIXEL or s.billboard_mode!=BaseMaterial3D.BILLBOARD_DISABLED or s.grow or s.use_particle_trails:
   why="actual unsupported native material feature "+str(s.resource_name);return -1
  r.merge({"type":"standard","albedo_color":_color(s.albedo_color),"roughness":s.roughness,"metallic":s.metallic,"metallic_specular":s.metallic_specular,"normal_enabled":s.normal_enabled,"normal_scale":s.normal_scale,"ao_enabled":s.ao_enabled,"ao_light_affect":s.ao_light_affect,"roughness_texture_channel":int(s.roughness_texture_channel),"metallic_texture_channel":int(s.metallic_texture_channel),"ao_texture_channel":int(s.ao_texture_channel),"uv1_triplanar":s.uv1_triplanar,"uv1_world_triplanar":s.uv1_world_triplanar,"uv1_triplanar_sharpness":s.uv1_triplanar_sharpness,"uv1_scale":_v3(s.uv1_scale),"uv1_offset":_v3(s.uv1_offset),"vertex_color_use_as_albedo":s.vertex_color_use_as_albedo,"vertex_color_is_srgb":s.vertex_color_is_srgb,"cull_mode":int(s.cull_mode),"transparency":int(s.transparency),"alpha_scissor_threshold":s.alpha_scissor_threshold,"emission_enabled":s.emission_enabled,"emission":_color(s.emission),"emission_energy_multiplier":s.emission_energy_multiplier,"texture_filter":int(s.texture_filter)})
  for k:String in ["albedo_texture","normal_texture","roughness_texture","metallic_texture","ao_texture","emission_texture"]:
   var t:Texture2D=s.get(k)
   if t!=null:
    var key:String=_tex(t)
    if key.is_empty():return -1
    maps[k]=key
 elif m is ShaderMaterial:
  var s:=m as ShaderMaterial
  if s.shader==null or s.shader.code.sha256_text()!=ROLE_SHADER_SHA:
   why="actual unported shader "+(s.shader.resource_path if s.shader!=null else "<nil>");return -1
  var shader_file:String="actual-role-finish.gdshader"
  if not FileAccess.file_exists(out.path_join(shader_file)) and not _write(shader_file,s.shader.code.to_utf8_buffer()):why="actual role shader write failed";return -1
  var scale:Variant=s.get_shader_parameter("physical_model_scale")
  if not scale is float or not is_finite(scale) or scale<=0.:why="actual role shader scale missing";return -1
  r.merge({"type":"role_shader","shader_source":s.shader.resource_path,"shader_sha256":ROLE_SHADER_SHA,"shader_file":shader_file,"physical_model_scale":scale,"cull_mode":2,"transparency":0})
  for k:String in ["stone_base","stone_normal","stone_arm","wood_base","wood_normal","roof_base","roof_normal"]:
   var t:=s.get_shader_parameter(k) as Texture2D
   var key:String=_tex(t)
   if key.is_empty():why="actual role shader map missing "+k;return -1
   maps[k]=key
 else:
  why="actual unsupported material class "+m.get_class();return -1
 r["maps"]=maps;var i:int=material_rows.size();material_rows.append(r);material_keys[id]=i
 return i
func _stream(b:PackedByteArray,count:int,width:int)->Dictionary:
 if b.is_empty():return {}
 if b.size()!=count*width*4 or geometry.size()+b.size()>GEOMETRY_CAP:
  why="actual geometry stream size/cap";return {}
 var r:Dictionary={"offset":geometry.size(),"bytes":b.size(),"count":count,"components":width,"sha256":_hash(b)}
 geometry.append_array(b)
 return r
func _surface(mesh:Mesh,i:int,m:Material,local:Transform3D,world:Transform3D,v,mask:Dictionary,node_path:String)->bool:
 if mesh is ArrayMesh:
  if (mesh as ArrayMesh).surface_get_primitive_type(i)!=Mesh.PRIMITIVE_TRIANGLES:why="actual nontriangle surface";return false
 elif not mesh is PrimitiveMesh:why="actual unsupported native mesh class";return false
 var a:Array=mesh.surface_get_arrays(i)
 if a.is_empty() or not a[Mesh.ARRAY_VERTEX] is PackedVector3Array or not a[Mesh.ARRAY_NORMAL] is PackedVector3Array:
  why="actual native triangle attributes missing";return false
 var ps:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ns:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
 if ps.is_empty() or ns.size()!=ps.size() or (a[Mesh.ARRAY_BONES]!=null and a[Mesh.ARRAY_BONES].size()>0):
  why="actual vertex/normal/skin mismatch";return false
 var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] is PackedInt32Array else PackedInt32Array()
 if ix.is_empty():
  ix.resize(ps.size())
  for j:int in ix.size():ix[j]=j
 if ix.size()%3!=0 or triangles+int(ix.size()/3)>TRI_CAP:why="actual triangle cap";return false
 for j:int in ix:
  if j<0 or j>=ps.size():why="actual triangle index range";return false
 var cell_m:float=v.CELL
 for j:int in ps.size():
  if not ps[j].is_finite() or not ns[j].is_finite():why="actual nonfinite geometry";return false
  var p:Vector3=world*ps[j]
  var c:=Vector2i(floori(p.x/cell_m+.5),floori(p.z/cell_m+.5))
  if not mask.has(c) or not _current(v,c):why="actual vertex outside paid/current physical footprint";return false
 var mi:int=_material(m)
 if mi<0:return false
 var mat:Dictionary=material_rows[mi]
 var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV] if a[Mesh.ARRAY_TEX_UV] is PackedVector2Array else PackedVector2Array()
 var tang:PackedFloat32Array=a[Mesh.ARRAY_TANGENT] if a[Mesh.ARRAY_TANGENT] is PackedFloat32Array else PackedFloat32Array()
 var col:PackedColorArray=a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] is PackedColorArray else PackedColorArray()
 if (not uv.is_empty() and uv.size()!=ps.size()) or (not tang.is_empty() and tang.size()!=ps.size()*4) or (not col.is_empty() and col.size()!=ps.size()):
  why="actual optional attribute count mismatch";return false
 if mat.type=="role_shader":
  if uv.size()!=ps.size() or col.size()!=ps.size():why="actual role tag/color missing";return false
  for j:int in range(0,ix.size(),3):
   var u:float=uv[ix[j]].x
   if absf(uv[ix[j+1]].x-u)>.00001 or absf(uv[ix[j+2]].x-u)>.00001:why="actual role tags not constant per triangle";return false
 elif not mat.uv1_triplanar and not mat.maps.is_empty() and uv.size()!=ps.size():
  why="actual standard UV missing";return false
 if mat.get("vertex_color_use_as_albedo",false) and col.size()!=ps.size():why="actual vertex color missing";return false
 var streams:Dictionary={"position":_stream(ps.to_byte_array(),ps.size(),3),"normal":_stream(ns.to_byte_array(),ns.size(),3),"index":_stream(ix.to_byte_array(),ix.size(),1)}
 if not uv.is_empty():streams["uv"]=_stream(uv.to_byte_array(),uv.size(),2)
 if not tang.is_empty():streams["tangent"]=_stream(tang.to_byte_array(),ps.size(),4)
 if not col.is_empty():streams["color"]=_stream(col.to_byte_array(),col.size(),4)
 if not why.is_empty():return false
 var t:int=int(ix.size()/3);triangles+=t
 surface_rows.append({"node_path":node_path,"surface":i,"material":mi,"local_matrix":_matrix(local),"triangles":t,"vertices":ps.size(),"streams":streams,"source_mesh_resource":mesh.resource_path,"source_index_convention":"godot_clockwise","bounds": [_v3(mesh.get_aabb().position),_v3(mesh.get_aabb().size)]})
 return true
func capture(v,id:int,dir:String,credit_pins:Dictionary)->Dictionary:
 out=dir
 if not is_instance_valid(v) or v.seat!=0 or v.staff_overview or v.sim.map.hex or credit_pins.is_empty() or not DirAccess.dir_exists_absolute(out):return {"status":"HOLD_SCOPE"}
 var g=v.sim
 if id<0 or id>=g.sites.size() or not v.facilities.has(id):return {"status":"HOLD_SITE"}
 var site:Dictionary=g.sites[id]
 if site.owner!=0 or site.kind!="barracks" or not site.done or site.hp<=0. or site.get("legacy_pad",false):return {"status":"HOLD_NOT_OWN_PAID_OPEN_BARRACKS"}
 var f:Dictionary=v.facilities[id];var root:=f.model as Node3D
 if not is_instance_valid(root) or root==f.foundation or not root.is_visible_in_tree():return {"status":"HOLD_NO_VISIBLE_COMPLETE_MODEL"}
 var footprint:Array=g.site_footprint(site.kind,site.pos,false);var mask:Dictionary={};var cells:Array=[]
 for c:Vector2i in footprint:
  if not _current(v,c):return {"status":"HOLD_PARTLY_HIDDEN_FOOTPRINT"}
  mask[c]=true;cells.append([c.x,c.y])
 var anchor:Vector3=v.where(site.pos)
 if root.global_position.distance_to(anchor)>.001:return {"status":"HOLD_SOURCE_POSE"}
 var yaw:float=root.global_rotation.y;var inv:Transform3D=Transform3D(Basis(Vector3.UP,yaw),anchor).affine_inverse()
 var mesh_nodes:Array=[]
 if root is MeshInstance3D:mesh_nodes.append(root)
 for q:Node in root.find_children("*","MeshInstance3D",true,false):
  if (q as MeshInstance3D).is_visible_in_tree():mesh_nodes.append(q)
 for q:Node in root.find_children("*","MultiMeshInstance3D",true,false):
  if (q as MultiMeshInstance3D).is_visible_in_tree():return {"status":"HOLD_VISIBLE_MULTIMESH_UNSUPPORTED"}
 for q:MeshInstance3D in mesh_nodes:
  if q.mesh==null:continue
  if q.skin!=null:return {"status":"HOLD_SKINNED_STATIC"}
  var name_path:String=str(root.get_path_to(q));nodes.append(name_path)
  for i:int in q.mesh.get_surface_count():
   if not _surface(q.mesh,i,q.get_active_material(i),inv*q.global_transform,q.global_transform,v,mask,name_path):
    return {"status":"HOLD_GEOMETRY_OR_MATERIAL","reason":why,"node":name_path,"surface":i,"partial_triangles":triangles}
 if triangles<=0 or not _write("geometry.bin",geometry):return {"status":"HOLD_EMPTY_OR_WRITE"}
 var r:Dictionary={"schema":SCHEMA,"status":"PRIVATE_ACTUAL_COMPLETED_BARRACKS_SOURCE","key":"site:barracks:0:complete","source_id":id,"source_tick":g.ticks,"source_cell":[site.pos.x,site.pos.y],"source_yaw":yaw,"actual_paid_cells":cells,"cell_m":v.CELL,"actual_visible_nodes":nodes,"surfaces":surface_rows,"materials":material_rows,"textures":texture_rows,"geometry_file":"geometry.bin","geometry_sha256":_hash(geometry),"geometry_bytes":geometry.size(),"unique_texture_bytes":texture_bytes,"triangles":triangles,"source_license_pins":credit_pins,"world_geometry":false,"actual_reusable_audit":false,"public":false,"visual_admission":false}
 if not _write("barracks-source.json",JSON.stringify(r).to_utf8_buffer()):return {"status":"HOLD_MANIFEST_WRITE"}
 return r
