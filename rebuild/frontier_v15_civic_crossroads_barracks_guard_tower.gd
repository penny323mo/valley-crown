extends RefCounted
## Visual-only paid Civic barracks guard tower, with exact reversible original
## signal cote and current-owned full footprint authorization.
const Court=preload("res://frontier_realm_town_court.gd")
const Budget=preload("res://frontier_realm_town_budget.gd")
const Fit=preload("res://frontier_v14_civic_tall_warden_v2.gd")
const Finish=preload("res://frontier_v9_pocket_architecture.gd")
const Occ=preload("res://frontier_team_role_occupancy.gd")
const Model=preload("res://frontier_v15_civic_crossroads_match.gd")
const Arch=preload("res://frontier_compact_production_architecture.gd")
const NODE="CivicBarracksGuardTower"
static var shared_mesh:ArrayMesh
var records:Dictionary={}
var failed_holders:Dictionary={}
var last_failure:=""
static func prepare()->bool:
	if shared_mesh!=null:return true
	var src:=Court.source_mesh()
	if src==null or src.get_surface_count()!=23:return false
	var lods:=Budget.exact_lods(src)
	if lods.size()!=23:return false
	for i:int in range(11,15):
		var a:Array=src.surface_get_arrays(i)
		var mat:=src.surface_get_material(i)
		if mat==null or mat.resource_name!=Court.MATERIALS[i] or a[Mesh.ARRAY_INDEX].size()!=Court.TRIANGLES[i]*3:return false
	var rows:Array=Fit.fit_group(src,[11,12,13,14],PI,Vector3(.93,2.46,.95),Vector3(-.79,0.,-.035),"barracks-guard-tower",lods)
	if rows.size()!=4:return false
	var out:=ArrayMesh.new();var tris:=0
	for row:Dictionary in rows:
		var m:=Finish.role_finish(row.source,row.role) as StandardMaterial3D
		if m==null:return false
		if row.role in ["Castle_Stone","Castle_Dark"]:m.normal_scale=.18
		elif row.role=="Roof_Slate":m.normal_scale=.25
		var a:Array=row.arrays
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		out.surface_set_material(out.get_surface_count()-1,m)
		tris+=int(a[Mesh.ARRAY_INDEX].size()/3)
	if tris!=416 or out.get_surface_count()!=4 or absf(out.get_aabb().end.y-2.46)>.001:return false
	shared_mesh=out;return true
func scope(v)->bool:
	return v.civic_ready and v._lab_scope() and v.lab_wide and not v.staff_overview and not v.title_active and preload("res://frontier_v19_civic_crossroads_product_geometry_scope.gd").exact(v.sim) and v.sim.players.size() in [2,4,6]
func eligible(v,site:Dictionary,h:Node3D)->bool:
	if site.kind!="barracks" or site.owner!=v.seat or not site.done or site.get("hp",0.)<=0. or site.get("ruined",false) or not h.is_visible_in_tree():return false
	var cells:Array=v.sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
	return not cells.is_empty() and cells.all(func(c):return v.civic_current(c))
func fit(v,site:Dictionary,node:MeshInstance3D)->bool:
	var map:RefCounted=v.sim.map;var occupied:Array=v.sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
	var outside:Array=[];var tile:=Occ.vertices(map)
	for c:Vector2i in map.area(site.pos,5):
		if c in occupied:continue
		var at:Vector3=v.where(c);var point:=Vector2(at.x,at.z);var poly:Array[Vector2]=[]
		for corner:Vector2 in tile:poly.append(corner+point)
		var rect:=Rect2(poly[0],Vector2.ZERO)
		for corner:Vector2 in poly:rect=rect.expand(corner)
		outside.append([poly,rect])
	var faces:=node.mesh.get_faces()
	for i:int in range(0,faces.size(),3):
		var tri:Array[Vector2]=[]
		for j:int in 3:
			var p:=node.to_global(faces[i+j]);var q:=Vector2(p.x,p.z)
			if not v.cell_at(Vector3(p.x,0.,p.z)) in occupied:return false
			tri.append(q)
		var r:=Rect2(tri[0],Vector2.ZERO).expand(tri[1]).expand(tri[2]).grow(.0001)
		for row:Array in outside:
			if r.intersects(row[1],true) and Occ.convex_overlap(tri,row[0]):return false
	return true
func bind(v,id:int,h:Node3D,site:Dictionary)->Dictionary:
	if not eligible(v,site,h) or not v.facilities.has(id) or v.facilities[id].model!=h or h.get_parent()!=v.world or not h.global_position.is_equal_approx(v.where(site.pos)) or not bool(h.get_meta("compact_architecture_paid_footprint",false)) or h.get_meta("compact_architecture_role","")!="barracks" or not bool(h.get_meta("compact_architecture_refined",false)) or int(h.get_meta("compact_architecture_turn",-1))!=Arch.heading(v.sim.map,v.sim.players[site.owner],false) or h.has_node(NODE) or not h.scale.is_equal_approx(Vector3.ONE*h.scale.x) or h.scale.x<.9 or h.scale.x>1.11:
		last_failure="exact paid hierarchy identity failed";return {}
	var old:=h.get_node_or_null("FittedSignalCote/BarracksSignalCote") as MeshInstance3D
	var hall:=h.get_node_or_null("AuthenticStoneDrillHall") as MeshInstance3D
	var portal:=h.get_node_or_null("AuthenticStoneGuardPortal") as MeshInstance3D
	if old==null or old.mesh==null or hall==null or hall.mesh==null or portal==null or portal.mesh==null or not prepare():
		last_failure="exact paid source hierarchy or licensed source failed";return {}
	var n:=MeshInstance3D.new();n.name=NODE;n.mesh=shared_mesh;n.scale=Vector3.ONE/h.scale.x;n.hide()
	n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;h.add_child(n)
	if not fit(v,site,n):n.free();last_failure="new actual projected triangle outside paid cell";return {}
	var r:Dictionary={"holder":h,"node":n,"old":old,"old_visible":old.visible,"old_shadow":old.cast_shadow,"active":false}
	if h.has_meta("production_body_meshes"):h.remove_meta("production_body_meshes")
	return r
func switch(r:Dictionary,on:bool):
	if not is_instance_valid(r.node) or not is_instance_valid(r.old):return
	if bool(r.active)==on:return
	r.old.visible=not on and r.old_visible
	r.old.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if on else r.old_shadow
	r.node.visible=on;r.node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON if on else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	r.active=on
func remove(id:int):
	if not records.has(id):return
	var r:Dictionary=records[id]
	switch(r,false)
	if is_instance_valid(r.node):r.node.free()
	if is_instance_valid(r.holder) and r.holder.has_meta("production_body_meshes"):r.holder.remove_meta("production_body_meshes")
	records.erase(id)
func retire():
	for id:int in records.keys():remove(id)
	failed_holders.clear()
func present(v):
	if not scope(v):retire();return
	for id:int in records.keys():
		var r:Dictionary=records[id]
		if id<0 or id>=v.sim.sites.size() or not v.facilities.has(id) or not is_instance_valid(r.holder) or v.facilities[id].model!=r.holder:remove(id);continue
		switch(r,eligible(v,v.sim.sites[id],r.holder))
	for id:int in v.facilities:
		if records.has(id) or id<0 or id>=v.sim.sites.size():continue
		var h:Node3D=v.facilities[id].model
		if not is_instance_valid(h) or failed_holders.has(h.get_instance_id()):continue
		var site:Dictionary=v.sim.sites[id]
		if not eligible(v,site,h):continue
		var r:=bind(v,id,h,site)
		if not r.is_empty():records[id]=r;switch(r,true)
		else:failed_holders[h.get_instance_id()]=true
