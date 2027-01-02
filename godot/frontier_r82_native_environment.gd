extends RefCounted
## Exact R51 native presentation only: genuine original source normals and
## two authored CC0 tree species, five overlapping crowns in existing current complete wood masks.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Field=preload("res://frontier_satellite_field_art.gd")
const R332FourPine=preload("res://frontier_r332_six_pine_alpha.gd")
var r332_four_pine=R332FourPine.new()
const ROOT="res://art/native-r82-environment/"
# R85 quality gate: the first actual R83 native browser raster showed
# visibly sparse/speckled Tevy canopy. Retain the prior authentic native
# photo-grove geometry until a distinct matched real pixel pass qualifies
# authored replacement. Keep genuine normal maps and fog unchanged.
const NATIVE_AUTHORED_FOREST_ADMITTED=false
const NATIVE_AUTHORED_FOREST_PILOT_ENABLED=true
const FOREST_QUALITY_HOLD="r149_authored_mature_crown_composition_pending_matched_real_raster_and_pan"
const FOREST_PROFILE="vc-r149-native-authored-mature-crown-composition-private/1"
const R126_LEAF_WRAP_PROFILE="vc-r126-original-leaf-material-lighting/1"
# Optional private candidate ONLY. Preserve genuine official source archive,
# top and all >=16 mips, all RGB; six lower nonzero alpha bytes corrected
# to existing .36 threshold using exact top coverage support. Never public
# until actual matched raster/interaction admission; no blanket alpha gain.
const R114_COVERAGE_PILOT=true
const R114_COVERAGE_PINS:Dictionary={"beech":{"changes":[[22369511,89,92],[22369435,83,92],[22369571,81,92],[22369539,61,92]],"derived_sha":"4045c0d2f2643c57520f412a2826bfe38a2a0fca28b054f6ffcb0ad4178b35e6","source_sha":"293363f686fec3b36a948723cd9dbede098cfd79f3582c1fbfc15bd58e6cec66"},"spruce":{"changes":[[22369587,70,92],[22369599,70,92]],"derived_sha":"222222ac66577b13d311259abed3725daca008de9dd0be19d85cd091870f4742","source_sha":"d3a8500e97aea0759fd5308581ee2d80627d33f020375695bcd73ad78ef35c08"}}
const FOREST_ROOT="res://art/native-r96-forest/"
const MAX_FOREST_GROVES=2
# Use native projected logical height, never an inferred GPU mip.
# Enter only where cards read coherently; retain briefly on pinch zoom,
# then restore exact old native fog/photo representation. No input change.
const MIN_PROJECTED_HEIGHT=42.0
const R149_RETAIN_PROJECTED_HEIGHT=34.0
const R149_GROVE_ROOTS=[Vector2(-.30,-.32),Vector2(.46,-.42),Vector2(.38,.39),Vector2(-.45,.47),Vector2(.08,-.05)]
const R149_GROVE_HEIGHTS=[.99,.66,.87,.72,1.0]
const R149_GROVE_WIDTHS=[1.25,1.18,1.20,1.18,.99]
const LEAF_CUTOFF=.36 # Authored alpha unchanged; threshold-only coverage adjustment.
const GROUND_SHAS=["51d515c373a1611d0a3faeed94d26e6fbd682d1d2202b0a3dc94573dd588ec85","8b909bf9b27d2d09ca765b6d9f5981b7785c70c39b26ee6508675261f2586c09","e6ab7d4922d3af6c2890f1fc7b45c0682461946600c0be3040f61fc61edefef7"]
const NORMALS={"r82_leaf_normal":{"file":"leafy_grass_nor_gl_2k.jpg.bin","bytes":6047262,"sha":"df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45"},"r82_track_normal":{"file":"grass_path_2_nor_gl_2k.jpg.bin","bytes":2506245,"sha":"e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e"}}
const TREES={"spruce":{"path":FOREST_ROOT+"tevy-norway-spruce-lod1-standard.glb","triangles":14282,"surfaces":3,"sha":"2db9348a0eedf550fe8ed60bda8eeb54f40a048a13cff61ae682fed63fb2fbcd","leaf_role":"spruce_needles_lod1","leaf_mips":"spruce-leaf-rgba8-full-mips.bin","mip_sha":"c36d432be380836a5e84e6e557a28d5a6e95021fbc31f1b8642a4a195880a2b1","mip_bytes":3823568,"pixels":2048,"mip_count":11,"prior_pixels":1024,"raw_bytes":22369620,"raw_sha":"d3a8500e97aea0759fd5308581ee2d80627d33f020375695bcd73ad78ef35c08","width":2048,"height":2048},"beech":{"path":FOREST_ROOT+"tevy-european-beech-lod2-standard.glb","triangles":5708,"surfaces":3,"sha":"3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f","leaf_role":"beech_leaves_lod2","leaf_mips":"beech-leaf-rgba8-full-mips.bin","mip_sha":"e3fbf3b5880c1029de3518ad7d412f3a8ee096f7b1f1d3f0462eebcb936278d4","mip_bytes":1747971,"pixels":2048,"mip_count":11,"prior_pixels":512,"raw_bytes":22369620,"raw_sha":"293363f686fec3b36a948723cd9dbede098cfd79f3582c1fbfc15bd58e6cec66","width":2048,"height":2048}}
const BARKS={"spruce":{"file":"spruce-bark-high-source-mips.bin","mip_sha":"6fa312dea908b5765ad1326e065f50cd7b88ed84ac46eb57aee2262a4852d687","mip_bytes":1893179,"raw_bytes":5592412,"raw_sha":"986b90be7acb61ab4fa5a3490943cc2b1557f6083388a5be0ffbd24791937e41","width":512,"height":2048,"mip_count":11,"old_width":128,"old_height":512,"roles":["spruce_branch_lod1","spruce_bark_lod1"]},"beech":{"file":"beech-bark-high-source-mips.bin","mip_sha":"f2ac7d7c8bf88037e5fc9d4a83cba48cba9a13abb52a854d7b3e00b5af9e90f6","mip_bytes":2695592,"raw_bytes":11184812,"raw_sha":"54d6ffabadfff82bc6bb0dc4834b07f9ac5931b2ddc5ab2e305bd75eee6e799a","width":1024,"height":2048,"mip_count":11,"old_width":128,"old_height":256,"roles":["beech_bark_lod2"]}}
const R208_BARK_NORMALS:Dictionary={"beech":{"file":"beech-bark-normal-original-mips.bin","mip_sha":"11963f45e633f98dbbe413ef0e8c5ccf61d76bb32b96a7e4105fb6c82c8b723c","mip_bytes":708001,"raw_sha":"4a9dfa92db0cfeb1b60b3f7a923a27384e0cfd0e740b1b57da66b6238baff8ac","raw_bytes":2796204,"width":512,"height":1024,"mip_count":10,"old_width":128,"old_height":256,"old_path":"res://art/native-r96-forest/tevy-european-beech-lod2-standard_beech_bark_normal_128.png"},"spruce":{"file":"spruce-bark-normal-original-mips.bin","mip_sha":"ff2e23902c9ee8c16d9b79ed625f7bbdc2d5b6555dc4c95531d2c3af148616dc","mip_bytes":712013,"raw_sha":"19d37ad48eff3a20e63775eeffd9a800814144377e0d4d7792517d52e32c33ea","raw_bytes":1398108,"width":256,"height":1024,"mip_count":10,"old_width":128,"old_height":512,"old_path":"res://art/native-r96-forest/tevy-norway-spruce-lod1-standard_spruce_bark_normal_128.png"}}
const GROVE_TRIANGLES=37114
const GROVE_SURFACES=6
const GROVE_SPECIES=["beech","beech","beech","beech","spruce"]
# R200 medium-distance landscape tier: three genuine original lower-LOD
# beech crowns, same authored 2K leaf and high-resolution bark materials.
# Keep the existing total authored geometry cap (2 * 37114), including
# near and medium tiers combined; no higher GPU budget assertion.
const R200_MEDIUM_TRIANGLES=17124
const R200_MEDIUM_SURFACES=3
const R200_MEDIUM_CAP=3
const R200_MIN_HEIGHT=22.
const R200_MAX_HEIGHT=42.
const R200_RETAIN_MIN=18.
const R200_RETAIN_MAX=46.
const R200_ROOTS=[Vector2(-.32,-.30),Vector2(.38,-.20),Vector2(.06,.43)]
const R200_HEIGHTS=[1.,.84,.75]
const R200_WIDTHS=[1.20,1.15,1.25]
var r200_medium:Dictionary={}
var r200_variants:Dictionary={}
var r200_failed:Dictionary={}
var r200_job:Dictionary={}
var normals:Dictionary={}
var species:Dictionary={}
var leaf_textures:Dictionary={}
var bark_textures:Dictionary={}
var r208_bark_normals:Dictionary={}
var r208_bark_normal_errors:Dictionary={}
var bark_materials:Dictionary={}
var beech_shade:StandardMaterial3D
var variants:Dictionary={}
var installed:Dictionary={}
var attempted:Dictionary={}
var source_attempted:=false
var material:ShaderMaterial
var ground_error:=""
var forest_error:=""
var model_id:int=0
var checked_tick:int=-1
# Exact R113 bounded staged preparation. One heavy native operation per
# actual process frame, never a fabricated timer pulse or stale render lease.
const FOREST_LOAD_ORDER=["spruce_leaf","spruce_bark","beech_leaf","beech_bark","spruce_bark_normal","beech_bark_normal"]
var forest_load_phase:String="idle"
var forest_load_index:int=0
var forest_load_compressed:=PackedByteArray()
var forest_load_raw:=PackedByteArray()
var forest_work_frame:int=-1
var forest_reserved_frame:int=-1
var forest_work_trace:Array[Dictionary]=[]
var forest_grove_job:Dictionary={}
var forest_failed_variants:Dictionary={}
var forest_job_generation:int=0
var forest_coverage_verified:Dictionary={}

func reset():
	r332_four_pine.reset()
	normals.clear();species.clear();leaf_textures.clear();bark_textures.clear();r208_bark_normals.clear();r208_bark_normal_errors.clear();bark_materials.clear();variants.clear();installed.clear();attempted.clear();beech_shade=null
	material=null;source_attempted=false;ground_error="";forest_error="";model_id=0;checked_tick=-1
	forest_load_phase="idle";forest_load_index=0;forest_load_compressed.clear();forest_load_raw.clear();forest_work_frame=-1;forest_reserved_frame=-1
	forest_work_trace.clear();forest_grove_job.clear();forest_failed_variants.clear();forest_job_generation=0;forest_coverage_verified.clear()
	r200_medium.clear();r200_variants.clear();r200_failed.clear();r200_job.clear()

func _normal(role:String)->Texture2D:
	var source:Dictionary=NORMALS[role]
	var path:String=ROOT+source.file;var bytes:=FileAccess.get_file_as_bytes(path)
	if bytes.size()!=source.bytes:return null
	var hash_ctx:=HashingContext.new();hash_ctx.start(HashingContext.HASH_SHA256);hash_ctx.update(bytes)
	if hash_ctx.finish().hex_encode()!=source.sha:return null
	var im:=Image.new()
	if im.load_jpg_from_buffer(bytes)!=OK or im.get_width()!=2048 or im.get_height()!=2048:return null
	# Release exact encoded input before building/uploading normal mipmaps.
	bytes.clear()
	if im.generate_mipmaps(true)!=OK:return null
	return ImageTexture.create_from_image(im)

func bind_ground(v)->bool:
	reset()
	if not Scope.scene(v) or not Scope.model(v.sim) or v.staff_overview or v.seat!=0:return false
	var land:=v.world.find_child("ContinuousLandscape",true,false) as MeshInstance3D
	if land==null or not land.material_override is ShaderMaterial:return false
	var m:=land.material_override as ShaderMaterial
	if m.shader==null or m.shader.code.sha256_text()!=GROUND_SHAS[0] or m.get_shader_parameter("water") or m.get_shader_parameter("decor") or m.get_shader_parameter("sight_cells")!=v.sight_texture:
		ground_error="exact actual land/sight binding unavailable";return false
	if m.get_shader_parameter("meadow_photo")!=v.r70_native_hd.textures.get("meadow_diff") or m.get_shader_parameter("track_photo")!=v.r70_native_hd.textures.get("earth_diff"):
		ground_error="R70 actual original two 2K diffuse maps missing";return false
	for role:String in NORMALS:
		var tex:=_normal(role)
		if tex==null:ground_error="exact normal bytes missing "+role;normals.clear();return false
		normals[role]=tex
	for role:String in normals:m.set_shader_parameter(role,normals[role])
	for role:String in normals:
		if m.get_shader_parameter(role)!=normals[role]:ground_error="actual normal binding mismatch";return false
	m.set_shader_parameter("r82_native_detail",true);m.set_shader_parameter("r98_natural_landscape",true);material=m;model_id=v.sim.get_instance_id()
	return true

func _walk(node:Node,parent:Transform3D,rows:Array)->bool:
	if node is CollisionObject3D or node is Camera3D or node is Light3D or node is AnimationPlayer:return false
	var t:Transform3D=parent*(node.transform if node is Node3D else Transform3D.IDENTITY)
	if node is MeshInstance3D:
		if node.mesh==null or node.mesh.get_surface_count()<1:return false
		for slot:int in node.mesh.get_surface_count():
			var mat:=node.get_active_material(slot) as StandardMaterial3D
			if mat==null:return false
			var a:Array=node.mesh.surface_get_arrays(slot)
			if a[Mesh.ARRAY_INDEX]==null or a[Mesh.ARRAY_INDEX].size()%3!=0:return false
			rows.append({"mesh":node.mesh,"slot":slot,"transform":t,"material":mat,"triangles":int(a[Mesh.ARRAY_INDEX].size()/3)})
	for child:Node in node.get_children():
		if not _walk(child,t,rows):return false
	return true

func _corners(b:AABB)->Array[Vector3]:
	var out:Array[Vector3]=[]
	for x:float in [b.position.x,b.end.x]:
		for y:float in [b.position.y,b.end.y]:
			for z:float in [b.position.z,b.end.z]:out.append(Vector3(x,y,z))
	return out

# Exact decoded source only. No downsample, opacity changes or partial install.
func _r113_hash_matches(bytes:PackedByteArray,expected:String)->bool:
	var ctx:=HashingContext.new()
	return ctx.start(HashingContext.HASH_SHA256)==OK and ctx.update(bytes)==OK and ctx.finish().hex_encode()==expected

func _r113_begin_work()->int:
	var frame:int=Engine.get_process_frames()
	if forest_work_frame==frame or forest_reserved_frame==frame:return -1
	forest_work_frame=frame
	return Time.get_ticks_usec()

func _r113_record_work(v,label:String,started:int,ok:bool):
	if forest_work_trace.size()>=64:forest_work_trace.pop_front()
	forest_work_trace.append({"actual_native_process_frame":forest_work_frame,"actual_native_tick":v.sim.ticks,"operation":label,"actual_duration_usec":maxi(0,Time.get_ticks_usec()-started),"completed":ok,"generation":forest_job_generation})

func _r113_clear_unmounted_source():
	forest_load_compressed.clear();forest_load_raw.clear();species.clear();leaf_textures.clear();bark_textures.clear();r208_bark_normals.clear();r208_bark_normal_errors.clear();bark_materials.clear();beech_shade=null;forest_coverage_verified.clear()

func _r113_source_hold(why:String):
	# Source failure never retries within model. No authored grove is installed
	# until complete source and mesh checks pass; prior actual photo stock stays.
	_r113_clear_unmounted_source();forest_grove_job.clear()
	forest_load_phase="held";source_attempted=true;forest_error=why

func _r113_cancel_incomplete():
	forest_grove_job.clear()
	if forest_load_phase not in ["idle","ready","held"]:
		_r113_clear_unmounted_source()
		forest_load_phase="idle";forest_load_index=0;source_attempted=false

func _r113_texture_step()->bool:
	var item:String=FOREST_LOAD_ORDER[forest_load_index]
	var role:String=item.get_slice("_",0)
	var leaf:bool=item.ends_with("_leaf")
	var is_normal:bool=item.ends_with("_normal")
	var pin:Dictionary=TREES[role] if leaf else R208_BARK_NORMALS[role] if is_normal else BARKS[role]
	var path:String=FOREST_ROOT+String(pin.leaf_mips if leaf else pin.file)
	match forest_load_phase:
		"compressed":
			forest_load_compressed=FileAccess.get_file_as_bytes(path)
			if forest_load_compressed.size()!=pin.mip_bytes or not _r113_hash_matches(forest_load_compressed,pin.mip_sha):return false
			forest_load_phase="decompress"
		"decompress":
			forest_load_raw=forest_load_compressed.decompress(int(pin.raw_bytes),FileAccess.COMPRESSION_ZSTD)
			forest_load_compressed.clear()
			if forest_load_raw.size()!=pin.raw_bytes:return false
			forest_load_phase="raw_sha"
		"raw_sha":
			if not _r113_hash_matches(forest_load_raw,pin.raw_sha):return false
			forest_load_phase="coverage_sha" if leaf and R114_COVERAGE_PILOT else "upload"
		"coverage_sha":
			# Actual exact source hash verified on previous separate process frame.
			# Change only explicitly verified nonzero alpha bytes; no RGB, source
			# archive or full-resolution change. Extra derivative SHA is one
			# actual staged operation, never double-load or create a new asset.
			if not leaf or not R114_COVERAGE_PILOT or not R114_COVERAGE_PINS.has(role):return false
			var cp:Dictionary=R114_COVERAGE_PINS[role]
			if cp.source_sha!=pin.raw_sha or forest_load_raw.size()!=pin.raw_bytes:return false
			for change:Array in cp.changes:
				var at:int=change[0];var prior:int=change[1];var next:int=change[2]
				if at<0 or at>=forest_load_raw.size() or posmod(at,4)!=3 or prior<=0 or prior>=92 or next!=92 or forest_load_raw[at]!=prior:return false
				forest_load_raw[at]=next
			if not _r113_hash_matches(forest_load_raw,cp.derived_sha):return false
			forest_coverage_verified[role]={"actual_original_raw_sha_verified":cp.source_sha,"actual_derived_raw_sha_verified":cp.derived_sha,"actual_corrected_alpha_bytes":cp.changes.size()}
			forest_load_phase="upload"
		"upload":
			if leaf and R114_COVERAGE_PILOT and not forest_coverage_verified.has(role):return false
			var im:=Image.create_from_data(int(pin.width),int(pin.height),true,Image.FORMAT_RGBA8,forest_load_raw)
			if im==null or not im.has_mipmaps() or im.get_mipmap_count()!=pin.mip_count:return false
			var tex:=ImageTexture.create_from_image(im)
			if tex==null or tex.get_width()!=pin.width or tex.get_height()!=pin.height:return false
			if leaf:leaf_textures[role]=tex
			elif is_normal:r208_bark_normals[role]=tex
			else:bark_textures[role]=tex
			forest_load_raw.clear();forest_load_index+=1
			forest_load_phase="species_spruce" if forest_load_index==FOREST_LOAD_ORDER.size() else "compressed"
		_:return false
	return true

func _r107_qualified_bark(role:String,original:StandardMaterial3D)->StandardMaterial3D:
	# Exact known opaque texture band, shared same mapped high-res color.
	# Original geometry/UV and scalar normal strength/PBR stay original.
	# R208 shares the same genuine normalized source atlas normal, no flip.
	var pin:Dictionary=BARKS[role]
	if original.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or original.resource_name not in pin.roles or original.albedo_texture==null or original.albedo_texture.get_width()!=pin.old_width or original.albedo_texture.get_height()!=pin.old_height:return null
	if bark_materials.has(original):return bark_materials[original]
	if not bark_textures.has(role):return null
	var bark:=original.duplicate() as StandardMaterial3D
	if bark==null:return null
	bark.albedo_texture=bark_textures[role]
	var np:Dictionary=R208_BARK_NORMALS[role]
	var normal:Texture2D=r208_bark_normals.get(role)
	if normal!=null:
		if original.normal_enabled and original.normal_texture!=null and original.normal_texture.resource_path==np.old_path and original.normal_texture.get_size()==Vector2(np.old_width,np.old_height) and normal.get_size()==Vector2(np.width,np.height):
			bark.normal_texture=normal
		else:r208_bark_normal_errors[role]="actual original native normal texture identity/dimensions mismatch; prior normal retained"
	bark.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	bark_materials[original]=bark
	return bark

func _qualified_leaf(role:String,original:StandardMaterial3D)->StandardMaterial3D:
	# Exact converted authored leaf material; no generated opaque card or
	# new silhouette. Source visible top-mip RGBA preserved, transparent RGB
	# border fill and alpha-weighted lower mips preserve authentic coverage.
	var pin:Dictionary=TREES[role]
	if original.resource_name!=pin.leaf_role or original.transparency!=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR or original.albedo_texture==null or original.albedo_texture.get_width()!=pin.prior_pixels or original.albedo_texture.get_height()!=pin.prior_pixels:return null
	if original.cull_mode!=BaseMaterial3D.CULL_DISABLED:return null
	# Genuine authored 2048² source; optional private six-byte derived tiny mip correction explicitly verified, top unchanged.
	var tex:=leaf_textures.get(role) as Texture2D
	if tex==null or tex.get_width()!=pin.width or tex.get_height()!=pin.height:return null
	var leaf:=original.duplicate() as StandardMaterial3D
	if leaf==null:return null
	leaf.albedo_texture=tex
	leaf.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	leaf.alpha_scissor_threshold=LEAF_CUTOFF
	leaf.cull_mode=BaseMaterial3D.CULL_DISABLED
	leaf.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	# R100 raster shows black/jagged foliage even with qualified source.
	# Retain original diffuse spatial detail and exact all-mip alpha; the
	# R101 color-grade removes excessive darkening, not invented opacity.
	# Authored vertex arrays untouched. Avoid double multiplying their
	# strong grayscale AO over already-dark photographed leaf color.
	leaf.vertex_color_use_as_albedo=false
	leaf.albedo_color=Color.WHITE
	# R126: native GLES3 implements Lambert wrap in 4.6.3. Two-sided
	# foliage gets a broad direct-light lobe without false alpha coverage,
	# additional geometry, or pretending Compatibility supports real SSS.
	# Moderate roughness preserves directional crown contrast and suppresses
	# specular glitter; same original tangent-space normal texture retained.
	leaf.diffuse_mode=BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
	leaf.shading_mode=BaseMaterial3D.SHADING_MODE_PER_PIXEL
	leaf.metallic=0.;leaf.metallic_specular=.025;leaf.roughness=.76
	leaf.normal_scale=.32
	leaf.emission_enabled=true
	leaf.emission_operator=BaseMaterial3D.EMISSION_OP_MULTIPLY
	leaf.emission_texture=tex;leaf.emission=Color(.88,.96,.83)
	# Lower constant emission so actual direct light can articulate volume.
	leaf.emission_energy_multiplier=.23
	if role=="beech":
		beech_shade=leaf.duplicate() as StandardMaterial3D
		if beech_shade==null:return null
		beech_shade.albedo_color=Color(.83,.95,.87)
		beech_shade.emission=Color(.76,.88,.73)
		beech_shade.emission_energy_multiplier=.19
	leaf_textures[role]=tex
	return leaf

func _r113_load_one_species(role:String)->bool:
	var s:Dictionary=TREES[role]
	var path:String=s.path
	if not ResourceLoader.exists(path,"PackedScene"):forest_error="authentic tree import unavailable "+role;return false
	var pack:=ResourceLoader.load(path,"PackedScene") as PackedScene
	if pack==null:return false
	var tree:=pack.instantiate()
	var rows:Array=[]
	var ok:=_walk(tree,Transform3D.IDENTITY,rows)
	tree.free()
	if not ok or rows.size()!=s.surfaces:forest_error="actual imported tree surface count mismatch "+role;return false
	var total:=0;var first:=true;var b:=AABB();var alpha_count:=0
	for row:Dictionary in rows:
		total+=int(row.triangles)
		if row.material.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR:
			var leaf:=_qualified_leaf(role,row.material)
			if leaf==null:forest_error="actual authentic alpha mip material unavailable "+role;return false
			row.material=leaf
			alpha_count+=1
		else:
			var bark:=_r107_qualified_bark(role,row.material)
			if bark==null:forest_error="actual exact bark material/atlas unavailable "+role;return false
			row.material=bark
		for corner:Vector3 in _corners(row.mesh.get_aabb()):
			var q:Vector3=row.transform*corner
			if first:b=AABB(q,Vector3.ZERO);first=false
			else:b=b.expand(q)
	if total!=s.triangles or alpha_count!=1 or b.size.y<10. or minf(b.size.x,b.size.z)<3.:
		forest_error="actual authored tree source invalid "+role;return false
	species[role]={"rows":rows,"bounds":b}
	return true

func _r113_species_step(v)->bool:
	if forest_load_phase=="ready":return species.size()==2 and beech_shade!=null and leaf_textures.size()==2 and bark_textures.size()==2 and (not R114_COVERAGE_PILOT or forest_coverage_verified.size()==2)
	if forest_load_phase=="held":return false
	var started:=_r113_begin_work()
	if started<0:return false
	if forest_load_phase=="idle":
		source_attempted=true;forest_load_phase="compressed";forest_load_index=0;forest_job_generation+=1
	var label:String=forest_load_phase
	var ok:=false
	if forest_load_phase in ["species_spruce","species_beech"]:
		var role:String="spruce" if forest_load_phase=="species_spruce" else "beech"
		ok=_r113_load_one_species(role)
		if ok:
			forest_load_phase="species_beech" if role=="spruce" else "ready"
			if forest_load_phase=="ready":ok=species.size()==2 and beech_shade!=null and leaf_textures.size()==2 and bark_textures.size()==2 and (not R114_COVERAGE_PILOT or forest_coverage_verified.size()==2)
	else:
		label=String(FOREST_LOAD_ORDER[forest_load_index])+":"+forest_load_phase
		ok=_r113_texture_step()
	_r113_record_work(v,label,started,ok)
	if not ok:
		# Optional higher original normal never disables a healthy previously
		# admitted forest color/geometry; mark exact failure and retain old normal.
		if forest_load_index<FOREST_LOAD_ORDER.size() and String(FOREST_LOAD_ORDER[forest_load_index]).ends_with("_normal") and forest_load_phase not in ["species_spruce","species_beech","ready"]:
			var role:String=String(FOREST_LOAD_ORDER[forest_load_index]).get_slice("_",0)
			r208_bark_normal_errors[role]="exact original normal stage unavailable "+label
			forest_load_compressed.clear();forest_load_raw.clear()
			forest_load_index+=1
			forest_load_phase="species_spruce" if forest_load_index==FOREST_LOAD_ORDER.size() else "compressed"
		else:_r113_source_hold(forest_error if not forest_error.is_empty() else "exact staged forest source unavailable "+label)
	# A later actual process frame may build geometry. No catch-up work here.
	return false


func _r113_grove_variant(key:int,max_height:float)->String:
	return "%d:%.1f"%[key,floorf(minf(max_height,3.35)*10.)/10.]

func _r113_grove_step(v,stock_id:int,key:int,max_height:float)->ArrayMesh:
	# Exact overlapping authored trees and material groups, old transforms
	# retained. Build privately over frames and never reveal partial geometry.
	var height:float=floorf(minf(max_height,3.35)*10.)/10.
	var id:String=_r113_grove_variant(key,max_height)
	if height<1.5:forest_failed_variants[id]=true;return null
	if variants.has(id):return variants[id]
	if forest_failed_variants.has(id):return null
	var started:=_r113_begin_work()
	if started<0:return null
	if forest_grove_job.is_empty() or forest_grove_job.variant!=id or forest_grove_job.stock_id!=stock_id:
		forest_grove_job={"variant":id,"stock_id":stock_id,"phase":"append","tree_index":0,"groups":{},"material_index":0}
	var phase:String=forest_grove_job.phase
	var groups:Dictionary=forest_grove_job.groups
	if phase=="append":
		# Authentic source geometry, broad mature leading beech and irregular
		# younger crowns rather than five near-identical silhouettes. Root
		# positions are fixed composition, not map scatter. Runtime complete
		# stock AABB/visibility gate below still rejects unsafe fits.
		var roots:Array=R149_GROVE_ROOTS
		var heights:Array=R149_GROVE_HEIGHTS
		var widths:Array=R149_GROVE_WIDTHS
		var k:int=forest_grove_job.tree_index
		var data:Dictionary=species[GROVE_SPECIES[k]]
		var b:AABB=data.bounds
		var scale_by:float=height*float(heights[k])/b.size.y
		var center:=Vector3(b.get_center().x,b.position.y,b.get_center().z)
		var root_xy:Vector2=roots[k]
		var xy:Vector2=root_xy.rotated(float(key)*.61)
		var rotation:=Basis(Vector3.UP,float(key)*1.17+float(k)*2.39996)*Basis.from_scale(Vector3(float(widths[k])*scale_by,scale_by,float(widths[k])*scale_by))
		var placement:=Transform3D(rotation,Vector3(xy.x,0.,xy.y)-rotation*center)
		for row:Dictionary in data.rows:
			var mat:StandardMaterial3D=row.material
			if GROVE_SPECIES[k]=="beech" and k in [1,3] and mat.albedo_texture==leaf_textures.get("beech"):mat=beech_shade
			if not groups.has(mat):
				var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(mat)
				groups[mat]=st
			var tool:SurfaceTool=groups[mat]
			tool.append_from(row.mesh,int(row.slot),placement*row.transform)
		forest_grove_job.tree_index=k+1
		if forest_grove_job.tree_index==GROVE_SPECIES.size():
			forest_grove_job.phase="commit";forest_grove_job["result"]=ArrayMesh.new();forest_grove_job["material_keys"]=groups.keys()
		_r113_record_work(v,"grove_append_tree:"+str(k),started,true)
		return null
	var result:ArrayMesh=forest_grove_job.result
	if phase=="commit":
		var group_index:int=forest_grove_job.material_index
		var keys:Array=forest_grove_job.material_keys
		var mat:StandardMaterial3D=keys[group_index]
		var tool:SurfaceTool=groups[mat]
		tool.index();tool.commit(result)
		forest_grove_job.material_index=group_index+1
		if forest_grove_job.material_index==keys.size():forest_grove_job.phase="verify"
		_r113_record_work(v,"grove_commit_material:"+str(group_index),started,true)
		return null
	var tris:=0
	for j:int in range(result.get_surface_count()):
		var a:Array=result.surface_get_arrays(j)
		tris+=int(a[Mesh.ARRAY_INDEX].size()/3)
	var ok:bool=phase=="verify" and tris==GROVE_TRIANGLES and result.get_surface_count()==GROVE_SURFACES
	_r113_record_work(v,"grove_verify_complete",started,ok)
	forest_grove_job.clear()
	if not ok:forest_failed_variants[id]=true;return null
	if variants.size()>=4:variants.erase(variants.keys()[0])
	variants[id]=result
	# Mount only on a later actual frame after re-evaluating current stock.
	return null


func _current(v,c:Vector2i)->bool:return v.visible_now(c) and v.sim._visible(v.seat,c)

func _within_stock(v,pile:Dictionary,m:Mesh)->bool:
	# Exact square 4P native cell rectangle; conservatively include all
	# touched cells of the actual mesh AABB, not just tree roots or vertices.
	if v.sim.map.hex or not v.sim.map.stock_mask.has(pile.pos):return false
	var mask:Array=v.sim.map.stock_mask[pile.pos]
	if mask.is_empty() or not mask.all(func(c):return _current(v,c)):return false
	var b:AABB=m.get_aabb();var p:Vector3=v.where(pile.pos)
	var lo:Vector2i=v.cell_at(p+b.position-Vector3(.001,0.,.001));var hi:Vector2i=v.cell_at(p+b.end+Vector3(.001,0.,.001))
	for x:int in range(lo.x,hi.x+1):
		for y:int in range(lo.y,hi.y+1):
			if Vector2i(x,y) not in mask:return false
	return true

func _in_camera(v,pile:Dictionary)->bool:
	var center:Vector3=v.where(pile.pos)+Vector3.UP
	return not v.camera.is_position_behind(center) and v.get_viewport().get_visible_rect().grow(64.).has_point(v.camera.unproject_position(center))

func _canopy_resolvable(v,pile:Dictionary,m:Mesh,retain:bool=false)->bool:
	var center:Vector3=v.where(pile.pos)
	var max_y:float=m.get_aabb().end.y
	var a:Vector2=v.camera.unproject_position(center)
	var b:Vector2=v.camera.unproject_position(center+Vector3.UP*max_y)
	# Retain the proven dense native photo representation at far zoom
	# where leaf coverage cannot be sensibly resolved.
	return a.distance_to(b)>=(R149_RETAIN_PROJECTED_HEIGHT if retain else MIN_PROJECTED_HEIGHT)

# R332 shared exact source/stock gate contract. This native 4P adapter
# intentionally does not use the six-player hex mask or a new map identity.
func _r293_scope(v)->bool:
	return Scope.active_view(v) and v.sim.get_instance_id()==model_id and not v.orientation_suspended

func _r293_stock(v,id:int)->MeshInstance3D:
	if not _r293_scope(v) or id<0 or id>=v.sim.stock.size() or not v.resource_views.has(id) or installed.has(id) or r200_medium.has(id):return null
	var p:Dictionary=v.sim.stock[id]
	if p.kind!=1 or p.owner!=v.seat or p.source>=0 or p.left<=0 or id not in v.sim.players[v.seat].stocks or Field.is_field(v,id) or not v.sim.map.stock_mask.has(p.pos) or not _in_camera(v,p):return null
	var mask:Array=v.sim.map.stock_mask[p.pos]
	if mask.is_empty() or not mask.all(func(c):return _current(v,c)):return null
	var pieces:Array=v.resource_views[id]
	if pieces.size()!=1 or not pieces[0] is MeshInstance3D:return null
	var n:MeshInstance3D=pieces[0]
	if not n.is_visible_in_tree() or not n.has_meta("belt_photo_mesh") or not n.has_meta("belt_original_mesh") or n.mesh!=n.get_meta("belt_photo_mesh") or n.global_position.distance_to(v.where(p.pos))>.001 or not n.global_transform.basis.is_equal_approx(Basis.IDENTITY) or not _within_stock(v,p,n.mesh):return null
	return n if _r200_height(v,p,n.mesh)>=R200_RETAIN_MIN else null

func _r332_four_receipt(v)->Dictionary:
	var result:Dictionary=r332_four_pine.receipt(self,v)
	result["schema"]="vc-r332-four-original-pine-alpha-aware-fallback/1"
	return result

func _r332_release_stock(id:int):
	# A same-node material override cannot migrate onto an authored
	# multi-surface replacement (or make an authored grove look like pine).
	if r332_four_pine.bound.has(id):r332_four_pine._restore(id)

func refresh(v):
	# Existing visibility/retirement always runs. Only the shared heavy-load
	# gate defers when the initial castle material reserved this real frame.
	forest_reserved_frame=v.r82_native_architecture.last_upload_frame
	if not Scope.active_view(v) or v.sim.get_instance_id()!=model_id:
		if r332_four_pine.stage!="compressed" or not r332_four_pine.bound.is_empty():r332_four_pine.reset()
		_r113_cancel_incomplete();r200_job.clear();return
	# Always retire on scope/fog/mesh/camera changes, even without a new tick.
	# The same bounded source mip helper runs before optional grove work; the
	# original authored raster hold and all existing authored tiers stay.
	if r332_four_pine.step(self,v):return
	if checked_tick==v.sim.ticks:return
	checked_tick=v.sim.ticks
	if not NATIVE_AUTHORED_FOREST_ADMITTED and not NATIVE_AUTHORED_FOREST_PILOT_ENABLED:
		# Defensive same-session restore; new scene naturally retains the
		# original native parent-managed full-current photo fallback.
		for id:int in installed.keys():
			var row:Dictionary=installed[id]
			if is_instance_valid(row.piece):
				row.piece.set_meta("belt_photo_mesh",row.prior_photo)
				if row.piece.mesh==row.mesh:row.piece.mesh=row.prior_photo
		installed.clear()
		for id:int in r200_medium.keys():_r200_restore(id)
		r200_job.clear()
		_r113_cancel_incomplete()
		return
	# Retire off-camera or no-longer-current presentations to their exact
	# old native photo metadata; native fog fallback already restored by
	# parent refresh. Cache healthy authored meshes, not hidden world state.
	for id:int in installed.keys():
		var row:Dictionary=installed[id];var pile:Dictionary=v.sim.stock[id]
		if is_instance_valid(row.piece) and pile.left>0 and pile.owner==v.seat and _in_camera(v,pile) and _within_stock(v,pile,row.mesh) and _canopy_resolvable(v,pile,row.mesh,true):continue
		if is_instance_valid(row.piece):
			row.piece.set_meta("belt_photo_mesh",row.prior_photo)
			if row.piece.mesh==row.mesh:row.piece.mesh=row.prior_photo
		installed.erase(id);attempted.erase(id)
	# Existing own and naturally explored current stock only. Never reveal
	# hidden/depleted identities or touch stock quantities/collision/path.
	_r200_retire(v)
	if installed.size()>=MAX_FOREST_GROVES:
		forest_grove_job.clear();r200_job.clear();return
	var current_ids:Array=[]
	for id:int in v.resource_views:
		var p:Dictionary=v.sim.stock[id]
		if p.owner==v.seat and p.kind==1 and p.left>0 and _in_camera(v,p) and v.sim.map.stock_mask.has(p.pos) and v.sim.map.stock_mask[p.pos].all(func(c):return _current(v,c)):current_ids.append(id)
	var center:Vector2=v.get_viewport().get_visible_rect().get_center()
	current_ids.sort_custom(func(a,b):return v.camera.unproject_position(v.where(v.sim.stock[a].pos)).distance_squared_to(center)<v.camera.unproject_position(v.where(v.sim.stock[b].pos)).distance_squared_to(center))
	if not forest_grove_job.is_empty() and current_ids.has(forest_grove_job.stock_id):
		var pending_id:int=forest_grove_job.stock_id
		current_ids.erase(pending_id);current_ids.push_front(pending_id)
	var has_eligible:=false
	for id:int in current_ids:
		if installed.size()>=MAX_FOREST_GROVES:break
		if attempted.has(id) or r200_medium.has(id):continue
		var pile:Dictionary=v.sim.stock[id]
		if pile.owner!=v.seat:continue
		if pile.kind!=1 or pile.source>=0 or pile.left<=0 or pile.owner<0 or id not in v.sim.players[pile.owner].stocks or Field.is_field(v,id):continue
		if not _in_camera(v,pile) or not v.sim.map.stock_mask.has(pile.pos) or not v.sim.map.stock_mask[pile.pos].all(func(c):return _current(v,c)):continue
		var pieces:Array=v.resource_views[id]
		if pieces.size()!=1 or not pieces[0] is MeshInstance3D:continue
		var mi:MeshInstance3D=pieces[0]
		if not mi.is_visible_in_tree() or not mi.has_meta("belt_photo_mesh") or not mi.has_meta("belt_original_mesh") or mi.mesh!=mi.get_meta("belt_photo_mesh") or mi.global_position.distance_to(v.where(pile.pos))>.001 or not mi.global_transform.basis.is_equal_approx(Basis.IDENTITY):continue
		var old:Mesh=mi.mesh
		if not _canopy_resolvable(v,pile,old):continue
		has_eligible=true
		if not _r113_species_step(v):return
		var key:int=posmod(hash(pile.pos),4)
		var height:float=old.get_aabb().end.y
		var variant:String=_r113_grove_variant(key,height)
		var grove:=_r113_grove_step(v,id,key,height)
		if grove==null:
			if forest_failed_variants.has(variant):attempted[id]=true;continue
			return
		if not _within_stock(v,pile,grove):attempted[id]=true;continue
		if not _canopy_resolvable(v,pile,grove):continue
		var install_started:=_r113_begin_work()
		if install_started<0:return
		attempted[id]=true
		_r200_room_for_near()
		# Existing refresh automatically returns to original per-fragment
		# fog mesh if entire current mask is no longer visible.
		_r332_release_stock(id)
		mi.set_meta("belt_photo_mesh",grove);mi.mesh=grove
		mi.material_override=null;mi.scale=Vector3.ONE
		installed[id]={"mesh":grove,"piece":mi,"prior_photo":old}
		_r113_record_work(v,"grove_atomic_full_mount",install_started,true)
		# At most one new installed mesh per actual native tick; bounded work.
		break
	if not has_eligible and not _r200_refresh(v):_r113_cancel_incomplete()

# Medium-tier uses actual current stock resource mesh, never a new blocker,
# resource, collision shape or visual impostor. Same native fallback
# mesh metadata and complete-current-fog fit as the original near tier.
func _r200_height(v,pile:Dictionary,m:Mesh)->float:
	var base:Vector3=v.where(pile.pos)
	return v.camera.unproject_position(base).distance_to(v.camera.unproject_position(base+Vector3.UP*m.get_aabb().end.y))
func _r200_range(v,pile:Dictionary,m:Mesh,retain:bool=false)->bool:
	var h:float=_r200_height(v,pile,m)
	return h>=(R200_RETAIN_MIN if retain else R200_MIN_HEIGHT) and h<(R200_RETAIN_MAX if retain else R200_MAX_HEIGHT)
func _r200_budget()->int:
	return GROVE_TRIANGLES*MAX_FOREST_GROVES-GROVE_TRIANGLES*installed.size()-R200_MEDIUM_TRIANGLES*r200_medium.size()
func _r200_restore(id:int)->void:
	if not r200_medium.has(id):return
	var row:Dictionary=r200_medium[id]
	if is_instance_valid(row.piece):
		row.piece.set_meta("belt_photo_mesh",row.prior_photo)
		if row.piece.mesh==row.mesh:row.piece.mesh=row.prior_photo
	r200_medium.erase(id)
func _r200_room_for_near()->void:
	while _r200_budget()<GROVE_TRIANGLES and not r200_medium.is_empty():
		_r200_restore(int(r200_medium.keys()[-1]))
func _r200_retire(v)->void:
	for id:int in r200_medium.keys():
		var r:Dictionary=r200_medium[id]
		if id>=0 and id<v.sim.stock.size():
			var pile:Dictionary=v.sim.stock[id]
			if is_instance_valid(r.piece) and pile.left>0 and pile.owner==v.seat and _in_camera(v,pile) and _within_stock(v,pile,r.mesh) and _r200_range(v,pile,r.mesh,true):continue
		_r200_restore(id)
func _r200_variant(key:int,height:float)->String:
	return "%d:%.1f"%[key,floorf(minf(height,3.35)*10.)/10.]
func _r200_grove_step(v,stock_id:int,key:int,max_height:float)->ArrayMesh:
	var id:String=_r200_variant(key,max_height)
	if r200_variants.has(id):return r200_variants[id]
	if r200_failed.has(id):return null
	var height:float=floorf(minf(max_height,3.35)*10.)/10.
	if height<1.5:r200_failed[id]=true;return null
	var started:int=_r113_begin_work()
	if started<0:return null
	if r200_job.is_empty() or r200_job.variant!=id or r200_job.stock_id!=stock_id:
		r200_job={"variant":id,"stock_id":stock_id,"phase":"append","tree_index":0,"groups":{},"material_index":0}
	var groups:Dictionary=r200_job.groups
	var phase:String=r200_job.phase
	if phase=="append":
		var k:int=r200_job.tree_index
		var data:Dictionary=species["beech"]
		var bounds:AABB=data.bounds
		var scale_by:float=height*float(R200_HEIGHTS[k])/bounds.size.y
		var center:=Vector3(bounds.get_center().x,bounds.position.y,bounds.get_center().z)
		var xy:Vector2=Vector2(R200_ROOTS[k]).rotated(float(key)*.61)
		var rotation:=Basis(Vector3.UP,float(key)*1.17+float(k)*2.39996)*Basis.from_scale(Vector3(float(R200_WIDTHS[k])*scale_by,scale_by,float(R200_WIDTHS[k])*scale_by))
		var place:=Transform3D(rotation,Vector3(xy.x,0.,xy.y)-rotation*center)
		for row:Dictionary in data.rows:
			var mat:StandardMaterial3D=row.material
			if k==1 and mat.albedo_texture==leaf_textures.get("beech"):mat=beech_shade
			if not groups.has(mat):
				var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(mat);groups[mat]=st
			var tool:SurfaceTool=groups[mat]
			tool.append_from(row.mesh,int(row.slot),place*row.transform)
		r200_job.tree_index=k+1
		if r200_job.tree_index==3:
			r200_job.phase="commit";r200_job["result"]=ArrayMesh.new();r200_job["material_keys"]=groups.keys()
		_r113_record_work(v,"r200_medium_append_tree:"+str(k),started,true)
		return null
	var mesh:ArrayMesh=r200_job.result
	if phase=="commit":
		var k:int=r200_job.material_index
		var keys:Array=r200_job.material_keys
		var tool:SurfaceTool=groups[keys[k]]
		tool.index();tool.commit(mesh)
		r200_job.material_index=k+1
		if r200_job.material_index==keys.size():r200_job.phase="verify"
		_r113_record_work(v,"r200_medium_commit:"+str(k),started,true)
		return null
	var tris:int=0
	for slot:int in mesh.get_surface_count():
		var a:Array=mesh.surface_get_arrays(slot)
		tris+=int(a[Mesh.ARRAY_INDEX].size()/3)
	var sample:Dictionary=_r107_actual_surface_texture_groups(mesh)
	var ok:bool=phase=="verify" and tris==R200_MEDIUM_TRIANGLES and mesh.get_surface_count()==R200_MEDIUM_SURFACES and sample.leaf_groups=={"beech":2,"spruce":0} and sample.bark_groups=={"beech":1,"spruce":0}
	_r113_record_work(v,"r200_medium_verify",started,ok)
	r200_job.clear()
	if not ok:r200_failed[id]=true;return null
	if r200_variants.size()>=3:r200_variants.erase(r200_variants.keys()[0])
	r200_variants[id]=mesh
	return null
func _r200_refresh(v)->bool:
	if r200_medium.size()>=R200_MEDIUM_CAP or _r200_budget()<R200_MEDIUM_TRIANGLES:
		r200_job.clear();return not r200_medium.is_empty()
	var eligible:Array[int]=[]
	for id:int in v.resource_views:
		if id<0 or id>=v.sim.stock.size() or installed.has(id) or r200_medium.has(id):continue
		var p:Dictionary=v.sim.stock[id]
		if p.owner!=v.seat or p.kind!=1 or p.source>=0 or p.left<=0 or id not in v.sim.players[p.owner].stocks or Field.is_field(v,id):continue
		if not _in_camera(v,p) or not v.sim.map.stock_mask.has(p.pos) or not v.sim.map.stock_mask[p.pos].all(func(c):return _current(v,c)):continue
		var pieces:Array=v.resource_views[id]
		if pieces.size()!=1 or not pieces[0] is MeshInstance3D:continue
		var mi:MeshInstance3D=pieces[0]
		if not mi.is_visible_in_tree() or not mi.has_meta("belt_photo_mesh") or not mi.has_meta("belt_original_mesh") or mi.mesh!=mi.get_meta("belt_photo_mesh") or mi.global_position.distance_to(v.where(p.pos))>.001 or not mi.global_transform.basis.is_equal_approx(Basis.IDENTITY):continue
		if not _r200_range(v,p,mi.mesh):continue
		eligible.append(id)
	if eligible.is_empty():r200_job.clear();return not r200_medium.is_empty()
	var center:Vector2=v.get_viewport().get_visible_rect().get_center()
	eligible.sort_custom(func(a,b):return v.camera.unproject_position(v.where(v.sim.stock[a].pos)).distance_squared_to(center)<v.camera.unproject_position(v.where(v.sim.stock[b].pos)).distance_squared_to(center))
	if not r200_job.is_empty() and eligible.has(int(r200_job.stock_id)):
		var pending_id:int=r200_job.stock_id;eligible.erase(pending_id);eligible.push_front(pending_id)
	if not _r113_species_step(v):return true
	for id:int in eligible:
		var pile:Dictionary=v.sim.stock[id];var piece:MeshInstance3D=v.resource_views[id][0];var original:Mesh=piece.mesh
		var key:int=posmod(hash(pile.pos),4);var height:float=original.get_aabb().end.y
		var variant:String=_r200_variant(key,height)
		if r200_failed.has(variant):continue
		var mesh:ArrayMesh=_r200_grove_step(v,id,key,height)
		if mesh==null:return true
		if not _within_stock(v,pile,mesh) or not _r200_range(v,pile,mesh):continue
		var started:int=_r113_begin_work()
		if started<0:return true
		_r332_release_stock(id)
		piece.set_meta("belt_photo_mesh",mesh);piece.mesh=mesh;piece.material_override=null;piece.scale=Vector3.ONE
		r200_medium[id]={"piece":piece,"mesh":mesh,"prior_photo":original}
		_r113_record_work(v,"r200_medium_atomic_full_mount",started,true)
		return true
	r200_job.clear()
	return not r200_medium.is_empty()
func _r200_receipt(v,active:bool)->Dictionary:
	var rows:Array=[]
	if active:
		for id:int in r200_medium:
			var row:Dictionary=r200_medium[id];var pile:Dictionary=v.sim.stock[id]
			if not is_instance_valid(row.piece) or not row.piece.is_visible_in_tree() or row.piece.mesh!=row.mesh or pile.left<=0 or pile.owner!=v.seat or not _in_camera(v,pile) or not _within_stock(v,pile,row.mesh) or not _r200_range(v,pile,row.mesh,true):continue
			var sample:Dictionary=_r107_actual_surface_texture_groups(row.mesh)
			var bound:bool=sample.leaf_groups=={"beech":2,"spruce":0} and sample.bark_groups=={"beech":1,"spruce":0}
			rows.append({"id":id,"actual_projected_native_height":_r200_height(v,pile,row.mesh),"actual_complete_current_mask":true,"actual_same_resource_node":true,"actual_genuine_leaf_and_bark_bound":bound,"authored_triangles":R200_MEDIUM_TRIANGLES,"trees":3,"actual_leaf_color_pixels":[2048,2048] if bound else [],"actual_bark_color_pixels":[1024,2048] if bound else [],"r208_actual_bark_normal_rows":sample.r208_actual_bark_normal_rows,"r208_actual_all_bark_normals_bound":bound and sample.r208_actual_bark_normal_rows.size()==1 and sample.r208_all_current_bark_normal_rows_bound})
	return {"schema":"vc-r200-medium-authored-woodland-private/1","actual_current_medium_rows":rows,"actual_total_authored_triangle_budget":GROVE_TRIANGLES*MAX_FOREST_GROVES,"actual_mounted_geometry_triangles":GROVE_TRIANGLES*installed.size()+R200_MEDIUM_TRIANGLES*r200_medium.size(),"actual_budget_respected":_r200_budget()>=0,"actual_medium_phase":r200_job.get("phase","none"),"actual_medium_cap":R200_MEDIUM_CAP,"actual_near_tier_unchanged":true,"native_fog_geometry_query_unchanged":true,"new_source_texture_bytes":0,"actual_gpu_raster_verified":false,"phone_verified":false}

func _actual_prior_photo_groves(v)->Array:
	var result:Array=[]
	if not Scope.active_view(v):return result
	for id:int in v.resource_views:
		if installed.has(id) or r200_medium.has(id):continue
		var pile:Dictionary=v.sim.stock[id]
		if pile.kind!=1 or pile.source>=0 or pile.left<=0 or pile.owner<0 or id not in v.sim.players[pile.owner].stocks or Field.is_field(v,id):continue
		if not _in_camera(v,pile) or not v.sim.map.stock_mask.has(pile.pos) or not v.sim.map.stock_mask[pile.pos].all(func(c):return _current(v,c)):continue
		for piece:Node in v.resource_views[id]:
			if not piece is MeshInstance3D or not piece.is_visible_in_tree() or not piece.has_meta("belt_photo_mesh") or not piece.has_meta("belt_original_mesh"):continue
			if piece.mesh!=piece.get_meta("belt_photo_mesh") or piece.material_override!=null:continue
			result.append({"id":id,"actual_existing_native_photo_mesh":true})
	return result

# Read actual current mesh texture identities, not supposed resources.
func _r107_actual_surface_texture_groups(mesh:Mesh)->Dictionary:
	var leaf_groups:Dictionary={"beech":0,"spruce":0}
	var bark_groups:Dictionary={"beech":0,"spruce":0}
	var wrap_rows:Array=[]
	var r208_normal_rows:Array=[]
	for slot:int in mesh.get_surface_count():
		var m:=mesh.surface_get_material(slot) as StandardMaterial3D
		if m==null:continue
		for role:String in TREES:
			var t:Texture2D=leaf_textures.get(role)
			var q:Texture2D=bark_textures.get(role)
			var pin:Dictionary=BARKS[role]
			if t!=null and m.albedo_texture==t and t.get_width()==2048 and t.get_height()==2048 and m.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR and absf(m.alpha_scissor_threshold-LEAF_CUTOFF)<.0001:
				leaf_groups[role]+=1
				if m.diffuse_mode==BaseMaterial3D.DIFFUSE_LAMBERT_WRAP and m.shading_mode==BaseMaterial3D.SHADING_MODE_PER_PIXEL and m.cull_mode==BaseMaterial3D.CULL_DISABLED and is_equal_approx(m.roughness,.76) and is_equal_approx(m.normal_scale,.32) and is_equal_approx(m.metallic_specular,.025) and m.emission_enabled and m.emission_texture==t and (is_equal_approx(m.emission_energy_multiplier,.23) or (role=="beech" and is_equal_approx(m.emission_energy_multiplier,.19))):
					wrap_rows.append({"role":role,"slot":slot,"actual_diffuse_mode":int(m.diffuse_mode),"actual_per_pixel_shading":true,"actual_roughness":m.roughness,"actual_normal_scale":m.normal_scale,"actual_normal_map_bound":m.normal_enabled and m.normal_texture!=null,"actual_normal_source_pixels":[m.normal_texture.get_width(),m.normal_texture.get_height()] if m.normal_enabled and m.normal_texture!=null else [],"actual_emission_energy":m.emission_energy_multiplier,"actual_alpha_threshold":m.alpha_scissor_threshold})
			if q!=null and m.albedo_texture==q and q.get_width()==pin.width and q.get_height()==pin.height and m.resource_name in pin.roles and m.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED:
				bark_groups[role]+=1
				var np:Dictionary=R208_BARK_NORMALS[role]
				var normal:Texture2D=r208_bark_normals.get(role)
				var actual:bool=normal!=null and m.normal_enabled and m.normal_texture==normal and normal.get_size()==Vector2(np.width,np.height)
				r208_normal_rows.append({"role":role,"slot":slot,"actual_original_higher_normal_bound":actual,"actual_normal_pixels":[m.normal_texture.get_width(),m.normal_texture.get_height()] if m.normal_enabled and m.normal_texture!=null else [],"prior_normal_pixels":[np.old_width,np.old_height],"actual_exact_source_mip_sha256":np.raw_sha if actual else null,"actual_normal_strength":m.normal_scale})
	return {"leaf_groups":leaf_groups,"bark_groups":bark_groups,"actual_all_bound":leaf_groups=={"beech":2,"spruce":1} and bark_groups=={"beech":1,"spruce":2},"actual_r126_leaf_wrap_materials_bound":wrap_rows.size()==3,"actual_r126_leaf_wrap_rows":wrap_rows,"r208_actual_bark_normal_rows":r208_normal_rows,"r208_all_current_bark_normal_rows_bound":not r208_normal_rows.is_empty() and r208_normal_rows.all(func(row):return row.actual_original_higher_normal_bound)}

func _r465_actual_current_ground_objects(v)->Dictionary:
	if not OS.has_feature("web") or not Scope.scene(v) or not is_instance_valid(v.world) or not is_instance_valid(v.product_landscape) or v.terrain_art==null:return {}
	var land=v.product_landscape
	var ground:=v.world.find_child("ContinuousLandscape",true,false) as MeshInstance3D
	var mat:ShaderMaterial=land.material
	if ground==null or ground.mesh==null or ground.material_override!=mat or mat==null or mat.shader==null or not mat.get_shader_parameter("r465_square_scan_turf") or land.layout!=v.sim.map or not mat.get_shader_parameter("r82_native_detail"):return {}
	var atlas=v.terrain_art.civic_atlas
	if atlas==null:return {}
	var expected:Dictionary={"meadow_photo":v.r70_native_hd.textures.get("meadow_diff"),"track_photo":v.r70_native_hd.textures.get("earth_diff"),"r82_leaf_normal":normals.get("r82_leaf_normal"),"r82_track_normal":normals.get("r82_track_normal")}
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
	var active:bool=Scope.active_view(v) and v.sim.get_instance_id()==model_id
	var current_ground:bool=active and material!=null and material.shader!=null and material.shader.code.sha256_text() in GROUND_SHAS and material.get_shader_parameter("r82_native_detail")==true and material.get_shader_parameter("sight_cells")==v.sight_texture
	if current_ground:
		for role:String in NORMALS:
			if material.get_shader_parameter(role)!=normals.get(role) or not normals.get(role) is Texture2D or normals[role].get_width()!=2048 or normals[role].get_height()!=2048:current_ground=false
	var rows:Array=[]
	if active:
		for id:int in installed:
			var r:Dictionary=installed[id];var pile:Dictionary=v.sim.stock[id]
			if is_instance_valid(r.piece) and r.piece.is_visible_in_tree() and r.piece.mesh==r.mesh and pile.left>0 and pile.owner==v.seat and _in_camera(v,pile) and _canopy_resolvable(v,pile,r.mesh,true) and _within_stock(v,pile,r.mesh):
				var bounds:AABB=r.mesh.get_aabb()
				var prior_mesh:Mesh=r.prior_photo
				var base:Vector3=v.where(pile.pos)
				var actual_projected_height:float=v.camera.unproject_position(base).distance_to(v.camera.unproject_position(base+Vector3.UP*bounds.end.y))
				rows.append({"id":id,"actual_native_grove_aabb":[bounds.position.x,bounds.position.y,bounds.position.z,bounds.size.x,bounds.size.y,bounds.size.z],"actual_native_fitted_source_height":floorf(minf(prior_mesh.get_aabb().end.y,3.35)*10.)/10.,"actual_native_grove_variant_rotation_key":posmod(hash(pile.pos),4),"actual_native_projected_height_logical_px":actual_projected_height,"actual_r149_mature_composition_bound":true,"triangles":GROVE_TRIANGLES,"surface_count":GROVE_SURFACES,"trees":GROVE_SPECIES.size(),"species":GROVE_SPECIES,"source_color_grade_alpha_preserved":not R114_COVERAGE_PILOT,"actual_top_source_alpha_preserved":not R114_COVERAGE_PILOT or forest_coverage_verified.size()==2,"actual_tiny_mip_coverage_derivative_bound":R114_COVERAGE_PILOT and forest_coverage_verified.size()==2,"actual_2k_surface_texture_groups":_r107_actual_surface_texture_groups(r.mesh)})
	return {"schema":"vc-r82-native-environment/1","r465_actual_current_ground_objects":_r465_actual_current_ground_objects(v),"r465_actual_original_scan_turf":current_ground and material.get_shader_parameter("r465_square_scan_turf")==true,"actual_normal_maps_bound":current_ground,"ground_material_profile":"vc-r95-original-photo-relief-2k/1" if current_ground else "","r225_coherent_cartway":{"schema":"vc-r225-native-coherent-cartway-private/1","actual_exact_current_gate_shader":current_ground and material.shader.resource_path=="res://frontier_v19_timber_gate_forecourt_ground.gdshader","actual_original_2k_track_normal_bound":current_ground and material.get_shader_parameter("r82_track_normal")==normals.get("r82_track_normal"),"actual_same_native_wear_mask":current_ground and material.get_shader_parameter("projected_wheel_atlas")==v.terrain_art.civic_atlas.projected_wheel_atlas,"actual_same_native_legal_mask":current_ground and material.get_shader_parameter("civic_legal")==v.terrain_art.civic_atlas.legal_mask,"actual_original_photo_footprint":1.18,"native_road_geometry_and_masks_unchanged":true,"actual_raster_verified":false},"ground_composition_profile":"vc-r98-coherent-native-landscape/1" if current_ground and material.get_shader_parameter("r98_natural_landscape")==true else "","ground_boundary_profile":"vc-r101-continuous-broad-legal-decor/1" if current_ground and material.get_shader_parameter("r98_natural_landscape")==true else "","ground_photo_response_profile":"vc-r130-authentic-biome-material-footprint/1" if current_ground and material.get_shader_parameter("r98_natural_landscape")==true else "","r203_current_local_photo_footprint":{"schema":"vc-r203-native-local-source-detail-footprint/1","actual_current_exact_shader_bound":current_ground,"local_photo_derivative_multiplier":1.18 if current_ground else null,"prior_multiplier":1.65,"broad_macro_multiplier_unchanged":6.0,"actual_gpu_mip_measured":false,"actual_raster_verified":false},"normal_source_pixels":[2048,2048] if current_ground else [],"normal_source_sha256":[NORMALS.r82_leaf_normal.sha,NORMALS.r82_track_normal.sha] if current_ground else [],"actual_current_groves":rows,"actual_active_grove_count":rows.size(),"r208_original_bark_normal":{"schema":"vc-r208-native-original-bark-normal/1","actual_loaded_species":r208_bark_normals.keys(),"actual_optional_errors":r208_bark_normal_errors.duplicate(),"actual_current_near_all_bound":not rows.is_empty() and rows.all(func(row):return row.actual_2k_surface_texture_groups.actual_all_bound and row.actual_2k_surface_texture_groups.r208_actual_bark_normal_rows.size()==3 and row.actual_2k_surface_texture_groups.r208_all_current_bark_normal_rows_bound),"actual_gpu_mip_measured":false,"actual_raster_verified":false},"r200_medium_authored_woodland":_r200_receipt(v,active),"native_authored_forest_admitted":NATIVE_AUTHORED_FOREST_ADMITTED,"native_authored_forest_pilot_enabled":NATIVE_AUTHORED_FOREST_PILOT_ENABLED,"authored_forest_profile":FOREST_PROFILE,"r149_woodland_composition":{"schema":"vc-r149-native-authored-mature-crown-composition-private/1","configured_root_offsets":R149_GROVE_ROOTS,"configured_relative_heights":R149_GROVE_HEIGHTS,"configured_horizontal_scales":R149_GROVE_WIDTHS,"projected_enter_logical_px":MIN_PROJECTED_HEIGHT,"projected_retain_logical_px":R149_RETAIN_PROJECTED_HEIGHT,"actual_current_complete_groves":rows.size(),"actual_added_triangles_per_grove":0,"new_texture_bytes":0,"actual_gpu_lod_measured":false,"actual_raster_verified":false},"r126_leaf_lighting_profile":R126_LEAF_WRAP_PROFILE,"actual_r126_current_wrap_bound":not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_r126_leaf_wrap_materials_bound),"r126_alpha_to_coverage_claimed":false,"actual_leaf_source_dimensions":{"spruce":2048,"beech":2048} if not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_all_bound) else {}, "actual_leaf_mip_textures_bound":leaf_textures.size()==2 and beech_shade!=null and not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_all_bound),"actual_bark_source_dimensions":{"spruce":[512,2048],"beech":[1024,2048]} if not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_all_bound) else {},"actual_hd_bark_mip_textures_bound":bark_textures.size()==2 and not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_all_bound),"leaf_alpha_cutoff":LEAF_CUTOFF if not rows.is_empty() else null,"forest_staged_work":{"schema":"vc-r113-native-forest-staged-work/1","phase":forest_load_phase,"texture_index":forest_load_index,"actual_current_work_frame":forest_work_frame,"current_compressed_bytes":forest_load_compressed.size(),"current_raw_bytes":forest_load_raw.size(),"current_private_grove_phase":forest_grove_job.get("phase","none"),"actual_trace":forest_work_trace.duplicate(true),"actual_source_loaded_only":forest_load_phase=="ready","partial_mesh_mount_allowed":false},"forest_tiny_mip_coverage_derivative":{"schema":"vc-r114-tiny-mip-coverage-private/1","private_pilot_configured":R114_COVERAGE_PILOT,"actual_verified_leaf_raw_sha_pairs":forest_coverage_verified.duplicate(true),"actual_current_complete_derivative_groves_bound":R114_COVERAGE_PILOT and forest_coverage_verified.size()==2 and not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_all_bound),"original_archive_unchanged":true,"claimed_all_original_mip_alpha_preserved":not R114_COVERAGE_PILOT,"actual_gpu_selected_mip_measured":false,"actual_raster_qualified":false},"forest_quality_hold":FOREST_QUALITY_HOLD if not NATIVE_AUTHORED_FOREST_ADMITTED else "", "r332_native_four_pine_fallback":_r332_four_receipt(v),"actual_prior_native_photo_groves":_actual_prior_photo_groves(v) if active else [],"max_current_installed_groves":MAX_FOREST_GROVES,"ground_error":ground_error,"forest_error":forest_error,"actual_raster_verified":false,"phone_verified":false}
