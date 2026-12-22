extends SceneTree
const M=preload("res://frontier_team_match.gd")
const A=preload("res://frontier_team_ai.gd")
var fail:=0
var checks:=0
func _initialize():call_deferred("run")
func check(b:bool,s:String)->bool:
	checks+=1
	if not b:fail+=1;printerr("FAIL ",s)
	return b
func until(m, condition:Callable, limit:int=1600)->bool:
	for i in limit:
		if condition.call():return true
		m.advance_ticks()
	return condition.call()
func build_one(m,seat:int,kind:String)->int:
	for i in m.map.seats[seat].yards.size():
		for w in m.players[seat].worker_ids:
			if m.build(seat,w,kind,i):return m.sites.size()-1
	return -1
func stages(m,worker:int,node:int,seat:int)->bool:
	return until(m,func():return m.gather(seat,worker,node),100)
func test(n:int):
	var m:=M.new()
	if not check(m.setup(n),"setup"):return
	var s:=1 # AI owns this seat; player/economy orders use the same legal costs.
	var e:int=0
	if m.allied(s,e):
		for p in m.players:
			if not m.allied(s,p.seat):e=p.seat;break
	var g:Dictionary=m.players[s]
	var human:Dictionary=m.players[e]
	var bot:=A.new(m,e,91245)
	if not check(stages(m,g.worker_ids[4],g.stocks[5],s),"normal wood allocation"):return
	if not check(stages(m,human.worker_ids[4],human.stocks[5],e),"normal human wood allocation"):return
	var friend:int=build_one(m,s,"barracks")
	var foe:int=build_one(m,e,"barracks")
	if not check(friend>=0 and foe>=0,"real barracks payments"):return
	if not check(until(m,func():return m.sites[foe].done and m.sites[friend].done),"both barracks are completed"):return
	for i in 2:
		if not check(until(m,func():return m.train(e,foe,"bow")),"normal paid archers"):return
	if not check(until(m,func():return human.troop_ids.size()==4),"three archers trained including starter"):return
	var archers:Array=human.troop_ids.filter(func(id):return m.people[id].kind=="bow")
	var price:Array=M.UNIT.horse.cost
	var roof:Array=M.BUILD.stable.cost
	if not check(until(m,func():return [0,1,2].all(func(r):return g.bank[r]>=price[r]+roof[r]+M.CLAIM_PRICE[r])),"naturally financed stable, horse and claim"):return
	if not check(bot._visible_force(s).bow==0,"paid enemy archers still hidden"):return
	# One pure function at equal banks: no hidden-pressure decision or spend.
	var hidden_bank:Array=g.bank.duplicate()
	check(not bot._cavalry_response(s,g,-1,bot._visible_force(s),bot._current_force(s,g)) and g.bank==hidden_bank and m.sites.size()==2,"hidden paid archers do not trigger cavalry spend")
	var goal:=Vector2i.ZERO
	for p in m.map.area(g.entry,7):
		if m.map.distance(p-g.entry)>=5 and m._visible(s,p) and m.order_move(e,archers[0],p):
			goal=p;break
	if not check(goal!=Vector2i.ZERO,"visible edge of defender territory reachable"):return
	for id in archers:check(m.order_move(e,id,goal),"normal archer migration order")
	if not check(until(m,func():return archers.all(func(id):return m.people[id].pos==goal)),"ordinary concentration reaches defender visibility"):return
	check(bot._visible_force(s).bow==3,"bot sees three paid/starting archers only")
	var before:Array=g.bank.duplicate()
	var two:=bot._visible_force(s).duplicate()
	two.bow=2 # Policy-only threshold check, separate from the actual three contacts above.
	check(not bot._cavalry_response(s,g,-1,two,bot._current_force(s,g)) and g.bank==before,"two visible archers do not trigger")
	var spear_field:=bot._visible_force(s).duplicate()
	spear_field.spear=3 # Policy-only check for a mixed force; no extra unit was inserted.
	check(not bot._cavalry_response(s,g,-1,spear_field,bot._current_force(s,g)) and g.bank==before,"balanced spear/bow force does not justify horse investment")
	g.bank[1]=roof[1]+price[1]+M.CLAIM_PRICE[1]-1 # Boundary fixture, immediately restored.
	check(not bot._cavalry_response(s,g,-1,bot._visible_force(s),bot._current_force(s,g)) and not bot.plans[s].cavalry_commission_until>m.ticks and m.sites.size()==2,"one wood short of keeping claim reserve declines stable")
	g.bank[1]=before[1]
	var started:int=m.ticks
	bot._economy(s,g)
	if not check(m.sites.size()==3 and m.sites[2].kind=="stable" and m.sites[2].owner==s,"bot chooses exact one normal stable over infantry"):return
	check(g.bank[1]==before[1]-84 and g.bank[0]==before[0] and g.bank[2]==before[2],"stable paid normally")
	check(m.sites[friend].queue.is_empty(),"no infantry spend on same decision")
	var paid_stable:Dictionary=m.sites[2]
	var old:int=paid_stable.builder
	if not check(until(m,func():return paid_stable.remaining<22.0,100) and not paid_stable.done,"paid stable partially complete before casualty"):return
	var substitute:int=-1
	# Match fixture: first paid foundation exists and then its worker is lost.
	# All cash, training, movement and contact up to this point are ordinary.
	m.people[old].hp=0.0
	for id in g.worker_ids:
		if id==old:continue
		var worker:Dictionary=m.people[id]
		if worker.hp>0 and worker.cargo==0:
			substitute=id
			worker.mode="idle"
			break
	if not check(substitute>=0,"reachable idle unloaded replacement"):return
	var before_debit:Array=g.bank.duplicate()
	var footprint:Dictionary=m.blockers.duplicate()
	var remaining:float=paid_stable.remaining
	bot._economy(s,g)
	var resumed:bool=paid_stable.builder==substitute
	check(resumed,"AI resumes stable with idle worker")
	var queued:Array=m.sites[friend].queue
	var permitted:Array=[0,0,0] if queued.is_empty() else M.UNIT[queued[0].kind].cost
	check([before_debit[0]-g.bank[0],before_debit[1]-g.bank[1],before_debit[2]-g.bank[2]]==permitted,"reassignment charges zero apart from any independently verified infantry queue")
	check(m.sites.size()==3 and m.blockers==footprint and paid_stable.remaining==remaining,"same paid stable, footprint and exact partial work")
	if resumed:
		bot._economy(s,g)
		check(paid_stable.builder==substitute and paid_stable.remaining==remaining,"active replacement is not stolen or reset by subsequent decisions")
	check(bot.plans[s].cavalry_commission_until==-1,"no renewed horse commitment solely on recovery")
	var done:=until(m,func():return paid_stable.done,450)
	check(done,"original stable finishes after advancing ordinary ticks")
	print("STABLE_RECOVERY ",[n,old,substitute,paid_stable.builder,resumed,done,m.ticks,remaining,paid_stable.remaining])
	if done:
		check(until(m,func():return bot._visible_force(s).bow>=3,20),"three archer contacts remain")
		for i in 100:
			bot._economy(s,g)
			if not paid_stable.queue.is_empty():break
			m.advance_ticks()
		check(not paid_stable.queue.is_empty() and paid_stable.queue[0].kind=="horse","normal horse queues only while visible need persists")
		check(until(m,func():return bot._current_force(s,g).horse==1),"normal new cavalry spawns")

func barracks_recovery(n:int):
	var m:=M.new()
	if not check(m.setup(n),"barracks setup"):return
	var s:=1
	var g:Dictionary=m.players[s]
	var bot:=A.new(m,0,11841)
	var b:int=build_one(m,s,"barracks")
	if not check(b>=0,"ordinary first barracks payment"):return
	var site:Dictionary=m.sites[b]
	var old:int=site.builder
	m.people[old].hp=0.0
	var before:Array=g.bank.duplicate()
	var remaining:float=site.remaining
	bot.update() # tick zero should not act
	m.advance_ticks()
	before=g.bank.duplicate()
	bot.update()
	check(g.bank==before and m.sites.filter(func(row):return row.owner==s).size()==1 and site.remaining==remaining,"barracks reassignment charges nothing and retains exact work")
	check(site.builder!=old,"normal update autonomously reassigns barracks")
	var done:=until(m,func():return site.done,450)
	check(done,"original barracks completes")
	print("BARRACKS_RECOVERY ",[n,old,site.builder,done,m.ticks])
func run():
	for n in [4,6]:
		test(n)
		barracks_recovery(n)
	print("AI_CONSTRUCTION ",checks-fail,"/",checks)
	quit(1 if fail else 0)
