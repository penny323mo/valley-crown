extends SceneTree
## Future natural native 1v1 model/AI proof, one bounded scenario.
## No funded bank, fixture age, unit, HP, fog or target mutation.
const Entry=preload("res://frontier_r90_duel_growth_entry.gd")
const Scope=preload("res://frontier_r62_duel_art_scope.gd")
const ActualNativeScene=preload("res://frontier_r62_duel_art_view.tscn")
const LIMIT:=3600
func _initialize():call_deferred("run")
func finish(r:Dictionary,ok:bool):
	r["pass"]=ok
	print("R90_DUEL_CONCURRENT_ECONOMY_PROOF ",JSON.stringify(r))
	quit(0 if ok else 1)
func run():
	if ActualNativeScene==null:finish({"error":"exact native scene unavailable"},false);return
	var row:Dictionary=Entry.start(Scope.PRESET,2,2)
	if not row.ok or not Scope.controller(row.get("model"),row.get("bot")):
		finish({"schema":"vc-r90-duel-concurrent-paid-growth-native/1","error":"exact fresh duel entry HOLD","direct_state_fixture":false},false);return
	var g=row.model;var bot=row.bot
	var human_ids:Array=g.players[0].worker_ids.duplicate()
	var bot_initial:int=g.worker_population(1)
	var max_population:int=bot_initial
	var max_army:int=g.players[1].troop_ids.size()
	var max_age:int=1
	var events:Array=[]
	var seen:Dictionary={}
	var pending:Dictionary={}
	var new_workers:Dictionary={}
	var productive:Dictionary={}
	var paid_houses:Dictionary={}
	var completed_houses:Dictionary={}
	var errors:Array[String]=[]
	var natural_deposits:Dictionary={}
	g.resource_deposited.connect(func(owner:int,id:int,kind:int,amount:int,_crop_origin:int):
		if owner==1 and new_workers.has(id) and amount>0:
			natural_deposits[id]={"tick":g.ticks,"material":kind,"amount":amount})
	var early_ids:Array=[]
	var early_accepted:int=0
	for _i:int in LIMIT:
		bot.update()
		for e:Dictionary in bot.duel_growth.receipts:
			var key:String="%d:%d:%s:%d"%[e.tick,e.seat,e.action,e.get("site",e.get("worker",-1))]
			if seen.has(key):continue
			seen[key]=true;events.append(e.duplicate(true))
			if e.seat!=1:errors.append("own paid bot seat only")
			if e.action in ["paid_worker","paid_house"]:
				for k:int in 3:
					if e.before[k]-e.after[k]!=e.cost[k] or e.after[k]<e.reserve[k]:errors.append("exact fee or reserve contract")
				if e.action=="paid_worker":
					if e.cost!=g.WORKER_COST or e.ready!=e.tick+g.WORKER_TICKS or e.population<(7 if e.get("opening",false) else 8) or e.population>=e.capacity or e.target<=e.population or g.players[1].worker_ready!=e.ready or not pending.is_empty():errors.append("actual native hire contract")
					if e.get("opening",false):
						early_accepted+=1
						if early_accepted>2 or e.target>9:errors.append("bounded opening investment")
					pending={"ready":e.ready,"prior":g.players[1].worker_ids.duplicate(),"population":e.population,"opening":e.get("opening",false)}
				else:
					if e.cost!=g._building_spec("housing").cost or e.footprint!=9 or e.site<0 or e.site>=g.sites.size():errors.append("actual native house contract")
					else:
						var s:Dictionary=g.sites[e.site]
						if s.owner!=1 or s.kind!="housing" or s.done or s.builder!=e.worker or not g.site_footprint("housing",s.pos).all(func(c):return g._visible(1,c) and g.home_survey[1].has(c)):errors.append("actual own current home footprint")
						paid_houses[e.site]={"cap_before":g.worker_cap(1),"cell":[s.pos.x,s.pos.y]}
			elif e.action=="employment":
				if not g.people.has(e.worker) or g.people[e.worker].seat!=1 or e.native_mode!="gather" or e.native_job!=e.node or not g._visible(1,g.stock[e.node].pos):errors.append("actual own employment native gather")
		g.advance_ticks(1)
		max_population=maxi(max_population,g.worker_population(1))
		max_army=maxi(max_army,g.players[1].troop_ids.filter(func(id):return g.people[id].hp>0.).size())
		max_age=maxi(max_age,int(g.players[1].age))
		if not pending.is_empty() and g.ticks>=pending.ready:
			for id:int in g.players[1].worker_ids:
				if id not in pending.prior:
					new_workers[id]={"tick":g.ticks,"paid_ready":pending.ready,"population":g.worker_population(1)}
					if pending.opening:early_ids.append(id)
			pending.clear()
		for id:int in new_workers:
			var a:Dictionary=g.people[id]
			if a.hp<=0. or a.mode!="gather" or a.job<0 or a.job>=g.stock.size():continue
			var node:Dictionary=g.stock[a.job]
			if not g._visible(1,node.pos) or node.owner!=1 or a.cargo<=0:continue
			if not productive.has(id):productive[id]={"tick":g.ticks,"node":a.job,"cargo":a.cargo,"material":a.material,"native_phase":a.phase}
		for id:int in paid_houses:
			if completed_houses.has(id):continue
			var s:Dictionary=g.sites[id]
			if s.done and s.hp>0.:
				completed_houses[id]={"tick":g.ticks,"capacity":g.worker_cap(1),"prior":paid_houses[id].cap_before}
				if g.worker_cap(1)<int(paid_houses[id].cap_before)+g.GRAND_HOUSING_WORKERS:errors.append("actual paid housing capacity")
		if not errors.is_empty() or g.winner>=0:break
	if g.players[0].worker_ids!=human_ids:errors.append("human roster changed without human orders")
	var ok:bool=errors.is_empty() and not early_ids.is_empty() and early_ids.any(func(id):return natural_deposits.has(id))
	finish({"schema":"vc-r90-duel-concurrent-paid-growth-native/1","direct_state_fixture":false,"ticks":g.ticks,"opponent_policy":bot.GROWTH_POLICY,"map":g.open_identity,"initial_population":bot_initial,"max_population":max_population,"max_living_army":max_army,"max_age":max_age,"paid_worker_ids":new_workers,"actual_productive_paid_workers":productive,"completed_paid_houses":completed_houses,"housing_status":"PASS" if not completed_houses.is_empty() else "HOLD no actual completed paid housing in bound","winner":g.winner,"victory_reason":g.reason,"events":events,"skipped_reason_receipts":bot.duel_growth.skipped,"actual_opening_paid_ids":early_ids,"actual_deposits_by_paid_ids":natural_deposits,"errors":errors},ok)
