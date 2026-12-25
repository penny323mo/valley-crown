extends "res://frontier_v10_regional_mobilization_ai.gd"
## One actual affordable production-vs-civic opening decision, never model changes.
const OPEN_BUDGET_POLICY:="regional_paid_complementary_before_age_research_v1"
var opening_budget_attempted:Dictionary={}
var opening_budget_receipts:Array=[]
var _opening_budget_seat:=-1
var _opening_budget_tick:=-1
var _opening_budget_queries:=0
var _opening_budget_role:=""
func _opening_budget_candidate(seat:int,p:Dictionary)->Dictionary:
	var g=match_state
	if not _selected(seat) or not mobilization.has(seat) or mobilization[seat].phase!="mobilizing" or mobilization[seat].started!=0 or g.ticks>=mobilization[seat].deadline:return {}
	if p.age!=1 or p.age_ready!=0 or not g.age2_available(seat) or _home_enemy(seat,p) or retained_guards.has(seat) or satellite_expeditions.has(seat):return {}
	var army:=_mobilization_army(seat,p)
	if army.size()!=3 or p.troop_ids.size()!=3 or mobilization[seat].initial.size()!=2:return {}
	if not army.all(func(a):return g._visible(seat,a.pos) and a.mode!="attack" and not counter_active.has(a.id)):return {}
	var own:Dictionary=_current_force(seat,p);var their:Dictionary=_visible_force(seat)
	if their.siege_crew>0:return {}
	var paid:Array=army.filter(func(a):return not mobilization[seat].initial.has(a.id))
	if paid.size()!=1:return {}
	var role:=""
	if paid[0].kind=="spear" and own.spear==2 and own.bow==1:role="bow"
	elif paid[0].kind=="bow" and own.spear==1 and own.bow==2:role="spear"
	if role=="":return {}
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.kind!=role or ordinary.field!=3:return {}
	var fee:Array=g.unit_spec(role).cost
	if not _afford(p,fee,MatchState.CLAIM_PRICE):return {}
	var site:int=_owned_facility(seat,"barracks")
	if site<0 or not g.sites[site].done or not g._live_hall_site(g.sites[site]) or not g._visible(seat,g.sites[site].pos):return {}
	for s:Dictionary in g.sites:
		if s.owner==seat and not s.queue.is_empty():return {}
	if g.troop_cap(seat)<=3:return {}
	return {"site":site,"first_role":paid[0].kind,"first_actor":paid[0].id,"role":role,"ordinary":ordinary.duplicate(true),"visible_force":their.duplicate(true)}
func _reserve_need(seat:int,p:Dictionary,field:int,farm:int,workshop:int)->Dictionary:
	var old:Dictionary=super._reserve_need(seat,p,field,farm,workshop)
	if _opening_budget_seat!=seat or _opening_budget_tick!=match_state.ticks or field!=3 or old.kind!="age2" or old.cost!=MatchState.AGE2_COST:return old
	var choice:=_opening_budget_candidate(seat,p)
	if choice.is_empty() or choice.role!=_opening_budget_role:return old
	_opening_budget_queries+=1
	return {"kind":"","cost":[0,0,0]}
func _economy(seat:int,p:Dictionary)->void:
	var g=match_state
	if opening_budget_attempted.has(seat):super._economy(seat,p);return
	var choice:=_opening_budget_candidate(seat,p)
	if choice.is_empty():super._economy(seat,p);return
	var site:int=choice.site;var role:String=choice.role
	var old:Dictionary=super._reserve_need(seat,p,3,_farm(p),g.siege_workshop(seat))
	if old.kind!="age2" or old.cost!=MatchState.AGE2_COST:super._economy(seat,p);return
	opening_budget_attempted[seat]=g.ticks
	var before:Array=g.bank(seat);var old_queue:Array=g.sites[site].queue.duplicate(true)
	var old_age_ready:int=p.age_ready;var old_sites:int=g.sites.size();var old_worker_ready:int=p.worker_ready
	var fee:Array=g.unit_spec(role).cost.duplicate();var training:float=g.training_seconds(seat,role)
	_opening_budget_seat=seat;_opening_budget_tick=g.ticks;_opening_budget_queries=0;_opening_budget_role=role
	super._economy(seat,p)
	_opening_budget_seat=-1;_opening_budget_tick=-1;_opening_budget_role=""
	var after:Array=g.bank(seat);var queue:Array=g.sites[site].queue.duplicate(true)
	var accepted:bool=old_queue.is_empty() and queue.size()==1 and queue[0].kind==role and is_equal_approx(float(queue[0].left),training) and range(3).all(func(k):return before[k]-after[k]==fee[k]) and p.age_ready==old_age_ready and g.sites.size()==old_sites and p.worker_ready==old_worker_ready
	opening_budget_receipts.append({"tick":g.ticks,"seat":seat,"site":site,"role":role,"first_role":choice.first_role,"first_actor":choice.first_actor,"ordinary":choice.ordinary,"visible_force":choice.visible_force,"before":before,"after":after,"fee":fee,"reserve":MatchState.CLAIM_PRICE.duplicate(),"queue_before":old_queue,"queue_after":queue,"training":training,"age_ready_before":old_age_ready,"age_ready_after":p.age_ready,"original_plan":old.duplicate(true),"queries":_opening_budget_queries,"accepted":accepted,"sites_unchanged":old_sites==g.sites.size(),"hire_unchanged":old_worker_ready==p.worker_ready})

func _play(seat:int)->void:
	if not _selected(seat) or not mobilization.has(seat) or mobilization[seat].phase!="mobilizing":super._play(seat);return
	var g=match_state;var p:Dictionary=g.players[seat];var army:=_mobilization_army(seat,p)
	if _home_enemy(seat,p) or retained_guards.has(seat) or satellite_expeditions.has(seat) or army.any(func(a):return a.mode=="attack" or a.kind=="siege_crew" or counter_active.has(a.id)) or g.ticks>=mobilization[seat].deadline or _mobilization_ready(seat,p,army):super._play(seat);return
	var reason:=""
	if not opening_budget_attempted.has(seat):
		if army.size()<4 and (p.age!=1 or p.age_ready>0):reason="ordinary_age_path_committed"
		elif p.troop_ids.size()==3 and _opening_budget_candidate(seat,p).is_empty() and g.age2_available(seat) and _afford(p,MatchState.AGE2_COST):reason="ordinary_civic_budget_closes_path"
	else:
		var queued:=0
		for s:Dictionary in g.sites:
			if s.owner==seat and s.hp>0.0 and s.done:
				for q:Dictionary in s.queue:
					if q.kind in ["spear","bow"]:queued+=1
		if army.size()<4 and (p.troop_ids.size()>=4 or army.size()+queued<4):reason="ordinary_paid_cohort_unavailable"
	if reason!="":_mobilization_end(seat,reason)
	super._play(seat)
