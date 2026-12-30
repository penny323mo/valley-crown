extends SceneTree
## One distinct natural native six-player forestry fixture. No art, fake
## input, resource grants, paid population proof or artificial exhaustion.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Entry=preload("res://frontier_r46_parallel_fronts_private.gd")
const LIMIT:=5600
var actual
var paid:Array=[]
var completed:Array=[]
var deliveries:Array=[]
var failures:Array=[]
var cargo_before:Dictionary={}
var managed_before:Dictionary={}

func _initialize():call_deferred("run")

func observe_deposit(seat:int,worker:int,kind:int,amount:int,_crop_origin:int):
	var managed_now:int=int(actual.players[seat].get("managed_wood_delivered",0))
	var delta:int=managed_now-int(managed_before.get(seat,0))
	managed_before[seat]=managed_now
	if kind!=1 or amount<=0 or delta<=0:return
	var cargo:Dictionary=cargo_before.get(worker,{})
	if cargo.is_empty() or cargo.seat!=seat or cargo.amount!=amount or cargo.node<0 or cargo.node>=actual.stock.size():return
	var n:Dictionary=actual.stock[cargo.node]
	if delta!=amount or not n.has("woodlot_site") or n.woodlot_owner!=seat:return
	for r:Dictionary in completed:
		if r.seat==seat and r.site==n.woodlot_site and r.node==cargo.node and r.generation==cargo.generation:
			deliveries.append({"seat":seat,"worker":worker,"site":r.site,"node":r.node,"generation":r.generation,"tick":actual.ticks,"amount":amount,"actual_managed_delivered":managed_now,"paid_tick":r.paid_tick})
			return

func record_payment(e:Dictionary):
	var seat:int=e.seat
	var site_id:int=e.site
	if seat==0 or site_id<0 or site_id>=actual.sites.size() or e.action not in ["r186_paid_woodlot_plant","r186_paid_woodlot_reseed"]:
		failures.append("invalid actual forestry payment identity");return
	var site:Dictionary=actual.sites[site_id]
	var replant:bool=e.action=="r186_paid_woodlot_reseed"
	var fee:Array=actual.WOODLOT_REPLANT_COST if replant else actual.WOODLOT_SPEC.cost
	var mask:Array=actual.site_footprint("woodlot",site.pos)
	var physical:Array=mask.map(func(c):return [c.x,c.y])
	var actor:Dictionary=actual.people[e.worker]
	if site.owner!=seat or site.kind!="woodlot" or site.done or site.builder!=e.worker or actor.seat!=seat or actor.mode!="build" or actor.job!=site_id or site.get("replanting",false)!=replant or e.actual_fee!=fee:
		failures.append("actual native owned paid forestry job mismatch");return
	if e.mask!=physical or not e.actual_visible_full_home_mask or not mask.all(func(c):return actual.home_survey[seat].has(c) and actual._visible(seat,c) and actual.blockers.has(c)) or not actual._clears_home_drive(actual.players[seat],mask):
		failures.append("actual full native forestry mask or muster route mismatch");return
	if not range(3).all(func(k):return e.before[k]-e.after[k]==fee[k] and e.after[k]>=e.retained_budget[k]) or e.before[1]!=e.after[1] or e.retained_budget[0]!=e.trigger.ordinary_goal[0] or e.retained_budget[2]!=e.trigger.ordinary_goal[2] or e.retained_budget[1]!=e.before[1]:
		failures.append("actual native fee or preserved ordinary budget mismatch");return
	if e.trigger.actual_home_material_slots[1]!=0 or not e.trigger.actual_visible_timber.known or e.trigger.known_wood_bank_plus_supply>=e.trigger.two_recruit_one_claim_wood_need:
		failures.append("actual finite timber pressure gate mismatch");return
	paid.append({"seat":seat,"site":site_id,"worker":e.worker,"paid_tick":e.tick,"generation":e.prior_generation+1,"actual_payment":e.duplicate(true),"completed":false})

func track_completions():
	for r:Dictionary in paid:
		if r.completed:continue
		var site:Dictionary=actual.sites[r.site]
		if site.owner!=r.seat or site.hp<=0. or not site.done or not site.has("timber"):continue
		var n:Dictionary=actual.stock[site.timber]
		if n.owner!=r.seat or n.woodlot_owner!=r.seat or n.woodlot_site!=r.site or n.generation!=r.generation:
			failures.append("actual native managed woodlot generation mismatch");continue
		r.completed=true
		completed.append({"seat":r.seat,"site":r.site,"node":n.id,"generation":n.generation,"completed_tick":actual.ticks,"paid_tick":r.paid_tick,"actual_batch_remaining":n.left,"actual_produced":n.produced})

func run():
	var opening:Dictionary=Entry.start(Scope.PRESET,6,6)
	if not opening.get("ok",false):
		print("R186_ACTUAL "+JSON.stringify({"pass":false,"opening_error":opening.get("error","held"),"public":false}));quit(1);return
	actual=opening.model
	var bot=opening.bot
	var homes:Array=[]
	for p:Dictionary in actual.players:
		var totals:Array=[0,0,0]
		for id:int in p.stocks:totals[actual.stock[id].kind]+=actual.stock[id].left
		var bank:Array=actual.bank(p.seat)
		if totals!=[660,840,240] or bank!=[115,110,24] or actual.worker_population(p.seat)!=7:failures.append("equal native opening changed")
		homes.append({"seat":p.seat,"bank":bank,"home_totals":totals})
	if not Scope.controller(actual,bot) or not actual.map.hex or actual.map.width!=337:failures.append("exact current native six controller")
	actual.resource_deposited.connect(observe_deposit)
	for _i:int in LIMIT:
		if not failures.is_empty() or actual.winner>=0 or not deliveries.is_empty():break
		cargo_before.clear();managed_before.clear()
		for p:Dictionary in actual.players:
			managed_before[p.seat]=int(p.get("managed_wood_delivered",0))
			if not completed.any(func(r):return r.seat==p.seat):continue
			for id:int in p.worker_ids:
				var actor:Dictionary=actual.people[id]
				var node:int=int(actor.get("woodlot_origin",-1))
				if actor.hp>0. and actor.cargo>0 and actor.material==1 and node>=0 and node<actual.stock.size():
					var n:Dictionary=actual.stock[node]
					if n.has("woodlot_site"):cargo_before[id]={"seat":p.seat,"amount":actor.cargo,"node":node,"generation":n.generation}
		actual.advance_ticks(1)
		track_completions()
		bot.update()
		for e:Dictionary in bot.r186_forestry_orders:
			if e.tick==actual.ticks:record_payment(e)
	var end_rows:Array=[]
	for p:Dictionary in actual.players:end_rows.append({"seat":p.seat,"bank":actual.bank(p.seat),"workers":actual.worker_population(p.seat),"age":p.age,"managed_delivered":p.get("managed_wood_delivered",0)})
	var pass_result:bool=failures.is_empty() and not paid.is_empty() and not completed.is_empty() and not deliveries.is_empty()
	print("R186_ACTUAL "+JSON.stringify({"schema":"vc-r186-actual-six-native-paid-forestry/1","pass":pass_result,"limit":LIMIT,"seed":6,"ticks":actual.ticks,"winner":actual.winner,"equal_opening":homes,"actual_paid_native_forestry":paid,"actual_completed_native_plantations":completed,"actual_managed_wood_deposits":deliveries,"actual_reason_counts_by_seat":bot.r186_forestry_reasons,"actual_latest_reason_by_seat":bot.r186_forestry_latest,"end":end_rows,"failures":failures,"synthetic_state":false,"extra_population_claim":false,"public":false}))
	quit(0 if pass_result else 1)
