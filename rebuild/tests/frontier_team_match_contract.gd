extends SceneTree
const Core=preload("res://frontier_team_match.gd")
var passed=0
var failed=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String):
	if ok:passed+=1
	else:
		failed+=1
		printerr(label)

func economy_and_construction(n:int):
	var game=Core.new()
	check(game.setup(n),"core setup "+str(n))
	check(game.players.size()==n and game.people.size()==n*7,"seven actual starting people in every seat")
	for p in game.players:
		check(p.bank==[75,75,18] and p.worker_ids.size()==5 and p.troop_ids.size()==2,"same starting treasury and roster")
	var first:Dictionary=game.players[0]
	var ally:Dictionary=game.players[1]
	var worker:int=first.worker_ids[0]
	var opponent:Dictionary=game.players[n-1]
	check(game.allied(0,1) and not game.allied(0,n-1),"core uses actual opposed layout assignment")
	check(not game.order_move(0,ally.troop_ids[0],first.entry) and not game.gather(0,ally.worker_ids[0],first.stocks[0]),"foreign input rejected even for allied seats")
	check(not game.gather(0,worker,ally.stocks[0]),"allied stock cannot be assigned to another seat")
	check(not game.attack(0,first.troop_ids[0],"unit",ally.troop_ids[0]),"allied units cannot be targets")
	check(not game.claim(0,0),"start cannot claim hidden remote center")
	var before_self=game.bank(0)
	var before_ally=game.bank(1)
	var before_enemy=game.bank(n-1)
	check(game.build(0,worker,"barracks",0),"worker paid barracks on owned pad")
	check(game.bank(0)==[before_self[0],before_self[1]-70,before_self[2]] and game.bank(1)==before_ally and game.bank(n-1)==before_enemy,
		"building paid exactly once from the individual treasury")
	check(not game.train(0,0,"spear") and not game.build(0,worker,"barracks",0),"unbuilt facility and reserved worker reject actions")
	game.advance_ticks(80)
	check(not game.sites[0].done and game.people[worker].pos!=first.entry,"builder travels before its construction clock completes")
	game.advance_ticks(240)
	check(game.sites[0].done and game.people[worker].pos==game.sites[0].exit,"actual builder reaches and completes a paid barracks")
	for p in [first,ally,opponent]:
		check(p.deposited[0]>0 and p.deposited[1]>0 and p.deposited[2]>0,"each starting private work party deposits multiple real bundles")
	var food_total=0
	for source in first.stocks:
		var node:Dictionary=game.stock[source]
		if node.kind==0:food_total+=node.left
	var carried=0
	for who in first.worker_ids:
		var person:Dictionary=game.people[who]
		if person.material==0:carried+=person.cargo
	check(food_total+first.deposited[0]+carried==220,"private food is conserved across pile, hands and deposit")
	var prerecruit=game.bank(0)
	var count_before:int=first.troop_ids.size()
	check(game.train(0,0,"spear") and not game.train(1,0,"spear"),"only the paid facility owner can order units")
	check(game.bank(0)==[prerecruit[0]-30,prerecruit[1]-20,prerecruit[2]],"treasury charged real recruit cost")
	game.advance_ticks(55)
	check(first.troop_ids.size()==count_before,"recruit does not appear instantaneously")
	game.advance_ticks(5)
	var reinforcement:Dictionary=game.people[first.troop_ids[-1]]
	check(first.troop_ids.size()==count_before+1 and reinforcement.pos==game.facility_deployment(game.sites[0]).cell and reinforcement.kind=="spear",
		"new local reinforcement uses the facility's completed access exit")

func carrying_builder(n:int):
	var game=Core.new()
	check(game.setup(n),"fresh loaded worker match")
	var owner:Dictionary=game.players[0]
	var worker:Dictionary=game.people[owner.worker_ids[0]]
	for tick in 90:
		if worker.cargo>0:break
		game.advance_ticks()
	check(worker.cargo>0 and worker.pos!=owner.entry,"real villager already returning with gathered material")
	var cargo:int=worker.cargo
	var kind:int=worker.material
	var start:Array=game.bank(0)
	var prior:Array=owner.deposited.duplicate()
	check(game.build(0,worker.id,"barracks",0),"one order reserves a paid foundation while worker is loaded")
	if game.sites.is_empty():return
	var site:Dictionary=game.sites[0]
	check(worker.cargo==cargo and start[1]-70==game.bank(0)[1] and owner.deposited==prior,
		"cargo still in transit when foundation paid once")
	while worker.cargo>0 and game.ticks<150:
		game.advance_ticks()
	check(worker.cargo==0 and worker.pos==owner.entry and worker.mode=="build" and site.remaining==game.BUILD.barracks.seconds,
		"worker delivered at home before travel/work, no instant progress")
	check(owner.deposited[kind]>=prior[kind]+cargo,"original bundle credited to official deposit ledger")
	game.advance_ticks(320)
	check(site.done and site.builder==worker.id and game.sites.size()==1 and
		start[1]+owner.deposited[1]-prior[1]-game.bank(0)[1]==70,"same loaded builder finished same site for exactly 70 wood")

func contested_match(n:int):
	var game=Core.new()
	check(game.setup(n),"fresh team match")
	var half=floori(float(n)/2.0)
	var required=half+1
	var party:Array=[]
	for i in required:
		var seat=i%half
		var p:Dictionary=game.players[seat]
		var unit:int=p.troop_ids[floori(float(i)/float(half))]
		var destination:Vector2i=game.outposts[i].pos
		check(game.order_move(seat,unit,destination),"seat issues an actual route to a flag")
		var route:Array=game.people[unit].path
		check(route.size()>0 and route.all(func(k):return game.map.can_walk(k)),"issued route uses actual traversable topology")
		party.append([seat,unit,i])
	game.advance_ticks(200)
	for item in party:
		check(game.people[item[1]].pos==game.outposts[item[2]].pos and game.claim(item[0],item[2]),"paid claim requires arrived own troop")
	check(game.team_flags()==[required,0] and game.outposts[0].owner==0 and game.outposts[1].owner==1,"separate seat-owned flags count for one team")
	var home=game.players[0]
	var friend=game.players[1]
	var gain_id:int=game.outposts[0].stocks[0]
	var stock0:Dictionary=game.stock[gain_id]
	var bounty_before:int=stock0.left
	var scout_id:int=game.players[n-1].troop_ids[1]
	check(not game.claim(1,0) and not game.attack(1,friend.troop_ids[0],"outpost",0),"ally cannot steal or damage held allied flag")
	check(not game.gather(1,friend.worker_ids[0],gain_id),"outpost stock belongs to the capturing seat")
	var gatherer=-1
	for id in home.worker_ids:
		if game.people[id].cargo==0:
			gatherer=id
			break
	check(gatherer>=0 and game.gather(0,gatherer,gain_id),"flag owner's worker can take real outpost job")
	var opponent=n-1
	check(not game.attack(opponent,scout_id,"outpost",0),"foe outside allied scout view cannot order unseen attack")
	check(game.order_move(opponent,scout_id,game.outposts[0].pos),"opposing raider routes to visible contact")
	game.advance_ticks(240)
	check(stock0.left<bounty_before,"owner reaches and gathers outpost stock")
	var hold_before:float=game.hold[0]
	check(hold_before>10.0 and hold_before<Core.HOLD,"team hold ticks continuously but does not insta-win")
	check(game.attack(opponent,scout_id,"outpost",0),"real rival attack accepted once scouted")
	game.advance_ticks(170)
	check(game.outposts[0].owner==-1 and game.hold[0]==0.0 and game.winner==-1,
		"destroyed outpost becomes neutral and breaks the team hold")
	check(not game.claim(0,0),"a rival still physically contesting the flag blocks instant reclaim")
	check(game.order_move(opponent,scout_id,game.players[opponent].entry),"opposing raider can withdraw")
	game.advance_ticks(60)
	check(game.claim(0,0),"paid reclaim after rival leaves returns control to same seat")
	game.advance_ticks(1180)
	check(game.winner==-1,"no victory until full continuous post-reset hold")
	game.advance_ticks(21)
	check(game.winner==0 and game.reason=="territory" and game.hold[0]>=119.99,
		"combined seat-owned flags produce native 120-second team victory")
	check(not game.order_move(0,party[0][1],game.players[0].entry),"post-victory commands reject")
	print(JSON.stringify({"seats":n,"flags":game.team_flags(),"winner":game.winner,"reason":game.reason,"sim_seconds":game.time}))

# Art and navigation use the same gate width. Exercise the actual paid footprints,
# not the six suggested home yards and not manually injected blockers.
func crown_formation_route(game:RefCounted,start:Vector2i)->int:
	var dirs:Array=Core.Layout.HEX_DIRS if game.map.hex else Core.Layout.SQUARE_DIRS
	var pending:Array[Vector2i]=[start]
	var distance:Dictionary={start:0}
	var from:=0
	while from<pending.size():
		var cell:=pending[from]
		from+=1
		if cell==Vector2i.ZERO:return distance[cell]
		for delta in dirs:
			var next:Vector2i=cell+delta
			if distance.has(next) or not game._free(next):continue
			if not game.map.area(next,1).all(func(c):return game._free(c)):continue
			distance[next]=distance[cell]+1
			pending.append(next)
	return -1

func shared_crown_breathing_room(n:int):
	var game:=Core.new()
	if not game.setup(n):
		check(false,"shared-gate setup "+str(n));return
	var scouts:Array[Vector2i]=[]
	var plots:Array[Vector2i]=[]
	for seat in n:
		scouts.append(game.map.rotate(Vector2i(26,-3) if n==4 else Vector2i(23,3),seat))
		plots.append(game.map.rotate(Vector2i(20,0) if n==4 else Vector2i(21,0),seat))
		check(game.order_move(seat,game.players[seat].troop_ids[0],scouts[seat]),"gate scenario scouts route")
	var cost:int=Core.BUILD["stable"].cost[1]
	for tick in 420:
		if game.players.all(func(p):return game.people[p.troop_ids[0]].pos==scouts[p.seat] and game.bank(p.seat)[1]>=cost):break
		game.advance_ticks()
	var start:Vector2i=game.players[0].entry
	var before:=crown_formation_route(game,start)
	for seat in n:
		var wood:int=game.bank(seat)[1]
		check(game.people[game.players[seat].troop_ids[0]].pos==scouts[seat],"gate scenario scout arrives")
		check(game.build_open(seat,game.players[seat].worker_ids[0],"stable",plots[seat]) and wood-game.bank(seat)[1]==cost,
			"keep genuine strategic empty ground buildable, without an injected balance")
	for tick in 900:
		if game.sites.all(func(site):return site.done):break
		game.advance_ticks()
	check(game.sites.size()==n and game.sites.all(func(site):return site.done),"every stable completes")
	var after:=crown_formation_route(game,start)
	check(before>0 and after>0 and after<=before+2 and game._open_routes_survive(start,0),
		"all stable footprints retain a reasonably direct three-cell Crown approach")
	print(JSON.stringify({"gate_formation_lane":n,"wide_before":before,"wide_after":after}))

func run():
	var legacy=Core.new()
	check(not legacy.setup(2),"future team prototype cannot take over the live duel")
	for n in [4,6]:
		economy_and_construction(n)
		carrying_builder(n)
		contested_match(n)
		shared_crown_breathing_room(n)
	print(JSON.stringify({"passed":passed,"failed":failed,"scope":"isolated team simulation; no graphical or networking claim"}))
	quit(1 if failed else 0)
