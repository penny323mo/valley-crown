extends SceneTree
const Old=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const Candidate=preload("res://frontier_r50_timber_reserved_contacts_candidate.gd")
var failures:Array[String]=[]
func check(ok:bool,label:String):
	if not ok:failures.append(label)
func _setup_old(m)->bool:
	return m.setup(4,"grand_estates_realm","stronghold","belt","plain",m.VALLEY_COMPACT_HALL_COMBAT,0,m.OPEN_MODEL_PROFILE,m.OPEN_MODEL_IDS[4])
func _xy(p:Vector2i)->Array:return [p.x,p.y]
func _pair(m)->bool:
	return m.people[1].hp>0.0 and m.people[3].hp>0.0 and m.people[1].pos==m.people[3].pos
func _actor_trace(m,id:int)->Dictionary:
	var a:Dictionary=m.people[id]
	var path:Array=[]
	for p:Vector2i in a.path:path.append(_xy(p))
	return {"id":id,"cell":_xy(a.pos),"goal":_xy(a.goal),"route":path,"cursor":a.cursor,"pace":a.pace,"mode":a.mode,"phase":a.phase,"job":a.job,"cargo":a.cargo,"work":a.work}
func _seat_trace(m)->Array:
	var result:Array=[]
	for id:int in m.players[0].worker_ids:result.append(_actor_trace(m,id))
	for id:int in m.players[0].troop_ids:result.append(_actor_trace(m,id))
	return result
func _owned_overlaps(m)->Array:
	var out:Array=[]
	for seat:int in m.players.size():
		var occupied:Dictionary={}
		var ids:Array=m.players[seat].worker_ids+m.players[seat].troop_ids
		for id:int in ids:
			var a:Dictionary=m.people[id]
			if a.hp<=0.0:continue
			if occupied.has(a.pos):out.append({"tick":m.ticks,"seat":seat,"pair":[occupied[a.pos],id],"cell":_xy(a.pos),"mode":a.mode})
			else:occupied[a.pos]=id
	return out
func _paid_path(m)->Dictionary:
	# Test actual paid ordinary barracks then unit training. No fixture
	# teleports, stock editing, bank injection or synthetic spawn.
	var seat:=0
	var paid_site:=-1
	var paying_id:=-1
	var before:Array=[]
	var after:Array=[]
	for id:int in m.players[seat].worker_ids:
		for pad:int in m.map.seats[seat].yards.size():
			before=m.bank(seat)
			if not m.build(seat,id,"barracks",pad):continue
			paying_id=id;paid_site=m.sites.size()-1;after=m.bank(seat);break
		if paid_site>=0:break
	check(paid_site>=0,"real paid barracks accepted")
	if paid_site<0:return {"accepted":false}
	check(before[0]==after[0] and before[1]-after[1]==70 and before[2]==after[2],"actual paid barracks exact 70 wood charge")
	var conflicts:Array=[]
	for i:int in 350:
		m.advance_ticks(1)
		var overlap:Array=_owned_overlaps(m)
		for row:Dictionary in overlap:
			if conflicts.size()<16:conflicts.append(row)
		if m.sites[paid_site].done:break
	check(m.sites[paid_site].done,"real barracks completed within 350 ticks, no blocked-path lock")
	if not m.sites[paid_site].done:return {"accepted":true,"site":paid_site,"builder":paying_id,"before":before,"after":after,"complete":false}
	var unit_before:Array=m.bank(seat)
	var troops:Array=m.players[seat].troop_ids.duplicate()
	var accepted:bool=m.train(seat,paid_site,"spear")
	var unit_after:Array=m.bank(seat)
	check(accepted,"actual military training accepted")
	if accepted:check(unit_before[0]-unit_after[0]==30 and unit_before[1]-unit_after[1]==20 and unit_before[2]==unit_after[2],"actual training exact 30 food/20 wood charge")
	var spawned:=-1
	for i:int in 140:
		m.advance_ticks(1)
		var overlap:Array=_owned_overlaps(m)
		for row:Dictionary in overlap:
			if conflicts.size()<16:conflicts.append(row)
		for id:int in m.players[seat].troop_ids:
			if id not in troops and m.people[id].kind=="spear":spawned=id;break
		if spawned>=0:break
	check(spawned>=0,"paid spear spawned without duplicate payment")
	check(conflicts.is_empty(),"no same-seat overlaps during real paid build/train")
	var move_trace:Dictionary={}
	if spawned>=0:
		# Genuine new military move to a visible, legally free unused goal.
		var a:Dictionary=m.people[spawned]
		var destination:Vector2i=a.pos
		for p:Vector2i in m.map.area(a.pos,4):
			if m.map.distance(p-a.pos)<3 or not m._free(p) or not m._visible(seat,p):continue
			if m.people.values().any(func(b):return b.hp>0.0 and b.seat==seat and b.pos==p):continue
			if m.order_move(seat,spawned,p):destination=p;break
		check(destination!=a.pos,"actual new spear ground order admitted")
		var move_start:Vector2i=a.pos
		for i:int in 80:
			m.advance_ticks(1)
			check(_owned_overlaps(m).is_empty(),"no same-seat overlap during troop march")
			if a.pos==destination:break
		check(a.pos==destination and a.pos!=move_start,"actual spear reached native ground goal")
		move_trace={"id":spawned,"from":_xy(move_start),"target":_xy(destination),"arrived":_xy(a.pos)}
	return {"accepted":true,"site":paid_site,"builder":paying_id,"before":before,"after":after,"complete":true,"training_accepted":accepted,"unit_before":unit_before,"unit_after":unit_after,"spawned":spawned,"overlaps":conflicts,"move":move_trace}

func _initialize():
	var old=Old.new()
	var model=Candidate.new()
	check(_setup_old(old),"exact V17 model baseline")
	check(model.setup_candidate() and model.traffic_scope() and model.throughput_scope(),"exact distinct R50 candidate setup")
	if not failures.is_empty():print(JSON.stringify({"failures":failures}));quit(1);return
	check(old.map.mirror_layout_id==model.map.mirror_layout_id,"same native geometry")
	var initial_route_changes:Array=[]
	for id:int in old.people:
		var a:Dictionary=old.people[id]
		var b:Dictionary=model.people[id]
		check(a.pos==b.pos and a.job==b.job and a.kind==b.kind and a.mode==b.mode and a.cargo==b.cargo,"exact opening native cell/job/role/mode/cargo "+str(id))
		if a.goal==b.goal and a.path==b.path:continue
		# R50 intentionally changes native routes before tick1; only accepted
		# owned home stock seek may change, still within original stock radius.
		check(model._ordinary_home_seek(b) and model.stock[b.job].owner==b.seat,"opening changed route only ordinary owned home seek")
		check(b.goal in model.map.area(model.stock[b.job].pos,3) and model._free(b.goal),"opening changed route valid same-stock native contact")
		check(b.path.size()<=a.path.size()+model.PLAN_EXTRA,"opening extra route within exact R50 bounded slack")
		var previous:Vector2i=b.pos
		for cell:Vector2i in b.path:
			check(absi(cell.x-previous.x)+absi(cell.y-previous.y)==1 and model._free(cell) and model._visible(b.seat,cell),"opening changed route follows visible legal cardinal native steps")
			previous=cell
		check(previous==b.goal,"opening changed route actually ends on accepted native contact")
		initial_route_changes.append({"id":id,"seat":b.seat,"before":_actor_trace(old,id),"after":_actor_trace(model,id)})
	for seat:int in 4:
		check(old.bank(seat)==model.bank(seat),"same opening bank")
		var primary_food:Array=[]
		for id:int in model.players[seat].worker_ids:
			var b:Dictionary=model.people[id]
			if b.job==model.players[seat].stocks[0]:primary_food.append(b.goal)
		check(primary_food.size()==2 and primary_food[0]!=primary_food[1],"actual two primary food workers receive distinct initial native contacts")
	check(not initial_route_changes.is_empty(),"actual R50 route planning changed a native path before tick1")
	var old_at_13:=false
	var new_at_13:=false
	var pair_overlap:=false
	var candidate_overlap_count:=0
	var examples:Array=[]
	var early:Array=[]
	var early_events:Array=[]
	model.traffic_trace_enabled=true
	for tick:int in range(1,601):
		var old_before:Array=_seat_trace(old) if tick<=20 else []
		var new_before:Array=_seat_trace(model) if tick<=20 else []
		old.advance_ticks(1);model.advance_ticks(1)
		if tick<=20:
			early.append({"tick":tick,"old_before":old_before,"old_after":_seat_trace(old),"candidate_before":new_before,"candidate_after":_seat_trace(model),"old_pair_overlap":_pair(old),"candidate_pair_overlap":_pair(model)})
			pair_overlap=pair_overlap or _pair(model)
		if tick==20:
			early_events=model.traffic_events.duplicate(true)
			model.traffic_trace_enabled=false
		if tick==13:old_at_13=_pair(old);new_at_13=_pair(model)
		var overlaps:Array=_owned_overlaps(model)
		candidate_overlap_count+=overlaps.size()
		for row:Dictionary in overlaps:
			if examples.size()<20:examples.append(row)
		for id:int in model.people:
			var a:Dictionary=model.people[id]
			check(a.hp<=0.0 or model._free(a.pos),"actual actor legal native cell tick "+str(tick))
	# The failed R48 gates are retained, now with native route/reservation
	# trace, broader owned overlap accounting and economic progress guard.
	check(old_at_13,"exact baseline tick13 pair overlaps")
	check(not new_at_13,"candidate avoids actual pair at tick13")
	check(not pair_overlap,"candidate avoids pair across first20 ticks")
	check(candidate_overlap_count==0,"zero actual same-seat overlaps in 600 ticks")
	var deposits:Array=[]
	for seat:int in 4:
		var prior:Array=old.players[seat].deposited.duplicate()
		var after:Array=model.players[seat].deposited.duplicate()
		deposits.append({"seat":seat,"baseline":prior,"candidate":after,"old_bank":old.bank(seat),"new_bank":model.bank(seat)})
		for kind:int in 3:
			if prior[kind]>0:check(after[kind]>=ceilf(float(prior[kind])*0.70),"retain at least 70% opening 600-tick deposits by seat and stock kind")
	var paid:Dictionary={}
	# Still emit full early diagnostics on a failed candidate, instead of
	# retrying or silently changing assertions. Only extend paid route if
	# all real opening gates passed.
	if failures.is_empty():paid=_paid_path(model)
	print(JSON.stringify({"baseline_overlap_tick13":old_at_13,"candidate_overlap_tick13":new_at_13,"candidate_pair_overlap_opening":pair_overlap,"candidate_owned_overlap_count":candidate_overlap_count,"candidate_owned_overlap_examples":examples,"native_first20_routes":early,"native_first20_step_events":early_events,"native_traffic_mode_counters":model.traffic_counts,"initial_route_changes":initial_route_changes,"throughput_phase_resource_counters":model.throughput_counts,"throughput_route_plans":model.throughput_plans,"throughput_hold_samples":model.throughput_hold_samples,"deposits":deposits,"paid_path":paid,"failures":failures}))
	quit(0 if failures.is_empty() else 1)
