extends RefCounted
## Real Poly Haven boulder_01 CC0, decimated three-piece cluster. Realm home-stock presentation only.
const ROCK="res://art/landscape/photo-ore-cluster.glb"
static var mesh:Mesh
static var finish:StandardMaterial3D
static func _load()->bool:
	if mesh!=null:return true
	var packed=load(ROCK) as PackedScene
	if packed==null:return false
	var source=packed.instantiate()
	for n in source.find_children("*","MeshInstance3D",true,false):
		if n.mesh!=null:mesh=n.mesh;break
	source.free()
	if mesh==null or mesh.get_surface_count()!=1:return false
	var m=mesh.surface_get_material(0) as StandardMaterial3D
	if m==null or m.albedo_texture==null:return false
	finish=m.duplicate() as StandardMaterial3D
	finish.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	finish.roughness=.92
	finish.metallic_specular=.10
	finish.albedo_color=Color(.80,1.03,1.34)
	return true
static func make(variant:int,at:Vector3)->MeshInstance3D:
	if not _load():return null
	var b:=mesh.get_aabb()
	var scale_by:=Vector3(1.48,.78,1.39)/b.size
	var basis:=Basis(Vector3.UP,.17+variant*.37)*Basis.from_scale(scale_by)
	var center:=Vector3(b.get_center().x,b.position.y,b.get_center().z)
	var n:=MeshInstance3D.new()
	n.name="PhotogrammetryIronOutcrop";n.mesh=mesh;n.material_override=finish;n.set_meta("realm_photo_ore",true)
	n.transform=Transform3D(basis,at-basis*center)
	return n
