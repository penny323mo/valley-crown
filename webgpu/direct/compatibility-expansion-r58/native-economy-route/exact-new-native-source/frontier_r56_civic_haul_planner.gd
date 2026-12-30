extends RefCounted
## New deterministic, fresh-only AI labor policy. Observes own visible natural
## home stock, actual carried cargo, and true native map distance, not hidden
## entities. Never changes the match or grants resources directly. The only
## command is the existing authoritative gather() API.
const POLICY:="vc-r56-civic-demand-haul/1"
const BUNDLE:=8 # exact grand native ordinary load; wrapper gates grand economy
const MIN_PRESSURE:=32
const MAX_TRIES:=3
const RETRY_TICKS:=26
const RECEIPT_LIMIT:=128
var last_attempt:Dictionary={}
var next_probe:Dictionary={}
var receipts:Array=[] # observation only; not a policy input

func _note(row:Dictionary):
	if receipts.size()>=RECEIPT_LIMIT:receipts.pop_front()
	receipts.append(row.duplicate(true))

# Pure numeric planning: cargo is observed but not credited to bank. At most
# half the visible incoming cargo is discounted from the urgency heuristic.
static func quotas(bank:Array,goal:Array,supply:Array,cargo:Array,counts:Array)->Dictionary:
	var pressure:Array=[0,0,0]
	var target:Array=[0,0,0]
	var priority:Array=[0,0,0]
	for k:int in range(3):
		var gap:int=maxi(0,int(goal[k])-int(bank[k]))
		pressure[k]=maxi(0,gap-mini(gap,floori(float(cargo[k])/2.0)))
		if int(supply[k])<=0:continue
		var cap:int=ceili(float(supply[k])/float(BUNDLE))
		target[k]=mini(cap,clampi(1+ceili(float(pressure[k])/40.0),1,4))
		var unmet:int=maxi(0,int(target[k])-int(counts[k]))
		if pressure[k]>=MIN_PRESSURE and unmet>0:
			priority[k]=100*unmet+mini(240,int(pressure[k]))
	return {"pressure":pressure,"target":target,"priority":priority}

static func _visible_home_stocks(g,seat:int,p:Dictionary)->Dictionary:
	var all:Dictionary={}
	# Only immutable owned home-stock IDs, never scan rival or satellite stock.
	for sid:int in p.stocks:
		if sid<0 or sid>=g.stock.size():continue
		var n:Dictionary=g.stock[sid]
		if not g._visible(seat,n.pos):continue
		if n.id!=sid or n.owner!=seat or n.source>=0 or n.has("farm_site") or n.has("woodlot_site") or int(n.kind) not in [0,1,2]:continue
		all[sid]=n
	return all

static func _snapshot(g,seat:int,p:Dictionary,stocks:Dictionary)->Dictionary:
	var supply:Array=[0,0,0]
	var counts:Array=[0,0,0]
	var cargo:Array=[0,0,0]
	var busy:Dictionary={}
	for sid:int in stocks:
		var n:Dictionary=stocks[sid]
		supply[n.kind]+=maxi(0,int(n.left))
		busy[sid]=0
	for id:int in p.worker_ids:
		if not g.people.has(id):continue
		var a:Dictionary=g.people[id]
		if not g._visible(seat,a.pos):continue
		if a.seat!=seat or a.hp<=0.0 or a.kind!="worker" or a.mode!="gather" or not stocks.has(a.job):continue
		var n:Dictionary=stocks[a.job]
		if n.left>0:
			counts[n.kind]+=1
			# Only an actual future load reserves finite wood/food/ore. A
			# worker currently delivering positive cargo has already loaded.
			if a.cargo==0:busy[a.job]+=1
		if a.phase=="deliver" and a.cargo>0 and a.material==n.kind:
			cargo[n.kind]+=int(a.cargo)
	return {"supply":supply,"counts":counts,"cargo":cargo,"busy":busy}

static func _state(a:Dictionary)->Array:
	return [a.mode,a.job,a.goal,a.cargo,a.work,a.phase,a.pos]

static func _rank_less(x:Dictionary,y:Dictionary)->bool:
	if x.priority!=y.priority:return x.priority>y.priority
	if x.rank!=y.rank:return x.rank<y.rank
	if x.worker_slot!=y.worker_slot:return x.worker_slot<y.worker_slot
	return x.stock_slot<y.stock_slot

func balance(g,seat:int,p:Dictionary,goal:Array,eligible_ids:Array)->Dictionary:
	# Exact controllers gate model identity and urgency before calling here.
	# Invalid inputs fall back to prior native controller, never forced orders.
	if g==null or not g.grand_economy() or not g._can_order(seat) or p.seat!=seat or goal.size()!=3 or p.bank.size()!=3:return {"handled":false}
	if not goal.all(func(x):return typeof(x)==TYPE_INT and int(x)>=0):return {"handled":false}
	if not p.bank.all(func(x):return typeof(x)==TYPE_INT and int(x)>=0):return {"handled":false}
	if int(last_attempt.get(seat,-1))==g.ticks:return {"handled":true,"accepted":false,"reason":"same_decision_wait"}
	var stocks:Dictionary=_visible_home_stocks(g,seat,p)
	var snap:Dictionary=_snapshot(g,seat,p,stocks)
	var q:Dictionary=quotas(p.bank,goal,snap.supply,snap.cargo,snap.counts)
	if q.priority==[0,0,0]:return {"handled":false}
	if int(next_probe.get(seat,0))>g.ticks:return {"handled":true,"accepted":false,"reason":"bounded_wait"}
	var pairs:Array=[]
	# Preserve inherited candidate selection (includes the active expedition
	# exclusion). Never interrupt loaded, working, managed, construction,
	# repair, move, satellite or non-home workers.
	for id:int in eligible_ids:
		if not p.worker_ids.has(id) or not g.people.has(id):continue
		var a:Dictionary=g.people[id]
		if not g._visible(seat,a.pos):continue
		if a.seat!=seat or a.kind!="worker" or a.hp<=0.0 or a.cargo!=0 or not g.home_survey[seat].has(a.pos) or a.has("satellite_origin") or a.has("forward_drop"):continue
		var old_kind:=-1
		var old_left:=0
		var productive:=false
		if a.mode!="idle":
			if a.mode!="gather" or a.phase!="seek" or a.work!=0.0 or not stocks.has(a.job):continue
			var old:Dictionary=stocks[a.job]
			old_kind=int(old.kind);old_left=int(old.left)
			productive=old_left>0
			# Keep every material's necessary active collector allocation.
			if productive and int(snap.counts[old_kind])<=maxi(1,int(q.target[old_kind])):continue
		for sid:int in p.stocks:
			if not stocks.has(sid):continue
			var n:Dictionary=stocks[sid]
			var kind:int=n.kind
			if int(q.priority[kind])<=0 or n.left<=0 or (a.mode=="gather" and a.job==sid):continue
			# Never poach a useful worker just to move between same-material
			# nodes. Depleted seek jobs may legitimately resume that material.
			if productive and kind==old_kind:continue
			var incoming:int=snap.busy[sid]
			var trips:int=ceili(float(n.left)/float(BUNDLE))
			if incoming>=trips:continue
			# True native square/hex metric and actual home entry; no claimed
			# exact path length or invisible route. Prefer a short full hauling
			# cycle over a short initial approach and penalize contention.
			var outward:int=g.map.distance(a.pos-n.pos)
			var homeward:int=g.map.distance(n.pos-p.entry)
			var near_empty:int=8 if int(n.left)<=BUNDLE*(incoming+1) else 0
			var rank:int=outward+2*homeward+7*incoming+near_empty+(12 if a.mode!="idle" else 0)
			pairs.append({"worker":id,"node":sid,"kind":kind,"priority":q.priority[kind],"rank":rank,"outward":outward,"homeward":homeward,"incoming":incoming,"left":n.left,"worker_slot":p.worker_ids.find(id),"stock_slot":p.stocks.find(sid)})
	if pairs.is_empty():return {"handled":false}
	pairs.sort_custom(_rank_less)
	last_attempt[seat]=g.ticks
	var bank_before:Array=g.bank(seat)
	var attempts:Array=[]
	for pair:Dictionary in pairs.slice(0,MAX_TRIES):
		var a:Dictionary=g.people[pair.worker]
		var before:Array=_state(a)
		var accepted:bool=g.gather(seat,pair.worker,pair.node)
		var after:Array=_state(a)
		attempts.append({"worker":pair.worker,"node":pair.node,"accepted":accepted})
		if accepted:
			var exact:bool=a.mode=="gather" and a.job==pair.node and a.cargo==0 and g.bank(seat)==bank_before
			var row={"policy":POLICY,"tick":g.ticks,"seat":seat,"accepted":exact,"worker":pair.worker,"node":pair.node,"kind":pair.kind,"bank_before":bank_before,"bank_after":g.bank(seat),"actual_goal":goal.duplicate(),"quota":q.duplicate(true),"supply":snap.supply.duplicate(),"observed_cargo":snap.cargo.duplicate(),"counts":snap.counts.duplicate(),"chosen_rank":pair.duplicate(),"before":before,"after":after,"attempts":attempts.duplicate(true)}
			_note(row)
			return {"handled":true,"accepted":exact,"node":pair.node}
		# A refused authoritative command must not be treated as a valid
		# assignment. If any unexpected state changed, stop; don't overwrite it.
		if before!=after or g.bank(seat)!=bank_before:
			next_probe[seat]=g.ticks+RETRY_TICKS
			_note({"policy":POLICY,"tick":g.ticks,"seat":seat,"accepted":false,"reason":"refused_order_changed_state_hold","attempts":attempts,"bank_before":bank_before,"bank_after":g.bank(seat)})
			return {"handled":true,"accepted":false}
	next_probe[seat]=g.ticks+RETRY_TICKS
	_note({"policy":POLICY,"tick":g.ticks,"seat":seat,"accepted":false,"reason":"bounded_native_routes_refused","attempts":attempts,"bank_before":bank_before,"bank_after":g.bank(seat),"quota":q.duplicate(true)})
	return {"handled":true,"accepted":false}
