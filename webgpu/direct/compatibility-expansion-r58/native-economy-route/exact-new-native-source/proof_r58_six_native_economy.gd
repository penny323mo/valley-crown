extends SceneTree
## Real native-only proof. Run once on a fresh exact 6P closure, not old save.
const Entry=preload("res://frontier_r56_parallel_civic_haul_fresh_entry.gd")
const MatchState=preload("res://frontier_team_match.gd")
var receipt:Dictionary={"schema":"vc-r58-six-native-economy/1","pass":false,"scope":"real native fresh economy for exact 6P; bounded controlled calls, not a complete autonomous match or web/iPhone proof"}
func _initialize():call_deferred("run")
func finish(why:String):
	receipt["hold"]=why;receipt["pass"]=why.is_empty()
	print("R58_SIX_ECONOMY_ACTUAL "+JSON.stringify(receipt))
	quit(0 if receipt.pass else 1)
func paid(g,seat:int,before:Array,cost:Array)->bool:
	return g.bank(seat)==[before[0]-cost[0],before[1]-cost[1],before[2]-cost[2]]
# Deterministic plot selection: visible and legal current footprint only.
# Use native read-only route preview for its footprint where applicable only;
# here work path/payment remains authoritative via one actual build_open call.
func plots(g,seat:int,kind:String,minimum:int,maximum:int)->Array:
	var p:Dictionary=g.players[seat]
	var occupied:Dictionary={}
	for a:Dictionary in g.people.values():
		if a.hp>0.0:occupied[a.pos]=true
	var options:Array[Vector2i]=[]
	for c:Vector2i in g.home_survey[seat]:
		var radial:int=g.map.distance(c-p.entry)
		if radial<minimum or radial>maximum or c in g.map.seats[seat].yards:continue
		var mask:Array=g.site_footprint(kind,c)
		if mask.any(func(q):return not g.home_survey[seat].has(q) or not g._visible(seat,q) or not g._free(q) or occupied.has(q) or g.live_flag_stock_at(q) or g.map.artery_cells.has(q)):continue
		if g.outposts.any(func(f):return g.map.distance(c-f.pos)<=g.map.yard_radius+2):continue
		if g.players.any(func(other):return g.map.distance(c-other.entry)<=g.map.yard_radius+1 and (other.seat!=seat or not g._clears_home_drive(other,mask))):continue
		if not g.site_contact(kind,c).any(func(q):return g._visible(seat,q) and g._free(q)):continue
		options.append(c)
	options.sort_custom(func(a,b):
		var aa:int=g.map.distance(a-p.entry)
		var bb:int=g.map.distance(b-p.entry)
		return aa<bb if aa!=bb else (a.x<b.x if a.x!=b.x else a.y<b.y)
	)
	return options
func run():
	var r:Dictionary=Entry.start(Entry.PRESET,6,1)
	if not r.get("ok",false):finish("fresh entry "+str(r));return
	var g=r.model;var bot=r.bot
	if not Entry.controller(g,bot) or Entry.Scope.controller(g,bot) or Entry.resume(Entry.PRESET,6,"{}").ok:
		finish("controller/save scope fence");return
	var baseline:Array=[]
	for p:Dictionary in g.players:
		var sums:Array=[0,0,0]
		for sid:int in p.stocks:sums[g.stock[sid].kind]+=g.stock[sid].left
		if sums!=[660,840,240] or g.bank(p.seat)!=MatchState.GRAND_BANK or p.worker_ids.size()!=7 or p.troop_ids.size()!=2:
			finish("opening economy equality mismatch");return
		baseline.append({"seat":p.seat,"home_stocks":sums,"bank":g.bank(p.seat),"workers":p.worker_ids.size(),"troops":p.troop_ids.size()})
	receipt["opening_seats"]=baseline
	# AI seat 1; do not give free stock to create artificial pressure. Exact
	# standard paid worker and hall reservation produce a real 35 wood gap.
	var seat:=1
	var p:Dictionary=g.players[seat]
	var bank:Array=g.bank(seat)
	if not g.hire_worker(seat) or not paid(g,seat,bank,MatchState.WORKER_COST):
		finish("paid worker reservation");return
	receipt["worker_order"]={"before":bank,"after":g.bank(seat),"ready_tick":p.worker_ready}
	# A wood collector builds the barracks, so the shortfall AND labor loss
	# are both native gameplay consequences. Reserve the wood worker only once.
	var builder:=-1
	var old_jobs:Dictionary={}
	var food_worker:=-1
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if a.mode!="gather" or a.phase!="seek" or a.cargo!=0 or a.work!=0.0 or not g._visible(seat,a.pos):continue
		var st:Dictionary=g.stock[a.job]
		if not g._visible(seat,st.pos) or st.owner!=seat or st.id not in p.stocks:continue
		old_jobs[id]={"node":st.id,"kind":st.kind,"left":st.left}
		if st.kind==1 and builder<0:builder=id
		if st.kind==0 and food_worker<0:food_worker=id
	if builder<0 or food_worker<0:finish("opening native labor prerequisite");return
	var candidates:Array=plots(g,seat,"barracks",12,24)
	if candidates.is_empty():finish("no current visible barracks plot");return
	bank=g.bank(seat)
	var target:Vector2i=candidates[0]
	if not g.build_open(seat,builder,"barracks",target) or not paid(g,seat,bank,MatchState.BUILD.barracks.cost):
		finish("single paid barracks plot rejected");return
	var site:int=g.sites.size()-1
	receipt["barracks_order"]={"before":bank,"after":g.bank(seat),"site":site,"builder":builder,"xy":[target.x,target.y]}
	# Real move command to stop a food collector; no mutation of mode, cargo,
	# bank, stock or visibility. The new planner must choose a different stock.
	var at:Vector2i=g.people[food_worker].pos
	if not g.order_move(seat,food_worker,at):finish("real stop order refused");return
	g.advance_ticks(1)
	if g.people[food_worker].mode!="idle":finish("real stop not idle");return
	bank=g.bank(seat)
	if MatchState.AGE2_COST[1]-bank[1]<32:finish("real reserve deficit missing");return
	bot._balance(seat,p,MatchState.AGE2_COST)
	if bot.civic_haul.receipts.is_empty():finish("new policy not activated");return
	var row:Dictionary=bot.civic_haul.receipts[-1]
	if not row.get("accepted",false) or row.kind!=1 or not old_jobs.has(row.worker) or old_jobs[row.worker].kind!=0 or old_jobs[row.worker].node==row.node or g.bank(seat)!=bank:
		receipt["planner"]=row;finish("distinct food-to-wood alternate assignment absent");return
	var worker:int=row.worker
	var a:Dictionary=g.people[worker]
	if a.mode!="gather" or a.job!=row.node or a.cargo!=0 or not g._visible(seat,g.stock[a.job].pos):
		finish("alternate native route readback");return
	var previous:Vector2i=a.pos
	for q:Vector2i in a.path:
		if g.map.distance(q-previous)!=1 or not g._free(q):finish("alternate native path invalid");return
		previous=q
	if previous!=a.goal:finish("alternate endpoint mismatch");return
	receipt["alternate_haul"]={"old_node":old_jobs[worker].node,"old_kind":0,"new_node":row.node,"new_kind":row.kind,"worker":worker,"native_steps":a.path.size(),"policy":row}
	var n:int=bot.civic_haul.receipts.size()
	bot._balance(seat,p,MatchState.AGE2_COST)
	if n!=bot.civic_haul.receipts.size():finish("duplicate same-tick balance");return
	var deposits:Array=[]
	g.resource_deposited.connect(func(owner:int,id:int,kind:int,amount:int,_crop:int):
		if owner==seat and id==worker and kind==1 and amount>0:deposits.append({"tick":g.ticks,"worker":id,"amount":amount,"bank":g.bank(seat)})
	)
	for i:int in range(540):
		g.advance_ticks(1)
		var funds:Array=g.bank(seat)
		if not deposits.is_empty() and g.age2_available(seat) and funds[0]>=80 and funds[1]>=60 and funds[2]>=30 and g.worker_population(seat)==8:break
	receipt["actual_deposits"]=deposits
	receipt["progression_tick"]=g.ticks
	if deposits.is_empty() or not g.sites[site].done or not g.age2_available(seat) or g.worker_population(seat)!=8:
		finish("haul, hall or hire not completed within 540 ticks");return
	bank=g.bank(seat)
	if not g.begin_age2(seat) or not paid(g,seat,bank,MatchState.AGE2_COST):
		finish("actual Age II payment not accepted");return
	receipt["age2_payment"]={"before":bank,"after":g.bank(seat),"ready_tick":p.age_ready}
	g.advance_ticks(MatchState.AGE2_TICKS)
	if p.age!=2:finish("actual Age II completion absent");return
	receipt["age"]=p.age
	# Separate distant housing expansion benefits the actual workforce and
	# military caps; never add funds to buy it. One native purchase only.
	for i:int in range(320):
		if g.bank(seat)[1]>=45:break
		g.advance_ticks(1)
	var cap_before:Array=[g.worker_cap(seat),g.troop_cap(seat)]
	var housing_plots:Array=plots(g,seat,"housing",20,32)
	if housing_plots.is_empty():finish("no distant visible housing plot");return
	# The completed hall's builder should now be idle, not hauling the
	# selected resource. Keep the actual assigned wood collector working.
	if g.people[builder].mode!="idle" or g.people[builder].cargo!=0:
		finish("original builder not free for expansion");return
	bank=g.bank(seat)
	var home:Vector2i=housing_plots[0]
	if not g.build_open(seat,builder,"housing",home) or not paid(g,seat,bank,MatchState.GRAND_HOUSE.cost):
		finish("single paid distant housing order rejected");return
	var h:int=g.sites.size()-1
	var mask:Array=g.site_footprint("housing",home)
	if not mask.all(func(c):return g.blockers.has(c)):finish("housing did not reserve actual footprint");return
	receipt["housing_order"]={"before":bank,"after":g.bank(seat),"site":h,"xy":[home.x,home.y],"radial_steps":g.map.distance(home-p.entry),"reserved_cells":mask.size(),"cap_before":cap_before}
	for i:int in range(360):
		if g.sites[h].done:break
		g.advance_ticks(1)
	var after:Array=[g.worker_cap(seat),g.troop_cap(seat)]
	if not g.sites[h].done or after!=[cap_before[0]+3,cap_before[1]+6]:
		finish("paid expansion not complete or cap delta wrong");return
	receipt["housing_complete"]={"tick":g.ticks,"actual_cap_after":after,"worker_population":g.worker_population(seat)}
	finish("")
