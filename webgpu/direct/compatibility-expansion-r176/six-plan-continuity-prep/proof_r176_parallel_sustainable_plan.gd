extends SceneTree
## External one-run native model/normal-bot fixture. No art, browser, command
## injection, manual grant, geometry/visibility edit, or synthetic input.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Entry=preload("res://frontier_r46_parallel_fronts_private.gd")
const LIMIT:=4200 # one longer natural scenario; never stop at first seat deposit
var actual
var growth_events:Array=[]
var pending_hires:Array=[]
var spawned:Array=[]
var deposits:Array=[]
var failures:Array=[]
var house_events:Array=[]
var capital_events:Array=[]
var lifecycles:Dictionary={}
var actual_pause_count:=0
var actual_resume_count:=0
var resumed_plan_deposit_count:=0

func _plan_key(seat:int,started:int)->String:return "%d:%d"%[seat,started]
func _deposit_seats()->Array:
	var seats:Array=[]
	for row:Dictionary in deposits:
		if row.planned and not seats.has(row.seat):seats.append(row.seat)
	seats.sort()
	return seats
func _observe_plan(e:Dictionary):
	var action:String=e.action
	if action not in ["plan_start","plan_pause","plan_resume","plan_end","actual_paid_worker"]:return
	var seat:int=e.seat
	var started:int=int(e.get("started",e.get("r176_plan_started",-1)))
	var deadline:int=int(e.get("deadline",e.get("r176_plan_deadline",-1)))
	var key:String=_plan_key(seat,started)
	if started<0 or deadline!=started+130 or e.tick<started:
		failures.append("invalid immutable plan deadline/identity");return
	if action=="plan_start":
		if lifecycles.has(key) or e.tick!=started:failures.append("duplicated or non-current plan start");return
		lifecycles[key]={"seat":seat,"started":started,"deadline":deadline,"paused":false,"pause_count":0,"resume_count":0,"ended":false,"paid_tick":-1}
		return
	if not lifecycles.has(key):
		failures.append("plan action without observed actual start");return
	var row:Dictionary=lifecycles[key]
	if row.deadline!=deadline or row.ended:
		failures.append("plan deadline changed or action after end");return
	if action=="plan_pause":
		if e.tick>=deadline or not e.get("inactive_intent_only",false) or e.reason not in ["existing_idle_home_worker_priority","actual_recruit_queue_active","ordinary_not_reached","inherited_outer_work_priority"] or e.context_reason not in ["eligible","existing_idle_home_worker_priority","actual_recruit_queue_active"] or e.pause_count!=row.pause_count+1:
			failures.append("invalid or non-transient plan pause");return
		row.paused=true;row.pause_count+=1;actual_pause_count+=1
	elif action=="plan_resume":
		if not row.paused or e.tick>=deadline or not e.get("fresh_ordinary_context",false) or e.resume_count!=row.resume_count+1 or e.pause_count!=row.pause_count:
			failures.append("resume without actual prior pause/fresh bounded context");return
		row.paused=false;row.resume_count+=1;actual_resume_count+=1
	elif action=="actual_paid_worker":
		if row.paused or row.paid_tick>=0 or e.tick>=deadline or e.r176_resume_count!=row.resume_count or e.cost!=actual.WORKER_COST or e.claim_reserve!=actual.CLAIM_PRICE:
			failures.append("payment from inactive, expired or invalid plan");return
		row.paid_tick=e.tick
	elif action=="plan_end":
		if e.pause_count!=row.pause_count or e.resume_count!=row.resume_count:
			failures.append("actual plan lifecycle count mismatch");return
		if e.reason=="paid_worker" and row.paid_tick!=e.tick:
			failures.append("plan ended paid without actual fee event");return
		row.ended=true
	lifecycles[key]=row


func _initialize():call_deferred("_run")
func _deposited(owner:int,worker:int,kind:int,amount:int,crop_origin:int):
	for row:Dictionary in spawned:
		if row.seat==owner and row.worker==worker and amount>0:
			deposits.append({"tick":actual.ticks,"seat":owner,"worker":worker,"material":kind,"amount":amount,"crop":crop_origin,"planned":row.planned,"resumed_plan":row.resumed_plan,"plan_started":row.plan_started})
			if row.planned and row.resumed_plan:resumed_plan_deposit_count+=1
			return

func _run():
	var opened:Dictionary=Entry.start(Scope.PRESET,6,6)
	if not opened.get("ok",false):
		print("R176_ACTUAL "+JSON.stringify({"pass":false,"opening":opened,"runtime":"native","public":false}));quit(1);return
	actual=opened.model
	var bot=opened.bot
	var original_homes:Array=[]
	var original_neutral:Array=[]
	for p:Dictionary in actual.players:
		var totals:Array=[0,0,0]
		for id:int in p.stocks:
			var n:Dictionary=actual.stock[id]
			if n.owner==p.seat and n.source<0:totals[n.kind]+=n.left
		original_homes.append({"seat":p.seat,"totals":totals,"bank":actual.bank(p.seat),"workers":actual.worker_population(p.seat),"bot":bot._selected(p.seat)})
		if totals!=[660,840,240] or actual.worker_population(p.seat)!=7:failures.append("opening native home total or roster")
	for flag:int in actual.outposts.size():
		var totals:Array=[0,0,0]
		var count:=0
		for n:Dictionary in actual.stock:
			if n.source==flag:totals[n.kind]+=n.left;count+=1
		original_neutral.append({"flag":flag,"totals":totals,"nodes":count})
		if totals!=[230,260,85] or count!=7:failures.append("opening native neutral total")
	if not Scope.controller(actual,bot) or original_neutral.size()!=7 or bot.human_seat!=0:failures.append("exact six model/controller")
	actual.resource_deposited.connect(_deposited)
	for i:int in LIMIT:
		if not failures.is_empty() or actual.winner>=0 or (_deposit_seats().size()>=2 and resumed_plan_deposit_count>0):break
		actual.advance_ticks(1)
		# Native hire has matured before bot decisions; verify actual new id.
		for row:Dictionary in pending_hires.duplicate():
			if actual.ticks<row.ready:continue
			var p:Dictionary=actual.players[row.seat]
			var added:Array=p.worker_ids.filter(func(id):return not row.prior_ids.has(id))
			if p.hp>0. and (added.size()!=1 or actual.people[added[0]].seat!=row.seat or actual.people[added[0]].kind!="worker"):
				failures.append("paid native worker did not mature to one owned worker")
			elif p.hp>0.:
				spawned.append({"seat":row.seat,"worker":added[0],"paid_tick":row.tick,"ready":row.ready,"observed":actual.ticks,"planned":row.planned,"resumed_plan":row.resumed_plan,"plan_started":row.plan_started})
			pending_hires.erase(row)
		bot.update()
		for row:Dictionary in bot.r165_orders:
			if int(row.tick)==actual.ticks:
				capital_events.append(row.duplicate(true))
				_observe_plan(row)
		for row:Dictionary in bot.parallel_growth.receipts:
			if int(row.tick)!=actual.ticks:continue
			growth_events.append(row.duplicate(true))
			var seat:int=row.seat
			if seat==bot.human_seat or row.action not in ["paid_worker","paid_house","house_resume","employment"]:
				failures.append("invalid growth policy action");continue
			if row.action in ["paid_worker","paid_house"]:
				if not range(3).all(func(k):return row.before[k]-row.after[k]==row.cost[k] and row.after[k]>=row.reserve[k]):
					failures.append("actual fee/reserve mismatch")
			if row.action=="paid_worker":
				if row.population<8 or row.population>=row.capacity or row.cost!=actual.WORKER_COST or actual.players[seat].worker_ready!=row.ready or row.ready!=row.tick+actual.WORKER_TICKS:
					failures.append("bad extra paid native queue")
				else:
					var planned:bool=row.get("r165_ordinary_priority",false)
					var resumed:bool=false
					var plan_started:int=-1
					if planned:
						if row.reserve!=actual.CLAIM_PRICE or row.field<5 or row.r165_actual_unreserved_field<4 or row.r165_actual_mandatory_reserve!="":failures.append("planned worker failed actual ordinary/guard/claim priority")
						plan_started=int(row.r176_plan_started)
						var plan:Dictionary=lifecycles.get(_plan_key(seat,plan_started),{})
						if plan.is_empty() or plan.deadline!=row.r176_plan_deadline or plan.paid_tick!=row.tick or plan.resume_count!=row.r176_resume_count or plan.pause_count!=row.r176_pause_count:
							failures.append("paid worker lacks exact actual lifecycle")
						resumed=int(row.r176_resume_count)>0
					pending_hires.append({"seat":seat,"tick":row.tick,"ready":row.ready,"prior_ids":actual.players[seat].worker_ids.duplicate(),"planned":planned,"resumed_plan":resumed,"plan_started":plan_started})
			elif row.action=="paid_house":
				var site:Dictionary=actual.sites[row.site]
				var mask:Array=actual.site_footprint("housing",site.pos)
				if site.owner!=seat or site.done or site.kind!="housing" or mask.size()!=13 or row.cost!=[0,45,0] or not mask.all(func(c):return actual._visible(seat,c) and actual.home_survey[seat].has(c)):
					failures.append("invalid actual paid axial housing")
				house_events.append({"seat":seat,"site":row.site,"paid_tick":row.tick,"mask":mask.size(),"completed":false})
		for h:Dictionary in house_events:
			if actual.sites[h.site].done:h.completed=true;h["completion_tick"]=actual.ticks
		# One bounded natural scenario; no alternate seed, repeated test or
		# forced payout if normal reserves prevent extra payment.
	var end_rows:Array=[]
	for p:Dictionary in actual.players:
		end_rows.append({"seat":p.seat,"workers":actual.worker_population(p.seat),"age":p.age,"bank":actual.bank(p.seat),"alive":p.hp>0.})
	var deposit_seats:Array=_deposit_seats()
	var continuity_pass:bool=failures.is_empty() and actual_pause_count>0 and actual_resume_count>0
	var actual_resumed_payment_and_deposit:bool=failures.is_empty() and spawned.any(func(x):return x.planned and x.resumed_plan) and resumed_plan_deposit_count>0
	var pass_growth:bool=continuity_pass and actual_resumed_payment_and_deposit and deposit_seats.size()>=2
	print("R176_ACTUAL "+JSON.stringify({"schema":"vc-r176-actual-six-sustainable-ordinary-plan/1","pass":pass_growth,"native":true,"public":false,"seed":6,"limit":LIMIT,"ticks":actual.ticks,"winner":actual.winner,"opening_homes":original_homes,"opening_neutral":original_neutral,"actual_growth_events":growth_events,"actual_planned_civilian_events":capital_events,"actual_reason_counts_by_seat":bot.r165_reason_counts,"actual_latest_reason_by_seat":bot.r165_latest,"actual_first_ordinary_gate_counts_by_seat":bot.r165_gate_counts,"actual_first_ordinary_gate_latest_by_seat":bot.r165_gate_latest,"actual_plan_lifecycles":lifecycles,"actual_pause_count":actual_pause_count,"actual_resume_count":actual_resume_count,"actual_continuity_pass":continuity_pass,"actual_resumed_payment_and_deposit":actual_resumed_payment_and_deposit,"actual_planned_deposit_seats":deposit_seats,"actual_all_seat_growth":deposit_seats.size()==5,"actual_spawned_paid_workers":spawned,"actual_new_worker_deposits":deposits,"actual_house_events":house_events,"end":end_rows,"failures":failures,"house_completion_required":false,"synthetic_state":false}))
	quit(0 if pass_growth else 1)
