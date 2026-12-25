extends RefCounted
## Independent new civic Warden: art_scale exact proposed authored module
## dimensions, no old scene or route modifications. Geometry candidate only.
const Court=preload("res://frontier_realm_town_court.gd")
const Budget=preload("res://frontier_realm_town_budget.gd")
const Mass=preload("res://frontier_v9_pocket_civic_mass.gd")
const Finish=preload("res://frontier_v9_pocket_architecture.gd")
const Curtain=preload("res://frontier_realm_curtain_compound.gd")
const Civic=preload("res://frontier_v14_civic_scale_match.gd")
const FORT="res://art/fort/fort.gltf"
const NODE="CivicTallWarden"
const WIDTH:=6.
const DEPTH:=4.8
const CHAMFER:=.75
static var mesh:ArrayMesh
static var reason:=""
static var records:Array=[]
static var metrics:Dictionary={}
static func supported(v:Vector3)->bool:
	var x:=absf(v.x);var z:=absf(v.z)
	return x<=WIDTH*.5+.00001 and z<=DEPTH*.5+.00001 and x+z<=WIDTH*.5+DEPTH*.5-CHAMFER+.00001 and v.y>=-.0001
static func fit_group(src:Mesh,indices:Array,yaw:float,size:Vector3,anchor:Vector3,label:String,source_lods:Array=[])->Array:
	var rotate:=Basis(Vector3.UP,yaw)
	var bbox:=AABB();var first:=true
	for i:int in indices:
		var a:=src.surface_get_arrays(i)
		for p:Vector3 in a[Mesh.ARRAY_VERTEX]:
			var q:=rotate*p
			if first:bbox=AABB(q,Vector3.ZERO);first=false
			else:bbox=bbox.expand(q)
	if first or minf(bbox.size.x,minf(bbox.size.y,bbox.size.z))<.0001:return []
	var b:=Basis.from_scale(size/bbox.size)*rotate
	var center:=Vector3(bbox.get_center().x,bbox.position.y,bbox.get_center().z)*(size/bbox.size)
	var t:=Transform3D(b,anchor-center)
	var out:Array=[]
	for i:int in indices:
		var a:=src.surface_get_arrays(i).duplicate(true)
		var material:=src.surface_get_material(i)
		if material==null or not Mass.transform_segment(a,0,a[Mesh.ARRAY_VERTEX].size(),t):return []
		var role:String=material.resource_name if not source_lods.is_empty() else Curtain.material_role(material)
		if role.is_empty():return []
		for p:Vector3 in a[Mesh.ARRAY_VERTEX]:
			if not supported(p):reason="outside "+label+" "+str(p);return []
		out.append({"part":label,"role":role,"arrays":a,"source":material,"lod":source_lods[i] if not source_lods.is_empty() else {}})
	return out
static func part_mesh(tree:Node,name:String,expected:int)->Mesh:
	var part:=tree.find_child(name,true,false) as MeshInstance3D
	if part==null or part.mesh==null:return null
	var m:Mesh=part.mesh
	var tris:=0
	for i:int in m.get_surface_count():tris+=int(m.surface_get_arrays(i)[Mesh.ARRAY_INDEX].size()/3)
	return m if tris==expected else null
static func add_group(out:Array,part:Mesh,expected:int,yaw:float,size:Vector3,at:Vector3,label:String)->bool:
	if part==null:return false
	var ids:=range(part.get_surface_count())
	var rows:=fit_group(part,ids,yaw,size,at,label)
	if rows.size()!=ids.size():return false
	out.append_array(rows)
	return true
static func prepare()->bool:
	if mesh!=null:return true
	reason="";records.clear()
	var src:=Court.source_mesh()
	if src==null or src.get_surface_count()!=23:reason="exact compound source absent";return false
	for i:int in src.get_surface_count():
		if src.surface_get_material(i).resource_name!=Court.MATERIALS[i] or src.surface_get_arrays(i)[Mesh.ARRAY_INDEX].size()!=Court.TRIANGLES[i]*3:
			reason="compound source identity";return false
	var lods:=Budget.exact_lods(src)
	if lods.size()!=23:reason="exact source LOD missing";return false
	for spec:Array in [
		[[0,1,2,3,4,5,6],PI,Vector3(3.25,4.10,2.75),Vector3(.12,0.,-.72),"civic-great-hall"],
		[[11,12,13,14],0.,Vector3(1.56,2.85,1.40),Vector3(-2.03,0.,-.86),"west-tower"],
		[[17,18,19,20],0.,Vector3(1.56,2.85,1.40),Vector3(2.03,0.,-.86),"east-tower"]]:
		var rows:=fit_group(src,spec[0],spec[1],spec[2],spec[3],spec[4],lods)
		if rows.size()!=spec[0].size():reason="authored compound fit "+str(spec[4])+" "+reason;return false
		records.append_array(rows)
	var pack:=load(FORT) as PackedScene
	if pack==null:reason="exact CC0 fort source absent";return false
	var tree:=pack.instantiate()
	var gate:=part_mesh(tree,"wall_thin_gate_01",1368)
	var bastion_pack:=load("res://art/fort/fort_curtain_bastion.gltf") as PackedScene
	if bastion_pack==null:tree.free();reason="exact existing CC0 bastion source absent";return false
	var bastion:=bastion_pack.instantiate()
	var wall:=part_mesh(bastion,"modular_fort_01_wall_thin_straight_03",406)
	var end:=part_mesh(bastion,"modular_fort_01_wall_thick_end_01",442)
	if not add_group(records,gate,1368,PI/2.,Vector3(2.85,2.25,.78),Vector3(0.,0.,1.82),"front-real-gate"):
		tree.free();bastion.free();reason="actual CC0 gate fit "+reason;return false
	for side:int in [-1,1]:
		if not add_group(records,wall,406,0. if side<0 else PI,Vector3(.55,1.72,2.20),Vector3(side*2.12,0.,.70),"curtain-"+str(side)):
			tree.free();bastion.free();reason="actual CC0 side curtain "+reason;return false
		if not add_group(records,end,442,side*PI/2.,Vector3(.85,1.66,.64),Vector3(side*1.80,0.,1.70),"gate-return-"+str(side)):
			tree.free();bastion.free();reason="actual CC0 return "+reason;return false
	tree.free();bastion.free()
	var grouped:Dictionary={}
	var arrays:Array=[];var exact_lods:Array=[]
	for i:int in records.size():
		var row:Dictionary=records[i]
		if not grouped.has(row.role):grouped[row.role]=[]
		grouped[row.role].append(i);arrays.append(row.arrays);exact_lods.append(row.lod)
	var result:=ArrayMesh.new();var shadow:=ArrayMesh.new();var lod_levels:=0
	for role:String in grouped:
		var ids:Array=grouped[role]
		var a:=Budget.merged_arrays(arrays,ids)
		var ls:=Budget.combined_lod(arrays,exact_lods,ids)
		if a.is_empty():reason="actual incompatible attribute merge "+role;return false
		var mat:=Finish.role_finish(records[ids[0]].source,role)
		if mat==null:reason="material "+role;return false
		Budget.append_one(result,shadow,a,mat,ls);lod_levels+=ls.size()
	result.shadow_mesh=shadow
	var tris:=0
	for i:int in result.get_surface_count():tris+=int(result.surface_get_arrays(i)[Mesh.ARRAY_INDEX].size()/3)
	if tris!=10896 or result.get_surface_count()>15 or result.get_aabb().end.y<4.09:reason="real authored render budget/mass "+str(tris)+" "+str(result.get_surface_count())+" "+str(result.get_aabb());return false
	mesh=result
	metrics={"triangles":tris,"draw_surfaces":mesh.get_surface_count(),"shadow_surfaces":shadow.get_surface_count(),"lod_thresholds":lod_levels,"bounds":str(mesh.get_aabb())}
	return true
static func mount(g,seat:int,holder:Node3D)->MeshInstance3D:
	if g==null or g.get_script()!=Civic or not g.openlands_enabled() or seat<0 or seat>=g.players.size() or g.players[seat].team!=0 or holder==null or holder.has_node(NODE) or not prepare():return null
	var p:Dictionary=g.players[seat]
	var node:=MeshInstance3D.new();node.name=NODE;node.mesh=mesh;holder.add_child(node)
	node.global_transform=Curtain.seat_transform(g.map,p.keep,p.entry,.85)
	return node
