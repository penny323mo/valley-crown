extends SceneTree
## One actual game camera, two mounts: left idle carry, right at real
## simulation cooldown reset. Before/after with the same engine and fixture.
func _initialize():
	call_deferred("capture")

func capture():
	var phone=OS.get_environment("VC_MOUNT_VIEW")!="close"
	var present=Vector2i(844,390) if phone else Vector2i(960,540)
	root.size=present
	for i in 3:await process_frame
	var realm=load("res://realm.tscn").instantiate()
	root.add_child(realm)
	realm.set_process(false)
	realm.begin("riders")
	realm.m.ai_enabled=false
	realm.m.troops.clear()
	realm.pan=Vector2(-5.05,0.56)
	realm.zoom=12.8 if phone else 7.5
	realm.camera.size=realm.zoom
	realm.frame_camera()
	for i in 2:
		realm.m.spawn(0,"horse")
		var u=realm.m.troops[i]
		u.pos=Vector2(278+i*86,238)
		u.goal=u.pos
		u.wait=float(i)
	realm.selected=[realm.m.troops[1].id]
	realm.scan_front(0.0,true)
	realm.draw_units()
	realm.draw_labor()
	realm.refresh_hud()
	var digest={"scene":"mounted left carry, right cooldown reset","size":[present.x,present.y],
		"camera_size":realm.zoom,"pan":[realm.pan.x,realm.pan.y],"troops":[]}
	for u in realm.m.troops:
		var view=realm.unit_views.get(u.id)
		if view==null or not view.visible or not view.has_meta("mount_body"):
			printerr("Mounted live model unavailable for ",u.id);quit(1);return
		view.rotation.y=-PI*0.38
		digest.troops.append({"team":u.team,"kind":u.kind,"pos":[u.pos.x,u.pos.y],"wait":u.wait,"yaw":view.rotation.y})
	var state_path=OS.get_environment("VC_MOUNT_STATE")
	if not state_path.is_empty():
		var f=FileAccess.open(state_path,FileAccess.WRITE)
		if f==null:quit(1);return
		f.store_string(JSON.stringify(digest,"  ")+"\n")
		f.close()
	if DisplayServer.get_name()=="headless":
		print(JSON.stringify(digest));quit(0);return
	await process_frame
	await RenderingServer.frame_post_draw
	var target=OS.get_environment("VC_MOUNT_PNG")
	if target.is_empty() or root.size!=present:quit(1);return
	if phone:
		await process_frame
		await RenderingServer.frame_post_draw
		var grab="from PIL import ImageGrab; import os,sys; im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']); assert im.size==(844,390), im.size; im.save(sys.argv[1])"
		var output:Array=[]
		if OS.execute("/usr/bin/python3",["-c",grab,target],output,true)!=0:
			printerr("Presented mount frame failed: ",output);quit(1);return
		quit(0);return
	var frame=root.get_texture().get_image()
	if frame==null or frame.get_size()!=present:quit(1);return
	quit(0 if frame.save_png(target)==OK else 1)
