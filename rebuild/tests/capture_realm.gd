extends SceneTree
func _initialize():call_deferred("capture")
func save(name:String):
	await process_frame
	await RenderingServer.frame_post_draw
	var frame=root.get_texture().get_image()
	if frame==null or frame.get_size()!=Vector2i(960,540):return false
	return frame.save_png(OS.get_environment("VC_REALM_OUT").path_join(name))==OK
func capture():
	var scene=load("res://realm.tscn").instantiate();root.add_child(scene)
	scene.set_process(false)
	if not await save("02-realm-briefing.png"):quit(1);return
	scene.begin("wardens")
	scene.m.ai_enabled=false
	scene.place(Vector3(-5,0,4))
	scene.economy_tick(14.0)
	var cross=Vector2(690,200)
	scene.selected=[scene.m.troops[0].id]
	if scene.has_method("update_route"):scene.update_route(cross)
	scene.m.order(0,cross,scene.selected)
	for i in range(180):
		scene.m.step(0.05)
		if "labor" in scene:scene.labor.tick(0.05)
	if scene.has_method("draw_labor"):scene.draw_labor()
	scene.draw_units()
	scene.refresh_hud()
	if not await save("03-realm-play.png"):quit(1);return
	quit(0)
