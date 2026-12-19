extends SceneTree
const PHONE=Vector2i(844,390)
func _initialize():call_deferred("capture")
func fail(reason:String):
	printerr(reason);quit(1)
func v2(v:Vector2)->Array:
	return [snappedf(v.x,0.0001),snappedf(v.y,0.0001)]
func v3(v:Vector3)->Array:
	return [snappedf(v.x,0.0001),snappedf(v.y,0.0001),snappedf(v.z,0.0001)]

func capture():
	if DisplayServer.get_name()!="headless":
		root.size=PHONE
		for j in 3:await process_frame
	var scene:Node=load("res://realm.tscn").instantiate()
	root.add_child(scene)
	scene.set_process(false)
	scene.begin("wardens")
	scene.m.ai_enabled=false
	# Real northwest reconnaissance from deployed units, no injected vision.
	scene.selected.assign([scene.m.troops[0].id])
	var destination=scene.Grid.FORD+Vector2(17,0)
	scene.m.order(0,destination,scene.selected)
	for j in 206:
		scene.m.step(0.05)
		scene.economy_tick(0.05)
	scene.scan_front(0.0,true)
	if scene.scout.state(scene.Grid.FORD)!=scene.Scout.VISIBLE:
		fail("Real scout has not revealed the north ford");return
	# Same normal zoom as opening; both town and upper crossing are in view.
	scene.pan=Vector2(-4.2,0.7);scene.zoom=12.8
	scene.camera.size=scene.zoom;scene.frame_camera()
	scene.draw_labor();scene.draw_units()
	scene.refresh_hud()
	var evidence={"viewport":[PHONE.x,PHONE.y],"camera_position":v3(scene.camera.position),"camera_rotation":v3(scene.camera.rotation),
		"zoom":scene.zoom,"time":snappedf(scene.m.now,0.001),"sight_hash":Array(scene.scout.cells).hash(),
		"stock":scene.m.sides[0].bank.duplicate(),"camps":scene.known_owners.duplicate(),"selected":scene.selected.duplicate(),
		"troops":scene.m.troops.map(func(u):return [u.kind,u.team,v2(u.pos),v2(u.goal)]),
		"labor":scene.labor.units.map(func(u):return [u.team,v2(u.pos),u.carry])}
	var out=OS.get_environment("VC_SCENE_OUT")
	var f=FileAccess.open(out.path_join("tactical-overview.json"),FileAccess.WRITE)
	if f==null:fail("Unable to write state");return
	f.store_string(JSON.stringify(evidence,"  ")+"\n");f.close()
	if DisplayServer.get_name()=="headless":quit(0);return
	for j in 2:
		await process_frame
		await RenderingServer.frame_post_draw
	if root.size!=PHONE:fail("Wrong presented landscape dimensions");return
	var target=out.path_join("13-tactical-overview-844x390.png")
	var grab="from PIL import ImageGrab; import os,sys; im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']); assert im.size==(844,390), im.size; im.save(sys.argv[1])"
	var rc=OS.execute("/usr/bin/python3",["-c",grab,target])
	if rc!=0:fail("Actual presented landscape grab failed");return
	quit()
