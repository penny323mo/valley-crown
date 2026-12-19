extends SceneTree
## Matching staged Godot viewports across two actual model rigs; not a player replay.
func _initialize():call_deferred("capture")

func capture():
	var realm=load("res://realm.tscn").instantiate()
	root.add_child(realm)
	realm.set_process(false)
	realm.begin("wardens")
	realm.m.ai_enabled=false
	realm.m.troops.clear()
	for i in range(3):
		realm.m.spawn(0,"spear")
		var troop=realm.m.troops[i]
		troop.pos=Vector2(285+i*22,256+i%2*14)
		troop.goal=troop.pos
	realm.selected=[realm.m.troops[1].id]
	realm.scan_front(0.0,true)
	realm.draw_units()
	realm.draw_labor()
	realm.refresh_hud()
	realm.pan=Vector2(-5.2,0.58)
	realm.zoom=7.5
	realm.camera.size=realm.zoom
	realm.frame_camera()
	var out=OS.get_environment("VC_WATCH_OUT")
	var animators:Array[AnimationPlayer]=[]
	for child in realm.world_units.get_children():
		var player=child.get_meta("rig_anim",null) as AnimationPlayer
		if player!=null and player.has_animation("attack"):animators.append(player)
	if animators.size()<3 or out.is_empty():
		printerr("The three live spear rigs were not created")
		quit(1)
		return
	for player in animators:
		for action in ["idle","walk","attack","hit","death"]:
			if not player.has_animation(action):
				printerr("Missing live animation ",action)
				quit(1)
				return
	for label in ["01-tactical-idle","02-near-walk","03-near-attack"]:
		var action="idle" if label.ends_with("idle") else ("walk" if label.ends_with("walk") else "attack")
		if action!="idle":
			realm.pan=Vector2(-5.25,0.51)
			realm.zoom=4.7
			realm.camera.size=realm.zoom
			realm.frame_camera()
		for player in animators:
			player.play(action)
			player.seek(player.get_animation(action).length*(0.43 if action!="idle" else 0.17),true)
			player.pause()
		await process_frame
		await RenderingServer.frame_post_draw
		var frame=root.get_texture().get_image()
		if frame==null or frame.get_size()!=Vector2i(960,540) or frame.save_png(out.path_join(label+".png"))!=OK:
			printerr("No actual game viewport for ",label)
			quit(1)
			return
	quit(0)
