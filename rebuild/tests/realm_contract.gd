extends SceneTree
const Match=preload("res://skirmish.gd")
const Labor=preload("res://frontier_labor.gd")
const Grid=preload("res://frontier_grid.gd")
var passed=0
var failed=0
func check(value:bool,n:String):
	if value:passed+=1
	else:failed+=1;printerr(n)
func _initialize():call_deferred("run")
func elapsed(s,seconds:float):
	for i in roundi(seconds*20.0):s.economy_tick(0.05)
func run():
	root.size=Vector2i(960,540)
	await process_frame
	var s=load("res://realm.tscn").instantiate();root.add_child(s);s.set_process(false)
	check(s.camera.current and s.start_menu.visible and not s.deployed,"3D briefing first")
	s.begin("riders")
	check(s.deployed and not s.start_menu.visible and s.m.troops.size()==2 and s.m.sides[0].faction=="riders","click-through faction selection starts 3D match")
	s.m.ai_enabled=false
	var keep_pixel:Vector2=s.camera.unproject_position(s.field(Vector2(112,280)))
	check(keep_pixel.x/maxf(root.get_visible_rect().size.x,1.0)>0.12 and keep_pixel.x/maxf(root.get_visible_rect().size.x,1.0)<0.50,"New match frames home settlement inside the left playable half")
	var first=s.m.troops[0]
	var original_goal:Vector2=first.goal
	var outside:Vector2=s.camera.unproject_position(s.field(Vector2(-18,280)))
	s.selected=[first.id]
	s.world_tap(outside)
	check(first.goal==original_goal and s.hint=="已到達地圖邊界。","Taps on the border do not queue clamped movement")
	s.arm_cottage();s.world_tap(outside)
	check(s.placement and s.building_jobs.is_empty(),"A border tap keeps placement active without creating a foundation")
	s.cancel_construction_preview();s.selected.clear()
	var old_goals:Array=s.m.troops.map(func(u):return u.goal)
	var old_rally:Vector2=s.m.sides[0].rally
	var open_point=s.camera.unproject_position(s.field(Vector2(260,315)))
	s.world_tap(open_point)
	check(s.selected.is_empty() and s.m.troops.map(func(u):return u.goal)==old_goals and s.m.sides[0].rally==old_rally and s.route_line.mesh==null,"unselected ground tap neither relocates the whole army nor changes rally")
	s.world_tap(s.camera.unproject_position(s.field(Vector2(460,371))))
	check(s.selected_site<0 and s.m.troops.map(func(u):return u.goal)==old_goals,"an unknown camp cannot be selected or command the army")
	s.selected=[first.id]
	s.world_tap(open_point)
	check(first.goal!=old_goals[0] and s.m.troops[1].goal==old_goals[1] and s.m.sides[0].rally==old_rally,"selected unit keeps direct move without changing other orders or reinforcements")
	s.selected.clear()
	var xy=Vector3(-5,0,4)
	check(s.clear_plot(xy),"open away-from-base plot allowed")
	check(not s.clear_plot(Vector3(0.25,0,1)),"water blocks building")
	var before=s.m.bank(0)
	s.place(xy)
	check(s.building_jobs.size()==1 and before[1]-s.m.bank(0)[1]==45 and s.extra_workers==0,"paid foundation, no instant working bonus")
	var duration:float=s.building_jobs[0].remaining
	elapsed(s,1.0)
	check(s.building_jobs[0].remaining==duration,"foundation does not progress while assigned builder travels")
	s.place(xy)
	check(s.building_jobs.size()==1 and before[1]-s.m.bank(0)[1]==45,"existing foundation blocks repeat payment")
	elapsed(s,13.0)
	check(s.extra_workers==0,"construction takes time")
	elapsed(s,16.0)
	check(s.extra_workers==1 and s.m.sides[0].workers[1]==3,"complete cottage adds exactly one timber worker")
	s.to_workers([4,1,0])
	check(s.m.sides[0].workers==[5,1,0],"reassign remaining six workers")
	s.train("horse")
	check(s.m.sides[0].queue.is_empty(),"no cavalry training without a stable")
	s.m.sides[0].bank[1]=150.0
	s.arm_building("stable")
	var plots=[Vector3(-8,0,2.4),Vector3(-6,0,1.6),Vector3(-4,0,1.5),Vector3(-9,0,-1.3),Vector3(-8,0,3.3)]
	var spot=Vector3.INF
	for candidate in plots:
		if s.clear_plot(candidate):spot=candidate;break
	check(spot.is_finite(),"valid real-world stable plot")
	s.place(spot)
	check(s.building_jobs.size()==1 and s.m.bank(0)[1]==66.0,"stable foundation costs exactly 84")
	elapsed(s,22.0);s.train("horse")
	check(s.m.sides[0].queue.is_empty(),"foundation cannot train before completion")
	elapsed(s,16.0);s.train("horse")
	check(s.m.sides[0].queue.size()==1 and s.m.sides[0].queue[0].has("origin"),"completed stable trains horses at its position")
	var launch:Vector2=s.m.sides[0].queue[0].origin
	for w in s.m.sides[0].queue:w.left=0.01
	s.m.step(0.05)
	check(s.m.troops.any(func(u):return u.kind=="horse" and u.pos.distance_to(launch)<10.0),"trained horse appears at stable exit")
	var bank=s.m.bank(0)
	s.labor.tick(0.05)
	check(s.labor.units.size()==11 and s.m.bank(0)==bank,"villagers appear for both sides without giving instant resources")
	var carried=false
	for i in 280:
		s.labor.tick(0.05)
		carried=carried or s.labor.units.any(func(w):return w.carry>0)
	check(carried and s.labor.delivered[0]>0,"villagers carry bundles and deposit at the settlement instead of passive credit")
	var laborer=s.labor.roster[0][0]
	s.selected_workers=[laborer.id];s.selected.clear()
	var ore=s.labor.gathering_point(0,0,2)
	var bank_before=s.m.bank(0)
	s.world_tap(s.camera.unproject_position(s.field(ore)))
	check(s.labor.manual.has(laborer.id) and s.labor.manual[laborer.id].resource==2,"selected villager receives a direct map ore order")
	check(s.m.bank(0)==bank_before and not s.labor.manual.has(s.labor.roster[0][1].id),"order is worker-specific and never makes resources instantly")

	# A picked worker can leave a task with their real load, then resume it.
	s.draw_labor()
	var original_rival:Dictionary=s.labor.roster[1][0]
	var original_rival_view:Node3D=s.labor_views[original_rival.id]
	s.m.sides[0].workers[0]+=1
	s.labor.tick(0.05);s.draw_labor()
	check(s.labor_views[original_rival.id]==original_rival_view and original_rival_view.get_meta("visual_faction")==s.m.sides[1].faction,"new player worker does not shift the other faction's existing model identity")
	s.m.sides[0].workers[0]-=1
	s.labor.tick(0.05)
	s.selected_workers=[laborer.id];s.selected.clear()
	laborer.carry=3.0;laborer.carry_kind=1;laborer.phase="home"
	var destination=Vector2(248,321)
	var original_bank:float=s.m.bank(0)[1]
	var other_ids:Array=s.labor.roster[0].filter(func(w):return w.id!=laborer.id).map(func(w):return w.id)
	s.world_tap(s.camera.unproject_position(s.field(destination)))
	check(s.labor.relocation.has(laborer.id) and s.selected_workers==[laborer.id] and not other_ids.any(func(id):return s.labor.relocation.has(id)),"selected worker alone receives a ground move and stays selected")
	elapsed(s,12.0)
	check(laborer.pos.distance_to(destination)<0.1 and laborer.carry==3.0 and s.m.bank(0)[1]>=original_bank,"relocated worker holds ground and retains carried stock")
	var moved=Vector2(laborer.pos)
	var before_delivered=s.labor.delivered[0]
	elapsed(s,3.0)
	check(laborer.pos.distance_to(moved)<0.01 and laborer.carry==3.0,"held worker does not slip back to auto-gather")
	s.world_tap(s.camera.unproject_position(s.field(ore)))
	check(not s.labor.relocation.has(laborer.id) and laborer.phase=="home" and laborer.carry==3.0,"a resource tap resumes the job and delivers the old bundle first")
	elapsed(s,10.0)
	check(laborer.carry!=3.0 and s.labor.delivered[0]>=before_delivered+3.0,"resumed worker fully deposits the carried material without losing it")
	var trade=Match.new()
	var depot_labor=Labor.new(trade,Grid.new(true))
	var index=1
	var deposit=Match.SITES[index]+Vector2(10,8)
	trade.site_state[index].owner=0
	var supply={"node":index,"team":0,"home":Match.SITES[0],"pos":deposit,
		"target":Vector2.INF,"route":PackedVector2Array(),"phase":"home","carry_kind":1,"carry":6.0}
	var timber:float=trade.bank(0)[1]
	depot_labor.act(supply,0.05)
	check(trade.bank(0)[1]==timber+6.0 and depot_labor.delivered[0]==6.0,"owned frontier camp immediately accepts delivery when the carrier physically arrives")
	supply.phase="home";supply.carry=6.0;trade.site_state[index].owner=1
	depot_labor.act(supply,0.05)
	check(trade.bank(0)[1]==timber+6.0 and supply.carry==6.0 and supply.target==supply.home,"captured camp cannot credit either team; carrier routes to friendly keep")

	s.selected_workers.clear()

	var lanes=[[Vector2(300,310),Vector2(690,300),false],[Vector2(300,161),Vector2(690,156),true]]
	for lane in lanes:
		var route=s.route_grid.route(lane[0],lane[1])
		var from:Vector2=lane[0]
		var clear=true;var crossed=false
		for at in route:
			for j in range(1,31):
				var q=from.lerp(at,float(j)/30.0)
				clear=clear and not s.route_grid.is_water(q)
				if s.route_grid.channel(q):
					crossed=crossed or (s.route_grid.ford_ground(q) if lane[2] else q.y>=354.0 and q.y<=383.0)
			from=at
		check(clear and crossed,"crosses the appropriate bridge or ford without stepping in deep water")
	check(s.route_grid.movement_at(Vector2(451,144),false)<s.route_grid.movement_at(Vector2(451,144),true),"horses and foot troops ford differently")
	var probe=preload("res://skirmish.gd").new()
	probe.ai_enabled=false
	probe.spawn(0,"bow");probe.spawn(1,"spear");probe.spawn(1,"bow")
	var chosen=probe.troops[0];var rear=probe.troops[1];var mark=probe.troops[2]
	chosen.pos=Vector2(320,220);rear.pos=Vector2(354,220);mark.pos=Vector2(396,220)
	probe.player_can_see=func(_p):return false
	check(not probe.focus_enemy(0,[chosen.id],mark.id),"unseen hostile cannot be commanded as a tracked target")
	probe.player_can_see=func(_p):return true
	check(probe.focus_enemy(0,[chosen.id],mark.id),"visible enemy takes explicit command priority")
	probe.step(0.05)
	check(mark.hp<66 and rear.hp==95,"focused archer hits commanded enemy instead of closer distractor")
	if OS.get_environment("VC_REQUIRE_FORT")=="1":
		check(s.fort_pieces.size()==5,"five imported verified fort pieces used")
	if OS.get_environment("VC_REQUIRE_SETTLEMENT_MODELS")=="1":
		check(s.settlement.ready_count()==5,"all five authored settlement models imported; no debug geometry in asset-gated build")
	s.draw_units()
	check(s.unit_views.size()==3,"visible 3D army agrees with simulation")
	s.show_briefing()
	check(not s.deployed,"briefing pauses match")
	s.begin("wardens")
	check(s.building_jobs.is_empty() and s.cottages.is_empty() and s.extra_workers==0,"new match resets building progression")
	check(not s.m.enqueue(1,"bow"),"enemy also cannot train without a finished barracks")
	var enemy_before=s.m.bank(1)[1]
	s.m.now=2.0;s.enemy_economy()
	check(s.building_jobs.size()==1 and s.building_jobs[0].team==1 and s.m.bank(1)[1]==enemy_before-70.0,"enemy pays the same barracks price")
	elapsed(s,33.0)
	check(s.enemy_facilities.has("barracks"),"enemy barracks completes with actual worker labor")
	check(s.m.enqueue(1,"bow"),"enemy paid trained unit requires finished barracks and newly delivered timber")
	s.m.now=s.MATCH_LIMIT
	s.check_session_result()
	check(s.m.winner==s.DRAW and s.results_menu.visible,"no objective advantage at dusk is an explicit draw")
	s.begin("wardens")
	s.m.site_state[1].owner=0;s.m.now=s.MATCH_LIMIT
	s.check_session_result()
	check(s.m.winner==0 and s.m.victory_reason=="time_camps","one more frontier camp wins a deadline tiebreak")
	s.begin("riders")
	check(not s.results_menu.visible and s.m.now==0.0 and s.m.winner==-1,"rematch clears the complete battle")


	print(JSON.stringify({"passed":passed,"failed":failed}))
	quit(1 if failed else 0)
