extends SceneTree
const Old=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const Candidate=preload("res://frontier_r48_timber_worker_spacing_candidate.gd")
var failures:Array[String]=[]
func check(ok:bool,label:String):
	if not ok:failures.append(label)
func _setup_old(m)->bool:
	return m.setup(4,"grand_estates_realm","stronghold","belt","plain",m.VALLEY_COMPACT_HALL_COMBAT,0,m.OPEN_MODEL_PROFILE,m.OPEN_MODEL_IDS[4])
func _pair(m)->bool:
	return m.people[1].hp>0. and m.people[3].hp>0. and m.people[1].pos==m.people[3].pos
func _initialize():
	var old=Old.new()
	var next=Candidate.new()
	check(_setup_old(old),"exact V17 model baseline")
	check(next.setup_candidate() and next.spacing_scope(),"exact candidate setup")
	if not failures.is_empty():print(failures);quit(1);return
	check(old.map.mirror_layout_id==next.map.mirror_layout_id,"same geometry")
	check(old.players.size()==next.players.size(),"same seats")
	for id:int in old.people:
		check(old.people[id].pos==next.people[id].pos,"same initial native cell "+str(id))
		check(old.people[id].job==next.people[id].job,"same assigned job "+str(id))
	for seat:int in 4:check(old.players[seat].bank==next.players[seat].bank,"same opening budget")
	var old_overlap:=false
	var new_overlap:=false
	var old_at_13:=false
	var new_at_13:=false
	for tick:int in range(1,601):
		old.advance_ticks(1)
		next.advance_ticks(1)
		if tick<=20:
			old_overlap=old_overlap or _pair(old)
			new_overlap=new_overlap or _pair(next)
		if tick==13:old_at_13=_pair(old);new_at_13=_pair(next)
		for id:int in next.people:
			var a:Dictionary=next.people[id]
			check(a.hp<=0 or next._free(a.pos),"actor remains on actual legal cell tick %d actor %d"%[tick,id])
	# The same native R45 overlap must be reproduced before claiming success.
	# Receipt is visible authority but this no-controller fixture may differ;
	# if so the candidate remains HOLD until reproducing real controller.
	check(old_at_13,"reproduce actual tick 13 worker 1/3 overlap")
	check(not new_at_13,"avoid actual tick 13 worker 1/3 overlap")
	check(not new_overlap,"avoid this opening pair collision through tick20")
	for seat:int in 4:
		for kind:int in 3:
			check(next.players[seat].deposited[kind]>0 if old.players[seat].deposited[kind]>0 else true,"same stock categories retain progress")
	# Check exact paid resource consumption after automatic route progression;
	# cannot qualify historic economy/session checkpoint with this new identity.
	print(JSON.stringify({"old_overlap":old_overlap,"new_overlap":new_overlap,"old_at_13":old_at_13,"new_at_13":new_at_13,"failures":failures,"old_banks":old.players.map(func(p):return p.bank),"candidate_banks":next.players.map(func(p):return p.bank)}))
	quit(0 if failures.is_empty() else 1)
