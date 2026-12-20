extends SceneTree
## Evidence from the exact standalone 3D team scene; deliberately not the legacy Realm.
const Scene=preload("res://frontier_team_view.tscn")

func _initialize():call_deferred("run")

func wait_on_render():
	await process_frame
	await RenderingServer.frame_post_draw
	await process_frame
	await RenderingServer.frame_post_draw

func capture(path:String)->bool:
	await wait_on_render()
	var py="from PIL import ImageGrab; import os,sys; im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']); assert im.size==(844,390), im.size; im.save(sys.argv[1])"
	var log:Array=[]
	if OS.execute("/usr/bin/python3",["-c",py,path],log,true)!=0:
		printerr(log)
		return false
	return true

func run():
	var out:=OS.get_environment("VC_TEAM_MAP_OUT")
	if DisplayServer.get_name()=="headless" or out.is_empty():
		printerr("Requires desktop rendering and VC_TEAM_MAP_OUT")
		quit(1);return
	root.size=Vector2i(844,390)
	for _i in 3:await process_frame
	var view=Scene.instantiate()
	root.add_child(view)
	view.set_process(false)
	var manifests:Array=[]
	for count in [4,6]:
		if not view.open_map(count):
			quit(1);return
		var origin=Vector3.ZERO
		view.focus=origin
		view.camera.size=113.0 if count==4 else 149.0
		view.pan(Vector3.ZERO)
		view.refresh(0.0)
		var keeps:Array=[]
		for seat in view.sim.players:
			var p:Vector3=view.where(seat.keep)
			var px:Vector2=view.camera.unproject_position(p)
			if not Rect2(0,0,844,390).grow(-40.0).has_point(px):
				printerr("Starting position outside overview capture: ",px)
				quit(1);return
			keeps.append({"seat":seat.seat,"team":seat.team,"world":[p.x,p.z],"frame":[px.x,px.y]})
		var name:="team-%d-overview-844x390.png" % count
		if not await capture(out.path_join(name)):quit(1);return
		view.command("home")
		view.camera.size=31.0
		view.refresh(0.0)
		var base_name:="team-%d-home-844x390.png" % count
		if not await capture(out.path_join(base_name)):quit(1);return
		manifests.append({"count":count,"camera_scene":"frontier_team_view.tscn",
			"frame":[844,390],"sim_tick":view.sim.ticks,"keeps":keeps,"files":[name,base_name]})
	var file:=FileAccess.open(out.path_join("capture-states.json"),FileAccess.WRITE)
	if file==null:quit(1);return
	file.store_string(JSON.stringify({"scope":"scripted desktop render of playable prototype before first tick; not a phone or public browser release",
		"cases":manifests},"  "))
	file.close()
	quit()
