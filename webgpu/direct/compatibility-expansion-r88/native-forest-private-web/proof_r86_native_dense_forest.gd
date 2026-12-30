extends SceneTree
## Future distinct private pilot native binding proof, never shipped.
## Actual raster comparison remains separate; no source-only quality claim.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
var failures:Array[String]=[]
var v
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish(observed:Dictionary):
	observed.merge({"schema":"vc-r86-native-dense-forest-pilot-proof/1","pass":failures.is_empty(),"failures":failures,"actual_raster":false,"browser":false,"phone":false,"quality_admitted":false})
	print("R86_NATIVE_DENSE_FOREST_PILOT_PROOF "+JSON.stringify(observed))
	if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
	quit(0 if failures.is_empty() else 1)
func run():
	v=Scene.instantiate();root.add_child(v);await process_frame
	if not check(v.start_lab(4,true),"actual private native battle"):finish({});return
	v.set_process(false)
	var mask:Dictionary=v.sim.map.stock_mask.duplicate(true)
	var people:Dictionary=v.sim.people.duplicate(true)
	var bank:Array=v.sim.bank(v.seat).duplicate()
	var stock:Array=v.sim.stock.duplicate(true)
	v.refresh(0.)
	var env:Dictionary=v.r82_native_environment_receipt()
	check(env.native_authored_forest_pilot_enabled and not env.native_authored_forest_admitted,"distinct non-admitted private pilot")
	check(env.actual_normal_maps_bound and v.r70_native_hd_receipt().native_ground_actual_bound,"existing native terrain maps retained")
	check(env.actual_active_grove_count>=1 and env.actual_active_grove_count<=4 and env.actual_leaf_mip_textures_bound,"actual authored pilot grove and coverage mip textures")
	for row:Dictionary in env.actual_current_groves:
		check(row.triangles==10748 and row.surface_count==4 and row.trees==3 and row.species==["spruce","spruce","beech"],"actual authored source species geometry")
	var e=v.r82_environment
	var material_rows:Array=[]
	for id:int in e.installed:
		var row:Dictionary=e.installed[id]
		if row.piece.mesh!=row.mesh:continue
		for slot:int in row.mesh.get_surface_count():
			var m:=row.mesh.surface_get_material(slot) as StandardMaterial3D
			if m==null or m.resource_name not in ["spruce_needles_lod2","beech_leaves_lod2"]:continue
			var role:String="spruce" if m.resource_name=="spruce_needles_lod2" else "beech"
			var tex:Texture2D=e.leaf_textures.get(role)
			var actual:bool=tex!=null and m.albedo_texture==tex and m.alpha_scissor_threshold>=.3199 and m.alpha_scissor_threshold<=.3201 and m.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR and m.cull_mode==BaseMaterial3D.CULL_DISABLED
			check(actual,"actual genuine alpha coverage material binding")
			if actual:material_rows.append({"stock":id,"role":role,"pixels":tex.get_width(),"alpha_cutoff":m.alpha_scissor_threshold,"mip_levels":tex.get_image().get_mipmap_count()})
	check(material_rows.size()>=2 and material_rows.all(func(row):return row.pixels==512 and row.mip_levels==9),"actual imported material uses custom 512..1 mip chain")
	check(v.sim.map.stock_mask==mask and v.sim.stock==stock and v.sim.people==people and v.sim.bank(v.seat)==bank,"actual presentation does not change native model")
	finish({"environment":env,"materials":material_rows,"source_only_not_quality_admitted":true})
