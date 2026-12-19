extends SceneTree
## Real staged match from the Ash Riders' playable selection.
## Same teams, positions, camera and poses on both revisions. Use per checkout
## with --resolution 960x540 and VC_FACTION_PNG set. Headless checks route only.
func _initialize():
	call_deferred("capture")

func capture():
	var realm=load("res://realm.tscn").instantiate()
	root.add_child(realm)
	realm.set_process(false)
	realm.begin("riders")
	realm.m.ai_enabled=false
	realm.pan=Vector2(-5.05,0.56)
	realm.zoom=7.5
	realm.camera.size=realm.zoom
	realm.frame_camera()
	realm.m.troops.clear()
	for team in [0,1]:
		for type in ["spear","bow"]:
			realm.m.spawn(team,type)
	for i in range(4):
		var unit=realm.m.troops[i]
		var pos=Vector2(294 + float(i%2)*42.0,246 + floorf(float(i)/2.0)*38.0)
		unit.pos=pos;unit.goal=pos
	realm.selected=[realm.m.troops[0].id]
	realm.scan_front(0.0,true)
	realm.draw_units()
	realm.draw_labor()
	realm.refresh_hud()
	for child in realm.world_units.get_children():
		var player=child.get_meta("rig_anim",null) as AnimationPlayer
		if player==null or not player.has_animation("idle"):continue
		player.play("idle")
		player.seek(0.13,true)
		player.pause()
	if realm.m.sides[0].faction!="riders" or realm.m.sides[1].faction!="wardens":
		printerr("Incorrect faction assignment in staged realm")
		quit(1);return
	if realm.unit_views.size()<4:
		printerr("Match camera did not reveal both sides")
		quit(1);return
	for i in 4:
		var u=realm.m.troops[i]
		var v=realm.unit_views.get(u.id) as Node3D
		# Older baseline has no visual faction metadata; enforce only if present.
		if v==null or not v.visible or (OS.get_environment("VC_FACTION_REQUIRE")=="1" and not v.has_meta("visual_faction")) or (v.has_meta("visual_faction") and v.get_meta("visual_faction")!=realm.m.sides[u.team].faction):
			printerr("Production draw picked the wrong wardrobe: ",u.id)
			quit(1);return
	if DisplayServer.get_name()=="headless":
		print("Staged live realm successfully resolved both faction wardrobes")
		quit(0);return
	await process_frame
	await RenderingServer.frame_post_draw
	var frame=root.get_texture().get_image()
	if frame==null or frame.get_size()!=Vector2i(960,540):
		printerr("No matching native framebuffer")
		quit(1);return
	quit(0 if frame.save_png(OS.get_environment("VC_FACTION_PNG"))==OK else 1)
