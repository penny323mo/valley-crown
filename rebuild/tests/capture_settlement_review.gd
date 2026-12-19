extends SceneTree

const BARRACKS=Vector3(-8,0,2.4)
const COTTAGE=Vector3(-5,0,4)
const PHONE=Vector2i(844,390)

func _initialize():call_deferred("capture")

func stop(reason:String):
	printerr(reason)
	quit(1)

func vec(v:Vector3)->Array:
	return [snappedf(v.x,0.0001),snappedf(v.y,0.0001),snappedf(v.z,0.0001)]

func fixed_plot(scene:Node,kind:String,p:Vector3)->bool:
	scene.arm_building(kind)
	if not scene.placement or not scene.clear_plot(p):return false
	scene.place(p)
	return scene.building_jobs.any(func(j):return j.team==0 and j.kind==kind and j.position==p)

func capture():
	if DisplayServer.get_name()!="headless":
		root.size=PHONE
		for i in 3:await process_frame
	var scene:Node=load("res://realm.tscn").instantiate()
	root.add_child(scene)
	scene.set_process(false)
	scene.begin("wardens")
	scene.m.ai_enabled=false
	scene.pan=Vector2(-6.7,0.5)
	scene.zoom=11.3
	scene.camera.size=scene.zoom
	scene.frame_camera()
	scene.to_workers([1,4,0])
	if not fixed_plot(scene,"barracks",BARRACKS):stop("Fixed barracks rejected");return
	for i in 900:
		scene.m.step(0.05)
		scene.economy_tick(0.05)
	if not fixed_plot(scene,"cottage",COTTAGE):stop("Fixed cottage rejected");return
	for i in 300:
		scene.m.step(0.05)
		scene.economy_tick(0.05)
	var ours:Array=scene.labor.units.filter(func(w):return w.team==0)
	if ours.is_empty():stop("No player workers");return
	var carriers:Array=ours.filter(func(w):return w.carry>0)
	var worker:Dictionary=carriers[0] if not carriers.is_empty() else ours[0]
	scene.selected.clear()
	scene.selected_workers.assign([worker.id])
	scene.arm_building("cottage")
	scene.scan_front(0.0,true)
	scene.draw_labor()
	scene.draw_units()
	scene.refresh_hud()
	var evidence={"viewport":[PHONE.x,PHONE.y],"camera_position":vec(scene.camera.global_position),"camera_rotation":vec(scene.camera.rotation),"camera_size":scene.camera.size,"clock":snappedf(scene.m.now,0.0001),"placed_plots":scene.cottages.map(vec),"selection":scene.selected_workers.duplicate(),"bank":scene.m.sides[0].bank.duplicate(),"worker_pos":[snappedf(worker.pos.x,0.0001),snappedf(worker.pos.y,0.0001)],"worker_carry":worker.carry,"placement":scene.placement_kind if scene.placement else ""}
	var out=OS.get_environment("VC_SCENE_OUT")
	var f=FileAccess.open(out.path_join("state.json"),FileAccess.WRITE)
	if f==null:stop("Cannot write battle state");return
	f.store_string(JSON.stringify(evidence,"  ")+"\n")
	f.close()
	if DisplayServer.get_name()=="headless":quit(0);return
	await process_frame
	await RenderingServer.frame_post_draw
	# canvas_items may render into an internally sized backing texture. Sample
	# the actual fullscreen X11 frame at presentation size, without resizing.
	await process_frame
	await RenderingServer.frame_post_draw
	if root.size!=PHONE:stop("Wrong presented window size: "+str(root.size));return
	var target=out.path_join("06-workshop-844x390.png")
	var grab="from PIL import ImageGrab; import os,sys; im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']); assert im.size==(844,390), im.size; im.save(sys.argv[1])"
	var output:Array=[]
	if OS.execute("/usr/bin/python3",["-c",grab,target],output,true)!=0:
		stop("Presented-frame capture failed: "+str(output));return
	quit(0)
