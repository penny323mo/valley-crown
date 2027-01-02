extends RefCounted
## Exact original native 4P ground photo + current own Warden stone only.
## Never mutate masks, map, native authority, camera, meshes, UVs, fog, input.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const StoneForecourt=preload("res://frontier_realm_stone_forecourt.gd")
const FOLDER="res://art/native-r70-hd/"
const TERRAIN="res://frontier_v15_civic_crossroads_product_terrain.gd"
const BASE_SHADER="51d515c373a1611d0a3faeed94d26e6fbd682d1d2202b0a3dc94573dd588ec85"
const FORECOURT_SHADER="e6ab7d4922d3af6c2890f1fc7b45c0682461946600c0be3040f61fc61edefef7"
const OLD_MEADOW="res://art/civic/meadow_photo.jpg"
const OLD_TRACK="res://art/civic/track_photo.jpg"
const PINS:Dictionary={"meadow_diff":{"file":"leafy_grass_diff_2k.jpg.bin","bytes":4766204,"sha":"8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113","size":2048,"png":false},"earth_diff":{"file":"grass_path_2_diff_2k.jpg.bin","bytes":2788295,"sha":"e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79","size":2048,"png":false},"fort_wall_diff":{"file":"modular_fort_01_wall_diff_2k.jpg.bin","bytes":3768092,"sha":"de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041","size":2048,"png":false},"fort_wall_normal":{"file":"modular_fort_01_wall_nor_gl_derived_1k.png.bin","bytes":2132786,"sha":"080194537d44e4a262f95483ee2cf4914c7b6da99859021b318a4d98ce2f13c2","size":1024,"png":true},"fort_wall_arm":{"file":"modular_fort_01_wall_arm_derived_1k.png.bin","bytes":1711038,"sha":"b111d00447fb85811441d0c573a1c8df261f8c574f5b99984f92a017b0ebf3fe","size":1024,"png":true}}
var textures:Dictionary={}
var bound_ground:Array[ShaderMaterial]=[]
var ground_error:=""
var keep_error:=""
var keep_attempted:=false
var bound_keep:Array[Dictionary]=[]
var model_id:=0

func reset():
 textures.clear();bound_ground.clear();bound_keep.clear()
 ground_error="";keep_error="";keep_attempted=false;model_id=0

func exact_texture(role:String)->Texture2D:
 if textures.has(role):return textures[role]
 var pin:Dictionary=PINS[role];var path:String=FOLDER+pin.file
 var raw:=FileAccess.get_file_as_bytes(path)
 if raw.size()!=pin.bytes:return null
 var hash_ctx:=HashingContext.new();hash_ctx.start(HashingContext.HASH_SHA256);hash_ctx.update(raw)
 if hash_ctx.finish().hex_encode()!=pin.sha:return null
 var image:=Image.new()
 var decoded:Error=image.load_png_from_buffer(raw) if pin.png else image.load_jpg_from_buffer(raw)
 if decoded!=OK or image.get_width()!=pin.size or image.get_height()!=pin.size:return null
 # Exact decode is complete; do not retain encoded bytes across mip/upload.
 raw.clear()
 if image.generate_mipmaps(role.ends_with("_normal"))!=OK:return null
 var result:=ImageTexture.create_from_image(image)
 if result==null or result.get_width()!=pin.size or result.get_height()!=pin.size:return null
 result.resource_name="R70 exact "+role+" "+str(pin.sha)
 textures[role]=result
 return result

# During rebuild the new typed bot is not yet installed; the exact native
# model/scene and real 257² map/terrain bindings are already available.
func bind_ground(v)->bool:
 reset()
 if not Scope.scene(v) or not Scope.model(v.sim) or not v.lab_ready or v.lab_count!=4 or not v.lab_wide or v.staff_overview or v.seat!=0:return false
 model_id=v.sim.get_instance_id()
 var terrain=v.terrain_art
 if terrain==null or terrain.get_script().resource_path!=TERRAIN or terrain.layout!=v.sim.map or terrain.visibility!=v.sight_texture or not terrain.realm_meadow_photo_enabled or not terrain.paid_court_enabled or not terrain.worn_route_profile_enabled:
  ground_error="exact native terrain/source unavailable";return false
 var old_meadow:Texture2D=terrain.meadow_photo;var old_track:Texture2D=terrain.track_photo
 if old_meadow==null or old_track==null or old_meadow.resource_path!=OLD_MEADOW or old_track.resource_path!=OLD_TRACK:
  ground_error="original photo paths mismatch";return false
 var land:=v.world.find_child("ContinuousLandscape",true,false) as MeshInstance3D
 if land==null or not land.material_override is ShaderMaterial:
  ground_error="missing actual native surface";return false
 var material:=land.material_override as ShaderMaterial
 if material.shader==null or material.shader.code.sha256_text()!=BASE_SHADER or material not in terrain.art_materials:
  ground_error="actual native base shader mismatch";return false
 var targets:Array[ShaderMaterial]=[]
 for m:ShaderMaterial in terrain.art_materials:
  if m.get_shader_parameter("meadow_photo")==old_meadow and m.get_shader_parameter("track_photo")==old_track:
   if m.shader==null or m.shader.code.sha256_text()!=BASE_SHADER or m.get_shader_parameter("water") or m.get_shader_parameter("decor"):
    ground_error="unadmitted photo surface";return false
   targets.append(m)
 if targets.size()!=1 or targets[0]!=material:
  ground_error="exact one real ground photo surface required";return false
 # Preserve current actual mask bindings and source dimensions. No CPU image
 # download of fog or map data, only exact Texture2D identities.
 if material.get_shader_parameter("sight_cells")!=v.sight_texture or material.get_shader_parameter("civic_atlas")!=terrain.civic_atlas.atlas or material.get_shader_parameter("civic_legal")!=terrain.civic_atlas.legal_mask or material.get_shader_parameter("mature_road_atlas")!=terrain.civic_atlas.mature_atlas or material.get_shader_parameter("projected_wheel_atlas")!=terrain.civic_atlas.projected_wheel_atlas or material.get_shader_parameter("paid_court_authority")!=terrain.paid_court_authority or material.get_shader_parameter("paid_court_atlas")!=terrain.paid_court_atlas:
  ground_error="exact 257-cell native masks missing";return false
 if v.sight_texture.get_width()!=257 or v.sight_texture.get_height()!=257:
  ground_error="actual sight resolution mismatch";return false
 var meadow:=exact_texture("meadow_diff");var track:=exact_texture("earth_diff")
 if meadow==null or track==null:
  ground_error="original 2K source bytes/decode mismatch";return false
 for m:ShaderMaterial in targets:
  m.set_shader_parameter("meadow_photo",meadow);m.set_shader_parameter("track_photo",track)
  if m.get_shader_parameter("meadow_photo")!=meadow or m.get_shader_parameter("track_photo")!=track:
   m.set_shader_parameter("meadow_photo",old_meadow);m.set_shader_parameter("track_photo",old_track)
   ground_error="actual new photo bindings differ";return false
 terrain.meadow_photo=meadow;terrain.track_photo=track
 bound_ground=targets
 return true

static func real_stone(old:Material,role:String)->bool:
 if not old is StandardMaterial3D or role not in ["Stone","Castle_Stone"]:return false
 var m:=old as StandardMaterial3D
 return m.albedo_texture!=null and m.albedo_texture.resource_path==StoneForecourt.WALL_DIFF and m.normal_texture!=null and m.normal_texture.resource_path==StoneForecourt.WALL_NORMAL and m.roughness_texture!=null and m.roughness_texture.resource_path==StoneForecourt.WALL_ARM and m.ao_texture==m.roughness_texture and m.normal_enabled and m.ao_enabled and m.uv1_world_triplanar and m.uv1_triplanar and m.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN and m.ao_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_RED

func bind_own_keep(v)->bool:
 if not Scope.active_view(v) or v.sim.get_instance_id()!=model_id:return false
 if keep_attempted:return not bound_keep.is_empty()
 var player:Dictionary=v.sim.players[v.seat]
 if player.team!=0 or player.hp<=0. or not v.keep_views.has(v.seat):return false
 var footprint:Array=v.sim.civic_keep_footprint(v.seat)
 if footprint.is_empty() or not footprint.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c)):return false
 var holder:Node3D=v.keep_views[v.seat]
 var castle:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
 if not is_instance_valid(castle) or not castle.is_visible_in_tree() or castle.mesh==null:return false
 keep_attempted=true
 var surface_ids:Array[int]=[]
 for i in castle.mesh.get_surface_count():
  var src:Material=castle.mesh.surface_get_material(i)
  if src!=null and src.resource_name in ["Stone","Castle_Stone"]:
   if not real_stone(castle.get_active_material(i),src.resource_name):
    keep_error="actual structural stone material not exact";return false
   surface_ids.append(i)
 if surface_ids.is_empty() or surface_ids[0]!=0:
  keep_error="actual central structural stone slot absent";return false
 var diffuse:=exact_texture("fort_wall_diff");var normal:=exact_texture("fort_wall_normal");var arm:=exact_texture("fort_wall_arm")
 if diffuse==null or normal==null or arm==null:
  keep_error="exact 2K/1K stone source missing";return false
 var staged:Array[Dictionary]=[]
 for i in surface_ids:
  var old:=castle.get_active_material(i) as StandardMaterial3D
  var clone:=old.duplicate() as StandardMaterial3D
  if clone==null:return false
  # Preserve triplanar projection, tint, normal strength, channels,
  # scalar roughness/metallicity, shadow/contact, all geometry and source fit.
  clone.albedo_texture=diffuse;clone.normal_texture=normal
  clone.roughness_texture=arm;clone.ao_texture=arm
  clone.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
  staged.append({"mesh":castle,"slot":i,"role":castle.mesh.surface_get_material(i).resource_name,"original_override":castle.get_surface_override_material(i),"material":clone})
 for row:Dictionary in staged:castle.set_surface_override_material(row.slot,row.material)
 for row:Dictionary in staged:
  if castle.get_active_material(row.slot)!=row.material:
   for prior:Dictionary in staged:castle.set_surface_override_material(prior.slot,prior.original_override)
   keep_error="actual native stone binding mismatch";return false
 bound_keep=staged
 return true

func receipt(v)->Dictionary:
 var ground_now:=false
 if Scope.active_view(v) and v.sim.get_instance_id()==model_id and bound_ground.size()==1 and textures.has("meadow_diff") and textures.has("earth_diff"):
  var mat:ShaderMaterial=bound_ground[0]
  ground_now=mat!=null and mat.shader!=null and mat.shader.code.sha256_text() in [BASE_SHADER,FORECOURT_SHADER] and mat.get_shader_parameter("meadow_photo")==textures.meadow_diff and mat.get_shader_parameter("track_photo")==textures.earth_diff and mat.get_shader_parameter("sight_cells")==v.sight_texture
 var rows:Array=[]
 if Scope.active_view(v) and v.sim.get_instance_id()==model_id and v.sim.players[v.seat].hp>0.:
  for row:Dictionary in bound_keep:
   var m:StandardMaterial3D=row.material
   if is_instance_valid(row.mesh) and row.mesh.is_visible_in_tree() and row.mesh.get_active_material(row.slot)==m and m.albedo_texture==textures.fort_wall_diff and m.normal_texture==textures.fort_wall_normal and m.roughness_texture==textures.fort_wall_arm and m.ao_texture==textures.fort_wall_arm:
    rows.append({"slot":row.slot,"role":row.role,"diffuse_pixels":2048,"normal_pixels":1024,"arm_pixels":1024,"diffuse_sha256":PINS.fort_wall_diff.sha,"normal_sha256":PINS.fort_wall_normal.sha,"arm_sha256":PINS.fort_wall_arm.sha})
 return {"schema":"vc-r70-native-four-hd-bindings/1","native_ground_actual_bound":ground_now,"ground_source_pixels":[2048,2048] if ground_now else [],"ground_source_sha256":[PINS.meadow_diff.sha,PINS.earth_diff.sha] if ground_now else [],"ground_error":ground_error,"actual_own_warden_structural_slots":rows,"keep_error":keep_error,"actual_raster_verified":false,"phone_verified":false}
