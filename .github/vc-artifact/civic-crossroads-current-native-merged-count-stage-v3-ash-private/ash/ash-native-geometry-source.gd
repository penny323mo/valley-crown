extends RefCounted
## Read-only actual native Ash completed raw source export. Exact Godot
## streams, unique texture bytes and material descriptors, no GLTF marker.
const MAT_SCHEMA:="vc-actual-ash-settlement-source/1"
const KINDS:=["town_center","housing","barracks","market"]
const ATTRS:=[Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT,Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2,Mesh.ARRAY_INDEX]
const STANDARD_PROPERTIES:=["albedo_color","roughness","metallic","metallic_specular","normal_enabled","normal_scale","ao_enabled","ao_light_affect","ao_texture_channel","metallic_texture_channel","roughness_texture_channel","emission_enabled","emission","emission_energy_multiplier","emission_operator","transparency","alpha_scissor_threshold","alpha_antialiasing_mode","cull_mode","shading_mode","depth_draw_mode","no_depth_test","vertex_color_use_as_albedo","vertex_color_is_srgb","uv1_scale","uv1_offset","uv1_triplanar","uv1_world_triplanar","uv1_triplanar_sharpness","uv2_scale","uv2_offset","uv2_triplanar","uv2_world_triplanar","uv2_triplanar_sharpness","texture_filter","texture_repeat","disable_receive_shadows","clearcoat_enabled","clearcoat","clearcoat_roughness","detail_enabled","heightmap_enabled","subsurf_scatter_enabled","refraction_enabled","rim_enabled","rim","rim_tint","anisotropy_enabled","anisotropy","backlight_enabled","backlight"]
const STANDARD_TEXTURES:=["albedo_texture","normal_texture","roughness_texture","metallic_texture","ao_texture","emission_texture","clearcoat_texture","heightmap_texture","detail_mask","detail_albedo","detail_normal","anisotropy_flowmap","backlight_texture"]
var checks:int=0
var errors:Array=[]
var textures:Dictionary={}
var shaders:Dictionary={}
var exports:Array=[]
var geometry:=PackedByteArray()
var last_raw_stream_error:String=""
var texture_bytes:int=0
func check(v:bool,label:String)->bool:
 checks+=1
 print("ASH_CURRENT_SOURCE ","PASS " if v else "HOLD ",label)
 if not v:errors.append(label)
 return v
func hash_bytes(bytes:PackedByteArray)->String:
 var ctx:=HashingContext.new()
 if ctx.start(HashingContext.HASH_SHA256)!=OK:return ""
 if ctx.update(bytes)!=OK:return ""
 return ctx.finish().hex_encode()
func value(x:Variant)->Dictionary:
 var t:int=typeof(x)
 var q:Variant=x
 if x is Vector2:q=[x.x,x.y]
 elif x is Vector3:q=[x.x,x.y,x.z]
 elif x is Vector4:q=[x.x,x.y,x.z,x.w]
 elif x is Color:q=[x.r,x.g,x.b,x.a]
 elif x is Vector2i:q=[x.x,x.y]
 elif x is Vector3i:q=[x.x,x.y,x.z]
 elif t not in [TYPE_NIL,TYPE_BOOL,TYPE_INT,TYPE_FLOAT,TYPE_STRING,TYPE_STRING_NAME]:q=str(x)
 return {"typed":t,"value":q}
func tex(tx:Texture2D,out:String)->Dictionary:
 var source_image:Image=tx.get_image()
 if source_image==null:return {}
 var im:Image=source_image.duplicate() as Image
 if im.is_compressed() and im.decompress()!=OK:return {}
 var original:Dictionary={"resource_path":tx.resource_path,"width":im.get_width(),"height":im.get_height(),"format":im.get_format(),"raw_actual_sha256":hash_bytes(im.get_data()),"mips":im.has_mipmaps()}
 if im.get_format() not in [Image.FORMAT_L8,Image.FORMAT_LA8,Image.FORMAT_R8,Image.FORMAT_RG8,Image.FORMAT_RGB8,Image.FORMAT_RGBA8]:return {}
 if im.has_mipmaps():im.clear_mipmaps()
 im.convert(Image.FORMAT_RGBA8)
 var top:String=hash_bytes(im.get_data())
 if im.get_width()>2048 or im.get_height()>2048:return {}
 var key:String=str(im.get_width())+"x"+str(im.get_height())+"-"+top
 if not textures.has(key):
  var name_:String="tex-"+key+".png"
  var path_:String=out.path_join(name_)
  var png:PackedByteArray=im.save_png_to_buffer()
  if FileAccess.file_exists(path_) or png.is_empty() or texture_bytes+png.size()>20000000:return {}
  var f:=FileAccess.open(path_,FileAccess.WRITE)
  if f==null:return {}
  f.store_buffer(png);f.close()
  if FileAccess.get_sha256(path_)!=hash_bytes(png):return {}
  texture_bytes+=png.size()
  textures[key]={"file":name_,"bytes":png.size(),"sha256":hash_bytes(png),"actual_top_rgba8_sha256":top,"width":im.get_width(),"height":im.get_height()}
 original["exact_top_texture"]=textures[key]
 return original
func shader_info(mat:ShaderMaterial,out:String)->Dictionary:
 if mat.shader==null:return {}
 var code:String=mat.shader.code
 var h:String=code.sha256_text()
 if not shaders.has(h):
  var name_:String="shader-"+h+".gdshader"
  var path_:String=out.path_join(name_)
  if FileAccess.file_exists(path_):return {}
  var f:=FileAccess.open(path_,FileAccess.WRITE)
  if f==null:return {}
  f.store_string(code);f.close()
  if FileAccess.get_sha256(path_)!=h:return {}
  shaders[h]={"file":name_,"sha256":h}
 var params:Dictionary={}
 for p:Dictionary in mat.shader.get_shader_uniform_list():
  var n:String=p.name
  var q:Variant=mat.get_shader_parameter(n)
  if q is Texture2D:
   var tt:Dictionary=tex(q,out)
   if tt.is_empty():return {}
   params[n]={"texture":tt}
  else:params[n]=value(q)
 return {"shader_path":mat.shader.resource_path,"shader_code":shaders[h],"parameters":params}
func standard_info(mat:StandardMaterial3D,out:String)->Dictionary:
 var available:Dictionary={}
 for p:Dictionary in mat.get_property_list():available[String(p.name)]=true
 var props:Dictionary={}
 for k:String in STANDARD_PROPERTIES:
  if available.has(k):props[k]=value(mat.get(k))
 for k:String in ["albedo_color","roughness","metallic","metallic_specular","normal_enabled","normal_scale","ao_enabled","uv1_scale","uv1_offset","uv1_triplanar","vertex_color_use_as_albedo","vertex_color_is_srgb","cull_mode","transparency","texture_filter"]:
  if not props.has(k):return {}
 var maps:Dictionary={}
 for k:String in STANDARD_TEXTURES:
  if not available.has(k):continue
  var q:Variant=mat.get(k)
  if q is Texture2D:
   var row:Dictionary=tex(q,out)
   if row.is_empty():return {}
   maps[k]=row
 return {"properties":props,"textures":maps}
func attrs(arrays:Array)->Dictionary:
 var out:Dictionary={}
 for i:int in ATTRS:
  var q:Variant=arrays[i]
  out[str(i)]={"present":false} if q==null else {"present":true,"count":q.size(),"actual_bytes_sha256":hash_bytes(q.to_byte_array())}
 return out
func triangles(mesh:Mesh,surface:int)->int:
 var a:Array=mesh.surface_get_arrays(surface)
 var i:Variant=a[Mesh.ARRAY_INDEX]
 return int(i.size()/3) if i is PackedInt32Array and not i.is_empty() else int(a[Mesh.ARRAY_VERTEX].size()/3)
func stream(b:PackedByteArray,count:int,components:int)->Dictionary:
 if b.is_empty() or b.size()!=count*components*4 or geometry.size()+b.size()>6000000:return {}
 var row:Dictionary={"offset":geometry.size(),"bytes":b.size(),"count":count,"components":components,"sha256":hash_bytes(b)}
 geometry.append_array(b)
 return row
func matrix(t:Transform3D)->Array:
 return [t.basis.x.x,t.basis.x.y,t.basis.x.z,0.,t.basis.y.x,t.basis.y.y,t.basis.y.z,0.,t.basis.z.x,t.basis.z.y,t.basis.z.z,0.,t.origin.x,t.origin.y,t.origin.z,1.]
func raw_failure(reason:String)->Dictionary:
 last_raw_stream_error=reason
 return {}
func raw_streams(mesh:Mesh,i:int)->Dictionary:
 last_raw_stream_error=""
 if mesh is ArrayMesh:
  if (mesh as ArrayMesh).surface_get_primitive_type(i)!=Mesh.PRIMITIVE_TRIANGLES:return raw_failure("non_triangle_primitive")
 elif not mesh is PrimitiveMesh:return raw_failure("unsupported_mesh_class")
 var a:Array=mesh.surface_get_arrays(i)
 if a.size()!=Mesh.ARRAY_MAX:return raw_failure("native_array_slot_count")
 if not a[Mesh.ARRAY_VERTEX] is PackedVector3Array:return raw_failure("vertex_not_packed_vector3")
 var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
 if p.is_empty():return raw_failure("empty_vertex")
 var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] is PackedInt32Array else PackedInt32Array()
 var native_index:bool=not ix.is_empty()
 if ix.is_empty():
  ix.resize(p.size())
  for j:int in ix.size():ix[j]=j
 if ix.size()%3!=0:return raw_failure("index_not_triangular")
 for j:int in ix:
  if j<0 or j>=p.size():return raw_failure("index_out_of_range")
 for q:Vector3 in p:
  if not q.is_finite():return raw_failure("nonfinite_vertex")
 var streams:Dictionary={"position":stream(p.to_byte_array(),p.size(),3),"index":stream(ix.to_byte_array(),ix.size(),1)}
 if streams.position.is_empty() or streams.index.is_empty():return raw_failure("position_or_index_size_or_buffer_cap")
 streams.position["source_native_array_slot"]=Mesh.ARRAY_VERTEX
 streams.index["source_native_array_slot"]=Mesh.ARRAY_INDEX
 for k:int in [Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT,Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2]:
  var q:Variant=a[k]
  if q==null or q.is_empty():continue
  var dim:int=3 if k==Mesh.ARRAY_NORMAL else (4 if k in [Mesh.ARRAY_TANGENT,Mesh.ARRAY_COLOR] else 2)
  var count:int=p.size()
  var name_:String="normal" if k==Mesh.ARRAY_NORMAL else ("tangent" if k==Mesh.ARRAY_TANGENT else ("color" if k==Mesh.ARRAY_COLOR else ("uv" if k==Mesh.ARRAY_TEX_UV else "uv2")))
  var item:Dictionary=stream(q.to_byte_array(),count,dim)
  if item.is_empty():return raw_failure("attribute_size_or_buffer_cap_slot_"+str(k))
  item["source_native_array_slot"]=k
  streams[name_]=item
 if streams.position.is_empty() or streams.index.is_empty():return raw_failure("position_or_index_size_or_buffer_cap")
 return {"vertices":p.size(),"triangles":int(ix.size()/3),"source_native_index_present":native_index,"source_index_convention":"godot_clockwise","streams":streams}
func raw_shadow_streams(mesh:Mesh,i:int)->Dictionary:
 var observed:Array=mesh.surface_get_arrays(i)
 if observed.size()!=Mesh.ARRAY_MAX or observed[Mesh.ARRAY_VERTEX]!=null:return raw_streams(mesh,i)
 # Godot 4.6.3 _get_array_from_surface compressed vertex-only branch continues
 # before ret[i] assignment. Read the exact underlying native surface dictionary.
 last_raw_stream_error="compressed_shadow_surface_not_exact"
 if not mesh is ArrayMesh:return {}
 var am:=mesh as ArrayMesh
 if am.surface_get_primitive_type(i)!=Mesh.PRIMITIVE_TRIANGLES or am.surface_get_format(i)!=34896613377:return {}
 for k:int in range(1,Mesh.ARRAY_INDEX):
  if observed[k]!=null:return {}
 if not observed[Mesh.ARRAY_INDEX] is PackedInt32Array:return {}
 var ix:PackedInt32Array=observed[Mesh.ARRAY_INDEX]
 var raw:Dictionary=RenderingServer.mesh_get_surface(mesh.get_rid(),i)
 if not raw.has_all(["format","primitive","vertex_data","vertex_count","index_data","index_count","aabb"]):return {}
 if int(raw.format)!=34896613377 or int(raw.primitive)!=Mesh.PRIMITIVE_TRIANGLES:return {}
 if raw.has("attribute_data") and not raw.attribute_data.is_empty():return {}
 if raw.has("skin_data") and not raw.skin_data.is_empty():return {}
 if not raw.vertex_data is PackedByteArray or not raw.index_data is PackedByteArray or not raw.aabb is AABB:return {}
 var vb:PackedByteArray=raw.vertex_data;var ib:PackedByteArray=raw.index_data;var box:AABB=raw.aabb
 var n:int=int(raw.vertex_count);var count:int=int(raw.index_count)
 if n<=0 or n!=am.surface_get_array_len(i) or count<=0 or count!=am.surface_get_array_index_len(i) or count!=ix.size() or count%3!=0 or vb.size()!=n*8:return {}
 if not box.position.is_finite() or not box.size.is_finite() or box.size.x<0. or box.size.y<0. or box.size.z<0.:return {}
 var index_width:int=2 if n<=65536 else 4
 if ib.size()!=count*index_width:return {}
 for j:int in count:
  var z:int=ib.decode_u16(j*2) if index_width==2 else ib.decode_s32(j*4)
  if z!=ix[j] or z<0 or z>=n:return {}
 var p:=PackedVector3Array();p.resize(n)
 for j:int in n:
  var o:int=j*8
  var unit:=Vector3(float(vb.decode_u16(o))/65535.,float(vb.decode_u16(o+2))/65535.,float(vb.decode_u16(o+4))/65535.)
  p[j]=unit*box.size+box.position
  if not p[j].is_finite():return {}
 var ps:Dictionary=stream(p.to_byte_array(),n,3);var is_:Dictionary=stream(ix.to_byte_array(),count,1)
 if ps.is_empty() or is_.is_empty():return {}
 ps["source_native_array_slot"]=Mesh.ARRAY_VERTEX;is_["source_native_array_slot"]=Mesh.ARRAY_INDEX
 var recovery:Dictionary={"schema":"vc-exact-native-compressed-shadow-surface/1","native_format_decimal":"34896613377","native_primitive":3,"native_vertex_count":n,"native_index_count":count,"native_index_width":index_width,"native_vertex_stride":8,"native_vertex_bytes_sha256":hash_bytes(vb),"native_index_bytes_sha256":hash_bytes(ib),"native_vertex_bytes_b64":Marshalls.raw_to_base64(vb),"native_index_bytes_b64":Marshalls.raw_to_base64(ib),"native_surface_aabb_position":[box.position.x,box.position.y,box.position.z],"native_surface_aabb_size":[box.size.x,box.size.y,box.size.z],"native_array_vertex_was_nil":true,"decoder":"godot-4.6.3-stable-rendering_server.cpp-compressed-position-only","decoder_source_sha256":"3ad47a2d1f7fd8221ceb30fecc5f0f9501ca46ed43dbc55d2f21c5e50af01f17"}
 print("ASH_CURRENT_NATIVE_SHADOW_COMPRESSED_SOURCE PASS ",JSON.stringify({"surface":i,"source":mesh.resource_path,"vertices":n,"triangles":count/3,"raw_vertex_sha256":recovery.native_vertex_bytes_sha256,"raw_index_sha256":recovery.native_index_bytes_sha256}))
 return {"vertices":n,"triangles":int(count/3),"source_native_index_present":true,"source_index_convention":"godot_clockwise","streams":{"position":ps,"index":is_},"actual_native_compressed_shadow":recovery}
func diagnostic_shadow_surface(mesh:Mesh,surface:int,node:MeshInstance3D,holder:Node3D)->Dictionary:
 var arrays:Array=mesh.surface_get_arrays(surface)
 var slots:Array=[]
 for k:int in arrays.size():
  var q:Variant=arrays[k]
  var r:Dictionary={"slot":k,"type":type_string(typeof(q)),"count":0,"bytes":0}
  if q!=null:
   if q is Array or q is PackedByteArray or q is PackedVector2Array or q is PackedVector3Array or q is PackedVector4Array or q is PackedFloat32Array or q is PackedFloat64Array or q is PackedInt32Array or q is PackedInt64Array or q is PackedColorArray:r["count"]=q.size()
   var data:PackedByteArray=PackedByteArray()
   if q is PackedByteArray:data=q
   elif q is PackedVector2Array or q is PackedVector3Array or q is PackedVector4Array or q is PackedFloat32Array or q is PackedFloat64Array or q is PackedInt32Array or q is PackedInt64Array or q is PackedColorArray:data=q.to_byte_array()
   else:
    data=var_to_bytes(q)
    r["diagnostic_variant_serialization"]=true
   r["bytes"]=data.size()
   r["sha256"]=hash_bytes(data)
   if k==Mesh.ARRAY_INDEX and q is PackedInt32Array and not q.is_empty():
    var lo:int=q[0];var hi:int=q[0]
    for ix:int in q:
     lo=mini(lo,ix);hi=maxi(hi,ix)
    r["index_min"]=lo;r["index_max"]=hi
  slots.append(r)
 var primitive:int=-1;var format:int=-1
 if mesh is ArrayMesh:
  primitive=int((mesh as ArrayMesh).surface_get_primitive_type(surface))
  format=int((mesh as ArrayMesh).surface_get_format(surface))
 return {"schema":"vc-actual-native-shadow-source-diagnostic/1","source_path":str(holder.get_path_to(node)),"body_mesh_class":node.mesh.get_class(),"body_mesh_resource":node.mesh.resource_path,"shadow_mesh_class":mesh.get_class(),"shadow_mesh_resource":mesh.resource_path,"surface":surface,"surface_count":mesh.get_surface_count(),"primitive":primitive,"format_decimal":str(format),"array_slots":slots,"geometry_bytes_so_far":geometry.size(),"raw_failure":last_raw_stream_error,"full_source_capture":false,"public":false}
func role_holder(v,row:Dictionary)->Node3D:
 var g=v.sim;var id:int=row.id
 if row.kind=="town_center":
  if id<0 or id>=g.players.size() or g.players[id].team!=1 or g.players[id].hp<=0.0 or not v.keep_views.has(id):return null
  return v.keep_views[id] as Node3D
 if id<0 or id>=g.sites.size() or not v.facilities.has(id):return null
 var s:Dictionary=g.sites[id]
 if s.kind!=row.kind or not s.done or s.hp<=0.0 or bool(s.get("legacy_pad",false)) or g.players[s.owner].team!=1:return null
 var f:Dictionary=v.facilities[id]
 if f.model==f.foundation:return null
 return f.model as Node3D
func packet_match(v,packet:Dictionary,row:Dictionary)->bool:
 if not packet.active or packet.tick!=v.sim.ticks or packet.seat!=0 or v.staff_overview or row.team!=1 or row.kind not in KINDS or not row.complete:return false
 var list:Array=packet.keeps if row.kind=="town_center" else packet.sites
 var matches:Array=list.filter(func(a):return a.id==row.id and a.team==1 and a.cell==row.cell and a.world==row.pose.world and a.has("yaw") and absf(float(a.yaw)-float(row.pose.yaw))<.00001)
 if matches.size()!=1:return false
 var g=v.sim;var cs:Array=g.civic_keep_footprint(row.id) if row.kind=="town_center" else g.site_footprint(row.kind,g.sites[row.id].pos)
 var rows:Array=[]
 for c:Vector2i in cs:
  if not v.visible_now(c) or not g._visible(v.seat,c):return false
  rows.append([c.x,c.y])
 return rows==row.cells and (row.kind=="town_center" or (matches[0].done and matches[0].footprint==row.cells))
func capture(v,packet:Dictionary,row:Dictionary,out:String)->bool:
 if not check(packet_match(v,packet,row),"actual same current native Ash source row "+str(row.get("key",""))):return false
 var holder:Node3D=role_holder(v,row)
 if not check(is_instance_valid(holder) and holder.is_visible_in_tree(),"actual chosen visible Ash completed holder"):return false
 var pose:=Transform3D(Basis.from_euler(Vector3(0.,float(row.pose.yaw),0.)),Vector3(float(row.pose.world[0]),float(row.pose.world[1]),float(row.pose.world[2])))
 if not check(holder.global_position.distance_to(pose.origin)<.001,"actual chosen native root translation and wire yaw"):return false
 var prefix:String="ash-"+str(row.kind)+"-"+str(row.id)
 geometry.clear()
 var meshes:Array=holder.find_children("*","MeshInstance3D",true,false)
 if holder is MeshInstance3D:meshes.push_front(holder)
 for q:Node in holder.find_children("*","MultiMeshInstance3D",true,false):
  if (q as MultiMeshInstance3D).is_visible_in_tree():return check(false,"actual visible MultiMesh source requires separate exact port")
 var manifest:Array=[];var total:int=0;var body:int=0;var ground:int=0;var shadow:int=0;var native_shadow:int=0;var outside_ground:int=0;var material_ordinal:int=0
 var allowed:Dictionary={}
 for q:Array in row.cells:allowed[Vector2i(int(q[0]),int(q[1]))]=true
 for node:Node in meshes:
  var m:=node as MeshInstance3D
  if m.mesh==null or not m.is_visible_in_tree() or (m.layers & v.camera.cull_mask)==0:continue
  if m.skin!=null:return check(false,"actual static source is skinned")
  var group:String="ground_effect" if String(m.name) in ["FoundationContact","WornDoorApron","OccupiedPaving"] else "body"
  if m.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:group="shadow_only"
  var local:Transform3D=pose.affine_inverse()*m.global_transform
  var surfaces:Array=[];var nt:int=0;var shadows:Array=[]
  for i:int in m.mesh.get_surface_count():
   var data:Dictionary=raw_streams(m.mesh,i)
   if data.is_empty() or not data.streams.has("normal"):return check(false,"actual native static raw source streams")
   var a:Array=m.mesh.surface_get_arrays(i)
   for q:Vector3 in a[Mesh.ARRAY_VERTEX]:
    var p:Vector3=m.global_transform*q
    var c:=Vector2i(floori(p.x/v.CELL+.5),floori(p.z/v.CELL+.5))
    if not allowed.has(c) or not (v.visible_now(c) and v.sim._visible(v.seat,c)):
     if group=="ground_effect":outside_ground+=1
     else:return check(false,"actual native body vertex outside exact occupied/current source mask "+str(m.name))
   var mat:Material=m.get_active_material(i)
   if mat==null:return check(false,"actual active native source material")
   var info:Dictionary={}
   if mat is ShaderMaterial:info=shader_info(mat,out)
   elif mat is StandardMaterial3D:info=standard_info(mat,out)
   else:return check(false,"actual source unsupported material kind "+mat.get_class())
   if info.is_empty():return check(false,"actual source material data capture")
   var marker:String="VC_ACTUAL_ASH_%04d"%material_ordinal;material_ordinal+=1
   nt+=data.triangles
   data.merge({"surface":i,"material_id":marker,"source_name":mat.resource_name,"source_resource":mat.resource_path,"source_material_type":mat.get_class(),"actual_attributes":attrs(a),"material_capture":info})
   surfaces.append(data)
  var am:=m.mesh as ArrayMesh
  if am!=null and am.shadow_mesh!=null:
   var sm:Mesh=am.shadow_mesh
   for i:int in sm.get_surface_count():
    var data:Dictionary=raw_shadow_streams(sm,i)
    if data.is_empty():
     var diagnostic:Dictionary=diagnostic_shadow_surface(sm,i,m,holder)
     var df:=FileAccess.open(out.path_join(prefix+"-shadow-stream-HOLD.json"),FileAccess.WRITE)
     if df!=null:
      df.store_string(JSON.stringify(diagnostic));df.close()
     print("ASH_CURRENT_NATIVE_SHADOW_STREAM_DIAGNOSTIC ",JSON.stringify(diagnostic))
     return check(false,"actual exact native shadow geometry source streams")
    native_shadow+=data.triangles
    data.merge({"surface":i,"actual_attributes":attrs(sm.surface_get_arrays(i))})
    shadows.append(data)
  total+=nt
  if group=="body":body+=nt
  elif group=="ground_effect":ground+=nt
  else:shadow+=nt
  manifest.append({"source_path":str(holder.get_path_to(m)),"source_mesh_resource":m.mesh.resource_path,"source_role":group,"source_local_matrix":matrix(local),"source_local_transform":str(local),"native_cast_shadow":int(m.cast_shadow),"triangles":nt,"surfaces":surfaces,"actual_native_shadow_mesh_streams":shadows})
 if not check(body>0 and total==body+ground+shadow and total+native_shadow<=50000 and manifest.size()<=64 and geometry.size()<=6000000,"bounded real source geometry and shadow stream inventory"):return false
 var file_:String=out.path_join(prefix+"-geometry.bin")
 if FileAccess.file_exists(file_):return check(false,"immutable source raw geometry path")
 var gf:=FileAccess.open(file_,FileAccess.WRITE)
 if gf==null:return check(false,"actual source raw geometry file")
 gf.store_buffer(geometry);gf.close()
 if not check(FileAccess.get_sha256(file_)==hash_bytes(geometry),"actual exact raw native geometry bytes"):return false
 var result:Dictionary={"schema":MAT_SCHEMA,"actual_native_row":row,"actual_packet_sha256":JSON.stringify(packet).sha256_text(),"actual_native_tick":packet.tick,"actual_full_native_current_mask":true,"actual_source_holder_world_scale":str(holder.global_transform.basis.get_scale()),"actual_geometry_file":prefix+"-geometry.bin","actual_geometry_sha256":FileAccess.get_sha256(file_),"actual_geometry_bytes":geometry.size(),"actual_body_triangles":body,"actual_ground_effect_triangles":ground,"actual_ground_effect_vertices_outside_paid_or_current":outside_ground,"actual_shadow_only_triangles":shadow,"actual_native_secondary_shadow_triangles":native_shadow,"actual_total_triangles":total,"actual_geometry_source_rows":manifest,"actual_source_winding":"godot_clockwise","actual_native_source_only":true,"actual_render_material_qualified":false,"actual_gameplay_mutation":false,"public":false}
 var f:=FileAccess.open(out.path_join(prefix+"-source.json"),FileAccess.WRITE)
 if f==null:return check(false,"source receipt write")
 f.store_string(JSON.stringify(result));f.close();exports.append(result)
 return true
func finish()->Dictionary:
 return {"schema":"vc-actual-ash-settlement-source-matrix/1","checks":checks,"errors":errors,"actual_source_geometry_receipts":exports,"exact_dedup_texture_files":textures,"actual_unique_texture_bytes":texture_bytes,"exact_shader_source_files":shaders,"actual_render_material_qualified":false,"public":false}
