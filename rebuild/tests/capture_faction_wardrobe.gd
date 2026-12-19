extends SceneTree
## Real staged match from the Ash Riders' playable selection.
## Same teams, positions, camera and poses on both revisions. Use per checkout
## VC_FACTION_VIEW=close (default): 960x540/7.5 zoom (close-up proof).
## VC_FACTION_VIEW=phone: fullscreen 844x390/12.8 zoom (ordinary opening scale);
## use Xvfb at 844x390 with Pillow. VC_FACTION_PNG names the actual frame.
## Optional VC_FACTION_FRAME writes comparable world/projection metadata.
## Headless verifies projection and fixture only; it never writes a PNG.
func _initialize():
	call_deferred("capture")

func point(v:Vector2)->Array:
	return [snappedf(v.x,0.01),snappedf(v.y,0.01)]

func point3(v:Vector3)->Array:
	return [snappedf(v.x,0.0001),snappedf(v.y,0.0001),snappedf(v.z,0.0001)]

func fail(reason:String):
	printerr(reason)
	quit(1)

func capture():
	var mode=OS.get_environment("VC_FACTION_VIEW")
	if mode not in ["","close","phone"]:
		fail("VC_FACTION_VIEW must be close or phone")
		return
	var phone=mode=="phone"
	var present=Vector2i(844,390) if phone else Vector2i(960,540)
	root.size=present
	for i in 3:await process_frame
	var realm=load("res://realm.tscn").instantiate()
	root.add_child(realm)
	realm.set_process(false)
	realm.begin("riders")
	realm.m.ai_enabled=false
	realm.pan=Vector2(-5.05,0.56)
	realm.zoom=12.8 if phone else 7.5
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
	# Body metrics use fixed 1.25m/0.6m bounds in the real camera projection,
	# not a pixel segmentation or a visual skinned/final-silhouette assertion.
	var measures:Array=[]
	var viewport=root.get_visible_rect().size
	var scale=Vector2(present)/viewport
	var inset=Rect2(viewport*Vector2(0.03,0.22),viewport*Vector2(0.94,0.55))
	for i in 4:
		var u=realm.m.troops[i]
		var v=realm.unit_views.get(u.id) as Node3D
		# Older baseline has no visual faction metadata; enforce only if present.
		if v==null or not v.visible or (OS.get_environment("VC_FACTION_REQUIRE")=="1" and not v.has_meta("visual_faction")) or (v.has_meta("visual_faction") and v.get_meta("visual_faction")!=realm.m.sides[u.team].faction):
			printerr("Production draw picked the wrong wardrobe: ",u.id)
			quit(1);return
		var ground=realm.field(u.pos)
		var proxy=Rect2(realm.camera.unproject_position(ground),Vector2.ZERO)
		for dx in [-0.30,0.30]:
			for dz in [-0.30,0.30]:
				for dy in [0.0,1.25]:
					proxy=proxy.expand(realm.camera.unproject_position(ground+Vector3(dx,dy,dz)))
		if not inset.encloses(proxy):
			fail("Body projection intersects unsafe frame edge for troop "+str(u.id)+": "+str(proxy)+" safe="+str(inset))
			return
		var feet=realm.camera.unproject_position(ground)
		var head=realm.camera.unproject_position(ground+Vector3(0,1.25,0))
		measures.append({"role":u.kind,"team":u.team,"faction":realm.m.sides[u.team].faction,
			"world":point3(ground),"feet_presented_px":point(feet*scale),
			"body_proxy_presented_px":point(proxy.size*scale),
			"vertical_projection_1_25m_px":snappedf(absf((feet.y-head.y)*scale.y),0.01)})
	var meta={"mode":"phone-opening-zoom" if phone else "close-up",
		"presentation_px":[present.x,present.y],"logical_camera_px":point(viewport),
		"camera_world":point3(realm.camera.global_position),"ortho_size":realm.camera.size,
		"pose":"idle at 0.13s","proxy_only":true,"troops":measures}
	var meta_path=OS.get_environment("VC_FACTION_FRAME")
	if not meta_path.is_empty():
		var file=FileAccess.open(meta_path,FileAccess.WRITE)
		if file==null:
			fail("Cannot write faction frame metadata")
			return
		file.store_string(JSON.stringify(meta,"  ")+"\n")
		file.close()
	print(JSON.stringify(meta))
	if DisplayServer.get_name()=="headless":
		print("Staged live realm successfully resolved both faction wardrobes")
		quit(0);return
	await process_frame
	await RenderingServer.frame_post_draw
	var target=OS.get_environment("VC_FACTION_PNG")
	if target.is_empty() or root.size!=present:
		fail("Missing screenshot path or wrong presented window size: "+str(root.size))
		return
	if phone:
		# The canvas_items backing texture can differ from window size.
		# Copy the actual presented X11 fullscreen 844×390 frame, without resizing.
		await process_frame
		await RenderingServer.frame_post_draw
		var grab="from PIL import ImageGrab; import os,sys; im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']); assert im.size==(844,390), im.size; im.save(sys.argv[1])"
		var output:Array=[]
		if OS.execute("/usr/bin/python3",["-c",grab,target],output,true)!=0:
			fail("Presented faction frame capture failed: "+str(output))
			return
		quit(0)
		return
	var frame=root.get_texture().get_image()
	if frame==null or frame.get_size()!=present:
		fail("No matching native framebuffer")
		return
	quit(0 if frame.save_png(target)==OK else 1)

