extends "res://frontier_r78_native_detailed_keep.gd"
## Exact same actual authored donor and old native query volume. Six hex
## needs a conservative whole-old-volume projected cell test, not the
## prior square-only dense sample. Keep original if any cell is uncertain.
const ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
func _current_own_keep(v)->bool:
	if not ParallelScope.active_view(v) or v.seat!=0 or v.staff_overview or not v.sim.map.hex or v.sim.players[v.seat].hp<=0.:return false
	var cells:Array=v.sim.civic_keep_footprint(v.seat)
	if cells.size()!=60 or not cells.all(func(c):return _current_cell(v,c)):return false
	if not v.keep_views.has(v.seat):return false
	var holder:Node3D=v.keep_views[v.seat]
	var old:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
	if not is_instance_valid(old) or not _actual_old_mesh(old.mesh) or old.mesh.get_aabb().position.distance_to(OLD_BOUNDS.position)>.0001 or old.mesh.get_aabb().size.distance_to(OLD_BOUNDS.size)>.0001:return false
	# World AABB encloses all transformed corners of exact old query-local
	# box; donor must fit this old box as well, via inherited actual fit.
	var bounds:AABB=old.global_transform*OLD_BOUNDS
	var lo:=Vector2(bounds.position.x,bounds.position.z)
	var hi:=Vector2(bounds.end.x,bounds.end.z)
	var home:Vector2i=v.sim.players[v.seat].keep
	var world_center:Vector3=v.where(home)
	# Axial Voronoi cells have circumradius cell/sqrt(3). Any cell touching
	# the enclosing rectangle has its center within this radius; conservative
	# circle overlap over-admits cells to the CHECK, never to the model.
	var radius:float=v.CELL/sqrt(3.)+.002
	var origin:=Vector2(world_center.x,world_center.z)
	var farthest:float=maxf(maxf(lo.distance_to(origin),hi.distance_to(origin)),maxf(Vector2(lo.x,hi.y).distance_to(origin),Vector2(hi.x,lo.y).distance_to(origin)))
	var reach:int=ceili(farthest/(.5*v.CELL))+3
	if reach>15:return false
	for cell:Vector2i in v.sim.map.area(home,reach):
		var w:Vector3=v.where(cell)
		var p:=Vector2(w.x,w.z)
		var nearest:=Vector2(clampf(p.x,lo.x,hi.x),clampf(p.y,lo.y,hi.y))
		if p.distance_to(nearest)<=radius and (cell not in cells or not _current_cell(v,cell)):return false
	return true
func _bind_curtain(_holder:Node3D,_diffuse:Texture2D,_normal:Texture2D,_arm:Texture2D)->void:
	# No claim inherited square curtain geometry fits the current six keep.
	curtain_reason="unmodified six native curtain"
func current_visible_detail(v)->bool:
	return ParallelScope.active_view(v) and v.sim.get_instance_id()==model_id and is_instance_valid(original) and is_instance_valid(donor) and donor.is_visible_in_tree() and original.is_visible_in_tree() and original.mesh==original_mesh and original.global_transform.is_equal_approx(original_pose) and original.layers==0 and original.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and _current_own_keep(v)
