from pathlib import Path
import hashlib
D=Path(__file__).resolve().parent;W=D.parent
p=W/'vc-r165-six-native-economy-diagnosis/proof_r165_parallel_ordinary_growth.gd'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='ae8b273a9a39da0702c1ab3542a0d1422fa917ad77c6d343b9ac663bb555853c'
s=p.read_text()
def sub(x,y):
 global s
 assert s.count(x)==1,(x,s.count(x));s=s.replace(x,y,1)
s=s.replace('R165_ACTUAL','R176_ACTUAL').replace('vc-r165-actual-six-ordinary-paid-growth/1','vc-r176-actual-six-sustainable-ordinary-plan/1')
sub('const LIMIT:=3600','const LIMIT:=4200 # one longer natural scenario; never stop at first seat deposit')
sub('var capital_events:Array=[]','''var capital_events:Array=[]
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
''')
sub('''			deposits.append({"tick":actual.ticks,"seat":owner,"worker":worker,"material":kind,"amount":amount,"crop":crop_origin,"planned":row.planned})
			return''','''			deposits.append({"tick":actual.ticks,"seat":owner,"worker":worker,"material":kind,"amount":amount,"crop":crop_origin,"planned":row.planned,"resumed_plan":row.resumed_plan,"plan_started":row.plan_started})
			if row.planned and row.resumed_plan:resumed_plan_deposit_count+=1
			return''')
sub('if not failures.is_empty() or actual.winner>=0 or deposits.any(func(x):return x.planned):break','if not failures.is_empty() or actual.winner>=0 or (_deposit_seats().size()>=2 and resumed_plan_deposit_count>0):break')
sub('"observed":actual.ticks,"planned":row.planned})','"observed":actual.ticks,"planned":row.planned,"resumed_plan":row.resumed_plan,"plan_started":row.plan_started})')
sub('if int(row.tick)==actual.ticks:capital_events.append(row.duplicate(true))','''if int(row.tick)==actual.ticks:
				capital_events.append(row.duplicate(true))
				_observe_plan(row)''')
a='''					var planned:bool=row.get("r165_ordinary_priority",false)
					if planned and (row.reserve!=actual.CLAIM_PRICE or row.field<5 or row.r165_actual_unreserved_field<4 or row.r165_actual_mandatory_reserve!=""):failures.append("planned worker failed actual ordinary/guard/claim priority")
					pending_hires.append({"seat":seat,"tick":row.tick,"ready":row.ready,"prior_ids":actual.players[seat].worker_ids.duplicate(),"planned":planned})'''
b='''					var planned:bool=row.get("r165_ordinary_priority",false)
					var resumed:bool=false
					var plan_started:int=-1
					if planned:
						if row.reserve!=actual.CLAIM_PRICE or row.field<5 or row.r165_actual_unreserved_field<4 or row.r165_actual_mandatory_reserve!="":failures.append("planned worker failed actual ordinary/guard/claim priority")
						plan_started=int(row.r176_plan_started)
						var plan:Dictionary=lifecycles.get(_plan_key(seat,plan_started),{})
						if plan.is_empty() or plan.deadline!=row.r176_plan_deadline or plan.paid_tick!=row.tick or plan.resume_count!=row.r176_resume_count or plan.pause_count!=row.r176_pause_count:
							failures.append("paid worker lacks exact actual lifecycle")
						resumed=int(row.r176_resume_count)>0
					pending_hires.append({"seat":seat,"tick":row.tick,"ready":row.ready,"prior_ids":actual.players[seat].worker_ids.duplicate(),"planned":planned,"resumed_plan":resumed,"plan_started":plan_started})'''
sub(a,b)
sub('var pass_growth:bool=failures.is_empty() and spawned.any(func(x):return x.planned) and deposits.any(func(x):return x.planned)','''var deposit_seats:Array=_deposit_seats()
	var continuity_pass:bool=failures.is_empty() and actual_pause_count>0 and actual_resume_count>0
	var actual_resumed_payment_and_deposit:bool=failures.is_empty() and spawned.any(func(x):return x.planned and x.resumed_plan) and resumed_plan_deposit_count>0
	var pass_growth:bool=continuity_pass and actual_resumed_payment_and_deposit and deposit_seats.size()>=2''')
sub('"actual_first_ordinary_gate_latest_by_seat":bot.r165_gate_latest,','"actual_first_ordinary_gate_latest_by_seat":bot.r165_gate_latest,"actual_plan_lifecycles":lifecycles,"actual_pause_count":actual_pause_count,"actual_resume_count":actual_resume_count,"actual_continuity_pass":continuity_pass,"actual_resumed_payment_and_deposit":actual_resumed_payment_and_deposit,"actual_planned_deposit_seats":deposit_seats,"actual_all_seat_growth":deposit_seats.size()==5,')
(D/'proof_r176_parallel_sustainable_plan.gd').write_text(s)
print('R176 fixture',hashlib.sha256(s.encode()).hexdigest())
