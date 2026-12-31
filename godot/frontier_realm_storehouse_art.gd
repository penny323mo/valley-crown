extends RefCounted
## Real licensed Vinish.dev Granary CC BY4.0 donor. No collider, sight or economics.
const FILE="res://art/settlement/storehouse.glb"
const SCALE:=0.55
static var body:Mesh
static var local_origin:=Vector3.ZERO
static var triangles:=PackedVector3Array()
static var finishes:Dictionary={}
static func prepare()->bool:
	if body!=null:return true
	var packed:=load(FILE) as PackedScene
	if packed==null:return false
	var original=packed.instantiate()
	var source:Mesh=original.mesh if original is MeshInstance3D else null
	if source==null:
		for item in original.find_children("*","MeshInstance3D",true,false):
			if item.mesh!=null:source=item.mesh;break
	if source==null or source.get_surface_count()!=6:original.free();return false
	var dims:AABB=source.get_aabb()
	if dims.size.x*SCALE>2.90 or dims.size.z*SCALE>2.90 or dims.size.y<=0.:original.free();return false
	for i:int in source.get_surface_count():
		if not source.surface_get_material(i) is StandardMaterial3D:original.free();return false
	triangles=source.get_faces()
	if triangles.is_empty():original.free();return false
	local_origin=Vector3(-dims.get_center().x,-dims.position.y,-dims.get_center().z)*SCALE
	body=source;original.free()
	return true
static func attach(parent:Node3D,at:Vector3,team:int)->Node3D:
	if parent==null or team not in [0,1] or not prepare():return null
	var holder:=Node3D.new();holder.name="LicensedPaidStorehouse";holder.position=at;parent.add_child(holder)
	var real:=MeshInstance3D.new();real.name="GranaryBody";real.mesh=body;real.scale=Vector3.ONE*SCALE;real.position=local_origin
	for i:int in body.get_surface_count():
		var key:="%d:%d"%[team,i]
		if not finishes.has(key):
			var m:=body.surface_get_material(i).duplicate() as StandardMaterial3D
			m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			if m.resource_name=="Tile_Red":m.albedo_color*=Color(.82,.88,.96) if team==0 else Color(1.,.92,.83)
			finishes[key]=m
		real.set_surface_override_material(i,finishes[key])
	holder.add_child(real)
	return holder
static func segment_hit(holder:Node3D,a:Vector3,b:Vector3)->bool:
	if holder==null or not holder.visible:return false
	var m:=holder.get_node_or_null("GranaryBody") as MeshInstance3D
	if m==null or not m.visible:return false
	var lo:=m.to_local(a);var hi:=m.to_local(b)
	if m.mesh.get_aabb().intersects_segment(lo,hi)==null:return false
	for i:int in range(0,triangles.size(),3):
		if Geometry3D.segment_intersects_triangle(lo,hi,triangles[i],triangles[i+1],triangles[i+2])!=null:return true
	return false
static func hit(holder:Node3D,ground:Vector3,ray:Vector3)->bool:return segment_hit(holder,ground-ray*10.,ground)
static func occludes(holder:Node3D,head:Vector3,ray:Vector3)->bool:return segment_hit(holder,head,head-ray*10.)
