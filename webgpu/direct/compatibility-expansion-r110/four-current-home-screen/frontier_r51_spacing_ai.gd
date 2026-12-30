extends "res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd"
## Exact new model gate only. Existing V19 paid strategic behavior is
## inherited; old AI, controllers and codecs remain untouched.
const SpacingModel=preload("res://frontier_r50_timber_reserved_contacts_candidate.gd")
func _lab_model(g)->bool:
	return g!=null and g.get_script()==SpacingModel and g.players.size()==4 and g.open_identity==SpacingModel.OPEN_MODEL_IDS[4] and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and g.traffic_scope() and g.throughput_scope()

## Separate source candidate: only existing expansion decisions may use
## visible-contact tactical reform; all exact existing model fences stay.
const TacticalReform=preload("res://frontier_r66_tactical_regroup.gd")
var tactical_reform
var _reform_visited:Dictionary={}
func _init(state,human:int=0,seed_value:int=1):
	super(state,human,seed_value)
	tactical_reform=TacticalReform.new(state)
func _play(seat:int)->void:
	# Per-decision only: never retain a tactical reservation after its current native threat disappears.
	r110_screen.erase(seat)
	# Clear the expansion retreat intention when overriding home defence
	# becomes necessary; inherited home/paid logic still owns this update.
	if tactical_reform!=null and _selected(seat) and _home_enemy(seat,match_state.players[seat]):
		tactical_reform.cancel(seat)
	_reform_visited.erase(seat)
	super._play(seat)
	if tactical_reform!=null and not _reform_visited.has(seat):tactical_reform.cancel(seat)
func _expand(seat:int,army:Array):
	army=_r110_remaining(seat,army)
	if army.is_empty():return
	if _selected(seat) and not _home_enemy(seat,match_state.players[seat]) and tactical_reform!=null:
		_reform_visited[seat]=true
		var protected_guard:int=-1
		# Protected worker-expedition guard is not moved by this feature.
		if retained_guards.has(seat):protected_guard=int(retained_guards[seat].guard)
		var supply_guard:int=int(supply[seat].guard)
		var mobile:Array=army.filter(func(t):return t.hp>0. and t.seat==seat and t.kind!="worker" and t.id!=protected_guard and t.id!=supply_guard)
		if tactical_reform.tick(seat,mobile,Callable(self,"_op_record")):return
	super._expand(seat,army)

## Paid population growth is deliberately subordinate to every inherited
## purchase, defense, charter, recovery and secure siege decision.
const CompetitiveGrowth=preload("res://frontier_r76_competitive_growth.gd")
const R76ResearchPolicy=preload("res://frontier_r76_research_ai_policy.gd")
var competitive_growth=CompetitiveGrowth.new()
func _economy(seat:int,p:Dictionary)->void:
	var g=match_state
	var before:Array=g.bank(seat)
	var worker_before:Dictionary={}
	if _selected(seat):
		for id:int in p.worker_ids:
			var a:Dictionary=g.people[id]
			worker_before[id]=[a.mode,a.job,a.phase,a.goal,a.cargo,a.work]
	super._economy(seat,p)
	if not _selected(seat) or before!=g.bank(seat):return
	if _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat):return
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field<4 or p.age<2:return
	var reserve:Dictionary=_reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat))
	if reserve.kind!="" or (budget.has(seat) and budget[seat]!=[0,0,0]):return
	# Retention of the ordinary preferred recruit + claim fee, even when
	# the inherited bank did not spend because production was busy.
	var surplus_reserve:Array=ordinary.goal.duplicate()
	var unchanged:Array=[]
	for id:int in _workers(seat,p):
		var a:Dictionary=g.people[id]
		if worker_before.has(id) and worker_before[id]==[a.mode,a.job,a.phase,a.goal,a.cargo,a.work]:
			unchanged.append(id)
	# R106: before optional extra hires/research, sustain the native food
	# economy only when the inherited decision spent nothing and the
	# current candidate worker was not retasked by it.
	if _r106_second_farm_step(seat,p,ordinary.field,surplus_reserve,unchanged):return
	# Record actual current worker commands immediately before this lower
	# priority growth step, not its diagnostic tape (never decision input).
	var before_growth:Dictionary={}
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		before_growth[id]=[a.mode,a.job,a.phase,a.goal,a.cargo,a.work,a.cursor,a.pace]
	var old_ready:int=p.worker_ready
	var old_sites:int=g.sites.size()
	competitive_growth.tick(g,seat,p,ordinary.field,surplus_reserve,unchanged,Callable(self,"_op_record"))
	# Only the last unused economy decision may consider research. No
	# same-step spending or competing hire/build/resume/idle reassignment.
	if before!=g.bank(seat) or old_ready!=p.worker_ready or old_sites!=g.sites.size():return
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if before_growth.get(id)!=[a.mode,a.job,a.phase,a.goal,a.cargo,a.work,a.cursor,a.pace]:return
	R76ResearchPolicy.consider(self,seat,p,before,surplus_reserve)

## R106: the inherited _farm/_assign_farm only service one farm even though
## the native model permits two. Preserve the first farm and mandatory age
## progression; invest in a second earned, actually defended renewable
## food source only with current evidence and ordinary recruit/hire reserves.
const R106_FOOD_PRESSURE:=160
const R106_FARM_COOLDOWN:=130
const R106_WORK_COOLDOWN:=52
const R106_GUARD_RADIUS:=12
const R106_MAX_PROBES:=4
const R106_FARM_OFFSETS:Array[Vector2i]=[
	Vector2i(-6,9),Vector2i(-6,-9),Vector2i(-9,8),Vector2i(-9,-8),
	Vector2i(-12,6),Vector2i(-12,-6),Vector2i(-12,10),Vector2i(-12,-10),
	Vector2i(-8,12),Vector2i(-8,-12),Vector2i(-15,6),Vector2i(-15,-6),
	Vector2i(-15,9),Vector2i(-15,-9),Vector2i(5,8),Vector2i(5,-8)]
var r106_due:Dictionary={}
var r106_plot_state:Dictionary={}
var r106_retry_state:Dictionary={}
var r106_hire_by_site:Dictionary={}
var r106_food_receipts:Array=[] # observations only, never decision input

func _r106_guard(seat:int,at:Vector2i)->int:
	var g=match_state
	for id:int in g.players[seat].troop_ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0. or a.seat!=seat or a.kind in ["worker","siege_crew"] or not g._visible(seat,a.pos) or a.mode=="attack":continue
		if g.map.distance(a.pos-at)>R106_GUARD_RADIUS:continue
		if a.mode=="move" and g.map.distance(a.goal-at)>R106_GUARD_RADIUS:continue
		return id
	return -1

func _r106_visible_threat(seat:int,at:Vector2i)->bool:
	var g=match_state
	for enemy:Dictionary in g.people.values():
		if enemy.hp<=0. or enemy.kind=="worker" or g.allied(seat,enemy.seat) or not g._visible(seat,enemy.pos):continue
		if g.map.distance(enemy.pos-at)<=8:return true
	return false

func _r106_farm_current(seat:int,site:Dictionary)->bool:
	var g=match_state
	return site.owner==seat and site.kind=="farm" and site.hp>0. and not site.get("ruined",false) and g._visible(seat,site.pos) and g.site_footprint("farm",site.pos).all(func(c):return g._visible(seat,c) and g.home_survey[seat].has(c))

func _r106_crop_workers(seat:int,site:Dictionary)->Array:
	var g=match_state
	if not site.done or not site.has("crop"):return []
	var crop:int=int(site.crop)
	if crop<0 or crop>=g.stock.size():return []
	var n:Dictionary=g.stock[crop]
	var farm_id:int=int(n.get("farm_site",-1))
	if farm_id<0 or farm_id>=g.sites.size():return []
	if n.id!=crop or n.owner!=seat or n.get("farm_owner",-1)!=seat or n.left<=0 or n.kind!=0 or n.source>=0 or n.pos!=site.pos or not is_same(g.sites[farm_id],site):return []
	var ids:Array=[]
	for id:int in g.players[seat].worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp>0. and a.seat==seat and a.mode=="gather" and a.job==crop:ids.append(id)
	return ids

func _r106_home_food(seat:int,p:Dictionary)->Dictionary:
	var g=match_state
	var total:=0
	for id:int in p.stocks:
		var n:Dictionary=g.stock[id]
		if n.kind!=0 or n.owner!=seat or n.source>=0 or n.has("farm_site") or n.has("woodlot_site"):continue
		if not g._visible(seat,n.pos):return {"known":false,"finite":0}
		total+=int(n.left)
	return {"known":true,"finite":total}

func _r106_food_workers(seat:int,p:Dictionary,unchanged:Array)->Array:
	var g=match_state
	var idle:Array=[]
	var spare:Array=[]
	for id:int in unchanged:
		var a:Dictionary=g.people[id]
		if a.hp<=0. or a.seat!=seat or a.cargo!=0 or not g._visible(seat,a.pos) or not g.home_survey[seat].has(a.pos):continue
		if a.mode=="idle":idle.append(id);continue
		# Only a redundant ordinary FOOD worker, then native worker safety.
		# Do not pull any collector with timed work or cargo, nor the sole
		# existing finite-food worker, primary farmer or managed timber.
		if a.mode!="gather" or a.phase!="seek" or a.work>0. or a.job<0 or a.job>=g.stock.size():continue
		var n:Dictionary=g.stock[a.job]
		if n.owner!=seat or n.kind!=0 or n.left<=0 or n.source>=0 or n.id not in p.stocks or n.has("farm_site") or n.has("woodlot_site") or not g._visible(seat,n.pos):continue
		var redundant:bool=false
		for other_id:int in p.worker_ids:
			if other_id==id:continue
			var other:Dictionary=g.people[other_id]
			if other.hp<=0. or other.mode!="gather" or other.job<0 or other.job>=g.stock.size():continue
			var other_node:Dictionary=g.stock[other.job]
			if other_node.owner==seat and other_node.kind==0 and other_node.source<0 and other_node.left>0 and other_node.id in p.stocks and not other_node.has("farm_site") and not other_node.has("woodlot_site") and g._visible(seat,other_node.pos):
				redundant=true;break
		if redundant:spare.append(id)
	idle.sort();spare.sort()
	return idle+spare

func _r106_record(seat:int,action:String,site:int,worker:int,info:Dictionary):
	if r106_food_receipts.size()>=128:r106_food_receipts.pop_front()
	var row:Dictionary=info.duplicate(true)
	row.merge({"tick":match_state.ticks,"seat":seat,"action":action,"site":site,"worker":worker},true)
	r106_food_receipts.append(row)
	_op_record(seat,"renewable_"+action,site,worker)

func _r106_retry(seat:int,signature:Array)->bool:
	var s:Dictionary=r106_retry_state.get(seat,{})
	if s.is_empty() or s.signature!=signature:s={"signature":signature.duplicate(true),"attempts":0};r106_retry_state[seat]=s
	if int(s.attempts)>=3:return false
	s.attempts+=1
	return true

func _r106_second_farm_step(seat:int,p:Dictionary,field:int,ordinary_reserve:Array,unchanged:Array)->bool:
	var g=match_state
	if not _selected(seat) or seat==human_seat or p.age!=3 or p.age_ready>0 or p.guild_ready>0 or field<4 or g.ticks<int(r106_due.get(seat,0)) or not g.estate_enabled() or not g.guild_enabled():return false
	if _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat) or tactical_reform.plans.has(seat) or g.r76_research_jobs.has(seat):return false
	if ordinary_reserve.size()!=3:return false
	var farms:Array=[]
	for i:int in g.sites.size():
		var row:Dictionary=g.sites[i]
		if row.owner==seat and row.kind=="farm" and row.hp>0.:
			if not _r106_farm_current(seat,row):return false
			farms.append(i)
	if farms.is_empty() or farms.size()>g.MAX_FARMS:return false
	var ids:=_r106_food_workers(seat,p,unchanged)
	var primary:Dictionary=g.sites[farms[0]]
	if not primary.done or _r106_crop_workers(seat,primary).size()<g.farm_capacity():return false
	# Service already-paid second farm first. No extra fee, no fake crop
	# assignment, no unlimited retries on an unchanged failed situation.
	if farms.size()==2:
		var index:int=farms[1]
		var s:Dictionary=g.sites[index]
		var guard:=_r106_guard(seat,s.pos)
		if guard<0 or _r106_visible_threat(seat,s.pos):return false
		var bank:Array=g.bank(seat)
		if not s.done:
			var builder:Dictionary=g.people.get(s.builder,{})
			if not builder.is_empty() and builder.hp>0. and builder.mode=="build" and builder.job==index:return false
			if ids.is_empty() or not _r106_retry(seat,["resume",index,s.builder,ids]):return false
			r106_due[seat]=g.ticks+R106_FARM_COOLDOWN
			for id:int in ids.slice(0,2):
				if not g.resume_construction(seat,id,index):continue
				_r106_record(seat,"second_farm_resume",index,id,{"before":bank,"after":g.bank(seat),"guard":guard,"native_builder":s.builder,"native_done":s.done})
				return true
			return false
		var assigned:Array=_r106_crop_workers(seat,s)
		if not s.has("crop") or assigned.size()>=g.farm_capacity():return false
		var crop:int=s.crop
		if crop<0 or crop>=g.stock.size():return false
		var n:Dictionary=g.stock[crop]
		if n.owner!=seat or n.get("farm_owner",-1)!=seat or n.get("farm_site",-1)!=index or n.kind!=0 or n.source>=0 or n.left<=0 or n.pos!=s.pos:return false
		if ids.is_empty():
			# A genuinely vacant, already paid renewable job may justify one
			# ordinary paid villager; never spawn or imply a future gather.
			# Existing worker queue/cap and military+claim reserve respected.
			if p.worker_ready>0 or g.worker_population(seat)>=mini(12,g.worker_cap(seat)) or int(r106_hire_by_site.get(index,0))>=g.farm_capacity():return false
			if p.worker_ids.any(func(id):return g.people[id].hp>0. and g.people[id].mode=="idle" and g.people[id].cargo==0):return false
			var fee:Array=g.WORKER_COST
			if not range(3).all(func(i):return bank[i]>=int(fee[i])+int(ordinary_reserve[i])):return false
			var contacts:Array=g.site_contact("farm",s.pos).filter(func(c):
				if not g._visible(seat,c) or not g._free(c):return false
				for id:int in assigned:
					if g.people[id].get("farm_contact",Vector2i.ZERO)==c:return false
				return true)
			r106_due[seat]=g.ticks+R106_FARM_COOLDOWN
			if not _r106_retry(seat,["hire",index,crop,assigned,g.worker_population(seat)]):return false
			# Read-only native visible route witness from normal home entry.
			if contacts.is_empty() or g._repair_path(seat,p.entry,contacts).is_empty():return false
			if not g.hire_worker(seat):return false
			r106_hire_by_site[index]=int(r106_hire_by_site.get(index,0))+1
			_r106_record(seat,"paid_second_farm_worker",index,-1,{"before":bank,"after":g.bank(seat),"cost":fee.duplicate(),"reserve":ordinary_reserve.duplicate(),"crop":crop,"actual_vacant_slots":g.farm_capacity()-assigned.size(),"guard":guard,"ready":p.worker_ready,"population":g.worker_population(seat)})
			return true
		if not _r106_retry(seat,["gather",index,crop,assigned,ids]):return false
		r106_due[seat]=g.ticks+R106_WORK_COOLDOWN
		for id:int in ids.slice(0,2):
			if not g.gather(seat,id,crop):continue
			var a:Dictionary=g.people[id]
			_r106_record(seat,"second_farm_work",index,id,{"before":bank,"after":g.bank(seat),"crop":crop,"native_job":a.job,"native_mode":a.mode,"native_contact":a.goal,"guard":guard})
			return true
		return false
	# New paid expansion only when ordinary home food is actually low,
	# existing renewable capacity is occupied, and one actual recruit +
	# claim + future worker fee remains in the treasury after 100W.
	if farms.size()!=1 or g.farm_count(seat)>=g.MAX_FARMS or g.worker_population(seat)<8 or ids.is_empty():return false
	var first_crop:int=int(primary.get("crop",-1))
	if first_crop<0 or first_crop>=g.stock.size() or g.stock[first_crop].get("produced",0)<=0:return false
	var pressure:=_r106_home_food(seat,p)
	if not pressure.known or pressure.finite>R106_FOOD_PRESSURE:return false
	var fee:Array=g._building_spec("farm").cost
	var reserve:Array=[]
	for i:int in 3:reserve.append(int(ordinary_reserve[i])+int(g.WORKER_COST[i]))
	var before:Array=g.bank(seat)
	if not range(3).all(func(i):return before[i]>=int(fee[i])+int(reserve[i])):return false
	# One complete pass through these local candidates per meaningful own
	# layout change; budget four native placement calls and cooldown.
	var own_sites:Array=[]
	for j:int in g.sites.size():
		var site:Dictionary=g.sites[j]
		if site.owner==seat and site.hp>0. and g._visible(seat,site.pos):own_sites.append([j,site.pos,site.done])
	var signature:Array=[farms[0],own_sites,g.home_survey[seat].size()]
	var scan:Dictionary=r106_plot_state.get(seat,{})
	if scan.is_empty() or scan.signature!=signature:scan={"signature":signature.duplicate(true),"cursor":0};r106_plot_state[seat]=scan
	if int(scan.cursor)>=R106_FARM_OFFSETS.size():return false
	r106_due[seat]=g.ticks+R106_FARM_COOLDOWN
	var probes:=0
	while int(scan.cursor)<R106_FARM_OFFSETS.size() and probes<R106_MAX_PROBES:
		var k:int=scan.cursor
		scan.cursor+=1
		var at:Vector2i=p.keep+g.map.seat_local(R106_FARM_OFFSETS[k],seat)
		var cells:Array=g.site_footprint("farm",at)
		if not cells.all(func(c):return g._visible(seat,c) and g.home_survey[seat].has(c) and g._free(c)):continue
		var guard:=_r106_guard(seat,at)
		if guard<0 or _r106_visible_threat(seat,at):continue
		probes+=1
		var id:int=ids[posmod(probes-1,ids.size())]
		if not g.build_open(seat,id,"farm",at):continue
		var index:int=g.sites.size()-1
		_r106_record(seat,"paid_second_farm",index,id,{"before":before,"after":g.bank(seat),"cost":fee.duplicate(),"reserve":reserve.duplicate(),"finite_home_food":pressure.finite,"previous_farm":farms[0],"first_farm_workers":_r106_crop_workers(seat,primary).size(),"native_pos":g.sites[index].pos,"native_builder":g.sites[index].builder,"guard":guard,"guard_distance":g.map.distance(g.people[guard].pos-at),"actual_plot_cells":cells.size()})
		return true
	return false

## R110: current visible home defence, independent of renewable-food
## eligibility. R106 remains exact; no early farm spend to force coverage.
## The inherited home guard handles only one nearby actor. A small visible
## multi-actor screen protects current productive home when actually raided.
const R110_MAX_EXTRA:=2
const R110_MAX_VISIBLE_ROUTE:=26
const R110_MAX_PREFLIGHT:=6
const R110_RETRY_TICKS:=52
var r110_screen:Dictionary={} # only real current accepted/ongoing orders, scoped to this decision
var r110_attempt_after:Dictionary={}
var r110_defense_receipts:Array=[] # observations only

func _r110_remaining(seat:int,army:Array)->Array:
	if not _selected(seat) or not r110_screen.has(seat):return army
	var ids:Array=r110_screen[seat]
	return army.filter(func(a):return not a.id in ids)

func _r110_home_threats(seat:int,p:Dictionary)->Array:
	var g=match_state
	var threats:Array=[]
	for e:Dictionary in g.people.values():
		if e.hp<=0. or e.kind=="worker" or g.allied(seat,e.seat) or not g._visible(seat,e.pos):continue
		if g.map.distance(e.pos-p.entry)<=14:threats.append(e)
	threats.sort_custom(func(a,b):
		var da:int=g.map.distance(a.pos-p.entry)
		var db:int=g.map.distance(b.pos-p.entry)
		return a.id<b.id if da==db else da<db)
	return threats.slice(0,8)

func _r110_current_home_attack(a:Dictionary,threats:Array)->bool:
	return a.mode=="attack" and a.attack.get("kind","")=="unit" and threats.any(func(e):return e.id==a.attack.get("id",-1))

func _r110_guard_protected(seat:int,id:int)->bool:
	if int(supply[seat].guard)==id:return true
	return retained_guards.has(seat) and int(retained_guards[seat].guard)==id

func _r110_note(seat:int,a:Dictionary,e:Dictionary,route:Dictionary,bank:Array):
	var g=match_state
	var row:Dictionary={"tick":g.ticks,"seat":seat,"actor":a.id,"enemy":e.id,"actor_kind":a.kind,"actual_mode":a.mode,"actual_target":a.attack.duplicate(true),"actor_pos":a.pos,"enemy_pos":e.pos,"home_distance":g.map.distance(e.pos-g.players[seat].entry),"visible_preflight_steps":route.cells.size(),"actual_goal":a.goal,"bank_before":bank,"bank_after":g.bank(seat)}
	if r110_defense_receipts.size()>=128:r110_defense_receipts.pop_front()
	r110_defense_receipts.append(row)
	_op_record(seat,"current_home_reinforcement",e.id,a.id)

func _defend_home(seat:int,army:Array)->int:
	# Retain already qualified original local guard decision without change.
	var primary:int=super._defend_home(seat,army)
	if not _selected(seat):return primary
	var g=match_state
	var p:Dictionary=g.players[seat]
	var threats:=_r110_home_threats(seat,p)
	if threats.is_empty():return primary
	# One local defender per actual visible military threat, capped at
	# three including original guard. Don't abandon a protected expedition
	# or supply guard, or an actor currently engaged in close local combat.
	var target_count:int=mini(3,threats.size())
	var count:=0
	if primary>=0 and _r110_current_home_attack(g.people[primary],threats):count=1
	var extra:Array=[]
	var candidates:Array=[]
	for a:Dictionary in army:
		if a.id==primary or a.hp<=0. or a.seat!=seat or a.kind not in ["spear","bow","horse"] or _r110_guard_protected(seat,a.id) or not g._visible(seat,a.pos):continue
		if _r110_current_home_attack(a,threats):
			if count<target_count and extra.size()<R110_MAX_EXTRA:
				extra.append(a.id);count+=1
			continue
		if g.map.distance(a.pos-p.entry)>R110_MAX_VISIBLE_ROUTE:continue
		if a.mode=="attack":
			var old:Dictionary=g._target(a.attack.get("kind",""),int(a.attack.get("id",-1)))
			if not old.is_empty() and old.data.hp>0. and g._visible(seat,old.pos) and g.map.distance(a.pos-old.pos)<=6:continue
		candidates.append(a)
	candidates.sort_custom(func(a,b):
		var da:int=g.map.distance(a.pos-p.entry)
		var db:int=g.map.distance(b.pos-p.entry)
		return a.id<b.id if da==db else da<db)
	var checks:=0
	for a:Dictionary in candidates:
		if count>=target_count or extra.size()>=R110_MAX_EXTRA or checks>=R110_MAX_PREFLIGHT:break
		if g.ticks<int(r110_attempt_after.get(a.id,0)):continue
		var ordered:bool=false
		for e:Dictionary in threats.slice(0,2):
			if checks>=R110_MAX_PREFLIGHT:break
			checks+=1
			var target:Dictionary=g._target("unit",e.id)
			if target.is_empty() or not g._visible(seat,target.pos):continue
			var land:Array=g._attack_land("unit",target,g.unit_spec(a.kind))
			var route:Dictionary=g._repair_path(seat,a.pos,land)
			if route.is_empty() or route.cells.size()>R110_MAX_VISIBLE_ROUTE:continue
			var before:Array=g.bank(seat)
			if not g.attack(seat,a.id,"unit",e.id):continue
			if not _r110_current_home_attack(a,threats):continue
			extra.append(a.id);count+=1;ordered=true
			_r110_note(seat,a,e,route,before)
			break
		if not ordered:r110_attempt_after[a.id]=g.ticks+R110_RETRY_TICKS
	if not extra.is_empty():r110_screen[seat]=extra
	return primary

func _supply_guard(seat:int,army:Array)->int:
	var remaining:=_r110_remaining(seat,army)
	if remaining.is_empty():return -1
	return super._supply_guard(seat,remaining)

func _muster(seat:int,army:Array):
	var remaining:=_r110_remaining(seat,army)
	if remaining.is_empty():return
	super._muster(seat,remaining)

func _castle_pressure(seat:int,army:Array):
	var remaining:=_r110_remaining(seat,army)
	if remaining.is_empty():return
	# Native parent only enters castle pressure with four actual mixed
	# attackers. Recheck after reserving the real current home screen.
	if _selected(seat) and remaining.size()!=army.size() and (remaining.size()<4 or not remaining.any(func(a):return a.kind=="spear") or not remaining.any(func(a):return a.kind=="bow")):
		_expand(seat,remaining)
		return
	super._castle_pressure(seat,remaining)
