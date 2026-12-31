extends RefCounted
## Player-only inspection; no orders, model writes, scouting or fog bypass.
const COLORS=[Color("#dfc47e"),Color("#b2d38e"),Color("#c5d8e2")]
const NAMES=["糧食","木材","鐵礦"]
static func enabled(v)->bool:
	return v.sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"] and v.sim._can_order(v.seat) and not v.staff_overview and is_instance_valid(v.realm_card)

static func idle_context(v)->bool:
	return enabled(v) and v.picked_units().is_empty() and v.pending.is_empty() and not v.rally_mode

static func candidate(v,id:int)->bool:
	if not enabled(v) or id<0 or id>=v.sim.stock.size() or not v.resource_views.has(id):return false
	var pile:Dictionary=v.sim.stock[id]
	# Current player knowledge first: no memory-based/enemy/neutral query.
	if not v.visible_now(pile.pos) or not v.sim._visible(v.seat,pile.pos):return false
	if pile.owner!=v.seat or pile.has("farm_site") or pile.has("woodlot_site"):return false
	return pile.left>0 and pile.kind in [0,1,2]

static func projected_mesh_contains(v,node:Node3D,screen:Vector2)->bool:
	if not is_instance_valid(node) or not node.is_visible_in_tree():return false
	if node is MeshInstance3D and node.mesh!=null:
		var box:AABB=node.get_aabb()
		var rect:=Rect2();var initialized:=false
		var query_pose:Transform3D=node.global_transform
		# R122 only: original native ore body projection is preserved
		# when its visible presentation expands inside its actual stock mask.
		if node.name=="PhotogrammetryIronOutcrop" and node.has_meta("realm_photo_ore") and node.has_meta("r122_original_ore_inspection_pose") and node.get_meta("r122_original_ore_inspection_pose",null) is Transform3D and node.get_parent_node_3d()!=null:
			query_pose=node.get_parent_node_3d().global_transform*node.get_meta("r122_original_ore_inspection_pose")
		for i:int in 8:
			var q:Vector3=query_pose*box.get_endpoint(i)
			if v.camera.is_position_behind(q):continue
			var at:Vector2=v.camera.unproject_position(q)
			if not initialized:rect=Rect2(at,Vector2.ZERO);initialized=true
			else:rect=rect.expand(at)
		if initialized and rect.has_point(screen):return true
	for child:Node in node.get_children():
		if child is Node3D and projected_mesh_contains(v,child,screen):return true
	return false

static func pick(v,cell:Vector2i,screen:Vector2)->int:
	if not idle_context(v) or not v.visible_now(cell):return -1
	var chosen:=-1;var direct_best:=INF;var body_best:=INF;var body:=-1
	for pile:Dictionary in v.sim.stock:
		if not candidate(v,pile.id):continue
		var distance:int=v.sim.map.distance(cell-pile.pos)
		if distance>3:continue
		var mask:Array=v.sim.map.stock_mask.get(pile.pos,[])
		var inside:bool=cell in mask if not mask.is_empty() else distance<=1
		var center:Vector3=v.where(pile.pos)
		var projected:Vector2=v.camera.unproject_position(center+Vector3.UP*.4)
		var score:=projected.distance_squared_to(screen)
		if inside:
			if score<direct_best:direct_best=score;chosen=pile.id
		elif score<body_best:
			for part:Node3D in v.resource_views[pile.id]:
				if projected_mesh_contains(v,part,screen):
					body_best=score;body=pile.id;break
	return chosen if chosen>=0 else body

static func snapshot(v,id:int)->Dictionary:
	if not idle_context(v) or v.selected_facility>=0 or not candidate(v,id):return {}
	var pile:Dictionary=v.sim.stock[id]
	var assigned:=0
	for worker:int in v.sim.players[v.seat].worker_ids:
		var a:Dictionary=v.sim.people.get(worker,{})
		if not a.is_empty() and a.seat==v.seat and a.kind=="worker" and a.hp>0.0 and a.mode=="gather" and a.job==id:assigned+=1
	var edge:=.85
	if v.sim.map.stock_mask.has(pile.pos):
		var center:Vector3=v.where(pile.pos)
		for tile:Vector2i in v.sim.map.stock_mask[pile.pos]:
			var delta:Vector3=v.where(tile)-center
			edge=maxf(edge,maxf(absf(delta.x),absf(delta.z))+.25)
	return {"id":id,"kind":int(pile.kind),"left":int(pile.left),"assigned":assigned,"pos":pile.pos,"edge":edge}

static func marker_visible(v,data:Dictionary)->bool:
	if data.is_empty():return false
	var center:Vector3=v.where(data.pos)
	var edge:float=data.edge
	# All lattice cells whose physical domain might touch a bracket are
	# checked, including the safety margin around every corner. A whole
	# bounding-square guard is deliberately more conservative than the
	# thin strokes, so no unshaded marker fragment enters current fog.
	var margin:float=v.CELL*1.05
	var search:int=ceili((edge+margin)/v.CELL*2.)+1
	for q:Vector2i in v.sim.map.area(data.pos,search):
		var delta:Vector3=v.where(q)-center
		if absf(delta.x)>edge+margin or absf(delta.z)>edge+margin:continue
		if not v.visible_now(q) or not v.sim._visible(v.seat,q):return false
	return true


## Active gathering uses the visible photographed pine geometry, not an
## enlarged screen rectangle. Existing exact ground hits always win.
static func canopy_gather_pick(v,cell:Vector2i,ground:Vector3,ray:Vector3)->int:
	if not enabled(v) or not v.visible_now(cell):return -1
	var has_worker:=false
	for id:int in v.picked_units():
		var actor:Dictionary=v.sim._actor(v.seat,id,true)
		if not actor.is_empty() and actor.cargo==0 and actor.mode!="build":
			has_worker=true;break
	if not has_worker:return -1
	var nearest:=INF
	var chosen:=-1
	var origin:=ground-ray*12.
	for pile:Dictionary in v.sim.stock:
		if pile.kind!=1 or v.sim.map.distance(cell-pile.pos)>7 or not candidate(v,pile.id):continue
		# Only the authored fully sight-authorized current pine mesh. Never
		# infer a target from remembered or fog-shaded fallback geometry.
		var full:=true
		for q:Vector2i in v.sim.map.stock_mask.get(pile.pos,[]):
			if not v.visible_now(q) or not v.sim._visible(v.seat,q):full=false;break
		if not full:continue
		for part:Node3D in v.resource_views[pile.id]:
			if not part is MeshInstance3D or not part.is_visible_in_tree() or not part.has_meta("belt_photo_mesh"):continue
			if part.mesh!=part.get_meta("belt_photo_mesh"):continue
			var hit:=opaque_tree_ray_distance(part,origin,ground)
			if hit<nearest:
				nearest=hit;chosen=pile.id
	return chosen

static func opaque_tree_ray_distance(part:MeshInstance3D,origin:Vector3,end:Vector3)->float:
	var a:=part.to_local(origin)
	var b:=part.to_local(end)
	if part.mesh==null or part.mesh.get_aabb().intersects_segment(a,b)==null:return INF
	var direction:=(b-a).normalized()
	var nearest:=INF
	for surface:int in part.mesh.get_surface_count():
		if part.mesh.surface_get_primitive_type(surface)!=Mesh.PRIMITIVE_TRIANGLES:continue
		var arrays:Array=part.mesh.surface_get_arrays(surface)
		var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX]!=null else PackedInt32Array()
		var uv:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV] if arrays[Mesh.ARRAY_TEX_UV]!=null else PackedVector2Array()
		var mat:=part.get_active_material(surface) as StandardMaterial3D
		if mat==null:continue
		var alpha:Image
		if mat.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED:
			if mat.transparency!=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR or mat.albedo_texture==null or uv.size()!=vertices.size():continue
			alpha=mat.albedo_texture.get_image()
			if alpha==null or alpha.is_empty():continue
			if alpha.is_compressed():alpha.decompress()
		var count:=indices.size() if not indices.is_empty() else vertices.size()
		for tri:int in range(0,count-2,3):
			var i:=indices[tri] if not indices.is_empty() else tri
			var j:=indices[tri+1] if not indices.is_empty() else tri+1
			var k:=indices[tri+2] if not indices.is_empty() else tri+2
			var hit:Variant=Geometry3D.ray_intersects_triangle(a,direction,vertices[i],vertices[j],vertices[k])
			if hit==null:continue
			var local:Vector3=hit
			if local.distance_squared_to(a)>b.distance_squared_to(a)+.0001:continue
			var distance:=origin.distance_to(part.to_global(local))
			if distance>=nearest:continue
			if alpha!=null:
				var bary:=Geometry3D.get_triangle_barycentric_coords(local,vertices[i],vertices[j],vertices[k])
				var t:=uv[i]*bary.x+uv[j]*bary.y+uv[k]*bary.z
				t=Vector2(t.x*mat.uv1_scale.x+mat.uv1_offset.x,t.y*mat.uv1_scale.y+mat.uv1_offset.y)
				t=Vector2(fposmod(t.x,1.),fposmod(t.y,1.)) if mat.texture_repeat else t.clamp(Vector2.ZERO,Vector2.ONE)
				var x:=clampi(floori(t.x*alpha.get_width()),0,alpha.get_width()-1)
				var y:=clampi(floori(t.y*alpha.get_height()),0,alpha.get_height()-1)
				if alpha.get_pixel(x,y).a*mat.albedo_color.a<mat.alpha_scissor_threshold:continue
			nearest=distance
	return nearest
