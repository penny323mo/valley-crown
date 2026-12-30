extends SceneTree
## One future naturally advancing exact V45 match with exact R47 AI, no
## invented enemies, starting gifts, teleports, force-spawn or test commands.
const Entry=preload("res://frontier_r47_parallel_strategy_private.gd")
const Scope=preload("res://frontier_r47_parallel_strategy_scope.gd")
const OldScope=preload("res://frontier_v37_food_access_scope.gd")
const OldCodec=preload("res://frontier_v36_civic_crossroads_food_access_match_checkpoint.gd")
const TICK_LIMIT:=360
const WALL_LIMIT_MS:=110000
var g
var bot
var checks:=0
var failures:Array=[]
var receipt:Dictionary={"scope":"R47 one isolated fresh V45 native model + exact strategic controller, naturally advancing paid economy/scout decisions, no browser/export or save","pass":false,"requested_ticks":TICK_LIMIT}
var first_scouts:Dictionary={}
var first_payments:Dictionary={}
var scout_counts:Dictionary={}
var campaign_counts:Dictionary={}
var spend_total:Array=[]
var tick_inflows:Array=[]
var tick_repairs:Array=[]
var deposit_total:Array=[]
var market_total:Array=[]
var repair_total:Array=[]
var paid_credits:Dictionary={}
var spawned:Array=[]
var payment_counts:Dictionary={}
var payment_samples:Array=[]
var optional_phases:Dictionary={"centre_guarded_supply_departure":0,"visible_lane_counter_recruit":0,"campaign_attack_keep":0,"campaign_scout_sector":0}
var decision_ticks:Array=[]
var visibility_checks:=0
var tick_checks:=0
var start_ms:=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	checks+=1
	if not ok:
		failures.append(label);printerr("FAIL ",label)
	return ok
func zero_rows()->Array:
	var a:Array=[]
	for i:int in 6:a.append([0,0,0])
	return a
func pair(p:Vector2i)->Array:return [p.x,p.y]
func banks()->Array:
	var r:Array=[]
	for i:int in 6:r.append(g.bank(i))
	return r
func on_deposit(owner:int,_worker:int,kind:int,amount:int,_origin:int):
	tick_inflows[owner][kind]+=amount;deposit_total[owner][kind]+=amount
func on_market(owner:int,_site:int,_from:int,to:int,amount:int):
	tick_inflows[owner][to]+=amount;market_total[owner][to]+=amount
func on_repair(owner:int,_worker:int,_kind:String,_target:int,_amount:float,wood_cost:float):
	tick_repairs[owner][1]+=int(wood_cost);repair_total[owner][1]+=int(wood_cost)
func add_payment(expected:Array,seat:int,kind:String,cost:Array,detail:Dictionary):
	for k:int in 3:expected[seat][k]+=cost[k]
	payment_counts[kind]=int(payment_counts.get(kind,0))+1
	var row:Dictionary={"tick":g.ticks,"seat":seat,"kind":kind,"cost":cost.duplicate()}
	row.merge(detail)
	if payment_samples.size()<64:payment_samples.append(row)
	if not first_payments.has(seat):first_payments[seat]=row
func credit(seat:int,kind:String):
	var k:=str(seat)+":"+kind
	paid_credits[k]=int(paid_credits.get(k,0))+1
func human_orders()->Dictionary:
	var rows:Dictionary={}
	for a:Dictionary in g.people.values():
		if a.seat==0:rows[a.id]=[a.mode,a.goal,a.job,a.path.duplicate(),a.cursor,a.attack.duplicate(true)]
	return rows
func boundary_snapshot()->Dictionary:
	var sites:Array=[]
	for s:Dictionary in g.sites:
		sites.append({"queue":s.queue.duplicate(true),"market":s.get("market_order",{}).duplicate(true),"replanting":s.get("replanting",false)})
	var players:Array=[]
	for p:Dictionary in g.players:
		players.append({"worker_ready":p.worker_ready,"age_ready":p.age_ready,"guild_ready":p.guild_ready,"charter_pending":p.charter_pending})
	var flags:Array=[]
	for f:Dictionary in g.outposts:flags.append(f.owner)
	var stock_amounts:Array=[]
	for st:Dictionary in g.stock:stock_amounts.append(st.left)
	return {"bank":banks(),"sites":sites,"players":players,"flags":flags,"people_count":g.people.size(),"next_id":g.next_id,"stock_amounts":stock_amounts,"human":human_orders(),"tick":g.ticks}
func audit_payments(before:Dictionary)->bool:
	# Between AI boundaries no simulation tick elapsed, hence no delivery,
	# repair work, unit birth, cargo creation or free stock adjustment. Every
	# accepted purchase is observable in a changed real queue/site/order.
	if not check(g.ticks==before.tick and g.people.size()==before.people_count and g.next_id==before.next_id and g.stock.size()==before.stock_amounts.size() and human_orders()==before.human and g.bank(0)==before.bank[0],"AI decision no tick, spawn, human order or human bank mutation at "+str(g.ticks)):return false
	for i:int in g.stock.size():
		if not check(g.stock[i].left==before.stock_amounts[i],"AI decision did not alter finite quantity "+str(i)+" at "+str(g.ticks)):return false
	var expected:=zero_rows()
	for id:int in g.sites.size():
		var s:Dictionary=g.sites[id]
		var old:Dictionary=before.sites[id] if id<before.sites.size() else {"queue":[],"market":{},"replanting":false}
		if id>=before.sites.size():
			var spec:Dictionary=g._building_spec(s.kind)
			if not check(s.owner!=0 and not spec.is_empty() and s.has("builder") and not s.done,"actual purchased new site "+str(id)):return false
			add_payment(expected,s.owner,"build_"+s.kind,spec.cost,{"site":id,"cell":pair(s.pos),"builder":s.builder})
		if not check(s.queue.size()>=old.queue.size(),"AI decision no queue deletion "+str(id)):return false
		for q:Dictionary in s.queue.slice(old.queue.size()):
			var cost:Array=g.unit_spec(q.kind).cost
			if not check(s.owner!=0 and s.done and cost.size()==3,"actual purchased train queue"):return false
			credit(s.owner,q.kind);add_payment(expected,s.owner,"train_"+q.kind,cost,{"site":id})
		if old.market.is_empty() and not s.get("market_order",{}).is_empty():
			var order:Dictionary=s.market_order;var fee:Array=[0,0,0];fee[order.from]=order.paid
			add_payment(expected,s.owner,"market",fee,{"site":id})
		if not old.replanting and s.get("replanting",false):
			add_payment(expected,s.owner,"replant",g.WOODLOT_REPLANT_COST,{"site":id})
	for p:Dictionary in g.players:
		var old:Dictionary=before.players[p.seat]
		if old.worker_ready==0 and p.worker_ready>0:
			credit(p.seat,"worker");add_payment(expected,p.seat,"hire_worker",g.WORKER_COST,{})
		if old.age_ready==0 and p.age_ready>0:add_payment(expected,p.seat,"age2",g.AGE2_COST,{})
		if old.guild_ready==0 and p.guild_ready>0:add_payment(expected,p.seat,"guild",g.GUILD_COST,{})
		if old.charter_pending=="" and p.charter_pending!="":add_payment(expected,p.seat,"charter",g.CHARTER_COST,{"choice":p.charter_pending})
	for j:int in g.outposts.size():
		var flag:Dictionary=g.outposts[j]
		if before.flags[j]<0 and flag.owner>=0:
			if not check(flag.owner!=0 and g._visible(flag.owner,flag.pos),"actual visible paid flag claim"):return false
			add_payment(expected,flag.owner,"claim",g.CLAIM_PRICE,{"flag":j,"cell":pair(flag.pos)})
	for seat:int in 6:
		var actual:Array=[]
		for k:int in 3:
			actual.append(before.bank[seat][k]-g.players[seat].bank[k]);spend_total[seat][k]+=actual[k]
		if not check(actual==expected[seat] and actual.all(func(x):return x>=0),"AI exact native payment ledger seat "+str(seat)+" at "+str(g.ticks)+" actual="+str(actual)+" expected="+str(expected[seat])):return false
	return true
func audit_campaign()->bool:
	for row:Array in bot.observed_orders:
		if row[0]==g.ticks and not check(row[1]!=0,"no human AI order receipt"):return false
	for row:Array in bot.campaign_orders:
		if row[0]!=g.ticks:continue
		var seat:int=row[1];var action:String=row[2];var target:int=row[3];var actor:int=row[4]
		if not check(seat!=0 and seat>=1 and seat<6,"AI campaign seat identity"):return false
		campaign_counts[action]=int(campaign_counts.get(action,0))+1
		var point:=Vector2i.ZERO
		if action=="campaign_scout_flag":
			if not check(target>=0 and target<g.outposts.size() and g.people.has(actor),"actual public flag move reference"):return false
			point=g.outposts[target].pos
			var u:Dictionary=g.people[actor]
			if not check(u.seat==seat and u.hp>0. and g.map.can_walk(point),"actual public flag movement owner/target"):return false
			scout_counts[seat]=int(scout_counts.get(seat,0))+1
			# Actual accepted model move still present after the decision.
			if not first_scouts.has(seat) and u.mode=="move" and u.goal==point and not u.path.is_empty():
				var primary:int=bot._lane_flags(seat)[0]
				first_scouts[seat]={"tick":g.ticks,"actor":actor,"flag":target,"primary":primary,"goal":pair(u.goal),"from":pair(u.pos),"path_steps":u.path.size(),"target_visible":g._visible(seat,point)}
		elif action=="campaign_scout_sector":
			optional_phases[action]+=1
			if not check(target>=0 and target<6 and g.people.has(actor) and not g.allied(seat,target),"actual hostile public sector identity"):return false
			var u:Dictionary=g.people[actor]
			if u.mode=="move":
				var anchors:Array=[bot._public_sector(target,0),bot._public_sector(target,2),bot._public_sector(target,-2)]
				if not check(u.goal in anchors,"native sector move goes to actual public lane anchor"):return false
		elif action=="campaign_attack_keep":
			optional_phases[action]+=1
			if not check(target>=0 and target<6 and not g.allied(seat,target) and g._visible(seat,g.players[target].keep),"accepted assault requires actual current keep sight"):return false
			visibility_checks+=1
		elif action=="campaign_claim" or action=="campaign_attack_flag":
			if not check(target>=0 and target<g.outposts.size() and g._visible(seat,g.outposts[target].pos),"accepted flag action requires current flag sight"):return false
			visibility_checks+=1
		elif action=="campaign_attack_unit":
			if not check(g.people.has(target) and not g.allied(seat,g.people[target].seat) and g._visible(seat,g.people[target].pos),"accepted hostile unit attack current sight"):return false
			visibility_checks+=1
	for row:Dictionary in bot.parallel_strategy_receipts:
		if row.tick!=g.ticks:continue
		if optional_phases.has(row.kind):optional_phases[row.kind]+=1
		if row.kind=="centre_guarded_supply_departure":
			if not check(row.seat in [1,4] and row.flag==0 and g.outposts[0].owner==row.seat and g._visible(row.seat,g.outposts[0].pos) and g.people[row.worker].goal==g.outposts[0].pos and g.people[row.guard].hp>0.,"actual guarded visible centre departure"):return false
		if row.kind=="visible_lane_counter_recruit":
			if not check(row.requested in ["spear","bow"] and row.preferred in ["spear","bow"] and not row.queue.is_empty(),"ordinary paid counter queue observation"):return false
	return true
func audit_tick()->bool:
	var before:=banks();var ids:Array=g.people.keys()
	tick_inflows=zero_rows();tick_repairs=zero_rows()
	g.advance_ticks(1)
	for seat:int in 6:
		for kind:int in 3:
			if not check(g.players[seat].bank[kind]==before[seat][kind]+tick_inflows[seat][kind]-tick_repairs[seat][kind],"native tick exact deposited/market/repaired bank ledger seat "+str(seat)+" tick "+str(g.ticks)):return false
	for id:int in g.people:
		if id in ids:continue
		var a:Dictionary=g.people[id];var k:=str(a.seat)+":"+a.kind
		if not check(a.seat!=0 and int(paid_credits.get(k,0))>0,"actual new actor requires previously observed paid queue/hire "+str(id)):return false
		paid_credits[k]-=1
		spawned.append({"tick":g.ticks,"id":id,"seat":a.seat,"kind":a.kind,"at":pair(a.pos)})
	tick_checks+=1
	return true
func finish(reason:String):
	receipt["failure"]=reason;receipt["pass"]=reason.is_empty() and failures.is_empty();receipt["checks"]=checks;receipt["failures"]=failures
	receipt["elapsed_ms"]=Time.get_ticks_msec()-start_ms
	if g!=null:
		receipt["end_tick"]=g.ticks;receipt["banks"]=banks();receipt["winner"]=g.winner
	receipt["decision_ticks"]=decision_ticks;receipt["first_actual_scouts"]=first_scouts;receipt["first_payments"]=first_payments;receipt["actual_scout_counts"]=scout_counts;receipt["actual_campaign_counts"]=campaign_counts;receipt["actual_payment_counts"]=payment_counts;receipt["payment_samples"]=payment_samples
	receipt["spend_total"]=spend_total;receipt["deposits"]=deposit_total;receipt["market_delivery"]=market_total;receipt["repair_cost"]=repair_total;receipt["actual_paid_spawns"]=spawned;receipt["tick_ledger_checks"]=tick_checks;receipt["visible_target_action_checks"]=visibility_checks;receipt["optional_phases"]=optional_phases
	receipt["optional_scope"]="zero count = phase not reached; never claim late game/counter/centre delivery, combat, fairness or full match completion from this bounded proof"
	print("R47_PARALLEL_STRATEGY_NATIVE ",JSON.stringify(receipt));quit(0 if receipt.pass else 1)
func run():
	start_ms=Time.get_ticks_msec()
	if not check(not Entry.start(Scope.Previous.PRESET,6,6).ok and not Entry.start(Scope.PRESET,4,6).ok and not Entry.resume(Scope.PRESET,6,"{}").ok,"old preset, wrong count, no codec"):
		finish("separate scope gate");return
	var r:=Entry.start(Scope.PRESET,6,6)
	if not check(r.ok,"actual fresh V45+R47 binding"):
		finish(r.get("error","actual setup"));return
	g=r.model;bot=r.bot
	if not check(Scope.controller(g,bot) and not Scope.Previous.controller(g,bot) and not OldScope.model(g) and not OldCodec.new()._typed_scope(g) and not bot._selected(0),"exact new controller; old R46, V35 scope and codec reject"):
		finish("typed binding");return
	receipt["model"]=g.open_identity;receipt["geometry"]=g.map.mirror_layout_id;receipt["strategy"]=bot.STRATEGY_ID
	var anchors:Array=[]
	var expected:=[2,0,5,2,0,5]
	for seat:int in 6:
		var keep:Vector2i=bot._known_keep_cell(seat)
		var lane:Array=bot._lane_flags(seat)
		var a:Array=[bot._public_sector(seat,0),bot._public_sector(seat,2),bot._public_sector(seat,-2)]
		var route:Array=g.map.artery_paths[seat][0]
		if not check(keep==g.map.seats[seat].keep and keep!=Vector2i.ZERO and a==[route[0],route[2],route[4]] and lane.size()==3 and lane[0]==expected[seat],"native static public keep/three lane anchors seat "+str(seat)):
			finish("actual static geometry identity");return
		if seat!=0 and not check(bot._selected(seat) and bot._public_flag(seat,g.players[seat].entry,2)==expected[seat],"native opening public objective rank seat "+str(seat)):
			finish("opening public rank");return
		anchors.append({"seat":seat,"keep":pair(keep),"scout_anchors":a.map(func(c):return pair(c)),"lanes":lane})
	receipt["actual_static_public_anchors"]=anchors
	spend_total=zero_rows();deposit_total=zero_rows();market_total=zero_rows();repair_total=zero_rows()
	g.resource_deposited.connect(on_deposit);g.market_delivered.connect(on_market);g.building_repaired.connect(on_repair)
	for i:int in TICK_LIMIT:
		if Time.get_ticks_msec()-start_ms>WALL_LIMIT_MS:
			finish("bounded wall budget before requested 360 ticks; actual partial evidence retained");return
		if g.winner>=0:break
		if not audit_tick():finish("native tick ledger");return
		if g.ticks<bot.next_tick:continue
		var before:=boundary_snapshot()
		bot.update()
		if not decision_ticks.is_empty() and not check(g.ticks-decision_ticks[-1]==bot.DECISION_TICKS,"exact 13 tick native decision cadence"):
			finish("decision cadence");return
		decision_ticks.append(g.ticks)
		if not audit_payments(before):finish("native paid decision ledger");return
		if not audit_campaign():finish("native campaign receipt");return
	# No fabricated late-game assault or centre field event. Minimum pass
	# is actual early five-bot movement in three lanes, exact costs and
	# native physical tick/deposit conservation for full bounded run.
	for seat:int in range(1,6):
		if not check(first_scouts.has(seat) and first_scouts[seat].flag==expected[seat] and first_payments.has(seat),"actual first scout primary lane and paid purchase seat "+str(seat)):
			finish("actual opening strategic behavior not established");return
	if not check(g.ticks==TICK_LIMIT or g.winner>=0,"bounded native run completed") or not check(tick_checks>0 and deposit_total.any(func(v):return v.any(func(x):return x>0)),"actual native physical resource delivery"):
		finish("native run/delivery");return
	finish("")
