extends SceneTree

func _initialize():call_deferred("run")

func run():
	if DisplayServer.get_name()!="headless":
		root.size=Vector2i(844,390)
		for i in 3:await process_frame
	var r=load("res://realm.tscn").instantiate()
	root.add_child(r)
	r.set_process(false)
	r.begin("riders")
	r.m.ai_enabled=false
	var prior_border=Rect2(22,88,916,335).grow(-24)
	var picked:=Vector2.INF
	for y in range(407,435,4):
		for x in range(145,285,4):
			var p:=Vector2(x,y)
			if not prior_border.has_point(p) and r.scout.state(p)==r.Scout.VISIBLE and r.clear_plot(r.field(p),"barracks"):
				picked=p;break
		if picked.is_finite():break
	assert(picked.is_finite(),"New south land must give a visible legal opening plot without more scouting")
	var build_position:Vector3=r.field(picked)
	r.pan=Vector2(-7.0,4.0)
	r.frame_camera()
	var old_bank:float=r.m.sides[0].bank[1]
	r.arm_building("barracks")
	r.world_tap(r.camera.unproject_position(build_position))
	assert(not r.placement and r.building_jobs.size()==1,"Real canvas placement must accept the new plot")
	assert(is_equal_approx(float(r.m.sides[0].bank[1]),old_bank-70.0),"Use actual funds")
	assert(not r.clear_plot(build_position,"barracks"),"The plot cannot be stacked")
	for i in 1380:
		r.m.step(0.05)
		r.economy_tick(0.05)
		if r.facilities.has("barracks"):break
	assert(r.facilities.has("barracks") and r.facilities.barracks.size()==1,"Worker must reach and finish paid construction outside the old map")
	var exit:Vector2=r.production_origin(0,"spear")
	assert(exit.is_finite() and r.Match.FIELD.has_point(exit) and not r.route_grid.is_water(exit),"Finished building needs valid troop egress")
	print(JSON.stringify({"new_southern_plot":[picked.x,picked.y],"spent_wood":70,"seconds_to_complete":r.m.now,"production_exit":[exit.x,exit.y]}))
	var out:=OS.get_environment("VC_NEW_GROUND_PNG")
	if not out.is_empty() and DisplayServer.get_name()!="headless":
		r.scan_front(0,true)
		r.draw_labor();r.draw_units();r.refresh_hud()
		await process_frame
		await RenderingServer.frame_post_draw
		await process_frame
		await RenderingServer.frame_post_draw
		var grab="from PIL import ImageGrab; import os,sys; im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']); assert im.size==(844,390), im.size; im.save(sys.argv[1])"
		var log:Array=[]
		if OS.execute("/usr/bin/python3",["-c",grab,out],log,true)!=0:
			printerr(log)
			quit(1);return
	quit()
