extends RefCounted
## Realm-only body readability candidate. Changes visual scale of worker/
## infantry only; the other silhouettes retain exact world proportions.
## Real donor textures, meshes, poses, movement, hits and ring geometry.
const FACTORS:={"worker":1.30,"spear":1.12,"bow":1.0,"horse":1.0,"armour":1.0,"siege_crew":1.0}
const RIM:=.28
static var finishes:Dictionary={}
static func factor(role:String)->float:return FACTORS.get(role,1.0)
static func valid(actor:Node3D)->bool:
	return actor.has_meta("rig_mesh") or actor.has_meta("mount_body") or actor.name=="LicensedCastleSiegeGameArt"
static func apply(actor:Node3D,role:String):
	if not valid(actor) or actor.has_meta("realm_readability_scaled"):return
	var amount:=factor(role)
	actor.scale*=amount
	# Preserve selection/allegiance ring physical coverage and y position.
	for child:Node in actor.get_children():
		if child is MeshInstance3D and child.mesh is TorusMesh:
			child.scale/=amount
			child.position/=amount
	actor.set_meta("realm_readability_scaled",amount)
	contrast(actor)
static func material_finish(original:Material)->Material:
	if not original is StandardMaterial3D:return original
	if original.shading_mode==BaseMaterial3D.SHADING_MODE_UNSHADED or original.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED:return original
	if finishes.has(original):return finishes[original]
	var copy:=original.duplicate() as StandardMaterial3D
	# Modest real surface rim lighting, not emission, color replacement,
	# outline sprite, or extra geometry. Preserve all actual texture slots.
	copy.rim_enabled=true
	copy.rim=maxf(copy.rim if original.rim_enabled else 0.0,RIM)
	copy.rim_tint=0.18
	finishes[original]=copy
	return copy
static func contrast(actor:Node3D):
	if actor.has_meta("realm_readability_contrast"):return
	for mesh:MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
		if mesh.mesh==null or mesh.mesh is TorusMesh:continue
		if mesh.material_override!=null:
			mesh.material_override=material_finish(mesh.material_override)
			continue
		for surface:int in mesh.mesh.get_surface_count():
			var original:Material=mesh.get_active_material(surface)
			if original!=null:mesh.set_surface_override_material(surface,material_finish(original))
	actor.set_meta("realm_readability_contrast",true)
