extends RefCounted
## Replace one existing live ground material only; preserve terrain mesh,
## vertex positions, native queries, fog/sight and every other material.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Atlas=preload("res://frontier_r142_six_ground_atlas.gd")
const Ground=preload("res://frontier_r142_six_ground.gdshader")
const SHADER_SHA="5c7fafd41386bd8f451b41ca54232b26a8f6505f92cb2c4a073774248370ea25"
const CLOUD_SOURCE="res://art/atmosphere/cloud_bank_shape.res"
const RIDGE_ROCK_SOURCE="res://art/native-r122-ore/boulder_01_diff_2k.jpg.bin"
const RIDGE_ROCK_SHA="90bbaa17c1fe0254d2b0b6e5148264fa834953a72724d566f14af029eebe3ca3"
const CLOUD_SOURCE_SHA="77444cb16cf4952106981daa322ebe94cda5c76a5cb5dfb29108108726747cfb"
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
var r373_ridge_mask:Texture2D
var r373_ridge_rock:Texture2D
var r373_ridge_count:=0
var r373_ridge_checked_tick:=-1
var r373_ridge_attempted:=false
var r373_ridge_trigger_cell:=Vector2i.ZERO
var r373_ridge_trigger_tick:=-1
var r373_rock_reused:=false
var large_restored_atlas:=false
var r102_restored_atlas:=false
func reset():
	if is_instance_valid(land) and land.material_override==current and prior!=null:
		land.material_override=prior
		if terrain!=null and actual_index>=0 and actual_index<terrain.art_materials.size() and terrain.art_materials[actual_index]==current:terrain.art_materials[actual_index]=prior
	land=null;prior=null;current=null;terrain=null;atlas=null;original_mesh=null;normals.clear();actual_index=-1;model_id=0;reason="not_attempted"
	r373_ridge_mask=null;r373_ridge_rock=null;r373_ridge_count=0
	large_restored_atlas=false;r102_restored_atlas=false
	r373_ridge_checked_tick=-1;r373_ridge_attempted=false;r373_ridge_trigger_cell=Vector2i.ZERO;r373_ridge_trigger_tick=-1;r373_rock_reused=false
func _normal(pin:Dictionary)->Texture2D:
	var raw:=FileAccess.get_file_as_bytes(pin.path)
	if raw.size()!=pin.bytes or FileAccess.get_sha256(pin.path)!=pin.sha:return null
	var img:=Image.new()
	if img.load_jpg_from_buffer(raw)!=OK or img.get_width()!=2048 or img.get_height()!=2048 or img.generate_mipmaps(true)!=OK:return null
	return ImageTexture.create_from_image(img)
# Existing exact authored blocked terrain, not a new obstruction. Never
# derive the mask from all non-walkable cells (buildings/stock/water).
# The exact layout manifest is already independently authenticated by Atlas.
func _r373_bind_ridge(v,art,m:ShaderMaterial,earth:Texture2D)->void:
	var map=v.sim.map
	if not art.mask_valid or map.crossroads_ridges.size()!=2164 or map.highland_cells!=map.crossroads_ridges:return
	var image:=Image.create(map.width,map.width,false,Image.FORMAT_R8)
	if image==null:return
	image.fill(Color.BLACK)
	for c:Vector2i in map.crossroads_ridges:
		if not map.crossroads_ridges[c] or map.distance(c)>=map.radius or map.static_solid[map.index(c)]!=1 or map.can_walk(c) or map.artery_cells.has(c) or int(map.stock_cover.get(map.index(c),0))>0:return
		if map.district_cells.any(func(d):return d.has(c)):return
		if art.exact_cpu_legal_image.get_pixelv(c+Vector2i.ONE*map.radius).r>.01:return
		image.set_pixelv(c+Vector2i.ONE*map.radius,Color.WHITE)
	var diffuse:Texture2D=null
	# R350's existing texture is independently hash-checked by its loader;
	# share that object when already loaded, never decode a duplicate.
	if v.r350_six_ore!=null and v.r350_six_ore.model_id==v.sim.get_instance_id():
		var prior_rock:Texture2D=v.r350_six_ore.loader.textures.get("diff")
		if prior_rock!=null and prior_rock.get_size()==Vector2(2048,2048) and prior_rock.resource_name=="R122 same photogrammetry source diff "+RIDGE_ROCK_SHA:
			diffuse=prior_rock;r373_rock_reused=true
	if diffuse==null:
		var raw:=FileAccess.get_file_as_bytes(RIDGE_ROCK_SOURCE)
		if raw.size()!=3672483 or FileAccess.get_sha256(RIDGE_ROCK_SOURCE)!=RIDGE_ROCK_SHA:return
		var rock:=Image.new()
		if rock.load_jpg_from_buffer(raw)!=OK or rock.get_size()!=Vector2i(2048,2048) or rock.generate_mipmaps()!=OK:return
		raw.clear()
		diffuse=ImageTexture.create_from_image(rock)
	var mask:=ImageTexture.create_from_image(image)
	if mask==null or mask.get_size()!=Vector2(337,337) or diffuse==null or diffuse.get_size()!=Vector2(2048,2048):return
	# Same immutable nearest-cell mask texture for inward interpolation;
	# the second photo is the already-bound genuine 2K dirt (no new upload).
	m.set_shader_parameter("highland_mask",mask)
	m.set_shader_parameter("highland_soft",mask)
	m.set_shader_parameter("highland_rock",diffuse)
	m.set_shader_parameter("highland_soil",earth)
	if m.get_shader_parameter("highland_mask")!=mask or m.get_shader_parameter("highland_soft")!=mask or m.get_shader_parameter("highland_rock")!=diffuse or m.get_shader_parameter("highland_soil")!=earth:return
	m.set_shader_parameter("r373_authored_ridge_surface",true)
	r373_ridge_mask=mask;r373_ridge_rock=diffuse;r373_ridge_count=map.crossroads_ridges.size()

# Optional material work after the first genuinely visible authored ridge.
# No opening mask/rock allocation, no background polling once attempted.
func r373_tick(v)->bool:
	if r373_ridge_attempted or current==null or atlas==null or not Scope.active_view(v) or v.sim.get_instance_id()!=model_id or not is_instance_valid(land) or land.material_override!=current:return false
	if v.sim.large_identity():return false # separate 389 ridge mask remains unqualified
	if v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.touch.positions.is_empty() or not v.pending.is_empty():return false
	var frame:int=Engine.get_process_frames()
	if v.r142_keep.r296_frame==frame or (v.r350_six_ore!=null and v.r350_six_ore.last_frame==frame):return false
	if r373_ridge_checked_tick==v.sim.ticks:return false
	r373_ridge_checked_tick=v.sim.ticks
	for c:Vector2i in v.sim.map.crossroads_ridges:
		# Native exact visible cell and actual model both required, not
		# explored history or staff view. No source read until this gate.
		if not v.visible_now(c) or not v.sim._visible(v.seat,c):continue
		r373_ridge_trigger_cell=c;r373_ridge_trigger_tick=v.sim.ticks
		r373_ridge_attempted=true
		_r373_bind_ridge(v,atlas,current,current.get_shader_parameter("track_photo"))
		return true
	return false

func bind(v)->bool:
	return _bind(v,null)

# Exact one-time verified native 389 continuation only. Never expose this
# admission to standalone scenes, arbitrary saved strings or normal Start.
func bind_restored_large(v,checked:Dictionary)->bool:
	if not Scope.active_view(v) or not v.sim.large_identity() or not v.r_native_large_save_mode() or not v.match_paused:return false
	var router:Node=v.get_node_or_null("/root/R121NativeMatchRouter")
	if router==null or not router.pending or not router.native_six_resume_pending or not router.native_six_resume_large or router.r272_pending_count!=router.LARGE_SAVE_MODE:return false
	if not checked.get("ok",false) or checked.get("tick",-1)!=v.sim.ticks or not checked.get("text") is String or checked.text.sha256_text()!=checked.get("sha256",""):return false
	var saved:Dictionary=checked.get("payload",{})
	if not saved.get("ok",false) or not is_same(saved.get("model"),v.sim) or not is_same(saved.get("bot"),v.bots) or saved.get("seed",-1)!=v.session_seed or saved.get("current")!=v.sight_now or saved.get("explored")!=v.sight_then:return false
	var initial=Atlas.restored_large_geometry(v.sim)
	if initial==null:reason="exact restored 389 immutable visual geometry held";return false
	return _bind(v,initial,1)

func _r102_restore_router(v)->bool:
	if OS.has_feature("web") or not OS.get_cmdline_user_args().is_empty() or not Scope.active_view(v) or v.get_tree().current_scene!=v or v.sim.open_identity!=Scope.Model.PARALLEL_MODEL_ID or v.sim.development_profile!=Scope.Model.PARALLEL_MODEL_PROFILE or v.sim.r218_identity() or v.sim.large_identity() or v.r_native_six_practice_mode() or not v.r_native_six_save_mode() or not v.match_paused:return false
	if v.sim.map.get_script()!=Scope.Geometry or v.sim.map.mirror_layout_id!=Scope.Geometry.CANDIDATE_ID or v.sim.map.width!=337 or v.sim.map.radius!=168 or not v.sim.map.hex:return false
	var router:Node=v.get_node_or_null("/root/R121NativeMatchRouter")
	return router!=null and router.pending and router.native_six_resume_pending and not router.native_six_resume_large and not router.native_six_resume_practice and router.r272_pending_count==6 and router.current_count==4 and router.actual_source_view_id!=0 and router.native_six_route_allowed(v)

# Separate one-time authenticated normal337 native continuation. Same
# verified payload and real rebuilt paused world as canonical Save/Continue.
func bind_restored_r102(v,checked:Dictionary)->bool:
	if not _r102_restore_router(v):reason="exact normal R102 restore route held";return false
	if not checked.get("ok",false) or checked.get("tick",-1)!=v.sim.ticks or not checked.get("text") is String or checked.text.sha256_text()!=checked.get("sha256",""):reason="verified normal R102 checkpoint digest held";return false
	var saved:Dictionary=checked.get("payload",{})
	if not saved.get("ok",false) or not is_same(saved.get("model"),v.sim) or not is_same(saved.get("bot"),v.bots) or saved.get("seed",-1)!=6 or v.session_seed!=6 or saved.get("current")!=v.sight_now or saved.get("explored")!=v.sight_then:reason="verified normal R102 live restore state held";return false
	var initial=Atlas.restored_r102_geometry(v.sim)
	if initial==null:reason="exact restored normal R102 immutable visual geometry held";return false
	return _bind(v,initial,2)

func _bind(v,restored_layout,restore_kind:int=0)->bool:
	reset()
	var large:bool=Scope.active_view(v) and v.sim.large_identity()
	var width:int=389 if large else 337
	# Separate explicit admitted restore kinds; ordinary bind still admits
	# only fresh <=2 ticks. A detached arbitrary map is not a restore key.
	var verified_large:bool=large and restore_kind==1 and restored_layout!=null
	var verified_r102:bool=not large and restore_kind==2 and restored_layout!=null and _r102_restore_router(v) and restored_layout!=v.sim.map and restored_layout.get_script()==Scope.Geometry and restored_layout.mirror_layout_id==Scope.Geometry.CANDIDATE_ID and restored_layout.width==337 and restored_layout.radius==168 and restored_layout.hex
	if not Scope.active_view(v) or v.staff_overview or v.sim.map.landscape_profile!="plain" or v.sim.map.width!=width or not v.sim.map.hex or (v.sim.ticks>2 and not (verified_large or verified_r102)) or (restored_layout!=null and not (verified_large or verified_r102)) or (restore_kind!=0 and not (verified_large or verified_r102)):reason="exact fresh six native ground or separate verified native restore required";return false
	if v.terrain_art==null or v.terrain_art.get_script().resource_path not in [OLD_TERRAIN,REGIONAL_TERRAIN] or v.terrain_art.layout!=v.sim.map or v.terrain_art.visibility!=v.sight_texture:reason="exact existing native terrain unavailable";return false
	if v.sight_texture==null or v.sight_texture.get_width()!=width or v.sight_texture.get_height()!=width or v.terrain_art.soft_visibility==null:reason="actual native six sight textures missing";return false
	var found:=v.world.find_child("ContinuousLandscape",true,false) as MeshInstance3D
	if not is_instance_valid(found) or found.mesh==null or not found.material_override is ShaderMaterial:reason="actual continuous native mesh unavailable";return false
	var old:=found.material_override as ShaderMaterial
	if old.shader==null or old.shader.code.sha256_text() not in OLD_SHADER_SHAS or old not in v.terrain_art.art_materials or old.get_shader_parameter("water") or old.get_shader_parameter("decor") or old.get_shader_parameter("sight_cells")!=v.sight_texture or old.get_shader_parameter("sight_soft")!=v.terrain_art.soft_visibility or old.get_shader_parameter("hex_layout")!=true:reason="actual old shader/axial visibility bindings differ";return false
	if (large or verified_r102) and (not old.get_shader_parameter("fog_enabled") or not is_equal_approx(float(old.get_shader_parameter("atlas_radius")),float(v.sim.map.radius)) or not is_equal_approx(float(old.get_shader_parameter("cell_size")),v.CELL) or v.terrain_art.soft_visibility.get_size()!=Vector2(width,width)):
		reason="exact verified native axial fog binding mismatch";return false
	if Ground.code.sha256_text()!=SHADER_SHA:reason="new exact source shader mismatch";return false
	var art=Atlas.new()
	# R402 remains the existing fresh-only routed game. Only allow
	# its already held and independently authenticated static road art.
	if OS.has_feature("web") and not v.sim.r218_identity():art.authorize_r402_web_road(v)
	if not art.build(restored_layout if restored_layout!=null else v.sim.map,v.CELL) or not art.mask_valid or art.primary_count!=18 or art.atlas==null or art.legal_mask==null:reason="authored axial static mask / primary paths unavailable: "+str(art.mask_error);return false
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
	# The existing R95 terrain already loaded the authenticated opaque
	# cloud data on ground and basin. Preserve it when replacing only the
	# ground shader, otherwise 6P's ground and basin show different fog.
	# Never enable the optional effect with an unrecognised texture.
	var cloud:Texture2D=old.get_shader_parameter("cloud_bank_shape")
	var cloud_ready:bool=v.terrain_art.cloud_shroud_enabled and old.get_shader_parameter("realm_cloud_shroud")==true and old.get_shader_parameter("realm_atmosphere")==true and cloud!=null and cloud==v.terrain_art.cloud_bank_shape and cloud.resource_path==CLOUD_SOURCE and cloud.get_size()==Vector2(512,256) and FileAccess.get_sha256(CLOUD_SOURCE)==CLOUD_SOURCE_SHA
	if cloud_ready:
		material.set_shader_parameter("cloud_bank_shape",cloud)
		material.set_shader_parameter("realm_cloud_shroud",true)
		material.set_shader_parameter("r372_inward_hex_fog_edge",true)
		if material.get_shader_parameter("cloud_bank_shape")!=cloud or material.get_shader_parameter("realm_cloud_shroud")!=true or material.get_shader_parameter("r372_inward_hex_fog_edge")!=true:
			material.set_shader_parameter("realm_cloud_shroud",false)
			material.set_shader_parameter("r372_inward_hex_fog_edge",false)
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
	var expected_manifest:String=art.ParallelMap.LARGE_MANIFEST_SHA if large else (art.ParallelMap.MANIFEST_SHA if (art.native_r102_road_profile(v.sim.map) or art.private_r402_road_profile(v.sim.map)) else art.ParallelMap.R218_MANIFEST_SHA)
	var r289:bool=art.exact_road_profile(v.sim.map) and art.source_layout_id==v.sim.map.mirror_layout_id and art.source_manifest_sha==expected_manifest and art.r289_road_atlas!=null and art.r289_road_atlas.get_size()==Vector2(width*2,width*2) and art.r289_road_width==width*2
	if art.private_r402_road_profile(v.sim.map) and not art.r331_track_valid:r289=false
	if r289:material.set_shader_parameter("r289_road_coverage",art.r289_road_atlas)
	material.set_shader_parameter("r289_six_photo_parity",r289)
	var r331:bool=r289 and art.r331_track_valid
	if (large or verified_r102) and (not r331 or art.legal_mask.get_size()!=Vector2(width,width) or art.atlas.get_size()!=Vector2(width,width)):
		reason="exact full-size verified native road and legal masks unavailable";return false
	material.set_shader_parameter("r331_authored_tracks",r331)
	# Same original scans + actual legal physical road mask. No new source
	# texture, geometry, model identity or public Web admission.
	material.set_shader_parameter("r366_six_scan_relief",r331)
	# The original macro B/A also drive remembered colors; the new
	# runtime RG texture is sampled only in current R402 ground.
	var district:bool=r331 and art.private_r402_road_profile(v.sim.map) and art.r402_district_ready and art.r402_district_atlas!=null and art.r402_district_atlas.get_size()==Vector2(width,width)
	if district:material.set_shader_parameter("r402_district_mask",art.r402_district_atlas)
	material.set_shader_parameter("r402_macro_districts",district)
	if district and material.get_shader_parameter("r402_district_mask")!=art.r402_district_atlas:material.set_shader_parameter("r402_macro_districts",false)
	if r289 and material.get_shader_parameter("r289_road_coverage")!=art.r289_road_atlas:reason="exact physical road mask binding mismatch";return false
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
	large_restored_atlas=verified_large;r102_restored_atlas=verified_r102
	original_mesh=land.mesh;original_pose=land.global_transform;actual_index=terrain.art_materials.find(prior);model_id=v.sim.get_instance_id()
	land.material_override=current;terrain.art_materials[actual_index]=current
	reason="" if land.material_override==current else "live ground material mismatch"
	return reason.is_empty()
# Passive current-visible only aggregate. No hidden samples, texture
# bytes or world locations exported. Coarse baseline road exclusion
# is conservative but does not assert exact final raster pixel coverage.
func _r402_district_receipt(v,live:bool)->Dictionary:
	var bound:bool=live and OS.has_feature("web") and v.has_method("r402_web_route_gate_valid") and v.r402_web_route_gate_valid(false) and atlas!=null and atlas.layout==v.sim.map and atlas.private_r402_road_profile(v.sim.map) and atlas.r402_district_ready and current.get_shader_parameter("r402_macro_districts")==true and current.get_shader_parameter("r402_district_mask")==atlas.r402_district_atlas
	var cells:=0;var medium:=0;var lush:=0;var dry:=0
	var sample_grid:Array=[]
	if bound and v._r289_current_aim_ready():
		var rect:Rect2=v.get_viewport().get_visible_rect()
		for y:int in 9:
			var row:Array=[]
			for x:int in 13:
				var p:Vector3=v.ground_on_screen(rect.position+Vector2((float(x)+.5)/13.,(float(y)+.5)/9.)*rect.size)
				var c:Vector2i=v.cell_at(p)
				if v.sim.map.distance(c)>=v.sim.map.radius or not v.visible_now(c) or not v.sim._visible(v.seat,c):row.append(-1);continue
				var cp:Vector2i=c+Vector2i.ONE*int(v.sim.map.radius)
				var legal:float=atlas.exact_cpu_legal_image.get_pixelv(cp).r
				var road:Vector2=atlas.road_at(Vector2(p.x,p.z),c)
				if legal<.25 or legal>=.75 or maxf(road.x,road.y)>.01:row.append(-1);continue
				var w:Vector2=atlas.r402_district_sample(Vector2(p.x,p.z))
				cells+=1
				if maxf(w.x,w.y)>=.35:medium+=1
				if w.x>=.55 and w.x>=w.y:lush+=1;row.append(1)
				elif w.y>=.55 and w.y>w.x:dry+=1;row.append(2)
				else:row.append(0)
			sample_grid.append(row)
	return {"schema":"vc-r402-visible-district-ground/1","actual_bound":bound,"actual_original_base_atlas_sha256":atlas.r402_district_base_sha if bound else "","actual_original_legal_sha256":atlas.r402_district_legal_sha if bound else "","actual_original_r289_road_sha256":atlas.r402_district_road_sha if bound else "","actual_district_mask_sha256":atlas.r402_district_sha if bound else "","actual_mask_dimensions":[337,337] if bound else [],"actual_axial_triangle_interpolation":bound,"source_inward_hex_feather_cell_fraction":.48 if bound else 0.,"source_neighbour_sight_before_legal":bound,"actual_mask_bytes":227138 if bound else 0,"actual_generated_pixels":atlas.r402_district_pixels if bound else 0,"actual_map_local_basis_count":atlas.r402_district_axes.size() if bound else 0,"new_runtime_visual_masks":1 if bound else 0,"new_source_asset_uploads":0,"actual_geometry_or_query_changed":false,"actual_current_eligible_samples":cells,"actual_medium_samples":medium,"actual_strong_lush":lush,"actual_strong_dry":dry,"actual_current_sample_grid":sample_grid,"coarse_road_exclusion_not_raster":true,"actual_raster_verified":false}

func receipt(v)->Dictionary:
	var live:bool=Scope.active_view(v) and v.sim.get_instance_id()==model_id and is_instance_valid(land) and land.material_override==current and land.mesh==original_mesh and land.global_transform.is_equal_approx(original_pose) and terrain!=null and actual_index>=0 and terrain.art_materials[actual_index]==current and current.get_shader_parameter("sight_cells")==v.sight_texture and current.get_shader_parameter("sight_soft")==terrain.soft_visibility and current.get_shader_parameter("civic_legal")==atlas.legal_mask and current.get_shader_parameter("civic_atlas")==atlas.atlas and current.get_shader_parameter("r82_leaf_normal")==normals.get("r82_leaf_normal") and current.get_shader_parameter("r82_track_normal")==normals.get("r82_track_normal") and current.get_shader_parameter("meadow_photo")==v.r70_native_hd.textures.get("meadow_diff") and current.get_shader_parameter("track_photo")==v.r70_native_hd.textures.get("earth_diff")
	var r289:bool=live and current.get_shader_parameter("r289_six_photo_parity") and current.get_shader_parameter("r289_road_coverage")==atlas.r289_road_atlas and atlas.r289_road_width==v.sim.map.width*2
	var r331:bool=r289 and atlas.r331_track_valid and current.get_shader_parameter("r331_authored_tracks")==true
	var r366:bool=r331 and current.get_shader_parameter("r366_six_scan_relief")==true
	var cloud:Texture2D=terrain.cloud_bank_shape if live else null
	var opaque:bool=live and cloud!=null and current.get_shader_parameter("realm_cloud_shroud")==true and current.get_shader_parameter("cloud_bank_shape")==cloud and prior.get_shader_parameter("cloud_bank_shape")==cloud and current.get_shader_parameter("r372_inward_hex_fog_edge")==true
	var ridge:bool=live and r373_ridge_count==2164 and current.get_shader_parameter("r373_authored_ridge_surface")==true and current.get_shader_parameter("highland_mask")==r373_ridge_mask and current.get_shader_parameter("highland_soft")==r373_ridge_mask and current.get_shader_parameter("highland_rock")==r373_ridge_rock and current.get_shader_parameter("highland_soil")==v.r70_native_hd.textures.get("earth_diff")
	return {"r402_macro_districts":_r402_district_receipt(v,live),"private_r402_original_scan_cartway":r366 and atlas.private_r402_road_profile(v.sim.map) and atlas.source_manifest_sha==atlas.ParallelMap.MANIFEST_SHA,"r373_actual_authored_ridge_surface":ridge,"r373_attempted":r373_ridge_attempted,"r373_trigger_tick":r373_ridge_trigger_tick,"r373_trigger_cell":[r373_ridge_trigger_cell.x,r373_ridge_trigger_cell.y] if r373_ridge_attempted else [],"r373_rock_cache_reused":r373_rock_reused,"r373_actual_ridge_cells":r373_ridge_count if ridge else 0,"r373_source_ground_diffuse_dimensions":[2048,2048] if ridge else [],"r373_added_geometry":false,"r373_actual_raster_verified":false,"r372_actual_existing_cloud_bound":opaque,"r372_cloud_source_dimensions":[512,256] if opaque else [],"r372_inward_fade_only":opaque,"r372_original_fog_textures_preserved":live,"r372_actual_raster_verified":false,"native_r102_original_scan_cartway":r366 and atlas.native_r102_road_profile(v.sim.map) and atlas.source_manifest_sha==atlas.ParallelMap.MANIFEST_SHA,"native_large_original_scan_cartway":r366 and atlas.native_large_road_profile(v.sim.map) and atlas.source_manifest_sha==atlas.ParallelMap.LARGE_MANIFEST_SHA,"native_large_restored_immutable_atlas":live and large_restored_atlas and atlas.layout!=v.sim.map,"native_r102_restored_immutable_atlas":live and r102_restored_atlas and r366 and atlas.layout!=v.sim.map and atlas.source_manifest_sha==atlas.ParallelMap.MANIFEST_SHA,"r366_actual_original_scan_relief_bound":r366,"r366_original_diffuse_normal_dimensions":[2048,2048] if r366 else [],"r366_original_roughness_map_bound":false,"r366_terrain_geometry_changed":false,"r366_actual_raster_verified":false,"r331_actual_cartway_channels_bound":r331,"r331_actual_cartway_mask_dimensions":[v.sim.map.width*2,v.sim.map.width*2] if r331 else [],"r331_actual_primary_track_writes":atlas.r331_primary_writes if r331 else 0,"r331_actual_feeder_track_writes":atlas.r331_feeder_writes if r331 else 0,"r331_actual_world_track_centres_m":[-.62,.62] if r331 else [],"r331_original_photo_diffuse_normal_reused":r331,"r331_new_roughness_map_claim":false,"r289_actual_photo_parity":r289,"r289_actual_source_manifest_sha256":atlas.source_manifest_sha if live else "","r289_actual_layout_identity":atlas.source_layout_id if live else "","r289_actual_road_mask_dimensions":[v.sim.map.width*2,v.sim.map.width*2] if r289 else [],"r289_actual_diffuse_and_normal_width":[2048,2048] if r289 else [],"r289_world_photo_scales":[.32,.41] if r289 else [],"r289_original_roughness_map_bound":false,"schema":"vc-r142-six-native-2k-ground/1","actual_bound":live,"actual_same_native_mesh_and_transform":live,"actual_native_hex_mask":live,"actual_mask_dimensions":[v.sim.map.width,v.sim.map.width] if live else [],"actual_primary_routes":atlas.primary_count if live else 0,"actual_native_home_feeders":atlas.feeder_count if live else 0,"actual_diffuse_dimensions":[2048,2048] if live else [],"actual_normal_dimensions":[2048,2048] if live else [],"source_shader_sha256":SHADER_SHA,"source_normal_sha256":[NORMALS.r82_leaf_normal.sha,NORMALS.r82_track_normal.sha] if live else [],"actual_mature_road_claim":false,"actual_height_or_query_changed":false,"actual_raster_verified":false,"reason":reason}
