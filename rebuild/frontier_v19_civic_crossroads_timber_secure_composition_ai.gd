extends "res://frontier_v18_civic_crossroads_timber_home_recall_ai.gd"
## An already-paid castle force with five spears, all visible secure flags,
## and a legitimate physical supply guard may complete its missing ordinary
## ranged role. No actual claim remains, so the old claim reserve is not
## required for this one bow. Normal combat readiness is unchanged.
const SECURE_COMPOSITION_POLICY:="timber_all_flags_secure_mixed_force_v1"
var secure_composition_receipts:Array=[] # observation only; never decision input
func _economy(seat:int,p:Dictionary)->void:
	var g=match_state
	var before:Array=g.bank(seat)
	super._economy(seat,p)
	if not _selected(seat) or p.age!=3 or _home_enemy(seat,p) or before!=g.bank(seat):return
	if satellite_expeditions.has(seat) or retained_guards.has(seat):return
	if budget.has(seat) and budget[seat]!=[0,0,0]:return
	var army:Array=[]
	for id:int in p.troop_ids:
		var a:Dictionary=g.people[id]
		if a.hp>0:army.append(a)
	if army.size()<5 or army.size()>=9 or army.any(func(a):return a.kind!="spear" or a.mode!="idle"):return
	var plan:Dictionary=supply[seat]
	var flag:int=plan.flag
	var guard:int=plan.guard
	if not _flag_secure(seat,flag) or not army.any(func(a):return a.id==guard):return
	var guard_distance:int=g.map.distance(g.people[guard].pos-g.outposts[flag].pos)
	if guard_distance>4:return
	var secure_flags:Array=[]
	for j:int in g.outposts.size():
		# _flag_secure itself requires actual current sight, allied ownership
		# and absence of visible opposing military in its safety collar.
		if not _flag_secure(seat,j):return
		secure_flags.append(j)
	if secure_flags.is_empty() or _public_flag(seat,army[0].pos,army.size())>=0:return
	var barracks:int=_owned_facility(seat,"barracks")
	if barracks<0:return
	var site:Dictionary=g.sites[barracks]
	if site.owner!=seat or site.kind!="barracks" or not site.done or site.get("hp",0.)<=0. or not site.queue.is_empty() or not g._visible(seat,site.pos):return
	var field:int=army.size()
	var reserve:Dictionary=_reserve_need(seat,p,field,_farm(p),g.siege_workshop(seat))
	if reserve.kind!="":return
	var fee:Array=g.unit_spec("bow").cost
	var claim:Array=MatchState.CLAIM_PRICE
	# Physical fee must be affordable, and the only old failure is the
	# now-obsolete claim margin. No changed fee, fake unit or queue access.
	if not _afford(p,fee) or _afford(p,fee,claim):return
	if before[1]>=fee[1]+claim[1] or before[0]<fee[0]+claim[0] or before[2]<fee[2]+claim[2]:return
	if not g.train(seat,barracks,"bow"):return
	_record(seat,"train",barracks)
	if secure_composition_receipts.size()>=256:secure_composition_receipts.pop_front()
	secure_composition_receipts.append({"tick":g.ticks,"seat":seat,"site":barracks,"before":before,"after":g.bank(seat),"fee":fee.duplicate(),"claim_reserve":claim.duplicate(),"guard":guard,"guard_distance":guard_distance,"flag":flag,"all_visible_secure_flags":secure_flags,"actual_force_ids":army.map(func(a):return a.id),"actual_force_count":field,"actual_all_spear":true,"actual_queue":site.queue.duplicate(true)})
