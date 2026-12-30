extends "res://frontier_v36_civic_crossroads_food_access_ai.gd"
## Exact current six-player model only. Native prices, orders, fog, route
## allocation and inherited civic / combat decisions remain authoritative.
const ParallelModel=preload("res://frontier_v45_civic_parallel_fronts_match_candidate.gd")
const ParallelGrowth=preload("res://frontier_r135_parallel_growth.gd")
var parallel_growth=ParallelGrowth.new()
func _lab_model(g)->bool:
	return g!=null and g.get_script()==ParallelModel and g.players.size()==6 and g.open_identity==ParallelModel.PARALLEL_MODEL_ID and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()

## R165: plan one actual additional civilian payment at the normal
## ordinary recruitment decision, AFTER inherited mandatory civic and
## real counters have had first priority. A plan can reserve only the
## ordinary optional recruit's spend, never the native treasury itself.
const R165_WINDOW_TICKS:=130 # same normal satellite probe interval
const R165_COOLDOWN_TICKS:=260
var r165_plan:Dictionary={}
var r165_next:Dictionary={}
var r165_decision_seat:int=-1
var r165_ordinary_seen:=false
var r165_candidate:Dictionary={}
var r165_orders:Array=[] # observation only
var r165_reason_counts:Dictionary={} # mutually exclusive actual decision outcomes
var r165_latest:Dictionary={}
var r165_gate_counts:Dictionary={} # actual first ordinary context, not decision input
var r165_gate_latest:Dictionary={}

func _r165_record(seat:int,action:String,details:Dictionary):
	var row:Dictionary=details.duplicate(true)
	row.merge({"seat":seat,"tick":match_state.ticks,"action":action},true)
	if r165_orders.size()>=256:r165_orders.pop_front()
	r165_orders.append(row)

func _r165_note(seat:int,reason:String,details:Dictionary={}):
	if not r165_reason_counts.has(seat):r165_reason_counts[seat]={}
	var counts:Dictionary=r165_reason_counts[seat]
	counts[reason]=int(counts.get(reason,0))+1
	var row:Dictionary=details.duplicate(true)
	row.merge({"reason":reason,"tick":match_state.ticks},true)
	r165_latest[seat]=row

func _r165_release(seat:int,why:String):
	if not r165_plan.has(seat):return
	var row:Dictionary=r165_plan[seat]
	_r165_record(seat,"plan_end",{"reason":why,"started":row.started,"deadline":row.until,"bank":match_state.bank(seat),"pause_count":int(row.get("pause_count",0)),"resume_count":int(row.get("resume_count",0))})
	r165_plan.erase(seat)
	r165_next[seat]=match_state.ticks+R165_COOLDOWN_TICKS

## R176: a temporary interruption is not a failed investment. Keep the
## original unextended deadline only as inactive intent, never a locked
## bank or a spend while ordinary/current eligibility is absent.
const R176_TRANSIENT_CONTEXT=["existing_idle_home_worker_priority","actual_recruit_queue_active"]
func _r176_pause_intent(seat:int,why:String,current:Dictionary)->bool:
	if not r165_plan.has(seat):return false
	var g=match_state
	var plan:Dictionary=r165_plan[seat]
	if g.ticks>=int(plan.until):
		_r165_release(seat,"deadline_while_paused")
		return false
	# Only already authenticated current context or two explicitly
	# temporary reasons after hard scope, guard, counter and civic checks.
	# No authority can be inferred from a previous frame or saved plan.
	if current.get("reason","")!="eligible" and current.get("reason","") not in R176_TRANSIENT_CONTEXT:
		_r165_release(seat,String(current.get("reason","hard_context_lost")))
		return false
	if not plan.get("paused",false) or plan.get("pause_reason","")!=why:
		plan["paused"]=true
		plan["pause_reason"]=why
		plan["pause_count"]=int(plan.get("pause_count",0))+1
		plan["last_pause_tick"]=g.ticks
		r165_plan[seat]=plan
		_r165_record(seat,"plan_pause",{"reason":why,"context_reason":current.reason,"started":plan.started,"deadline":plan.until,"pause_count":plan.pause_count,"bank":g.bank(seat),"native_worker_ready":g.players[seat].worker_ready,"inactive_intent_only":true})
	return true

func _r176_pause_without_ordinary(seat:int,p:Dictionary,why:String,ordinary:Dictionary)->bool:
	if not r165_plan.has(seat):return false
	# Re-check actual fresh hard gates but do NOT create a plan, defer a
	# recruit or make a payment outside an actual ordinary callback.
	var current:Dictionary=_r165_context(seat,p,_owned_facility(seat,"barracks"),ordinary.kind,false)
	return _r176_pause_intent(seat,why,current)

func _r176_resume_intent(seat:int,current:Dictionary):
	if not r165_plan.has(seat):return
	var g=match_state
	var plan:Dictionary=r165_plan[seat]
	if not plan.get("paused",false):return
	# Caller has just revalidated every original hard gate and deadline
	# on a genuine ordinary (or full-army) decision. No payment implied.
	if current.reason!="eligible" or g.ticks>=int(plan.until):return
	plan["paused"]=false
	plan["resume_count"]=int(plan.get("resume_count",0))+1
	r165_plan[seat]=plan
	_r165_record(seat,"plan_resume",{"prior_pause_reason":plan.get("pause_reason",""),"started":plan.started,"deadline":plan.until,"resume_count":plan.resume_count,"pause_count":int(plan.get("pause_count",0)),"bank":g.bank(seat),"native_worker_ready":g.players[seat].worker_ready,"fresh_ordinary_context":true})

func _r165_result(reason:String,details:Dictionary={})->Dictionary:
	var row:Dictionary=details.duplicate(true)
	row["reason"]=reason
	return row

func _r165_guard_ids(seat:int)->Array:
	var ids:Array=[]
	var supply_id:int=int(supply[seat].get("guard",-1))
	var retained_id:int=int(retained_guards.get(seat,{}).get("guard",-1))
	for id:int in [supply_id,retained_id]:
		if id<0 or ids.has(id) or not match_state.people.has(id):continue
		var actor:Dictionary=match_state.people[id]
		if actor.seat==seat and actor.hp>0. and actor.kind in ["spear","bow","horse","armour"]:ids.append(id)
	return ids

func _r165_context(seat:int,p:Dictionary,facility:int,kind:String,full_army:bool)->Dictionary:
	var g=match_state
	var bank:Array=g.bank(seat)
	var info:Dictionary={"bank":bank,"age":p.age,"native_worker_ready":p.worker_ready,"facility":facility,"kind":kind,"full_army_path":full_army}
	if not _selected(seat) or not _lab_model(g) or g.map.get_script()!=ParallelModel.ParallelMap or g.map.width!=337 or not g.map.hex:return _r165_result("scope",info)
	if p.age<2 or p.age_ready>0 or p.guild_ready>0:return _r165_result("civic_age_transition",info)
	if p.worker_ready>0:return _r165_result("actual_worker_queue_active",info)
	if _home_enemy(seat,p):return _r165_result("urgent_home_defence",info)
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	var own:Dictionary=_current_force(seat,p)
	var visible:Dictionary=_visible_force(seat)
	var field:int=int(ordinary.field)
	var guards:Array=_r165_guard_ids(seat)
	var spare_field:int=field-guards.size()
	var enemy_field:int=visible.spear+visible.bow+visible.horse+visible.armour+visible.siege_crew
	info.merge({"native_force":own,"visible_enemy":visible,"field":field,"actual_protected_guard_ids":guards,"unreserved_field":spare_field,"visible_enemy_field":enemy_field,"active_expedition":satellite_expeditions.has(seat)},true)
	# Native affordable reinforcement stops at five living ordinary troops;
	# castle doctrine requires four available attackers PLUS a guard. The
	# plan never removes, retasks or counts a reserved guard twice.
	if field<5 or spare_field<4:return _r165_result("minimum_field_or_guard_cover",info)
	if full_army and field<9:return _r165_result("ordinary_cap_not_reached",info)
	if kind!=ordinary.kind:return _r165_result("not_actual_preferred_ordinary_role",info)
	if satellite_expeditions.has(seat) and guards.is_empty():return _r165_result("expedition_without_living_guard",info)
	# Preserve all actually visible inherited counter triggers. Guard
	# priority is actual living cover, not a permanent ban on hiring.
	if visible.siege_crew>0 or visible.horse*2>own.spear or visible.spear*2>own.bow or (visible.bow>=2 and own.armour<2 and own.spear+own.bow+own.horse>=3) or enemy_field>spare_field:return _r165_result("visible_counter_or_pressure",info)
	var mandatory:Dictionary=_reserve_need(seat,p,field,_farm(p),g.siege_workshop(seat))
	info["current_civic_reserve"]=mandatory.kind
	info["actual_budget"]=budget.get(seat,[0,0,0]).duplicate()
	if mandatory.kind!="" or info.actual_budget!=[0,0,0]:return _r165_result("mandatory_civic_or_siege_budget",info)
	if facility<0 or facility>=g.sites.size() or facility!=_owned_facility(seat,"barracks"):return _r165_result("no_exact_owned_barracks",info)
	var site:Dictionary=g.sites[facility]
	if site.owner!=seat or not site.done or site.hp<=0. or not g._visible(seat,site.pos):return _r165_result("barracks_not_current_available",info)
	# An existing military queue keeps priority; do not interfere with
	# its completion. Full-army branch also waits for it to clear.
	if not site.queue.is_empty():return _r165_result("actual_recruit_queue_active",info)
	var pop:int=g.worker_population(seat)
	var cap:int=g.worker_cap(seat)
	var work:Dictionary=parallel_growth._stock(g,seat,p)
	var target:int=mini(12,int(work.slots))
	info.merge({"population":pop,"capacity":cap,"work_slots":work.slots,"work_active":work.active,"material_slots":work.material_slots.duplicate(),"spare_visible_nodes":work.nodes.size(),"target":target},true)
	if pop<8:return _r165_result("native_first_hire_priority",info)
	if pop>=cap:return _r165_result("native_housing_cap",info)
	if pop>=target or work.nodes.is_empty() or work.material_slots[0]<2 or work.material_slots[1]<2:return _r165_result("no_sustainable_spare_home_work",info)
	if work.active<pop-2:return _r165_result("existing_employment_not_established",info)
	# Never pay for a new person to displace genuinely available existing
	# idle home labour. The ordinary inherited employment step handles it.
	var idle:Array=_idle(seat,p)
	if satellite_expeditions.has(seat):
		var protected_worker:int=int(satellite_expeditions[seat].get("worker",-1))
		idle=idle.filter(func(id):return id!=protected_worker)
	info["actual_idle_home_workers"]=idle
	if not idle.is_empty():return _r165_result("existing_idle_home_worker_priority",info)
	# Measure actual known home timber and current collectors/cargo; no
	# hidden stock, projected bank grant or invented production rate.
	var wood_remaining:=0
	var wood_collectors:=0
	var wood_cargo:=0
	for id:int in p.stocks:
		var stock:Dictionary=g.stock[id]
		if not g._visible(seat,stock.pos) or stock.owner!=seat or stock.kind!=1 or stock.source>=0 or stock.has("woodlot_site"):continue
		wood_remaining+=maxi(0,int(stock.left))
	for id:int in p.worker_ids:
		var actor:Dictionary=g.people[id]
		if actor.hp<=0. or not g._visible(seat,actor.pos):continue
		if actor.cargo>0 and actor.material==1:wood_cargo+=int(actor.cargo)
		if actor.mode!="gather" or actor.job<0 or actor.job>=g.stock.size():continue
		var stock:Dictionary=g.stock[actor.job]
		if not g._visible(seat,stock.pos) or stock.owner!=seat or stock.kind!=1 or stock.source>=0 or stock.left<=0 or stock.id not in p.stocks or stock.has("woodlot_site"):continue
		wood_collectors+=1
	var fee:Array=g.WORKER_COST.duplicate()
	var claim:Array=g.CLAIM_PRICE.duplicate()
	var goal:Array=_sum(fee,claim)
	# Retain enough actual finite home timber for this fee+claim and one
	# existing native sustainable work slot. Require actual collection or
	# carried wood; do not wait for speculative 128 resource / two workers.
	var wood_short:int=maxi(0,int(goal[1])-int(bank[1]))
	info.merge({"actual_wood_remaining":wood_remaining,"actual_wood_collectors":wood_collectors,"actual_wood_cargo":wood_cargo,"actual_fee":fee,"claim_reserve":claim,"civilian_goal":goal,"wood_shortfall":wood_short},true)
	if wood_remaining<wood_short+parallel_growth.MIN_STOCK_PER_SLOT or (wood_short>0 and wood_collectors==0 and wood_cargo==0):return _r165_result("current_timber_throughput_insufficient",info)
	return _r165_result("eligible",info)

func _r165_prepare_decision(seat:int,p:Dictionary,facility:int,kind:String,full_army:bool)->Dictionary:
	var g=match_state
	var row:Dictionary=_r165_context(seat,p,facility,kind,full_army)
	if not r165_gate_counts.has(seat):r165_gate_counts[seat]={}
	var gates:Dictionary=r165_gate_counts[seat]
	gates[row.reason]=int(gates.get(row.reason,0))+1
	r165_gate_latest[seat]=row.duplicate(true)
	if row.reason!="eligible":
		if row.reason in R176_TRANSIENT_CONTEXT:
			if _r176_pause_intent(seat,row.reason,row):row["r176_intent_paused"]=true
		else:_r165_release(seat,row.reason)
		return row
	if r165_plan.has(seat) and g.ticks>=int(r165_plan[seat].until):
		_r165_release(seat,"deadline")
		return _r165_result("plan_deadline",row)
	if g.ticks<int(r165_next.get(seat,0)):
		return _r165_result("plan_cooldown",row)
	if not r165_plan.has(seat):
		r165_plan[seat]={"started":g.ticks,"until":g.ticks+R165_WINDOW_TICKS,"paused":false,"pause_count":0,"resume_count":0}
		var start_row:Dictionary=row.duplicate(true)
		start_row["started"]=g.ticks;start_row["deadline"]=g.ticks+R165_WINDOW_TICKS
		_r165_record(seat,"plan_start",start_row)
	_r176_resume_intent(seat,row)
	return row

func _r165_commit_after_priorities(seat:int,p:Dictionary,row:Dictionary)->void:
	var g=match_state
	# ALL inherited layers, including recovery/fortification/storehouse/
	# doctrine/satellite, have now finished. Re-read actual current
	# authority and affordability; the initial plan never grants funds.
	var current:Dictionary=_r165_context(seat,p,row.facility,row.kind,row.full_army_path)
	if current.reason!="eligible":
		if current.reason in R176_TRANSIENT_CONTEXT:
			if _r176_pause_intent(seat,current.reason,current):current["r176_intent_paused"]=true
		else:_r165_release(seat,current.reason)
		_r165_note(seat,current.reason,current)
		return
	if not r165_plan.has(seat) or g.ticks>=int(r165_plan[seat].until):
		_r165_release(seat,"deadline")
		_r165_note(seat,"plan_deadline",current)
		return
	if r165_plan[seat].get("paused",false):
		_r165_note(seat,"inactive_intent_cannot_commit",current)
		return
	if not _afford(p,current.actual_fee,current.claim_reserve):
		_r165_note(seat,"plan_wait_actual_funds",current)
		return
	var before:Array=g.bank(seat)
	var pop:int=g.worker_population(seat)
	var plan:Dictionary=r165_plan[seat].duplicate(true)
	if not g.hire_worker(seat):
		_r165_release(seat,"native_hire_rejected")
		_r165_note(seat,"native_hire_rejected",current)
		return
	# Native real fee and queue, with actual existing fee/claim and
	# current living field/guard proof. No synthetic roster mutation.
	_paid_civic(seat,"parallel_planned_paid_worker",pop,before,current.actual_fee)
	_op_record(seat,"competitive_paid_worker",pop,-1)
	parallel_growth.due[seat]=g.ticks+parallel_growth.DECISION_COOLDOWN
	parallel_growth._record(g,seat,"paid_worker",{"population":pop,"capacity":current.capacity,"target":current.target,"demand":current.work_slots,"field":current.field,"before":before,"after":g.bank(seat),"cost":current.actual_fee,"reserve":current.claim_reserve,"ready":p.worker_ready,"r165_ordinary_priority":true,"r165_actual_unreserved_field":current.unreserved_field,"r165_actual_guard_ids":current.actual_protected_guard_ids.duplicate(),"r165_actual_mandatory_reserve":current.current_civic_reserve,"r165_actual_visible_enemy":current.visible_enemy.duplicate(true),"r165_actual_wood_remaining":current.actual_wood_remaining,"r165_actual_wood_collectors":current.actual_wood_collectors,"r176_plan_started":plan.started,"r176_plan_deadline":plan.until,"r176_pause_count":int(plan.get("pause_count",0)),"r176_resume_count":int(plan.get("resume_count",0))})
	_r165_record(seat,"actual_paid_worker",{"before":before,"after":g.bank(seat),"cost":current.actual_fee,"claim_reserve":current.claim_reserve,"ready":p.worker_ready,"field":current.field,"r176_plan_started":plan.started,"r176_plan_deadline":plan.until,"r176_resume_count":int(plan.get("resume_count",0))})
	_r165_release(seat,"paid_worker")
	_r165_note(seat,"actual_paid_worker",current)

func _try_recruit(seat:int,p:Dictionary,facility:int,kind:String)->bool:
	# This is the actual inherited ordinary recruitment call. Prepare
	# only one reserve in that decision. A higher-priority post-ordinary
	# action can still spend the same real bank before civilian payment.
	if r165_decision_seat==seat and not r165_ordinary_seen:
		r165_ordinary_seen=true
		r165_candidate=_r165_prepare_decision(seat,p,facility,kind,false)
		if r165_candidate.reason=="eligible":
			var spec:Dictionary=match_state.unit_spec(kind)
			var population:int=0
			for id:int in p.troop_ids:
				if match_state.people[id].hp>0.:population+=1
			for site:Dictionary in match_state.sites:
				if site.owner==seat:population+=site.queue.size()
			var native_slot:bool=match_state._can_order(seat) and not spec.is_empty() and spec.facility=="barracks" and match_state._live_hall_site(match_state.sites[facility]) and population<match_state.troop_cap(seat)
			r165_candidate["actual_recruit_population"]=population
			r165_candidate["actual_recruit_cap"]=match_state.troop_cap(seat)
			r165_candidate["actual_recruit_slot"]=native_slot
			if native_slot and _afford(p,spec.cost,r165_candidate.claim_reserve) and not _afford(p,spec.cost,r165_candidate.civilian_goal):
				r165_candidate["actual_optional_recruit_deferred"]=true
				_r165_record(seat,"defer_optional_recruit",{"kind":kind,"bank":match_state.bank(seat),"actual_recruit_fee":spec.cost,"civilian_goal":r165_candidate.civilian_goal,"claim_reserve":r165_candidate.claim_reserve,"actual_recruit_population":population,"actual_recruit_cap":match_state.troop_cap(seat)})
				return false # no troop bought; correct native return contract
	return super._try_recruit(seat,p,facility,kind)

func _r165_outer_priority_stamp()->Array:
	# These are the actual post-ordinary inherited scopes which may issue
	# a real paid or no-fee action before optional civilian growth.
	var stamp:Array=[]
	for events:Array in [recovery_orders,fortification_orders,counter_siege_orders,storehouse_orders,doctrine_orders,satellite_orders,home_recall_receipts,secure_composition_receipts]:
		stamp.append([events.size(),"" if events.is_empty() else str(events[-1])])
	return stamp

func _economy(seat:int,p:Dictionary)->void:
	var g=match_state
	var before:Array=g.bank(seat)
	var worker_before:Dictionary={}
	var site_count:int=g.sites.size()
	var ready_before:int=p.worker_ready
	if _selected(seat):
		for id:int in p.worker_ids:
			var a:Dictionary=g.people[id]
			worker_before[id]=[a.mode,a.job,a.phase,a.goal,a.cargo,a.work,a.cursor,a.pace]
	var outer_before:Array=_r165_outer_priority_stamp()
	r165_decision_seat=seat;r165_ordinary_seen=false;r165_candidate={}
	super._economy(seat,p)
	r165_decision_seat=-1
	if not _selected(seat):return
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	var unchanged_spend:bool=before==g.bank(seat) and site_count==g.sites.size() and ready_before==p.worker_ready
	var unchanged_outer:bool=outer_before==_r165_outer_priority_stamp()
	# When actual living field reached the original ordinary cap (nine),
	# no ordinary recruit call is expected. Consider one civilian only
	# after ALL inherited decisions have actually made no commitment.
	if not r165_ordinary_seen and unchanged_spend and unchanged_outer and ordinary.field>=9:
		r165_candidate=_r165_prepare_decision(seat,p,_owned_facility(seat,"barracks"),ordinary.kind,true)
	if not unchanged_spend or not unchanged_outer:
		# An actual higher-priority payment always ends the plan. An
		# inherited no-fee outer action may suspend only an existing
		# plan if all other current hard gates still allow it.
		var paused:bool=false
		if not unchanged_spend:_r165_release(seat,"inherited_priority")
		else:paused=_r176_pause_without_ordinary(seat,p,"inherited_outer_work_priority",ordinary)
		_r165_note(seat,"inherited_paid_priority" if not unchanged_spend else "inherited_outer_work_priority",{"bank_before":before,"bank_after":g.bank(seat),"field":ordinary.field,"age":p.age,"initial_ordinary_gate":r165_candidate.get("reason","not_reached"),"r176_intent_paused":paused})
	elif r165_candidate.is_empty():
		var paused:bool=_r176_pause_without_ordinary(seat,p,"ordinary_not_reached",ordinary)
		_r165_note(seat,"ordinary_not_reached",{"bank":g.bank(seat),"field":ordinary.field,"age":p.age,"r176_intent_paused":paused})
	elif r165_candidate.reason=="eligible":
		_r165_commit_after_priorities(seat,p,r165_candidate)
	else:
		_r165_note(seat,r165_candidate.reason,r165_candidate)
	if before!=g.bank(seat) or site_count!=g.sites.size() or ready_before!=p.worker_ready:return
	# Original R135 normal surplus hiring, housing and employment remain
	# unchanged when this planned-civilian path did not take a payment.
	if g.map.get_script()!=ParallelModel.ParallelMap or g.map.width!=337 or not g.map.hex:return
	if p.age<2 or p.age_ready>0 or p.guild_ready>0 or _home_enemy(seat,p):return
	if satellite_expeditions.has(seat) or retained_guards.has(seat):return
	if ordinary.field<4:return
	var reserve:Dictionary=_reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat))
	if reserve.kind!="" or (budget.has(seat) and budget[seat]!=[0,0,0]):return
	var surplus_reserve:Array=ordinary.goal.duplicate()
	var unchanged:Array=[]
	for id:int in _workers(seat,p):
		var a:Dictionary=g.people[id]
		if worker_before.get(id,[])==[a.mode,a.job,a.phase,a.goal,a.cargo,a.work,a.cursor,a.pace]:
			unchanged.append(id)
	parallel_growth.tick(g,seat,p,ordinary.field,surplus_reserve,unchanged,Callable(self,"_op_record"))
	if r165_plan.has(seat) and ready_before!=p.worker_ready:_r165_release(seat,"original_surplus_paid_worker")
