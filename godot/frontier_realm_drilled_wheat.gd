extends RefCounted
## Actual Tevy CC0 intact wheat billboard cards from source LOD2, moved in
## 7 paired rows following real Poly Haven scanned furrows. Pure art only.
const WHEAT="res://art/settlement/realm-drilled-wheat.glb"
const EARTH="res://art/settlement/realm-furrows-diffuse.jpg"
const NORMAL="res://art/settlement/realm-furrows-normal.jpg"
static var source:PackedScene
static var crop_material:StandardMaterial3D
static var soil_material:StandardMaterial3D
static var soil_mesh:PlaneMesh
static func ready()->bool:
	if source==null:source=load(WHEAT) as PackedScene
	return source!=null and ResourceLoader.exists(EARTH) and ResourceLoader.exists(NORMAL)
static func attach(holder:Node3D)->bool:
	if not ready():return false
	var plant:=source.instantiate() as Node3D
	var mesh:MeshInstance3D=plant as MeshInstance3D
	if mesh==null:
		for node:MeshInstance3D in plant.find_children("*","MeshInstance3D",true,false):
			if node.mesh!=null:mesh=node;break
	if mesh==null or mesh.mesh==null:plant.free();return false
	if crop_material==null:
		crop_material=mesh.mesh.surface_get_material(0).duplicate() as StandardMaterial3D
		crop_material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		# Source measured mip alpha coverage stable through levels 0–4.
		# Preserve the original alpha MASK threshold and actual colour.
		crop_material.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		crop_material.alpha_scissor_threshold=.5
		crop_material.albedo_color=Color(.86,.92,.78)
		crop_material.roughness=.91;crop_material.metallic_specular=.04
		crop_material.normal_scale=.34
	if soil_material==null:
		soil_material=StandardMaterial3D.new()
		soil_material.albedo_texture=load(EARTH) as Texture2D
		soil_material.normal_texture=load(NORMAL) as Texture2D
		if soil_material.albedo_texture==null or soil_material.normal_texture==null:plant.free();soil_material=null;return false
		soil_material.normal_enabled=true;soil_material.normal_scale=.28
		soil_material.albedo_color=Color(1.06,1.01,.92)
		soil_material.uv1_scale=Vector3(1.,1.,1.)
		soil_material.roughness=.96;soil_material.metallic_specular=.035
		soil_material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if soil_mesh==null:soil_mesh=PlaneMesh.new();soil_mesh.size=Vector2(3.90,2.90)
	var ground:=MeshInstance3D.new();ground.name="ScannedCultivatedFurrows";ground.mesh=soil_mesh;ground.position.y=.045;ground.material_override=soil_material;holder.add_child(ground)
	plant.name="ActualDrilledWheatRows";holder.add_child(plant)
	mesh.name="LicensedWheatCanopy";mesh.set_surface_override_material(0,crop_material)
	# Fine alpha blades should not cast a whole field of unstable tiny
	# shadows; photographed soil already contains the real furrow relief.
	mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return true
