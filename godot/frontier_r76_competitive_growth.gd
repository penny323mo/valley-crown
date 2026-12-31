extends RefCounted
## Paid economic expansion after a stable early army. No model mutation,
## no fog bypass, and no actor creation other than ordinary hire_worker.
const DECISION_COOLDOWN:=52
const PLOT_COOLDOWN:=130
const MAX_PLOT_PROBES:=4
const MAX_GATHER_PROBES:=3
const HOME_NODE_WORKERS:=2
const MIN_STOCK_PER_SLOT:=32
const HOUSE_OFFSETS:Array[Vector2i]=[
	Vector2i(-8,6),Vector2i(-8,-6),Vector2i(-11,6),Vector2i(-11,-6),
	Vector2i(-6,8),Vector2i(-6,-8),Vector2i(-14,8),Vector2i(-14,-8),
	Vector2i(-10,10),Vector2i(-10,-10),Vector2i(-17,6),Vector2i(-17,-6)]
var due:Dictionary={}
var plot_cursor:Dictionary={}
var receipts:Array=[] # Observations only, never decision input.

func _record(g,seat:int,action:String,extra:Dictionary)->void:
	if receipts.size()>=256:receipts.pop_front()
	var row:Dictionary=extra.duplicate(true)
	row.merge({"tick":g.ticks,"seat":seat,"action":action},true)
	receipts.append(row)

func _afford(bank:Array,cost:Array,reserve:Array)->bool:
	return range(3).all(func(i):return bank[i]>=cost[i]+reserve[i])

# Exact canonical R50 four-player AI already counts managed farm
# workers in active/total slots. Count only authenticated, currently
# producing paid farm workers in the food MATERIAL category too, after
# finite home berries no longer supply it. Never increase total slots,
# speculate about unassigned contacts, or affect R135's six-seat rules.
func _r76_four_paid_food_slots(g,seat:int,p:Dictionary,managed:int)->int:
	if g==null or g.get_script()==null or g.get_script().resource_path!="res://frontier_r50_timber_reserved_contacts_candidate.gd" or not g.has_method("r76_research_scope") or not g.r76_research_scope() or g.players.size()!=4 or seat<0 or seat>=4 or p.seat!=seat:return 0
	if not g.estate_enabled() or g.farm_capacity()!=2 or p.crop_delivered<=0:return 0
	var per_farm:Dictionary={}
	var contacts:Dictionary={}
	var count:int=0
	for id:int in p.worker_ids:
		var a:Dictionary=g.people.get(id,{})
		if a.is_empty() or a.seat!=seat or a.kind!="worker" or a.hp<=0. or a.mode!="gather" or a.job<0 or a.job>=g.stock.size() or not g._visible(seat,a.pos):continue
		var n:Dictionary=g.stock[a.job]
		if not g._visible(seat,n.pos) or n.id!=a.job or n.kind!=0 or n.owner!=seat or n.source>=0 or n.left<=0 or not n.has("farm_site") or n.get("farm_owner",-1)!=seat or n.get("produced",0)<=0:continue
		var index:int=n.farm_site
		if index<0 or index>=g.sites.size():continue
		var site:Dictionary=g.sites[index]
		if not g._visible(seat,site.pos) or site.kind!="farm" or site.owner!=seat or not site.done or site.hp<=0. or site.get("crop",-1)!=n.id or site.pos!=n.pos:continue
		if int(per_farm.get(index,0))>=g.farm_capacity() or not a.has("farm_contact"):continue
		var contact:Vector2i=a.farm_contact
		if contacts.has(contact) or not g.home_survey[seat].has(contact) or not g._visible(seat,contact) or not g._free(contact) or not contact in g.site_contact("farm",site.pos):continue
		if not g.site_footprint("farm",site.pos).all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):continue
		if a.phase=="seek":
			if a.cargo!=0 or a.goal!=contact:continue
		elif a.phase=="deliver":
			if a.cargo<=0 or a.material!=0 or a.get("crop_origin",-1)!=n.id:continue
		else:continue
		per_farm[index]=int(per_farm.get(index,0))+1;contacts[contact]=true;count+=1
	return mini(count,managed)

func _stock(g,seat:int,p:Dictionary)->Dictionary:
	var nodes:Array=[]
	var assigned:Dictionary={}
	var active:=0
	var managed:=0
	var total:=0
	var material_slots:Array=[0,0,0]
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0. or a.mode!="gather" or a.job<0 or a.job>=g.stock.size():continue
		var n:Dictionary=g.stock[a.job]
		if not g._visible(seat,n.pos) or n.owner!=seat or n.left<=0:continue
		if n.has("farm_site") or n.has("woodlot_site"):managed+=1;active+=1;continue
		if n.source>=0 or n.id not in p.stocks:continue
		assigned[n.id]=int(assigned.get(n.id,0))+1
		active+=1
	# Only authored own home piles, currently visible and physically useful.
	# The exact R50 native gather allocator selects contact/route; no
	# dynamic satellite, hidden enemy or managed farm capacity speculation.
	for id:int in p.stocks:
		var n:Dictionary=g.stock[id]
		if not g._visible(seat,n.pos) or n.owner!=seat or n.source>=0 or n.kind<0 or n.kind>2 or n.left<MIN_STOCK_PER_SLOT:continue
		if n.has("farm_site") or n.has("woodlot_site"):continue
		var slots:int=mini(HOME_NODE_WORKERS,int(n.left/MIN_STOCK_PER_SLOT))
		var count:int=assigned.get(id,0)
		total+=slots;material_slots[n.kind]+=slots
		if count<slots:nodes.append({"id":id,"at":n.pos,"material":n.kind,"slots":slots,"assigned":count})
	material_slots[0]+=_r76_four_paid_food_slots(g,seat,p,managed)
	return {"nodes":nodes,"slots":total+managed,"managed":managed,"active":active,"assigned":assigned,"material_slots":material_slots}

func _house_workers(g,seat:int,ids:Array,work:Dictionary)->Array:
	var candidates:Array=[]
	for id:int in ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0. or a.cargo!=0 or not g._visible(seat,a.pos) or not g.home_survey[seat].has(a.pos):continue
		if a.mode=="idle":candidates.append({"id":id,"rank":0});continue
		if a.mode!="gather" or a.phase!="seek" or a.work>0. or a.job<0 or a.job>=g.stock.size():continue
		var n:Dictionary=g.stock[a.job]
		if not g._visible(seat,n.pos) or n.owner!=seat or n.source>=0 or n.id not in g.players[seat].stocks or n.has("farm_site") or n.has("woodlot_site"):continue
		# Never pull the sole collector from a useful home resource.
		if int(work.assigned.get(n.id,0))>=2:candidates.append({"id":id,"rank":1})
	candidates.sort_custom(func(a,b):return a.id<b.id if a.rank==b.rank else a.rank<b.rank)
	return candidates.map(func(a):return a.id)

func _assign_idle(g,seat:int,p:Dictionary,work:Dictionary,reserve:Array,ids:Array,accepted:Callable)->bool:
	var probes:=0
	for id:int in ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0. or a.mode!="idle" or a.cargo!=0 or not g._visible(seat,a.pos) or not g.home_survey[seat].has(a.pos):continue
		var choices:Array=[]
		for n:Dictionary in work.nodes:
			var shortage:int=maxi(0,int(reserve[n.material])-int(p.bank[n.material]))
			# Distinct current visible work, bounded to two workers per pile.
			var rank:float=g.map.distance(a.pos-n.at)+float(n.assigned)*7.-float(mini(80,shortage))*.12
			choices.append({"id":n.id,"rank":rank})
		choices.sort_custom(func(x,y):return x.id<y.id if is_equal_approx(x.rank,y.rank) else x.rank<y.rank)
		for n:Dictionary in choices:
			if probes>=MAX_GATHER_PROBES:return false
			probes+=1
			if not g.gather(seat,id,n.id):continue
			accepted.call(seat,"competitive_home_employment",n.id,id)
			_record(g,seat,"employment",{"worker":id,"node":n.id,"bank":g.bank(seat),"native_mode":a.mode,"native_job":a.job})
			return true
	return false

func _unfinished_house(g,seat:int)->int:
	for i:int in g.sites.size():
		var h:Dictionary=g.sites[i]
		if h.owner==seat and h.kind=="housing" and h.hp>0. and not h.done:return i
	return -1

func _house(g,seat:int,p:Dictionary,workers:Array,reserve:Array,work:Dictionary,target:int,accepted:Callable)->bool:
	var old:int=_unfinished_house(g,seat)
	if old>=0:
		var h:Dictionary=g.sites[old]
		if not g._visible(seat,h.pos) or not g.site_footprint("housing",h.pos).all(func(c):return g._visible(seat,c) and g.home_survey[seat].has(c)):return false
		var builder:Dictionary=g.people.get(h.builder,{})
		if not builder.is_empty() and builder.hp>0. and builder.mode=="build" and builder.job==old:return false
		for id:int in workers.slice(0,MAX_PLOT_PROBES):
			if not g.resume_construction(seat,id,old):continue
			accepted.call(seat,"competitive_house_resume",old,id)
			_record(g,seat,"house_resume",{"site":old,"worker":id,"bank":g.bank(seat)})
			return true
		return false
	var cost:Array=g._building_spec("housing").cost
	var bank:Array=g.bank(seat)
	if workers.is_empty() or not _afford(bank,cost,reserve):return false
	var probes:=0
	var start:int=int(plot_cursor.get(seat,0))
	for i:int in HOUSE_OFFSETS.size():
		var index:int=posmod(start+i,HOUSE_OFFSETS.size())
		var q:Vector2i=p.entry+g.map.seat_local(HOUSE_OFFSETS[index],seat)
		var cells:Array=g.site_footprint("housing",q)
		if cells.size()!=9 or not cells.all(func(c):return g._visible(seat,c) and g.home_survey[seat].has(c)):continue
		probes+=1
		plot_cursor[seat]=posmod(index+1,HOUSE_OFFSETS.size())
		var id:int=workers[posmod(probes-1,workers.size())]
		if g.build_open(seat,id,"housing",q):
			var site:int=g.sites.size()-1
			accepted.call(seat,"competitive_paid_house",site,id)
			_record(g,seat,"paid_house",{"site":site,"worker":id,"cell":q,"footprint":cells.size(),"before":bank,"after":g.bank(seat),"cost":cost.duplicate(),"reserve":reserve.duplicate(),"demand":work.slots,"target":target})
			return true
		if probes>=MAX_PLOT_PROBES:break
	return false

func tick(g,seat:int,p:Dictionary,field:int,reserve:Array,ids:Array,accepted:Callable)->void:
	if g.ticks<int(due.get(seat,0)):return
	due[seat]=g.ticks+DECISION_COOLDOWN
	var work:Dictionary=_stock(g,seat,p)
	var pop:int=g.worker_population(seat)
	# Paid work survives changed demand. Resume a real interrupted owned
	# foundation before considering a new commitment; no second fee.
	var pending_house:int=_unfinished_house(g,seat)
	if pending_house>=0:
		var prior:Dictionary=g.sites[pending_house]
		var builder:Dictionary=g.people.get(prior.builder,{})
		if builder.is_empty() or builder.hp<=0. or builder.mode!="build" or builder.job!=pending_house:
			due[seat]=g.ticks+PLOT_COOLDOWN
			_house(g,seat,p,_house_workers(g,seat,ids,work),reserve,work,pop,accepted)
			return
	# Build an economy, not an arbitrary citizen counter: spare actual
	# visible long-lived home work and two useful material allocations.
	if work.material_slots[0]<2 or work.material_slots[1]<2:return
	# Employ an existing idle resident before paying for population.
	if _assign_idle(g,seat,p,work,reserve,ids,accepted):return
	if work.active<pop-2 or work.nodes.is_empty():return
	var ceiling:int=15 if p.age==3 and field>=6 else 12
	var target:int=mini(ceiling,int(work.slots))
	if pop>=target or p.worker_ready>0:return
	var cap:int=g.worker_cap(seat)
	# Existing native cap (12 initially); only real completed housing
	# raises it. At most one unfinished housing investment at a time.
	if pop>=cap:
		if pending_house>=0:return
		due[seat]=g.ticks+PLOT_COOLDOWN
		_house(g,seat,p,_house_workers(g,seat,ids,work),reserve,work,target,accepted)
		return
	var cost:Array=g.WORKER_COST
	var bank:Array=g.bank(seat)
	if not _afford(bank,cost,reserve):return
	if not g.hire_worker(seat):return
	accepted.call(seat,"competitive_paid_worker",pop,-1)
	_record(g,seat,"paid_worker",{"population":pop,"capacity":cap,"target":target,"demand":work.slots,"field":field,"before":bank,"after":g.bank(seat),"cost":cost.duplicate(),"reserve":reserve.duplicate(),"ready":p.worker_ready})
