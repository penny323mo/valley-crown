extends SceneTree
const Match=preload("res://frontier_team_match.gd")
const BUILD_SEQUENCE=["barracks","stable","barracks","barracks"]
const BUILD_PADS=[0,1,2,3]
var failures=0

func _initialize():call_deferred("run")

func check(ok:bool,label:String)->bool:
	if not ok:
		failures+=1
		printerr(label)
	return ok

func tick_until(g:RefCounted,ready:Callable,max_ticks:int)->bool:
	for i in maxi(max_ticks,1):
		if ready.call():return true
		g.advance_ticks()
	return ready.call()

func only_owner_sites(g:RefCounted,seat:int)->Array:
	var found:Array=[]
	for idx in g.sites.size():
		if g.sites[idx].owner==seat:found.append(idx)
	return found

func measure(g:RefCounted,seat:int)->Dictionary:
	var p:Dictionary=g.players[seat]
	var neutral:int=g._search(p.entry,[Vector2i.ZERO]).get("cells",[]).size()
	var rival:int=9999
	for other in g.players:
		if g.allied(seat,other.seat):continue
		var route:Dictionary=g._search(p.entry,[other.entry])
		if not route.is_empty():rival=mini(rival,route.cells.size())
	var approach:Array=[]
	for id in p.stocks:
		var pile:Dictionary=g.stock[id]
		var route:Dictionary=g._search(p.entry,g.map.area(pile.pos,3))
		approach.append(-1 if route.is_empty() else route.cells.size())
	return {"neutral_steps_from_entry":neutral,"rival_steps_from_entry":rival,"resource_steps_from_entry":approach}

func run_case(count:int):
	var g:=Match.new()
	if not check(g.setup(count),"setup "+str(count)):return
	var opening_forests:Array=[]
	for player in g.players:
		var a:Dictionary=g.stock[player.stocks[1]]
		var b:Dictionary=g.stock[player.stocks[4]]
		if not check(a.id!=b.id and a.pos!=b.pos and a.owner==player.seat and b.owner==player.seat and a.kind==1 and b.kind==1 and a.left==140 and b.left==140,"Expected two distinct own finite forests per seat"):return
		var first:Dictionary=g._search(player.entry,g.map.area(a.pos,3))
		var second:Dictionary=g._search(player.entry,g.map.area(b.pos,3))
		var expected_near:int=10 if count==4 else 9
		if not check(not first.is_empty() and not second.is_empty() and first.cells.size()==expected_near and second.cells.size()==20,"Opening forest routes differ from the authored per-seat layout"):return
		opening_forests.append([first.cells.size(),second.cells.size()])
	var roles:Array[int]=[0,floori(float(count)*0.5)]
	if OS.get_environment("VC_STRESS_DEFAULT_GATHER")!="1":
		for seat in roles:
			if not check(g.gather(seat,g.players[seat].worker_ids[3],g.players[seat].stocks[4]),"route worker to second real wood stock"):return
	var normal:Array=[measure(g,roles[0]),measure(g,roles[1])]
	if not check(normal[0]==normal[1],"baseline not mirrored "+str(normal)):return
	for i in BUILD_SEQUENCE.size():
		var kind:String=BUILD_SEQUENCE[i]
		var cost:int=Match.BUILD[kind].cost[1]
		if not check(tick_until(g,func():return roles.all(func(seat):return g.bank(seat)[1]>=cost),3000),"wood short before paid build "+str([count,i,g.bank(roles[0]),g.bank(roles[1])])):return
		for seat in roles:
			var worker:int=g.players[seat].worker_ids[0]
			var before:int=g.bank(seat)[1]
			if not check(g.build(seat,worker,kind,BUILD_PADS[i]),"paid place rejected "+str([count,seat,i,g.time])):return
			check(before-g.bank(seat)[1]==cost,"incorrect paid cost")
		if not check(tick_until(g,func():return g.sites[2*i].done and g.sites[2*i+1].done,2000),"construction timed out "+str([count,i,g.time])):return
	var final:Array=[measure(g,roles[0]),measure(g,roles[1])]
	var destinations:Dictionary={}
	var spawn_report:Array=[]
	for seat in roles:
		var seat_sites:Array=only_owner_sites(g,seat)
		for facility in seat_sites.slice(0,2):
			var kind:String="spear" if g.sites[facility].kind=="barracks" else "horse"
			var cost:Array=Match.UNIT[kind].cost
			if not check(tick_until(g,func():return range(3).all(func(i):return g.bank(seat)[i]>=cost[i]),2200),"paid post-build production unaffordable "+str([count,seat,kind,g.bank(seat)])):return
			var prior:Array=g.players[seat].troop_ids.duplicate()
			if not check(g.train(seat,facility,kind),"train order refused"):return
			if not check(tick_until(g,func():return g.players[seat].troop_ids.size()>prior.size(),1800),"training exit stalled"):return
			var troop:int=g.players[seat].troop_ids.back()
			var s:Dictionary=g.sites[facility]
			var target:Vector2i=Vector2i.ZERO if kind=="spear" else g.players[seat].entry
			var actual_spawn:Vector2i=g.people[troop].pos
			if not check(g.order_move(seat,troop,target),"post-build transit has no route "+str([count,seat,kind,target])):return
			destinations[troop]=target
			spawn_report.append({"seat":seat,"kind":kind,"yard":str(s.pos),"spawn":str(actual_spawn),"move_steps":g.people[troop].path.size()})
	if not check(tick_until(g,func():return destinations.keys().all(func(id):return g.people[id].pos==destinations[id]),2200),"post-build transit timed out"):return
	print("SETTLEMENT_STRESS ",JSON.stringify({"seats":count,"opening_forest_routes":opening_forests,"mirrored_seats":roles,"bank":[g.bank(roles[0]),g.bank(roles[1])],"deposited":[g.players[roles[0]].deposited,g.players[roles[1]].deposited],"sim_seconds":g.time,"baseline":normal,"post_four":final,"exits":spawn_report,"full_transit":true}))

func run():
	for count in [4,6]:run_case(count)
	quit(1 if failures else 0)
