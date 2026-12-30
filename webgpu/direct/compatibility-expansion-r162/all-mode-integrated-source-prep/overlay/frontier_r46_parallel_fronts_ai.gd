extends "res://frontier_v36_civic_crossroads_food_access_ai.gd"
## The existing paid strategic controller with an explicit new model fence.
## Original target policy, timing, model resource access and fairness remain unchanged.
const ParallelModel=preload("res://frontier_v45_civic_parallel_fronts_match_candidate.gd")
func _lab_model(g)->bool:
	return g!=null and g.get_script()==ParallelModel and g.players.size()==6 and g.open_identity==ParallelModel.PARALLEL_MODEL_ID and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()

## R135: Six-player bots have the inherited fixed eight-worker civic goal,
## whereas the qualified four-player controller also has surplus economy.
## Extend the exact six model only. The original controller acts first;
## one bounded optional real paid housing/hiring/employment decision may
## consume genuine surplus without stealing the standing military reserve.
const ParallelGrowth=preload("res://frontier_r135_parallel_growth.gd")
var parallel_growth=ParallelGrowth.new()

# R152 bounded civilian capital window: after an established age-III
# army, correct perpetual wood-starvation by temporarily banking the
# actual next worker fee on top of the original recruit+claim reserve.
# Never divert mandatory civic/siege/defence payments or change a price.
const R152_WINDOW_TICKS:=104
const R152_COOLDOWN_TICKS:=260
var r152_window:Dictionary={}
var r152_next:Dictionary={}
var r152_decision_seat:int=-1
var r152_orders:Array=[] # bounded actual action observations; not input

func _r152_record(seat:int,action:String,extra:Dictionary):
	if r152_orders.size()>=256:r152_orders.pop_front()
	var row:Dictionary=extra.duplicate(true)
	row.merge({"seat":seat,"tick":match_state.ticks,"action":action},true)
	r152_orders.append(row)

func _r152_opportunity(seat:int,p:Dictionary)->Dictionary:
	var g=match_state
	if not _selected(seat) or p.age!=3 or p.age_ready>0 or p.guild_ready>0 or p.worker_ready>0 or _home_enemy(seat,p):return {}
	if satellite_expeditions.has(seat) or retained_guards.has(seat):return {}
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field<6:return {}
	var visible:Dictionary=_visible_force(seat)
	var opponent:int=visible.spear+visible.bow+visible.horse+visible.armour+visible.siege_crew
	if opponent>maxi(0,ordinary.field-2) or visible.siege_crew>0:return {}
	var reserve:Dictionary=_reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat))
	if reserve.kind!="" or (budget.has(seat) and budget[seat]!=[0,0,0]):return {}
	var work:Dictionary=parallel_growth._stock(g,seat,p)
	var pop:int=g.worker_population(seat)
	if pop<8 or pop>=g.worker_cap(seat) or pop>=mini(12,int(work.slots)) or work.active<pop-2 or work.nodes.is_empty() or work.material_slots[0]<2 or work.material_slots[1]<2:return {}
	# Current own finite home timber only; no unexplored or future stock,
	# no assumed income. Two current timber collectors and enough visible
	# remaining wood avoid diverting military spending into a barren home.
	var timber:int=0
	var wood_workers:int=0
	for id:int in p.stocks:
		var n:Dictionary=g.stock[id]
		if n.kind==1 and n.owner==seat and n.source<0 and g._visible(seat,n.pos) and not n.has("woodlot_site"):timber+=int(n.left)
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0. or a.mode!="gather" or a.job<0 or a.job>=g.stock.size():continue
		var n:Dictionary=g.stock[a.job]
		if n.kind==1 and n.owner==seat and n.id in p.stocks and n.left>0 and g._visible(seat,n.pos):wood_workers+=1
	if timber<128 or wood_workers<2:return {}
	var bank:Array=g.bank(seat)
	var goal:Array=_sum(ordinary.goal,g.WORKER_COST)
	# R144 actual shortage was wood, not food/iron. Preserve full pre-existing
	# recruit+claim margin AND actual worker cost; this is banking, not
	# lowering the old affordability gate.
	if bank[0]<goal[0] or bank[2]<goal[2] or bank[1]<g.CLAIM_PRICE[1] or goal[1]-bank[1]>40:return {}
	return {"kind":ordinary.kind,"field":ordinary.field,"opposing_visible":opponent,"population":pop,"target":mini(12,int(work.slots)),"goal":goal,"reserve":ordinary.goal.duplicate(),"timber":timber,"wood_workers":wood_workers,"bank":bank}

func _r152_prepare(seat:int,p:Dictionary):
	var g=match_state
	var row:Dictionary=_r152_opportunity(seat,p)
	if r152_window.has(seat):
		if row.is_empty() or g.ticks>=int(r152_window[seat].until):
			_r152_record(seat,"capital_window_end",{"reason":"ineligible" if row.is_empty() else "bounded_deadline","bank":g.bank(seat)})
			r152_window.erase(seat);r152_next[seat]=g.ticks+R152_COOLDOWN_TICKS
		else:
			row["until"]=r152_window[seat].until;r152_window[seat]=row
		return
	if row.is_empty() or g.ticks<int(r152_next.get(seat,0)):return
	# Do not intercept if ordinary growth can already spend in surplus;
	# start only on current demonstrated wood bottleneck.
	if row.bank[1]>=row.goal[1]:return
	row["until"]=g.ticks+R152_WINDOW_TICKS
	r152_window[seat]=row
	_r152_record(seat,"capital_window_start",row)

func _balance(seat:int,p:Dictionary,goal:Array):
	# Exact original lower-priority normal ordinary economy goal only.
	# A higher-priority civic, emergency or military plan keeps its goal.
	if r152_decision_seat==seat and r152_window.has(seat) and goal==[55,70,35] and not _r152_opportunity(seat,p).is_empty():
		var target:Array=goal.duplicate()
		target[1]=maxi(int(target[1]),int(r152_window[seat].goal[1])+24)
		super._balance(seat,p,target)
		return
	super._balance(seat,p,goal)

func _try_recruit(seat:int,p:Dictionary,facility:int,kind:String)->bool:
	# Pause only the currently optional ordinary spear/bow purchase, not
	# true combat counters, own defense, special siege or civic decisions.
	# The full next recruit+claim+worker reserve remains intact for payment.
	if r152_decision_seat==seat and r152_window.has(seat) and kind in ["spear","bow"] and (not budget.has(seat) or budget[seat]==[0,0,0]):
		var current:Dictionary=_r152_opportunity(seat,p)
		if not current.is_empty() and current.kind==kind and facility>=0 and facility==_owned_facility(seat,"barracks"):
			var site:Dictionary=match_state.sites[facility]
			var price:Dictionary=match_state.unit_spec(kind)
			var population:int=0
			for id:int in p.troop_ids:
				if match_state.people[id].hp>0.:population+=1
			for row:Dictionary in match_state.sites:
				if row.owner==seat:population+=row.queue.size()
			if site.owner==seat and site.done and site.hp>0. and site.queue.is_empty() and not price.is_empty() and population<match_state.troop_cap(seat) and _afford(p,price.cost,match_state.CLAIM_PRICE):
				_r152_record(seat,"defer_optional_recruit",{"kind":kind,"bank":match_state.bank(seat),"goal":current.goal,"field":current.field,"opposing_visible":current.opposing_visible,"actual_fee":price.cost,"claim_reserve":match_state.CLAIM_PRICE,"native_population":population,"native_cap":match_state.troop_cap(seat)})
				return false
	return super._try_recruit(seat,p,facility,kind)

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
	_r152_prepare(seat,p)
	r152_decision_seat=seat
	super._economy(seat,p)
	r152_decision_seat=-1
	if not _selected(seat) or before!=g.bank(seat) or site_count!=g.sites.size() or ready_before!=p.worker_ready:return
	if g.map.get_script()!=ParallelModel.ParallelMap or g.map.width!=337 or not g.map.hex:return
	if p.age<2 or p.age_ready>0 or p.guild_ready>0 or _home_enemy(seat,p):return
	if satellite_expeditions.has(seat) or retained_guards.has(seat):return
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field<4:return
	var reserve:Dictionary=_reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat))
	if reserve.kind!="" or (budget.has(seat) and budget[seat]!=[0,0,0]):return
	# The native force's preferred next paid ordinary recruit AND claim
	# costs are reserved even if the inherited queue was busy.
	var surplus_reserve:Array=ordinary.goal.duplicate()
	var unchanged:Array=[]
	for id:int in _workers(seat,p):
		var a:Dictionary=g.people[id]
		if worker_before.get(id,[])==[a.mode,a.job,a.phase,a.goal,a.cargo,a.work,a.cursor,a.pace]:
			unchanged.append(id)
	parallel_growth.tick(g,seat,p,ordinary.field,surplus_reserve,unchanged,Callable(self,"_op_record"))
	if r152_window.has(seat) and g.bank(seat)!=before:
		_r152_record(seat,"capital_window_real_paid_growth",{"before":before,"after":g.bank(seat),"native_ready":p.worker_ready})
		r152_window.erase(seat);r152_next[seat]=g.ticks+R152_COOLDOWN_TICKS

