extends RefCounted
## Original authored fortress refit within exact old pick AABB: enlarge the
## CENTRAL HALL and its pitched slate roof, not all objects or map scale.
## Keep actual gate, tower walls, source UVs and LOD index stream.
const Court=preload("res://frontier_realm_town_court.gd")
const Budget=preload("res://frontier_realm_town_budget.gd")
const Gate=preload("res://frontier_v9_pocket_architecture.gd")
const Curtain=preload("res://frontier_realm_curtain_compound.gd")
const CORE_X:=1.52
const TOWER_Y:=1.20
const ROOF_PITCH:=1.65
const GATE_X:=1.10
static var failure:=""
static var prepared_old:Mesh
static var prepared_new:ArrayMesh
static var prepared_mode:=""
static var prepared_materials:Array[Material]=[]
static var prepared_receipt:Dictionary={}

static func reject(msg:String)->bool:
	failure=msg;return false

static func fit(i:int,batched:bool)->Transform3D:
	# All core trims/openings share the same authored hall widening;
	# roof alone raises the pitch about its exact eave, not the eave edge.
	if i in [0,1,2,3,4,5,6]:
		var sy:float=ROOF_PITCH if i==2 else 1.
		var eave:float=2.232*(Court.CORE_HEIGHT if batched else 1.)
		var basis:=Basis.from_scale(Vector3(CORE_X,sy,1.))
		return Transform3D(basis,Vector3(-.015*(1.-CORE_X),eave*(1.-sy),0.))
	if i in [11,12,13,14,17,18,19,20]:
		return Transform3D(Basis.from_scale(Vector3(1.,TOWER_Y,1.)),Vector3.ZERO)
	if i==-1:return Transform3D(Basis.from_scale(Vector3(GATE_X,1.,1.)),Vector3.ZERO)
	return Transform3D.IDENTITY

static func transform_segment(a:Array,from:int,count:int,t:Transform3D)->bool:
	var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var norm:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
	var tang:Variant=a[Mesh.ARRAY_TANGENT]
	if norm.size()!=p.size() or from<0 or count<0 or from+count>p.size():return false
	if t==Transform3D.IDENTITY:return true
	var normal_basis:=t.basis.inverse().transposed()
	for k:int in range(from,from+count):
		p[k]=t*p[k];norm[k]=(normal_basis*norm[k]).normalized()
		if tang is PackedFloat32Array and tang.size()==p.size()*4:
			var tv:Vector3=(t.basis*Vector3(tang[4*k],tang[4*k+1],tang[4*k+2])).normalized()
			tang[4*k]=tv.x;tang[4*k+1]=tv.y;tang[4*k+2]=tv.z
	a[Mesh.ARRAY_VERTEX]=p;a[Mesh.ARRAY_NORMAL]=norm
	if tang is PackedFloat32Array:a[Mesh.ARRAY_TANGENT]=tang
	return true

static func roof_material(original:Material,central:bool)->Material:
	if not original is StandardMaterial3D:return null
	var m:=original.duplicate() as StandardMaterial3D
	if m.albedo_texture==null or m.normal_texture==null:return null
	# Same attributed slate/normal assets, slightly broader visible courses
	# at the new real roof scale; warmer primary slate, cool annexes.
	m.albedo_color=Color(.86,.88,.83) if central else Color(.68,.78,.86)
	m.uv1_scale=Vector3(.50,.50,1.)
	m.normal_scale=.46
	m.roughness=.96;m.metallic=0.;m.metallic_specular=.035
	return m

static func ordinary_groups(batched:bool)->Array:
	var out:Array=[]
	for group:Array in Budget.groups("lod_batch" if batched else "off",23):
		if group==[7] or group==[10] or (not batched and group[0] in Gate.OLD_GATE):continue
		out.append(group)
	return out

static func prepare(m:MeshInstance3D)->bool:
	if m==null or m.mesh==null:return reject("actual R011 mesh missing")
	var old:Mesh=m.mesh
	var mode:String=m.get_meta("r011_original_mode","")
	if prepared_new!=null and prepared_old==old and prepared_mode==mode:return true
	failure="";prepared_old=null;prepared_new=null;prepared_materials.clear();prepared_receipt={};prepared_mode=""
	if m.get_meta("r011_candidate_mesh",null)!=old or mode not in ["lod_batch","raw_compound"]:return reject("exact active R011 authored gate proof missing")
	var batched:bool=mode=="lod_batch"
	var groups:=ordinary_groups(batched)
	if groups.size()+2!=old.get_surface_count():return reject("exact previous surface partition missing")
	var src:=Court.source_mesh()
	if src==null or src.get_surface_count()!=23:return reject("exact source donor missing")
	var raw:Array=[]
	for i:int in 23:
		var a:Array=src.surface_get_arrays(i)
		if src.surface_get_material(i)==null or src.surface_get_material(i).resource_name!=Court.MATERIALS[i] or a[Mesh.ARRAY_INDEX].size()!=Court.TRIANGLES[i]*3:return reject("source role/triangle changed "+str(i))
		raw.append(a)
	var lods:Array=Budget.exact_lods(src) if batched else []
	if batched and lods.size()!=23:return reject("exact prior LOD missing")
	var out:=ArrayMesh.new();var shadow:=ArrayMesh.new();var mats:Array[Material]=[]
	var before_triangles:=0;var after_triangles:=0;var vertex_count:=0
	var metrics:Dictionary={}
	for j:int in old.get_surface_count():
		var a:Array=old.surface_get_arrays(j)
		var points:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var before_bounds:=AABB(points[0],Vector3.ZERO)
		for p:Vector3 in points:before_bounds=before_bounds.expand(p)
		var index:PackedInt32Array=a[Mesh.ARRAY_INDEX]
		var levels:Dictionary={}
		var material:Material=m.get_active_material(j)
		if j<groups.size():
			var group:Array=groups[j]
			var offset:=0
			for i:int in group:
				var count:int=raw[i][Mesh.ARRAY_VERTEX].size()
				if not transform_segment(a,offset,count,fit(i,batched)):return reject("exact segment transformation failed")
				offset+=count
			if offset!=points.size():return reject("actual old vertex partition changed")
			if batched:
				levels=Budget.combined_lod(raw,lods,group)
				if group[0] in [8,9]:
					var cut:int=raw[group[0]][Mesh.ARRAY_VERTEX].size()
					for k:Variant in levels:
						levels[k]=Gate.filtered(levels[k],cut)
						if levels[k].is_empty():return reject("exact existing R011 LOD trim failed")
			if group[0] in [2,14,20]:material=roof_material(material,group[0]==2)
			if group[0] in [0,2,14,20]:
				var after:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
				var bb:=AABB(after[0],Vector3.ZERO)
				for p:Vector3 in after:bb=bb.expand(p)
				metrics[str(group[0])]={"old_width":before_bounds.size.x,"new_width":bb.size.x,"old_height":before_bounds.size.y,"new_height":bb.size.y,"old_top":before_bounds.end.y,"new_top":bb.end.y}
		else:
			if not transform_segment(a,0,points.size(),fit(-1,batched)):return reject("exact real authored gate refit failed")
		if material==null:return reject("actual authored material missing")
		if a[Mesh.ARRAY_INDEX]!=index:return reject("actual LOD0 topology changed")
		Budget.append_one(out,shadow,a,material,levels)
		mats.append(material);before_triangles+=int(index.size()/3);after_triangles+=int(a[Mesh.ARRAY_INDEX].size()/3);vertex_count+=points.size()
	out.shadow_mesh=shadow
	var bounds:=old.get_aabb()
	var fit_bounds:=out.get_aabb()
	if not fit_bounds.position.is_equal_approx(bounds.position) or not fit_bounds.size.is_equal_approx(bounds.size):return reject("exact prior ray and occlusion AABB would change "+str(fit_bounds)+" vs "+str(bounds))
	if out.get_surface_count()!=old.get_surface_count() or shadow.get_surface_count()!=old.get_surface_count() or before_triangles!=after_triangles:return reject("same draw/surface/triangle budget failed")
	if float(metrics["0"].new_width)/float(metrics["0"].old_width)<1.49 or float(metrics["2"].new_top)-float(metrics["2"].old_top)<.20 or float(metrics["14"].new_top)-float(metrics["14"].old_top)<.35:return reject("substantive architectural massing lower bounds failed")
	prepared_old=old;prepared_new=out;prepared_mode=mode;prepared_materials=mats
	prepared_receipt={"mode":mode,"old_bounds":str(bounds),"new_bounds":str(fit_bounds),"surfaces":out.get_surface_count(),"triangles":before_triangles,"vertices":vertex_count,"metrics":metrics}
	return true

static func plan_all(view,map,players:Array,cell_size:float)->Array:
	var plan:Array=[]
	for home:Dictionary in players:
		if home.team!=0:continue
		var holder:Node3D=view.keep_views[home.seat]
		var m:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
		if not prepare(m):return []
		var candidate:=prepared_new
		for i:int in candidate.get_surface_count():
			var p:PackedVector3Array=candidate.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
			for at:Vector3 in p:
				if not Curtain.occupied(map,home.keep,holder.transform*(m.transform*at),cell_size):
					reject("refitted authored vertex outside occupied keep cell, seat "+str(home.seat));return []
		var old_mats:Array[Material]=[]
		for i:int in m.mesh.get_surface_count():old_mats.append(m.get_surface_override_material(i))
		plan.append({"m":m,"before":m.mesh,"after":candidate,"old_overrides":old_mats,"new_overrides":prepared_materials.duplicate(),"receipt":prepared_receipt.duplicate(true),"seat":home.seat})
	return plan

static func apply(row:Dictionary,enabled:bool):
	var m:MeshInstance3D=row.m
	m.mesh=row.after if enabled else row.before
	var mats:Array=row.new_overrides if enabled else row.old_overrides
	for i:int in mats.size():m.set_surface_override_material(i,mats[i])

static func mount_all(view,map,players:Array,cell_size:float)->Array:
	var rows:=plan_all(view,map,players,cell_size)
	if rows.size()!=players.size()/2:return []
	# Validate all Warden seats before mutating any mesh. Ash unchanged.
	for row:Dictionary in rows:apply(row,true)
	return rows
