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
	scene.scan_front(0.0,true);scene.draw_units();scene.draw_labor();scene.refresh_hud()
	if not await save("07-default-opening.png"):quit(1);return
	scene.pan=Vector2(-6.7,0.5);scene.zoom=11.3;scene.camera.size=scene.zoom;scene.frame_camera()
	if scene.has_method("arm_building"):
		scene.to_workers([1,4,0])
		scene.arm_building("barracks")
		for v in [Vector3(-8,0,2.4),Vector3(-6,0,1.6),Vector3(-4,0,1.5),Vector3(-9,0,-1.3)]:
			if scene.clear_plot(v):scene.place(v);break
		for i in range(900):
			if not ("construction" in scene):scene.labor.tick(0.05)
			scene.m.step(0.05);scene.economy_tick(0.05)
		scene.train("spear")
		scene.arm_cottage()
		for plot in [Vector3(-6.5,0,3.5),Vector3(-5,0,4),Vector3(-5,0,2.6)]:
			if scene.clear_plot(plot):
				scene.place(plot)
				break
		for i in range(300):
			if not ("construction" in scene):scene.labor.tick(0.05)
			scene.m.step(0.05);scene.economy_tick(0.05)
	else:
		scene.place(Vector3(-5,0,4));scene.economy_tick(14.0)
		for i in range(1200):
			scene.labor.tick(0.05);scene.m.step(0.05)
	var cross=Vector2(690,200)
	scene.selected=[scene.m.troops[0].id]
	if scene.has_method("update_route"):scene.update_route(cross)
	scene.m.order(0,cross,scene.selected)
	for i in range(180):
		scene.m.step(0.05)
		if "labor" in scene:scene.labor.tick(0.05)
	if scene.has_method("scan_front"):scene.scan_front(0.0,true)
	if scene.has_method("draw_labor"):scene.draw_labor()
	scene.draw_units()
	scene.refresh_hud()
	if not await save("03-realm-play.png"):quit(1);return
	if "route_grid" in scene and ("shallow" in scene.route_grid) and scene.route_grid.shallow:
		scene.pan=Vector2(-1.2,-1.8);scene.zoom=14.2;scene.camera.size=scene.zoom;scene.frame_camera()
		var north=Vector2(451,144)
		scene.update_route(north)
		scene.m.order(0,north,scene.selected)
		for i in range(235):
			scene.m.step(0.05);scene.economy_tick(0.05)
		scene.scan_front(0.0,true);scene.draw_units();scene.draw_labor();scene.refresh_hud()
		if not await save("04-northern-ford.png"):quit(1);return
	scene.begin("wardens");scene.m.ai_enabled=false
	scene.pan=Vector2(-5.0,0.95);scene.zoom=8.5;scene.camera.size=scene.zoom;scene.frame_camera()
	var archer:Dictionary=scene.m.troops[1]
	archer.pos=Vector2(252,273);archer.goal=archer.pos
	scene.m.troops.remove_at(0)
	scene.m.spawn(1,"spear")
	var target:Dictionary=scene.m.troops[-1]
	target.pos=Vector2(336,273);target.goal=target.pos
	scene.scan_front(0.0,true);scene.draw_units();scene.draw_labor()
	scene.m.step(0.05)
	scene.draw_units();scene.refresh_hud()
	if "battle_fx" in scene:
		scene.battle_fx.advance(0.075,func(at):return scene.scout.state(scene.board(at))==scene.scout.VISIBLE)
	if not await save("08-living-skirmish.png"):quit(1);return
	quit(0)
