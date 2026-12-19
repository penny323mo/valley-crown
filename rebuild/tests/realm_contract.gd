extends SceneTree
var passed=0
var failed=0
func check(value:bool,n:String):
	if value:passed+=1
	else:failed+=1;printerr(n)
func _initialize():call_deferred("run")
func run():
	var s=load("res://realm.tscn").instantiate();root.add_child(s);s.set_process(false)
	check(s.camera.current and s.start_menu.visible and not s.deployed,"3D briefing first")
	s.begin("riders")
	check(s.deployed and not s.start_menu.visible and s.m.troops.size()==2 and s.m.sides[0].faction=="riders","click-through faction selection starts 3D match")
	var xy=Vector3(-5,0,4)
	check(s.clear_plot(xy),"open away-from-base plot allowed")
	check(not s.clear_plot(Vector3(0.25,0,1)),"water blocks building")
	var before=s.m.bank(0)
	s.place(xy)
	check(s.building_jobs.size()==1 and before[1]-s.m.bank(0)[1]==45 and s.extra_workers==0,"paid foundation, no instant working bonus")
	s.place(xy)
	check(s.building_jobs.size()==1 and before[1]-s.m.bank(0)[1]==45,"existing foundation blocks repeat payment")
	s.economy_tick(13.0)
	check(s.extra_workers==0,"construction takes time")
	s.economy_tick(1.0)
	check(s.extra_workers==1 and s.m.sides[0].workers[1]==3,"complete cottage adds exactly one timber worker")
	s.to_workers([4,1,0])
	check(s.m.sides[0].workers==[5,1,0],"reassign remaining six workers")
	s.train("horse")
	check(s.m.sides[0].queue.size()==1,"HUD training executes a real paid order")
	var bank=s.m.bank(0)
	s.labor.tick(0.05)
	check(s.labor.units.size()==11 and s.m.bank(0)==bank,"villagers appear for both sides without giving instant resources")
	var carried=false
	for i in 280:
		s.labor.tick(0.05)
		carried=carried or s.labor.units.any(func(w):return w.carry>0)
	check(carried and s.labor.delivered[0]>0,"villagers carry bundles and deposit at the settlement instead of passive credit")
	var river=s.route_grid.route(Vector2(300,180),Vector2(690,175))
	check(river.size()>4 and Array(river).any(func(q):return q.y>=354.0 and q.y<=383.0 and q.x>480.0 and q.x<540.0),"route crosses the actual bridge rather than cutting through river")
	var clear=true
	for i in range(1,river.size()):
		for j in range(1,8):
			clear=clear and not s.route_grid.is_water(river[i-1].lerp(river[i],float(j)/8.0))
	check(clear,"routed segments stay out of water")
	if OS.get_environment("VC_REQUIRE_FORT")=="1":
		check(s.fort_pieces.size()==5,"five imported verified fort pieces used")
	s.draw_units()
	check(s.unit_views.size()==2,"visible 3D army agrees with simulation")
	s.show_briefing()
	check(not s.deployed,"briefing pauses match")
	s.begin("wardens")
	check(s.building_jobs.is_empty() and s.cottages.is_empty() and s.extra_workers==0,"new match resets building progression")
	print(JSON.stringify({"passed":passed,"failed":failed}))
	quit(1 if failed else 0)
