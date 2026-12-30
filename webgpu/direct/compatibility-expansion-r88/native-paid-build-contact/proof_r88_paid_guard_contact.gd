extends SceneTree
## Targeted real model scenario from R87 guard-blocked paid farm. No
## treasury grants, fake position, age, actor, site state or construction.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
var failures:Array[String]=[]
var evidence:Dictionary={"scope":"actual native paid farm around stationary same-seat guard; ordinary opening bank, real AgeII, fixed-tick walk and real work","fixture_bank":false}
var v
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	evidence.merge({"schema":"vc-r88-paid-guard-contact/1","pass":failures.is_empty(),"failures":failures,"browser":false,"raster":false,"phone":false,"public":false})
	print("R88_PAID_GUARD_CONTACT_PROOF "+JSON.stringify(evidence))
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
	var farm_plot:=Vector2i(58,1)
	var blocked_contact:=Vector2i(60,4)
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
	if b.pos!=blocked_contact or b.mode!="idle":
		# Set up the precise obstruction by a genuine ordinary guard order
		# before purchase. Never move the guard after the farm payment.
		if not check(g.order_move(0,guard,blocked_contact),"explicit native guard positioning order"):finish();return
		for t:int in range(100):
			if b.pos==blocked_contact and b.mode=="idle":break
			g.advance_ticks(1)
	if not check(b.pos==blocked_contact and b.mode=="idle" and b.goal==blocked_contact,"same actual stationary own spear at R87 contact"):finish();return
	if not check(a.mode=="idle" and a.cargo==0 and a.hp>0.,"original builder available naturally"):finish();return
	var mask:Array=g.site_footprint("farm",farm_plot).duplicate()
	var legal:Array=g.site_contact("farm",farm_plot)
	if not check(blocked_contact in legal and mask.all(func(c):return g._free(c) and g._visible(0,c)),"exact farm footprint legal and guard outside footprint at real contact"):finish();return
	var count:int=g.sites.size()
	before=g.bank(0)
	g.traffic_trace_enabled=true
	if not check(g.build_open(0,worker,"farm",farm_plot) and g.sites.size()==count+1 and delta(before,g.bank(0))==g._building_spec("farm").cost,"one actual paid farm exact native charge"):finish();return
	var site:Dictionary=g.sites[count]
	if not check(site.exit==blocked_contact and a.goal==blocked_contact and site.builder==worker and not site.done,"exact original blocked contact selected by native build acceptance"):finish();return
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
	finish()
