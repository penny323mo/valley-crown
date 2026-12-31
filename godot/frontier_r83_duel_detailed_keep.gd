extends RefCounted
## Current exact 1v1 native keep presentation, not R51/Gateway art.
const Scope=preload("res://frontier_r62_duel_art_scope.gd")
const NativeKeep=preload("res://frontier_recovery_real_keep.gd")
const MaterialSource=preload("res://frontier_r67_duel_product_materials.gd")
const Asset="res://art/native-r76-title/tevy-castle-keep-lod1-standard.glb"
const AssetSHA="111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42"
const SOURCE_MIN=Vector3(-16.20000076,-0.05103232,-12.0993824)
const SOURCE_SIZE=Vector3(32.4000015,27.8517941,24.39950878)
const TRIANGLES=15600
const EXPECTED={"dark_l1":1260,"dressed_l1":6702,"iron_l1":84,"lead_l1":94,"stone_l1":7232,"wood_l1":228}
const DRESSED_FOLDER="res://art/native-r82-architecture/"
const DRESSED={
 "diff":{"file":"medieval_blocks_03_diff_2k.jpg.bin","bytes":3839924,"sha":"63cc2220ed9e72c8dda620474c10fc26657552c5309c77c114b5ac725edfb902","size":2048},
 "normal":{"file":"medieval_blocks_03_nor_gl_r82_1k.jpg.bin","bytes":1500627,"sha":"01b4627577ee7269a0ccc489fc21ab77fd43f1b72c01ba9c3a94ed3e2d676cf5","size":1024},
 "arm":{"file":"medieval_blocks_03_arm_r82_1k.jpg.bin","bytes":407000,"sha":"4c3cccfda22b631aaf484f2fdf0f06b3eab0a3842e7182e6908747b29373469a","size":1024}}
# Original matched 2K source auxiliaries, staged only after first actual
# opening. Reuse existing source diffuse, no new assets or R67 cache changes.
const FULL_AUX={"fort_wall_normal":{"path":"res://art/native-r70-hd/modular_fort_01_wall_nor_gl_2k.jpg.bin","bytes":4606374,"sha":"86fbbf2cbac7dd3975860ed6a7805d6fcaddaa214de5336821e36f67b36bec0f"},"fort_wall_arm":{"path":"res://art/native-r70-hd/modular_fort_01_wall_arm_2k.jpg.bin","bytes":3485850,"sha":"41b149fc7f1668a4e98d2bcd508c4fff445b64dc6a2681a7e61b5bb6fd9239de"},"dressed_normal":{"path":"res://art/native-r82-architecture/medieval_blocks_03_nor_gl_2k.jpg.bin","bytes":5073770,"sha":"16c8a4e4828752992725a57b2b69d32021f15dbc3548bced3f786a03e40cf5fe"},"dressed_arm":{"path":"res://art/native-r82-architecture/medieval_blocks_03_arm_2k.jpg.bin","bytes":2286192,"sha":"50b7486187a39cf92bdd27f2723b45d048458dae8eca20723f447bbfe7057b8c"},"wood_normal":{"path":"res://art/native-r80-paid-halls/medieval_wood_nor_gl_2k.jpg.bin","bytes":2928634,"sha":"499b784619a59b140155120a51e3b9ac24a88d8cc15fa186706b521f39f61a56"},"wood_arm":{"path":"res://art/native-r80-paid-halls/medieval_wood_arm_2k.jpg.bin","bytes":733544,"sha":"73732e3f545e7a3f1daf25b741a1262ce7d69f9326a87addb87b7f578bbb1bf2"}}
var full_aux:Dictionary={}
var full_aux_complete:=false
var full_aux_error:=""
var full_aux_frame:int=-1
var original:MeshInstance3D
var donor:Node3D
var original_mesh:Mesh
var original_pose:Transform3D
var old_bounds:AABB
var fitted_bounds:AABB
var original_layers:int=0
var original_shadow:int=0
var model_id:int=0
var sample_count:int=0
var old_triangles:int=0
var cache_key:=""
var fit_scale:float=0.
var attempted:=false
var reason:=""
var actual_roles:Dictionary={}
var bindings:Array[Dictionary]=[]
var dressed_textures:Dictionary={}
func reset():
 if is_instance_valid(original):
  original.layers=original_layers;original.cast_shadow=original_shadow
 if is_instance_valid(donor):donor.free()
 original=null;donor=null;original_mesh=null;attempted=false;reason=""
 model_id=0;sample_count=0;old_triangles=0;cache_key="";fit_scale=0.
 bindings.clear();actual_roles.clear();dressed_textures.clear()
 full_aux.clear();full_aux_complete=false;full_aux_error="";full_aux_frame=-1
func _fail(tree:Node,why:String)->bool:
 if is_instance_valid(tree):tree.free()
 reason=why
 return false
func _corners(b:AABB)->Array[Vector3]:
 var out:Array[Vector3]=[]
 for x:float in [b.position.x,b.end.x]:
  for y:float in [b.position.y,b.end.y]:
   for z:float in [b.position.z,b.end.z]:out.append(Vector3(x,y,z))
 return out
func _tris(mesh:Mesh,slot:int)->int:
 var a:Array=mesh.surface_get_arrays(slot)
 if a.is_empty() or a[Mesh.ARRAY_VERTEX]==null:return 0
 var count:int=a[Mesh.ARRAY_INDEX].size() if a[Mesh.ARRAY_INDEX]!=null and a[Mesh.ARRAY_INDEX].size()>0 else a[Mesh.ARRAY_VERTEX].size()
 return count/3 if count%3==0 else 0
func _full(v)->bool:
 if not Scope.active_view(v) or not v.stronghold_dev or v.sim.players[v.seat].team!=0 or v.sim.players[v.seat].hp<=0.:return false
 var p:Dictionary=v.sim.players[v.seat]
 var cells:Array=v.sim.civic_keep_footprint(v.seat)
 return cells.size()==81 and v.visible_now(p.keep) and v.sim._visible(v.seat,p.keep) and cells.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c))
func _inspect(tree:Node3D)->Dictionary:
 var meshes:Array=tree.find_children("*","MeshInstance3D",true,false)
 if tree is MeshInstance3D:meshes.push_front(tree)
 if meshes.size()!=8:return {}
 var roles:Dictionary={}
 var bounds:=AABB();var first:=true;var candidates:Array=[]
 for node:Node in tree.find_children("*","Node",true,false):
  if node is CollisionObject3D or node is AnimationPlayer or node is Camera3D or node is Light3D:return {}
 for m:MeshInstance3D in meshes:
  if m.mesh==null or m.mesh.get_surface_count()!=1:return {}
  var src:=m.get_active_material(0) as StandardMaterial3D
  if src==null or not EXPECTED.has(src.resource_name):return {}
  var n:int=_tris(m.mesh,0)
  if n<=0:return {}
  roles[src.resource_name]=int(roles.get(src.resource_name,0))+n
  var tr:Transform3D=tree.global_transform.affine_inverse()*m.global_transform
  for point:Vector3 in _corners(m.mesh.get_aabb()):
   var at:Vector3=tr*point
   if first:bounds=AABB(at,Vector3.ZERO);first=false
   else:bounds=bounds.expand(at)
  var role:String=src.resource_name
  if role in ["stone_l1","dressed_l1","wood_l1"]:
   var band:String="fort_wall" if role=="stone_l1" else ("dressed" if role=="dressed_l1" else "wood")
   var size:int=512 if role=="stone_l1" else (256 if role=="dressed_l1" else 128)
   if src.albedo_texture==null or src.normal_texture==null or src.albedo_texture.get_width()!=size or src.normal_texture.get_width()!=size:return {}
   if role=="wood_l1" and n not in [48,180]:return {}
   candidates.append({"mesh":m,"src":src,"role":role,"band":band,"old_size":size,"triangles":n})
 if roles!=EXPECTED or candidates.size()!=4 or bounds.position.distance_to(SOURCE_MIN)>.025 or bounds.size.distance_to(SOURCE_SIZE)>.035:return {}
 return {"bounds":bounds,"roles":roles,"candidates":candidates,"meshes":meshes}
func _texture(v,band:String,kind:String)->Texture2D:
 if band!="dressed":return v.duel_product_materials._texture(band+"_"+kind)
 if dressed_textures.has(kind):return dressed_textures[kind]
 var pin:Dictionary=DRESSED[kind]
 var path:String=DRESSED_FOLDER+pin.file
 var raw:=FileAccess.get_file_as_bytes(path)
 if raw.size()!=pin.bytes or FileAccess.get_sha256(path)!=pin.sha:return null
 var image:=Image.new()
 if image.load_jpg_from_buffer(raw)!=OK or image.get_width()!=pin.size or image.get_height()!=pin.size:return null
 if image.generate_mipmaps(kind=="normal")!=OK:return null
 var tex:=ImageTexture.create_from_image(image)
 if tex==null or tex.get_width()!=pin.size or tex.get_height()!=pin.size:return null
 tex.resource_name="R83 exact dressed "+kind+" "+pin.sha
 dressed_textures[kind]=tex
 return tex
func _r146_uv_repeats(node:MeshInstance3D,slot:int)->float:
 var a:Array=node.mesh.surface_get_arrays(slot)
 var positions:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
 var uv=a[Mesh.ARRAY_TEX_UV]
 var ids=a[Mesh.ARRAY_INDEX]
 if uv==null or ids==null or uv.size()!=positions.size() or ids.size()%3!=0:return -1.
 var surface_area:=0.
 var uv_area:=0.
 for k:int in range(0,ids.size(),3):
  var i0:int=ids[k];var i1:int=ids[k+1];var i2:int=ids[k+2]
  var e1:Vector3=node.global_transform.basis*(positions[i1]-positions[i0])
  var e2:Vector3=node.global_transform.basis*(positions[i2]-positions[i0])
  var area:float=e1.cross(e2).length()*.5
  if area<=.0000001:continue
  var u:Vector2=uv[i1]-uv[i0];var v:Vector2=uv[i2]-uv[i0]
  surface_area+=area;uv_area+=absf(u.cross(v))*.5
 if surface_area<=0. or uv_area<=0.:return -1.
 return sqrt(uv_area/surface_area)

func _active()->bool:
 return is_instance_valid(original) and is_instance_valid(donor) and donor.visible and original.layers==0
func _display(active:bool):
 if not is_instance_valid(original) or not is_instance_valid(donor):return
 original.layers=0 if active else original_layers
 original.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if active else original_shadow
 donor.visible=active
func refresh(v):
 if not _full(v):
  if _active():_display(false)
  return
 if is_instance_valid(donor):
  if v.sim.get_instance_id()!=model_id or not is_instance_valid(original) or original.mesh!=original_mesh or not original.global_transform.is_equal_approx(original_pose) or not original.is_visible_in_tree():
   _display(false);return
  if not _active():_display(true)
  _full_aux_tick(v)
  return
 if attempted or not v.keep_views.has(v.seat):return
 var holder:Node3D=v.keep_views[v.seat]
 var old:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
 if not is_instance_valid(old) or old.mesh==null or not old.is_visible_in_tree():return
 attempted=true
 # Real R80 factory cache identity, not R51 Gateway/civic_full.
 for k:Variant in NativeKeep.meshes:
  if str(k).begins_with("0:compound") and is_same(NativeKeep.meshes[k],old.mesh):
   cache_key=str(k);break
 if cache_key.is_empty() or old.mesh.get_surface_count()<7 or old.layers==0 or old.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
  _fail(null,"actual original Warden compound query/cache unavailable");return
 old_bounds=old.mesh.get_aabb()
 for slot:int in old.mesh.get_surface_count():old_triangles+=_tris(old.mesh,slot)
 if old_bounds.size.x<=0. or old_bounds.size.y<=0. or old_bounds.size.z<=0. or old_triangles<=0:
  _fail(null,"actual native old query bounds/triangles unavailable");return
 var p:Dictionary=v.sim.players[v.seat]
 var facing:Vector3=old.global_transform.basis.z.normalized()
 var entry:Vector3=v.where(p.entry)-v.where(p.keep)
 if entry.length()<v.CELL or facing.dot(entry.normalized())<.96:
  _fail(null,"old actual entrance axis mismatch");return
 if not ResourceLoader.exists(Asset,"PackedScene"):_fail(null,"licensed donor not imported");return
 var pack:=ResourceLoader.load(Asset,"PackedScene") as PackedScene
 var tree:=pack.instantiate() as Node3D if pack!=null else null
 if tree==null:_fail(null,"licensed donor unavailable");return
 tree.name="R83ActualDuelWardenKeep";tree.hide();old.add_child(tree);tree.transform=Transform3D.IDENTITY
 var info:=_inspect(tree)
 if info.is_empty():_fail(tree,"actual donor role or geometry mismatch");return
 var box:AABB=info.bounds
 var factor:float=.985*minf(old_bounds.size.x/box.size.x,minf(old_bounds.size.y/box.size.y,old_bounds.size.z/box.size.z))
 if factor<=0. or not is_finite(factor):_fail(tree,"uniform exact native fit failed");return
 var center:=Vector3(box.get_center().x,box.position.y,box.get_center().z)
 var anchor:=Vector3(old_bounds.get_center().x,old_bounds.position.y,old_bounds.get_center().z)
 tree.transform=Transform3D(Basis.from_scale(Vector3.ONE*factor),anchor-center*factor)
 var fitted:=AABB();var first:=true
 for point:Vector3 in _corners(box):
  var local:Vector3=tree.transform*point
  if first:fitted=AABB(local,Vector3.ZERO);first=false
  else:fitted=fitted.expand(local)
 if not old_bounds.grow(.0002).encloses(fitted):_fail(tree,"donor exceeds original native query volume");return
 var footprint:Array=v.sim.civic_keep_footprint(v.seat)
 var samples:int=0
 # Exact square, entire rectangle in currently authorized occupied cells.
 for ix:int in range(ceili(fitted.size.x/.20)+1):
  for iz:int in range(ceili(fitted.size.z/.20)+1):
   var local:=Vector3(minf(fitted.position.x+ix*.20,fitted.end.x),fitted.position.y,minf(fitted.position.z+iz*.20,fitted.end.z))
   var world:Vector3=old.to_global(local)
   var cell:Vector2i=v.cell_at(world)
   if cell not in footprint or not v.visible_now(cell) or not v.sim._visible(v.seat,cell) or world.y<v.where(p.keep).y-.025:
    _fail(tree,"donor leaves real current occupied native keep footprint/ground");return
   samples+=1
 var accepted:Array[Dictionary]=[]
 for row:Dictionary in info.candidates:
  var band:String=row.band
  var diffuse:=_texture(v,band,"diff");var normal:=_texture(v,band,"normal");var arm:=_texture(v,band,"arm")
  if diffuse==null or normal==null or arm==null:_fail(tree,"exact HD texture unavailable "+band);return
  var m:=row.src.duplicate() as StandardMaterial3D
  if m==null:_fail(tree,"material clone unavailable");return
  m.albedo_texture=diffuse;m.normal_texture=normal;m.normal_enabled=true
  m.roughness_texture=arm;m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
  m.ao_enabled=true;m.ao_texture=arm;m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
  m.metallic=0.;m.metallic_texture=null;m.roughness=.95
  if band=="fort_wall":
   m.normal_scale=.27;m.uv1_triplanar=true;m.uv1_world_triplanar=true;m.uv1_scale=Vector3.ONE*.8
  elif band=="dressed":m.normal_scale=.40 # retain authored ashlar UV
  else:m.normal_scale=.35;m.albedo_color*=Color(.91,.85,.75) # preserve timber orientation
  m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
  # R131 four-player actual source uses native measured visible UV
  # repeats, not stretching the donor meshes. Apply only on the same
  # authored material roles and exact repeat interval at actual fit.
  var repeat:float=-1.
  var uv_factor:float=1.
  if band in ["dressed","wood"] and not row.src.uv1_triplanar and row.src.uv1_scale.is_equal_approx(Vector3.ONE):
   repeat=_r146_uv_repeats(row.mesh,0)
   if band=="dressed" and repeat>=4.0 and repeat<=4.8:uv_factor=.20
   elif band=="wood" and repeat>=8.3 and repeat<=9.4:uv_factor=.18
   if uv_factor<1.:m.uv1_scale=Vector3(uv_factor,uv_factor,1.)
  row.mesh.set_surface_override_material(0,m)
  if row.mesh.get_active_material(0)!=m:_fail(tree,"actual surface binding rejected");return
  accepted.append({"mesh":row.mesh,"mat":m,"band":band,"role":row.role,"old_size":row.old_size,"triangles":row.triangles,"r146_native_uv_repeats":repeat,"r146_uv_factor":uv_factor,"r146_actual_uv_scale":m.uv1_scale})
 # Keep original query visible as a node with original mesh and transform.
 # Precinct.ray_hit and occludes_anchor use original mesh AABB, not layers.
 original=old;donor=tree;original_mesh=old.mesh;original_pose=old.global_transform
 original_layers=old.layers;original_shadow=old.cast_shadow
 for mesh:MeshInstance3D in info.meshes:
  mesh.layers=original_layers;mesh.cast_shadow=original_shadow
 for row:Dictionary in accepted:
  row["original_mesh"]=row.mesh.mesh;row["original_pose"]=row.mesh.global_transform
 fitted_bounds=fitted;fit_scale=factor;sample_count=samples;actual_roles=info.roles;bindings=accepted;model_id=v.sim.get_instance_id()
 _display(true)
 reason=""
func _expected_aux(v,band:String,kind:String)->Texture2D:
 if full_aux_complete:return full_aux.get(band+"_"+kind)
 return dressed_textures.get(kind) if band=="dressed" else v.duel_product_materials.textures.get(band+"_"+kind)

func _full_aux_tick(v):
 if full_aux_complete or not full_aux_error.is_empty() or v.sim.ticks<40 or bindings.size()!=4:return
 if not _active() or not donor.is_visible_in_tree() or v.camera.is_position_behind(donor.global_position) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(donor.global_position)):return
 var frame:int=Engine.get_process_frames()
 if frame==full_aux_frame:return
 full_aux_frame=frame
 for key:String in FULL_AUX:
  if full_aux.has(key):continue
  var pin:Dictionary=FULL_AUX[key]
  var bytes:=FileAccess.get_file_as_bytes(pin.path)
  var image:=Image.new()
  if bytes.size()!=pin.bytes or FileAccess.get_sha256(pin.path)!=pin.sha or image.load_jpg_from_buffer(bytes)!=OK or image.get_size()!=Vector2i(2048,2048) or image.generate_mipmaps(key.ends_with("_normal"))!=OK:
   full_aux.clear();full_aux_error="exact original 2K source unavailable "+key;return
  var texture:=ImageTexture.create_from_image(image)
  if texture==null or texture.get_size()!=Vector2(2048,2048):
   full_aux.clear();full_aux_error="original 2K upload held "+key;return
  texture.resource_name="R83 exact original 2K "+key+" "+str(pin.sha)
  full_aux[key]=texture
  return
 # Prevalidate all original owned material slots before any live assignment.
 # The old complete presentation survives any unavailable source or mismatch.
 for row:Dictionary in bindings:
  var n:MeshInstance3D=row.mesh
  var m:StandardMaterial3D=row.mat
  var band:String=row.band
  var old_n:Texture2D=_expected_aux(v,band,"normal")
  var old_a:Texture2D=_expected_aux(v,band,"arm")
  var d:Texture2D=dressed_textures.get("diff") if band=="dressed" else v.duel_product_materials.textures.get(band+"_diff")
  if not is_instance_valid(n) or not n.is_visible_in_tree() or n.layers!=original_layers or n.get_active_material(0)!=m or n.mesh!=row.original_mesh or not n.global_transform.is_equal_approx(row.original_pose) or n.cast_shadow!=original_shadow or d==null or m.albedo_texture!=d or old_n==null or old_a==null or m.normal_texture!=old_n or m.ao_texture!=old_a or m.roughness_texture!=old_a or old_n.get_size()!=Vector2(1024,1024) or old_a.get_size()!=Vector2(1024,1024):
   full_aux.clear();full_aux_error="actual original owned material mismatch";return
 # Atomic visible update: material objects already belong only to this donor.
 for row:Dictionary in bindings:
  var m:StandardMaterial3D=row.mat
  var band:String=row.band
  m.normal_texture=full_aux[band+"_normal"];m.roughness_texture=full_aux[band+"_arm"];m.ao_texture=m.roughness_texture
 full_aux_complete=true

func receipt(v)->Dictionary:
 var current:bool=_full(v) and _active() and v.sim.get_instance_id()==model_id and original.is_visible_in_tree() and donor.is_visible_in_tree() and original.mesh==original_mesh and original.global_transform.is_equal_approx(original_pose) and old_bounds.grow(.0002).encloses(fitted_bounds)
 var roles:Array=[]
 if current:
  for row:Dictionary in bindings:
   var m:StandardMaterial3D=row.mat
   var band:String=row.band
   var d:Texture2D=dressed_textures.get("diff") if band=="dressed" else v.duel_product_materials.textures.get(band+"_diff")
   var n:Texture2D=_expected_aux(v,band,"normal")
   var a:Texture2D=_expected_aux(v,band,"arm")
   if is_instance_valid(row.mesh) and row.mesh.is_visible_in_tree() and row.mesh.layers==original_layers and row.mesh.get_active_material(0)==m and d!=null and n!=null and a!=null and m.albedo_texture==d and m.normal_texture==n and m.ao_texture==a and m.roughness_texture==a:
    var sha:String=DRESSED.diff.sha if band=="dressed" else MaterialSource.PINS[band+"_diff"].sha
    roles.append({"role":row.role,"triangles":row.triangles,"old_diffuse_pixels":row.old_size,"diffuse_pixels":d.get_width(),"normal_pixels":n.get_width(),"arm_pixels":a.get_width(),"diffuse_sha256":sha,"r146_native_uv_repeats_before":row.r146_native_uv_repeats if row.r146_native_uv_repeats>=0. else null,"r146_native_uv_repeats_after":row.r146_native_uv_repeats*row.r146_uv_factor if row.r146_native_uv_repeats>=0. else null,"r146_actual_uv_scale_bound":row.r146_uv_factor<1. and m.uv1_scale.is_equal_approx(row.r146_actual_uv_scale)})
 return {"schema":"vc-r83-duel-native-detailed-keep/1","actual_visible_detail":current and roles.size()==4,"source_asset":Asset if current else null,"source_asset_sha256":AssetSHA if current else null,"source_triangles":TRIANGLES if current else 0,"actual_mesh_roles":actual_roles if current else {},"actual_materials":roles,"old_query_cache":cache_key,"old_query_triangles":old_triangles,"old_query_bounds":[old_bounds.position.x,old_bounds.position.y,old_bounds.position.z,old_bounds.size.x,old_bounds.size.y,old_bounds.size.z],"fitted_bounds":[fitted_bounds.position.x,fitted_bounds.position.y,fitted_bounds.position.z,fitted_bounds.size.x,fitted_bounds.size.y,fitted_bounds.size.z] if current else [],"fit_scale":fit_scale,"actual_current_occupied_samples":sample_count if current else 0,"original_query_retained":current,"binding_error":reason,"original_2k_aux_current":current and roles.size()==4 and full_aux_complete,"original_2k_aux_sources":FULL_AUX if current and roles.size()==4 and full_aux_complete else {},"original_2k_aux_error":full_aux_error,"actual_raster_verified":false,"phone_verified":false}
