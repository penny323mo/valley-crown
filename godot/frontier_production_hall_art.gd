extends RefCounted
## Explicit production_halls only. Unscaled existing full licensed donor shape;
## the exact model uses the matching symmetric union of physical cells.
const RoleArt=preload("res://frontier_production_hall_role_art.gd")
const Settle=preload("res://frontier_settlement.gd")
const Precinct=preload("res://frontier_stronghold_precinct.gd")
const FACTOR:=1.65
static var materials:Dictionary={}
static var mip_textures:Dictionary={}
static func licensed_material(src:StandardMaterial3D)->StandardMaterial3D:
	if materials.has(src.get_instance_id()):return materials[src.get_instance_id()]
	var mat:=src.duplicate() as StandardMaterial3D
	var texture:=src.albedo_texture
	if texture!=null:
		var id:=texture.get_instance_id()
		if not mip_textures.has(id):
			var raw:=texture.get_image()
			if raw!=null:
				var image:=raw.duplicate() as Image
				if not image.is_compressed() or image.decompress()==OK:
					image.clear_mipmaps()
					if image.generate_mipmaps()==OK:mip_textures[id]=ImageTexture.create_from_image(image)
		if mip_textures.has(id):mat.albedo_texture=mip_textures[id]
	mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	materials[src.get_instance_id()]=mat
	return mat
static func attach(parent:Node3D,at:Vector3,kind:String,team:int=0)->Node3D:
	if kind not in ["barracks","stable"]:return null
	var packed:=Settle.new().packed(kind)
	if packed==null:return null
	var holder:=Node3D.new();holder.name="LicensedProductionHall";holder.position=at;holder.scale=Vector3.ONE*FACTOR;parent.add_child(holder)
	var body:=packed.instantiate() as Node3D;body.name="ActualFullDonor";holder.add_child(body)
	var config:Array=Settle.PIECES[kind]
	body.scale=Vector3.ONE*config[1];body.position.y=config[2];body.rotation.y=config[3]
	for m:MeshInstance3D in meshes(holder):
		for i in m.mesh.get_surface_count():
			var src=m.get_surface_override_material(i)
			if src==null:src=m.mesh.surface_get_material(i)
			if src is StandardMaterial3D:
				var material:=licensed_material(src)
				if kind=="barracks" and src.resource_name.to_lower().contains("tile_red"):
					material=RoleArt.slate(src)
					if material==null:holder.free();return null
				m.set_surface_override_material(i,material)
	if kind=="barracks":
		if not RoleArt.mount(holder,team):holder.free();return null
		holder.remove_meta("production_body_meshes")
	return holder
static func meshes(holder:Node3D)->Array:
	if holder==null:return []
	if holder.has_meta("production_body_meshes"):return holder.get_meta("production_body_meshes")
	var out:Array=[]
	for m:MeshInstance3D in holder.find_children("*","MeshInstance3D",true,false):
		if m.mesh!=null:out.append(m)
	holder.set_meta("production_body_meshes",out)
	return out
static func mesh_faces(m:MeshInstance3D)->PackedVector3Array:
	if m.has_meta("production_triangle_faces"):return m.get_meta("production_triangle_faces")
	var result:=m.mesh.get_faces()
	m.set_meta("production_triangle_faces",result)
	return result
static func segment_hit(holder:Node3D,from:Vector3,to:Vector3)->bool:
	if holder==null or not holder.visible:return false
	for m:MeshInstance3D in meshes(holder):
		if not m.visible:continue
		var a:=m.to_local(from);var b:=m.to_local(to)
		if m.mesh.get_aabb().intersects_segment(a,b)==null:continue
		var faces:=mesh_faces(m)
		for j in range(0,faces.size(),3):
			if Geometry3D.segment_intersects_triangle(a,b,faces[j],faces[j+1],faces[j+2])!=null:return true
	return false
static func hit(holder:Node3D,ground:Vector3,ray:Vector3)->bool:
	return segment_hit(holder,ground-ray*8.,ground)
static func occludes(holder:Node3D,head:Vector3,ray:Vector3)->bool:
	return segment_hit(holder,head,head-ray*8.)
static func foundation(parent:Node3D,map,cells:Array)->MeshInstance3D:
	# The whole real symmetric union is visibly reserved. No added obstacle or
	# apron outside the actual paid footprint; ordinary terrain remains legal.
	var floor:=Precinct.cell_mesh(parent,map,cells,.85,.034,true,Color("#b4a88c"))
	floor.name="ActualProductionHallOccupiedGround"
	return floor
