extends RefCounted
## Exact 4P native paid hall + visible actual R78 castle surface art. No mesh/physics/geometry/rule changes.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const R107StorehouseArt=preload("res://frontier_realm_storehouse_art.gd")
const R107Stone=preload("res://frontier_r70_native_four_hd.gd")
const R107StoneForecourt=preload("res://frontier_realm_stone_forecourt.gd")
const R109HouseCivic=preload("res://frontier_r102_private_civic_precinct.gd")
const R109_HOUSE_SOURCE="res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn"
const R109_HOUSE_SHA="fc8f0ca643739df53fa870f1ea8c6e630d7a688bf9dc7bfade6603472bb5813e"
# Exact off-tree Godot 4.6.3 actual packed asset node, surface, original
# material and texture subresource identities. Shadow-only proxy excluded.
const R109_HOUSE_ROLES={"timber-frame-house/body_thatch#0":{"node":"timber-frame-house/body_thatch","slot":0,"role":"thatch_l2","mesh_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ArrayMesh_8udud","material_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::StandardMaterial3D_e48qq","albedo_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_oj1uq","old_size":128,"old_arm_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_rcugt","old_arm_size":32,"old_normal_path":"","old_normal_size":0,"triangles":284,"repeat":1.7903121673694,"band":"thatch","target":1.8518518518518516},"timber-frame-house/body_daub#0":{"node":"timber-frame-house/body_daub","slot":0,"role":"daub_l2","mesh_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ArrayMesh_im53y","material_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::StandardMaterial3D_738vu","albedo_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_l3n7w","old_size":128,"old_arm_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_5ry1u","old_arm_size":32,"old_normal_path":"","old_normal_size":0,"triangles":520,"repeat":1.8582412,"band":"daub","target":1.0},"timber-frame-house/body_dressed#0":{"node":"timber-frame-house/body_dressed","slot":0,"role":"dressed_l2","mesh_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ArrayMesh_b706x","material_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::StandardMaterial3D_0bjgs","albedo_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_8m3fp","old_size":64,"old_arm_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_j6bnf","old_arm_size":32,"old_normal_path":"","old_normal_size":0,"triangles":24,"repeat":1.859769,"band":"dressed","target":0.5},"timber-frame-house/body_oak#0":{"node":"timber-frame-house/body_oak","slot":0,"role":"oak_l2","mesh_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ArrayMesh_24603","material_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::StandardMaterial3D_dn55l","albedo_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_0n2ys","old_size":128,"old_arm_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_70yoa","old_arm_size":32,"old_normal_path":"","old_normal_size":0,"triangles":964,"repeat":3.0771632,"band":"timber","target":0.5},"timber-frame-house/body_plank#0":{"node":"timber-frame-house/body_plank","slot":0,"role":"plank_l2","mesh_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ArrayMesh_rrror","material_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::StandardMaterial3D_4l8vo","albedo_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_nptd1","old_size":128,"old_arm_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_wj75k","old_arm_size":32,"old_normal_path":"","old_normal_size":0,"triangles":32,"repeat":3.6977943,"band":"timber","target":0.5},"timber-frame-house/body_stone#0":{"node":"timber-frame-house/body_stone","slot":0,"role":"stone_l2","mesh_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ArrayMesh_uy88j","material_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::StandardMaterial3D_kffcy","albedo_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_xhybl","old_size":128,"old_arm_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_8ewga","old_arm_size":32,"old_normal_path":"","old_normal_size":0,"triangles":30,"repeat":1.240005,"band":"dressed","target":0.5},"timber-frame-house/body_stone#1":{"node":"timber-frame-house/body_stone","slot":1,"role":"stone_l2_polyhaven_medieval_blocks_03_wall_only","mesh_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ArrayMesh_uy88j","material_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::StandardMaterial3D_mk8fy","albedo_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_pjv1p","old_size":512,"old_arm_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_3q0sl","old_arm_size":512,"old_normal_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_y0cv0","old_normal_size":512,"triangles":60,"repeat":1.8560996,"band":"dressed","target":0.5},"R94StaticWoodCombined#0":{"node":"R94StaticWoodCombined","slot":0,"role":"wood_l2","mesh_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ArrayMesh_nirc7","material_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::StandardMaterial3D_2nhoc","albedo_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_asdr6","old_size":128,"old_arm_path":"res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn::ImageTexture_fpud7","old_arm_size":32,"old_normal_path":"","old_normal_size":0,"triangles":92,"repeat":3.094886,"band":"timber","target":0.5}}
# Exact native GranaryBody original material roles and triangle / UV
# density measured on source and actual .55 world-fit. Source maps shared.
const R107_STOREHOUSE_ROLES={"Timber":[596,1.9943355,"timber",.5],"Boards":[358,1.2640625,"timber",.5],"Door_Wood":[28,1.2940066,"timber",.5],"Tile_Red":[62,.9893162,"clay",.4]}
const FOLDER="res://art/native-r80-paid-halls/"
const NEW_FOLDER="res://art/native-r82-architecture/"
const R110_THATCH_FOLDER="res://art/native-r110-thatch/"
const OLD_CLAY="res://art/settlement/r132b-stable-roof-diff-128.png"
const OLD_CLAY_NORMAL="res://art/settlement/r132b-stable-roof-nor-128.png"
const OLD_SLATE="res://art/strongholds/castle-keep-lod_slate.jpg"
const OLD_SLATE_NORMAL="res://art/strongholds/castle-keep-lod_slate_normal.jpg"
const HOLDER="CompactAuthenticProductionArchitecture"
const PINS:Dictionary={"thatch_diff":{"file":"thatch_roof_angled_diff_2k.jpg.bin","sha":"dd544436986e9be6ae80996fbd132c67b38c81e8ed1b7c4384a961efe87460b7","bytes":3225496,"size":2048},"thatch_normal":{"file":"thatch_roof_angled_nor_gl_2k.jpg.bin","sha":"e7b71772b830fb1a45f82cb796ace9233e5c331f4c3410aba142d8c69a8710e0","bytes":5097746,"size":2048},"thatch_arm":{"file":"thatch_roof_angled_arm_2k.jpg.bin","sha":"1d843bd2cf4476d1ae00c55a5d43a8a29a2dbc6e2215779bb51cee957f5893e7","bytes":3201145,"size":2048},"timber_diff":{"file":"medieval_wood_diff_2k.jpg.bin","sha":"90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413","bytes":3034644,"size":2048},"timber_normal":{"file":"medieval_wood_nor_gl_r66_1k.jpg.bin","sha":"2e030a3d124249ba6e5a9f7bd4b44c59dd612e33502597dbb5452cfb3e1d9d99","bytes":911787,"size":1024},"timber_arm":{"file":"medieval_wood_arm_r66_1k.jpg.bin","sha":"24c4fe3f0089cc554763e730ba74dd859708524d2fb5fdc7ed6b5b8f67c55095","bytes":569729,"size":1024},"roof_diff":{"file":"roof_slates_02_diff_2k.jpg.bin","sha":"5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4","bytes":1838933,"size":2048},"roof_normal":{"file":"roof_slates_02_nor_gl_r66_1k.jpg.bin","sha":"aa776f439d73918958eb7e33700fb8423232d56272edfe14508b97ceb3a23b5b","bytes":1021304,"size":1024},"roof_arm":{"file":"roof_slates_02_arm_r66_1k.jpg.bin","sha":"057f0be2136690ea9cc141829a56f144021f004337662bd877a636e1434d0568","bytes":681275,"size":1024},"clay_diff":{"file":"clay_roof_tiles_02_diff_2k.jpg.bin","sha":"570e1878985993bf81433d785b4fa2d4ab9f6d32447706193089b11ff0851731","bytes":3459427,"size":2048,"runtime_rotate_cw90":true},"clay_normal":{"file":"clay_roof_tiles_02_nor_gl_r82_cw90_1k.jpg.bin","sha":"c1a0398d0b93eb7e5572ca154d867924d1f5da044467e307d72b796cf2a0dbd7","bytes":901123,"size":1024,"runtime_rotate_cw90":false},"clay_arm":{"file":"clay_roof_tiles_02_arm_r82_cw90_1k.jpg.bin","sha":"731d534a5d1a92c2f8b63c7a3726f042c5c401e118cf92d85b23a4958a0b74a5","bytes":444109,"size":1024,"runtime_rotate_cw90":false},"dressed_diff":{"file":"medieval_blocks_03_diff_2k.jpg.bin","sha":"63cc2220ed9e72c8dda620474c10fc26657552c5309c77c114b5ac725edfb902","bytes":3839924,"size":2048,"runtime_rotate_cw90":false},"dressed_normal":{"file":"medieval_blocks_03_nor_gl_r82_1k.jpg.bin","sha":"01b4627577ee7269a0ccc489fc21ab77fd43f1b72c01ba9c3a94ed3e2d676cf5","bytes":1500627,"size":1024,"runtime_rotate_cw90":false},"dressed_arm":{"file":"medieval_blocks_03_arm_r82_1k.jpg.bin","sha":"4c3cccfda22b631aaf484f2fdf0f06b3eab0a3842e7182e6908747b29373469a","bytes":407000,"size":1024,"runtime_rotate_cw90":false}}
const R198_CASTLE_MAP_PINS:Dictionary={"r198_dressed_normal":{"file":"medieval_blocks_03_nor_gl_2k.jpg.bin","sha":"16c8a4e4828752992725a57b2b69d32021f15dbc3548bced3f786a03e40cf5fe","bytes":5073770,"size":2048,"runtime_rotate_cw90":false},"r198_dressed_arm":{"file":"medieval_blocks_03_arm_2k.jpg.bin","sha":"50b7486187a39cf92bdd27f2723b45d048458dae8eca20723f447bbfe7057b8c","bytes":2286192,"size":2048,"runtime_rotate_cw90":false}}
const ROLES:Array[String]=["diff","normal","arm"]
var textures:Dictionary={}
var material_cache:Dictionary={}
var bound:Dictionary={}
var failed:Dictionary={}
var errors:Dictionary={}
var model_id:int=0
var r109_house_source_state:int=0
var next_probe:int=0
var last_upload_frame:int=-1

func reset()->void:
	for rows:Array in bound.values():
		for row:Dictionary in rows:
			if is_instance_valid(row.mesh) and row.mesh.get_active_material(row.slot)==row.material:
				row.mesh.set_surface_override_material(row.slot,row.old_override)
	bound.clear();material_cache.clear();textures.clear();failed.clear();errors.clear()
	model_id=0;next_probe=0;last_upload_frame=-1;r109_house_source_state=0

func _texture(key:String)->bool:
	if textures.has(key):return true
	if failed.has(key):return false
	var pin:Dictionary=R198_CASTLE_MAP_PINS[key] if R198_CASTLE_MAP_PINS.has(key) else PINS[key]
	var path:String=(R110_THATCH_FOLDER if key.begins_with("thatch_") else NEW_FOLDER if key.begins_with("clay_") or key.begins_with("dressed_") or key.begins_with("r198_dressed_") else FOLDER)+pin.file
	var raw:=FileAccess.get_file_as_bytes(path)
	if raw.size()!=pin.bytes or FileAccess.get_sha256(path)!=pin.sha:
		failed[key]="source bytes mismatch";return false
	var image:=Image.new()
	if image.load_jpg_from_buffer(raw)!=OK or image.get_width()!=pin.size or image.get_height()!=pin.size:
		failed[key]="source decode/dimensions mismatch";return false
	# Exact square original clay diffuse, lossless 90-degree pixel
	# reorientation; its derived normal/ARM were rotated consistently offline.
	if pin.get("runtime_rotate_cw90",false):image.rotate_90(CLOCKWISE)
	if image.generate_mipmaps(key.ends_with("_normal"))!=OK:
		failed[key]="native mipmaps unavailable";return false
	var texture:=ImageTexture.create_from_image(image)
	if texture==null or texture.get_width()!=pin.size or texture.get_height()!=pin.size:
		failed[key]="native texture dimensions mismatch";return false
	texture.resource_name="R82 native architecture "+key+" "+str(pin.sha)
	textures[key]=texture
	return true

# R70 already owns the original verified 2K fort wall and 1K matching
# maps. Borrow the same Texture2D instances; no duplicate GPU uploads.
func _r107_shared_stone(v)->bool:
	for role:String in ROLES:
		var key:String="stone_"+role
		if textures.has(key):continue
		var frame:int=Engine.get_process_frames()
		if frame==last_upload_frame:return true
		last_upload_frame=frame
		var tex:Texture2D=v.r70_native_hd.exact_texture("fort_wall_"+role)
		var pin:Dictionary=R107Stone.PINS["fort_wall_"+role]
		if tex==null or tex.get_size()!=Vector2(pin.size,pin.size):return false
		textures[key]=tex
		return true
	return true

func _r109_shared_daub(v)->bool:
	var civic=v.r102_private_civic
	if civic==null:return false
	for role:String in ROLES:
		var key:String="daub_"+role
		if textures.has(key):continue
		var frame:int=Engine.get_process_frames()
		if frame==last_upload_frame:return true
		last_upload_frame=frame
		# Existing exact private civic cache owns the texture. Keep both
		# consumers on the same Texture2D, one upload per process frame.
		if not civic.new_assets.has(key):
			if civic.last_frame==frame:return true
			civic.last_frame=frame
			if not civic._load_one(key):return false
		var tex:Texture2D=civic.new_assets.get(key)
		var pin:Dictionary=R109HouseCivic.PINS[key]
		if tex==null or tex.get_size()!=Vector2(pin.size,pin.size):return false
		textures[key]=tex
		return true
	return true

func _r107_pin(band:String,role:String)->Dictionary:
	if band=="stone":return R107Stone.PINS["fort_wall_"+role]
	if band=="daub":return R109HouseCivic.PINS["daub_"+role]
	return PINS[band+"_"+role]

func _band_ready(band:String)->bool:
	for role:String in ROLES:
		if not textures.has(band+"_"+role):return false
	return true

func _load_one(band:String)->bool:
	# At most one exact source decode/upload per refresh, never global
	# eager preload before actual completed currently visible building.
	for role:String in ROLES:
		var key:String=band+"_"+role
		if failed.has(key):return false
		if not textures.has(key):
			var frame:int=Engine.get_process_frames()
			if frame==last_upload_frame:return true
			last_upload_frame=frame
			return _texture(key)
	return true

func _eligible(v,i:int,onscreen:bool=true)->Node3D:
	if i<0 or i>=v.sim.sites.size() or not v.facilities.has(i):return null
	var s:Dictionary=v.sim.sites[i]
	if s.kind not in ["barracks","stable","storehouse","housing"] or not s.done or s.hp<=0. or s.get("ruined",false):return null
	var cells:Array=v.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))
	if cells.is_empty() or not cells.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c)):return null
	var h:Node3D=v.facilities[i].model
	if not is_instance_valid(h) or h.get_parent()!=v.world or not h.is_visible_in_tree():return null
	if s.kind=="housing":
		# The actual Warden packed scene mount on this route, not the
		# separate historical R040 house or an invented fallback mesh.
		if s.owner!=v.seat or v.sim.players[s.owner].team!=0:return null
		var body:=h.get_node_or_null("StrongholdHouseBody") as Node3D
		if body==null or body.scene_file_path!=R109_HOUSE_SOURCE or not body.is_visible_in_tree() or not body.global_transform.basis.get_scale().is_equal_approx(Vector3.ONE*.2688):return null
		if r109_house_source_state==0:r109_house_source_state=1 if FileAccess.get_sha256(R109_HOUSE_SOURCE)==R109_HOUSE_SHA else -1
		if r109_house_source_state!=1:return null
	elif s.kind=="storehouse":
		# Only actual current completed own native licensed holder and real
		# paid cells. Original query meshes, transforms and simulation unchanged.
		if s.owner!=v.seat:return null
		var granary:=h.get_node_or_null("GranaryBody") as MeshInstance3D
		if not is_instance_valid(granary) or granary.mesh!=R107StorehouseArt.body or not granary.is_visible_in_tree() or not granary.scale.is_equal_approx(Vector3.ONE*R107StorehouseArt.SCALE) or granary.mesh.get_surface_count()!=6:return null
	elif not h.get_meta("compact_architecture_paid_footprint",false) or h.get_meta("compact_architecture_role","")!=s.kind or not h.get_meta("compact_architecture_refined",false):return null
	if onscreen:
		if v.camera.is_position_behind(h.global_position):return null
		if not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(h.global_position)):return null
	return h

func _old_exact(src:StandardMaterial3D,old:StandardMaterial3D,band:String)->bool:
	if src==null or old==null or old.albedo_texture==null or old.normal_texture==null or not old.normal_enabled:return false
	if src.resource_name in ["Stone","Stone_Trim"] and band in ["stone","dressed"]:
		return old.albedo_texture.get_size()==Vector2(512.,512.) and old.normal_texture.get_size()==Vector2(512.,512.) and old.albedo_texture.resource_path==R107StoneForecourt.WALL_DIFF and old.normal_texture.resource_path==R107StoneForecourt.WALL_NORMAL and old.ao_texture!=null and old.roughness_texture==old.ao_texture and old.ao_texture.resource_path==R107StoneForecourt.WALL_ARM and old.uv1_triplanar and old.uv1_world_triplanar and old.ao_enabled
	var size:int=128 if band=="clay" else 512
	if old.albedo_texture.get_width()!=size or old.albedo_texture.get_height()!=size or old.normal_texture.get_width()!=size or old.normal_texture.get_height()!=size:return false
	if band=="clay":return old.albedo_texture.resource_path==OLD_CLAY and old.normal_texture.resource_path==OLD_CLAY_NORMAL
	if band=="roof":
		return old.albedo_texture.resource_path==OLD_SLATE and old.normal_texture.resource_path==OLD_SLATE_NORMAL
	# Authentic original donor UV/material identity, not a procedural
	# stand-in, replacement atlas or tiny trim texture.
	return src.albedo_texture!=null and src.normal_texture!=null and old.albedo_texture==src.albedo_texture and old.normal_texture==src.normal_texture

func _triangles(mesh:Mesh,slot:int)->int:
	var a:Array=mesh.surface_get_arrays(slot)
	var ix=a[Mesh.ARRAY_INDEX]
	return int(ix.size()/3) if ix!=null and not ix.is_empty() else int(a[Mesh.ARRAY_VERTEX].size()/3)

func _r107_storehouse_candidate(h:Node3D)->Array:
	var body:=h.get_node_or_null("GranaryBody") as MeshInstance3D
	if body==null or body.mesh!=R107StorehouseArt.body:return []
	var rows:Array=[]
	var seen:Dictionary={}
	for slot:int in body.mesh.get_surface_count():
		var src:=body.mesh.surface_get_material(slot) as StandardMaterial3D
		if src==null or not R107_STOREHOUSE_ROLES.has(src.resource_name):continue
		var pin:Array=R107_STOREHOUSE_ROLES[src.resource_name]
		if seen.has(src.resource_name) or _triangles(body.mesh,slot)!=int(pin[0]):return []
		var old:=body.get_active_material(slot) as StandardMaterial3D
		if old==null or old.albedo_texture==null or old.normal_texture==null or not old.normal_enabled:return []
		if old.albedo_texture!=src.albedo_texture or old.normal_texture!=src.normal_texture or old.albedo_texture.get_size()!=Vector2(512.,512.) or old.normal_texture.get_size()!=Vector2(512.,512.) or old.uv1_triplanar or not old.uv1_scale.is_equal_approx(Vector3.ONE):return []
		var repeat:=_r93_uv_repeats(body,slot)
		if absf(repeat-float(pin[1]))>.07:return []
		var scale:float=float(pin[3])/repeat
		if not is_finite(scale) or scale<.15 or scale>1.:return []
		# Clay shares the exact original roof texture/normal lineage of stable;
		# existing R82 rotated physical source trio has matching orientation.
		seen[src.resource_name]=true
		rows.append({"mesh":body,"slot":slot,"role":src.resource_name,"band":pin[2],"triangles":pin[0],"old":old,"old_size":512,"old_override":body.get_surface_override_material(slot),"old_mesh":body.mesh,"old_transform":body.transform,"r107_uv_before":repeat,"r107_uv_scale":scale,"r107_target_repeat":pin[3]})
	return rows if seen.size()==R107_STOREHOUSE_ROLES.size() else []

func _r109_house_candidate(h:Node3D)->Array:
	var body:=h.get_node_or_null("StrongholdHouseBody") as Node3D
	if body==null or body.scene_file_path!=R109_HOUSE_SOURCE:return []
	var rows:Array=[]
	for key:String in R109_HOUSE_ROLES:
		var p:Dictionary=R109_HOUSE_ROLES[key]
		var node:=body.get_node_or_null(NodePath(p.node)) as MeshInstance3D
		var slot:int=int(p.slot)
		if node==null or node.layers==0 or node.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY or not node.is_visible_in_tree() or node.mesh==null or node.mesh.resource_path!=p.mesh_path or slot>=node.mesh.get_surface_count() or _triangles(node.mesh,slot)!=p.triangles:return []
		var old:=node.get_active_material(slot) as StandardMaterial3D
		if old==null or old.resource_path!=p.material_path or old.resource_name!=p.role or old.albedo_texture==null or old.albedo_texture.resource_path!=p.albedo_path or old.albedo_texture.get_size()!=Vector2(p.old_size,p.old_size) or old.roughness_texture==null or old.roughness_texture.resource_path!=p.old_arm_path or old.roughness_texture.get_size()!=Vector2(p.old_arm_size,p.old_arm_size) or old.uv1_triplanar or not old.uv1_scale.is_equal_approx(Vector3.ONE):return []
		if p.old_normal_size==0:
			if old.normal_enabled or old.normal_texture!=null:return []
		elif not old.normal_enabled or old.normal_texture==null or old.normal_texture.resource_path!=p.old_normal_path or old.normal_texture.get_size()!=Vector2(p.old_normal_size,p.old_normal_size):return []
		# Existing native query cache, if already created, must retain this
		# exact original body. Never create/replace a native query here.
		if h.has_meta("town_body_meshes") and node not in h.get_meta("town_body_meshes"):return []
		var repeat:=_r93_uv_repeats(node,slot)
		if absf(repeat-float(p.repeat))>.07:return []
		var scale:float=float(p.target)/repeat
		if not is_finite(scale) or scale<.10 or scale>1.4:return []
		rows.append({"mesh":node,"slot":slot,"role":p.role,"band":p.band,"triangles":p.triangles,"old":old,"old_size":p.old_size,"old_override":node.get_surface_override_material(slot),"old_mesh":node.mesh,"old_transform":node.transform,"r109_house_uv_before":repeat,"r109_house_uv_scale":scale,"r109_house_target":p.target,"r109_house_source_node":p.node})
	return rows if rows.size()==R109_HOUSE_ROLES.size() else []

func _candidate(v,i:int,h:Node3D)->Array:
	var kind:String=v.sim.sites[i].kind
	if kind=="housing":return _r109_house_candidate(h)
	if kind=="storehouse":return _r107_storehouse_candidate(h)
	var main:=h.get_node_or_null("AuthenticStoneDrillHall" if kind=="barracks" else "AuthenticShelteredStable") as MeshInstance3D
	if not is_instance_valid(main) or main.mesh==null or not main.is_visible_in_tree():return []
	if main.mesh.get_surface_count()!=(6 if kind=="barracks" else 8):return []
	var meshes:Array=[main]
	if kind=="stable":
		var boards:=main.get_node_or_null("AuthenticThreeStallFrontPanels") as MeshInstance3D
		if not is_instance_valid(boards) or boards.mesh==null or boards.mesh.get_surface_count()!=1:return []
		meshes.append(boards)
	var rows:Array=[]
	var counts:Dictionary={}
	for node:MeshInstance3D in meshes:
		if not node.is_visible_in_tree():return []
		for slot:int in node.mesh.get_surface_count():
			var src:=node.mesh.surface_get_material(slot) as StandardMaterial3D
			if src==null:return []
			var role:String=src.resource_name
			var band:String=""
			if kind=="barracks" and role=="Stone":band="stone"
			elif kind=="barracks" and role=="Stone_Trim":band="dressed"
			elif kind=="barracks" and role=="Tile_Red":band="roof"
			elif kind=="barracks" and role=="Door_Wood":band="timber"
			elif kind=="stable" and role=="Tile_Red":band="clay"
			elif kind=="stable" and role in ["Timber","Boards","Door_Wood"]:band="timber"
			if band.is_empty():continue
			var old:=node.get_active_material(slot) as StandardMaterial3D
			if not _old_exact(src,old,band):return []
			var tris:int=_triangles(node.mesh,slot)
			if tris<=0:return []
			if kind=="barracks" and (role=="Stone" and tris!=592 or role=="Stone_Trim" and tris!=408):return []
			var key:String=str(node.name)+":"+role
			if counts.has(key):return []
			counts[key]=true
			rows.append({"mesh":node,"slot":slot,"role":role,"band":band,"triangles":tris,"old":old,"old_size":old.albedo_texture.get_width(),"old_override":node.get_surface_override_material(slot),"old_mesh":node.mesh,"old_transform":node.transform})
	var expected:Array=["AuthenticStoneDrillHall:Stone","AuthenticStoneDrillHall:Stone_Trim","AuthenticStoneDrillHall:Tile_Red","AuthenticStoneDrillHall:Door_Wood"] if kind=="barracks" else ["AuthenticShelteredStable:Timber","AuthenticShelteredStable:Boards","AuthenticShelteredStable:Door_Wood","AuthenticShelteredStable:Tile_Red","AuthenticThreeStallFrontPanels:Boards"]
	if counts.size()!=expected.size() or not expected.all(func(k):return counts.has(k)):return []
	return rows

# R93 exact current own detailed castle UV density. Authentic old donor
# UVs were retained after a 0.113 fitted scale; replacement 2K repeats
# became 4.42/m on dressed trim and 8.85/m on timber. At normal 19.5
# zoom that samples only ~6px or ~3px per entire photo tile, collapsing
# mortar and grain despite the high-resolution source. Measure real
# imported mesh UV/world area and apply a readable role-specific scale.
func _r93_uv_repeats(node:MeshInstance3D,slot:int)->float:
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

# R198 only upgrades the actual same 6702-triangle Warden dressed ashlar.
# Retain the already-admitted original 2K diffuse and UVs. Existing paid
# halls/portal/forge continue sharing the previous exact 1K auxiliary pins.
func _r198_castle_keys(band:String)->Array[String]:
	if band=="dressed" and not failed.has("r198_dressed_normal") and not failed.has("r198_dressed_arm"):
		return ["dressed_diff","r198_dressed_normal","r198_dressed_arm"]
	return [band+"_diff",band+"_normal",band+"_arm"]

func _r198_castle_load(band:String)->bool:
	for key:String in _r198_castle_keys(band):
		if not textures.has(key):
			var frame:int=Engine.get_process_frames()
			if frame==last_upload_frame:return true
			last_upload_frame=frame
			var ok:bool=_texture(key)
			# Failure of the optional original source is disclosed and
			# falls back on the previously exact verified R82 derivative.
			return ok or R198_CASTLE_MAP_PINS.has(key)
	return true

func _r198_receipt_pin(key:String,band:String,role:String)->Dictionary:
	return R198_CASTLE_MAP_PINS[key] if R198_CASTLE_MAP_PINS.has(key) else _r107_pin(band,role)

func _apply(i:int,rows:Array)->bool:
	for row:Dictionary in rows:
		var band:String=row.band
		var keys:Array[String]=_r198_castle_keys(band) if i==-1 else [band+"_diff",band+"_normal",band+"_arm"]
		if not keys.all(func(k):return textures.has(k)):return false
		row["r198_texture_keys"]=keys
		if i==-1:
			if row.old.uv1_triplanar or not row.old.uv1_scale.is_equal_approx(Vector3.ONE):return false
			var repeat:float=_r93_uv_repeats(row.mesh,row.slot)
			if (band=="dressed" and (repeat<4.0 or repeat>4.8)) or (band=="timber" and (repeat<8.3 or repeat>9.4)):return false
			row["native_uv_repeats_before"]=repeat
			row["r93_uv_scale"]=.20 if band=="dressed" else .18
		var cache_key:String=str(row.old.get_instance_id())+":"+band+(":castle" if i==-1 else ":hall")
		if row.has("r107_uv_scale"):cache_key+=":granary:"+str(row.r107_uv_scale)
		if row.has("r109_house_uv_scale"):cache_key+=":warden_house:"+str(row.r109_house_uv_scale)
		if not material_cache.has(cache_key):
			var m:=row.old.duplicate() as StandardMaterial3D
			if m==null:return false
			m.albedo_texture=textures[keys[0]]
			m.normal_texture=textures[keys[1]]
			m.roughness_texture=textures[keys[2]]
			m.ao_texture=textures[keys[2]]
			m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
			m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
			m.ao_enabled=true
			m.metallic=0.;m.metallic_texture=null
			if row.has("r109_house_uv_scale"):
				# Exact compatible independent source material photo physical
				# tile: thatch .54m, plaster 1m, timber and dressed stone 2m. Keep actual
				# original authored UVs, house transform and query/shadow mesh.
				var scale:float=row.r109_house_uv_scale
				m.uv1_scale=Vector3(scale,scale,1.)
				m.normal_enabled=true
				m.normal_scale=.65 if band=="thatch" else .28 if band=="daub" else .26 if band=="timber" else .30
				m.roughness=1.
			elif i>=0 and row.role in ["Stone","Stone_Trim"]:
				# Preserve existing real world-triplanar masonry sampling on
				# matching broad stone. Dressed trim uses compatible 2m photo
				# and differentiated existing tint; no source UV deformation.
				m.uv1_scale=row.old.uv1_scale if band=="stone" else Vector3.ONE*.50
				m.normal_scale=.40
			elif row.has("r107_uv_scale"):
				# Original physical maps: Medieval Wood 2m (0.5 repeats/m),
				# Clay Roof Tiles 02 2.5m (0.4 repeats/m). Current actual UV
				# density measured per material, not atlas-wide rescale.
				var scale:float=row.r107_uv_scale
				m.uv1_scale=Vector3(scale,scale,1.)
				m.normal_scale=.32 if band=="clay" else .26
				m.roughness=1.
			elif band=="clay":
				# Original U span 5.95 along 9.52 source units × .30 =
				# 2.856m. V span 1.9667 along 4.31 × .30 = 1.29m.
				# Match the physical 2.5m repeat independently on each axis.
				m.uv1_scale=Vector3(.192,.263,1.)
				m.albedo_color*=Color(.83,.91,.98)
				m.normal_scale=.32
			elif i==-1 and band=="dressed":
				m.uv1_scale=Vector3(.20,.20,1.)
				m.normal_scale=.40
			elif i==-1 and band=="timber":
				m.uv1_scale=Vector3(.18,.18,1.)
				m.albedo_color*=Color(.91,.85,.75)
				m.normal_scale=.35
			m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			material_cache[cache_key]=m
		row["material"]=material_cache[cache_key]
	for row:Dictionary in rows:row.mesh.set_surface_override_material(row.slot,row.material)
	for row:Dictionary in rows:
		if row.mesh.get_active_material(row.slot)!=row.material or row.mesh.mesh!=row.old_mesh or row.mesh.transform!=row.old_transform:
			for previous:Dictionary in rows:previous.mesh.set_surface_override_material(previous.slot,previous.old_override)
			return false
	bound[i]=rows
	return true

func tick(v)->void:
	if not Scope.active_view(v) or v.staff_overview:return
	if model_id!=v.sim.get_instance_id():
		reset();model_id=v.sim.get_instance_id()
	if v.sim.ticks<next_probe:return
	# Only after a real detailed castle exists and native battlefield has
	# advanced; no block on initial renderer/title/first-frame startup.
	if v.sim.ticks>=26 and not bound.has(-1) and not errors.has(-1):
		var castle:=_castle_eligible(v)
		if castle!=null:
			var castle_rows:=_castle_candidate(castle)
			if castle_rows.is_empty():errors[-1]="exact current Tevy castle source/role mismatch"
			else:
				for row:Dictionary in castle_rows:
					var band:String=row.band
					if not _r198_castle_keys(band).all(func(k):return textures.has(k)):
						if not _r198_castle_load(band):errors[-1]="exact castle "+band+" source unavailable"
						return
				if not _apply(-1,castle_rows):errors[-1]="actual castle texture assignment mismatch"
				return
	# Private original 2K main masonry, one existing architecture operation.
	if v.r78_detailed_keep.r263_tick(v):return
	# A single candidate per refresh. Old scene stays rendered until all
	# candidate-band assets match and native material assignment is atomic.
	for key in v.facilities.keys():
		var i:int=int(key)
		if bound.has(i) or errors.has(i):continue
		var h:=_eligible(v,i)
		if h==null:continue
		var rows:=_candidate(v,i,h)
		if rows.is_empty():errors[i]="exact native production body/slot/old material mismatch";continue
		for row:Dictionary in rows:
			var band:String=row.band
			if not _band_ready(band):
				if not (_r107_shared_stone(v) if band=="stone" else _r109_shared_daub(v) if band=="daub" else _load_one(band)):errors[i]="exact "+band+" resource unavailable"
				return
		if not _apply(i,rows):errors[i]="native material override mismatch"
		return
	next_probe=v.sim.ticks+13

func receipt(v)->Dictionary:
	var visible:Array=[]
	var visible_errors:Array=[]
	var castle_rows:Array=[]
	if Scope.active_view(v) and v.sim.get_instance_id()==model_id:
		for key in bound.keys():
			var i:int=int(key)
			if i==-1:
				if _castle_eligible(v)==null:continue
			elif _eligible(v,i)==null:continue
			var rows:Array=[]
			for row:Dictionary in bound[i]:
				var node:MeshInstance3D=row.mesh
				var band:String=row.band
				var m:StandardMaterial3D=row.material
				if not is_instance_valid(node) or not node.is_visible_in_tree() or node.mesh!=row.old_mesh or node.transform!=row.old_transform or node.get_active_material(row.slot)!=m:continue
				var keys:Array[String]=row.r198_texture_keys
				if m.albedo_texture!=textures[keys[0]] or m.normal_texture!=textures[keys[1]] or m.roughness_texture!=textures[keys[2]] or m.ao_texture!=textures[keys[2]]:continue
				rows.append({"node":str(node.name),"slot":row.slot,"role":row.role,"triangles":row.triangles,"old_diffuse_pixels":row.old_size,"diffuse_pixels":m.albedo_texture.get_width(),"normal_pixels":m.normal_texture.get_width(),"arm_pixels":m.roughness_texture.get_width(),"diffuse_sha256":_r198_receipt_pin(keys[0],band,"diff").sha,"normal_sha256":_r198_receipt_pin(keys[1],band,"normal").sha,"arm_sha256":_r198_receipt_pin(keys[2],band,"arm").sha,"uv_scale":[m.uv1_scale.x,m.uv1_scale.y],"source_diffuse_cw90":band=="clay"})
				if row.has("r109_house_uv_scale"):
					var scale:float=row.r109_house_uv_scale
					if scale<=0. or not m.uv1_scale.is_equal_approx(Vector3(scale,scale,1.)) or not m.normal_enabled:
						rows.pop_back();continue
					rows.back()["r109_actual_warden_packed_house_material_role"]=true
					rows.back()["r109_source_node"]=row.r109_house_source_node
					rows.back()["r109_native_original_uv_repeats"]=row.r109_house_uv_before
					rows.back()["r109_native_actual_target_repeats"]=float(row.r109_house_uv_before)*scale
					if band=="thatch":
						rows.back()["r110_actual_photographic_thatch_slot"]=true
						rows.back()["r110_native_physical_tile_m"]=.54
						rows.back()["r110_normal_scale"]=m.normal_scale
				if row.has("r107_uv_scale"):
					var expected:float=row.r107_uv_scale
					if expected<=0. or not m.uv1_scale.is_equal_approx(Vector3(expected,expected,1.)):
						rows.pop_back();continue
					rows.back()["r107_native_original_uv_repeats"]=row.r107_uv_before
					rows.back()["r107_native_actual_target_repeats"]=float(row.r107_uv_before)*expected
					rows.back()["r107_native_paid_granary_semantic_slot"]=true
				if i==-1:
					var expected:float=row.get("r93_uv_scale",0.)
					if expected<=0. or not m.uv1_scale.is_equal_approx(Vector3(expected,expected,1.)):
						rows.pop_back();continue
					var repeat:float=row.native_uv_repeats_before
					var per_unit:float=v.get_viewport().get_visible_rect().size.y/v.camera.size
					rows.back()["r93_actual_material_uv_scale_verified"]=true
					if band=="dressed":
						rows.back()["r198_original_2k_aux_bound"]=keys[1]=="r198_dressed_normal" and keys[2]=="r198_dressed_arm" and m.normal_texture.get_size()==Vector2(2048,2048) and m.ao_texture.get_size()==Vector2(2048,2048)
						rows.back()["r198_same_original_uv_mesh_transform"]=true
						rows.back()["r198_prior_derived_aux_pixels"]=1024
						rows.back()["r198_optional_aux_error"]=str(failed.get("r198_dressed_normal",failed.get("r198_dressed_arm","")))
					rows.back()["native_uv_repeats_before"]=repeat
					rows.back()["native_uv_repeats_after"]=repeat*expected
					rows.back()["estimated_logical_photo_tile_pixels_before"]=per_unit/repeat
					rows.back()["estimated_logical_photo_tile_pixels_after"]=per_unit/(repeat*expected)
			if rows.size()==bound[i].size():
				if i==-1:castle_rows=rows
				else:visible.append({"site":i,"kind":v.sim.sites[i].kind,"owner":v.sim.sites[i].owner,"same_paid_source_mesh_and_transform":true,"material_slots":rows})
	if Scope.active_view(v) and v.sim.get_instance_id()==model_id:
		for key in errors:
			if int(key)==-1:
				if _castle_eligible(v)!=null:visible_errors.append({"site":"own_detailed_castle","reason":errors[key]})
			elif _eligible(v,int(key))!=null:visible_errors.append({"site":int(key),"reason":errors[key]})
	return {"schema":"vc-r82-native-architecture-material/1","current_onscreen_paid_halls":visible,"current_onscreen_castle_roles":castle_rows,"current_onscreen_errors":visible_errors,"loaded_exact_maps":textures.keys(),"source_errors":failed.duplicate(),"actual_raster_verified":false,"phone_verified":false}


func _castle_eligible(v)->Node3D:
	if not Scope.active_view(v) or v.staff_overview or v.sim.players[v.seat].team!=0:return null
	if not v.r78_detailed_keep.current_expected_detail(v,"111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42",15600):return null
	var holder:Node3D=v.r78_detailed_keep.donor
	if not is_instance_valid(holder) or not holder.is_visible_in_tree() or v.camera.is_position_behind(holder.global_position):return null
	if not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(holder.global_position)):return null
	return holder

func _castle_candidate(holder:Node3D)->Array:
	var rows:Array=[]
	var roles:Dictionary={}
	var meshes:Array=holder.find_children("*","MeshInstance3D",true,false)
	if meshes.size()!=8:return []
	for node:MeshInstance3D in meshes:
		if node.mesh==null or node.mesh.get_surface_count()!=1 or not node.is_visible_in_tree():return []
		var src:=node.mesh.surface_get_material(0) as StandardMaterial3D
		if src==null:return []
		var role:String=src.resource_name
		if not role in ["dressed_l1","wood_l1"]:continue
		var old:=node.get_active_material(0) as StandardMaterial3D
		var band:String="dressed" if role=="dressed_l1" else "timber"
		var size:int=256 if role=="dressed_l1" else 128
		if old==null or old!=src or old.albedo_texture==null or old.normal_texture==null or old.albedo_texture.get_width()!=size or old.albedo_texture.get_height()!=size or old.normal_texture.get_width()!=size or old.normal_texture.get_height()!=size:return []
		var tris:int=_triangles(node.mesh,0)
		if (role=="dressed_l1" and tris!=6702) or (role=="wood_l1" and tris not in [48,180]):return []
		var key:String=role+":"+str(tris)
		if roles.has(key):return []
		roles[key]=true
		rows.append({"mesh":node,"slot":0,"role":role,"band":band,"triangles":tris,"old":old,"old_size":size,"old_override":node.get_surface_override_material(0),"old_mesh":node.mesh,"old_transform":node.transform})
	if roles.size()!=3 or not roles.has("dressed_l1:6702") or not roles.has("wood_l1:48") or not roles.has("wood_l1:180"):return []
	return rows

# R368 independent completed six-player stable material owner. Existing
# R132b source mesh and exact affine lower board panels remain authoritative.
const R368Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const R368Compact=preload("res://frontier_compact_production_architecture.gd")
const R368Refinement=preload("res://frontier_compact_production_refinement.gd")
const R368WoodPins=["90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413","499b784619a59b140155120a51e3b9ac24a88d8cc15fa186706b521f39f61a56","73732e3f545e7a3f1daf25b741a1262ce7d69f9326a87addb87b7f578bbb1bf2"]
const R368Roles={"Timber":[350,3.656627],"Boards":[181,2.301273],"Door_Wood":[196,2.357171],"BoardPanels":[20,2.380952],"Tile_Red":[62,1.868509]}
var r368_model:int=0
var r368_last_frame:int=-1
var r368_next_probe:int=0
var r368_bound:Dictionary={}
var r368_held:Dictionary={}
var r368_reason:="not_attempted"

func _r368_scope(v)->bool:
	return R368Scope.active_view(v) and v.sim.r218_identity() and "--r126-native-quality-private" in OS.get_cmdline_user_args()

func _r368_holder(v,id:int,onscreen:bool=true)->Node3D:
	if id>=0 and id<v.sim.sites.size() and v.sim.sites[id].kind=="storehouse":return _r375_granary_holder(v,id,onscreen)
	if id<0 or id>=v.sim.sites.size() or not v.facilities.has(id):return null
	var s:Dictionary=v.sim.sites[id]
	if s.kind!="stable" or s.owner!=v.seat or v.sim.players[s.owner].team!=0 or s.get("legacy_pad",false):return null
	var h:=_eligible(v,id,onscreen)
	if h==null or h.name!=R368Compact.NODE_NAME or h==v.facilities[id].foundation or not h.global_position.is_equal_approx(v.where(s.pos)):return null
	var n:=h.get_node_or_null("AuthenticShelteredStable") as MeshInstance3D
	var boards:=n.get_node_or_null("AuthenticThreeStallFrontPanels") as MeshInstance3D if is_instance_valid(n) else null
	var original:Mesh=R368Compact.original.get(R368Compact.SRC+"stable.glb"+"Stable")
	if original==null or original.get_surface_count()!=8 or not is_instance_valid(n) or n.get_parent()!=h or n.mesh!=R368Refinement.stable_mesh or n.mesh.get_surface_count()!=8 or not n.is_visible_in_tree() or not n.global_transform.basis.get_scale().is_equal_approx(Vector3.ONE*.30):return null
	if not is_instance_valid(boards) or boards.get_parent()!=n or boards.mesh!=R368Refinement.board_panels or boards.mesh.get_surface_count()!=1 or not boards.is_visible_in_tree() or not boards.global_transform.basis.get_scale().is_equal_approx(Vector3.ONE*.30):return null
	if R368Refinement.proof.get("front_removed",0)!=2 or R368Refinement.proof.get("roof_vertices",0)<4 or R368Refinement.proof.get("lower_door_vertices",0)<12:return null
	for slot:int in original.get_surface_count():
		if n.mesh.surface_get_material(slot)!=original.surface_get_material(slot):return null
	if h.has_meta("town_body_meshes") and (n not in h.get_meta("town_body_meshes") or boards not in h.get_meta("town_body_meshes")):return null
	return h

func _r368_maps(v,band:String)->Array:
	if band=="stone":return _r375_granary_stone(v)
	if band=="wood":
		var owner=v.r142_keep.r351_materials
		if owner==null:return []
		var out:Array=[owner.textures.get("wood_color"),owner.textures.get("wood_normal"),owner.textures.get("wood_arm")]
		for i:int in 3:
			if out[i]==null or out[i].get_size()!=Vector2(2048,2048) or not out[i].resource_name.contains(R368WoodPins[i]):return []
		return out
	var clay:Array=[]
	for role:String in ROLES:
		var key:String="clay_"+role
		var t:Texture2D=textures.get(key)
		var pin:Dictionary=PINS[key]
		if t==null or t.get_size()!=Vector2(pin.size,pin.size) or not t.resource_name.contains(pin.sha):return []
		clay.append(t)
	return clay

func _r368_rows(h:Node3D,band:String)->Array:
	if h.get_node_or_null("GranaryBody") is MeshInstance3D:return _r375_granary_rows(h,band)
	var n:=h.get_node_or_null("AuthenticShelteredStable") as MeshInstance3D
	var boards:=n.get_node_or_null("AuthenticThreeStallFrontPanels") as MeshInstance3D
	var seen:Dictionary={};var rows:Array=[]
	for node:MeshInstance3D in [n,boards]:
		if node.layers==0 or node.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:return []
		for slot:int in node.mesh.get_surface_count():
			var src:=node.mesh.surface_get_material(slot) as StandardMaterial3D
			if src==null:return []
			var role:String="BoardPanels" if node==boards and src.resource_name=="Boards" else src.resource_name
			if not R368Roles.has(role) or (band=="roof")!=(role=="Tile_Red"):continue
			var is_roof:bool=role=="Tile_Red"
			var old:=node.get_active_material(slot) as StandardMaterial3D
			var pin:Array=R368Roles[role]
			if seen.has(role) or old==null or old.resource_name!=src.resource_name or not _old_exact(src,old,"clay" if is_roof else "timber") or old.uv1_triplanar or not old.uv1_scale.is_equal_approx(Vector3(.50,.50,1.) if is_roof else Vector3.ONE) or _triangles(node.mesh,slot)!=pin[0]:return []
			var density:float=_r93_uv_repeats(node,slot)
			if not is_finite(density) or absf(density-float(pin[1]))>.05:return []
			if node==boards:
				var original:Mesh=R368Compact.original.get(R368Compact.SRC+"stable.glb"+"Stable")
				var exact:=false
				for source_slot:int in original.get_surface_count():
					if original.surface_get_material(source_slot)==src and src.resource_name=="Boards":exact=true
				if not exact:return []
			seen[role]=true
			rows.append({"node":node,"holder":h,"mesh":node.mesh,"slot":slot,"role":role,"triangles":pin[0],"old":old,"old_override":node.get_surface_override_material(slot),"pose":node.transform,"world_pose":node.global_transform,"layers":node.layers,"shadow":node.cast_shadow,"density":density,"uv":Vector3(.192,.263,1.) if is_roof else Vector3(.50/density,.50/density,1.)})
	return rows if seen.size()==(1 if band=="roof" else 4) else []

func _r368_material(row:Dictionary,band:String,maps:Array)->StandardMaterial3D:
	var prior:StandardMaterial3D=row.old
	var m:=prior.duplicate() as StandardMaterial3D
	if m==null:return null
	m.albedo_texture=maps[0];m.normal_texture=maps[1];m.roughness_texture=maps[2];m.ao_texture=maps[2]
	m.normal_enabled=true;m.ao_enabled=true
	m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN;m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	m.metallic=0.;m.metallic_texture=null;m.roughness=1.;m.uv1_scale=row.uv
	m.normal_scale=.30 if band=="stone" else .32
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m

func _r368_same(row:Dictionary,maps:Array)->bool:
	var n:MeshInstance3D=row.node
	var m:StandardMaterial3D=row.material
	if not is_instance_valid(n) or n.mesh!=row.mesh or n.transform!=row.pose or n.global_transform!=row.world_pose or n.layers!=row.layers or n.cast_shadow!=row.shadow or n.get_active_material(row.slot)!=m:return false
	return m.albedo_texture==maps[0] and m.normal_texture==maps[1] and m.roughness_texture==maps[2] and m.ao_texture==maps[2] and m.normal_enabled and m.ao_enabled and not m.uv1_triplanar and m.uv1_scale.is_equal_approx(row.uv) and m.albedo_color==row.old.albedo_color and m.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN and m.ao_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_RED

func _r368_restore(key:String)->void:
	for row:Dictionary in r368_bound[key].rows:
		var n:MeshInstance3D=row.node
		if is_instance_valid(n) and n.mesh==row.mesh and n.get_active_material(row.slot)==row.material:n.set_surface_override_material(row.slot,row.old_override)
	r368_bound.erase(key)

func _r368_reset()->void:
	for key:String in r368_bound.keys():_r368_restore(key)
	reset();r368_held.clear();r368_model=0;r368_last_frame=-1;r368_next_probe=0;r368_reason="not_attempted"

func r368_stable_tick(v)->void:
	if not _r368_scope(v):
		if r368_model!=0:_r368_reset()
		return
	if r368_model!=v.sim.get_instance_id():
		_r368_reset();r368_model=v.sim.get_instance_id()
	if v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or v.sim.winner>=0 or not v.pending.is_empty() or not v.touch.positions.is_empty() or v.sim.ticks<40:return
	var frame:int=Engine.get_process_frames()
	if frame==r368_last_frame or v.r142_keep.r296_frame==frame or v.r293_woodland.forest_work_frame==frame or v.r316_worker.r316_last_frame==frame or v.r359_spear.r359_last_frame==frame or v.r366_horse.r366_last_frame==frame or v.r356_last_frame==frame or v.r341_house_thatch.last_frame==frame or v.r345_barracks_masonry.last_frame==frame or v.r350_six_ore.last_frame==frame:return
	if v.sim.ticks<r368_next_probe:return
	var current_ids:Dictionary={}
	for key:String in r368_bound.keys():
		var rec:Dictionary=r368_bound[key]
		var host:=_r368_holder(v,rec.id,false)
		if host==null:
			if not v.facilities.has(rec.id) or not is_instance_valid(rec.rows[0].node):_r368_restore(key)
			else:current_ids[rec.id]=rec.kind
			continue
		var t:Array=_r368_maps(v,rec.band)
		if host!=rec.holder or (not t.is_empty() and not rec.rows.all(func(row):return _r368_same(row,t))):
			_r368_restore(key);r368_held[key]="exact current stable identity/material changed; restored"
		else:current_ids[rec.id]=rec.kind
	# Limit current visual owners to two paid buildings per native kind; one band/one upload
	# per idle deferred frame. Roof holds do not erase genuine wood.
	for id:int in v.facilities:
		if id<0 or id>=v.sim.sites.size():continue
		var kind:String=v.sim.sites[id].kind
		if kind not in ["stable","storehouse"]:continue
		if not current_ids.has(id) and current_ids.values().count(kind)>=2:continue
		var h:=_r368_holder(v,id)
		if h==null:continue
		var bands:Array[String]=["wood","stone","roof"] if kind=="storehouse" else ["wood","roof"]
		for band:String in bands:
			var key:String="%d:%s"%[id,band]
			if r368_bound.has(key) or r368_held.has(key):continue
			var rows:=_r368_rows(h,band)
			if rows.is_empty():
				r368_held[key]="exact authored role, fitted source, UV or low-res prior held"
				continue
			var maps:=_r368_maps(v,band)
			if maps.is_empty():
				if band!="roof":
					r368_reason="awaiting shared original 2K "+band+" color/normal/ARM";continue
				r368_last_frame=frame
				if not _load_one("clay"):
					r368_held[key]="exact existing clay original/aux decode held";return
				r368_reason="one exact clay map loaded for current paid stable"
				maps=_r368_maps(v,band)
				if maps.is_empty():return
				if _r368_holder(v,id)!=h:return
				var after:=_r368_rows(h,band)
				if after.size()!=1 or after[0].node!=rows[0].node or after[0].old!=rows[0].old or after[0].mesh!=rows[0].mesh or after[0].world_pose!=rows[0].world_pose:return
				rows=after
			r368_last_frame=frame
			for row:Dictionary in rows:
				row["material"]=_r368_material(row,band,maps)
				if row.material==null:r368_held[key]="stable source material creation held";return
			for row:Dictionary in rows:row.node.set_surface_override_material(row.slot,row.material)
			if not rows.all(func(row):return _r368_same(row,maps)):
				for row:Dictionary in rows:row.node.set_surface_override_material(row.slot,row.old_override)
				r368_held[key]="atomic stable band assignment held";return
			r368_bound[key]={"id":id,"kind":kind,"band":band,"holder":h,"rows":rows};r368_reason=""
			return
	r368_next_probe=v.sim.ticks+10

func r368_stable_receipt(v)->Dictionary:
	var actual:Array=[];var errors:Array=[];var granary:Array=[];var granary_errors:Array=[]
	if _r368_scope(v) and r368_model==v.sim.get_instance_id():
		for rec:Dictionary in r368_bound.values():
			if _r368_holder(v,rec.id)!=rec.holder:continue
			var maps:=_r368_maps(v,rec.band)
			if maps.is_empty() or not rec.rows.all(func(row):return _r368_same(row,maps) and row.node.is_visible_in_tree()):continue
			var roles:Array=[]
			for row:Dictionary in rec.rows:
				var old_size:Array=[512,0] if rec.band=="stone" else [128,128] if rec.kind=="stable" and rec.band=="roof" else [512,512]
				var pins:Array=R368WoodPins if rec.band=="wood" else R375StonePins if rec.band=="stone" else [PINS.clay_diff.sha,PINS.clay_normal.sha,PINS.clay_arm.sha]
				roles.append({"role":row.role,"triangles":row.triangles,"previous_color_normal_pixels":old_size,"actual_color_normal_arm_pixels":maps.map(func(t):return t.get_width()),"actual_source_sha256":pins,"source_uv_repeats_per_metre":row.density,"actual_uv_sampling":[row.uv.x,row.uv.y],"same_mesh_pose_layers_shadow":true})
			if rec.kind=="stable":actual.append({"site":rec.id,"band":rec.band,"roles":roles,"actual_geometry_role_count":roles.size(),"actual_existing_refinement_proof":R368Refinement.proof.duplicate(true),"all_three_maps_original_2k":rec.band=="wood","clay_normal_and_arm_are_1k_derivatives":rec.band=="roof"})
			else:granary.append({"site":rec.id,"band":rec.band,"roles":roles,"actual_native_locked_granary":true,"original_donor_cc_by4":true,"all_three_maps_original_2k":rec.band!="roof","clay_normal_and_arm_are_1k_derivatives":rec.band=="roof"})
		for key:String in r368_held:
			var id:int=int(key.get_slice(":",0))
			if _r368_holder(v,id)!=null:
				var e:Dictionary={"site_band":key,"reason":r368_held[key]}
				if v.sim.sites[id].kind=="storehouse":granary_errors.append(e)
				else:errors.append(e)
	return {"schema":"vc-r368-current-six-authored-stable-materials/1","actual_current_bound_bands":actual,"actual_current_held_bands":errors,"r375_current_granary_bands":granary,"r375_current_granary_holds":granary_errors,"r375_full_granary_2k_claim":false,"actual_reason":r368_reason,"actual_clay_loaded_keys":textures.keys(),"wood_original_2k_source_pins":R368WoodPins,"actual_gameplay_geometry_changed":false,"actual_raster_verified":false,"phone_verified":false,"full_stable_2k_claim":false}

# R375: the actual licensed Granary body on the same native paid storehouse
# route. Borrow the keep's authenticated photos; do not create proxy geometry,
# new collision, source image upscales, or a second wood/stone upload.
const R375GranaryRoles={
	"Timber":[596,1.99433552,"wood","oak","oak_normal",.50],
	"Boards":[358,1.26406257,"wood","boards","boards_normal",.50],
	"Door_Wood":[28,1.29400655,"wood","boards","boards_normal",.50],
	"Tile_Red":[62,.98931625,"roof","tiles","tiles_normal",.40],
	"Stone_Trim":[1296,.87226401,"stone","ashlar","",.50]}
const R375GranaryPath="res://art/settlement/storehouse_"
const R375StonePins=["63cc2220ed9e72c8dda620474c10fc26657552c5309c77c114b5ac725edfb902","16c8a4e4828752992725a57b2b69d32021f15dbc3548bced3f786a03e40cf5fe","50b7486187a39cf92bdd27f2723b45d048458dae8eca20723f447bbfe7057b8c"]

func _r375_granary_holder(v,id:int,onscreen:bool=true)->Node3D:
	if id<0 or id>=v.sim.sites.size() or not v.facilities.has(id):return null
	var s:Dictionary=v.sim.sites[id]
	if s.kind!="storehouse" or s.owner!=v.seat or v.sim.players[s.owner].team!=0 or s.get("legacy_pad",false):return null
	if not v.compact_unified_mechanics_active():return null
	var h:=_eligible(v,id,onscreen)
	if h==null or h==v.facilities[id].foundation or not h.global_position.is_equal_approx(v.where(s.pos)):return null
	var n:=h.get_node_or_null("GranaryBody") as MeshInstance3D
	if n==null or n.get_parent()!=h or n.mesh!=R107StorehouseArt.body or n.mesh.get_surface_count()!=6 or not n.is_visible_in_tree() or not n.global_transform.basis.get_scale().is_equal_approx(Vector3.ONE*R107StorehouseArt.SCALE) or not n.position.is_equal_approx(R107StorehouseArt.local_origin):return null
	if h.has_meta("town_body_meshes") and n not in h.get_meta("town_body_meshes"):return null
	return h

func _r375_granary_rows(h:Node3D,band:String)->Array:
	var n:=h.get_node_or_null("GranaryBody") as MeshInstance3D
	if n==null or n.mesh!=R107StorehouseArt.body or n.layers==0 or n.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:return []
	var seen:Dictionary={};var rows:Array=[]
	for slot:int in n.mesh.get_surface_count():
		var src:=n.mesh.surface_get_material(slot) as StandardMaterial3D
		if src==null:return []
		var role:String=src.resource_name
		if not R375GranaryRoles.has(role):continue
		var pin:Array=R375GranaryRoles[role]
		if pin[2]!=band:continue
		var old:=n.get_active_material(slot) as StandardMaterial3D
		# Exact current donor source role, old texture object and old per-site
		# finish are mandatory; no atlas-wide replacement or unrelated Iron.
		if seen.has(role) or old==null or old.resource_name!=role or _triangles(n.mesh,slot)!=pin[0]:return []
		if old.albedo_texture==null or old.albedo_texture!=src.albedo_texture or old.albedo_texture.resource_path!=R375GranaryPath+str(pin[3])+".jpg" or old.albedo_texture.get_size()!=Vector2(512,512):return []
		if str(pin[4]).is_empty():
			if old.normal_enabled or old.normal_texture!=null:return []
		elif not old.normal_enabled or old.normal_texture==null or old.normal_texture!=src.normal_texture or old.normal_texture.resource_path!=R375GranaryPath+str(pin[4])+".jpg" or old.normal_texture.get_size()!=Vector2(512,512):return []
		if old.uv1_triplanar or not old.uv1_scale.is_equal_approx(Vector3.ONE):return []
		var density:float=_r93_uv_repeats(n,slot)
		if not is_finite(density) or absf(density-float(pin[1]))>.05:return []
		var scale:float=float(pin[5])/density
		if not is_finite(scale) or scale<.15 or scale>1.:return []
		seen[role]=true
		rows.append({"node":n,"holder":h,"mesh":n.mesh,"slot":slot,"role":role,"triangles":pin[0],"old":old,"old_override":n.get_surface_override_material(slot),"pose":n.transform,"world_pose":n.global_transform,"layers":n.layers,"shadow":n.cast_shadow,"density":density,"uv":Vector3(scale,scale,1.),"granary":true})
	return rows if seen.size()==(3 if band=="wood" else 1) else []

func _r375_granary_stone(v)->Array:
	var k=v.r142_keep
	if k==null or k.r296_ashlar==null:return []
	var t:Array=[k.r296_ashlar.textures.get("dressed_diff"),k.r296_ashlar.textures.get("r198_dressed_normal"),k.r296_ashlar.textures.get("r198_dressed_arm")]
	for i:int in 3:
		if t[i]==null or t[i].get_size()!=Vector2(2048,2048) or not t[i].resource_name.contains(R375StonePins[i]):return []
	return t
