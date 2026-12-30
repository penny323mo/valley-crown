extends RefCounted
## Exact current native 2P product art; actual source texture loading only.
## Native fog shader/footprint/queue/cost/map and touch model remain unchanged.
const Scope=preload("res://frontier_r62_duel_art_scope.gd")
const Town=preload("res://frontier_stronghold_town_art.gd")
const Prior=preload("res://frontier_realm_warden_house_art.gd")
const DONOR="res://art/settlement/guarded-half-timbered-house-mobile.glb"
const OLD_WARDEN="res://art/settlement/cottage.glb"
const OLD_ASSET_ROOT="res://art/civic/"
const R122_SHARED_SOURCE_PATHS={"grass_path_2_diff_2k.jpg.bin":"res://art/native-r70-hd/grass_path_2_diff_2k.jpg.bin","grass_path_2_nor_gl_2k.jpg.bin":"res://art/native-r82-environment/grass_path_2_nor_gl_2k.jpg.bin","leafy_grass_diff_2k.jpg.bin":"res://art/native-r70-hd/leafy_grass_diff_2k.jpg.bin","leafy_grass_nor_gl_2k.jpg.bin":"res://art/native-r82-environment/leafy_grass_nor_gl_2k.jpg.bin","medieval_wood_arm_r66_1k.jpg.bin":"res://art/native-r80-paid-halls/medieval_wood_arm_r66_1k.jpg.bin","medieval_wood_diff_2k.jpg.bin":"res://art/native-r80-paid-halls/medieval_wood_diff_2k.jpg.bin","medieval_wood_nor_gl_r66_1k.jpg.bin":"res://art/native-r80-paid-halls/medieval_wood_nor_gl_r66_1k.jpg.bin","modular_fort_01_wall_arm_derived_1k.png.bin":"res://art/native-r70-hd/modular_fort_01_wall_arm_derived_1k.png.bin","modular_fort_01_wall_diff_2k.jpg.bin":"res://art/native-r70-hd/modular_fort_01_wall_diff_2k.jpg.bin","modular_fort_01_wall_nor_gl_derived_1k.png.bin":"res://art/native-r70-hd/modular_fort_01_wall_nor_gl_derived_1k.png.bin"}
const HOUSE="R67AuthenticPaidHouse"
const WORLD_SCALE=Vector3(.30,.28,.28)
const SOURCE_MIN_Y=-.000287
const PINS:Dictionary={"meadow_normal":{"name":"leafy_grass_nor_gl_2k.jpg","sha":"df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45","bytes":6047262,"size":2048},"earth_normal":{"name":"grass_path_2_nor_gl_2k.jpg","sha":"e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e","bytes":2506245,"size":2048},"meadow_diff":{"name":"leafy_grass_diff_2k.jpg","sha":"8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113","bytes":4766204,"size":2048},"earth_diff":{"name":"grass_path_2_diff_2k.jpg","sha":"e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79","bytes":2788295,"size":2048},"fort_wall_diff":{"name":"modular_fort_01_wall_diff_2k.jpg","sha":"de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041","bytes":3768092,"size":2048},"fort_wall_normal":{"name":"modular_fort_01_wall_nor_gl_derived_1k.png","sha":"080194537d44e4a262f95483ee2cf4914c7b6da99859021b318a4d98ce2f13c2","bytes":2132786,"size":1024},"fort_wall_arm":{"name":"modular_fort_01_wall_arm_derived_1k.png","sha":"b111d00447fb85811441d0c573a1c8df261f8c574f5b99984f92a017b0ebf3fe","bytes":1711038,"size":1024},"wood_diff":{"name":"medieval_wood_diff_2k.jpg","sha":"90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413","bytes":3034644,"size":2048},"wood_normal":{"name":"medieval_wood_nor_gl_r66_1k.jpg","sha":"2e030a3d124249ba6e5a9f7bd4b44c59dd612e33502597dbb5452cfb3e1d9d99","bytes":911787,"size":1024},"wood_arm":{"name":"medieval_wood_arm_r66_1k.jpg","sha":"24c4fe3f0089cc554763e730ba74dd859708524d2fb5fdc7ed6b5b8f67c55095","bytes":569729,"size":1024}}
var textures:Dictionary={}
var ground_bound:bool=false
var ground_attempted:bool=false
var ground_error:String=""
var ground_normal_error:String=""
var house_attempted:Dictionary={}
var house_error:Dictionary={}
var house_packed:PackedScene
func reset()->void:
	textures.clear()
	ground_bound=false
	ground_attempted=false
	ground_error=""
	ground_normal_error=""
	house_attempted.clear()
	house_error.clear()
	house_packed=null
func _texture(role:String)->Texture2D:
	if textures.has(role):return textures[role]
	var pin:Dictionary=PINS[role]
	var path:String=R122_SHARED_SOURCE_PATHS.get(pin.name+".bin","")
	if path.is_empty():return null # exact original raw transport, bypass imported texture conversion
	var raw:PackedByteArray=FileAccess.get_file_as_bytes(path)
	if raw.size()!=pin.bytes or FileAccess.get_sha256(path)!=pin.sha:return null
	var image:=Image.new()
	var result:Error=image.load_png_from_buffer(raw) if String(pin.name).ends_with(".png") else image.load_jpg_from_buffer(raw)
	if result!=OK or image.get_width()!=pin.size or image.get_height()!=pin.size:return null
	if image.generate_mipmaps(role.ends_with("_normal"))!=OK:return null
	var texture:=ImageTexture.create_from_image(image)
	if texture==null or texture.get_width()!=pin.size or texture.get_height()!=pin.size:return null
	texture.resource_name="R67 pinned "+role+" "+str(pin.sha)
	textures[role]=texture
	return texture
func _ground(v)->void:
	if ground_bound or ground_attempted:return
	if not Scope.active_view(v) or not is_instance_valid(v.product_landscape) or v.terrain_art==null:return
	var mat:ShaderMaterial=v.product_landscape.material as ShaderMaterial
	if mat==null or mat.shader==null or mat.shader.code.sha256_text()!="9587b1a3e817fedb4e0620794a950ed9bd70180b27c6e15b2c562a7b18b78930":return
	ground_attempted=true
	var meadow:Texture2D=_texture("meadow_diff")
	var earth:Texture2D=_texture("earth_diff")
	if meadow==null or earth==null:
		ground_error="official 2K ground source unavailable or mismatch";return
	var old_meadow:Texture2D=v.terrain_art.meadow_photo
	var old_track:Texture2D=v.terrain_art.track_photo
	if old_meadow==null or old_track==null or old_meadow.resource_path!=OLD_ASSET_ROOT+"meadow_photo.jpg" or old_track.resource_path!=OLD_ASSET_ROOT+"track_photo.jpg":
		ground_error="exact native original ground photo identity required";return
	if mat.get_shader_parameter("meadow_photo")!=old_meadow or mat.get_shader_parameter("track_photo")!=old_track:
		ground_error="actual shader does not use original ground bindings";return
	# Swap only matching same-source RGB photo inputs, retaining original
	# shader, UV, geometry, active masks, surface normals and road detail.
	for material:ShaderMaterial in v.terrain_art.art_materials:
		if material.get_shader_parameter("meadow_photo")==old_meadow and material.get_shader_parameter("track_photo")==old_track:
			material.set_shader_parameter("meadow_photo",meadow)
			material.set_shader_parameter("track_photo",earth)
	v.terrain_art.meadow_photo=meadow
	v.terrain_art.track_photo=earth
	ground_bound=mat.get_shader_parameter("meadow_photo")==meadow and mat.get_shader_parameter("track_photo")==earth
	if not ground_bound:ground_error="native ground binding readback"
	if ground_bound:
		var meadow_normal:Texture2D=_texture("meadow_normal")
		var earth_normal:Texture2D=_texture("earth_normal")
		if meadow_normal==null or earth_normal==null:ground_normal_error="official original 2K normals unavailable";return
		mat.set_shader_parameter("r93_meadow_normal",meadow_normal)
		mat.set_shader_parameter("r93_track_normal",earth_normal)
		if mat.get_shader_parameter("r93_meadow_normal")!=meadow_normal or mat.get_shader_parameter("r93_track_normal")!=earth_normal:
			ground_normal_error="actual shader normal binding readback";return
		mat.set_shader_parameter("r93_ground_photo_relief",true)
func _material(m:StandardMaterial3D,band:String)->StandardMaterial3D:
	var diffuse:Texture2D=_texture(band+"_diff")
	var normal:Texture2D=_texture(band+"_normal")
	var arm:Texture2D=_texture(band+"_arm")
	if diffuse==null or normal==null or arm==null:return null
	var r:=m.duplicate() as StandardMaterial3D
	r.albedo_texture=diffuse
	r.normal_enabled=true;r.normal_texture=normal;r.normal_scale=.30
	r.roughness=1.;r.roughness_texture=arm;r.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	r.ao_enabled=true;r.ao_texture=arm;r.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	r.metallic=0.
	r.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	# Preserve authored UVs, orientation, geometry and material tint.
	return r
func _eligible(v,site:Dictionary,holder:Node3D)->bool:
	if not holder.visible or not site.done or site.get("hp",0.)<=0. or site.get("ruined",false) or site.get("legacy_pad",false):return false
	var cells:Array=v.sim.site_footprint("housing",site.pos,false)
	return cells.size()==9 and cells.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c))
func _bind_house(v,id:int,site:Dictionary,holder:Node3D)->Node3D:
	var prior:=holder.get_node_or_null("StrongholdHouseBody") as Node3D
	if prior==null or prior.scene_file_path not in [Prior.ASSET,OLD_WARDEN] or not holder.scale.is_equal_approx(Vector3.ONE*.78):
		house_error[id]="unadmitted prior Warden house body";return null
	if house_packed==null:house_packed=load(DONOR) as PackedScene
	if house_packed==null:
		house_error[id]="exact existing licensed donor unavailable";return null
	var old:Array=Town.meshes(holder).duplicate()
	if old.is_empty():
		house_error[id]="old native house body absent";return null
	var art:=house_packed.instantiate() as Node3D
	if art==null:return null
	art.name=HOUSE;art.scale=WORLD_SCALE/holder.scale
	art.position.y=-SOURCE_MIN_Y*WORLD_SCALE.y/holder.scale.y
	art.hide();holder.add_child(art)
	var meshes:Array=[]
	var triangles:int=0
	var surfaces:int=0
	var roles:Dictionary={}
	var center:Vector3=v.where(site.pos)
	for node:MeshInstance3D in art.find_children("*","MeshInstance3D",true,false):
		if node.mesh==null:continue
		meshes.append(node)
		# Verify actual fitted source bounding box entirely inside 3x3 cells;
		# the native footprint remains the only blocker.
		var bounds:AABB=node.global_transform*node.mesh.get_aabb()
		var half:float=1.5*v.CELL
		if bounds.position.x<center.x-half or bounds.end.x>center.x+half or bounds.position.z<center.z-half or bounds.end.z>center.z+half or bounds.position.y<center.y-.015:
			house_error[id]="donor mesh exceeds exact paid footprint or ground";art.free();return null
		for slot:int in node.mesh.get_surface_count():
			var a:Array=node.mesh.surface_get_arrays(slot)
			var indices:PackedInt32Array=a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX]!=null else PackedInt32Array()
			triangles+=int(a[Mesh.ARRAY_VERTEX].size()/3) if indices.is_empty() else int(indices.size()/3)
			surfaces+=1
			var m:Material=node.get_active_material(slot)
			if not m is StandardMaterial3D:continue
			var role:String=m.resource_name
			var band:String="wood" if role in ["Timber","Door_Wood"] else "fort_wall" if role=="Stone" else ""
			if band.is_empty():continue # trim/roof/glass/daub stay authentically authored
			var h:StandardMaterial3D=_material(m,band)
			if h==null:
				house_error[id]="exact HD paid house material missing "+role;art.free();return null
			node.set_surface_override_material(slot,h);roles[role]={"band":band,"mesh":node,"slot":slot,"material":h}
	if triangles!=1779 or surfaces!=8 or not roles.has("Timber") or not roles.has("Door_Wood") or not roles.has("Stone"):
		house_error[id]="exact donor geometry/material role mismatch";art.free();return null
	var render:Array=[]
	for old_mesh:MeshInstance3D in old:render.append({"m":old_mesh,"layers":old_mesh.layers,"shadow":old_mesh.cast_shadow})
	holder.set_meta("r67_prior_body",old)
	holder.set_meta("r67_prior_render",render)
	holder.set_meta("r67_new_body",meshes)
	holder.set_meta("r67_bound_roles",roles)
	return art
func _enabled(holder:Node3D,art:Node3D,active:bool)->void:
	for row:Dictionary in holder.get_meta("r67_prior_render",[]):
		var mesh:MeshInstance3D=row.m
		if not is_instance_valid(mesh):continue
		mesh.layers=0 if active else row.layers
		mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if active else row.shadow
	art.visible=active
	holder.set_meta("town_body_meshes",holder.get_meta("r67_new_body" if active else "r67_prior_body",[]))
func refresh(v)->void:
	if not Scope.active_view(v):return
	_ground(v)
	for id:Variant in v.facilities:
		if id<0 or id>=v.sim.sites.size():continue
		var site:Dictionary=v.sim.sites[id]
		# Only own completed real Warden housing; never derive enemy materials
		# or disclose hidden current native state. Ash retains its genuine art.
		if site.kind!="housing" or site.owner!=v.seat or v.sim.players[v.seat].team!=0:continue
		var holder:Node3D=v.facilities[id].model
		if not is_instance_valid(holder):continue
		var active:bool=_eligible(v,site,holder)
		var art:=holder.get_node_or_null(HOUSE) as Node3D
		if active and art==null and not house_attempted.has(holder.get_instance_id()):
			house_attempted[holder.get_instance_id()]=true;art=_bind_house(v,id,site,holder)
		if is_instance_valid(art) and art.visible!=active:_enabled(holder,art,active)
func receipt(v)->Dictionary:
	var ground_now:bool=false
	if Scope.active_view(v) and is_instance_valid(v.product_landscape) and ground_bound and textures.has("meadow_diff") and textures.has("earth_diff"):
		var mat:ShaderMaterial=v.product_landscape.material
		ground_now=mat!=null and mat.get_shader_parameter("meadow_photo")==textures.meadow_diff and mat.get_shader_parameter("track_photo")==textures.earth_diff
	var normal_now:bool=false
	if ground_now and textures.has("meadow_normal") and textures.has("earth_normal"):
		var m:ShaderMaterial=v.product_landscape.material
		normal_now=m.get_shader_parameter("r93_ground_photo_relief")==true and m.get_shader_parameter("r93_meadow_normal")==textures.meadow_normal and m.get_shader_parameter("r93_track_normal")==textures.earth_normal
	var houses:Array=[]
	if Scope.active_view(v):
		for id:Variant in v.facilities:
			var site:Dictionary=v.sim.sites[id]
			if site.kind!="housing" or site.owner!=v.seat:continue
			var holder:Node3D=v.facilities[id].model
			if not is_instance_valid(holder) or not _eligible(v,site,holder):continue
			var art:=holder.get_node_or_null(HOUSE) as Node3D
			if not is_instance_valid(art) or not art.is_visible_in_tree():continue
			var roles:Array=[]
			for role:String in holder.get_meta("r67_bound_roles",{}):
				var r:Dictionary=holder.get_meta("r67_bound_roles")[role]
				var m:StandardMaterial3D=r.material
				if is_instance_valid(r.mesh) and r.mesh.get_active_material(r.slot)==m and m.albedo_texture==textures[r.band+"_diff"] and m.normal_texture==textures[r.band+"_normal"] and m.roughness_texture==textures[r.band+"_arm"] and m.ao_texture==textures[r.band+"_arm"]:
					roles.append({"role":role,"diff_sha256":PINS[r.band+"_diff"].sha,"normal_sha256":PINS[r.band+"_normal"].sha,"arm_sha256":PINS[r.band+"_arm"].sha,"diff_size":m.albedo_texture.get_width(),"normal_size":m.normal_texture.get_width(),"arm_size":m.roughness_texture.get_width()})
			if roles.size()==3:
				houses.append({"site":id,"actual_footprint_cells":9,"actual_source":DONOR,"native_geometry_triangles":1779,"roles":roles,"actual_query_body_swapped":holder.get_meta("town_body_meshes",[])==holder.get_meta("r67_new_body",[])})
	return {"schema":"vc-r67-duel-native-material-binding/1","actual_ground_bound":ground_now,"ground_sizes":[2048,2048] if ground_now else [],"ground_source_shas":[PINS.meadow_diff.sha,PINS.earth_diff.sha] if ground_now else [],"ground_error":ground_error,"actual_ground_normals_bound":normal_now,"ground_normal_sizes":[2048,2048] if normal_now else [],"ground_normal_source_shas":[PINS.meadow_normal.sha,PINS.earth_normal.sha] if normal_now else [],"ground_normal_error":ground_normal_error,"paid_houses":houses,"house_errors":house_error.duplicate(),"actual_raster_verified":false}
