extends RefCounted
## Replace one existing live ground material only; preserve terrain mesh,
## vertex positions, native queries, fog/sight and every other material.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Atlas=preload("res://frontier_r142_six_ground_atlas.gd")
const Ground=preload("res://frontier_r142_six_ground.gdshader")
const SHADER_SHA="f6a07564ce0c7dd25b592e61d8454d97f8f78ff7bbe7c591e8e7fa98c3084a3a"
const OLD_TERRAIN="res://frontier_team_terrain.gd"
const REGIONAL_TERRAIN="res://frontier_v15_civic_crossroads_product_terrain.gd"
const OLD_SHADER_SHAS=["8c5df36d1f88686d5b96d0033d80195f9756d1c7e363120496fe6c97f60710d9","4d39cb111700ebec276c1e2b43507572f0cfe843548fa5410e1ca0ec14d853f9"]
const NORMALS={"r82_leaf_normal":{"path":"res://art/native-r82-environment/leafy_grass_nor_gl_2k.jpg.bin","bytes":6047262,"sha":"df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45"},"r82_track_normal":{"path":"res://art/native-r82-environment/grass_path_2_nor_gl_2k.jpg.bin","bytes":2506245,"sha":"e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e"}}
var land:MeshInstance3D
var prior:ShaderMaterial
var current:ShaderMaterial
var terrain
var atlas
var original_mesh:Mesh
var original_pose:Transform3D
var normals:Dictionary={}
var actual_index:int=-1
var model_id:int=0
var reason:="not_attempted"
func reset():
	if is_instance_valid(land) and land.material_override==current and prior!=null:
		land.material_override=prior
		if terrain!=null and actual_index>=0 and actual_index<terrain.art_materials.size() and terrain.art_materials[actual_index]==current:terrain.art_materials[actual_index]=prior
	land=null;prior=null;current=null;terrain=null;atlas=null;original_mesh=null;normals.clear();actual_index=-1;model_id=0;reason="not_attempted"
func _normal(pin:Dictionary)->Texture2D:
	var raw:=FileAccess.get_file_as_bytes(pin.path)
	if raw.size()!=pin.bytes or FileAccess.get_sha256(pin.path)!=pin.sha:return null
	var img:=Image.new()
	if img.load_jpg_from_buffer(raw)!=OK or img.get_width()!=2048 or img.get_height()!=2048 or img.generate_mipmaps(true)!=OK:return null
	return ImageTexture.create_from_image(img)
func bind(v)->bool:
	reset()
	if not Scope.active_view(v) or v.staff_overview or v.sim.map.landscape_profile!="plain" or v.sim.map.width!=337 or not v.sim.map.hex or v.sim.ticks>2:reason="exact fresh six native ground required";return false
	if v.terrain_art==null or v.terrain_art.get_script().resource_path not in [OLD_TERRAIN,REGIONAL_TERRAIN] or v.terrain_art.layout!=v.sim.map or v.terrain_art.visibility!=v.sight_texture:reason="exact existing native terrain unavailable";return false
	if v.sight_texture==null or v.sight_texture.get_width()!=337 or v.sight_texture.get_height()!=337 or v.terrain_art.soft_visibility==null:reason="actual native six sight textures missing";return false
	var found:=v.world.find_child("ContinuousLandscape",true,false) as MeshInstance3D
	if not is_instance_valid(found) or found.mesh==null or not found.material_override is ShaderMaterial:reason="actual continuous native mesh unavailable";return false
	var old:=found.material_override as ShaderMaterial
	if old.shader==null or old.shader.code.sha256_text() not in OLD_SHADER_SHAS or old not in v.terrain_art.art_materials or old.get_shader_parameter("water") or old.get_shader_parameter("decor") or old.get_shader_parameter("sight_cells")!=v.sight_texture or old.get_shader_parameter("sight_soft")!=v.terrain_art.soft_visibility or old.get_shader_parameter("hex_layout")!=true:reason="actual old shader/axial visibility bindings differ";return false
	if Ground.code.sha256_text()!=SHADER_SHA:reason="new exact source shader mismatch";return false
	var art=Atlas.new()
	if not art.build(v.sim.map,v.CELL) or not art.mask_valid or art.primary_count!=18 or art.atlas==null or art.legal_mask==null:reason="authored axial static mask / primary paths unavailable: "+str(art.mask_error);return false
	var meadow:Texture2D=v.r70_native_hd.exact_texture("meadow_diff")
	var earth:Texture2D=v.r70_native_hd.exact_texture("earth_diff")
	if meadow==null or earth==null:reason="original 2K grass/track unavailable";return false
	for role:String in NORMALS:
		var tex:=_normal(NORMALS[role])
		if tex==null:reason="original 2K normal unavailable "+role;normals.clear();return false
		normals[role]=tex
	var material:=ShaderMaterial.new();material.shader=Ground
	# One existing native ground surface only. Same fog textures and exact
	# axial local-grid lookup. Existing minimap/terrain fields are untouched.
	for key:String in ["water","realm_atmosphere","decor","fog_enabled","sight_cells","sight_soft","cell_size","atlas_radius","hex_layout","staff_overview"]:
		material.set_shader_parameter(key,old.get_shader_parameter(key))
	material.set_shader_parameter("civic_landscape",true)
	material.set_shader_parameter("civic_soft_fog",old.get_shader_parameter("civic_soft_fog"))
	material.set_shader_parameter("realm_meadow_photo",true)
	material.set_shader_parameter("realm_landcover",true)
	material.set_shader_parameter("meadow_photo",meadow);material.set_shader_parameter("track_photo",earth)
	material.set_shader_parameter("r82_leaf_normal",normals.r82_leaf_normal);material.set_shader_parameter("r82_track_normal",normals.r82_track_normal)
	material.set_shader_parameter("r82_native_detail",true);material.set_shader_parameter("r98_natural_landscape",true)
	material.set_shader_parameter("civic_atlas",art.atlas);material.set_shader_parameter("civic_legal",art.legal_mask)
	# Do not borrow the R218 digest for canonical R102. Atlas.build already
	# verifies the exact selected manifest and each actual native mask.
	var expected_manifest:String=art.ParallelMap.MANIFEST_SHA if art.native_r102_road_profile(v.sim.map) else art.ParallelMap.R218_MANIFEST_SHA
	var r289:bool=art.exact_road_profile(v.sim.map) and art.source_layout_id==v.sim.map.mirror_layout_id and art.source_manifest_sha==expected_manifest and art.r289_road_atlas!=null and art.r289_road_atlas.get_size()==Vector2(674,674) and art.r289_road_width==674
	if r289:material.set_shader_parameter("r289_road_coverage",art.r289_road_atlas)
	material.set_shader_parameter("r289_six_photo_parity",r289)
	var r331:bool=r289 and art.r331_track_valid
	material.set_shader_parameter("r331_authored_tracks",r331)
	# Same original scans + actual legal physical road mask. No new source
	# texture, geometry, model identity or public Web admission.
	material.set_shader_parameter("r366_six_scan_relief",r331)
	if r289 and material.get_shader_parameter("r289_road_coverage")!=art.r289_road_atlas:reason="exact 674 physical road mask binding mismatch";return false
	if material.get_shader_parameter("r331_authored_tracks")!=r331 or material.get_shader_parameter("r366_six_scan_relief")!=r331:reason="exact authored cartway/scan profile gate held";return false
	var cg:=load("res://art/civic/civic_grass.png") as Texture2D
	var ce:=load("res://art/civic/civic_earth.png") as Texture2D
	if cg==null or ce==null:reason="original civic auxiliary textures missing";return false
	material.set_shader_parameter("civic_grass",cg);material.set_shader_parameter("civic_earth",ce)
	var centers:=PackedVector2Array();centers.resize(6)
	for i:int in 6:centers[i]=v.sim.map.world_position(v.sim.players[i].keep,v.CELL)
	material.set_shader_parameter("home_centers",centers);material.set_shader_parameter("home_count",6)
	# Do not claim a new paid courtyard, mature wheel atlas, slope or
	# height: only original exact source path and authored native roads.
	material.set_shader_parameter("realm_mature_roads",false);material.set_shader_parameter("realm_worn_route_profile",false)
	material.set_shader_parameter("realm_paid_workcourt",false);material.set_shader_parameter("realm_town_court",false)
	if material.get_shader_parameter("sight_cells")!=v.sight_texture or material.get_shader_parameter("civic_legal")!=art.legal_mask or material.get_shader_parameter("r82_leaf_normal")!=normals.r82_leaf_normal:reason="actual new material binding readback";return false
	land=found;prior=old;current=material;terrain=v.terrain_art;atlas=art
	original_mesh=land.mesh;original_pose=land.global_transform;actual_index=terrain.art_materials.find(prior);model_id=v.sim.get_instance_id()
	land.material_override=current;terrain.art_materials[actual_index]=current
	reason="" if land.material_override==current else "live ground material mismatch"
	return reason.is_empty()
func receipt(v)->Dictionary:
	var live:bool=Scope.active_view(v) and v.sim.get_instance_id()==model_id and is_instance_valid(land) and land.material_override==current and land.mesh==original_mesh and land.global_transform.is_equal_approx(original_pose) and terrain!=null and actual_index>=0 and terrain.art_materials[actual_index]==current and current.get_shader_parameter("sight_cells")==v.sight_texture and current.get_shader_parameter("sight_soft")==terrain.soft_visibility and current.get_shader_parameter("civic_legal")==atlas.legal_mask and current.get_shader_parameter("civic_atlas")==atlas.atlas and current.get_shader_parameter("r82_leaf_normal")==normals.get("r82_leaf_normal") and current.get_shader_parameter("r82_track_normal")==normals.get("r82_track_normal") and current.get_shader_parameter("meadow_photo")==v.r70_native_hd.textures.get("meadow_diff") and current.get_shader_parameter("track_photo")==v.r70_native_hd.textures.get("earth_diff")
	var r289:bool=live and current.get_shader_parameter("r289_six_photo_parity") and current.get_shader_parameter("r289_road_coverage")==atlas.r289_road_atlas and atlas.r289_road_width==674
	var r331:bool=r289 and atlas.r331_track_valid and current.get_shader_parameter("r331_authored_tracks")==true
	var r366:bool=r331 and current.get_shader_parameter("r366_six_scan_relief")==true
	return {"native_r102_original_scan_cartway":r366 and atlas.native_r102_road_profile(v.sim.map) and atlas.source_manifest_sha==atlas.ParallelMap.MANIFEST_SHA,"r366_actual_original_scan_relief_bound":r366,"r366_original_diffuse_normal_dimensions":[2048,2048] if r366 else [],"r366_original_roughness_map_bound":false,"r366_terrain_geometry_changed":false,"r366_actual_raster_verified":false,"r331_actual_cartway_channels_bound":r331,"r331_actual_cartway_mask_dimensions":[674,674] if r331 else [],"r331_actual_primary_track_writes":atlas.r331_primary_writes if r331 else 0,"r331_actual_feeder_track_writes":atlas.r331_feeder_writes if r331 else 0,"r331_actual_world_track_centres_m":[-.62,.62] if r331 else [],"r331_original_photo_diffuse_normal_reused":r331,"r331_new_roughness_map_claim":false,"r289_actual_photo_parity":r289,"r289_actual_source_manifest_sha256":atlas.source_manifest_sha if live else "","r289_actual_layout_identity":atlas.source_layout_id if live else "","r289_actual_road_mask_dimensions":[674,674] if r289 else [],"r289_actual_diffuse_and_normal_width":[2048,2048] if r289 else [],"r289_world_photo_scales":[.32,.41] if r289 else [],"r289_original_roughness_map_bound":false,"schema":"vc-r142-six-native-2k-ground/1","actual_bound":live,"actual_same_native_mesh_and_transform":live,"actual_native_hex_mask":live,"actual_mask_dimensions":[337,337] if live else [],"actual_primary_routes":atlas.primary_count if live else 0,"actual_native_home_feeders":atlas.feeder_count if live else 0,"actual_diffuse_dimensions":[2048,2048] if live else [],"actual_normal_dimensions":[2048,2048] if live else [],"source_shader_sha256":SHADER_SHA,"source_normal_sha256":[NORMALS.r82_leaf_normal.sha,NORMALS.r82_track_normal.sha] if live else [],"actual_mature_road_claim":false,"actual_height_or_query_changed":false,"actual_raster_verified":false,"reason":reason}
