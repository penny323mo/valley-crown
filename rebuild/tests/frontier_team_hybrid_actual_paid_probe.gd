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

func width3_crown(g:RefCounted,start:Vector2i)->int:
	var dirs:Array=Match.Layout.HEX_DIRS if g.map.hex else Match.Layout.SQUARE_DIRS
	var dist:Dictionary={start:0}
	var queue:Array[Vector2i]=[start]
	var i:int=0
	while i<queue.size():
		var p:=queue[i]
		i+=1
		if p==Vector2i.ZERO:return dist[p]
		for delta in dirs:
			var next:Vector2i=p+delta
			if dist.has(next) or not g._free(next):continue
			if not g.map.area(next,1).all(func(c):return g._free(c)):continue
			dist[next]=dist[p]+1
			queue.append(next)
	return -1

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
	return {"neutral_steps_from_entry":neutral,"rival_steps_from_entry":rival,"resource_steps_from_entry":approach,"width3_crown":width3_crown(g,p.entry)}

func extra_pair(g:RefCounted,count:int,seat:int)->bool:
	# The four historical paid sites above use earned money. A further two
	# costs exceed the available starting forests so give explicitly labelled
	# fixture funds here, only after normal completion/training/transit.
	var player:Dictionary=g.players[seat]
	var pad_a:=Vector2i(30,-5) if count==4 else Vector2i(58,-6)
	var pad_b:=Vector2i(49,-1) if count==4 else Vector2i(61,0)
	pad_a=g.map.rotate(pad_a,seat)
	pad_b=g.map.rotate(pad_b,seat)
	var pair=[["barracks",pad_a],["stable",pad_b]]
	var deposits_before:Array=player.deposited.duplicate()
	var paid_total:int=0
	player.bank[1]+=154
	for item in pair:
		var kind:String=item[0]
		var cell:Vector2i=item[1]
		var mask:Array=g.site_footprint(kind,cell)
		if not check(g.map.distance(cell-player.entry)<=10 and g._visible(seat,cell),"extra plot not visible from unmodified home sight"):return false
		for pad in g.map.seats[seat].yards:
			if not check(g.map.distance(cell-pad)>g.map.yard_radius and not mask.any(func(c):return c in g.site_footprint(kind,pad,true)),"additional plot overlaps one of original six yard choices"):return false
		# The boundary must actually be scouted before any paid placement.
		if not mask.all(func(p):return g._visible(seat,p)):
			var horse:int=player.troop_ids.back()
			var scouted:=false
			for target in g.site_contact(kind,cell):
				if not g._free(target) or g.people.values().any(func(a):return a.hp>0.0 and a.pos==target):continue
				if not mask.all(func(p):return g.map.distance(target-p)<=8):continue
				if not g.order_move(seat,horse,target):continue
				if not check(tick_until(g,func():return g.people[horse].pos==target,1200),"scout did not arrive"):return false
				scouted=true
				break
			if not check(scouted and mask.all(func(p):return g._visible(seat,p)),"paid plot edge not scouted"):return false
		var worker:int=player.worker_ids[0]
		var before:int=g.bank(seat)[1]
		var cost:int=Match.BUILD[kind].cost[1]
		if not check(g.build_open(seat,worker,kind,cell),"visible fixture-funded extra build rejected "+str([count,seat,kind,cell])):return false
		if not check(before-g.bank(seat)[1]==cost,"extra build ledger wrong"):return false
		paid_total+=cost
		var site:Dictionary=g.sites[g.people[worker].job]
		if not check(not site.legacy_pad and site.exit in g.site_contact(kind,cell),"off-pad contact not on authored physical ring"):return false
		if not check(tick_until(g,func():return site.done,1800),"fixture-funded construction timed out"):return false
	var expected:int=48 if count==4 else 56
	if not check(width3_crown(g,player.entry)==expected and g._open_routes_survive(player.entry),"six paid sites degraded route"):return false
	print("EXTRA_PAIR_FIXTURE ",JSON.stringify({"count":count,"seat":seat,"fixture_wood":154,"deposited_before":deposits_before,"deposited_after":player.deposited,"paid":paid_total,"hall":str(pad_a),"stable":str(pad_b),"width3":expected}))
	return true

func run_case(count:int,first_seat:int):
	var g:=Match.new()
	if not check(g.setup(count),"setup "+str(count)):return
	var opening_forests:Array=[]
	for player in g.players:
		var a:Dictionary=g.stock[player.stocks[1]]
		var b:Dictionary=g.stock[player.stocks[4]]
		if not check(a.id!=b.id and a.pos!=b.pos and a.owner==player.seat and b.owner==player.seat and a.kind==1 and b.kind==1 and a.left==140 and b.left==140,"Expected two distinct own finite forests per seat"):return
		var first:Dictionary=g._search(player.entry,g.map.area(a.pos,3))
		var second:Dictionary=g._search(player.entry,g.map.area(b.pos,3))
		if not check(not first.is_empty() and not second.is_empty() and first.cells.size()==(10 if count==4 else 9) and second.cells.size()==20,"Opening forest travel differs by seat"):return
		if not check(g.people[player.worker_ids[2]].job==a.id and g.people[player.worker_ids[3]].job==b.id,"default wood split changed"):return
		opening_forests.append([first.cells.size(),second.cells.size()])
	var roles:Array[int]=[first_seat,first_seat+floori(float(count)*0.5)]
	
	# Default opening lumber split; no manual retask or injected resources.
	var normal:Array=[measure(g,roles[0]),measure(g,roles[1])]
	if not check(normal[0]==normal[1],"baseline not mirrored "+str(normal)):return
	for i in BUILD_SEQUENCE.size():
		var kind:String=BUILD_SEQUENCE[i]
		var cost:int=Match.BUILD[kind].cost[1]
		if not check(tick_until(g,func():return roles.all(func(seat):return g.bank(seat)[1]>=cost),3000),"wood short before paid build "+str([count,i,g.bank(roles[0]),g.bank(roles[1])])):return
		var pending:Array[int]=roles.duplicate()
		if OS.get_environment("VC_STRESS_REVERSE_PAIRS")=="1":pending.reverse()
		for attempt in 160:
			for seat in pending.duplicate():
				var worker:int=g.players[seat].worker_ids[0]
				var before:int=g.bank(seat)[1]
				if g.build(seat,worker,kind,BUILD_PADS[i]):
					check(before-g.bank(seat)[1]==cost,"incorrect paid cost")
					pending.erase(seat)
					if attempt>0 or (count==6 and first_seat==2 and i==1):print("SETTLEMENT_RETRY ",JSON.stringify({"seat":seat,"phase":i,"seconds":g.time,"wait_ticks":attempt}))
					continue
				check(before==g.bank(seat)[1],"failed build charged resources")
				if attempt==80:
					var center:Vector2i=g.map.seats[seat].yards[BUILD_PADS[i]]
					var ring:Array=g.site_contact(kind,center,true)
					var escape:Dictionary=g._search(g.people[worker].pos,ring)
					if not check(not escape.is_empty() and g.order_move(seat,worker,escape.goal),"cannot manually vacate occupied footprint"):return
					print("SETTLEMENT_ORDER_MOVE ",JSON.stringify({"seat":seat,"time":g.time,"worker":worker,"pos":str(g.people[worker].pos),"to":str(escape.goal)}))
				if attempt>0:continue
				var center:Vector2i=g.map.seats[seat].yards[BUILD_PADS[i]]
				var footprint:Array=g.site_footprint(kind,center,true)
				var occupied:Array=[]
				var other_pads:Array=[]
				for a in g.people.values():
					if a.hp>0 and a.pos in footprint:occupied.append({"id":a.id,"seat":a.seat,"kind":a.kind,"mode":a.mode,"pos":str(a.pos),"goal":str(a.goal),"job":a.job,"phase":a.phase})
				for pad in g.map.seats[seat].yards.size():
					if pad==BUILD_PADS[i] or pad in g.players[seat].pledges:continue
					var test_footprint:Array=g.site_footprint(kind,g.map.seats[seat].yards[pad],true)
					if test_footprint.all(func(c):return g._free(c)) and not g.people.values().any(func(a):return a.hp>0 and a.pos in test_footprint):
						other_pads.append(pad)
				print("SETTLEMENT_REJECT ",JSON.stringify({"seats":count,"seat":seat,"phase":i,"seconds":g.time,"center":str(center),"bank":g.bank(seat),"occupied":occupied,"fixed_blocked":footprint.filter(func(c):return not g._free(c)).size(),"worker_job":g.people[worker].mode,"alternate_empty_pads":other_pads}))
			if pending.is_empty():break
			g.advance_ticks()
		if not check(pending.is_empty(),"paid placement still rejected after waiting then legal move "+str([count,pending,i])):return
		if not check(tick_until(g,func():return g.sites[2*i].done and g.sites[2*i+1].done,2000),"construction timed out "+str([count,i,g.time])):return
	var final:Array=[measure(g,roles[0]),measure(g,roles[1])]
	for j in roles.size():
		if not check(final[j].width3_crown>0 and final[j].width3_crown<=normal[j].width3_crown,"paid builds degraded strict width-3 Crown route: "+str([count,roles[j],normal[j],final[j]])):return
		if not check(g._open_routes_survive(g.players[roles[j]].entry),"paid builds sealed any other entry, flag or remaining stock"):return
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
			if not check(actual_spawn in g.site_contact(s.kind,s.pos,true) and g._free(actual_spawn),"paid unit not spawned on safe authored perimeter"):return
			var exit_dirs:Array=Match.Layout.HEX_DIRS if g.map.hex else Match.Layout.SQUARE_DIRS
			var exit_open_neighbors:int=exit_dirs.filter(func(d):return g._free(actual_spawn+d)).size()
			if not check(g.order_move(seat,troop,target),"post-build transit has no route "+str([count,seat,kind,target])):return
			destinations[troop]=target
			spawn_report.append({"seat":seat,"kind":kind,"yard":str(s.pos),"spawn":str(actual_spawn),"move_steps":g.people[troop].path.size(),"exit_open_neighbors":exit_open_neighbors})
	if not check(tick_until(g,func():return destinations.keys().all(func(id):return g.people[id].pos==destinations[id]),2200),"post-build transit timed out"):return
	print("SETTLEMENT_STRESS ",JSON.stringify({"seats":count,"opening_forest_routes":opening_forests,"mirrored_seats":roles,"bank":[g.bank(roles[0]),g.bank(roles[1])],"deposited":[g.players[roles[0]].deposited,g.players[roles[1]].deposited],"sim_seconds":g.time,"baseline":normal,"post_four":final,"exits":spawn_report,"full_transit":true}))

	for seat in roles:
		if not extra_pair(g,count,seat):return

func run():
	for count in [4,6]:
		for first_seat in floori(float(count)*0.5):run_case(count,first_seat)
	quit(1 if failures else 0)

