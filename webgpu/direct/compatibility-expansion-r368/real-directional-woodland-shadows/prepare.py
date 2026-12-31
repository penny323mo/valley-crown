from pathlib import Path
import hashlib, json, difflib
out=Path('vc-r368-woodland-composition-prep')
base=Path('vc-r361-integrated-private-source/project')
name='frontier_r293_six_woodland.gd'
old=(base/name).read_text()
def sha(b):return hashlib.sha256(b).hexdigest()
def rep(s,a,b):
 assert s.count(a)==1,a[:150]
 return s.replace(a,b,1)
s=old
s=rep(s,'const R353_TREE_TRIANGLES:=5708', '''const R353_TREE_TRIANGLES:=5708
# R368: actual authored crown/trunk casts from the original native sun.
# Project the full transformed AABB conservatively into currently visible
# neighbouring ground. No art quad, texture, extra collider or fake shadow.
# Extra world margin accounts for receiver height/filtering; actual GPU
# shadow coverage and iPhone cost remain unverified until a real raster.
const R368_SHADOW_MARGIN_M:=1.70
const R368_RECEIVER_BELOW_GROUND_M:=.35
const R368_MAX_SHADOW_CELLS:=256
const R368_SHADOW_LIGHT_ROTATION:=Vector3(-47.,40.,0.)''')
s=rep(s,'# No shadows leaking beyond legal stock or into hidden cells.\n\t\t\t\tmi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF', '''# No caster until a mature grove passes the complete
				# conservative R368 current-visible projection guard.
				mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF''')
s=rep(s,'"r357_provisional_materials":provisional_materials}', '''"r357_provisional_materials":provisional_materials,"r368_union":union,"r368_shadow_cells":[],"r368_shadow_ray":Vector3.ZERO,"r368_shadow_materials":[],"r368_shadow_on":false}''')
insert='''# Current terrain is the exact native flat R218 plane. The shadow's swept
# XZ envelope includes ALL source AABB corners and heights down to the
# ground, then pads the receiver/filter boundary. A real shadow can extend
# beyond tree stock onto already-current visible ground, but never into a
# hidden cell, outside world bounds or any newly claimed resource footprint.
func _r368_shadow_projection_cells(v,p:Dictionary,row:Dictionary,ray:Vector3)->Array[Vector2i]:
	var result:Array[Vector2i]=[]
	var b:AABB=row.r368_union
	if ray.y>=-.30 or b.size.y<=0. or b.end.y>row.old_height+.001:return result
	var metres:=Vector2(ray.x,ray.z)/(-ray.y)*(maxf(0.,b.end.y)+R368_RECEIVER_BELOW_GROUND_M)
	var lo:=Vector2(b.position.x,b.position.z)+Vector2(minf(0.,metres.x),minf(0.,metres.y))-Vector2.ONE*R368_SHADOW_MARGIN_M
	var hi:=Vector2(b.end.x,b.end.z)+Vector2(maxf(0.,metres.x),maxf(0.,metres.y))+Vector2.ONE*R368_SHADOW_MARGIN_M
	var origin:Vector3=v.where(p.pos)
	var low:=Vector2i(2147483647,2147483647);var high:=Vector2i(-2147483647,-2147483647)
	for q:Vector2 in [lo,Vector2(lo.x,hi.y),hi,Vector2(hi.x,lo.y)]:
		var c:Vector2i=v.cell_at(origin+Vector3(q.x,0.,q.y))
		low=Vector2i(mini(low.x,c.x),mini(low.y,c.y));high=Vector2i(maxi(high.x,c.x),maxi(high.y,c.y))
	# Candidate bound intentionally larger than exact footprint. The
	# native hex and rectangle overlap test below over-admits cell edges.
	low-=Vector2i.ONE*2;high+=Vector2i.ONE*2
	if (high.x-low.x+1)*(high.y-low.y+1)>900:return result
	var tile:Array[Vector2]=Occupancy.vertices(v.sim.map)
	var cover:Array[Vector2]=[lo,Vector2(hi.x,lo.y),hi,Vector2(lo.x,hi.y)]
	for y:int in range(low.y,high.y+1):
		for x:int in range(low.x,high.x+1):
			var c:=Vector2i(x,y);var w:Vector3=v.where(c)-origin
			var cell_poly:Array[Vector2]=[]
			for corner:Vector2 in tile:cell_poly.append(Vector2(w.x,w.z)+corner)
			if not Occupancy.convex_overlap(cover,cell_poly):continue
			if v.sim.map.distance(c)>=v.sim.map.radius:return []
			result.append(c)
			if result.size()>R368_MAX_SHADOW_CELLS:return []
	return result

func _r368_shadow_mode(row:Dictionary,on:bool):
	var desired:=GeometryInstance3D.SHADOW_CASTING_SETTING_ON if on else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for node:MeshInstance3D in row.nodes:
		if is_instance_valid(node) and node.cast_shadow!=desired:node.cast_shadow=desired
	row.r368_shadow_on=on

# Called every refresh AFTER the existing stock/current-visibility guard.
# No expensive source texture reload; cache immutable geometry and exact
# native sun vector, revalidate current native cells each refresh. On fog,
# changed light/material/pose or provisional source, go OFF immediately.
func _r368_update_native_shadow(v,id:int,row:Dictionary):
	if row.get("r357_early",false) or not row.get("r353_dense",false) or not r338_beech.ready:
		_r368_shadow_mode(row,false);return
	var sun:DirectionalLight3D=v.r142_light_sun
	if not is_instance_valid(sun) or sun.get_parent()!=v.world or v.r142_light_light_model!=v.sim.get_instance_id() or not sun.shadow_enabled or not sun.rotation_degrees.is_equal_approx(R368_SHADOW_LIGHT_ROTATION) or (sun.light_cull_mask & int(row.layers))==0:
		_r368_shadow_mode(row,false);return
	var ray:Vector3=-sun.global_transform.basis.z.normalized()
	if ray.y>=-.30 or row.nodes.size()!=R353_DENSE_TREES*3 or row.r348_planned_local_poses.size()!=row.nodes.size():
		_r368_shadow_mode(row,false);return
	# Authenticate every live mature material/pose once, then independently
	# ensure the same exact cached identities and pose stay on every frame.
	if row.r368_shadow_materials.is_empty():
		var bound:Array[Material]=[]
		for node:MeshInstance3D in row.nodes:
			if not is_instance_valid(node):_r368_shadow_mode(row,false);return
			var got:Dictionary=r338_beech.current(self,node,0)
			if not got.get("actual_albedo_bound",false) or not got.get("r338_actual_same_mesh_and_source_vertices",false):
				_r368_shadow_mode(row,false);return
			bound.append(node.get_active_material(0))
		row.r368_shadow_materials=bound
	for i:int in row.nodes.size():
		var node:MeshInstance3D=row.nodes[i]
		if not is_instance_valid(node) or not node.is_visible_in_tree() or node.layers!=row.layers or node.mesh!=species.beech.rows[posmod(i,3)].mesh or node.get_active_material(0)!=row.r368_shadow_materials[i] or not node.transform.is_equal_approx(row.r348_planned_local_poses[i]):
			_r368_shadow_mode(row,false);return
	if not ray.is_equal_approx(row.r368_shadow_ray):
		row.r368_shadow_ray=ray
		row.r368_shadow_cells=_r368_shadow_projection_cells(v,v.sim.stock[id],row,ray)
	if row.r368_shadow_cells.is_empty():
		_r368_shadow_mode(row,false);return
	for cell:Vector2i in row.r368_shadow_cells:
		if not _current(v,cell):
			_r368_shadow_mode(row,false);return
	_r368_shadow_mode(row,true)

func _r368_shadow_receipt(v,row:Dictionary)->Dictionary:
	var actual:bool=row.get("r368_shadow_on",false)
	var cells:Array=row.get("r368_shadow_cells",[])
	if actual:
		actual=not cells.is_empty() and cells.all(func(c):return _current(v,c))
		for node:MeshInstance3D in row.nodes:
			if not is_instance_valid(node) or node.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_ON:actual=false;break
	return {"actual_mature_native_directional_caster_enabled":actual,"actual_current_conservative_projection_cells":cells.size() if actual else 0,"actual_source_shadow_node_count":row.nodes.size() if actual else 0,"world_receiver_margin_m":R368_SHADOW_MARGIN_M,"actual_real_shadow_raster_verified":false,"actual_geometry_or_native_footprint_changed":false,"original_low_resolution_normal_ceiling_retained":true}

'''
s=rep(s,'func refresh(v):',insert+'func refresh(v):')
s=rep(s,'if piece!=row.piece or piece==null or piece.mesh!=row.old_mesh or piece.layers!=0:_r293_restore(id)\n\t# The actual R330', '''if piece!=row.piece or piece==null or piece.mesh!=row.old_mesh or piece.layers!=0:
			_r293_restore(id)
		else:
			_r368_update_native_shadow(v,id,row)
	# The actual R330''')
s=rep(s,'rows.append({"stock":id,"r338_actual_finished_leaf_parts":', '''rows.append({"stock":id,"r368_native_directional_shadow":_r368_shadow_receipt(v,row),"r338_actual_finished_leaf_parts":''')
(out/name).write_text(s)
patch=''.join(difflib.unified_diff(old.splitlines(True),s.splitlines(True),'a/'+name,'b/'+name))
(out/'woodland-composition.patch').write_text(patch)
# Existing strict promotion/provisional receipts retain OFF; actual geometry
# fit, art identity, resource visibility, max trees/triangle caps unchanged.
assert s.count('n.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF')==old.count('n.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF')
assert s.count('node.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF')==old.count('node.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF')
assert s.count('piece.layers=0;holder.show()')==old.count('piece.layers=0;holder.show()')
assert s.count('not mask.all(func(c):return _current(v,c))')==old.count('not mask.all(func(c):return _current(v,c))')
assert s.count('not _r293_fit(v,p,tr)')==old.count('not _r293_fit(v,p,tr)')
report={'schema':'vc-r368-native-six-mature-current-directional-woodland-source-only/1','base':str(base),'files':[{'path':name,'before_sha256':sha(old.encode()),'after_sha256':sha(s.encode()),'bytes':len(s.encode())}],'patch_sha256':sha(patch.encode()),'no_new_raw':True,'no_new_mesh':True,'native_geometry_and_footprints_unchanged':True,'native_visibility_unchanged':True,'existing_directional_light_reused':True,'source_only':True,'actual_parser':False,'actual_import':False,'actual_runtime':False,'actual_raster':False,'phone_verified':False,'static_guards_preserved':True,'shadow_casters_max_source_triangles':5708*5*2,'limitations':'Actual GPU shadow silhouette/filter/cost unverified. Only fully-qualified mature five-tree groups, existing exact current-visible stock and all cells intersecting conservative padded swept native source AABB projection, actual original sun, same source materials. If any current cell absent, OFF. No new shadow mesh or fake texture.'}
(out/'source-receipt.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
