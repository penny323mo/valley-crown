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

func capture_center(view,count:int,out:String,logical:Rect2,scale:Vector2)->Dictionary:
	# Same normal player camera and actual fog; no staff reveal, mutation of
	# explored cells, teleportation, or synthetic screenshot overlays.
	view.enable_bots=false
	if not view.open_map(count):return {}
	var flag_at:Vector2i=view.sim.outposts[0].pos
	var flag_view:Node3D=view.flags[0]
	if view.staff_overview or view.visible_now(flag_at) or flag_view.visible:return {}
	var scout_id:int=view.sim.players[0].troop_ids[0]
	var scout:Dictionary=view.sim.people[scout_id]
	var initial:Vector2i=scout.pos
	var target:=flag_at+Vector2i(2,1)
	if not view.sim.order_move(0,scout_id,target):return {}
	var routed_steps:int=scout.path.size()
	for _i in 480:
		view.advance_one()
		view.refresh_sight()
		if scout.pos==target:break
	if scout.pos!=target or scout.pos==initial:return {}
	view.focus=view.where(flag_at)
	view.camera.size=31.0
	view.pan(Vector3.ZERO)
	view.refresh(0.0)
	if view.staff_overview or not view.visible_now(flag_at) or not flag_view.visible:return {}
	if view.sim.outposts[0].owner!=-1:return {}
	var marker_pixel:Vector2=(view.camera.unproject_position(view.where(flag_at))-logical.position)*scale
	if not Rect2(0,72,844,244).grow(-10.0).has_point(marker_pixel):return {}
	var name:="team-%d-scouted-crown-court-844x390.png" % count
	if not await capture(out.path_join(name)):return {}
	return {"file":name,"camera_size":view.camera.size,"tick":view.sim.ticks,
		"player_fog":true,"unseen_at_spawn":true,"bots_disabled_for_visual_control":true,
		"scout_id":scout_id,"route_steps":routed_steps,"from":[initial.x,initial.y],
		"scout_at":[target.x,target.y],"flag_at":[flag_at.x,flag_at.y],
		"flag_frame":[marker_pixel.x,marker_pixel.y],"flag_owner":-1}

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
		var overview_home_tick:int=view.sim.ticks
		var worker:int=view.sim.players[0].worker_ids[0]
		view.selected=worker
		view.command("barracks")
		view.refresh(0.0)
		if view.pending!="barracks" or view.sim.ticks!=overview_home_tick or not view.sim.sites.is_empty():quit(1);return
		var build_name:="team-%d-build-suggestions-844x390.png" % count
		if not await capture(out.path_join(build_name)):quit(1);return
		var center:Dictionary=await capture_center(view,count,out,logical,scale)
		if center.is_empty():
			printerr("Normal-zoom Crown Court capture did not satisfy authentic scouting checks for ",count)
			quit(1);return
		manifests.append({"count":count,"camera_scene":"frontier_team_view.tscn",
			"frame":[844,390],"logical_view":[logical.position.x,logical.position.y,logical.size.x,logical.size.y],"overview_is_staff_only":true,"home_uses_player_fog":true,"sim_tick":overview_home_tick,"keeps":keeps,"scouted_center":center,"build_suggestions":{"selected":worker,"sim_tick":overview_home_tick,"file":build_name},"files":[name,base_name,center.file,build_name]})
	var file:=FileAccess.open(out.path_join("capture-states.json"),FileAccess.WRITE)
	if file==null:quit(1);return
	file.store_string(JSON.stringify({"scope":"scripted desktop render of playable prototype at setup and after real simulated scouting orders; not a phone or public browser release",
		"cases":manifests},"  "))
	file.close()
	quit()

