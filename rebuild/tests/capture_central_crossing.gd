extends SceneTree
const PHONE=Vector2i(844,390)
func _initialize():call_deferred("capture")
func stop(reason:String):
	printerr(reason)
	quit(1)
func v2(p:Vector2)->Array:return [snappedf(p.x,0.0001),snappedf(p.y,0.0001)]
func v3(p:Vector3)->Array:return [snappedf(p.x,0.0001),snappedf(p.y,0.0001),snappedf(p.z,0.0001)]

func capture():
	if DisplayServer.get_name()!="headless":
		root.size=PHONE
		for j in 3:await process_frame
	var scene:Node=load("res://realm.tscn").instantiate();root.add_child(scene)
	scene.set_process(false)
	scene.begin("wardens")
	scene.m.ai_enabled=false
	var row=scene.m.troops.filter(func(u):return u.team==0)
	if row.size()<2:stop("Matched bridge capture needs its two actual starting troops");return
	scene.selected.assign([row[0].id])
	var approach=Vector2(420,369)
	var cross=Vector2(585,369)
	scene.m.order(0,approach,scene.selected)
	for j in 167:
		scene.m.step(0.05);scene.economy_tick(0.05)
	if row[0].pos.distance_to(row[0].goal)>2.0:stop("West approach not reached");return
	scene.m.order(0,cross,scene.selected)
	for j in 51:
		scene.m.step(0.05);scene.economy_tick(0.05)
	# The selected spearman is in mid crossing, not teleported into open sight.
	if row[0].pos.x<485 or row[0].pos.x>536:stop("Selected scout is not on the causeway");return
	scene.scan_front(0.0,true)
	if scene.scout.state(scene.Match.SITES[2])!=scene.Scout.VISIBLE:
		stop("Central route has not actually been revealed");return
	scene.pan=Vector2(0.55,4.06)
	scene.zoom=12.8
	scene.camera.size=scene.zoom
	scene.frame_camera()
	scene.draw_labor();scene.draw_units();scene.refresh_hud()
	var evidence={"camera":{"position":v3(scene.camera.position),"rotation":v3(scene.camera.rotation),"size":scene.camera.size},
		"viewport":[PHONE.x,PHONE.y],"time":snappedf(scene.m.now,0.001),"selected":scene.selected.duplicate(),
		"troop_positions":scene.m.troops.map(func(t):return {"pos":v2(t.pos),"goal":v2(t.goal),"team":t.team}),
		"bank":scene.m.sides[0].bank.duplicate(),"sight":Array(scene.scout.cells).hash()}
	var out=OS.get_environment("VC_SCENE_OUT")
	var f=FileAccess.open(out.path_join("central-crossing.json"),FileAccess.WRITE)
	if f==null:stop("Unable to write state");return
	f.store_string(JSON.stringify(evidence,"  ")+"\n");f.close()
	if DisplayServer.get_name()=="headless":quit(0);return
	await process_frame
	await RenderingServer.frame_post_draw
	await process_frame
	await RenderingServer.frame_post_draw
	if root.size!=PHONE:stop("Mismatched presented dimensions");return
	var target=out.path_join("12-central-crossing-844x390.png")
	var grab="from PIL import ImageGrab; import os,sys; im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']); assert im.size==(844,390), im.size; im.save(sys.argv[1])"
	var output:Array=[]
	if OS.execute("/usr/bin/python3",["-c",grab,target],output,true)!=0:
		stop("Presented capture unavailable: "+str(output));return
	quit(0)
