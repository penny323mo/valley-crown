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
	var farm:=build_paid(g,"farm")
	if not check(farm>=0,"actual paid finished farm for AgeIII"):finish();return
	var crop:int=g.sites[farm].crop
	var gatherers:=0
	for id:int in g.players[0].worker_ids:
		if g.gather(0,id,crop):gatherers+=1
		if gatherers>=2:break
	if not check(gatherers>0,"actual paid farm crop workers"):finish();return
	for tick:int in 1000:
		if g.players[0].crop_delivered>=g.GUILD_FOOD_REQUIRED:break
		g.advance_ticks(1)
	if not check(g.players[0].crop_delivered>=g.GUILD_FOOD_REQUIRED,"actual harvested and deposited crop unlock"):finish();return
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
