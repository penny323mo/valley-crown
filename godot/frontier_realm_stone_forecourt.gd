extends RefCounted
## R102 presentation-only candidate: closed until genuine renderer qualification.
const ENABLED:=true
const FOLDER:="res://art/strongholds/forecourt/"
const WALL_DIFF:=FOLDER+"wall_diff_512.res"
const WALL_NORMAL:=FOLDER+"wall_nor_gl_512.res"
const WALL_ARM:=FOLDER+"wall_arm_512.res"
const COURT_DIFF:=FOLDER+"court_diff_512.res"
const COURT_NORMAL:=FOLDER+"court_nor_gl_512.res"
const COURT_ARM:=FOLDER+"court_arm_512.res"
const ALL=[WALL_DIFF,WALL_NORMAL,WALL_ARM,COURT_DIFF,COURT_NORMAL,COURT_ARM]
const PLAZA=preload("res://frontier_stone_forecourt.gdshader")
static func ready()->bool:
	if not ENABLED:return true
	for path in ALL:
		if not ResourceLoader.exists(path):return false
		var tex:=load(path) as Texture2D
		if tex==null or tex.get_width()!=512 or tex.get_height()!=512:return false
	return true

static func stone_wall(material:StandardMaterial3D)->bool:
	if not ready():return false
	material.albedo_texture=load(WALL_DIFF) as Texture2D
	material.normal_enabled=true
	material.normal_texture=load(WALL_NORMAL) as Texture2D
	material.normal_scale=.30
	var arm:=load(WALL_ARM) as Texture2D
	material.roughness_texture=arm
	material.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	material.roughness=1.0
	material.ao_enabled=true
	material.ao_texture=arm
	material.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	material.ao_light_affect=.15
	material.albedo_color=Color(1.07,1.04,.95)
	material.uv1_triplanar=true
	material.uv1_world_triplanar=true
	material.uv1_scale=Vector3.ONE*.50 # original physical material tile exactly 2m
	return true

# Coherent world-coordinate sampling of the same authored medieval stone
# photo. This is a material opt-in, never a new texture, mesh, or map cell.
static func facade_detail(m:StandardMaterial3D)->bool:
	if m==null or m.albedo_texture==null or m.normal_texture==null or m.ao_texture==null or m.roughness_texture==null:return false
	if m.albedo_texture.resource_path!=WALL_DIFF or m.normal_texture.resource_path!=WALL_NORMAL or m.ao_texture.resource_path!=WALL_ARM or m.roughness_texture.resource_path!=WALL_ARM:return false
	if not m.uv1_triplanar or not m.uv1_world_triplanar or not m.normal_enabled or not m.ao_enabled:return false
	# Fixed physical tile 1/.44=2.27m, common across the core, attached
	# castle walls and hall. Preserve actual authored photo and ARM colors.
	m.uv1_scale=Vector3.ONE*.44
	m.uv1_triplanar_sharpness=6.
	m.normal_scale=.56
	m.ao_light_affect=.50
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return true

static func court_material(home_world:Vector2,entry_world:Vector2,cell_size:float,hex:bool,team:int)->ShaderMaterial:
	if not ready() or entry_world.length_squared()<.000001:return null
	var m:=ShaderMaterial.new();m.shader=PLAZA
	m.set_shader_parameter("pavers",load(COURT_DIFF))
	m.set_shader_parameter("pavers_normal",load(COURT_NORMAL))
	m.set_shader_parameter("pavers_arm",load(COURT_ARM))
	# Existing immutable licensed earth; no invented texture.
	m.set_shader_parameter("earth",load("res://art/fort/textures/modular_fort_01_plaster_diff_1k.jpg"))
	m.set_shader_parameter("home_world",home_world)
	m.set_shader_parameter("entry_dir",entry_world.normalized())
	m.set_shader_parameter("cell_size",cell_size)
	m.set_shader_parameter("axial_hex",hex)
	m.set_shader_parameter("ash_team",team==1)
	return m
