extends SceneTree
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Precinct=preload("res://frontier_stronghold_precinct.gd")
var failures:Array[String]=[]
var evidence:Dictionary={"scope":"actual native current own castle material UV density, same authoritative mesh/query/footprint; no raster/phone/deploy claim"}
var v
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	evidence.merge({"schema":"vc-r93-castle-uv-binding/1","pass":failures.is_empty(),"failures":failures,"browser":false,"raster":false,"phone":false,"public":false})
	print("R93_NATIVE_CASTLE_UV_PROOF "+JSON.stringify(evidence))
	if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
	quit(0 if failures.is_empty() else 1)
func state()->Dictionary:
	return {"people":v.sim.people.duplicate(true),"stock":v.sim.stock.duplicate(true),"sites":v.sim.sites.duplicate(true),"bank":v.sim.bank(v.seat).duplicate(),"keep":v.sim.civic_keep_footprint(v.seat).duplicate(),"tick":v.sim.ticks}
func refresh_still():
	var before:=state()
	v.refresh(0.)
	check(state()==before,"native material refresh does not mutate game state")
func query(m:MeshInstance3D)->Dictionary:
	var cell:Vector2i=v.sim.players[v.seat].keep
	var ground:Vector3=v.where(cell)
	var ray:Vector3=-v.camera.global_transform.basis.z
	return {"hit":v.stronghold_at(cell,ground,ray),"precinct":Precinct.ray_hit(v.keep_views[v.seat],ground,ray),"mesh":m.mesh.get_instance_id(),"transform":str(m.global_transform),"layers":m.layers}
func run():
	v=Scene.instantiate();root.add_child(v);await process_frame
	if not check(v.start_lab(4,true),"actual 4P opening"):finish();return
	v.set_process(false)
	if not check(Scope.active_view(v),"exact current native R50 scope"):finish();return
	refresh_still()
	var old:MeshInstance3D=v.keep_views[v.seat].get_node("LicensedCompleteCastle")
	var q0:=query(old)
	var keep_before:Dictionary=v.r78_detailed_keep_receipt()
	if not check(keep_before.actual_visible_detail and keep_before.original_visible_query_body_retained and q0.layers==0,"actual native donor and original query admission"):finish();return
	var holder:Node3D=v.r78_detailed_keep.donor
	var meshes:Dictionary={}
	for node:MeshInstance3D in holder.find_children("*","MeshInstance3D",true,false):
		meshes[node.name]={"mesh":node.mesh,"transform":node.global_transform,"material":node.get_active_material(0)}
	v.sim.advance_ticks(26)
	var readback:Dictionary={}
	for i:int in range(12):
		await process_frame
		refresh_still()
		readback=v.r82_native_architecture.receipt(v)
		if readback.current_onscreen_castle_roles.size()==3 or not readback.current_onscreen_errors.is_empty():break
	evidence["actual_architecture"]=readback
	if not check(readback.get("current_onscreen_castle_roles",[]).size()==3 and readback.get("current_onscreen_errors",[]).is_empty(),"exact three current dressed/wood source material bindings"):finish();return
	var seen:Dictionary={}
	for row:Dictionary in readback.current_onscreen_castle_roles:
		var expected:float=.20 if row.role=="dressed_l1" else .18
		var key:String=row.role+":"+str(row.triangles)
		seen[key]=true
		check(row.r93_actual_material_uv_scale_verified and is_equal_approx(row.uv_scale[0],expected) and is_equal_approx(row.uv_scale[1],expected) and is_equal_approx(row.native_uv_repeats_after,row.native_uv_repeats_before*expected),"actual same imported mesh measured and actual UV1 override "+key)
		check(row.diffuse_pixels==2048 and row.normal_pixels==1024 and row.arm_pixels==1024 and row.estimated_logical_photo_tile_pixels_after>row.estimated_logical_photo_tile_pixels_before*4.9,"existing original 2K and real 1K aux unchanged; projected feature scale increased "+key)
		check(row.diffuse_sha256==("63cc2220ed9e72c8dda620474c10fc26657552c5309c77c114b5ac725edfb902" if row.role=="dressed_l1" else "90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413"),"genuine photo source pin "+key)
	check(seen.has("dressed_l1:6702") and seen.has("wood_l1:48") and seen.has("wood_l1:180"),"all exact authored roles")
	for node:MeshInstance3D in holder.find_children("*","MeshInstance3D",true,false):
		var original:Dictionary=meshes[node.name]
		check(node.mesh==original.mesh and node.global_transform==original.transform,"old native donor geometry and transform "+str(node.name))
		var src:=node.mesh.surface_get_material(0) as StandardMaterial3D
		if src.resource_name not in ["dressed_l1","wood_l1"]:check(node.get_active_material(0)==original.material,"unchanged unrelated surface "+src.resource_name)
	check(query(old)==q0 and v.r78_detailed_keep_receipt().original_visible_query_body_retained,"original castle native query and collider presentation retained")
	evidence["original_query"]=q0;evidence["actual_source_triangles"]=v.r78_detailed_keep_receipt().source_triangles
	finish()
