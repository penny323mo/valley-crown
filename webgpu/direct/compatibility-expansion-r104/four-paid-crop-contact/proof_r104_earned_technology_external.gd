extends SceneTree
## Targeted real model scenario from R87 guard-blocked paid farm. No
## treasury grants, fake position, age, actor, site state or construction.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
var failures:Array[String]=[]
var evidence:Dictionary={"scope":"same actual R103 guarded paid farm and original crop assignment, native blocked contact fix, genuine crop production/deposit, naturally earned AgeIII, paid military tech, fixed native ticks","fixture_bank":false}
var v
func bump(d:Dictionary,key:String):d[key]=int(d.get(key,0))+1
func plot_candidate(g,a:Dictionary,b:Dictionary,center:Vector2i,diag:Dictionary,check_guard_route:bool)->Dictionary:
	var mask:Array=g.site_footprint("farm",center)
	if not mask.all(func(c):return g._visible(0,c)):
		bump(diag,"footprint_fog");return {}
	if mask.any(func(c):return not g._free(c) or g.live_flag_stock_at(c)):
		bump(diag,"footprint_solid_or_flag_stock");return {}
	if mask.any(func(c):return g.map.artery_cells.has(c)):
		bump(diag,"footprint_artery");return {}
	if g.people.values().any(func(p):return p.hp>0. and p.pos in mask):
		bump(diag,"footprint_current_actor");return {}
	# Conservative subset of exact native build rules: avoid every home
	# drive collar and strategic flag collar instead of probing contested.
	for player:Dictionary in g.players:
		if g.map.distance(center-player.entry)<=g.map.yard_radius+1 and (player.seat!=0 or not g._clears_home_drive(player,mask)):
			bump(diag,"home_drive");return {}
	for flag:Dictionary in g.outposts:
		if g.map.distance(center-flag.pos)<=g.map.yard_radius+2:
			bump(diag,"flag_collar");return {}
	var legal:Array=g.site_contact("farm",center)
	var visible:Array=legal.filter(func(c):return g._visible(0,c) and g._free(c))
	if visible.size()<g.farm_capacity()+2:
		bump(diag,"insufficient_current_contacts");return {}
	# Exact native _search tie ordering. Path cannot traverse future
	# footprint; if it did, this candidate is discarded, not altered.
	var native:Dictionary=g._search(a.pos,legal)
	if native.is_empty() or native.cells.is_empty() or native.goal not in visible or native.cells.any(func(c):return c in mask or not g._visible(0,c)):
		bump(diag,"native_goal_or_route");return {}
	var occupied:Dictionary=g._owned_traffic_cells(a,true)
	if occupied.has(native.goal) and occupied[native.goal]!=b.id:
		bump(diag,"goal_other_owned_reservation");return {}
	# R90: actual current/future reservations on intermediate cells are
	# diagnostic only. The native R49 hard step gate determines movement.
	# Do not refuse the actual paid authority on fixture speculation.
	if native.cells.slice(0,native.cells.size()-1).any(func(c):return occupied.has(c)):
		bump(diag,"builder_route_owned_reservation_not_a_fixture_gate")
		if check_guard_route:return {}
	var alternatives:Array=visible.filter(func(c):return c!=native.goal and not occupied.has(c))
	if alternatives.size()<2:
		bump(diag,"no_alternative_current_contact");return {}
	var extra:Dictionary={}
	for c:Vector2i in mask:extra[c]=true
	if not g._preview_barracks_routes_survive(g.players[0].entry,0,extra):
		bump(diag,"native_global_routes");return {}
	if not g._preview_barracks_path_exists(a.pos,[native.goal],extra):
		bump(diag,"native_reserved_path_missing");return {}
	var access:=0
	for c:Vector2i in alternatives:
		if g._preview_barracks_path_exists(g.players[0].entry,[c],extra):access+=1
		if access>=g.farm_capacity():break
	if access<g.farm_capacity():
		bump(diag,"native_required_access");return {}
	if check_guard_route:
		if native.goal==b.pos:
			bump(diag,"guard_already_on_candidate");return {}
		var route:Dictionary=g._search(b.pos,[native.goal])
		var guard_occupied:Dictionary=g._owned_traffic_cells(b,true)
		if route.is_empty() or route.cells.size()>16 or route.cells.any(func(c):return guard_occupied.has(c) or not g._visible(0,c) or c in mask):
			bump(diag,"guard_route_not_visible_free");return {}
	return {"plot":center,"goal":native.goal,"route":native.cells,"mask":mask,"visible_contacts":visible,"alternatives":alternatives}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	evidence.merge({"schema":"vc-r104-earned-technology-paid-crop-contact/1","pass":failures.is_empty(),"failures":failures,"browser":false,"raster":false,"phone":false,"public":false})
	print("R104_EARNED_TECH_CROP_CONTACT_PROOF "+JSON.stringify(evidence))
	if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
	quit(0 if failures.is_empty() else 1)
func xy(p:Vector2i)->Array:return [p.x,p.y]
func delta(a:Array,b:Array)->Array:return [a[0]-b[0],a[1]-b[1],a[2]-b[2]]
func wait_bank(g,cost:Array,max_ticks:int)->bool:
	for t:int in range(max_ticks):
		var b:Array=g.bank(0)
		if range(cost.size()).all(func(i):return b[i]>=cost[i]):return true
		g.advance_ticks(1)
	return false
func run():
	v=Scene.instantiate();root.add_child(v);await process_frame
	if not check(v.start_lab(4,true),"actual precise R50 four-player opening"):finish();return
	v.set_process(false)
	if not check(Scope.active_view(v),"exact actual scoped native view"):finish();return
	var g=v.sim
	var worker:int=1
	var guard:int=8
	var farm_plot:=Vector2i.ZERO
	var blocked_contact:=Vector2i.ZERO
	evidence["opening_bank"]=g.bank(0)
	if not check(g.people.has(worker) and g.people[worker].kind=="worker" and g.people[worker].seat==0 and g.people.has(guard) and g.people[guard].kind=="spear" and g.people[guard].seat==0,"same original worker and guard IDs"):finish();return
	var before:Array=g.bank(0)
	if not check(g.preview_open_barracks(0,worker,Vector2i(67,8)) and g.build_open(0,worker,"barracks",Vector2i(67,8)) and delta(before,g.bank(0))==g._building_spec("barracks").cost,"real prior paid barracks from opening bank"):finish();return
	for t:int in range(400):
		if g.sites[0].done:break
		g.advance_ticks(1)
	if not check(g.sites[0].done,"real barracks completed at normal ticks"):finish();return
	if not check(wait_bank(g,g.AGE2_COST,1000),"ordinary native income affords AgeII"):finish();return
	before=g.bank(0)
	if not check(g.begin_age2(0) and delta(before,g.bank(0))==g.AGE2_COST,"real paid AgeII"):finish();return
	g.advance_ticks(g.AGE2_TICKS)
	if not check(g.players[0].age==2,"native AgeII timer completed"):finish();return
	if not check(wait_bank(g,g._building_spec("farm").cost,1000),"ordinary native income affords farm"):finish();return
	var a:Dictionary=g.people[worker]
	var b:Dictionary=g.people[guard]
	if not check(a.mode=="idle" and a.cargo==0 and a.hp>0. and b.mode=="idle" and b.hp>0.,"original builder and guard available naturally"):finish();return
	var diag:Dictionary={}
	var chosen:Dictionary={}
	var entry:Vector2i=g.players[0].entry
	var candidates:Array=g.map.area(entry,22)
	candidates.sort_custom(func(x:Vector2i,y:Vector2i):return g.map.distance(x-a.pos)<g.map.distance(y-a.pos) if g.map.distance(x-a.pos)!=g.map.distance(y-a.pos) else (x.x<y.x if x.x!=y.x else x.y<y.y))
	var tested:=0
	for center:Vector2i in candidates:
		if g.map.distance(center-entry)<8:continue
		tested+=1
		chosen=plot_candidate(g,a,b,center,diag,true)
		if not chosen.is_empty():break
	evidence["preflight_counts"]=diag;evidence["preflight_candidates_tested"]=tested
	if not check(not chosen.is_empty(),"actual dynamic visible legal farm with native predicted contact, real alternatives and legal guard movement"):finish();return
	farm_plot=chosen.plot;blocked_contact=chosen.goal
	evidence["candidate"]={"plot":xy(farm_plot),"goal":xy(blocked_contact),"worker_start":xy(a.pos),"guard_start":xy(b.pos),"native_path":chosen.route.map(xy),"actual_current_contacts":chosen.visible_contacts.map(xy),"legal_alternatives":chosen.alternatives.map(xy)}
	if not check(g.order_move(0,guard,blocked_contact),"actual ordinary guard movement to predicted contact"):finish();return
	var move_ticks:=0
	for t:int in range(100):
		if b.mode=="idle" and b.pos==blocked_contact:break
		g.advance_ticks(1);move_ticks+=1
	evidence["guard_order_ticks"]=move_ticks;evidence["actual_guard_after"]=xy(b.pos)
	if not check(b.pos==blocked_contact and b.mode=="idle" and b.goal==blocked_contact,"guard naturally reached predicted contact and stopped"):finish();return
	var post:Dictionary={}
	var reconfirm:=plot_candidate(g,a,b,farm_plot,post,false)
	evidence["prepayment_recheck"]=post
	if not check(not reconfirm.is_empty() and reconfirm.goal==blocked_contact and a.mode=="idle" and a.cargo==0,"actual current geometry and native selected exit remain legal after guard arrival"):finish();return
	var mask:Array=reconfirm.mask
	var legal:Array=g.site_contact("farm",farm_plot)
	var count:int=g.sites.size()
	before=g.bank(0)
	g.traffic_trace_enabled=true
	var accepted:bool=g.build_open(0,worker,"farm",farm_plot)
	evidence["actual_payment_call"]={"accepted":accepted,"sites_before":count,"sites_after":g.sites.size(),"bank_before":before,"bank_after":g.bank(0),"actual_delta":delta(before,g.bank(0)),"expected_fee":g._building_spec("farm").cost,"prepayment_native_plot":xy(farm_plot),"prepayment_native_contact":xy(blocked_contact)}
	if not check(accepted and g.sites.size()==count+1 and delta(before,g.bank(0))==g._building_spec("farm").cost,"one actual paid farm exact native charge"):
		if not accepted:check(g.sites.size()==count and g.bank(0)==before,"native refusal preserves original bank and site count")
		finish();return
	var site:Dictionary=g.sites[count]
	if not check(site.exit==blocked_contact and a.goal==blocked_contact and site.builder==worker and not site.done,"native accepted exactly the dynamically predicted blocked contact"):finish();return
	var initial_remaining:float=site.remaining
	var guard_goal:Vector2i=b.goal
	var guard_pos:Vector2i=b.pos
	var guard_hp:float=b.hp
	var start:int=g.ticks
	var change_tick:int=-1
	var first_work:int=-1
	var previous:Vector2i=a.pos
	var violations:Array=[]
	var previous_remaining:float=site.remaining
	var previous_bank:Array=g.bank(0)
	evidence["paid_bank_after"]=previous_bank
	for t:int in range(400):
		if site.done:break
		g.advance_ticks(1)
		if b.pos!=guard_pos or b.goal!=guard_goal or b.mode!="idle" or b.hp!=guard_hp:violations.append("guard changed")
		if g.map.distance(a.pos-previous)>1:violations.append("noncontiguous worker move")
		if g._owned_traffic_cells(a).has(a.pos):violations.append("shared native own cell")
		if not g._free(a.pos):violations.append("worker occupied blocked cell")
		if site.exit!=blocked_contact and change_tick<0:
			change_tick=g.ticks
			evidence["retarget"]={"old_contact":xy(blocked_contact),"new_contact":xy(site.exit),"worker_pos":xy(a.pos),"remaining":site.remaining,"tick":g.ticks}
		if site.remaining<previous_remaining-0.00001:
			if first_work<0:first_work=g.ticks
			if a.pos!=a.goal or a.pos not in legal or a.pos==blocked_contact or site.exit!=a.pos or previous_remaining-site.remaining>g.DT+0.00001:violations.append("work before actual arrival or abnormal rate")
		if site.pos!=farm_plot or site.builder!=worker or site.owner!=0 or g.sites.size()!=count+1:violations.append("paid site identity changed")
		var now_bank:Array=g.bank(0)
		if range(3).any(func(i):return now_bank[i]<previous_bank[i]):violations.append("unexpected subsequent native debit")
		previous_bank=now_bank
		previous=a.pos;previous_remaining=site.remaining
	check(violations.is_empty(),"no displaced guard, teleport, duplicate cell, remote work, rate or site mutation")
	check(change_tick>start and first_work>=change_tick,"contact reselected before ordinary construction work")
	check(site.done and site.remaining<=0.00001 and site.exit in legal and site.exit!=blocked_contact and site.has("crop"),"same paid farm completed and created native crop")
	if site.has("crop"):
		check(g.stock[site.crop].farm_site==count and g.stock[site.crop].farm_owner==0,"actual native crop lineage")
	else:check(false,"native crop missing")
	var trace:Array=g.traffic_events.filter(func(row):return row.id==worker and row.event=="same_paid_site_contact")
	check(g.traffic_counts.get("build/same_paid_site_contact",0)>=1,"actual native same-site traffic event")
	evidence.merge({"paid_cost":g._building_spec("farm").cost,"paid_bank_before":before,"bank_at_finish":g.bank(0),"plot":xy(farm_plot),"footprint_cells":mask.size(),"guard_id":guard,"guard_pos":xy(guard_pos),"guard_still_same":b.pos==guard_pos and b.goal==guard_goal and b.mode=="idle","initial_remaining":initial_remaining,"final_remaining":site.remaining,"finish_ticks":g.ticks-start,"first_work_tick":first_work,"retarget_tick":change_tick,"final_contact":xy(site.exit),"violations":violations,"actual_traffic_events":trace})
	if not failures.is_empty():finish();return
	prove_earned_technology(g,worker,count,0)
	finish()

func actor_diag(g,id:int)->Dictionary:
	var a:Dictionary=g.people[id]
	var row:Dictionary={"id":id,"pos":xy(a.pos),"goal":xy(a.goal),"mode":a.mode,"phase":a.phase,"job":a.job,"cargo":a.cargo,"work":a.work,"cursor":a.cursor,"path_size":a.path.size(),"traffic":g.traffic_states.get(id,{}).duplicate(true)}
	if a.cursor<a.path.size():
		var next:Vector2i=a.path[a.cursor]
		row["next"]=xy(next)
		var blocker:int=g._owned_traffic_cells(a).get(next,-1)
		row["owned_blocker"]=blocker
		if blocker>=0:
			var b:Dictionary=g.people[blocker]
			row["owned_blocker_state"]={"id":blocker,"kind":b.kind,"mode":b.mode,"pos":xy(b.pos),"goal":xy(b.goal)}
	if row.traffic.has("goal"):row.traffic.goal=xy(row.traffic.goal)
	return row

func prove_earned_technology(g,worker:int,farm:int,hall:int):
	var site:Dictionary=g.sites[farm]
	var crop:int=site.crop
	var prior_counter:int=g.players[0].crop_delivered
	var prior_produced:int=g.stock[crop].produced
	var deposits:Array=[]
	var samples:Array=[]
	evidence["crop_deposit_signals"]=deposits;evidence["crop_samples"]=samples
	g.resource_deposited.connect(func(seat:int,id:int,kind:int,amount:int,origin:int):
		if seat==0 and id==worker and kind==0 and origin==crop:deposits.append({"actor":id,"origin":origin,"amount":amount,"tick":g.ticks,"counter":g.players[0].crop_delivered}))
	if not check(prior_counter==0 and prior_produced==0 and not g.guild_available(0,farm),"new real crop and guild locked before physical production"):return
	if not check(g.gather(0,worker,crop),"one ordinary actual crop gathering command"):return
	var crop_start:int=g.ticks
	var a:Dictionary=g.people[worker]
	var guard_id:int=int(evidence.guard_id)
	var guard:Dictionary=g.people[guard_id]
	var guard_pos:Vector2i=guard.pos
	var guard_goal:Vector2i=guard.goal
	var guard_hp:float=guard.hp
	var original_site:Dictionary=site.duplicate(true)
	var legal:Array=g.site_contact("farm",site.pos)
	var previous:Vector2i=a.pos
	var previous_produced:int=g.stock[crop].produced
	var previous_work:float=a.work
	var retarget_count:int=g.traffic_counts.get("gather/same_paid_crop_contact",0)
	var observed_retargets:Array=[]
	var crop_violations:Array=[]
	for t:int in range(1000):
		if g.players[0].crop_delivered>=g.GUILD_FOOD_REQUIRED:break
		g.advance_ticks(1)
		if guard.pos!=guard_pos or guard.goal!=guard_goal or guard.mode!="idle" or guard.hp!=guard_hp:crop_violations.append("guard changed")
		if g.map.distance(a.pos-previous)>1:crop_violations.append("noncontiguous farmer move")
		if g._owned_traffic_cells(a).has(a.pos) or not g._free(a.pos):crop_violations.append("farmer shared own cell or native blocker")
		if site!=original_site or g.stock[crop].farm_site!=farm or g.stock[crop].farm_owner!=0 or g.stock[crop].owner!=0 or a.job!=crop or a.mode!="gather":crop_violations.append("same paid site/crop/job changed")
		var now_produced:int=g.stock[crop].produced
		if a.work>previous_work+.00001 or now_produced>previous_produced:
			if a.pos not in legal or a.pos==guard_pos or a.get("farm_contact",Vector2i.ZERO)!=a.pos or not g._visible(0,a.pos) or (a.phase=="seek" and a.pos!=a.goal) or now_produced<previous_produced:crop_violations.append("work outside actual legal current crop contact")
		if now_produced>previous_produced and (a.get("crop_origin",-1)!=crop or a.cargo!=now_produced-previous_produced or a.phase!="deliver"):crop_violations.append("crop loaded without real same-origin cargo")
		var count_now:int=g.traffic_counts.get("gather/same_paid_crop_contact",0)
		if count_now>retarget_count:
			var events:Array=g.traffic_events.filter(func(r):return r.id==worker and r.event=="same_paid_crop_contact" and r.tick==g.ticks)
			for event:Dictionary in events:
				observed_retargets.append(event.duplicate(true))
				var old:Vector2i=Vector2i(event.detail.previous_goal[0],event.detail.previous_goal[1])
				var goal:Vector2i=Vector2i(event.goal[0],event.goal[1])
				var last:Vector2i=Vector2i(event.pos[0],event.pos[1])
				if old!=guard_pos or event.blocker!=guard_id or event.job!=crop or event.detail.crop!=crop or event.detail.farm!=farm or goal==old or goal not in legal or event.route.size()>event.detail.bounded_path_limit or event.detail.bounded_path_limit>12:crop_violations.append("alternate crop event identity/limit")
				for c:Array in event.route:
					var step:=Vector2i(c[0],c[1])
					if g.map.distance(step-last)!=1 or not g._visible(0,step) or not g._free(step) or step==guard_pos:crop_violations.append("alternate route not current legal contiguous")
					last=step
				if last!=goal:crop_violations.append("alternate route does not end at exact contact")
			if events.size()!=count_now-retarget_count:crop_violations.append("missing actual crop retarget trace")
			retarget_count=count_now
		if t%40==39:samples.append({"tick":g.ticks,"actor":actor_diag(g,worker),"produced":g.stock[crop].produced,"delivered":g.players[0].crop_delivered,"bank":g.bank(0)})
		previous=a.pos;previous_produced=now_produced;previous_work=a.work
	evidence["actual_same_paid_crop_contact_events"]=observed_retargets
	evidence["crop_route_violations"]=crop_violations
	if not check(not observed_retargets.is_empty() and crop_violations.is_empty(),"actual bounded same-crop retarget and untouched guard/identity/physical work"):return
	var delivered:int=g.players[0].crop_delivered-prior_counter
	var produced:int=g.stock[crop].produced-prior_produced
	var deposit_sum:int=0
	for row:Dictionary in deposits:deposit_sum+=int(row.amount)
	evidence["crop_final"]={"ticks":g.ticks-crop_start,"required":g.GUILD_FOOD_REQUIRED,"actual_produced":produced,"actual_delivered":delivered,"actual_deposit_sum":deposit_sum,"actor":actor_diag(g,worker),"guard_still_on_original_paid_contact":guard.pos==guard_pos and guard.goal==guard_goal and guard.mode=="idle" and guard.hp==guard_hp}
	if not check(delivered>=g.GUILD_FOOD_REQUIRED and delivered==deposit_sum and produced>=delivered,"native crop labor + actual same-origin deposited signals unlock AgeIII"):return
	if not check(wait_bank(g,g.GUILD_COST,600),"ordinary earned bank affords guild"):return
	if not check(g.guild_available(0,farm),"actual completed crop farm qualifies for AgeIII guild"):return
	var before:Array=g.bank(0)
	var started:int=g.ticks
	if not check(g.begin_guild(0,farm) and delta(before,g.bank(0))==g.GUILD_COST,"actual paid guild cost exactly once"):return
	evidence["guild"]={"fee":g.GUILD_COST,"before":before,"after":g.bank(0),"start_tick":started,"ready_tick":g.players[0].guild_ready}
	g.advance_ticks(g.GUILD_TICKS-1)
	if not check(g.players[0].age==2,"AgeIII not prematurely granted"):return
	g.advance_ticks(1)
	if not check(g.players[0].age==3,"real native AgeIII fixed timer complete"):return
	evidence["guild"]["actual_age3_tick"]=g.ticks
	var baseline:float=g.training_seconds(0,"spear")
	var horse_baseline:float=g.training_seconds(0,"horse")
	var research_rows:Array=[]
	evidence["research"]=research_rows
	for tier:int in [1,2]:
		var offer:Dictionary=g.r76_research_offer(0,hall)
		if not check(not offer.is_empty() and offer.next==tier and offer.required_age<=g.players[0].age,"native infantry technology offer exists at tier "+str(tier)):return
		if not check(wait_bank(g,offer.cost,800),"ordinary income affords tier "+str(tier)):return
		before=g.bank(0)
		var old_seconds:float=g.training_seconds(0,"spear")
		var accepted:bool=g.r76_begin_research(0,hall)
		var row:Dictionary={"tier":tier,"accepted":accepted,"fee":offer.cost,"bank_before":before,"bank_after":g.bank(0),"prior_spear_seconds":old_seconds}
		research_rows.append(row)
		if not check(accepted and delta(before,g.bank(0))==offer.cost and g.r76_research_jobs.has(0),"actual paid infantry technology tier "+str(tier)):return
		var paid_bank:Array=g.bank(0)
		if not check(not g.r76_begin_research(0,hall) and not g.r76_begin_research(1,hall) and g.bank(0)==paid_bank,"duplicate or foreign research refused without second debit"):return
		var ready:int=g.r76_research_jobs[0].ready_tick
		g.advance_ticks(ready-g.ticks-1)
		if not check(g.r76_research_level(0,"infantry")==tier-1 and g.training_seconds(0,"spear")==old_seconds,"no premature benefit before actual research timer"):return
		# One genuine already-paid ordinary recruit right before tier1
		# completion, to prove the existing queue is not retroactively edited.
		var existing:bool=false
		var old_left:float=0.
		if tier==1:
			var fee:Array=g.unit_spec("spear").cost
			if range(3).all(func(i):return g.bank(0)[i]>=fee[i]):
				before=g.bank(0)
				existing=g.train(0,hall,"spear")
				if not check(existing and delta(before,g.bank(0))==fee,"actual existing paid spear before research completes"):return
				old_left=g.sites[hall].queue.back().left
			else:
				row["existing_queue_check"]="not_affordable_without_fixture_grant"
		g.advance_ticks(1)
		if not check(g.r76_research_level(0,"infantry")==tier and g.training_seconds(0,"spear")<old_seconds and g.training_seconds(0,"horse")==horse_baseline,"actual infantry-only researched duration and unrelated horse unchanged"):return
		if existing and not check(is_equal_approx(g.sites[hall].queue.back().left,old_left-g.DT),"already paid existing queue unchanged except normal single tick"):return
		row.merge({"actual_complete_tick":g.ticks,"actual_new_spear_seconds":g.training_seconds(0,"spear"),"actual_horse_seconds":g.training_seconds(0,"horse"),"existing_queue_verified":existing})
	if not check(g.r76_research_level(0,"infantry")==2 and not g.r76_begin_research(0,hall),"mastered infantry cannot be charged a third time"):return
	var spec:Dictionary=g.unit_spec("spear")
	if not check(wait_bank(g,spec.cost,800),"ordinary earned funds afford new researched recruit"):return
	before=g.bank(0)
	var before_ids:Array=g.players[0].troop_ids.duplicate()
	var queue_count:int=g.sites[hall].queue.size()
	var new_paid:bool=g.train(0,hall,"spear")
	var recruit:Dictionary={"fee":spec.cost,"bank_before":before,"bank_after":g.bank(0),"accepted":new_paid}
	evidence["researched_recruit"]=recruit
	if not check(new_paid and delta(before,g.bank(0))==spec.cost and g.sites[hall].queue.size()==queue_count+1 and is_equal_approx(g.sites[hall].queue.back().left,g.training_seconds(0,"spear")),"new native paid recruit uses researched duration"):return
	recruit["actual_queued_seconds"]=g.sites[hall].queue.back().left
	var start:int=g.ticks
	for t:int in range(400):
		if g.sites[hall].queue.is_empty():break
		g.advance_ticks(1)
	var new_ids:Array=g.players[0].troop_ids.filter(func(id):return id not in before_ids)
	recruit["actual_completion_ticks"]=g.ticks-start
	recruit["actual_new_troop_ids"]=new_ids
	if not check(g.sites[hall].queue.is_empty() and new_ids.size()>=1 and new_ids.all(func(id):return g.people[id].kind=="spear" and g.people[id].seat==0),"actual researched paid spear production completed"):return
	evidence["natural_technology_final"]={"age":g.players[0].age,"infantry":g.r76_research_level(0,"infantry"),"base_spear_seconds":baseline,"current_spear_seconds":g.training_seconds(0,"spear"),"current_horse_seconds":g.training_seconds(0,"horse"),"farm_crop_delivered":g.players[0].crop_delivered,"bank":g.bank(0),"ticks":g.ticks}
