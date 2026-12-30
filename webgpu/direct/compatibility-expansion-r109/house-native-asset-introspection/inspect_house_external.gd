extends SceneTree
## Off-tree asset-only introspection. Never loads the game's main scene,
## never instantiates a model/sim/AI, no resource save or import operation.
const ASSET="res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn"
const PIN="fc8f0ca643739df53fa870f1ea8c6e630d7a688bf9dc7bfade6603472bb5813e"
# Actual existing source mount .168 model world scale, followed by TownArt
# WARDEN_FACTOR=1.60. Local hierarchy retained by exact PackedScene.
const WORLD_SCALE:=.2688
var meshes:Array=[]
var errors:Array[String]=[]
var textures:Dictionary={}
func _initialize():call_deferred("run")
func _hash(bytes:PackedByteArray)->String:
 var h:=HashingContext.new()
 h.start(HashingContext.HASH_SHA256)
 h.update(bytes)
 return h.finish().hex_encode()
func _texture(t:Texture2D)->Dictionary:
 if t==null:return {}
 var id:String=str(t.get_instance_id())
 if textures.has(id):return textures[id]
 var im:Image=t.get_image()
 var result:Dictionary={"resource_path":t.resource_path,"resource_name":t.resource_name,"pixels":[t.get_width(),t.get_height()],"image_format":-1,"image_byte_sha256":"","mipmap_count":-1}
 if im!=null and not im.is_empty():
  result["image_format"]=im.get_format();result["image_byte_sha256"]=_hash(im.get_data());result["mipmap_count"]=im.get_mipmap_count()
 textures[id]=result
 return result
func _vec(v:Vector3)->Array:return [v.x,v.y,v.z]
func _surface(n:MeshInstance3D,index:int,t:Transform3D)->Dictionary:
 var a:Array=n.mesh.surface_get_arrays(index)
 var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
 var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV] if a[Mesh.ARRAY_TEX_UV]!=null else PackedVector2Array()
 var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX]!=null else PackedInt32Array()
 if ix.is_empty():
  for k:int in p.size():ix.append(k)
 var material:=n.get_active_material(index) as StandardMaterial3D
 var source:=n.mesh.surface_get_material(index)
 var uv_area:=0.;var area:=0.
 var uv_min:=Vector2(INF,INF);var uv_max:=Vector2(-INF,-INF)
 if uv.size()==p.size():
  for u:Vector2 in uv:
   uv_min.x=minf(uv_min.x,u.x);uv_min.y=minf(uv_min.y,u.y)
   uv_max.x=maxf(uv_max.x,u.x);uv_max.y=maxf(uv_max.y,u.y)
  for k:int in range(0,ix.size(),3):
   var i0:int=ix[k];var i1:int=ix[k+1];var i2:int=ix[k+2]
   var e1:Vector3=t.basis*(p[i1]-p[i0])*WORLD_SCALE
   var e2:Vector3=t.basis*(p[i2]-p[i0])*WORLD_SCALE
   area+=e1.cross(e2).length()*.5
   uv_area+=absf((uv[i1]-uv[i0]).cross(uv[i2]-uv[i0]))*.5
 var b:AABB=n.mesh.get_aabb()
 var row:Dictionary={"slot":index,"mesh_resource_path":n.mesh.resource_path,"mesh_resource_name":n.mesh.resource_name,"original_surface_material_path":source.resource_path if source!=null else "","original_surface_material_name":source.resource_name if source!=null else "","active_material_path":material.resource_path if material!=null else "","active_material_name":material.resource_name if material!=null else "","triangles":int(ix.size()/3),"vertices":p.size(),"position_bytes_sha256":_hash(p.to_byte_array()),"index_bytes_sha256":_hash(ix.to_byte_array()),"uv_bytes_sha256":_hash(uv.to_byte_array()) if not uv.is_empty() else "","uv_count":uv.size(),"uv_min":[uv_min.x,uv_min.y] if not uv.is_empty() else [],"uv_max":[uv_max.x,uv_max.y] if not uv.is_empty() else [],"surface_world_area_m2":area,"uv_area":uv_area,"raw_uv_world_repeats_per_m":sqrt(uv_area/area) if area>0. and uv_area>0. else 0.,"local_aabb":[_vec(b.position),_vec(b.size)]}
 if material!=null:
  row.merge({"albedo":_texture(material.albedo_texture),"normal":_texture(material.normal_texture),"roughness":_texture(material.roughness_texture),"ao":_texture(material.ao_texture),"metallic":_texture(material.metallic_texture),"normal_enabled":material.normal_enabled,"ao_enabled":material.ao_enabled,"uv_scale":_vec(material.uv1_scale),"uv_offset":_vec(material.uv1_offset),"uv_triplanar":material.uv1_triplanar,"uv_world_triplanar":material.uv1_world_triplanar,"albedo_color":material.albedo_color.to_html(true),"normal_scale":material.normal_scale,"roughness_scalar":material.roughness,"roughness_texture_channel":material.roughness_texture_channel,"ao_texture_channel":material.ao_texture_channel,"metallic_scalar":material.metallic,"texture_filter":material.texture_filter})
 return row
func _walk(n:Node,parent:Transform3D,relative:String):
 if n.get_script()!=null:errors.append("unexpected script "+relative);return
 if n is CollisionObject3D or n is AnimationPlayer or n is Light3D or n is Camera3D:errors.append("unexpected active node "+relative);return
 var t:=parent
 if n is Node3D:t=parent*n.transform
 if n is MeshInstance3D:
  var mesh:=n as MeshInstance3D
  if mesh.mesh==null:errors.append("missing mesh "+relative);return
  var slots:Array=[]
  for i:int in mesh.mesh.get_surface_count():slots.append(_surface(mesh,i,t))
  meshes.append({"relative_node":relative,"node_name":String(n.name),"actual_off_tree_asset_node":true,"visible":mesh.visible,"layers":mesh.layers,"cast_shadow":mesh.cast_shadow,"transform_basis":[_vec(t.basis.x),_vec(t.basis.y),_vec(t.basis.z)],"transform_origin":_vec(t.origin),"slots":slots})
 for child:Node in n.get_children():_walk(child,t,relative+"/"+String(child.name))
func run():
 if FileAccess.get_sha256(ASSET)!=PIN:errors.append("exact packed asset SHA mismatch")
 if not errors.is_empty():finish();return
 var pack:=ResourceLoader.load(ASSET,"PackedScene") as PackedScene
 if pack==null:errors.append("native PackedScene resource load failed");finish();return
 var instance:=pack.instantiate() as Node3D
 if instance==null:errors.append("native packed source instantiate failed");finish();return
 _walk(instance,Transform3D.IDENTITY,String(instance.name))
 instance.free()
 if meshes.is_empty():errors.append("no source meshes")
 finish()
func finish():
 print("R109_EXACT_NATIVE_HOUSE_ASSET "+JSON.stringify({"schema":"vc-r109-exact-native-packed-house-asset-introspection/1","pass":errors.is_empty(),"errors":errors,"source_sha256":PIN,"actual_meshes":meshes,"actual_unique_texture_resources":textures.size(),"source_native_world_scale_reference":WORLD_SCALE,"actual_off_tree_asset_only":true,"actual_game_startup":false,"actual_import":false,"actual_raster":false,"actual_paid_site":false}))
 quit(0 if errors.is_empty() else 1)
