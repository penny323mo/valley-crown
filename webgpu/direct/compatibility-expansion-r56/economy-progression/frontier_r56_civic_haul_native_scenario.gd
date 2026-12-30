extends RefCounted
## Future bounded native-only scenario, currently NOT executed. Each map
## runs on its own exact preexisting source/import closure. No fake bank,
## actor, stock, phase, timestamp or command assignment. Only actual APIs.
const MatchState=preload("res://frontier_team_match.gd")
static func _paid_delta(before:Array,after:Array,cost:Array)->bool:
	return after==[before[0]-cost[0],before[1]-cost[1],before[2]-cost[2]]
static func _fail(r:Dictionary,why:String)->Dictionary:
	r["pass"]=false;r["hold"]=why;return r
static func _home_stock(g,seat:int,p:Dictionary,id:int)->Dictionary:
	if not g.people.has(id):return {}
	var a:Dictionary=g.people[id]
	if not g._visible(seat,a.pos) or a.hp<=0.0 or a.mode!="gather" or a.phase!="seek" or a.work!=0.0 or a.cargo!=0 or a.job not in p.stocks:return {}
	var s:Dictionary=g.stock[a.job]
	if not g._visible(seat,s.pos) or s.owner!=seat or s.source>=0 or s.has("farm_site") or s.has("woodlot_site"):return {}
	return s
static func _overlap(g,seat:int)->bool:
	var at:Dictionary={}
	for id:int in g.players[seat].worker_ids+g.players[seat].troop_ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0.0:continue
		if at.has(a.pos):return true
		at[a.pos]=true
	return false
static func run(entry,count:int)->Dictionary:
	var r={"schema":"vc-r56-civic-haul-native-scenario/1","pass":false,"native_run":true,"count":count,"scope":"actual paid worker, paid barracks, legal labor retasking, delivered wood and paid second age; not a long-run AI/fairness/render claim"}
	var result:Dictionary=entry.start(entry.PRESET,count,1)
	if not result.get("ok",false):return _fail(r,"fresh exact entry")
	var g=result.model;var bot=result.bot
	if not entry.controller(g,bot) or entry.Scope.controller(g,bot) or entry.resume(entry.PRESET,count,"{}").ok:return _fail(r,"old scope and save fences")
	var s:=1
	var p:Dictionary=g.players[s]
	var bank:Array=g.bank(s)
	if not g.hire_worker(s) or not _paid_delta(bank,g.bank(s),MatchState.WORKER_COST):return _fail(r,"real paid worker reservation")
	r["paid_worker"]={"before":bank,"after":g.bank(s),"worker_ready":p.worker_ready}
	# Actual home legal building search; only visible cells and normal fee.
	var site:=-1
	var builder:=-1
	var plots:=0
	bank=g.bank(s)
	for c:Vector2i in g.map.area(p.keep,18):
		if g.map.distance(c-p.keep)<6 or not g.home_survey[s].has(c) or not g._visible(s,c):continue
		if not g.site_footprint("barracks",c).all(func(q):return g.home_survey[s].has(q) and g._visible(s,q)):continue
		plots+=1
		if plots>48:break
		for id:int in p.worker_ids:
			if _home_stock(g,s,p,id).is_empty():continue
			if g.build_open(s,id,"barracks",c):site=g.sites.size()-1;builder=id;break
		if site>=0:break
	if site<0 or not _paid_delta(bank,g.bank(s),MatchState.BUILD.barracks.cost):return _fail(r,"real paid barracks reservation (bounded plots)")
	r["paid_barracks"]={"before":bank,"after":g.bank(s),"site":site,"builder":builder}
	# Demonstrate a real shortfall and an idle alternative without injecting
	# worker/bank data. Keep one existing wood worker and let redundant empty
	# seekers stop through actual voluntary move-to-current-cell commands.
	var kept:=-1
	var stopped:Array=[]
	for id:int in p.worker_ids:
		if id==builder:continue
		var n:Dictionary=_home_stock(g,s,p,id)
		if n.is_empty() or n.kind!=1:continue
		if kept<0:kept=id;continue
		var at:Vector2i=g.people[id].pos
		if g.order_move(s,id,at):stopped.append(id)
	if stopped.is_empty():return _fail(r,"no real redundant wood seeker for this bounded scenario")
	g.advance_ticks(1)
	if not stopped.any(func(id):return g.people[id].mode=="idle"):return _fail(r,"native stop did not produce idle worker")
	var before:Array=g.bank(s)
	if MatchState.AGE2_COST[1]-before[1]<32:return _fail(r,"no real age reserve pressure")
	bot._balance(s,p,MatchState.AGE2_COST)
	if bot.civic_haul.receipts.is_empty():return _fail(r,"new labor policy not activated")
	var accepted:Dictionary=bot.civic_haul.receipts[-1]
	if not accepted.get("accepted",false) or accepted.kind!=1 or accepted.node not in p.stocks or before!=g.bank(s):return _fail(r,"actual new wood command not accepted")
	var worker:int=accepted.worker
	var a:Dictionary=g.people[worker]
	if a.mode!="gather" or a.job!=accepted.node or a.cargo!=0 or not g._visible(s,g.stock[a.job].pos):return _fail(r,"new native gather assignment readback")
	r["actual_haul"]=accepted.duplicate(true)
	var notes:int=bot.civic_haul.receipts.size()
	var stamp:Array=[a.mode,a.job,a.goal,a.cargo]
	bot._balance(s,p,MatchState.AGE2_COST)
	if notes!=bot.civic_haul.receipts.size() or stamp!=[a.mode,a.job,a.goal,a.cargo]:return _fail(r,"same decision duplicate")
	var deposits:Array=[]
	g.resource_deposited.connect(func(owner:int,id:int,kind:int,amount:int,_crop:int):
		if owner==s and id==worker and kind==1 and amount>0:deposits.append({"tick":g.ticks,"worker":id,"kind":kind,"amount":amount}))
	var collision_ticks:=0
	for i:int in range(420):
		g.advance_ticks(1)
		if count==4 and _overlap(g,s):collision_ticks+=1
		if not deposits.is_empty() and g.age2_available(s):
			var current:Array=g.bank(s)
			if current[0]>=MatchState.AGE2_COST[0] and current[1]>=MatchState.AGE2_COST[1] and current[2]>=MatchState.AGE2_COST[2]:break
	r["deposits"]=deposits
	r["owned_overlap_ticks_four_only"]=collision_ticks if count==4 else null
	if deposits.is_empty() or not g.age2_available(s) or (count==4 and collision_ticks>0):return _fail(r,"delivery/construction/traffic witness held")
	bank=g.bank(s)
	if not g.begin_age2(s) or not _paid_delta(bank,g.bank(s),MatchState.AGE2_COST):return _fail(r,"actual second-age payment held")
	r["paid_age2"]={"before":bank,"after":g.bank(s),"ready":p.age_ready,"tick":g.ticks}
	g.advance_ticks(MatchState.AGE2_TICKS)
	if p.age!=2:return _fail(r,"actual second-age progression held")
	r["actual_age"]=p.age;r["pass"]=true;return r
