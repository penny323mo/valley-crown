extends "res://frontier_realm_compact_unified_ai.gd"
## Isolated V6 controller. Exact old unified source unchanged. No UI/codec.
## Uses only ordinary paid Match commands. Prior policy keeps first refusal.
const DoctrineModel=preload("res://frontier_compact_doctrine_match.gd")
var doctrine_orders:Array=[]
var doctrine_paid:Array=[]
var doctrine_observed:Array=[]
var doctrine_pending:Dictionary={}
var doctrine_next_probe:Dictionary={}
var _doctrine_economy_active:=false
var _doctrine_ordinary_resume:=false
func _selected(seat:int)->bool:
	return super._enabled() and match_state.get_script()==DoctrineModel and match_state.doctrine_enabled() and match_state._can_order(seat) and seat!=human_seat

func _record(seat:int,command:String,target:int)->void:
	super._record(seat,command,target)
	if _doctrine_economy_active and command=="resume":_doctrine_ordinary_resume=true

func _observe_doctrines():
	# Observation only, no resource or decision mutation. Even a defeated
	# seat will be observed at the next update boundary.
	var g=match_state
	if g.get_script()!=DoctrineModel or not g.doctrine_enabled():return
	for seat:int in doctrine_pending.keys():
		var row:Dictionary=doctrine_pending[seat]
		var p:Dictionary=g.players[seat]
		if p.charter_pending==row.choice and p.charter_site==row.site:continue
		var outcome:="completed" if p.charter_choice==row.choice else "cancelled"
		doctrine_observed.append({"tick":g.ticks,"seat":seat,"kind":outcome,"site":row.site,"choice":row.choice,"paid_tick":row.tick,"ready":row.ready})
		doctrine_pending.erase(seat)

func update()->void:
	_observe_doctrines()
	super.update()

func _doctrine_need(seat:int,p:Dictionary)->Dictionary:
	var g=match_state
	var paid_troops:=maxi(0,p.troop_ids.size()-2) # model has exactly starting spear+bow; later IDs are ordinary paid production
	var queued:=0
	var farms:=0
	var production:=0
	for s:Dictionary in g.sites:
		if s.owner!=seat or not s.done or s.hp<=0 or not g._visible(seat,s.pos):continue
		if s.kind in ["barracks","stable","siege_workshop"]:
			production+=1
			queued+=s.queue.size()
	for id:int in p.worker_ids:
		var w:Dictionary=g.people[id]
		if w.hp<=0 or w.mode!="gather" or w.job<0 or w.job>=g.stock.size() or not g._visible(seat,w.pos):continue
		var crop:Dictionary=g.stock[w.job]
		if crop.owner==seat and crop.has("farm_site") and g._visible(seat,crop.pos):farms+=1
	var choice:=""
	# A sustained actual force/queue and cash to maintain production means
	# mobilisation. Otherwise real farm labor + delivered crop merit civic
	# economy. No arbitrary faction/seat selector, no unseen intel.
	if production>0 and paid_troops+queued>=4 and p.bank[0]>=120 and (queued>0 or farms==0):choice="military"
	elif p.crop_delivered>=48 and farms>=1:choice="economy"
	elif production>0 and paid_troops+queued>=4 and p.bank[0]>=120:choice="military"
	return {"choice":choice,"farmers":farms,"crop":p.crop_delivered,"paid_troops":paid_troops,"queued":queued,"production":production,"food":p.bank[0]}

func _doctrine_market_plot(seat:int,p:Dictionary)->int:
	var g=match_state
	var ids:Array=_idle_new(seat,p)
	if ids.is_empty():return -1
	var plots:Array=[]
	for c:Vector2i in g.map.area(p.keep,18):
		if g.map.distance(c-p.keep)<6 or not g.home_survey[seat].has(c) or not g._visible(seat,c):continue
		var cells:Array[Vector2i]=g.site_footprint("market",c)
		if not cells.all(func(q):return g.home_survey[seat].has(q) and g._visible(seat,q)):continue
		if cells.any(func(q):return not g._free(q) or g.map.artery_cells.has(q) or g.live_flag_stock_at(q)):continue
		if g.r435_exposed_people().any(func(a):return a.hp>0 and g._visible(seat,a.pos) and cells.has(a.pos)):continue
		plots.append(c)
	var actor:Dictionary=g.people[ids[0]]
	plots.sort_custom(func(a,b):var x:int=g.map.distance(a-actor.pos);var y:int=g.map.distance(b-actor.pos);return x<y if x!=y else _canonical_less(seat,a,b,p.entry))
	for c:Vector2i in plots.slice(0,16):
		for id:int in ids.slice(0,2):
			if g.build_open(seat,id,"market",c):return g.sites.size()-1
	return -1

func _doctrine_tick(seat:int,p:Dictionary)->bool:
	var g=match_state
	if not _selected(seat) or p.age!=3 or p.charter_choice!="" or p.charter_pending!="" or _home_enemy(seat,p):return false
	var force:Dictionary=_current_force(seat,p)
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field<4 or force.spear<1 or force.bow<1:return false
	if _reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat)).kind!="":return false
	var proof:=_doctrine_need(seat,p)
	var choice:String=proof.choice
	if choice=="":return false
	var market:=_owned_facility(seat,"market")
	# No new market while an old living site exists, even if unfinished.
	# Inherited ordinary _resume_facility runs before this strategy.
	if market<0:
		if not _afford(p,_sum(g.MARKET_SPEC.cost,g.CHARTER_COST),ordinary.goal):return false
		if g.ticks<int(doctrine_next_probe.get(seat,0)):return false
		doctrine_next_probe[seat]=g.ticks+130
		var before:Array=g.bank(seat)
		var site:=_doctrine_market_plot(seat,p)
		if site<0:return false
		_paid_civic(seat,"compact_doctrine_market",site,before,g.MARKET_SPEC.cost)
		var row:Dictionary={"tick":g.ticks,"seat":seat,"kind":"market","site":site,"worker":g.sites[site].builder,"before":before,"after":g.bank(seat),"cost":g.MARKET_SPEC.cost.duplicate(),"reserve":ordinary.goal.duplicate(),"proof":proof,"field":ordinary.field}
		doctrine_paid.append(row);doctrine_orders.append(row.duplicate(true))
		return true
	if not g.charter_available(seat,market) or not _afford(p,g.CHARTER_COST,ordinary.goal):return false
	var before:Array=g.bank(seat)
	if not g.begin_charter(seat,market,choice):return false
	_paid_civic(seat,"compact_doctrine_research",market,before,g.CHARTER_COST)
	var row:Dictionary={"tick":g.ticks,"seat":seat,"kind":"research","site":market,"choice":choice,"ready":p.charter_ready,"before":before,"after":g.bank(seat),"cost":g.CHARTER_COST.duplicate(),"reserve":ordinary.goal.duplicate(),"proof":proof,"field":ordinary.field}
	doctrine_paid.append(row);doctrine_orders.append(row.duplicate(true));doctrine_pending[seat]=row.duplicate(true)
	return true

func _economy(seat:int,p:Dictionary)->void:
	if not _selected(seat):return
	var g=match_state
	var before:Array=g.bank(seat)
	var recovery:=recovery_orders.size()
	var fort:=fortification_orders.size()
	var storage:=storehouse_orders.size()
	_doctrine_ordinary_resume=false
	_doctrine_economy_active=true
	super._economy(seat,p)
	_doctrine_economy_active=false
	var resumed:=_doctrine_ordinary_resume
	_doctrine_ordinary_resume=false
	if resumed or before!=g.bank(seat) or recovery!=recovery_orders.size() or fort!=fortification_orders.size() or storage!=storehouse_orders.size():return
	_doctrine_tick(seat,p)
