extends SceneTree
const VIEW=preload("res://frontier_team_view.tscn")
var bad:=0
func _initialize():call_deferred("run")
func need(ok:bool,reason:String):
	if not ok:bad+=1;printerr("FAIL ",reason)
func tap(v,p:Vector2i):
	for phase in [true,false]:
		var e:=InputEventScreenTouch.new()
		e.index=0
		e.position=v.camera.unproject_position(v.where(p))
		e.pressed=phase
		v._unhandled_input(e)
func run():
	root.size=Vector2i(844,390)
	var v=VIEW.instantiate()
	v.enable_bots=false
	root.add_child(v)
	v.set_process(false)
	for n in [4,6]:
		v.open_map(n)
		var m=v.sim
		var half_turn:int=2 if n==4 else 3
		for i in m.outposts.size():
			var spot:Dictionary=m.outposts[i]
			var opposite:int=0 if i==0 else (i-1+int(n/2.0))%n+1
			var mirror:Array=m.outposts[opposite].stocks.map(func(id):return m.stock[id])
			var totals:=[0,0,0]
			var distance:PackedInt32Array=m.map.distances_from(spot.pos)
			for id in spot.stocks:
				var node:Dictionary=m.stock[id]
				need(node.owner==-1 and node.source==i,"initial flag stock neutral")
				need(m.map.can_walk(node.pos) and distance[m.map.index(node.pos)]==4,"socket is four normal steps")
				need(mirror.any(func(q):return q.pos==m.map.rotate(node.pos,half_turn) and q.kind==node.kind and q.left==node.left),"same-kind opposed resource symmetry")
				need(v.resource_views.has(id) and v.resource_views[id].all(func(res):return not res.visible),"neutral stock not prematurely rendered")
				totals[node.kind]+=node.left
			need(totals==[50,50,20],"exact old aggregate stock per flag")
		var home=m.players[0]
		var s=m.outposts[1]
		var troop:int=home.troop_ids[0]
		var claim_stage:Vector2i=s.pos+Vector2i(0,-3)
		var opponent:int=n-1
		var enemy:int=m.players[opponent].troop_ids[0]
		need(m.order_move(0,troop,claim_stage),"ordinary scout movement")
		for tick in 220:
			if m.people[troop].pos==claim_stage:break
			m.advance_ticks()
		v.camera.size=18.0
		var at:Vector3=v.where(s.pos)
		v.jump_map(Vector2(at.x,at.z))
		v.refresh(0)
		v.selected=troop
		var bank: Array=home.bank.duplicate()
		tap(v,s.pos)
		need(s.owner==0 and home.bank[0]==bank[0]-15 and home.bank[1]==bank[1]-25,"flag tap ordinary price")
		v.refresh(0)
		var visible_ids: Array=s.stocks.filter(func(id):return v.resource_views.has(id) and v.resource_views[id].all(func(res):return res.visible))
		need(visible_ids.size()==3,"three claimed stocks visible together")
		var food:Dictionary=m.stock[s.stocks[0]]
		var wood:Dictionary=m.stock[s.stocks[1]]
		var iron:Dictionary=m.stock[s.stocks[2]]
		var ready:Array=[]
		for tick in 180:
			for w in home.worker_ids:
				if m.people[w].cargo==0 and not ready.has(w):
					if m.order_move(0,w,m.people[w].pos):ready.append(w)
			if ready.size()==5:break
			m.advance_ticks()
		need(ready.size()==5,"ordinary cargo finishes and workers can stop")
		if ready.size()<2:continue
		var starts:Array=[home.deposited[1],home.deposited[2]]
		for i in 2:
			var node:Dictionary=[wood,iron][i]
			var pick:int=ready[i]
			v.selected=pick
			tap(v,node.pos)
			need(m.people[pick].job==node.id,"touch selects exact kind while food remains %s"%node.kind)
		var wood_at:int=m.ticks
		var wood_res:=0
		var iron_res:=0
		var depleted_realtime:=false
		for tick in 220:
			m.advance_ticks()
			wood_res=50-wood.left
			iron_res=20-iron.left
			if wood_res>=6 and iron_res>=6 and home.deposited[1]>=starts[0]+6 and home.deposited[2]>=starts[1]+6:
				depleted_realtime=true;break
		need(depleted_realtime and food.left==50,"separate paid cargo without food depletion")
		need(m.live_flag_stock_at(wood.pos) and m.live_flag_stock_at(iron.pos), "active sockets reserved for foundations")
		need(m.map.can_walk(iron.pos) and not m.blockers.has(iron.pos),"socket does not impede movement")
		# Occupancy-only fixture: isolate one visible ore socket but not its flag.
		# Do not mutate economy or route topology in the live match after this assertion.
		var saved:Dictionary=m.blockers.duplicate()
		for step in (m.map.HEX_DIRS if n==6 else m.map.SQUARE_DIRS):
			m.blockers[iron.pos+step]=true
		need(m._open_routes_survive(home.entry),"normal routes and flag remain reachable in isolation fixture")
		need(not m._open_routes_survive(home.entry,0),"visible live ore cannot be walled off")
		m.blockers=saved
		for tick in 170:
			if iron.left==0:break
			m.advance_ticks()
		need(iron.left==0 and not m.live_flag_stock_at(iron.pos),"real exhausted socket releases its foundation reservation")
		need(m.live_flag_stock_at(wood.pos),"different live stock still reserved")
		need(not m.gather(opponent,m.players[opponent].worker_ids[0],wood.id),"hostile harvest denied")
		need(not m.gather(1,m.players[1].worker_ids[0],wood.id),"ally cannot steal seat stock")
		need(m.order_move(opponent,enemy,s.pos),"real enemy can approach flag")
		m.advance_ticks(140)
		need(m.attack(opponent,enemy,"outpost",1),"other seat issues legitimate attack")
		m.advance_ticks(150)
		v.refresh(0)
		need(s.owner==-1 and wood.owner==-1 and iron.owner==-1,"real flag loss revokes both resources")
		need(v.resource_views[wood.id].all(func(res):return not res.visible),"neutral stocks hidden again")
		var supply_before:Array=[food.left,wood.left,iron.left]
		need(m.order_move(0,troop,home.entry),"defender can retreat when flag lost")
		m.advance_ticks(150)
		var rival_bank:Array=m.players[opponent].bank.duplicate()
		need(m.claim(opponent,1),"enemy can pay to capture vacated neutral flag")
		need(m.players[opponent].bank[0]==rival_bank[0]-15 and m.players[opponent].bank[1]==rival_bank[1]-25,"new owner pays normal claim price")
		need(wood.owner==opponent and iron.owner==opponent and [food.left,wood.left,iron.left]==supply_before,"loss and recapture preserve depleted pools")
		print("MIDGAME ",n," capture and recapture paid, wood=",wood_res," iron=",iron_res," elapsed=",m.ticks-wood_at," errors ",bad)
	quit(1 if bad else 0)
