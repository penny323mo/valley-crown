extends SceneTree
# Same live Realm camera and same simulation fixture for both revisions.
# Run once per checkout with --resolution 960x540 and VC_WARDROBE_PNG set.
func _initialize():call_deferred("capture")
func capture():
	var realm=load("res://realm.tscn").instantiate();root.add_child(realm)
	realm.set_process(false);realm.begin("wardens");realm.m.ai_enabled=false
	realm.pan=Vector2(-5.05,0.56);realm.zoom=7.5;realm.camera.size=realm.zoom;realm.frame_camera()
	realm.m.troops.clear()
	realm.m.spawn(0,"spear");realm.m.spawn(0,"spear");realm.m.spawn(1,"bow");realm.m.spawn(0,"horse")
	for i in realm.m.troops.size():
		var pos=Vector2(298,258)+Vector2(i%2*28,i/2*35)
		realm.m.troops[i].pos=pos;realm.m.troops[i].goal=pos
	realm.selected=[realm.m.troops[0].id]
	for i in 110:realm.labor.tick(0.05)
	realm.scan_front(0.0,true);realm.draw_units();realm.draw_labor();realm.refresh_hud()
	await process_frame
	await RenderingServer.frame_post_draw
	var frame=root.get_texture().get_image()
	if frame==null or frame.get_size()!=Vector2i(960,540):quit(2);return
	quit(0 if frame.save_png(OS.get_environment("VC_WARDROBE_PNG"))==OK else 1)
