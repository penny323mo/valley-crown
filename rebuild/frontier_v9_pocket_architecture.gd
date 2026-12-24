extends RefCounted
## Authentic whole gatehouse module + coherent masonry hierarchy on Warden
## castle. Existing exact physical AABB, footprint, visibility and routes.
const Court=preload("res://frontier_realm_town_court.gd")
const Budget=preload("res://frontier_realm_town_budget.gd")
const Curtain=preload("res://frontier_realm_curtain_compound.gd")
const Stone=preload("res://frontier_realm_stone_forecourt.gd")
const DONOR="res://art/fort/fort.gltf"
const GATE="wall_thin_gate_01"
const OLD_GATE=[7,8,9,10]
const ROOF="res://art/strongholds/stone-keep-compound_slate.jpg"
const ROOF_N="res://art/strongholds/stone-keep-compound_slate_normal.jpg"
static var failure:String=""
static var candidate:ArrayMesh
static var finishes:Array[Material]=[]
static var gate_vertex_count:int=0
static var gate_triangles:int=0
static var prepared_original:Mesh
static var prepared_mode:String=""
static var prepared_surface_count:int=0

static func reject(reason:String)->bool:
	failure=reason
	return false

static func filtered(indices:PackedInt32Array,cut:int)->PackedInt32Array:
	var out:=PackedInt32Array()
	if indices.size()%3!=0:return out
	for i:int in range(0,indices.size(),3):
		var a:bool=indices[i]<cut
		if a!=(indices[i+1]<cut) or a!=(indices[i+2]<cut):return PackedInt32Array()
		if not a:
			out.append(indices[i]);out.append(indices[i+1]);out.append(indices[i+2])
	return out

static func fit_gate(src:Mesh,old:AABB)->Array:
	var packed:=load(DONOR) as PackedScene
	if packed==null:return []
	var donor:=packed.instantiate()
	var part:=donor.find_child(GATE,true,false) as MeshInstance3D
	var mesh:Mesh=part.mesh if is_instance_valid(part) else null
	donor.free()
	if mesh==null or mesh.get_surface_count()!=2:return []
	var bounds:=mesh.get_aabb()
	# Original source width along local Z; thickness along X. Rotate into
	# original gate orientation, fit full donor volume exactly into old gate.
	var rotation:=Basis(Vector3.UP,PI*.5)
	var turned:AABB=Transform3D(rotation,Vector3.ZERO)*bounds
	if minf(turned.size.x,minf(turned.size.y,turned.size.z))<=.01:return []
	var scale_by:=old.size/turned.size
	var basis:=Basis.from_scale(scale_by)*rotation
	var t:=Transform3D(basis,old.get_center()-basis*bounds.get_center())
	var normal_basis:=basis.inverse().transposed()
	var result:Array=[]
	var roles:Dictionary={}
	for i:int in 2:
		var material:=mesh.surface_get_material(i) as StandardMaterial3D
		var role:=Curtain.material_role(material)
		if material==null or role not in ["wall","trim"] or roles.has(role):return []
		roles[role]=true
		var a:Array=mesh.surface_get_arrays(i)
		var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var normal:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
		var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX]
		var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
		if p.size()!=normal.size() or p.size()!=uv.size() or idx.size()!=(384 if role=="wall" else 984)*3:return []
		var tang:Variant=a[Mesh.ARRAY_TANGENT]
		for j:int in p.size():
			p[j]=t*p[j];normal[j]=(normal_basis*normal[j]).normalized()
			if not old.grow(.0001).has_point(p[j]):return []
			if tang is PackedFloat32Array and tang.size()==p.size()*4:
				var tv:Vector3=(basis*Vector3(tang[j*4],tang[j*4+1],tang[j*4+2])).normalized()
				tang[j*4]=tv.x;tang[j*4+1]=tv.y;tang[j*4+2]=tv.z
		a[Mesh.ARRAY_VERTEX]=p;a[Mesh.ARRAY_NORMAL]=normal
		if tang is PackedFloat32Array:a[Mesh.ARRAY_TANGENT]=tang
		result.append({"arrays":a,"role":role,"material":material})
	return result

static func role_finish(original:Material,role:String)->Material:
	if not original is StandardMaterial3D:return original
	var m:=original.duplicate() as StandardMaterial3D
	if role in ["Stone","Stone_Trim","Castle_Stone","Castle_Dark","wall","trim"]:
		if not Stone.stone_wall(m):return null
		# Distinct load-bearing broad masonry, cut parapet cap, and
		# recessed belt courses. Actual photographed CC0 texture+normal+ARM.
		m.albedo_color=Color(.79,.84,.87) if role in ["Stone","Castle_Stone","wall"] else (Color(.98,.98,.92) if role in ["Stone_Trim","trim"] else Color(.60,.66,.70))
		m.uv1_scale=Vector3.ONE*.55;m.uv1_triplanar_sharpness=5.
		m.normal_scale=.55 if role in ["Stone","Castle_Stone","wall"] else .40
		m.ao_light_affect=.72;m.roughness=1.;m.metallic=0.;m.metallic_specular=.035
	elif role=="Roof_Slate":
		m.albedo_texture=load(ROOF) as Texture2D;m.normal_texture=load(ROOF_N) as Texture2D
		if m.albedo_texture==null or m.normal_texture==null:return null
		m.normal_enabled=true;m.normal_scale=.38;m.albedo_color=Color(.74,.90,1.)
		m.uv1_scale=Vector3(.70,.70,1.);m.roughness=.95;m.metallic=0.;m.metallic_specular=.04
	elif role in ["Iron","Iron_Dark","Window_Dark","Void"]:
		# Authored dark aperture and metal contrast remain opaque and matte;
		# only preserve actual existing role, no faction/team recoloring.
		m.roughness=.94;m.metallic_specular=.06
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m

static func prepare(original:MeshInstance3D,mode:String)->bool:
	var old:Mesh=original.mesh
	if candidate!=null and prepared_original==old and prepared_mode==mode:return true
	failure="";candidate=null;finishes.clear();gate_triangles=0;gate_vertex_count=0;prepared_original=null;prepared_mode="";prepared_surface_count=0
	var src:=Court.source_mesh()
	if mode not in ["lod_batch","raw_compound"]:return reject("unsupported existing court mode "+mode)
	var batched:=mode=="lod_batch"
	var groups:=Budget.groups("lod_batch" if batched else "off",23)
	if old==null or src==null or src.get_surface_count()!=23 or old.get_surface_count()!=groups.size():return reject("exact authored "+mode+" partitions absent")
	var raw:Array=[]
	var lods:Array=Budget.exact_lods(src) if batched else []
	if batched and lods.size()!=23:return reject("exact original LOD arrays absent")
	var gatebox:=AABB()
	var got_box:=false
	for i:int in 23:
		var a:Array=src.surface_get_arrays(i);raw.append(a)
		var m:=src.surface_get_material(i)
		if m==null or m.resource_name!=Court.MATERIALS[i] or a[Mesh.ARRAY_INDEX].size()!=Court.TRIANGLES[i]*3:return reject("exact source role/triangle mismatch "+str(i))
		# Raw compound is not a vague 23-surface fallback. Require
		# the actual previous imported mesh arrays and exact named
		# material partition to equal the existing licensed source.
		if not batched:
			var current:=old.surface_get_material(i)
			if current==null or current.resource_name!=m.resource_name or old.surface_get_arrays(i)!=a:return reject("actual pre-existing raw source array mismatch "+str(i))
		if i not in OLD_GATE:continue
		var tr:=Court.fit_transform(i) if batched else Transform3D.IDENTITY
		for p:Vector3 in a[Mesh.ARRAY_VERTEX]:
			var at:=tr*p
			if not got_box:gatebox=AABB(at,Vector3.ZERO);got_box=true
			else:gatebox=gatebox.expand(at)
	if not got_box:return reject("old exact gate envelope absent")
	var donor:=fit_gate(src,gatebox)
	if donor.size()!=2:return reject("licensed authored gate fit/material partitions failed")
	var mesh:=ArrayMesh.new();var shadow:=ArrayMesh.new();var result_materials:Array[Material]=[]
	for j:int in groups.size():
		var group:Array=groups[j]
		if (group==[7] or group==[10]) or (not batched and group[0] in OLD_GATE):continue
		var a:Array=old.surface_get_arrays(j)
		var expected_count:=0
		for i:int in group:expected_count+=raw[i][Mesh.ARRAY_VERTEX].size()
		if a[Mesh.ARRAY_VERTEX].size()!=expected_count:return reject("original exact merged vertex partition mismatch "+str(j))
		var levels:Dictionary=Budget.combined_lod(raw,lods,group) if batched else {}
		if batched and group[0] in [8,9]:
			var cut:int=raw[group[0]][Mesh.ARRAY_VERTEX].size()
			var old_ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
			var kept:=filtered(old_ix,cut)
			if kept.is_empty() or old_ix.size()-kept.size()!=Court.TRIANGLES[group[0]]*3:return reject("old gate partition/index mismatch "+str(j))
			a[Mesh.ARRAY_INDEX]=kept
			for k in levels:
				var before:PackedInt32Array=levels[k]
				var after:=filtered(before,cut)
				if after.is_empty():return reject("old gate LOD partition failed")
				levels[k]=after
		var old_mat:Material=old.surface_get_material(j)
		if old_mat==null or old_mat.resource_name!=Court.MATERIALS[group[0]]:return reject("exact old surface role mismatch")
		var active:Material=original.get_active_material(j)
		var m:Material=role_finish(active,Court.MATERIALS[group[0]])
		if m==null:return reject("existing material fit failed")
		Budget.append_one(mesh,shadow,a,m,levels)
		result_materials.append(m)
	for row:Dictionary in donor:
		var m:Material=role_finish(row.material,row.role)
		if m==null:return reject("donor material fit failed")
		Budget.append_one(mesh,shadow,row.arrays,m,{})
		result_materials.append(m)
		gate_vertex_count+=row.arrays[Mesh.ARRAY_VERTEX].size()
		gate_triangles+=int(row.arrays[Mesh.ARRAY_INDEX].size()/3)
	mesh.shadow_mesh=shadow
	# No picking envelope change whatsoever beyond engine float round-trip.
	var aabb:=mesh.get_aabb();var old_aabb:=old.get_aabb()
	if not aabb.position.is_equal_approx(old_aabb.position) or not aabb.size.is_equal_approx(old_aabb.size):return reject("exact old castle AABB mismatch "+str(aabb)+" / "+str(old_aabb))
	var expected_surfaces:int=old.get_surface_count() if batched else old.get_surface_count()-2
	if mesh.get_surface_count()!=expected_surfaces or shadow.get_surface_count()!=expected_surfaces or gate_triangles!=1368:return reject("gate/art budget mismatch")
	candidate=mesh;finishes=result_materials;prepared_original=old;prepared_mode=mode;prepared_surface_count=expected_surfaces
	return true

static func mount(holder:Node3D,map,home:Dictionary,cell_size:float)->bool:
	if home.team!=0:return true
	var original:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
	if original==null or original.mesh==null:return reject("seat "+str(home.seat)+": original LicensedCompleteCastle missing")
	var mode:String="raw_compound"
	if holder.has_meta("authentic_town_court_geometry"):
		if holder.get_meta("authentic_town_budget_mode","")!="lod_batch":return reject("seat "+str(home.seat)+": unsupported existing authored town mode")
		mode="lod_batch"
	elif original.mesh.get_surface_count()!=23:
		return reject("seat "+str(home.seat)+": no town metadata and unexpected "+str(original.mesh.get_surface_count())+" surfaces")
	if not prepare(original,mode):
		failure="seat "+str(home.seat)+" ("+mode+"): "+failure
		return false
	for i:int in candidate.get_surface_count():
		var a:Array=candidate.surface_get_arrays(i)
		for at:Vector3 in a[Mesh.ARRAY_VERTEX]:
			if not Curtain.occupied(map,home.keep,holder.transform*(original.transform*at),cell_size):return reject("actual candidate outside original occupied footprint")
	var original_mesh:Mesh=original.mesh
	original.set_meta("r011_original_mesh",original_mesh)
	original.set_meta("r011_candidate_mesh",candidate)
	original.set_meta("r011_candidate_overrides",finishes.duplicate())
	original.set_meta("r011_original_mode",mode)
	original.set_meta("r011_previous_surface_count",original_mesh.get_surface_count())
	original.set_meta("r011_candidate_surface_count",candidate.get_surface_count())
	var old_mats:Array[Material]=[]
	for i:int in original_mesh.get_surface_count():old_mats.append(original.get_surface_override_material(i))
	original.set_meta("r011_old_overrides",old_mats)
	# Clear stale override slots from the 23-surface raw original first.
	for i:int in original_mesh.get_surface_count():original.set_surface_override_material(i,null)
	original.mesh=candidate
	for i:int in candidate.get_surface_count():original.set_surface_override_material(i,finishes[i])
	original.set_meta("r011_gate_triangles",gate_triangles)
	return true

static func baseline_switch(m:MeshInstance3D,use_base:bool):
	# QA only uses this before/after art toggler; no production caller.
	for i:int in m.mesh.get_surface_count():m.set_surface_override_material(i,null)
	if use_base:
		m.mesh=m.get_meta("r011_original_mesh")
		var old:Array=m.get_meta("r011_old_overrides")
		for i:int in old.size():m.set_surface_override_material(i,old[i])
	else:
		m.mesh=m.get_meta("r011_candidate_mesh")
		var arts:Array=m.get_meta("r011_candidate_overrides")
		for i:int in arts.size():m.set_surface_override_material(i,arts[i])
