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

func until(game:RefCounted,ready:Callable,limit:int)->bool:
	for step in limit:
		if ready.call():return true
		game.advance_ticks()
	return ready.call()

func verify_spent_grove(count:int):
	var game=Match.new()
	assert(game.setup(count))
	var owner:Dictionary=game.players[0]
	var grove:Dictionary=game.stock[owner.stocks[1]]
	var other_grove:Dictionary=game.stock[owner.stocks[4]]
	var iron:Dictionary=game.stock[owner.stocks[2]]
	var builder:int=owner.worker_ids[3]
	var forester:int=owner.worker_ids[2]
	var kept:PackedByteArray=game.map.solid.duplicate()
	assert(not game._free(grove.pos) and not game._free(other_grove.pos))
	assert(game.gather(0,owner.worker_ids[1],grove.id))
	assert(game.build(0,builder,"barracks",1))
	assert(until(game,func():return game.sites[0].done,350))
	assert(game.gather(0,builder,other_grove.id))
	assert(until(game,func():return grove.left==0,1100))
	assert(game._free(grove.pos) and not game._free(other_grove.pos) and not game._free(iron.pos))
	var released:=0
	for cell in game.map.area(grove.pos,2):
		if kept[game.map.index(cell)]>0 and game.map.can_walk(cell):released+=1
	assert(released==(25 if count==4 else 19))
	assert(until(game,func():return game.people[forester].mode=="idle" and game.people[forester].cargo==0,250))
	var stand:Vector2i=grove.pos+Vector2i(5,2)
	assert(game.order_move(0,forester,stand) and until(game,func():return game.people[forester].pos==stand,400))
	var paid:int=game.bank(0)[1]
	assert(game.build_open(0,forester,"barracks",grove.pos) and game.bank(0)[1]==paid-70)
	assert(game.sites.size()==2 and game.sites[1].pos==grove.pos and until(game,func():return game.sites[1].done,500))
	assert(game._open_routes_survive(owner.entry))
	print("TEAM_SPENT_GROVE %d | %d cleared cells | paid previously unavailable plot from earned wood" % [count,released])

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
		verify_spent_grove(count)
	quit()
