extends RefCounted
## Optional real source modular court. No simulation, collider, route or save writes.
const SOURCE="res://art/strongholds/stone-keep-compound.glb"
const Budget=preload("res://frontier_realm_town_budget.gd")
const Stone=preload("res://frontier_realm_stone_forecourt.gd")
const Curtain=preload("res://frontier_realm_curtain_compound.gd")
const MATERIALS=["Stone","Stone_Trim","Roof_Slate","Door_Wood","Iron","Void","Banner_Red","Window_Dark","Castle_Stone","Castle_Dark","Iron_Dark","Window_Dark","Castle_Stone","Castle_Dark","Roof_Slate","Castle_Stone","Castle_Dark","Window_Dark","Castle_Stone","Castle_Dark","Roof_Slate","Castle_Stone","Castle_Dark"]
const TRIANGLES=[4264,1361,6,68,52,1248,1,24,36,246,192,72,80,224,40,12,108,72,80,224,40,12,108]
const CORE_DZ:=.03
const CORE_HEIGHT:=.90
const TOWER_DZ:=.05
static var result_mesh:ArrayMesh
static var result_mode:String=""
static var footprint_points:=PackedVector2Array()
static var failure:String=""

static func source_mesh()->Mesh:
	var pack:=load(SOURCE) as PackedScene
	if pack==null:return null
	var scene:=pack.instantiate()
	var output:Mesh
	if scene is MeshInstance3D:output=scene.mesh
	else:
		for child in scene.find_children("*","MeshInstance3D",true,false):
			output=(child as MeshInstance3D).mesh
			if output!=null:break
	scene.free();return output
static func fit_transform(surface:int)->Transform3D:
	if surface<=6:
		var pivot:=Vector3(-.015,0.,-.5555)
		var rotate:=Basis(Vector3.UP,PI)*Basis.from_scale(Vector3(1.,CORE_HEIGHT,1.))
		return Transform3D(rotate,pivot-rotate*pivot+Vector3(0.,0.,CORE_DZ))
	if surface<=10:
		var pivot:=Vector3(0.,0.,1.25);var scale_by:=Basis.from_scale(Vector3.ONE*.83)
		return Transform3D(scale_by,pivot-scale_by*pivot+Vector3(0.,0.,.20))
	if surface in [11,12,13,14,17,18,19,20]:return Transform3D(Basis.IDENTITY,Vector3(0.,0.,TOWER_DZ))
	return Transform3D.IDENTITY
static func build_cached(mode:String="off")->bool:
	if result_mesh!=null and result_mode==mode:return true
	failure=""
	var src:=source_mesh()
	if src==null or src.get_surface_count()!=MATERIALS.size():failure="Authentic compound source material/surface partition mismatch";return false
	var bounds:=src.get_aabb()
	if absf(bounds.position.x+1.858)>.025 or absf(bounds.position.z+1.44837)>.025 or absf(bounds.end.y-3.2612)>.025 or absf(bounds.end.z-1.7472)>.025:failure="Authentic compound source bounds mismatch";return false
	var result:=ArrayMesh.new()
	var fitted:Array=[]
	var unique:Dictionary={}
	for i in src.get_surface_count():
		var original:=src.surface_get_material(i) as StandardMaterial3D
		if original==null or original.resource_name!=MATERIALS[i]:failure="Authentic compound material role mismatch at "+str(i);return false
		var arrays:=src.surface_get_arrays(i)
		var points:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
		if src.surface_get_primitive_type(i)!=Mesh.PRIMITIVE_TRIANGLES or points.is_empty() or indices.size()!=TRIANGLES[i]*3:failure="Authentic compound topology mismatch at "+str(i);return false
		var normals:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
		var tangents:=PackedFloat32Array()
		if arrays[Mesh.ARRAY_TANGENT] is PackedFloat32Array:tangents=arrays[Mesh.ARRAY_TANGENT]
		if normals.size()!=points.size():failure="Authentic compound source normals missing";return false
		var tr:=fit_transform(i);var normal_basis:=tr.basis.inverse().transposed()
		for j in points.size():
			points[j]=tr*points[j]
			normals[j]=(normal_basis*normals[j]).normalized()
			if tangents.size()==points.size()*4:
				var t:=Vector3(tangents[4*j],tangents[4*j+1],tangents[4*j+2]);t=(tr.basis*t).normalized()
				tangents[4*j]=t.x;tangents[4*j+1]=t.y;tangents[4*j+2]=t.z
			var p:=Vector2(points[j].x,points[j].z);unique[Vector2i(roundi(p.x*10000.),roundi(p.y*10000.))]=p
		arrays[Mesh.ARRAY_VERTEX]=points;arrays[Mesh.ARRAY_NORMAL]=normals
		if not tangents.is_empty():arrays[Mesh.ARRAY_TANGENT]=tangents
		fitted.append(arrays)
	if mode=="off":
		for i in fitted.size():
			result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,fitted[i])
			result.surface_set_material(i,src.surface_get_material(i))
	else:
		result=Budget.build(src,fitted,mode)
		if result==null:failure="Authentic town render budgeting failed";return false
	# Preserve original partition (23) in LOD modes or exact 15 in batch; no extra castle
	# mesh or geometry. R126 duplicate Warden curtain is removed by the view.
	if result.get_surface_count()!=Budget.groups(mode,MATERIALS.size()).size():failure="Authentic compound output surface mismatch";return false
	footprint_points.clear()
	for point in unique.values():footprint_points.append(point)
	result_mesh=result;result_mode=mode;return true
static func all_footprints(map,cell_size:float,mode:String="off")->bool:
	if not Stone.ready() or not build_cached(mode):return false
	for home:Dictionary in map.seats:
		if not map.can_walk(home.entry):failure="Original public entry unavailable";return false
		var tr:=Curtain.seat_transform(map,home.keep,home.entry,cell_size)
		for point in footprint_points:
			if not Curtain.occupied(map,home.keep,tr*Vector3(point.x,0.,point.y),cell_size):failure="Authentic town footprint outside existing occupied cells";return false
	return true
