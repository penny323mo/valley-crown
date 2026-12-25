extends RefCounted
## Authored outer towers and connecting curtain/gate rebuild over exact R029.
## The original LicensedCompleteCastle is retained as the old picking and
## marker-occlusion AABB only, not a second render. New visible child inherits
## exactly the existing known/alive visibility. Collision, paths and fog
## remain completely untouched.
const Mass=preload("res://frontier_v9_pocket_civic_mass.gd")
const Court=preload("res://frontier_realm_town_court.gd")
const Budget=preload("res://frontier_realm_town_budget.gd")
const Gate=preload("res://frontier_v9_pocket_architecture.gd")
const Curtain=preload("res://frontier_realm_curtain_compound.gd")
const NODE="GuardedFortifiedKeepVisual"
static var failure:=""
static var prepared_old:Mesh
static var prepared_new:ArrayMesh
static var prepared_count:=0
static var prepared_mode:=""
static var prepared_mats:Array[Material]=[]
static var prepared_points:=PackedVector3Array()
static var prepared_receipt:Dictionary={}

static func reject(reason:String)->bool:
	failure=reason;return false

static func fit(i:int,n:int)->Transform3D:
	# The hex layout has smaller diagonal clearances. Use the independently
	# analysed six-seat wide-set towers in slightly more forward positions.
	# Both flanking towers and each corresponding curtain use symmetric
	# authored geometry. Never widen the simulation reserve.
	var shift:float=.30 if n==4 else .20
	var tower_scale:float=1.10 if n==4 else 1.04
	var toward_gate:float=0. if n==4 else .50
	if i in [11,12,13,14,17,18,19,20]:
		var side:float=-1. if i<=14 else 1.
		var center:=Vector3(side*1.36,0.,-.85)
		var b:=Basis.from_scale(Vector3(tower_scale,1.,tower_scale))
		return Transform3D(b,center-b*center+Vector3(side*shift,0.,toward_gate))
	if i in [15,16,21,22]:
		var side:float=-1. if i<=16 else 1.
		# Existing side curtains taper inward near gate. The front edge
		# meets the wider real gate, rear edge meets the shifted tower.
		var front:=.16
		var k:float=(front-shift)/1.68
		var b:=Basis(Vector3.RIGHT,Vector3.UP,Vector3(side*k,0.,1.))
		return Transform3D(b,Vector3(side*(shift+k*.66),0.,0.))
	if i==-1:return Transform3D(Basis.from_scale(Vector3(1.22,1.,1.)),Vector3.ZERO)
	return Transform3D.IDENTITY

static func slate(original:Material,central:bool)->Material:
	if not original is StandardMaterial3D:return null
	var m:=original.duplicate() as StandardMaterial3D
	if m.albedo_texture==null or m.normal_texture==null:return null
	# Restore cool natural slate value contrast with warm masonry; photo
	# albedo+normal are the existing attributed source, never flat color.
	# Central pitch is slightly richer blue; two round towers weather a
	# touch lighter. Broad courses and matte normal read at ordinary zoom.
	m.albedo_color=Color(.62,.87,1.24) if central else Color(.74,.92,1.14)
	m.uv1_scale=Vector3(.62,.62,1.) if central else Vector3(.60,.60,1.)
	m.normal_enabled=true;m.normal_scale=.40
	m.roughness=.91;m.metallic=0.;m.metallic_specular=.045
	return m

static func prepare(row:Dictionary,n:int)->bool:
	var m:MeshInstance3D=row.m
	var old:Mesh=row.after
	var mode:String=row.receipt.mode
	if prepared_new!=null and prepared_old==old and prepared_count==n and prepared_mode==mode:return true
	failure="";prepared_old=null;prepared_new=null;prepared_mats.clear();prepared_points.clear();prepared_receipt={}
	if m.mesh!=old or n not in [4,6] or mode!="lod_batch":return reject("requires exact R029 LOD-batched artwork")
	var groups:=Mass.ordinary_groups(true)
	if groups.size()+2!=old.get_surface_count():return reject("exact old authored partitions missing")
	var src:=Court.source_mesh()
	if src==null or src.get_surface_count()!=23:return reject("exact licensed source absent")
	var raw:Array=[]
	for i:int in 23:
		var a:Array=src.surface_get_arrays(i)
		if src.surface_get_material(i)==null or src.surface_get_material(i).resource_name!=Court.MATERIALS[i] or a[Mesh.ARRAY_INDEX].size()!=Court.TRIANGLES[i]*3:return reject("source material/index identity "+str(i))
		raw.append(a)
	var lods:=Budget.exact_lods(src)
	if lods.size()!=23:return reject("exact prior LOD index stream missing")
	var out:=ArrayMesh.new();var shadow:=ArrayMesh.new();var mats:Array[Material]=[];var unique:Dictionary={}
	var triangles:=0;var verts:=0
	for j:int in old.get_surface_count():
		var a:Array=old.surface_get_arrays(j)
		var points:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var indices:PackedInt32Array=a[Mesh.ARRAY_INDEX]
		var material:Material=m.get_active_material(j)
		var levels:Dictionary={}
		if j<groups.size():
			var group:Array=groups[j]
			var offset:=0
			for i:int in group:
				var count:int=raw[i][Mesh.ARRAY_VERTEX].size()
				if not Mass.transform_segment(a,offset,count,fit(i,n)):return reject("exact old segment fit failed")
				offset+=count
			if offset!=points.size():return reject("exact vertex partition mismatch")
			levels=Budget.combined_lod(raw,lods,group)
			if group[0] in [8,9]:
				var cut:int=raw[group[0]][Mesh.ARRAY_VERTEX].size()
				for k:Variant in levels:
					levels[k]=Gate.filtered(levels[k],cut)
					if levels[k].is_empty():return reject("exact existing R011 LOD trim mismatch")
			if group[0] in [2,14,20]:material=slate(material,group[0]==2)
		else:
			if not Mass.transform_segment(a,0,points.size(),fit(-1,n)):return reject("actual authored gate refit failed")
		if material==null or a[Mesh.ARRAY_INDEX]!=indices:return reject("material or topology identity lost")
		Budget.append_one(out,shadow,a,material,levels)
		triangles+=int(indices.size()/3);verts+=points.size();mats.append(material)
		var fitted:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		for p:Vector3 in fitted:unique[Vector3i(roundi(p.x*100000.),roundi(p.y*100000.),roundi(p.z*100000.))]=p
	out.shadow_mesh=shadow
	var old_box:=old.get_aabb();var new_box:=out.get_aabb()
	if out.get_surface_count()!=old.get_surface_count() or shadow.get_surface_count()!=old.get_surface_count() or triangles!=int(row.receipt.triangles) or verts!=int(row.receipt.vertices):return reject("new render geometry budget changed")
	var min_width:float=1.17 if n==4 else 1.10
	if new_box.size.x<old_box.size.x*min_width or new_box.end.y>old_box.end.y+.0001 or new_box.size.z>old_box.size.z+.0001:return reject("outer silhouette gain or height/depth envelope failed")
	for p:Vector3 in unique.values():prepared_points.append(p)
	prepared_old=old;prepared_new=out;prepared_count=n;prepared_mode=mode;prepared_mats=mats
	prepared_receipt={"old_bounds":str(old_box),"new_bounds":str(new_box),"old_width":old_box.size.x,"new_width":new_box.size.x,"surfaces":out.get_surface_count(),"triangles":triangles,"vertices":verts,"unique_vertices":prepared_points.size()}
	return true

static func old_target(map,home:Dictionary,m:MeshInstance3D,p:Vector3,ray:Vector3,cell_size:float)->bool:
	# Same actual authority as TeamView stronghold_at + Precinct.ray_hit.
	# Ground is flat exact guarded R028 map (not the independent Highland).
	var q:=p+ray*(-p.y/ray.y)
	if Curtain.occupied(map,home.keep,q,cell_size):return true
	var old_box:=m.mesh.get_aabb()
	return old_box.intersects_segment(m.to_local(q-ray*8.),m.to_local(q))!=null

static func heading(map,home:Dictionary,cell_size:float)->Vector3:
	var d:Vector2=map.world_position(home.entry-home.keep,cell_size)
	return Vector3(d.x,0.,d.y).normalized().rotated(Vector3.UP,PI/4.)

static func plan_all(view,map,players:Array,cell_size:float,rows:Array)->Array:
	var count:int=players.size()
	if rows.size()!=count/2 or count not in [4,6]:return []
	var result:Array=[]
	# Real guarded route is human seat0, fixed yaw across all pan/pinch.
	# All candidate allied Warden positions tested for that actual camera.
	# Independent QA also checks every other hypothetical seat heading.
	var ray:=-(heading(map,players[0],cell_size)+Vector3.UP).normalized()
	for row:Dictionary in rows:
		if not prepare(row,count):return []
		var m:MeshInstance3D=row.m
		var home:Dictionary=players[row.seat]
		if m.get_node_or_null(NODE)!=null or not m.is_inside_tree():reject("already mounted or missing actual holder");return []
		for p:Vector3 in prepared_points:
			var world:=m.to_global(p)
			if not Curtain.occupied(map,home.keep,world,cell_size):reject("authored silhouette outside exact occupied footprint seat "+str(row.seat));return []
			if not old_target(map,home,m,world,ray,cell_size):reject("new visible vertex outside existing selection authority seat "+str(row.seat));return []
		result.append({"m":m,"seat":row.seat,"visual_mesh":prepared_new,"mats":prepared_mats.duplicate(),"layers":m.layers,"cast_shadow":m.cast_shadow,"receipt":prepared_receipt.duplicate(true)})
	return result

static func apply(row:Dictionary,enabled:bool):
	var m:MeshInstance3D=row.m;var node:MeshInstance3D=row.visual
	if enabled:
		m.layers=0;m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.visible=true
	else:
		node.visible=false
		m.layers=row.layers;m.cast_shadow=row.cast_shadow

static func mount_all(view,map,players:Array,cell_size:float,inner:Array)->Array:
	var rows:=plan_all(view,map,players,cell_size,inner)
	if rows.size()!=players.size()/2:return []
	for row:Dictionary in rows:
		var m:MeshInstance3D=row.m
		var node:=MeshInstance3D.new();node.name=NODE;node.mesh=row.visual_mesh
		node.layers=row.layers;node.cast_shadow=row.cast_shadow
		node.lod_bias=m.lod_bias;node.gi_mode=m.gi_mode
		for i:int in row.mats.size():node.set_surface_override_material(i,row.mats[i])
		m.add_child(node);row["visual"]=node
		apply(row,true)
	return rows
