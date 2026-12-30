extends SceneTree
## One external live native scene admission. No synthetic touch, economy,
## state grants or browser. Headless art binding only, not actual raster.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
var failures:Array=[]
func _initialize():call_deferred("run")
func run():
	root.size=Vector2i(1168,540)
	if change_scene_to_file("res://frontier_r46_parallel_fronts_view.tscn")!=OK:
		print("R142_ACTUAL "+JSON.stringify({"pass":false,"failure":"native scene unavailable"}));quit(1);return
	await scene_changed
	var v=current_scene
	for i:int in 3:await process_frame
	if not Scope.scene(v) or not v.title_active or not v.start_lab(6,true) or not Scope.active_view(v):
		print("R142_ACTUAL "+JSON.stringify({"pass":false,"failure":"actual native start not qualified"}));quit(1);return
	v.set_process(false)
	var g=v.sim
	var receipt:Dictionary=v.r142_ground.receipt(v)
	var keep:Dictionary=v.r142_keep.receipt(v)
	var light:Dictionary=v._r142_light_current_lighting_receipt()
	if not receipt.actual_bound or not receipt.actual_same_native_mesh_and_transform or receipt.actual_mask_dimensions!=[337,337] or receipt.actual_primary_routes!=18 or receipt.actual_diffuse_dimensions!=[2048,2048] or receipt.actual_normal_dimensions!=[2048,2048]:failures.append("actual six native 2K ground binding")
	if g.map.width!=337 or not g.map.hex or g.players.size()!=6 or not Scope.controller(g,v.bots) or v.sight_now.size()!=113569:failures.append("actual native model/fog/controller")
	var homes:Array=[];var neutral:Array=[]
	for p:Dictionary in g.players:
		var totals:Array=[0,0,0]
		for n:Dictionary in g.map.seats[p.seat].resources:totals[n.kind]+=n.amount
		homes.append({"seat":p.seat,"totals":totals,"native_visible":g._visible(0,p.keep),"view_visible":v.visible_now(p.keep)})
		if totals!=[660,840,240] or g._visible(0,p.keep)!=v.visible_now(p.keep):failures.append("actual native home/fog changed")
	for row:Dictionary in g.outposts:
		var totals:Array=[0,0,0]
		for id:int in row.stocks:totals[g.stock[id].kind]+=g.stock[id].left
		neutral.append({"totals":totals,"count":row.stocks.size()})
		if totals!=[230,260,85] or row.stocks.size()!=7:failures.append("actual native neutral changed")
	if keep.actual_visible_detail and (not keep.original_visible_query_body_retained or keep.source_triangles!=15600 or keep.old_query_triangles!=8570 or keep.native_2k_structural_slots.is_empty()):failures.append("actual detailed keep changed query")
	print("R142_ACTUAL "+JSON.stringify({"schema":"vc-r142-actual-six-native-art-bound/1","pass":failures.is_empty(),"native_only":true,"public":false,"model_identity":g.open_identity,"model_instance":str(g.get_instance_id()),"ticks":g.ticks,"camera_size":v.camera.size,"actual_camera":v.r86_tactical_camera_receipt,"actual_ground":receipt,"actual_keep_optional":keep,"actual_light_optional":light,"homes":homes,"neutral":neutral,"failures":failures,"actual_raster":false,"physical_touch":false,"phone":false}))
	quit(0 if failures.is_empty() else 1)
