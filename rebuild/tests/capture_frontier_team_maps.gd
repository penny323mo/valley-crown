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
		view.set_staff_overview(true)
		var origin=Vector3.ZERO
		view.focus=origin
		view.camera.size=113.0 if count==4 else 149.0
		view.pan(Vector3.ZERO)
		view.refresh(0.0)
		await wait_on_render()
		var logical:Rect2=view.camera.get_viewport().get_visible_rect()
		var physical:=Vector2(root.size)
		# canvas_items + expand fills the native window. Assert the two aspects
		# match within rounding before mapping into the fullscreen capture.
		if physical!=Vector2(844,390) or logical.size.y<=0.0 or absf(logical.size.x/logical.size.y-physical.x/physical.y)>0.008:
			printerr("Unexpected capture presentation: ",logical," -> ",physical)
			quit(1);return
		var scale:=physical/logical.size
		var keeps:Array=[]
		for seat in view.sim.players:
			var p:Vector3=view.where(seat.keep)
			var viewport_px:Vector2=view.camera.unproject_position(p)
			var frame_px:Vector2=(viewport_px-logical.position)*scale
			if not Rect2(Vector2.ZERO,physical).grow(-40.0).has_point(frame_px):
				printerr("Starting position outside overview capture: ",viewport_px," -> ",frame_px," within ",physical)
				quit(1);return
			keeps.append({"seat":seat.seat,"team":seat.team,"world":[p.x,p.z],
				"viewport":[viewport_px.x,viewport_px.y],"frame":[frame_px.x,frame_px.y]})
		var name:="team-%d-overview-844x390.png" % count
		if not await capture(out.path_join(name)):quit(1);return
		view.set_staff_overview(false)
		view.command("home")
		view.camera.size=31.0
		view.refresh(0.0)
		var base_name:="team-%d-home-844x390.png" % count
		if not await capture(out.path_join(base_name)):quit(1);return
		manifests.append({"count":count,"camera_scene":"frontier_team_view.tscn",
			"frame":[844,390],"logical_view":[logical.position.x,logical.position.y,logical.size.x,logical.size.y],"overview_is_staff_only":true,"home_uses_player_fog":true,"sim_tick":view.sim.ticks,"keeps":keeps,"files":[name,base_name]})
	var file:=FileAccess.open(out.path_join("capture-states.json"),FileAccess.WRITE)
	if file==null:quit(1);return
	file.store_string(JSON.stringify({"scope":"scripted desktop render of playable prototype before first tick; not a phone or public browser release",
		"cases":manifests},"  "))
	file.close()
	quit()
