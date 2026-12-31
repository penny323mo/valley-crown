extends RefCounted
## Four exact current native 6P owned Warden gate/body slots: 228 timber
## and 84 iron triangles. Independent material overrides only; no geometry,
## collision, logical cells, gameplay, camera or visibility mutation.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Architecture=preload("res://frontier_r82_native_architecture.gd")
const IronShader=preload("res://frontier_r351_six_keep_iron.gdshader")
const Slate=preload("res://frontier_r194_slate_pitched_roof.gdshader")
const SLATE_SHADER_SHA="d87b7e8abba3f7b9dc9f754e68727624cab384264a75d1d34b4fcaa954886953"
const ROOF_FORMAT=0x82000101f
const ROOF_REPEAT=.55
const ROOF_PINS={
	"roof_diff":{"path":"res://art/native-r80-paid-halls/roof_slates_02_diff_2k.jpg.bin","bytes":1838933,"sha":"5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4","size":2048},
	"roof_normal":{"path":"res://art/native-r80-paid-halls/roof_slates_02_nor_gl_2k.jpg.bin","bytes":2919261,"sha":"4ff2618aa5f2eac52f728b8b4f7e715d87c410719effc66eb6f528378ef9f49e","size":2048},
	"roof_arm":{"path":"res://art/native-r80-paid-halls/roof_slates_02_arm_2k.jpg.bin","bytes":788012,"sha":"2696f42f9d3d021ce32fa7999bbb0b1e33dab673a5df2a334214526d1d456193","size":2048}}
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

# R359 original 2K slate roof on same authentic native six-player 94-triangles.
# A separate current-role owner prevents failure here invalidating timber/iron.
var roof_textures:Dictionary={}
var roof_row:Dictionary={}
var roof_failure:=""
var roof_last_frame:int=-1
var roof_model_id:int=0

func _restore_roof():
	if not roof_row.is_empty():
		var n:MeshInstance3D=roof_row.mesh
		if is_instance_valid(n) and n.mesh==roof_row.original_mesh and n.get_active_material(0)==roof_row.replacement:n.set_surface_override_material(0,roof_row.prior)
	roof_row.clear()

func _restore_wood_iron():
	for row:Dictionary in bound:
		var n:MeshInstance3D=row.mesh
		if is_instance_valid(n) and n.mesh==row.original_mesh and n.get_active_material(0)==row.replacement:n.set_surface_override_material(0,row.prior)
	bound.clear()

func restore():
	_restore_roof();_restore_wood_iron()

func reset():
	restore();roof_textures.clear();roof_failure="";roof_last_frame=-1;roof_model_id=0;textures.clear();pins.clear();reason="not_attempted";last_frame=-1;failed=false;model_id=0;r360_gate_observation.clear()

func _hold(why:String)->bool:
	_restore_wood_iron();textures.clear();failed=true;reason=why
	return true

func _scope(v,k)->bool:
	return Scope.active_view(v) and v.sim.r218_identity() and v.seat==0 and v.sim.players[v.seat].team==0 and k.current_expected_detail(v,CASTLE_SHA,15600) and k.actual_roles==CASTLE_ROLES

# Default native R102 may admit only the authenticated pitched roof.
# Keep the broader timber/iron/trim candidate's R218 gate unchanged.
func _roof_scope(v,k)->bool:
	return _scope(v,k) or (k._r102_default_dressed(v) and v.seat==0 and v.sim.players[v.seat].team==0 and k.current_expected_detail(v,CASTLE_SHA,15600) and k.actual_roles==CASTLE_ROLES)

func tick_default_roof(v,k,frame:int)->bool:
	if not k._r102_default_dressed(v) or not _roof_scope(v,k) or not _onscreen(v,k):_restore_roof();return false
	return _roof_tick(v,k,frame)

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

# R360: exact original eight mesh nodes remain under the same R78 donor,
# while independently admitted R306 genuine trim intentionally adds three
# descendants after initial R78 mount. Partition only the exact currently
# owned helper objects; no unknown extra meshes or relaxed role checks.
const R360_ORIGINAL_NODES={
	"body_dark":["dark_l1",1260],"body_dressed":["dressed_l1",6702],
	"body_iron":["iron_l1",24],"body_lead":["lead_l1",94],
	"body_stone":["stone_l1",7232],"body_wood":["wood_l1",48],
	"portcullis_iron":["iron_l1",60],"portcullis_wood":["wood_l1",180]}
const R360_CAP_NODES={
	"AuthenticInnerCopingLeft":574,"AuthenticInnerCopingRight":574,"AuthenticGateArchTrim":984}
var r360_gate_observation:Dictionary={}

func _r360_partition(k)->Dictionary:
	var all:Array=k.donor.find_children("*","MeshInstance3D",true,false)
	var count:int=all.size()
	var approved:Array[MeshInstance3D]=[]
	var holder:Node3D=k.r306_caps.holder
	if is_instance_valid(holder):
		var caps=k.r306_caps
		if holder.get_parent()!=k.donor or holder.name!="R306AuthenticCopingAndGateTrim" or holder.get_child_count()!=3 or caps.parts.size()!=3 or not caps.r317_source_auth or caps.material==null or holder.visible!=caps.safe:
			return {"error":"exact R306 owner/holder/source auth held","actual_recursive_count":count}
		var names:Dictionary={}
		for n:MeshInstance3D in caps.parts:
			if not is_instance_valid(n) or n.get_parent()!=holder or n not in all or n in approved or n.mesh==null or n.mesh.get_surface_count()!=1:
				return {"error":"exact R306 owned object/mesh held","actual_recursive_count":count}
			var name:String=str(n.name)
			if not R360_CAP_NODES.has(name) or names.has(name):
				return {"error":"exact R306 unique named descendant held","actual_recursive_count":count}
			var expected:Mesh=caps.gate if name=="AuthenticGateArchTrim" else caps.caps
			var authored:=n.mesh.surface_get_material(0) as StandardMaterial3D
			if n.mesh!=expected or authored==null or authored.resource_name!="modular_fort_01_trim_1" or n.get_active_material(0)!=caps.material or n.layers!=k.original_layers or n.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or n.is_visible_in_tree()!=caps.safe or density_probe._triangles(n.mesh,0)!=int(R360_CAP_NODES[name]):
				return {"error":"exact R306 source geometry/material/visibility identity held","actual_recursive_count":count,"name":name}
			approved.append(n);names[name]=true
		if approved.size()!=3 or names.size()!=3 or not R360_CAP_NODES.keys().all(func(name):return names.has(name)):
			return {"error":"exact R306 3 authored parts held","actual_recursive_count":count}
	elif not k.r306_caps.parts.is_empty():
		return {"error":"R306 holder missing with retained part records","actual_recursive_count":count}
	if count!=8+approved.size():
		return {"error":"unknown donor descendants; expected exactly 8 originals + independently verified R306 objects","actual_recursive_count":count,"exact_approved_R306_count":approved.size()}
	var originals:Array[MeshInstance3D]=[];var seen:Dictionary={};var by_name:Dictionary={};var roles:Dictionary={};var triangles:int=0
	for n:MeshInstance3D in all:
		if n in approved:continue
		var name:String=str(n.name)
		if not R360_ORIGINAL_NODES.has(name) or seen.has(name) or n.mesh==null or n.mesh.get_surface_count()!=1 or not n.is_visible_in_tree() or n.layers==0:
			return {"error":"exact original donor unique named visible mesh held","actual_recursive_count":count,"exact_approved_R306_count":approved.size(),"name":name}
		var original:=n.mesh.surface_get_material(0) as StandardMaterial3D
		var spec:Array=R360_ORIGINAL_NODES[name]
		if original==null or original.resource_name!=spec[0] or density_probe._triangles(n.mesh,0)!=int(spec[1]):
			return {"error":"exact original donor role/count held","actual_recursive_count":count,"exact_approved_R306_count":approved.size(),"name":name}
		var role:String=original.resource_name
		roles[role]=int(roles.get(role,0))+int(spec[1]);triangles+=int(spec[1])
		originals.append(n);seen[name]=true;by_name[name]=n
	if originals.size()!=8 or seen.size()!=8 or triangles!=15600 or roles!=CASTLE_ROLES or not R360_ORIGINAL_NODES.keys().all(func(name):return seen.has(name)):
		return {"error":"exact donor 8 original names/15600 role closure held","actual_recursive_count":count,"exact_approved_R306_count":approved.size()}
	# Preserve original authored hierarchy, not merely similar mesh names:
	# six body siblings and exactly two portcullis children under its pivot.
	var body_parent:Node=by_name["body_dark"].get_parent()
	var gate_parent:Node=by_name["portcullis_iron"].get_parent()
	if not is_instance_valid(body_parent) or not is_instance_valid(gate_parent) or gate_parent.name!="portcullis" or gate_parent.get_parent()!=body_parent or by_name["portcullis_wood"].get_parent()!=gate_parent:
		return {"error":"exact original portcullis hierarchy held","actual_recursive_count":count,"exact_approved_R306_count":approved.size()}
	for name:String in ["body_dressed","body_iron","body_lead","body_stone","body_wood"]:
		if by_name[name].get_parent()!=body_parent:return {"error":"exact original body sibling hierarchy held","actual_recursive_count":count,"exact_approved_R306_count":approved.size(),"name":name}
	return {"originals":originals,"actual_recursive_count":count,"exact_approved_R306_count":approved.size(),"exact_original_count":originals.size(),"actual_original_triangles":triangles,"actual_original_roles":roles}

func _r360_held_role(gate:String,n:MeshInstance3D,src:StandardMaterial3D,repeat:float=-1.)->Array[Dictionary]:
	# Bounded once-per-attempt observation of the exact current owned role;
	# this records why the same strict gates reject without changing them.
	r360_gate_observation["first_rejecting_gate"]=gate
	r360_gate_observation["first_rejected_role"]={"name":str(n.name),"role":src.resource_name,"mesh_resource":n.mesh.resource_name,"actual_surface_count":n.mesh.get_surface_count(),"actual_triangles":density_probe._triangles(n.mesh,0),"active_source_identity":n.get_active_material(0)==src,"surface_override_null":n.get_surface_override_material(0)==null,"uv1_triplanar":src.uv1_triplanar,"uv1_scale":[src.uv1_scale.x,src.uv1_scale.y,src.uv1_scale.z],"uv1_offset":[src.uv1_offset.x,src.uv1_offset.y,src.uv1_offset.z],"actual_cull_mode":int(src.cull_mode),"transparency_mode":int(src.transparency),"normal_enabled":src.normal_enabled,"roughness_channel":int(src.roughness_texture_channel),"actual_uv_repeats":repeat if is_finite(repeat) else null}
	var maps:Dictionary={}
	for key:String in ["color","normal","orm"]:
		var t:Texture2D=src.albedo_texture if key=="color" else (src.normal_texture if key=="normal" else src.roughness_texture)
		maps[key]={"path":t.resource_path,"pixels":[t.get_width(),t.get_height()]} if t!=null else {}
	r360_gate_observation.first_rejected_role["actual_maps"]=maps
	return []

func _candidate(v,k)->Array[Dictionary]:
	if not _scope(v,k) or not _onscreen(v,k):return []
	var rows:Array[Dictionary]=[];var names:Dictionary={}
	var partition:=_r360_partition(k)
	r360_gate_observation=partition.duplicate(false);r360_gate_observation.erase("originals")
	if not partition.has("originals"):return []
	var mesh_nodes:Array=partition.originals
	for n:MeshInstance3D in mesh_nodes:
		if n.mesh==null or n.mesh.get_surface_count()!=1 or not n.is_visible_in_tree() or n.layers==0:return []
		var src:=n.mesh.surface_get_material(0) as StandardMaterial3D
		if src==null:return []
		if src.resource_name not in ["wood_l1","iron_l1"]:continue
		var name:String=str(n.name)
		if not ROLE_COUNTS.has(name) or names.has(name):return _r360_held_role("exact target named role",n,src)
		var expected:Array=ROLE_COUNTS[name]
		var role:String=expected[0];var count:int=expected[1];var size:int=expected[2]
		if src.resource_name!=role or n.get_active_material(0)!=src or src.uv1_triplanar or not src.uv1_scale.is_equal_approx(Vector3.ONE) or not src.uv1_offset.is_equal_approx(Vector3.ZERO) or src.cull_mode!=BaseMaterial3D.CULL_DISABLED or src.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED:return _r360_held_role("exact source material/UV/cull mode",n,src)
		if not _old_map(src.albedo_texture,role,"color",size) or not _old_map(src.normal_texture,role,"normal",size) or not _old_map(src.roughness_texture,role,"orm",size) or not src.normal_enabled or src.roughness_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_GREEN:return _r360_held_role("exact original low-resolution role map identity",n,src)
		if n.get_surface_override_material(0)!=null or density_probe._triangles(n.mesh,0)!=count:return _r360_held_role("exact target override/count",n,src)
		var repeat:float=density_probe._r93_uv_repeats(n,0)
		if not is_finite(repeat) or absf(repeat-float(expected[3]))>.05*float(expected[3]):return _r360_held_role("exact role physical UV density",n,src,repeat)
		var arrays:Array=n.mesh.surface_get_arrays(0)
		var p:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var uv:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV]
		var tangents:PackedFloat32Array=arrays[Mesh.ARRAY_TANGENT]
		var ids:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
		if p.is_empty() or uv.size()!=p.size() or tangents.size()!=p.size()*4 or ids.size()!=count*3:return _r360_held_role("exact role vertex UV tangent and index array closure",n,src,repeat)
		for i:int in range(0,ids.size(),3):
			if absf((uv[ids[i+1]]-uv[ids[i]]).cross(uv[ids[i+2]]-uv[ids[i]]))<1.e-10:return _r360_held_role("exact original nondegenerate UV triangle",n,src,repeat)
		names[name]=true
		rows.append({"mesh":n,"name":name,"role":role,"tris":count,"old":src,"prior":n.get_surface_override_material(0),"original_mesh":n.mesh,"pose":n.global_transform,"local_pose":n.transform,"layers":n.layers,"shadow":n.cast_shadow,"repeat":repeat})
	if rows.size()!=4 or names.size()!=4 or not ROLE_COUNTS.keys().all(func(key):return names.has(key)):
		r360_gate_observation["first_rejecting_gate"]="exact four target role closure";return []
	r360_gate_observation["actual_four_role_candidate_count"]=rows.size()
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

func _roof_hold(why:String)->bool:
	_restore_roof();roof_textures.clear();roof_failure=why
	return true

func _roof_candidate(v,k)->Dictionary:
	if not _roof_scope(v,k) or not _onscreen(v,k):return {}
	var n:=k.donor.find_child("body_lead",true,false) as MeshInstance3D
	if n==null or not n.is_visible_in_tree() or n.layers==0 or not n.mesh is ArrayMesh:return {}
	if v.camera.is_position_behind(n.global_position) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(n.global_position)):return {}
	var m:=n.mesh as ArrayMesh
	if m.resource_name!="tevy-castle-keep-lod1-standard_body_lead" or m.get_surface_count()!=1 or m.surface_get_array_len(0)!=94 or m.surface_get_array_index_len(0)!=282 or int(m.surface_get_format(0))!=ROOF_FORMAT:return {}
	var src:=m.surface_get_material(0) as StandardMaterial3D
	if src==null or src.resource_name!="lead_l1" or n.get_active_material(0)!=src or n.get_surface_override_material(0)!=null or src.uv1_triplanar or not src.uv1_scale.is_equal_approx(Vector3.ONE) or not src.uv1_offset.is_equal_approx(Vector3.ZERO) or src.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED:return {}
	if not src.normal_enabled or src.roughness_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_GREEN or src.metallic_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_BLUE:return {}
	if not _old_map(src.albedo_texture,"lead_l1","color",128) or not _old_map(src.normal_texture,"lead_l1","normal",128) or not _old_map(src.roughness_texture,"lead_l1","orm",128) or not _old_map(src.metallic_texture,"lead_l1","orm",128):return {}
	var box:AABB=m.get_aabb()
	if not box.position.is_equal_approx(Vector3(-1.,-.25907161831855774,-1.)) or not box.size.is_equal_approx(Vector3(2.,.5181432366371155,2.)):return {}
	var sc:Vector3=n.global_transform.basis.get_scale()
	if not sc.is_finite() or not is_equal_approx(sc.x,sc.y) or not is_equal_approx(sc.x,sc.z) or sc.x<=0.:return {}
	var repeat:float=density_probe._r93_uv_repeats(n,0)
	if not is_finite(repeat) or repeat<3.8 or repeat>4.6:return {}
	var a:Array=m.surface_get_arrays(0)
	var positions:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
	var colors:PackedColorArray=a[Mesh.ARRAY_COLOR]
	var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	if positions.size()!=94 or normals.size()!=94 or colors.size()!=94 or ids.size()!=282:return {}
	var total:=0.
	var slopes:=0.
	for i:int in range(0,ids.size(),3):
		var i0:int=ids[i];var i1:int=ids[i+1];var i2:int=ids[i+2]
		if mini(i0,mini(i1,i2))<0 or maxi(i0,maxi(i1,i2))>=positions.size():return {}
		var cross:Vector3=(positions[i1]-positions[i0]).cross(positions[i2]-positions[i0])
		var area:float=cross.length()*.5
		total+=area
		if area>.00000001:
			var pitch:float=rad_to_deg(acos(clampf(absf(cross.normalized().y),0.,1.)))
			if pitch>=20. and pitch<40.:slopes+=area
	if not is_finite(total) or total<=0. or slopes/total<.90:return {}
	return {"mesh":n,"original_mesh":m,"original_shadow_mesh":m.shadow_mesh,"prior":n.get_surface_override_material(0),"old":src,"pose":n.global_transform,"local_pose":n.transform,"layers":n.layers,"shadow":n.cast_shadow,"native_scale":sc.x,"old_repeat":repeat,"slope_fraction":slopes/total}

func _roof_load(role:String)->bool:
	var p:Dictionary=ROOF_PINS[role]
	var raw:=FileAccess.get_file_as_bytes(p.path)
	if raw.size()!=p.bytes or FileAccess.get_sha256(p.path)!=p.sha:return false
	var image:=Image.new()
	if image.load_jpg_from_buffer(raw)!=OK or image.get_size()!=Vector2i(2048,2048) or image.generate_mipmaps(role=="roof_normal")!=OK:return false
	var t:=ImageTexture.create_from_image(image)
	if t==null or t.get_size()!=Vector2(2048,2048):return false
	t.resource_name="R359 genuine original 2K "+role+" "+str(p.sha)
	roof_textures[role]=t
	return true

func _roof_current()->bool:
	if roof_row.is_empty():return false
	var n:MeshInstance3D=roof_row.mesh
	var mat:ShaderMaterial=roof_row.replacement
	if not is_instance_valid(n) or not n.is_visible_in_tree() or n.mesh!=roof_row.original_mesh or not n.global_transform.is_equal_approx(roof_row.pose) or not n.transform.is_equal_approx(roof_row.local_pose) or n.layers!=roof_row.layers or n.cast_shadow!=roof_row.shadow or n.get_active_material(0)!=mat or mat.shader!=Slate:return false
	var m:=n.mesh as ArrayMesh
	if m.shadow_mesh!=roof_row.original_shadow_mesh or int(m.surface_get_format(0))!=ROOF_FORMAT:return false
	for role:String in ROOF_PINS:
		var t:Texture2D=roof_textures.get(role)
		if t==null or t.get_size()!=Vector2(2048,2048) or not t.resource_name.contains(ROOF_PINS[role].sha) or mat.get_shader_parameter(role.replace("roof_","slate_"))!=t:return false
	return is_equal_approx(float(mat.get_shader_parameter("source_native_scale")),roof_row.native_scale) and is_equal_approx(float(mat.get_shader_parameter("repeats_per_native_metre")),ROOF_REPEAT) and mat.get_shader_parameter("retain_vertex_color")==roof_row.old.vertex_color_use_as_albedo

func _roof_tick(v,k,frame:int)->bool:
	if not roof_failure.is_empty() or not _roof_scope(v,k) or not _onscreen(v,k):return false
	if roof_model_id==0:roof_model_id=v.sim.get_instance_id()
	if roof_model_id!=v.sim.get_instance_id():return _roof_hold("native model identity changed")
	if not roof_row.is_empty():
		if not _roof_current():return _roof_hold("native roof binding changed; donor restored")
		return false
	if frame==roof_last_frame:return false
	roof_last_frame=frame
	if Slate.code.sha256_text()!=SLATE_SHADER_SHA:return _roof_hold("exact slate shader source held")
	var source:=_roof_candidate(v,k)
	if source.is_empty():return _roof_hold("exact current native body_lead original mesh/material/slope held")
	for role:String in ["roof_diff","roof_normal","roof_arm"]:
		if not roof_textures.has(role):
			if not _roof_load(role):return _roof_hold("exact original slate 2048 raw map held: "+role)
			return true
	var mat:=ShaderMaterial.new();mat.shader=Slate
	for role:String in ROOF_PINS:mat.set_shader_parameter(role.replace("roof_","slate_"),roof_textures[role])
	mat.set_shader_parameter("source_native_scale",source.native_scale)
	mat.set_shader_parameter("repeats_per_native_metre",ROOF_REPEAT)
	mat.set_shader_parameter("retain_vertex_color",source.old.vertex_color_use_as_albedo)
	source["replacement"]=mat
	source.mesh.set_surface_override_material(0,mat)
	roof_row=source
	if not _roof_current():return _roof_hold("exact native original roof material assignment held")
	return true

func _roof_receipt(v,k)->Dictionary:
	var ready:bool=_roof_scope(v,k) and _onscreen(v,k) and roof_model_id==v.sim.get_instance_id() and _roof_current()
	var pins_now:Dictionary={}
	if ready:
		var n:MeshInstance3D=roof_row.mesh
		ready=not v.camera.is_position_behind(n.global_position) and v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(n.global_position))
	if ready:
		for role:String in ROOF_PINS:pins_now[role]={"sha256":ROOF_PINS[role].sha,"width":roof_textures[role].get_width(),"height":roof_textures[role].get_height()}
	return {"schema":"vc-r359-native-six-current-original-2k-slate/1","actual_original_2k_trio":ready,"actual_role":"lead_l1" if ready else "","actual_triangles":94 if ready else 0,"actual_current_maps":pins_now,"original_donor_map_dimensions":[128,128,128] if ready else [],"same_native_mesh_pose_layers_shadow":ready,"native_scale":roof_row.native_scale if ready else null,"source_uv_repeats":roof_row.old_repeat if ready else null,"actual_slope_fraction":roof_row.slope_fraction if ready else null,"physical_projected_slates_repeats_per_metre":ROOF_REPEAT if ready else null,"source_license":"CC0 1.0","actual_raster":false,"phone_verified":false,"reason":("current original 2K slate trio bound" if ready else roof_failure)}

func tick(v,k,frame:int)->bool:
	if not _scope(v,k):restore();return false
	if not _onscreen(v,k):return false
	# First finish original timber/iron; exact roof proceeds independently
	# even if those roles held. One full-size upload per process frame.
	if (failed or not bound.is_empty()) and _roof_tick(v,k,frame):return true
	if failed:return false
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
	if rows.size()!=4:return _hold("exact current native timber/iron donor identity held: "+str(r360_gate_observation.get("error",r360_gate_observation.get("first_rejecting_gate","scope_or_role_held"))))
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
	return {"schema":"vc-r351-native-six-keep-materials/1","actual_current_four_slots":rows,"actual_current_native_map_pins":expected,"actual_current_wood_triangles":228 if ok else 0,"actual_current_iron_triangles":84 if ok else 0,"actual_all_wood_aux_original_2k":ok and pins.wood_normal.size==2048 and pins.wood_arm.size==2048,"actual_iron_source_four_original_2k":ok,"unchanged_lead_roof_94_triangles":true,"r359_current_slate_roof":_roof_receipt(v,k),"r360_current_original_partition_and_first_rejecting_gate":r360_gate_observation.duplicate(true) if _scope(v,k) and model_id==v.sim.get_instance_id() else {},"reason":reason,"actual_raster_verified":false,"phone_verified":false,"full_keep_2k_claim":false}
