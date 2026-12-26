extends RefCounted
## Presentation-only authentic Poly Haven CC0 modular fort parts.
## No model writes, scene colliders, pathfinding, stock/road edits or fog inputs.
## One cached two-surface material-batched mesh, mounted only after EVERY
## player keep passes the same actual occupied-cell footprint proof.
const DONOR="res://art/fort/fort_curtain_bastion.gltf"
const StoneForecourt=preload("res://frontier_realm_stone_forecourt.gd")
const SIDE="modular_fort_01_wall_thin_straight_04"
const BACK="modular_fort_01_wall_thin_straight_03"
const BASTION="modular_fort_01_wall_thick_end_01"
const NODE_NAME="LicensedCurtainCompound"
# Source-only R126: actual doubled-thickness curtains with two real CC0
# rear-facing thick-end bastions at the shoulder joins. Leave local +Z
# central entry open and keep every occupied vertex inside original cells.
# Candidate I retained only after actual raw-source triangle samples and
# conservative actor-head rays passed every 2/4/6 relative seat heading.
const PARTS=[
	[SIDE,Vector3(.72,1.14,2.52),Vector3(-1.86,.035,-.20),0.0],
	[SIDE,Vector3(.72,1.14,2.52),Vector3(1.86,.035,-.20),PI],
	[BACK,Vector3(.58,.96,3.55),Vector3(0.,.035,-1.52),PI*.5],
	[BASTION,Vector3(1.0,1.27,.92),Vector3(-1.70,.035,.70),PI],
	[BASTION,Vector3(1.0,1.27,.92),Vector3(1.70,.035,.70),0.0]
]
static var merged:ArrayMesh
static var ash_finish:Array[StandardMaterial3D]=[]
static var failure:String=""

static func triangle_count(mesh:Mesh)->int:
	var total:=0
	for i in mesh.get_surface_count():
		var a:Array=mesh.surface_get_arrays(i)
		total+=int(a[Mesh.ARRAY_INDEX].size()/3) if a[Mesh.ARRAY_INDEX]!=null and not a[Mesh.ARRAY_INDEX].is_empty() else int(a[Mesh.ARRAY_VERTEX].size()/3)
	return total

static func material_role(m:Material)->String:
	if not m is StandardMaterial3D:return ""
	var tag:String=m.resource_name.to_lower()
	if tag.contains("trim"):return "trim"
	if tag.contains("wall"):return "wall"
	return ""

static func finish(original:StandardMaterial3D,role:String)->StandardMaterial3D:
	if original==null or original.albedo_texture==null or original.normal_texture==null:return null
	var m:=original.duplicate() as StandardMaterial3D
	# Exact same CC0 photograph-derived 512px masonry, OpenGL normal and
	# ARM textures already applied to the visible original keep. The R124
	# donor material disintegrated into high-contrast speckles at game scale.
	# Reuse the coherent core stone, with broader 2.33m physical tile,
	# subdued normals and distinct stone cap role to preserve the crenels.
	if not StoneForecourt.stone_wall(m):return null
	m.normal_scale=.15 if role=="wall" else .09
	m.roughness=1.
	m.metallic_specular=.045
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	m.uv1_triplanar=true;m.uv1_world_triplanar=true
	m.uv1_scale=Vector3.ONE*.43;m.uv1_triplanar_sharpness=5.
	m.albedo_color=Color(1.01,.995,.94) if role=="wall" else Color(1.15,1.11,1.03)
	return m

static func fit(mesh:Mesh,size:Vector3,centre:Vector3,yaw:float)->Transform3D:
	var bounds:=mesh.get_aabb()
	var base:=Vector3(bounds.get_center().x,bounds.position.y,bounds.get_center().z)
	var scale_by:=size/bounds.size
	var basis:=Basis(Vector3.UP,yaw)*Basis.from_scale(scale_by)
	return Transform3D(basis,centre-basis*base)

static func build_cached()->bool:
	if merged!=null:return true
	failure=""
	var packed:=load(DONOR) as PackedScene
	if packed==null:failure="Licensed fort donor missing";return false
	var source:=packed.instantiate()
	var meshes:Dictionary={}
	for name:String in [SIDE,BACK,BASTION]:
		var part:=source.find_child(name,true,false) as MeshInstance3D
		if part==null or part.mesh==null:
			source.free();failure="Licensed module missing: "+name;return false
		meshes[name]=part.mesh
	source.free()
	var builders:Dictionary={}
	var expected_material:Dictionary={}
	for role:String in ["wall","trim"]:
		var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
		builders[role]=st
	for row:Array in PARTS:
		var mesh:Mesh=meshes[row[0]]
		var bounds:=mesh.get_aabb()
		if bounds.size.x<=.001 or bounds.size.y<=.001 or bounds.size.z<=.001:
			failure="Invalid licensed module bounds";return false
		var tr:=fit(mesh,row[1],row[2],row[3])
		var seen:Dictionary={}
		for i in mesh.get_surface_count():
			var raw:=mesh.surface_get_material(i) as StandardMaterial3D
			var role:=material_role(raw)
			if role.is_empty() or seen.has(role):
				failure="Unexpected licensed material partition";return false
			seen[role]=true
			var tool:SurfaceTool=builders[role]
			var pair:=[raw.albedo_texture.resource_path if raw.albedo_texture!=null else "",raw.normal_texture.resource_path if raw.normal_texture!=null else ""]
			if not expected_material.has(role):
				var finished:=finish(raw,role)
				if finished==null:
					failure="Licensed PBR wall or trim texture missing";return false
				tool.set_material(finished)
				expected_material[role]=pair
			elif pair!=expected_material[role]:
				failure="Licensed module materials no longer share exact textures";return false
			tool.append_from(mesh,i,tr)
		if seen.size()!=2:
			failure="Licensed module missing wall/trim";return false
	var result:=ArrayMesh.new()
	for role:String in ["wall","trim"]:
		var tool:SurfaceTool=builders[role]
		tool.index()
		tool.commit(result)
	if result.get_surface_count()!=2 or triangle_count(result)!=2534:
		failure="Unexpected merged donor triangle/material count";return false
	# SurfaceTool append/commit must not lose the real donor texture binding.
	for i in result.get_surface_count():
		var m:=result.surface_get_material(i) as StandardMaterial3D
		if m==null or m.albedo_texture==null or m.normal_texture==null:
			failure="Missing merged donor material or texture";return false
	ash_finish.clear()
	for i in result.get_surface_count():
		var ash:=result.surface_get_material(i).duplicate() as StandardMaterial3D
		# Existing Ash desert core is warm sandstone. Keep its readable
		# faction finish without new textures or changing shared geometry.
		ash.albedo_color*=Color(1.09,.94,.79)
		ash_finish.append(ash)
	merged=result
	return true

static func cell_at(map,p:Vector3,unit:float)->Vector2i:
	# Exact same nearest-cell calculation as TeamView.cell_at, without read
	# dependency on the view. This is static geography only.
	var y:float=p.z/unit/(sqrt(3.0)*0.5) if map.hex else p.z/unit
	var x:float=p.x/unit-.5*y if map.hex else p.x/unit
	var center:=Vector2i(roundi(x),roundi(y))
	var best:=center
	var distance:=INF
	for q:Vector2i in map.area(center,1):
		var at:Vector2=map.world_position(q,unit)
		var d:=Vector3(at.x,0.,at.y).distance_squared_to(p)
		if d<distance:distance=d;best=q
	return best

static func seat_transform(map,keep:Vector2i,entry:Vector2i,unit:float)->Transform3D:
	var at:Vector2=map.world_position(keep,unit)
	var toward:Vector2=map.world_position(entry-keep,unit)
	return Transform3D(Basis(Vector3.UP,atan2(toward.x,toward.y)),Vector3(at.x,0.,at.y))

static func occupied(map,keep:Vector2i,point:Vector3,unit:float)->bool:
	return map.distance(cell_at(map,Vector3(point.x,0.,point.z),unit)-keep)<=map.keep_radius

static func all_footprints(map,unit:float)->bool:
	if not build_cached():return false
	for home:Dictionary in map.seats:
		var keep:Vector2i=home.keep
		var entry:Vector2i=home.entry
		if not map.can_walk(entry):failure="Existing keep entry closed";return false
		var tr:=seat_transform(map,keep,entry,unit)
		for i in merged.get_surface_count():
			var a:Array=merged.surface_get_arrays(i)
			for local:Vector3 in a[Mesh.ARRAY_VERTEX]:
				if not occupied(map,keep,tr*local,unit):
					failure="Actual imported curtain vertex outside existing keep cells";return false
	return true

static func mount(holder:Node3D,team:int=0)->MeshInstance3D:
	if merged==null:return null
	var node:=MeshInstance3D.new()
	node.name=NODE_NAME;node.mesh=merged
	if team==1:
		for i in ash_finish.size():node.set_surface_override_material(i,ash_finish[i])
	# Shadows must never spill across hidden cells or into an unobserved keep.
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(node)
	return node
