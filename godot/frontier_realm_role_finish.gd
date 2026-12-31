extends RefCounted
# Existing ordinary original geometry remains intact. Source-only candidate; do not enable before actual renderer review.
const ENABLED:=true
const FINISH=preload("res://frontier_realm_role_finish.gdshader")
const F="res://art/strongholds/forecourt/"
const S="res://art/settlement/"
const K="res://art/strongholds/"
static var materials:Dictionary={}
static func apply(holder:Node3D,kind:String)->bool:
	if not ENABLED or kind not in ["barracks","stable"]:return false
	var mesh:=holder.find_child("OriginalTrainingHall" if kind=="barracks" else "DoubleBayStable",true,false) as MeshInstance3D
	if mesh==null or mesh.mesh==null or mesh.mesh.get_surface_count()!=1:return false
	if not materials.has(kind):
		var material:=ShaderMaterial.new();material.shader=FINISH
		# Reuse the already-qualified R106 wall texture references. No get_image(),
		# mip regeneration, atlas allocation or duplicate texture resources.
		var paths={"stone_base":F+"wall_diff_512.res","stone_normal":F+"wall_nor_gl_512.res","stone_arm":F+"wall_arm_512.res","wood_base":S+"stable_boards.jpg","wood_normal":S+"stable_boards_normal.jpg","roof_base":K+"castle-keep-lod_slate.jpg" if kind=="barracks" else S+"stable_tiles.jpg","roof_normal":K+"castle-keep-lod_slate_normal.jpg" if kind=="barracks" else S+"stable_tiles_normal.jpg"}
		for name:String in paths:
			var tex:=load(paths[name]) as Texture2D
			if tex==null:return false
			material.set_shader_parameter(name,tex)
		materials[kind]=material
	mesh.set_surface_override_material(0,materials[kind])
	return true
