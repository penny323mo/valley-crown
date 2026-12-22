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
	var assigned:Dictionary=m.people[paid_stable.builder]
	var saved_hp:float=assigned.hp
	var saved_deadline:int=bot.plans[s].cavalry_commission_until
	assigned.hp=0.0 # Isolated lost-builder fixture, restored before any advancing tick.
	check(not bot._cavalry_response(s,g,2,bot._visible_force(s),bot._current_force(s,g)) and bot.plans[s].cavalry_commission_until==-1,"losing the stable builder clears reserved funds")
	assigned.hp=saved_hp
	bot.plans[s].cavalry_commission_until=saved_deadline
	if not check(until(m,func():return m.sites[2].done),"stable completed by normal workers"):return
	var queue_before:Array=g.bank.duplicate()
	check(bot.plans[s].cavalry_commission_until==started+A.CAVALRY_COMMISSION_TICKS,"stable commission has a finite deadline")
	var plan:Dictionary=bot.plans[s]
	var held:int=plan.cavalry_commission_until
	var stable_i:=2
	var before_queue:Array=g.bank.duplicate()
	# Policy-only expiry fixture against the same built facility and no current contacts;
	# the exactly bounded commitment cannot reopen merely because a stable exists.
	plan.cavalry_commission_until=m.ticks
	check(not bot._cavalry_response(s,g,stable_i,{"spear":0,"bow":0,"horse":0},bot._current_force(s,g)) and g.bank==before_queue,"expired purchase never reactivated by absence of visible target")
	plan.cavalry_commission_until=held
	bot._economy(s,g)
	if not check(m.sites[2].queue.size()==1 and m.sites[2].queue[0].kind=="horse","trains cavalry with normal stable queue"):return
	check([queue_before[0]-g.bank[0],queue_before[1]-g.bank[1],queue_before[2]-g.bank[2]]==price,"exact horse debit")
	if not check(until(m,func():return bot._current_force(s,g).horse==1),"normal new cavalry spawns"):return
	var horse:int=g.troop_ids[-1]
	check(m.attack(s,horse,"unit",archers[0]),"can order natural visible archer engagement from stable")
	var hostile_hp:float=m.people[archers[0]].hp
	check(until(m,func():return m.people[archers[0]].hp<hostile_hp,250),"cavalry closes and hits archer")
	print("CAVALRY n=",n," visible=",bot._visible_force(s)," natural_start=",started," end=",m.ticks," bank_before=",before," first_hit=",hostile_hp-m.people[archers[0]].hp)
func run():
	for n in [4,6]:test(n)
	print("STRATEGY_CAVALRY ",checks-fail,"/",checks)
	quit(1 if fail else 0)
