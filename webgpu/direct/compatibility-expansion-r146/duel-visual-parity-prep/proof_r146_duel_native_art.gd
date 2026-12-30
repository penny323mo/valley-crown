extends SceneTree
## One external real native route opening: exact ground/court/keep bindings,
## not a raster or synthetic input. No model/AI/treasury mutations.
const Scope=preload("res://frontier_r62_duel_art_scope.gd")
var failures:Array=[]
func _initialize():call_deferred("run")
func run():
	root.size=Vector2i(1168,540)
	if change_scene_to_file("res://frontier_r62_duel_art_view.tscn")!=OK:
		print("R146_ACTUAL "+JSON.stringify({"pass":false,"failure":"actual native scene request"}));quit(1);return
	await scene_changed
	var v=current_scene
	for i:int in 3:await process_frame
	if not Scope.scene(v) or not v.title_active or not v.start_lab(2,true) or not Scope.active_view(v):
		print("R146_ACTUAL "+JSON.stringify({"pass":false,"failure":"actual two-player opening"}));quit(1);return
	v.set_process(false)
	var g=v.sim
	var pose:Transform3D=v.camera.global_transform
	var native_mesh:Mesh=v.world.find_child("ContinuousLandscape",true,false).mesh
	var prior_material:Material=v.world.find_child("ContinuousLandscape",true,false).material_override
	var old:MeshInstance3D=v.keep_views[0].get_node("LicensedCompleteCastle")
	var query:Mesh=old.mesh
	var query_pose:Transform3D=old.global_transform
	var old_paving:MeshInstance3D=v.keep_views[0].get_node("OccupiedPaving")
	var paving_mesh:Mesh=old_paving.mesh
	# One ordinary refresh (no simulation step) proves the renderer-only
	# retirement remains under same native scope, not transient UI state.
	v.refresh(0.)
	var ground:Dictionary=v.duel_product_materials.receipt(v)
	var court:Dictionary=v.r146_court.receipt(v,Scope.active_view(v))
	var keep:Dictionary=v.duel_detailed_keep.receipt(v)
	var light:Dictionary=v._r146_light_current_lighting_receipt()
	if not ground.actual_ground_bound or not ground.actual_ground_normals_bound or ground.ground_sizes!=[2048,2048] or ground.ground_normal_sizes!=[2048,2048]:failures.append("actual genuine original 2K ground")
	if court.actual_current_retired_paving.size()!=1 or not court.actual_current_retired_paving[0].actual_legacy_square_hidden or court.actual_current_retired_paving[0].actual_occupied_cells!=81 or old_paving.visible or old_paving.mesh!=paving_mesh:failures.append("exact current uploaded 81-cell natural court retirement")
	if not keep.actual_visible_detail or not keep.original_query_retained or keep.source_triangles!=15600 or keep.old_query_triangles!=8570 or keep.actual_materials.size()!=4 or old.mesh!=query or old.global_transform!=query_pose:failures.append("real authored native keep retained query and 2K roles")
	if v.camera.global_transform!=pose or v.world.find_child("ContinuousLandscape",true,false).mesh!=native_mesh or v.world.find_child("ContinuousLandscape",true,false).material_override!=prior_material or v.product_landscape.material.shader.code.sha256_text()!="dcab65361a6632d0fa44689926088885c8caf6ebbd16a9608eb1ba4202fd409b":failures.append("same native mesh/camera/material instance, exact new shader")
	if not Scope.controller(g,v.bots) or g.map.width!=197 or g.map.hex or g.players.size()!=2 or v.sight_now.size()!=38809:failures.append("exact native model/AI/fog")
	var homes:Array=[]
	for p:Dictionary in g.players:
		var totals:Array=[0,0,0]
		for s:Dictionary in g.map.seats[p.seat].resources:totals[s.kind]+=s.amount
		homes.append({"seat":p.seat,"totals":totals,"actual_native_visible":g._visible(0,p.keep),"actual_view_visible":v.visible_now(p.keep)})
		if totals!=[660,840,240] or g._visible(0,p.keep)!=v.visible_now(p.keep):failures.append("native home total or fog")
	print("R146_ACTUAL "+JSON.stringify({"schema":"vc-r146-native-two-art-closure/1","pass":failures.is_empty(),"actual_ground":ground,"actual_court":court,"actual_keep":keep,"actual_lighting_optional":light,"actual_camera":v.r87_tactical_camera_receipt,"actual_model":g.open_identity,"same_query":old.mesh==query and old.global_transform==query_pose,"same_paving_body":old_paving.mesh==paving_mesh,"actual_visible_old_paving":old_paving.visible,"homes":homes,"failure":failures,"actual_raster":false,"physical_touch":false,"public":false}))
	quit(0 if failures.is_empty() else 1)
