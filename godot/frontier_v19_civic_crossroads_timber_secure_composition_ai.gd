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

# Exact 1v1 bot's already admitted native keep pressure can choose the
# same physical attack contact for every spear or bow. Reuse the native
# bounded current-visible frontage helper while they are still approaching.
# No new target, pursuit rule, damage, range, cooldown, actor, fee or fog.
var duel_frontage_receipts:Array=[] # observational only
func _castle_pressure(seat:int,army:Array):
	super._castle_pressure(seat,army)
	var g=match_state
	if not _selected(seat) or seat==human_seat or g.get_script()!=TimberMatch or g.players.size()!=2 or g.open_identity!=TimberMatch.OPEN_MODEL_IDS[2] or army.size()<2:return
	var candidates:Array=[]
	for t:Dictionary in army:
		if t.hp<=0. or t.seat!=seat or t.mode!="attack" or t.attack.get("kind","")!="keep":continue
		var target:Dictionary=g._target("keep",t.attack.id)
		if target.is_empty() or target.owner==seat or not g._visible(seat,target.pos):continue
		# Already legally striking: do not interrupt a paid/committed hit.
		if g._attack_in_range("keep",target,g.unit_spec(t.kind),t.pos):continue
		candidates.append(t)
	if candidates.is_empty():return
	candidates.sort_custom(func(a:Dictionary,b:Dictionary):return a.id<b.id)
	var known:Dictionary=g._repair_visible_cells(seat)
	var work:Dictionary={"left":1600}
	var shown:Callable=func(c):return known.has(c) and g._visible(seat,c)
	for t:Dictionary in candidates:
		if work.left<=0:break
		var target:Dictionary=g._target("keep",t.attack.id)
		var spec:Dictionary=g.unit_spec(t.kind)
		var old_goal:Vector2i=t.goal
		var route:Dictionary=g._r351_assault_alt(t,target,"keep",spec,shown,known,work)
		if route.is_empty() or route.goal==old_goal:continue
		if not g._keep_path(t,route,false):continue
		if duel_frontage_receipts.size()>=128:duel_frontage_receipts.pop_front()
		duel_frontage_receipts.append({"tick":g.ticks,"id":t.id,"old_goal":old_goal,"new_goal":t.goal,"target":t.attack.id,"remaining":t.path.size()})
