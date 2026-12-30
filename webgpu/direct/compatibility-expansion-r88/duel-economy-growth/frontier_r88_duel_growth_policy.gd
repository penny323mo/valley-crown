extends RefCounted
## Exact duel paid economy: actual finite home work and completed managed work. No model mutation.
## no fog bypass, and no actor creation other than ordinary hire_worker.
const DECISION_COOLDOWN:=52
const PLOT_COOLDOWN:=130
const MAX_PLOT_PROBES:=4
const MAX_GATHER_PROBES:=3
const HOME_NODE_WORKERS:=2
const MIN_STOCK_PER_SLOT:=32
const HOUSE_OFFSETS:Array[Vector2i]=[
	Vector2i(-5,-6),Vector2i(-5,6),Vector2i(-8,6),Vector2i(-8,-6),Vector2i(-11,6),Vector2i(-11,-6),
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

func _home_stock(g,seat:int,p:Dictionary,id:int)->Dictionary:
	if id<0 or id>=g.stock.size():return {}
	var n:Dictionary=g.stock[id]
	if not g._visible(seat,n.pos) or not g.home_survey[seat].has(n.pos) or n.owner!=seat or n.kind<0 or n.kind>2 or n.left<=0:return {}
	return n

func _stock(g,seat:int,p:Dictionary)->Dictionary:
	var assigned:Dictionary={}
	var active:=0
	var rows:Array=[]
	var material_slots:Array=[0,0,0]
	# Actual current-owned living gatherers only. No unknown or foreign
	# stock value, no hypothetical job, no off-home expedition demand.
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0. or a.mode!="gather" or not g._visible(seat,a.pos):continue
		var n:Dictionary=_home_stock(g,seat,p,a.job)
		if n.is_empty():continue
		if n.source>=0 and not n.has("farm_site") and not n.has("woodlot_site"):continue
		assigned[n.id]=int(assigned.get(n.id,0))+1;active+=1
	var known:Dictionary={}
	# Finite authored own home stock. A planned slot requires 32 actual
	# remaining units and at most two workers per pile, no infinite credit.
	for id:int in p.stocks:
		var n:Dictionary=_home_stock(g,seat,p,id)
		if n.is_empty() or n.source>=0 or n.has("farm_site") or n.has("woodlot_site"):continue
		var slots:int=mini(HOME_NODE_WORKERS,int(n.left/MIN_STOCK_PER_SLOT))
		if slots<=0:continue
		known[id]=true;rows.append({"id":id,"at":n.pos,"material":n.kind,"slots":slots,"assigned":int(assigned.get(id,0)),"managed":false})
	# This is the 1v1 extension beyond R76: use only an actually paid,
	# completed, current fully visible OWN managed farm/woodlot with its
	# actual native crop/timber stock and native contact capacity. Farm
	# sentinel is not cash; a worker still needs real native load+delivery.
	for i:int in g.sites.size():
		var site:Dictionary=g.sites[i]
		if not g._visible(seat,site.pos) or site.owner!=seat or site.hp<=0. or not site.done or site.kind not in ["farm","woodlot"]:continue
		if not g.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)).all(func(c):return g._visible(seat,c) and g.home_survey[seat].has(c)):continue
		var id:int=site.get("crop",-1) if site.kind=="farm" else site.get("timber",-1)
		if known.has(id):continue
		var n:Dictionary=_home_stock(g,seat,p,id)
		if n.is_empty():continue
		var slots:int=0
		if site.kind=="farm" and n.kind==0 and n.get("farm_site",-1)==i:slots=g.farm_capacity()
		elif site.kind=="woodlot" and n.kind==1 and n.get("woodlot_site",-1)==i and g.realm_forestry_enabled() and n.left>=MIN_STOCK_PER_SLOT:slots=1
		if slots<=0:continue
		known[id]=true;rows.append({"id":id,"at":n.pos,"material":n.kind,"slots":slots,"assigned":int(assigned.get(id,0)),"managed":true})
	var nodes:Array=[];var total:int=0;var excess:int=0
	for row:Dictionary in rows:
		total+=row.slots;material_slots[row.material]+=row.slots
		excess+=maxi(0,int(row.assigned)-int(row.slots))
		if row.assigned<row.slots:nodes.append(row)
	return {"nodes":nodes,"slots":total,"active":active,"assigned":assigned,"material_slots":material_slots,"overassigned":excess}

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
			var rank:float=g.map.distance(a.pos-n.at)+float(n.assigned)*7.-float(mini(80,shortage))*.12-(1.5 if n.managed else 0.)
			choices.append({"id":n.id,"rank":rank})
		choices.sort_custom(func(x,y):return x.id<y.id if is_equal_approx(x.rank,y.rank) else x.rank<y.rank)
		for n:Dictionary in choices:
			if probes>=MAX_GATHER_PROBES:return false
			probes+=1
			if not g.gather(seat,id,n.id):continue
			accepted.call(seat,"duel_home_employment",n.id,id)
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
			accepted.call(seat,"duel_paid_house_resume",old,id)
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
		if cells.size()!=9 or not cells.all(func(c):return g._visible(seat,c) and g.home_survey[seat].has(c) and g._free(c) and not g.map.artery_cells.has(c)):continue
		probes+=1
		plot_cursor[seat]=posmod(index+1,HOUSE_OFFSETS.size())
		var id:int=workers[posmod(probes-1,workers.size())]
		if g.build_open(seat,id,"housing",q):
			var site:int=g.sites.size()-1
			accepted.call(seat,"duel_paid_house",site,id)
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
	# Existing spare real resident comes first, even if remaining home
	# demand no longer justifies growing the total population.
	if _assign_idle(g,seat,p,work,reserve,ids,accepted):return
	if work.material_slots[0]<2 or work.material_slots[1]<2:return
	if work.active<pop-2 or work.nodes.is_empty() or work.overassigned>1:return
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
	accepted.call(seat,"duel_paid_worker",pop,-1)
	_record(g,seat,"paid_worker",{"population":pop,"capacity":cap,"target":target,"demand":work.slots,"field":field,"before":bank,"after":g.bank(seat),"cost":cost.duplicate(),"reserve":reserve.duplicate(),"ready":p.worker_ready})
