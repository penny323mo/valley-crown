extends RefCounted
## Four exact current native 6P owned Warden gate/body slots: 228 timber
## and 84 iron triangles. Independent material overrides only; no geometry,
## collision, logical cells, gameplay, camera or visibility mutation.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Architecture=preload("res://frontier_r82_native_architecture.gd")
const IronShader=preload("res://frontier_r351_six_keep_iron.gdshader")
const IRON_SHADER_SHA="a9af3cf59e6b2068d6cd12da74934a6be31da15505018422eaad90934bc38cf1"
const CASTLE_SHA="111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42"
const CASTLE_ROLES={"dark_l1":1260,"dressed_l1":6702,"iron_l1":84,"lead_l1":94,"stone_l1":7232,"wood_l1":228}
const ROLE_COUNTS={"body_iron":["iron_l1",24,64,17.6945],"portcullis_iron":["iron_l1",60,64,17.5973],"body_wood":["wood_l1",48,128,8.8537],"portcullis_wood":["wood_l1",180,128,8.8538]}
const TIMBER_ROOT="res://art/native-r80-paid-halls/"
const STEEL_ROOT="res://art/native-r170-helmet/"
const DONOR_ROOT="res://art/native-r76-title/tevy-castle-keep-lod1-standard_"
const BASE_PINS={
	"wood_color":{"path":TIMBER_ROOT+"medieval_wood_diff_2k.jpg.bin","bytes":3034644,"sha":"90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413","size":2048},
	"wood_normal":{"path":TIMBER_ROOT+"medieval_wood_nor_gl_r66_1k.jpg.bin","bytes":911787,"sha":"2e030a3d124249ba6e5a9f7bd4b44c59dd612e33502597dbb5452cfb3e1d9d99","size":1024},
	"wood_arm":{"path":TIMBER_ROOT+"medieval_wood_arm_r66_1k.jpg.bin","bytes":569729,"sha":"24c4fe3f0089cc554763e730ba74dd859708524d2fb5fdc7ed6b5b8f67c55095","size":1024},
	"iron_color":{"path":STEEL_ROOT+"Metal053A_2K-JPG_Color.jpg.bin","bytes":2474375,"sha":"60a0d63db9c2c3b47ff304d4c25e08de60081fce72357df33e89b5933d99350c","size":2048},
	"iron_normal":{"path":STEEL_ROOT+"Metal053A_2K-JPG_NormalGL.jpg.bin","bytes":1195811,"sha":"9a5dcecbac6d8ff8d8f2e7f1d4f4f2d9698b75d6d2ecce22f1fcaed7df449bf7","size":2048},
	"iron_roughness":{"path":STEEL_ROOT+"Metal053A_2K-JPG_Roughness.jpg.bin","bytes":1451017,"sha":"d6f63e5522620485f83763c900d0ebe3600fa35f52e66650c8f1d75d55122138","size":2048},
	"iron_metalness":{"path":STEEL_ROOT+"Metal053A_2K-JPG_Metalness.jpg.bin","bytes":123834,"sha":"cf972a463225331ad37419d873e5077bf0c5a9978eebd98f2bed2aacd5ee3bc4","size":2048}}
# Optional future two exact originals are known from the original R66
# acquisition, but are not present in R346 source or its inherited PCK.
# This source-only lane will remain truthful [2048,1024,1024] until both
# exact originals are independently packed and actually admitted.
const FULL_WOOD_AUX={
	"wood_normal":{"path":TIMBER_ROOT+"medieval_wood_nor_gl_2k.jpg.bin","bytes":2928634,"sha":"499b784619a59b140155120a51e3b9ac24a88d8cc15fa186706b521f39f61a56","size":2048},
	"wood_arm":{"path":TIMBER_ROOT+"medieval_wood_arm_2k.jpg.bin","bytes":733544,"sha":"73732e3f545e7a3f1daf25b741a1262ce7d69f9326a87addb87b7f578bbb1bf2","size":2048}}
const MAP_ORDER=["wood_color","wood_normal","wood_arm","iron_color","iron_normal","iron_roughness","iron_metalness"]
var textures:Dictionary={}
var pins:Dictionary={}
var bound:Array[Dictionary]=[]
var reason:="not_attempted"
var last_frame:int=-1
var failed:=false
var model_id:int=0
var density_probe=Architecture.new()

func restore():
	for row:Dictionary in bound:
		var n:MeshInstance3D=row.mesh
		if is_instance_valid(n) and n.mesh==row.original_mesh and n.get_active_material(0)==row.replacement:n.set_surface_override_material(0,row.prior)
	bound.clear()

func reset():
	restore();textures.clear();pins.clear();reason="not_attempted";last_frame=-1;failed=false;model_id=0

func _hold(why:String)->bool:
	restore();textures.clear();failed=true;reason=why
	return true

func _scope(v,k)->bool:
	return Scope.active_view(v) and v.sim.r218_identity() and v.seat==0 and v.sim.players[v.seat].team==0 and k.current_expected_detail(v,CASTLE_SHA,15600) and k.actual_roles==CASTLE_ROLES

func _onscreen(v,k)->bool:
	return is_instance_valid(v.camera) and is_instance_valid(k.donor) and not v.camera.is_position_behind(k.donor.global_position) and v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(k.donor.global_position))

func _initial_pins()->bool:
	if IronShader.code.sha256_text()!=IRON_SHADER_SHA:return false
	pins=BASE_PINS.duplicate(true)
	var n:bool=FileAccess.file_exists(FULL_WOOD_AUX.wood_normal.path)
	var a:bool=FileAccess.file_exists(FULL_WOOD_AUX.wood_arm.path)
	if n!=a:return false
	if n and a:
		pins.wood_normal=FULL_WOOD_AUX.wood_normal
		pins.wood_arm=FULL_WOOD_AUX.wood_arm
	return true

func _load(role:String)->bool:
	var p:Dictionary=pins[role]
	var raw:=FileAccess.get_file_as_bytes(p.path)
	if raw.size()!=p.bytes or FileAccess.get_sha256(p.path)!=p.sha:return false
	var image:=Image.new()
	if image.load_jpg_from_buffer(raw)!=OK or image.get_size()!=Vector2i(p.size,p.size) or image.generate_mipmaps(role.ends_with("_normal"))!=OK:return false
	var tex:=ImageTexture.create_from_image(image)
	if tex==null or tex.get_size()!=Vector2(p.size,p.size):return false
	tex.resource_name=("R351 authenticated 1K derivative " if p.size==1024 else "R351 authentic original 2K ")+role+" "+str(p.sha)
	textures[role]=tex
	return true

func _old_map(t:Texture2D,role:String,suffix:String,size:int)->bool:
	if t==null or t.get_size()!=Vector2(size,size):return false
	var path:String=DONOR_ROOT+role+"_"+suffix+".png"
	# The exact GLB SHA and native loaded mesh are established by R78.
	# Allow original resource path or the corresponding importer remap.
	var imported_name:String=path.get_file()+"-"
	return t.resource_path==path or (t.resource_path.begins_with("res://.godot/imported/"+imported_name) and t.resource_path.ends_with(".ctex"))

func _candidate(v,k)->Array[Dictionary]:
	if not _scope(v,k) or not _onscreen(v,k):return []
	var rows:Array[Dictionary]=[];var names:Dictionary={}
	var mesh_nodes:Array=k.donor.find_children("*","MeshInstance3D",true,false)
	if mesh_nodes.size()!=8:return []
	for n:MeshInstance3D in mesh_nodes:
		if n.mesh==null or n.mesh.get_surface_count()!=1 or not n.is_visible_in_tree() or n.layers==0:return []
		var src:=n.mesh.surface_get_material(0) as StandardMaterial3D
		if src==null:return []
		if src.resource_name not in ["wood_l1","iron_l1"]:continue
		var name:String=str(n.name)
		if not ROLE_COUNTS.has(name) or names.has(name):return []
		var expected:Array=ROLE_COUNTS[name]
		var role:String=expected[0];var count:int=expected[1];var size:int=expected[2]
		if src.resource_name!=role or n.get_active_material(0)!=src or src.uv1_triplanar or not src.uv1_scale.is_equal_approx(Vector3.ONE) or not src.uv1_offset.is_equal_approx(Vector3.ZERO) or src.cull_mode!=BaseMaterial3D.CULL_DISABLED or src.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED:return []
		if not _old_map(src.albedo_texture,role,"color",size) or not _old_map(src.normal_texture,role,"normal",size) or not _old_map(src.roughness_texture,role,"orm",size) or not src.normal_enabled or src.roughness_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_GREEN:return []
		if n.get_surface_override_material(0)!=null or density_probe._triangles(n.mesh,0)!=count:return []
		var repeat:float=density_probe._r93_uv_repeats(n,0)
		if not is_finite(repeat) or absf(repeat-float(expected[3]))>.05*float(expected[3]):return []
		var arrays:Array=n.mesh.surface_get_arrays(0)
		var p:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var uv:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV]
		var tangents:PackedFloat32Array=arrays[Mesh.ARRAY_TANGENT]
		var ids:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
		if p.is_empty() or uv.size()!=p.size() or tangents.size()!=p.size()*4 or ids.size()!=count*3:return []
		for i:int in range(0,ids.size(),3):
			if absf((uv[ids[i+1]]-uv[ids[i]]).cross(uv[ids[i+2]]-uv[ids[i]]))<1.e-10:return []
		names[name]=true
		rows.append({"mesh":n,"name":name,"role":role,"tris":count,"old":src,"prior":n.get_surface_override_material(0),"original_mesh":n.mesh,"pose":n.global_transform,"local_pose":n.transform,"layers":n.layers,"shadow":n.cast_shadow,"repeat":repeat})
	if rows.size()!=4 or names.size()!=4 or not ROLE_COUNTS.keys().all(func(key):return names.has(key)):return []
	return rows

func _wood_material(src:StandardMaterial3D)->Material:
	var mat:=src.duplicate() as StandardMaterial3D
	if mat==null:return null
	mat.albedo_texture=textures.wood_color;mat.normal_texture=textures.wood_normal;mat.normal_enabled=true
	mat.roughness_texture=textures.wood_arm;mat.ao_texture=textures.wood_arm;mat.ao_enabled=true
	mat.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN;mat.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	mat.roughness=1.;mat.metallic=0.;mat.metallic_texture=null
	# Maintain inherited source vertex pigment and reduce photo repetition to
	# the existing R93 castle timber reading band (~1.59 repeats per metre).
	mat.albedo_color*=Color(.68,.59,.50);mat.uv1_scale=Vector3(.18,.18,1.);mat.normal_scale=.36
	mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return mat

func _iron_material(src:StandardMaterial3D)->Material:
	var mat:=ShaderMaterial.new();mat.shader=IronShader
	for role:String in ["iron_color","iron_normal","iron_roughness","iron_metalness"]:mat.set_shader_parameter(role,textures[role])
	mat.set_shader_parameter("source_tint",src.albedo_color)
	mat.set_shader_parameter("source_vertex_color",src.vertex_color_use_as_albedo)
	mat.set_shader_parameter("source_specular",src.metallic_specular)
	return mat

func _material_current(row:Dictionary)->bool:
	var n:MeshInstance3D=row.mesh
	if not is_instance_valid(n) or not n.is_visible_in_tree() or n.mesh!=row.original_mesh or not n.transform.is_equal_approx(row.local_pose) or not n.global_transform.is_equal_approx(row.pose) or n.layers!=row.layers or n.cast_shadow!=row.shadow or n.get_active_material(0)!=row.replacement:return false
	if row.role=="wood_l1":
		var mat:=row.replacement as StandardMaterial3D
		return mat!=null and mat.albedo_texture==textures.wood_color and mat.normal_texture==textures.wood_normal and mat.roughness_texture==textures.wood_arm and mat.ao_texture==textures.wood_arm and mat.normal_enabled and mat.ao_enabled and mat.uv1_scale.is_equal_approx(Vector3(.18,.18,1.)) and mat.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN and mat.ao_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_RED and mat.metallic==0. and mat.vertex_color_use_as_albedo==row.old.vertex_color_use_as_albedo
	var iron:=row.replacement as ShaderMaterial
	if iron==null or iron.shader!=IronShader:return false
	for role:String in ["iron_color","iron_normal","iron_roughness","iron_metalness"]:
		if iron.get_shader_parameter(role)!=textures[role]:return false
	return iron.get_shader_parameter("source_tint")==row.old.albedo_color and iron.get_shader_parameter("source_vertex_color")==row.old.vertex_color_use_as_albedo and is_equal_approx(float(iron.get_shader_parameter("source_specular")),row.old.metallic_specular)

func tick(v,k,frame:int)->bool:
	if not _scope(v,k):restore();return false
	if failed or not _onscreen(v,k):return false
	if model_id==0:model_id=v.sim.get_instance_id()
	if model_id!=v.sim.get_instance_id():return _hold("native model identity changed")
	if not bound.is_empty():
		if not bound.all(func(row):return _material_current(row)):return _hold("bound role changed; original material restored")
		return false
	if frame==last_frame:return false
	# Verify exact donor four roles before any optional decode, and again
	# after seven single-frame uploads. No repeated source failure retries.
	var rows:=_candidate(v,k)
	last_frame=frame
	if rows.size()!=4:return _hold("exact current native timber/iron donor identity held")
	if pins.is_empty() and not _initial_pins():return _hold("source shader or optional paired original timber pins held")
	for role:String in MAP_ORDER:
		if not textures.has(role):
			if not _load(role):return _hold("exact material source decode/dimensions held: "+role)
			return true
	for row:Dictionary in rows:
		var mat:Material=_wood_material(row.old) if row.role=="wood_l1" else _iron_material(row.old)
		if mat==null:return _hold("exact cloned material held")
		row["replacement"]=mat
	for row:Dictionary in rows:row.mesh.set_surface_override_material(0,row.replacement)
	bound=rows
	if not bound.all(func(row):return _material_current(row)):return _hold("four exact native material assignments held; original restored")
	reason="current authentic materials bound"
	return true

func receipt(v,k)->Dictionary:
	var ok:bool=_scope(v,k) and _onscreen(v,k) and model_id==v.sim.get_instance_id() and bound.size()==4 and bound.all(func(row):return _material_current(row))
	var rows:Array[Dictionary]=[]
	var expected:Dictionary={}
	if ok:
		for role:String in MAP_ORDER:
			var t:Texture2D=textures[role]
			if t==null or t.get_size()!=Vector2(pins[role].size,pins[role].size) or not t.resource_name.contains(pins[role].sha):ok=false;break
	if ok:
		for row:Dictionary in bound:
			var keys:Array=["wood_color","wood_normal","wood_arm"] if row.role=="wood_l1" else ["iron_color","iron_normal","iron_roughness","iron_metalness"]
			var scale:float=.18 if row.role=="wood_l1" else .28
			rows.append({"name":row.name,"role":row.role,"triangles":row.tris,"original_donor_map_width":ROLE_COUNTS[row.name][2],"actual_map_widths":keys.map(func(key):return textures[key].get_width()),"actual_map_sha256":keys.map(func(key):return pins[key].sha),"old_native_uv_repeats":row.repeat,"new_native_uv_repeats":row.repeat*scale,"same_native_source_mesh_pose_layers_shadow":true})
		for role:String in MAP_ORDER:expected[role]=pins[role].sha
	return {"schema":"vc-r351-native-six-keep-materials/1","actual_current_four_slots":rows,"actual_current_native_map_pins":expected,"actual_current_wood_triangles":228 if ok else 0,"actual_current_iron_triangles":84 if ok else 0,"actual_all_wood_aux_original_2k":ok and pins.wood_normal.size==2048 and pins.wood_arm.size==2048,"actual_iron_source_four_original_2k":ok,"unchanged_lead_roof_94_triangles":true,"reason":reason,"actual_raster_verified":false,"phone_verified":false,"full_keep_2k_claim":false}
