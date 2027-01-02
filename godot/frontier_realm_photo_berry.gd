extends RefCounted
## Shapespark CC0 actual shrub branch cards, custom fruit shapes. Presentation only.
const DONOR="res://art/landscape/authentic-berry-shrub.glb"
const Original=preload("res://frontier_team_stock_art.gd")
static var foliage:Mesh
static var materials:Array[StandardMaterial3D]=[]
static var berry_mesh:Mesh
static var berry_mat:StandardMaterial3D
static func _load()->bool:
	if foliage!=null:return true
	var packed=load(DONOR) as PackedScene
	if packed==null:return false
	var source=packed.instantiate()
	for m in source.find_children("*","MeshInstance3D",true,false):
		if m.mesh!=null:foliage=m.mesh;break
	source.free()
	if foliage==null or foliage.get_surface_count()!=2:return false
	for i in foliage.get_surface_count():
		var m=foliage.surface_get_material(i) as StandardMaterial3D
		if m==null or m.albedo_texture==null:return false
		var finish=m.duplicate() as StandardMaterial3D
		finish.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		finish.alpha_scissor_threshold=.13
		finish.cull_mode=BaseMaterial3D.CULL_DISABLED
		finish.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		finish.roughness=.92
		finish.metallic_specular=.10
		materials.append(finish)
	var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var fruit=Original.new()
	# Red clustered berries are visible on several canopy shoulders, not a flat icon.
	for cluster in [Vector3(-.29,.45,.22),Vector3(-.24,.48,-.23),Vector3(.24,.37,.32),Vector3(.20,.36,-.31),Vector3(.05,.32,.51)]:
		for j in 5:
			var angle=TAU*float(j)/5.
			var p=cluster+Vector3(cos(angle)*.078,sin(float(j)*2.1)*.024,sin(angle)*.078)
			fruit.fruit(st,p,.056,Color("#d84a2a") if j%2==0 else Color("#f17d3a"))
	st.generate_normals();st.index();berry_mesh=st.commit()
	berry_mat=StandardMaterial3D.new();berry_mat.vertex_color_use_as_albedo=true
	berry_mat.roughness=.82;berry_mat.metallic_specular=.14
	return true
static func make(variant:int,at:Vector3)->Node3D:
	if not _load():return null
	var p=Node3D.new()
	p.name="AuthenticBerryThicket";p.set_meta("realm_photo_berry",true);p.position=at;p.rotation.y=.17+variant*.37
	var leaf=MeshInstance3D.new();leaf.mesh=foliage
	for i in materials.size():leaf.set_surface_override_material(i,materials[i])
	p.add_child(leaf)
	var fruit=MeshInstance3D.new();fruit.mesh=berry_mesh;fruit.material_override=berry_mat;p.add_child(fruit)
	return p

# Private R402 mature food thicket. Three already-authored photo clusters
# in the real existing 7-cell stock reserve; not an added food stock.
# Source material and fruit geometry reused, three total draw surfaces.
const R402_THICKET_NODE="R402MatureBerryThicket"
const R402_THICKET_ROWS=[
	[Vector3(-.46,0.,-.12),.16,.72],
	[Vector3(.42,0.,-.18),-.65,.75],
	[Vector3(.02,0.,.49),1.70,.68]]
const R402_SOURCE_TRIANGLES=[264,120,200]
const R402_THICKET_TRIANGLES=[792,360,600]
static var mature_thicket:ArrayMesh
static var mature_thicket_failed:=""

static func _triangles(m:Mesh,slot:int)->int:
	var a:Array=m.surface_get_arrays(slot)
	var index:Variant=a[Mesh.ARRAY_INDEX]
	return int(index.size()/3) if index is PackedInt32Array and index.size()%3==0 else 0

static func _build_mature()->bool:
	if mature_thicket!=null:return true
	if not mature_thicket_failed.is_empty():return false
	if not _load() or foliage.get_surface_count()!=2 or berry_mesh==null or berry_mesh.get_surface_count()!=1 or materials.size()!=2:
		mature_thicket_failed="exact original berry presentation unavailable";return false
	if _triangles(foliage,0)!=R402_SOURCE_TRIANGLES[0] or _triangles(foliage,1)!=R402_SOURCE_TRIANGLES[1] or _triangles(berry_mesh,0)!=R402_SOURCE_TRIANGLES[2]:
		mature_thicket_failed="original photo/fruit source triangle identity";return false
	var bounds:AABB=foliage.get_aabb()
	if bounds.position.distance_to(Vector3(-.71,0.,-.553062))>.002 or bounds.size.distance_to(Vector3(1.3572,.62,1.16647))>.003:
		mature_thicket_failed="original photo geometry envelope held";return false
	for i:int in 2:
		var src:=foliage.surface_get_material(i) as StandardMaterial3D
		var expected:String="authentic-berry-shrub_branch-0%d.png"%(i+1)
		if src==null or src.albedo_texture==null or src.resource_name!=("branch-1-01" if i==0 else "branch-1-02") or not src.albedo_texture.resource_path.contains(expected) or materials[i].albedo_texture!=src.albedo_texture:
			mature_thicket_failed="exact authentic branch texture role held";return false
	var result:=ArrayMesh.new()
	for i:int in 3:
		var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var source:Mesh=foliage if i<2 else berry_mesh
		for row:Array in R402_THICKET_ROWS:
			var t:=Transform3D(Basis(Vector3.UP,row[1])*Basis.from_scale(Vector3.ONE*float(row[2])),row[0])
			st.append_from(source,i if i<2 else 0,t)
		st.index();st.commit(result)
		if result.get_surface_count()!=i+1 or _triangles(result,i)!=R402_THICKET_TRIANGLES[i]:
			mature_thicket_failed="actual three-cluster batch topology held";return false
		result.surface_set_material(i,materials[i] if i<2 else berry_mat)
	mature_thicket=result
	return true

static func _scope_mature(v,pile:Dictionary,piece:Node3D,fully_current:bool)->bool:
	# Exact private route after native held-tick release only, own live
	# initial berry stock; ordinary remembered stock/photo remains intact.
	if not fully_current or not OS.has_feature("web") or not v.has_method("r402_web_route_gate_valid") or not v.r402_web_route_gate_valid(false) or v.staff_overview or pile.kind!=0 or pile.source>=0 or pile.owner!=v.seat or pile.left<=0 or pile.id not in v.sim.players[v.seat].stocks or not piece.is_visible_in_tree() or not v.sim.map.stock_mask.has(pile.pos):return false
	var mask:Array=v.sim.map.stock_mask[pile.pos]
	if mask.size()!=7:return false
	for c:Vector2i in mask:
		if v.sim.map.distance(c-pile.pos)>1 or not v.visible_now(c) or not v.sim._visible(v.seat,c):return false
	return true

static func _fit_mature(v,pile:Dictionary,n:MeshInstance3D)->bool:
	# The authored source's full projected triangle/hex intersections
	# passed offline at all six axial rotations. Check the actual current
	# scene's source vertex positions against authoritative live mask too.
	var mask:Array=v.sim.map.stock_mask[pile.pos]
	for i:int in n.mesh.get_surface_count():
		var a:Array=n.mesh.surface_get_arrays(i)
		var points:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		for point:Vector3 in points:
			var cell:Vector2i=v.cell_at(n.to_global(Vector3(point.x,0.,point.z)))
			if cell not in mask or not v.visible_now(cell) or not v.sim._visible(v.seat,cell):return false
	return true

static func present_mature(v,pile:Dictionary,piece:Node3D,fully_current:bool):
	if pile.kind!=0 or pile.owner!=v.seat:return
	var current:bool=_scope_mature(v,pile,piece,fully_current)
	var n:=piece.get_node_or_null(R402_THICKET_NODE) as MeshInstance3D
	if not current:
		if is_instance_valid(n):n.hide()
		return # Existing caller has already restored exact original/photo.
	var photo:=piece.get_meta("realm_stock_photo",null) as Node3D
	if not is_instance_valid(photo) or not photo.has_meta("realm_photo_berry"):return
	if n==null:
		if piece.has_meta("r402_berry_held") or not _build_mature():return
		# Two authored own initial food piles maximum; no neutral/enemy
		# copies or expanded immutable stock count.
		var mounted:=0
		for id:int in v.sim.players[v.seat].stocks:
			if id==pile.id or not v.resource_views.has(id):continue
			for other in v.resource_views[id]:
				if is_instance_valid(other) and other.has_node(R402_THICKET_NODE):mounted+=1
		if mounted>=2:return
		n=MeshInstance3D.new();n.name=R402_THICKET_NODE;n.mesh=mature_thicket
		n.rotation.y=float(pile.id%6)*PI/3.;n.visible=false
		piece.add_child(n)
		if not _fit_mature(v,pile,n):
			n.free();piece.set_meta("r402_berry_held",true);return
		n.set_meta("r402_exact_fit",true)
	if n.mesh!=mature_thicket or not n.has_meta("r402_exact_fit"):return
	n.show();photo.hide()

static func mature_receipt(v)->Dictionary:
	var rows:Array=[]
	if OS.has_feature("web") and v.has_method("r402_web_route_gate_valid") and v.r402_web_route_gate_valid(false):
		for id:int in v.sim.players[v.seat].stocks:
			if not v.resource_views.has(id):continue
			var pile:Dictionary=v.sim.stock[id]
			if pile.kind!=0:continue
			for piece in v.resource_views[id]:
				var n:=piece.get_node_or_null(R402_THICKET_NODE) as MeshInstance3D
				if n==null or not n.is_visible_in_tree() or n.mesh!=mature_thicket or not n.has_meta("r402_exact_fit") or not _scope_mature(v,pile,piece,true):continue
				var photo:=piece.get_meta("realm_stock_photo",null) as Node3D
				if photo==null or photo.visible or mature_thicket.get_surface_count()!=3:continue
				var roles:bool=true
				for i:int in 3:
					if _triangles(mature_thicket,i)!=R402_THICKET_TRIANGLES[i] or n.get_active_material(i)!=(materials[i] if i<2 else berry_mat):roles=false
				if not roles:continue
				rows.append({"stock_id":id,"actual_quantity":pile.left,"actual_center":[pile.pos.x,pile.pos.y],"actual_mask_cells":7,"actual_source_foliage_triangles":1152,"actual_existing_fruit_triangles":600,"actual_draw_surfaces":3,"actual_original_photo_retained_hidden":true,"actual_current_fit":true})
	return {"schema":"vc-r402-mature-own-berry-thicket/1","actual_current_thickets":rows,"actual_source_error":mature_thicket_failed,"max_own_thickets":2,"actual_new_texture_uploads":0,"actual_resource_or_query_changed":false,"actual_raster_verified":false}
