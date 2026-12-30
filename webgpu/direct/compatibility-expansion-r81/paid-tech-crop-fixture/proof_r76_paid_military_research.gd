extends SceneTree
## Future actual headless native technology fixture; NOT executed.
## Bank funded only in isolated fixture to test actual costs/timers, not
## claimed earned or a production model resource grant.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
var failures:Array[String]=[]
var evidence:Dictionary={"scope":"native paid AgeII/III and facility research; fixture-funded treasury, no browser/phone/save claim","fixture_bank":true}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	evidence.merge({"pass":failures.is_empty(),"failures":failures})
	print("R76_PAID_MILITARY_RESEARCH_PROOF ",JSON.stringify(evidence));quit(0 if failures.is_empty() else 1)
func cost_delta(before:Array,after:Array)->Array:
	return [before[0]-after[0],before[1]-after[1],before[2]-after[2]]
func build_paid(g,kind:String)->int:
	var entry:Vector2i=g.players[0].entry
	var candidates:Array=g.map.area(entry,22)
	candidates.sort_custom(func(a,b):return g.map.distance(a-entry)<g.map.distance(b-entry))
	var checks:=0
	for site:Vector2i in candidates:
		if g.map.distance(site-entry)<8:continue
		var footprint:Array=g.site_footprint(kind,site)
		if not footprint.all(func(c):return g._visible(0,c) and g._free(c) and not g.map.artery_cells.has(c)):continue
		if g.people.values().any(func(a):return a.hp>0. and a.pos in footprint):continue
		for id:int in g.players[0].worker_ids:
			var a:Dictionary=g.people[id]
			if a.hp<=0. or a.mode=="build" or a.cargo>0:continue
			if kind=="barracks" and not g.preview_open_barracks(0,id,site):continue
			checks+=1
			var before:Array=g.bank(0)
			if g.build_open(0,id,kind,site):
				var index:int=g.sites.size()-1
				check(cost_delta(before,g.bank(0))==g._building_spec(kind).cost,"actual paid "+kind+" construction")
				for tick:int in 400:
					if g.sites[index].done:return index
					g.advance_ticks(1)
				return -1
			check(g.bank(0)==before,"refused construction not charged")
			break
		if checks>=24:break
	return -1
# R81 distinct fixture-only controlled crop episode. Do not mutate the model,
# crop counters, stock sentinel, actor position/cargo/phase or authored fees.
# Real opening gather traffic is deliberately parked by actual legal orders
# to isolate the guild/technology proof from unrelated congestion.
func _cell(p:Vector2i)->Array:return [p.x,p.y]
func _actor_sample(g,id:int)->Dictionary:
	if not g.people.has(id):return {"id":id,"missing":true}
	var a:Dictionary=g.people[id]
	return {"id":id,"tick":g.ticks,"kind":a.kind,"hp":a.hp,"mode":a.mode,"phase":a.phase,"job":a.job,"pos":_cell(a.pos),"goal":_cell(a.goal),"cursor":a.cursor,"path_steps":a.path.size(),"cargo":a.cargo,"material":a.material,"work":a.work,"crop_origin":a.get("crop_origin",-1)}
func _crop_route_cells(g,farm:int,worker:int)->Dictionary:
	var entry:Vector2i=g.players[0].entry
	var s:Dictionary=g.sites[farm]
	var protect:Dictionary={entry:true}
	var contacts:Array=g.site_contact("farm",s.pos).filter(func(c):return g._visible(0,c) and g._free(c))
	if contacts.is_empty():return {}
	var a:Dictionary=g.people[worker]
	if a.pos not in contacts:return {}
	# Native BFS for dynamic farm has no home-stock tie override. Reserve
	# each potential native legal contact/access path, not an invented tile.
	protect[a.pos]=true
	var route:Dictionary=g._search(a.pos,[entry])
	if route.is_empty():return {}
	for c:Vector2i in route.cells:protect[c]=true
	for p:Vector2i in contacts:
		protect[p]=true
		var one:Dictionary=g._search(entry,[p])
		if one.is_empty():continue
		for c:Vector2i in one.cells:protect[c]=true
		var home:Dictionary=g._search(p,[entry])
		if home.is_empty():continue
		for c:Vector2i in home.cells:protect[c]=true
	return protect
func _parking_goal(g,a:Dictionary,protect:Dictionary)->Dictionary:
	# Prefer stopping a genuine currently unloaded home worker at its
	# current unprotected cell via normal order_move. If on the crop lane,
	# choose bounded visible legal parking using the exact native BFS.
	var own:Dictionary=g._owned_traffic_cells(a)
	var candidates:Array=g.map.area(a.pos,9)
	candidates.sort_custom(func(x:Vector2i,y:Vector2i):
		var dx:int=g.map.distance(x-a.pos);var dy:int=g.map.distance(y-a.pos)
		return dx<dy if dx!=dy else (x.x<y.x if x.x!=y.x else x.y<y.y))
	var inspected:=0
	for pos:Vector2i in candidates:
		if protect.has(pos) or own.has(pos) or not g._visible(0,pos) or not g._free(pos):continue
		var r:Dictionary=g._search(a.pos,[pos])
		inspected+=1
		if not r.is_empty() and r.goal==pos and r.cells.size()<=26 and r.cells.all(func(c):return g._visible(0,c) and not own.has(c)):
			return {"goal":pos,"path_steps":r.cells.size(),"inspected":inspected}
		if inspected>=32:break
	return {}
func _park_other_workers_and_troops(g,worker:int,protect:Dictionary)->bool:
	var parked:Array=[]
	evidence["controlled_crop_parking"]=parked
	var ids:Array=g.players[0].worker_ids+g.players[0].troop_ids
	ids.sort()
	var pending:Array=ids.filter(func(id):return id!=worker and g.people.has(id) and g.people[id].hp>0.)
	# Move unloaded blockers first; waiting on a loaded worker before moving
	# an idle troop could recreate the very common-entry hold under diagnosis.
	var total_wait:=0
	while not pending.is_empty():
		var eligible:Array=pending.filter(func(id):return g.people[id].hp>0. and g.people[id].cargo==0 and g.people[id].mode!="build")
		if eligible.is_empty():
			if total_wait>=240:
				evidence["controlled_crop_loaded_hold"]=pending.map(func(id):return _actor_sample(g,id))
				return false
			g.advance_ticks(1)
			total_wait+=1
			continue
		var id:int=eligible[0]
		pending.erase(id)
		var a:Dictionary=g.people[id]
		var row:Dictionary={"before":_actor_sample(g,id),"actual_total_cargo_wait_ticks":total_wait}
		parked.append(row)
		if a.mode=="idle" and not protect.has(a.pos):
			row["already_idle_outside_lane"]=true
			continue
		var choice:Dictionary=_parking_goal(g,a,protect)
		if choice.is_empty():
			row["hold"]="no actual visible unoccupied parking route"
			return false
		var goal:Vector2i=choice.goal
		row["requested_goal"]=_cell(goal)
		row["native_preview_steps"]=choice.path_steps
		if not g.order_move(0,id,goal):
			row["hold"]="native legal move rejected"
			return false
		var t:=0
		while t<160 and (a.pos!=goal or a.mode!="idle"):
			g.advance_ticks(1)
			t+=1
		row["actual_move_ticks"]=t
		row["after"]=_actor_sample(g,id)
		if a.pos!=goal or a.mode!="idle":
			row["hold"]="native movement did not reach legal parking"
			return false
	# Assert actual end state, not merely accepted order. No own idle blocker
	# may remain on the native farm-to-entry access cells.
	for id:int in ids:
		if id==worker or not g.people.has(id) or g.people[id].hp<=0.:continue
		var a:Dictionary=g.people[id]
		if a.mode!="idle" or a.cargo>0 or protect.has(a.pos):
			evidence["controlled_crop_parking_hold"]=_actor_sample(g,id)
			return false
	return true
func _crop_diag(g,worker:int,crop:int,label:String)->Dictionary:
	var stock:Dictionary=g.stock[crop]
	var row:Dictionary={"label":label,"actor":_actor_sample(g,worker),"crop_produced":stock.produced,"crop_left_sentinel":stock.left,"crop_delivered":g.players[0].crop_delivered,"food_bank":g.bank(0)[0]}
	var traffic:Array=[]
	for event:Dictionary in g.traffic_events:
		if event.id==worker and event.event in ["blocked","hold","replan_step_blocked","request_idle_worker_yield","reciprocal_pocket"]:
			traffic.append(event)
			if traffic.size()>12:traffic.pop_front()
	row["actual_farmer_traffic"]=traffic
	return row
func _prove_actual_crop(g,farm:int)->bool:
	var site:Dictionary=g.sites[farm]
	var worker:int=site.builder
	var crop:int=site.crop
	evidence["controlled_crop_fixture"]={"fixture_only":true,"farmer":worker,"farm":farm,"crop":crop,"required":g.GUILD_FOOD_REQUIRED,"route_scope":"one actual paid-farm builder; other own actors parked by legal moves","not_concurrent_traffic_claim":true}
	if not g.people.has(worker) or g.people[worker].hp<=0. or g.people[worker].kind!="worker" or g.people[worker].cargo!=0 or g.people[worker].mode!="idle":
		evidence["controlled_crop_builder_hold"]=_actor_sample(g,worker)
		return false
	var protect:=_crop_route_cells(g,farm,worker)
	evidence["controlled_crop_fixture"]["protected_native_access_cells"]=protect.size()
	if protect.is_empty():return false
	if not _park_other_workers_and_troops(g,worker,protect):return false
	var builder:Dictionary=g.people[worker]
	var exit_cell:Vector2i=site.exit
	if builder.pos!=exit_cell or builder.mode!="idle":
		# A genuine traffic yield while parking may have moved the idle
		# builder. Re-enter the real free owned contact by legal native order.
		var restore:Dictionary={"before":_actor_sample(g,worker),"actual_contact":_cell(exit_cell)}
		evidence["controlled_crop_builder_rejoin"]=restore
		if not g._visible(0,exit_cell) or not g._free(exit_cell) or not g.order_move(0,worker,exit_cell):return false
		var ticks:=0
		while ticks<160 and (builder.pos!=exit_cell or builder.mode!="idle"):
			g.advance_ticks(1);ticks+=1
		restore["actual_ticks"]=ticks;restore["after"]=_actor_sample(g,worker)
		if builder.pos!=exit_cell or builder.mode!="idle":return false
	# Real farm builder is already on an actual accepted construction
	# contact. No speculative second farmer or arbitrary contact competition.
	var before_delivered:int=g.players[0].crop_delivered
	var before_produced:int=g.stock[crop].produced
	if before_delivered>=g.GUILD_FOOD_REQUIRED:return false
	var deposits:Array=[]
	g.resource_deposited.connect(func(seat:int,id:int,kind:int,amount:int,origin:int):
		if seat==0 and id==worker and kind==0 and origin==crop:
			deposits.append({"tick":g.ticks,"actor":id,"actual_crop_origin":origin,"amount":amount,"delivered_counter":g.players[0].crop_delivered}))
	evidence["actual_crop_deposits"]=deposits
	var trace:Array=[]
	evidence["actual_crop_trace"]=trace
	g.traffic_trace_enabled=true
	if not g.gather(0,worker,crop):
		trace.append(_crop_diag(g,worker,crop,"native_gather_rejected"))
		return false
	trace.append(_crop_diag(g,worker,crop,"native_gather_accepted"))
	for tick:int in 1000:
		if g.players[0].crop_delivered>=g.GUILD_FOOD_REQUIRED:break
		g.advance_ticks(1)
		if tick%40==39:trace.append(_crop_diag(g,worker,crop,"sample"))
	trace.append(_crop_diag(g,worker,crop,"terminal"))
	var actual_sum:=0
	for d:Dictionary in deposits:actual_sum+=int(d.amount)
	var delivered_delta:int=g.players[0].crop_delivered-before_delivered
	var produced_delta:int=g.stock[crop].produced-before_produced
	evidence["actual_crop_conservation"]={"produced_delta":produced_delta,"delivered_delta":delivered_delta,"same_farmer_same_crop_deposit_signal_sum":actual_sum,"actual_crop_counter":g.players[0].crop_delivered}
	# Genuine physical harvest + normal deposited event lineage must match
	# the native counter; no fixture granting the AgeIII crop requirement.
	return g.players[0].crop_delivered>=g.GUILD_FOOD_REQUIRED and actual_sum==delivered_delta and actual_sum>=g.GUILD_FOOD_REQUIRED-before_delivered and produced_delta>=actual_sum

func run():
	var v=Scene.instantiate();root.add_child(v);await process_frame
	if not check(v.start_lab(4,true),"actual four-player R50 native scene starts"):finish();return
	v.set_process(false)
	if not check(Scope.active_view(v),"exact actual scoped view"):finish();return
	var g=v.sim
	# Deliberate QA precondition only; every subsequent actual fee is tested.
	g.players[0].bank=[1200,1200,1200]
	var barracks:=build_paid(g,"barracks")
	if not check(barracks>=0,"actual paid finished barracks"):finish();return
	check(not g.r76_begin_research(0,barracks),"research locked before AgeII")
	var before:Array=g.bank(0)
	if not check(g.begin_age2(0) and cost_delta(before,g.bank(0))==g.AGE2_COST,"actual paid AgeII progression"):finish();return
	g.advance_ticks(g.AGE2_TICKS)
	if not check(g.players[0].age==2,"actual native AgeII fixed-tick completion"):finish();return
	var base_seconds:float=g.training_seconds(0,"spear")
	var unmodified_horse:float=g.training_seconds(0,"horse")
	v.selected_facility=barracks;v.selected=-1;v.selected_group.clear();v.deck_category="train";v.compact_grid_want_open=true;v.refresh(0.);await process_frame
	if not check(is_instance_valid(v.r76_research_button) and v.r76_research_button.is_visible_in_tree() and not v.r76_research_button.disabled,"real native research button enabled"):finish();return
	var offer:Dictionary=g.r76_research_offer(0,barracks)
	before=g.bank(0)
	v.r76_research_button.pressed.emit()
	if not check(cost_delta(before,g.bank(0))==offer.cost and g.r76_research_jobs.has(0),"actual native research button paid exactly once"):finish();return
	check(not g.r76_begin_research(0,barracks) and not g.r76_begin_research(1,barracks),"duplicate and foreign facility research rejected")
	check(g.training_seconds(0,"spear")==base_seconds,"no premature training bonus")
	var ready:int=g.r76_research_jobs[0].ready_tick
	g.advance_ticks(ready-g.ticks-1)
	check(g.r76_research_level(0,"infantry")==0,"unlearned until exact native tick")
	if not check(g.train(0,barracks,"spear"),"actual existing normal paid recruitment while research pending"):finish();return
	var old_left:float=g.sites[barracks].queue[0].left
	g.advance_ticks(1)
	var after_seconds:float=g.training_seconds(0,"spear")
	check(g.r76_research_level(0,"infantry")==1 and after_seconds<base_seconds and g.training_seconds(0,"horse")==unmodified_horse,"actual infantry branch benefit only")
	check(is_equal_approx(g.sites[barracks].queue[0].left,old_left-g.DT),"already-paid queue not shortened retroactively")
	check(g.train(0,barracks,"spear") and is_equal_approx(g.sites[barracks].queue.back().left,after_seconds),"new actual recruitment uses researched duration")
	check(not g.r76_begin_research(0,barracks),"tier II locked before AgeIII")
	# Previously accepted two arbitrary farmer orders while paid recruits
	# might still spawn and all opening labor competed for one native entry.
	# Settle existing actual recruitment; do not clear/modify queue data.
	var wait_queue:=0
	while not g.sites[barracks].queue.is_empty() and wait_queue<600:
		g.advance_ticks(1)
		wait_queue+=1
	evidence["paid_existing_queue_settle_ticks"]=wait_queue
	if not check(g.sites[barracks].queue.is_empty(),"actual prior paid recruitment queue settled"):finish();return
	var farm:=build_paid(g,"farm")
	if not check(farm>=0,"actual paid finished farm for AgeIII"):finish();return
	if not check(_prove_actual_crop(g,farm),"actual harvested and deposited crop unlock, controlled native lane"):finish();return
	before=g.bank(0)
	if not check(g.begin_guild(0,farm) and cost_delta(before,g.bank(0))==g.GUILD_COST,"actual paid AgeIII guild"):finish();return
	g.advance_ticks(g.GUILD_TICKS)
	if not check(g.players[0].age==3,"actual fixed-tick AgeIII progression"):finish();return
	offer=g.r76_research_offer(0,barracks)
	before=g.bank(0)
	check(g.r76_begin_research(0,barracks) and cost_delta(before,g.bank(0))==offer.cost,"actual distinct paid tier II research")
	g.advance_ticks(int(offer.ticks))
	check(g.r76_research_level(0,"infantry")==2 and g.training_seconds(0,"spear")<after_seconds,"actual second tier further improves later queues")
	check(not g.r76_begin_research(0,barracks),"mastered tier cannot re-pay")
	var stable:=build_paid(g,"stable")
	if not check(stable>=0,"actual paid completed stable"):finish();return
	offer=g.r76_research_offer(0,stable);before=g.bank(0)
	if not check(g.r76_begin_research(0,stable) and cost_delta(before,g.bank(0))==offer.cost,"actual separate cavalry research paid"):finish();return
	# Native destruction helper invoked as fixture event, not an enemy
	# combat proof. No research completion/refund after actual facility loss.
	var paid_bank:Array=g.bank(0)
	g._destroy_production_hall(stable);g._r76_research_tick()
	check(not g.r76_research_jobs.has(0) and g.r76_research_level(0,"cavalry")==0 and g.bank(0)==paid_bank and g.r76_research_level(0,"infantry")==2,"lost research host cancels pending tier without refund or learned-state loss")
	evidence.merge({"barracks":barracks,"stable":stable,"age":g.players[0].age,"infantry_level":g.r76_research_level(0,"infantry"),"cavalry_level":g.r76_research_level(0,"cavalry"),"original_spear_seconds":base_seconds,"tier1_spear_seconds":after_seconds,"tier2_spear_seconds":g.training_seconds(0,"spear"),"actual_crop_delivered":g.players[0].crop_delivered,"native_tick":g.ticks,"ai_adoption_runtime_tested":false})
	finish()
