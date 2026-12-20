extends SceneTree
const Team=preload("res://frontier_team_view.tscn")

func _initialize():call_deferred("run")

func run():
	var view=Team.instantiate()
	root.add_child(view)
	view.set_process(false)
	view.enable_bots=false
	var runs:=0
	for rect in [Vector2i(844,390),Vector2i(568,320)]:
		root.size=rect
		await process_frame
		for count in [4,6]:
			assert(view.open_map(count))
			await process_frame
			await process_frame
			var panel=view.map_panel
			assert(root.get_visible_rect().encloses(panel.get_global_rect()))
			var worker:int=view.sim.players[0].worker_ids[0]
			var worker_px:Vector2=view.camera.unproject_position(view.units[worker].position+Vector3.UP*0.52)
			assert(not panel.get_global_rect().has_point(worker_px))
			view.selected=worker
			var previous:Vector3=view.focus
			var before:=view.sight_then.duplicate() as PackedByteArray
			var goal:=Vector2(-16.0,8.0)
			var event=InputEventMouseButton.new()
			event.position=panel.screen_at(goal)
			event.button_index=MOUSE_BUTTON_LEFT
			event.pressed=true
			panel._gui_input(event)
			assert(view.focus.distance_to(Vector3(goal.x,0,goal.y))<0.02 and view.focus.distance_to(previous)>1.0)
			assert(view.selected==worker and before==view.sight_then)
			var enemy:Dictionary=view.sim.players[count-1]
			var actor:int=enemy.troop_ids[0]
			assert(view.build_map_marks().all(func(info):return info.kind!="unit" or info.id!=actor))
			view.set_staff_overview(true)
			assert(not panel.visible)
			view.set_staff_overview(false)
			assert(panel.visible and before==view.sight_then)
			runs+=1
	print("TEAM_MINIMAP %d position/touch-isolation profiles" % runs)
	quit()
