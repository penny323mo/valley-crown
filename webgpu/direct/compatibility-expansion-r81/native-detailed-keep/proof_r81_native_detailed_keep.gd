extends SceneTree
## Future isolated actual native binding proof only, never part of product PCK.
const Precinct=preload("res://frontier_stronghold_precinct.gd")
const Scene=preload("res://frontier_r51_spacing_view.tscn")
var failures:Array[String]=[]
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish(payload:Dictionary):
	payload.merge({"schema":"vc-r81-native-detailed-keep-proof/1","pass":failures.is_empty(),"failures":failures,"actual_raster_verified":false,"browser":false,"physical_phone":false,"public":false})
	print("R81_NATIVE_DETAILED_KEEP_PROOF "+JSON.stringify(payload));quit(0 if failures.is_empty() else 1)
func run():
	var v=Scene.instantiate();root.add_child(v);await process_frame
	if not check(v.start_lab(4,true),"actual private 4P battle starts"):finish({});return
	v.set_process(false)
	var occupied:Array=v.sim.civic_keep_footprint(v.seat).duplicate(true)
	var bank:Array=v.sim.bank(v.seat).duplicate(true)
	var actors:Dictionary=v.sim.people.duplicate(true)
	var models:int=v.keep_views.size()
	var original:MeshInstance3D=v.keep_views[v.seat].get_node("LicensedCompleteCastle")
	var mesh:Mesh=original.mesh;var pose:Transform3D=original.global_transform
	var cell:Vector2i=v.sim.players[v.seat].keep
	var ground:Vector3=v.where(cell)
	var ray:Vector3=-v.camera.global_transform.basis.z
	var before:int=v.stronghold_at(cell,ground,ray)
	var before_hit:bool=Precinct.ray_hit(v.keep_views[v.seat],ground,ray)
	v.refresh(0.)
	var receipt:Dictionary=v.r78_detailed_keep_receipt()
	var art=v.r78_detailed_keep
	if not check(receipt.actual_visible_detail,"actual current detailed mesh visible: "+str(receipt.binding_error)):finish({"binding":receipt});return
	check(receipt.source_triangles==15600 and receipt.old_query_triangles==8570 and receipt.actual_mesh_roles.size()==6 and receipt.actual_mesh_roles.stone_l1==7232,"actual authored triangles and six material roles")
	check(receipt.native_2k_structural_slots.size()==1 and receipt.native_2k_structural_slots[0].diffuse_pixels==2048 and receipt.native_2k_structural_slots[0].normal_pixels==1024,"actual original source maps bound to structural stone only")
	check(receipt.original_visible_query_body_retained and original.mesh==mesh and original.global_transform==pose and original.layers==0 and art.donor.get_parent()==original,"original query geometry remains, old draw disabled")
	check(before==v.seat and v.stronghold_at(cell,ground,ray)==before and Precinct.ray_hit(v.keep_views[v.seat],ground,ray)==before_hit,"actual original native click query identical")
	check(v.sim.civic_keep_footprint(v.seat)==occupied and v.sim.bank(v.seat)==bank and v.sim.people==actors and v.keep_views.size()==models,"no authority entity/footprint/resources changed")
	var old_hd:Dictionary=v.r70_native_hd_receipt()
	check(old_hd.actual_own_warden_structural_slots.is_empty() and not old_hd.old_query_structural_slots_not_rendered.is_empty() and old_hd.native_ground_actual_bound,"old hidden texture receipt not misreported; ground still actual 2K")
	check(art.donor.find_children("*","CollisionObject3D",true,false).is_empty(),"no presentation collision/query entity")
	finish({"binding":receipt,"native_query_before":before,"native_query_after":v.stronghold_at(cell,ground,ray),"native_footprint_cells":occupied.size(),"native_keep_nodes":models,"source_fixture_only":true})
