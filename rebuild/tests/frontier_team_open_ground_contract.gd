extends SceneTree
const Team=preload("res://frontier_team_view.tscn")
const Match=preload("res://frontier_team_match.gd")

func _initialize():call_deferred("run")

func pointer(view:Node3D,cell:Vector2i):
	var event=InputEventMouseButton.new()
	event.button_index=MOUSE_BUTTON_LEFT
	event.pressed=true
	event.position=view.camera.unproject_position(view.where(cell))
	view._unhandled_input(event)

func run():
	root.size=Vector2i(844,390)
	await process_frame
	var view=Team.instantiate()
	view.enable_bots=false
	root.add_child(view)
	view.set_process(false)
	for count in [4,6]:
		var game=Match.new()
		assert(game.setup(count))
		var seat:Dictionary=game.players[0]
		var worker:int=seat.worker_ids[0]
		var chosen:Vector2i
		var found:=false
		var start:Array=game.bank(0)
		assert(not game.build_open(0,worker,"barracks",Vector2i.ZERO))
		assert(not game.build_open(0,worker,"barracks",seat.keep))
		assert(not game.build_open(0,worker,"barracks",seat.entry))
		assert(game.bank(0)==start and game.blockers.is_empty())
		for offset in [Vector2i(0,7),Vector2i(-1,-7),Vector2i(7,5),Vector2i(-8,2),Vector2i(6,-6)]:
			var here:Vector2i=seat.entry+offset
			if game.map.seats[0].yards.any(func(p):return game.map.distance(p-here)<=game.map.yard_radius):continue
			if game.build_open(0,worker,"barracks",here):
				chosen=here
				found=true
				break
			assert(game.bank(0)==start and game.blockers.is_empty())
		assert(found, "no visible legal opening plot outside gold suggestions: %d" % count)
		if not found:
			quit(1)
			return
		assert(seat.pledges.is_empty() and game.sites.size()==1)
		assert(game.sites[0].pos==chosen and game.bank(0)[1]==start[1]-70)
		assert(not game.build_open(0,seat.worker_ids[1],"barracks",chosen))
		game.advance_ticks(320)
		assert(game.sites[0].done and game.sites[0].exit==game.people[worker].pos)
		assert(game._open_routes_survive(seat.entry))
		assert(view.open_map(count))
		await process_frame
		view.selected=view.sim.players[0].worker_ids[0]
		view.command("barracks")
		assert(view.pending=="barracks")
		pointer(view,view.sim.players[0].keep)
		assert(view.pending=="barracks" and view.sim.sites.is_empty())
		pointer(view,chosen)
		assert(view.pending.is_empty() and view.sim.sites.size()==1 and view.sim.sites[0].pos==chosen)
		print("TEAM_OPEN_GROUND %d plot %s completes outside all suggested plots" % [count,chosen])
	quit()
