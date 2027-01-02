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
var duel_ore:=DuelOre.new()
const DuelSpear=preload("res://frontier_r130_native_armored_spear.gd")
var duel_spear:=DuelSpear.new()
const DuelHorse=preload("res://frontier_r219_native_horse_detail.gd")
var duel_horse:=DuelHorse.new()
const DuelArcher=preload("res://frontier_r159_native_archer_wool.gd")
var duel_archer:=DuelArcher.new()
var duel_barracks:=DuelBarracks.new()
var duel_stable:=DuelStable.new()
var duel_roof:=DuelRoof.new()
# Retain a paid house mount across duplicate same-frame refresh callbacks.
var duel_woodland_house_frame:int=-1
func reset()->void:
	duel_woodland_house_frame=-1
	duel_roof.reset()
	duel_stable.reset()
	duel_barracks.reset()
	duel_archer.reset()
	duel_horse.reset()
	duel_spear.reset()
	duel_ore.reset()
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
	if mat==null or mat.shader==null or mat.shader.code.sha256_text()!="a859540ae9baf56e5fac22a7dc25d93c4dd1ac95e2cc9cc679060eb756d405ca":return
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
func _r465_private_square_scan_turf(v)->void:
	if not OS.has_feature("web") or not ground_bound or not is_instance_valid(v.product_landscape):return
	var mat:ShaderMaterial=v.product_landscape.material
	if mat==null or mat.shader==null or mat.shader.resource_path!="res://frontier_r146_duel_forecourt_ground.gdshader" or mat.get_shader_parameter("r465_square_scan_turf")==true:return
	if not v.r293_duel_woodland._r455_web_duel(v) or v.r_native_duel_save_mode() or not mat.get_shader_parameter("r93_ground_photo_relief") or mat.get_shader_parameter("sight_cells")!=v.sight_texture:return
	for i:int in 4:
		var role:String=["meadow_diff","earth_diff","meadow_normal","earth_normal"][i]
		var key:String=["meadow_photo","track_photo","r93_meadow_normal","r93_track_normal"][i]
		var texture:Texture2D=textures.get(role)
		if texture==null or texture.get_size()!=Vector2(2048,2048) or mat.get_shader_parameter(key)!=texture:return
	mat.set_shader_parameter("r465_square_scan_turf",true)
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
# Native paid house upgrade: reuse the four authenticated original keep
# auxiliaries; never decode or upload these twice, or affect Web.
func _native_house_aux(v,holder:Node3D,art:Node3D)->void:
	if OS.has_feature("web") or holder.has_meta("r67_original_aux"):return
	var keep=v.duel_detailed_keep
	if not keep.full_aux_complete or not art.is_visible_in_tree() or v.camera.is_position_behind(art.global_position) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(art.global_position)):return
	var roles:Dictionary=holder.get_meta("r67_bound_roles",{})
	if roles.size()!=3:return
	for role:String in ["Timber","Door_Wood","Stone"]:
		if not roles.has(role):return
		var r:Dictionary=roles[role]
		var band:String="fort_wall" if role=="Stone" else "wood"
		var m:StandardMaterial3D=r.material
		if r.band!=band or not is_instance_valid(r.mesh) or r.mesh.get_active_material(r.slot)!=m or m.albedo_texture!=textures.get(band+"_diff") or m.normal_texture!=textures.get(band+"_normal") or m.roughness_texture!=textures.get(band+"_arm") or m.ao_texture!=m.roughness_texture:return
		for kind:String in ["normal","arm"]:
			var key:String=band+"_"+kind
			var t:Texture2D=keep.full_aux.get(key)
			if t==null or t.get_size()!=Vector2(2048,2048) or t.resource_name!="R83 exact original 2K "+key+" "+str(keep.FULL_AUX[key].sha):return
	# Atomic mutation of house-owned material objects only.
	for r:Dictionary in roles.values():
		var m:StandardMaterial3D=r.material
		m.normal_texture=keep.full_aux[r.band+"_normal"]
		m.roughness_texture=keep.full_aux[r.band+"_arm"]
		m.ao_texture=m.roughness_texture
	holder.set_meta("r67_original_aux",true)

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
	_r465_private_square_scan_turf(v)
	var house_job:=false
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
			house_job=true
			house_attempted[holder.get_instance_id()]=true;art=_bind_house(v,id,site,holder)
		if is_instance_valid(art):
			if art.visible!=active:_enabled(holder,art,active)
			if active:_native_house_aux(v,holder,art)
	# Material stage waits until the same frame's synchronous native art work.
	if not OS.has_feature("web"):
		if house_job:duel_woodland_house_frame=Engine.get_process_frames()
		_native_deferred_art.call_deferred(v,house_job)
	elif v.r293_duel_woodland._r455_web_duel(v):
		if house_job:duel_woodland_house_frame=Engine.get_process_frames()
		_private_web_duel_woodland.call_deferred(v,house_job)
func _private_web_duel_woodland(v,house_job:bool)->void:
	if not is_instance_valid(v):return
	# Existing keep/worker/paid-house stage has first use of the real frame.
	# The same R293 owner handles scope loss, two-frame cadence and actual
	# current stock restoration. No other native-only art lane is admitted.
	var frame:int=Engine.get_process_frames()
	var busy:bool=house_job or duel_woodland_house_frame==frame or v.duel_detailed_keep.full_aux_frame==frame or v.r316_duel_worker.r316_last_frame==frame
	var gatecourt_work:bool=v.r459_gatecourt.tick_duel(v,busy)
	v.r293_duel_woodland.refresh(v,busy or gatecourt_work or v.r459_gatecourt.last_work_frame==frame)
func _native_deferred_art(v,house_job:bool)->void:
	# Refresh can schedule more than once per process frame. Give each
	# stage its own retirement check, but no second heavy art operation.
	var frame:int=Engine.get_process_frames()
	duel_ore.tick(v,house_job or duel_roof.roof_last_frame==frame or duel_stable.frame==frame or duel_spear.r359_last_frame==frame or duel_horse.r366_last_frame==frame or duel_archer.frame==frame)
	duel_spear.tick_duel(v,house_job or duel_roof.roof_last_frame==frame or duel_stable.frame==frame or duel_horse.r366_last_frame==frame or duel_archer.frame==frame)
	duel_horse.tick_duel(v,house_job or duel_roof.roof_last_frame==frame or duel_stable.frame==frame or duel_archer.frame==frame)
	duel_archer.tick_duel(v,house_job or duel_roof.roof_last_frame==frame or duel_stable.frame==frame)
	duel_barracks.tick(v,house_job or duel_roof.roof_last_frame==frame or duel_stable.frame==frame or duel_ore.last_frame==frame or duel_spear.r359_last_frame==frame or duel_horse.r366_last_frame==frame or duel_archer.frame==frame)
	duel_stable.tick(v,house_job or duel_ore.last_frame==frame or duel_spear.r359_last_frame==frame or duel_horse.r366_last_frame==frame or duel_archer.frame==frame or duel_barracks.frame==frame or duel_roof.roof_last_frame==frame)
	duel_roof.tick_duel(v,house_job or duel_ore.last_frame==frame or duel_spear.r359_last_frame==frame or duel_horse.r366_last_frame==frame or duel_archer.frame==frame or duel_barracks.frame==frame or duel_stable.frame==frame)
	# Only a free real process frame, after every incumbent art owner.
	# Existing lifecycle checks always run; the woodland source jobs wait.
	var woodland_busy:bool=house_job or duel_woodland_house_frame==frame or v.duel_detailed_keep.full_aux_frame==frame or v.r316_duel_worker.r316_last_frame==frame or duel_ore.last_frame==frame or duel_spear.r359_last_frame==frame or duel_horse.r366_last_frame==frame or duel_archer.frame==frame or duel_barracks.frame==frame or duel_stable.frame==frame or duel_roof.roof_last_frame==frame
	v.r293_duel_woodland.refresh(v,woodland_busy)
func _r465_actual_current_ground_objects(v)->Dictionary:
	if not OS.has_feature("web") or not Scope.scene(v) or not is_instance_valid(v.world) or not is_instance_valid(v.product_landscape) or v.terrain_art==null:return {}
	var land=v.product_landscape
	var ground:=v.world.find_child("ContinuousLandscape",true,false) as MeshInstance3D
	var mat:ShaderMaterial=land.material
	if ground==null or ground.mesh==null or ground.material_override!=mat or mat==null or mat.shader==null or not mat.get_shader_parameter("r465_square_scan_turf") or land.layout!=v.sim.map or not mat.get_shader_parameter("r93_ground_photo_relief"):return {}
	var atlas=v.terrain_art.civic_atlas
	if atlas==null:return {}
	var expected:Dictionary={"meadow_photo":textures.get("meadow_diff"),"track_photo":textures.get("earth_diff"),"r93_meadow_normal":textures.get("meadow_normal"),"r93_track_normal":textures.get("earth_normal")}
	var source_objects:Dictionary={}
	for key:String in expected:
		var t:Texture2D=expected[key]
		if t==null or t.get_size()!=Vector2(2048,2048) or mat.get_shader_parameter(key)!=t:return {}
		source_objects[key]=str(t.get_instance_id())
	var masks:Dictionary={"sight_cells":v.sight_texture,"civic_atlas":atlas.atlas,"civic_legal":atlas.legal_mask,"mature_road_atlas":atlas.mature_atlas,"projected_wheel_atlas":atlas.projected_wheel_atlas,"paid_court_authority":land.authority,"paid_court_atlas":land.texture,"timber_gate_authority":land.apron_authority,"timber_gate_mask":land.apron_texture}
	var mask_objects:Dictionary={}
	for key:String in masks:
		var t:Texture2D=masks[key]
		if t==null or mat.get_shader_parameter(key)!=t:return {}
		mask_objects[key]=str(t.get_instance_id())
	return {"actual_ground_mesh":str(ground.mesh.get_instance_id()),"actual_ground_material":str(mat.get_instance_id()),"actual_ground_transform":str(ground.global_transform),"source_objects":source_objects,"mask_objects":mask_objects,"actual_source_size":[2048,2048],"actual_authoritative_mask_bindings_unchanged":true,"actual_shader_sha":mat.shader.code.sha256_text()}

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
				var full:bool=holder.get_meta("r67_original_aux",false)
				var keep=v.duel_detailed_keep
				var normal:Texture2D=keep.full_aux.get(r.band+"_normal") if full else textures.get(r.band+"_normal")
				var arm:Texture2D=keep.full_aux.get(r.band+"_arm") if full else textures.get(r.band+"_arm")
				var normal_pin:Dictionary=keep.FULL_AUX[r.band+"_normal"] if full else PINS[r.band+"_normal"]
				var arm_pin:Dictionary=keep.FULL_AUX[r.band+"_arm"] if full else PINS[r.band+"_arm"]
				if is_instance_valid(r.mesh) and r.mesh.get_active_material(r.slot)==m and m.albedo_texture==textures[r.band+"_diff"] and normal!=null and arm!=null and m.normal_texture==normal and m.roughness_texture==arm and m.ao_texture==arm:
					roles.append({"role":role,"diff_sha256":PINS[r.band+"_diff"].sha,"normal_sha256":normal_pin.sha,"arm_sha256":arm_pin.sha,"diff_size":m.albedo_texture.get_width(),"normal_size":m.normal_texture.get_width(),"arm_size":m.roughness_texture.get_width()})
			if roles.size()==3:
				houses.append({"site":id,"actual_footprint_cells":9,"actual_source":DONOR,"native_geometry_triangles":1779,"roles":roles,"actual_query_body_swapped":holder.get_meta("town_body_meshes",[])==holder.get_meta("r67_new_body",[])})
	return {"schema":"vc-r67-duel-native-material-binding/1","r455_private_duel_woodland":v.r293_duel_woodland.receipt(v) if v.r293_duel_woodland._r455_web_duel(v) else {},"r465_actual_current_ground_objects":_r465_actual_current_ground_objects(v),"r465_actual_original_scan_turf":ground_now and normal_now and v.product_landscape.material.get_shader_parameter("r465_square_scan_turf")==true,"actual_ground_bound":ground_now,"ground_sizes":[2048,2048] if ground_now else [],"ground_source_shas":[PINS.meadow_diff.sha,PINS.earth_diff.sha] if ground_now else [],"ground_error":ground_error,"actual_ground_normals_bound":normal_now,"ground_normal_sizes":[2048,2048] if normal_now else [],"ground_normal_source_shas":[PINS.meadow_normal.sha,PINS.earth_normal.sha] if normal_now else [],"ground_normal_error":ground_normal_error,"paid_houses":houses,"duel_original_ore":duel_ore.receipt(v),"duel_authored_spear":duel_spear.duel_receipt(v),"house_errors":house_error.duplicate(),"actual_raster_verified":false}

## Native 1v1 same-Boulder01 original photo binding only; exact current square mask, original mesh/pose/query retained.
class DuelOre extends RefCounted:
	const Scope=preload("res://frontier_r62_duel_art_scope.gd")
	const Photo=preload("res://frontier_realm_photo_ore.gd")
	const R122Source=preload("res://frontier_r122_native_ore_detail.gd")
	const EXPECTED={2:{"cell":Vector2i(46,11),"radius":2},3:{"cell":Vector2i(71,-8),"radius":2}}
	var loader=R122Source.new()
	var bound:Dictionary={}
	var model_id:int=0
	var last_frame:int=-1
	var verified_mesh:Mesh
	var reason:="not_attempted"

	func _scope(v)->bool:
		return not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and is_instance_valid(v) and Scope.active_view(v) and v.get_tree().current_scene==v

	func _current(v,c:Vector2i)->bool:
		return v.visible_now(c) and v.sim._visible(v.seat,c)

	func _restore(id:int):
		var row:Dictionary=bound[id]
		var n:MeshInstance3D=row.node
		if is_instance_valid(n) and n.mesh==row.mesh and n.material_override==loader.source_material:
			n.material_override=row.old
		bound.erase(id)

	func reset():
		for id:int in bound.keys():_restore(id)
		loader.reset();model_id=0;last_frame=-1;verified_mesh=null;reason="not_attempted"

	func _original_pose(mesh:Mesh,id:int)->Transform3D:
		# Match the exact original Photo.make transform, without a 4P square
		# visual enlargement or metadata override of the inspection hitbox.
		var box:=mesh.get_aabb()
		var scale_by:=Vector3(1.48,.78,1.39)/box.size
		var basis:=Basis(Vector3.UP,.17+(id%3)*.37)*Basis.from_scale(scale_by)
		var center:=Vector3(box.get_center().x,box.position.y,box.get_center().z)
		return Transform3D(basis,-(basis*center))

	func _candidate(v,id:int)->Dictionary:
		if not EXPECTED.has(id) or id<0 or id>=v.sim.stock.size() or id not in v.sim.players[v.seat].stocks or not v.resource_views.has(id):return {}
		var expected:Dictionary=EXPECTED[id]
		var stock:Dictionary=v.sim.stock[id]
		# Validate current sight before actual remaining/ownership values.
		if stock.pos!=expected.cell or not _current(v,stock.pos):return {}
		if stock.id!=id or stock.owner!=v.seat or stock.kind!=2 or stock.left<=0 or stock.source>=0 or stock.has("farm_site") or stock.has("woodlot_site"):return {}
		var mask:Array=v.sim.map.stock_mask.get(stock.pos,[])
		var authored:Array[Vector2i]=v.sim.map.area(stock.pos,int(expected.radius))
		if mask.size()!=25 or mask.size()!=authored.size() or not authored.all(func(c):return c in mask):return {}
		for c:Vector2i in mask:
			if not _current(v,c) or int(v.sim.map.stock_cover.get(v.sim.map.index(c),0))!=1:return {}
		var holders:Array=v.resource_views[id]
		if holders.size()!=1:return {}
		var h:=holders[0] as Node3D
		if h==null or h.get_parent()!=v.world or not h.is_visible_in_tree() or not h.position.is_equal_approx(v.where(stock.pos)) or not h.has_meta("realm_stock_photo") or not h.has_meta("realm_stock_original"):return {}
		var n:=h.get_meta("realm_stock_photo") as MeshInstance3D
		var old:=h.get_meta("realm_stock_original") as MeshInstance3D
		if n==null or old==null or n.get_parent()!=h or old.get_parent()!=h or not n.is_visible_in_tree() or old.is_visible_in_tree() or n.name!="PhotogrammetryIronOutcrop" or not n.has_meta("realm_photo_ore") or n.has_meta(R122Source.QUERY_META) or n.mesh==null or n.mesh!=Photo.mesh or n.mesh.get_surface_count()!=1 or n.layers==0 or n.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:return {}
		var source:=n.mesh.surface_get_material(0) as StandardMaterial3D
		if source==null or source.resource_name!="boulder_01" or source.albedo_texture==null or source.albedo_texture.get_size()!=Vector2(512,512) or source.normal_texture==null or source.normal_texture.get_size()!=Vector2(512,512) or source.roughness_texture==null or source.roughness_texture.get_size()!=Vector2(512,512) or source.uv1_triplanar or not source.uv1_scale.is_equal_approx(Vector3.ONE):return {}
		if n.mesh!=verified_mesh:
			var arrays:Array=n.mesh.surface_get_arrays(0)
			if arrays[Mesh.ARRAY_VERTEX].size()!=2520 or arrays[Mesh.ARRAY_INDEX].size()!=6120 or arrays[Mesh.ARRAY_TEX_UV].size()!=2520:return {}
			var box:=n.mesh.get_aabb()
			if not box.position.is_equal_approx(Vector3(-.5581485,0.,-.526)) or not box.size.is_equal_approx(Vector3(1.116297,.5447273,1.052)):return {}
			verified_mesh=n.mesh
		var original:=_original_pose(n.mesh,id)
		if not n.transform.is_equal_approx(original):return {}
		if bound.has(id):
			var row:Dictionary=bound[id]
			if n!=row.node or n.mesh!=row.mesh or n.transform!=row.local_pose or n.global_transform!=row.world_pose or n.layers!=row.layers or n.cast_shadow!=row.shadow or n.material_override!=loader.source_material:return {}
		elif n.material_override!=Photo.finish:return {}
		var center:=h.global_position
		if v.camera.is_position_behind(center):return {}
		var screen:Vector2=v.camera.unproject_position(center+Vector3.UP*.4)
		if not v.get_viewport().get_visible_rect().has_point(screen):return {}
		return {"id":id,"node":n,"holder":h,"fallback":old,"mask":mask.duplicate(),"cell":stock.pos,"rank":screen.distance_to(v.get_viewport().get_visible_rect().get_center())}

	func _project(v,n:MeshInstance3D)->Dictionary:
		var rect:=Rect2()
		var box:=n.mesh.get_aabb()
		for i:int in range(8):
			var p:Vector3=n.global_transform*box.get_endpoint(i)
			if v.camera.is_position_behind(p):return {}
			var screen:Vector2=v.camera.unproject_position(p)
			if not screen.is_finite():return {}
			rect=Rect2(screen,Vector2.ZERO) if i==0 else rect.expand(screen)
		if not rect.has_area():return {}
		return {"rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"fully_inside_viewport":v.get_viewport().get_visible_rect().encloses(rect),"projection_space":"actual_native_logical_view_not_raster"}

	func tick(v,house_job:bool):
		if not _scope(v):
			if model_id!=0:reset()
			return
		if model_id!=v.sim.get_instance_id():
			reset();model_id=v.sim.get_instance_id()
		# Removal only restores this lane's original material, never a pose,
		# hidden resource render or other subsystem's override.
		for id:int in bound.keys():
			if _candidate(v,id).is_empty():_restore(id)
		if reason.begins_with("HOLD"):return
		if v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or v.sim.winner>=0 or not v.pending.is_empty() or not v.touch.positions.is_empty() or v.sim.ticks<40:return
		var frame:int=Engine.get_process_frames()
		# The Duel view invokes this after its synchronous keep and worker stages.
		if house_job or frame==last_frame or v.duel_detailed_keep.full_aux_frame==frame or v.r316_duel_worker.r316_last_frame==frame:return
		var candidates:Array=[]
		for id:int in EXPECTED:
			if bound.has(id):continue
			var row:=_candidate(v,id)
			if not row.is_empty():candidates.append(row)
		if candidates.is_empty():return
		candidates.sort_custom(func(x,y):return x.id<y.id if is_equal_approx(x.rank,y.rank) else x.rank<y.rank)
		# Reuse exact existing pack paths and original pinned byte identities;
		# one decode/mipmap/upload or one material binding per free frame,
		# only after native input/readback and older visual work.
		for role:String in ["diff","normal","arm"]:
			if not loader.textures.has(role):
				last_frame=frame
				if not loader._read(role):
					loader.textures.clear();reason="HOLD original same-donor byte/image gate: "+role
				return
		var material:StandardMaterial3D=loader._material()
		if material==null:reason="HOLD original R151 material constructor";return
		var rec:Dictionary=candidates[0]
		var n:MeshInstance3D=rec.node
		var old:Material=n.material_override
		var local_pose:Transform3D=n.transform
		var world_pose:Transform3D=n.global_transform
		var layers:int=n.layers
		var shadow:int=n.cast_shadow
		var mesh:Mesh=n.mesh
		last_frame=frame
		n.material_override=material
		if n.mesh!=mesh or n.transform!=local_pose or n.global_transform!=world_pose or n.layers!=layers or n.cast_shadow!=shadow or n.material_override!=material:
			n.material_override=old;reason="HOLD material-only native binding postcondition";return
		bound[rec.id]={"node":n,"mesh":mesh,"old":old,"local_pose":local_pose,"world_pose":world_pose,"layers":layers,"shadow":shadow}
		reason=""

	func receipt(v)->Dictionary:
		var rows:Array=[]
		if _scope(v) and model_id==v.sim.get_instance_id() and loader.source_material!=null:
			var m:StandardMaterial3D=loader.source_material
			if m.albedo_texture==loader.textures.get("diff") and m.normal_texture==loader.textures.get("normal") and m.ao_texture==loader.textures.get("arm") and m.roughness_texture==loader.textures.get("arm") and m.normal_enabled and m.ao_enabled and not m.uv1_triplanar and m.uv1_scale.is_equal_approx(Photo.finish.uv1_scale) and m.uv1_offset.is_equal_approx(Photo.finish.uv1_offset) and m.albedo_texture.get_size()==Vector2(2048,2048) and m.normal_texture.get_size()==Vector2(1024,1024) and m.ao_texture.get_size()==Vector2(1024,1024):
				for id:int in bound:
					var row:=_candidate(v,id)
					if row.is_empty():continue
					var projected:=_project(v,row.node)
					var cells:Array=[]
					for c:Vector2i in row.mask:cells.append([c.x,c.y])
					rows.append({"actual_own_stock":id,"actual_current_cell":[row.cell.x,row.cell.y],"actual_current_mask":cells,"actual_source_triangles":2040,"actual_original_512_maps":[512,512,512],"actual_original_source_pixels":[2048,1024,1024],"actual_source_pins":R122Source.PINS.duplicate(true),"actual_original_mesh_pose_shadow_layers":true,"actual_original_authored_uvs":true,"actual_native_projection":projected,"actual_original_query_pose_unchanged":not row.node.has_meta(R122Source.QUERY_META),"actual_retained_fog_fallback":is_instance_valid(row.fallback),"actual_native_material_profile":R122Source.R151_MATERIAL_PROFILE,"actual_no_resize":true})
		return {"schema":"vc-native-duel-original-ore/1","actual_scope":_scope(v),"actual_model_identity":v.sim.open_identity if _scope(v) else "","actual_current_own_ore":rows,"actual_loaded_maps":loader.textures.size(),"source_error":reason,"all_2k_claim":false,"geometry_query_authority_changed":false,"actual_raster_verified":false,"phone_verified":false}


## Native Duel paid barracks facade and existing portal. Share authenticated
## R83 material maps; R345 existing exact source admission and reversible
## material assignment. No extra texture upload or authority change.
class DuelBarracks extends RefCounted:
	const Scope=preload("res://frontier_r62_duel_art_scope.gd")
	const Masonry=preload("res://frontier_r345_six_paid_barracks_masonry.gd")
	const CAP:int=2
	var art=Masonry.new()
	var model_id:int=0
	var frame:int=-1
	var blocked:Dictionary={}
	func reset()->void:
		art.reset();model_id=0;frame=-1;blocked.clear()
	func _scope(v)->bool:
		return not OS.has_feature("web") and Scope.active_view(v)
	func _maps(v)->Dictionary:
		var k=v.duel_detailed_keep
		if not k.full_aux_complete:return {}
		var result:Dictionary={
			"stone":[v.duel_product_materials.textures.get("fort_wall_diff"),k.full_aux.get("fort_wall_normal"),k.full_aux.get("fort_wall_arm")],
			"dressed":[k.dressed_textures.get("diff"),k.full_aux.get("dressed_normal"),k.full_aux.get("dressed_arm")]}
		var expected:Dictionary=art._shas()
		for band:String in result:
			for i:int in 3:
				if not art._map_matches(result[band][i],expected[band][i]):return {}
		return result
	func _holder(v,id:int)->Node3D:
		var h:Node3D=art._holder(v,id)
		if h==null or v.sim.site_footprint("barracks",v.sim.sites[id].pos,false).size()!=21:return null
		return h
	func tick(v,busy:bool)->void:
		if not _scope(v):
			if not art.bound.is_empty():reset()
			return
		if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
		var maps:Dictionary=_maps(v)
		for id:int in art.bound.keys():
			if _holder(v,id)==null or maps.is_empty() or not art.bound[id].all(func(r):return art._same(r,maps)):
				art._restore(id)
		var now:int=Engine.get_process_frames()
		if busy or frame==now or v.duel_detailed_keep.full_aux_frame==now or v.r316_duel_worker.r316_last_frame==now or art.bound.size()>=CAP or maps.is_empty() or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.touch.positions.is_empty() or not v.pending.is_empty():return
		var candidates:Array=[]
		var center:Vector2=v.get_viewport().get_visible_rect().get_center()
		for key:Variant in v.facilities:
			var id:int=int(key)
			if art.bound.has(id) or blocked.has(id):continue
			var h:Node3D=_holder(v,id)
			if h!=null:candidates.append({"id":id,"holder":h,"rank":v.camera.unproject_position(h.global_position).distance_squared_to(center)})
		if candidates.is_empty():return
		candidates.sort_custom(func(a,b):return a.rank<b.rank)
		var selected:Dictionary=candidates[0]
		frame=now
		var rows:Array=art._candidate(v,selected.holder)
		if rows.size()!=8 or not art._assign(selected.id,rows,maps):
			blocked[selected.id]="exact actual authored facade/portal admission held"
	func receipt(v)->Dictionary:
		var current:Array=[]
		var maps:Dictionary=_maps(v) if _scope(v) else {}
		if not maps.is_empty():
			for id:int in art.bound:
				if _holder(v,id)==null:continue
				var rows:Array=[]
				for r:Dictionary in art.bound[id]:
					if art._same(r,maps):
						rows.append({"node":str(r.mesh.name),"role":r.role,"triangles":r.triangles,"portal":r.portal,"actual_original_2k_map_sizes":[r.material.albedo_texture.get_width(),r.material.normal_texture.get_width(),r.material.roughness_texture.get_width()],"original_512_source":r.old.albedo_texture.get_width()==512,"exact_pose_mesh_layers_shadow":true})
				if rows.size()==8:
					current.append({"site":id,"roles":rows,"triangles":3252,"actual_shared_existing_r83_originals":true})
		return {"actual_current":current,"held":blocked.duplicate(),"frame":frame,"cap":CAP,"actual_new_texture_uploads":0,"actual_raster_verified":false,"phone_verified":false}


## Native Duel completed stable timber, boards and doors. Keep authored
## refined body/stall panel geometry, native logical footprint and roof.
## Only reuse the three authenticated R83 original wood texture objects.
class DuelStable extends RefCounted:
	const Scope=preload("res://frontier_r62_duel_art_scope.gd")
	const Architecture=preload("res://frontier_r82_native_architecture.gd")
	const Compact=preload("res://frontier_compact_production_architecture.gd")
	const Refinement=preload("res://frontier_compact_production_refinement.gd")
	const CAP:int=2
	const COUNTS={"AuthenticShelteredStable:Timber":350,"AuthenticShelteredStable:Boards":181,"AuthenticShelteredStable:Door_Wood":196,"AuthenticThreeStallFrontPanels:Boards":20}
	var arch=Architecture.new()
	var bound:Dictionary={}
	var blocked:Dictionary={}
	var frame:int=-1
	var model_id:int=0
	func _scope(v)->bool:
		return not OS.has_feature("web") and Scope.active_view(v)
	func _holder(v,id:int)->Node3D:
		if id<0 or id>=v.sim.sites.size() or not v.facilities.has(id):return null
		var s:Dictionary=v.sim.sites[id]
		if s.kind!="stable" or s.owner!=v.seat or v.sim.players[s.owner].team!=0 or s.get("legacy_pad",false):return null
		var h:Node3D=arch._eligible(v,id,true)
		if h==null or h.name!=Compact.NODE_NAME or h==v.facilities[id].foundation or not h.global_position.is_equal_approx(v.where(s.pos)):return null
		var body:=h.get_node_or_null("AuthenticShelteredStable") as MeshInstance3D
		var key:String=Compact.SRC+"stable.glbStable"
		if body==null or body.get_parent()!=h or body.mesh==null or body.mesh!=Refinement.stable_mesh or Compact.original.get(key)==null:return null
		var panels:=body.get_node_or_null("AuthenticThreeStallFrontPanels") as MeshInstance3D
		if panels==null or panels.mesh!=Refinement.board_panels:return null
		return h
	func _maps(v)->Array:
		var k=v.duel_detailed_keep
		if not k.full_aux_complete:return []
		var result:Array=[v.duel_product_materials.textures.get("wood_diff"),k.full_aux.get("wood_normal"),k.full_aux.get("wood_arm")]
		var expected:Array=[v.duel_product_materials.PINS.wood_diff.sha,k.FULL_AUX.wood_normal.sha,k.FULL_AUX.wood_arm.sha]
		for i:int in 3:
			var t:Texture2D=result[i]
			if t==null or t.get_size()!=Vector2(2048,2048) or not t.resource_name.contains(expected[i]):return []
		return result
	func _restore(id:int)->void:
		for r:Dictionary in bound[id]:
			var n:MeshInstance3D=r.mesh
			if is_instance_valid(n) and n.mesh==r.old_mesh and n.get_active_material(r.slot)==r.material:n.set_surface_override_material(r.slot,r.old_override)
		bound.erase(id)
	func reset()->void:
		for id:int in bound.keys():_restore(id)
		blocked.clear();frame=-1;model_id=0
	func _same(r:Dictionary,maps:Array)->bool:
		var n:MeshInstance3D=r.mesh
		var m:StandardMaterial3D=r.material
		return is_instance_valid(n) and n.mesh==r.old_mesh and n.transform.is_equal_approx(r.old_transform) and n.global_transform.is_equal_approx(r.world_pose) and n.layers==r.layers and n.cast_shadow==r.shadow and n.get_active_material(r.slot)==m and m.albedo_texture==maps[0] and m.normal_texture==maps[1] and m.roughness_texture==maps[2] and m.ao_texture==maps[2] and m.albedo_color==r.old.albedo_color and m.uv1_scale==r.old.uv1_scale and m.uv1_offset==r.old.uv1_offset and m.normal_enabled and m.ao_enabled and not m.uv1_triplanar
	func _assign(v,id:int,h:Node3D,maps:Array)->bool:
		var rows:Array=[]
		var seen:Dictionary={}
		for r:Dictionary in arch._candidate(v,id,h):
			if r.band!="timber":continue
			var n:MeshInstance3D=r.mesh
			var key:String=str(n.name)+":"+r.role
			if not COUNTS.has(key) or seen.has(key) or r.triangles!=COUNTS[key] or n.layers==0 or n.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY or r.old.uv1_triplanar:return false
			seen[key]=true
			var m:StandardMaterial3D=r.old.duplicate() as StandardMaterial3D
			if m==null:return false
			m.albedo_texture=maps[0];m.normal_texture=maps[1];m.roughness_texture=maps[2];m.ao_texture=maps[2]
			m.normal_enabled=true;m.ao_enabled=true
			m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN;m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
			m.metallic=0.;m.metallic_texture=null;m.roughness=1.
			m.normal_scale=.35
			m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			r["material"]=m;r["world_pose"]=n.global_transform;r["layers"]=n.layers;r["shadow"]=n.cast_shadow
			rows.append(r)
		if seen.size()!=COUNTS.size():return false
		for r:Dictionary in rows:r.mesh.set_surface_override_material(r.slot,r.material)
		if not rows.all(func(r):return _same(r,maps)):
			for r:Dictionary in rows:r.mesh.set_surface_override_material(r.slot,r.old_override)
			return false
		bound[id]=rows
		return true
	func tick(v,busy:bool)->void:
		if not _scope(v):
			if not bound.is_empty():reset()
			return
		if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
		var maps:Array=_maps(v)
		for id:int in bound.keys():
			if _holder(v,id)==null or maps.is_empty() or not bound[id].all(func(r):return _same(r,maps)):_restore(id)
		var now:int=Engine.get_process_frames()
		if busy or frame==now or v.duel_detailed_keep.full_aux_frame==now or v.r316_duel_worker.r316_last_frame==now or bound.size()>=CAP or maps.is_empty() or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.touch.positions.is_empty() or not v.pending.is_empty():return
		var candidates:Array=[]
		var center:Vector2=v.get_viewport().get_visible_rect().get_center()
		for key:Variant in v.facilities:
			var id:int=int(key)
			if bound.has(id) or blocked.has(id):continue
			var h:Node3D=_holder(v,id)
			if h!=null:candidates.append({"id":id,"holder":h,"rank":v.camera.unproject_position(h.global_position).distance_squared_to(center)})
		if candidates.is_empty():return
		candidates.sort_custom(func(a,b):return a.rank<b.rank)
		var selected:Dictionary=candidates[0]
		frame=now
		if not _assign(v,selected.id,selected.holder,maps):blocked[selected.id]="exact authored paid stable wood role admission held"
	func receipt(v)->Dictionary:
		var current:Array=[]
		var maps:Array=_maps(v) if _scope(v) else []
		if not maps.is_empty():
			for id:int in bound:
				if _holder(v,id)==null:continue
				var roles:Array=[]
				for r:Dictionary in bound[id]:
					if _same(r,maps):roles.append({"node":str(r.mesh.name),"role":r.role,"triangles":r.triangles,"old_color_normal":[r.old.albedo_texture.get_width(),r.old.normal_texture.get_width()],"actual_original_2k_map_sizes":[r.material.albedo_texture.get_width(),r.material.normal_texture.get_width(),r.material.roughness_texture.get_width()],"exact_native_source_geometry_pose_layers_shadow_uv":true})
				if roles.size()==COUNTS.size():current.append({"site":id,"roles":roles,"triangles":747,"actual_shared_existing_r83_originals":true})
		return {"actual_current":current,"held":blocked.duplicate(),"frame":frame,"cap":CAP,"actual_new_texture_uploads":0,"actual_raster_verified":false,"phone_verified":false}


## Exact current native Duel keep roof uses the already-qualified R359
## slope material, not a new shader or re-encoded donor mesh. The inherited
## 6P public entry point is not used; admit only native Duel's R83 donor.
class DuelRoof extends "res://frontier_r351_six_keep_materials.gd":
	const DuelScope=preload("res://frontier_r62_duel_art_scope.gd")
	var source_state:int=0
	func reset():
		super.reset()
		source_state=0
	func _roof_scope(v,k)->bool:
		return not OS.has_feature("web") and DuelScope.active_view(v) and v.seat==0 and k._full(v) and k._active() and k.full_aux_complete and k.model_id==v.sim.get_instance_id() and k.actual_roles==CASTLE_ROLES and is_instance_valid(k.donor) and k.donor.scene_file_path==k.Asset and k.original.mesh==k.original_mesh and k.original.global_transform.is_equal_approx(k.original_pose)
	func tick_duel(v,busy:bool)->void:
		var k=v.duel_detailed_keep
		if not _roof_scope(v,k) or not _onscreen(v,k):
			_restore_roof();return
		var frame:int=Engine.get_process_frames()
		if busy or k.full_aux_frame==frame or v.r316_duel_worker.r316_last_frame==frame or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.touch.positions.is_empty() or not v.pending.is_empty():return
		if source_state==0:source_state=1 if FileAccess.get_sha256(k.Asset)==CASTLE_SHA else -1
		if source_state!=1:return
		_roof_tick(v,k,frame)
	func duel_receipt(v)->Dictionary:
		return _roof_receipt(v,v.duel_detailed_keep)
