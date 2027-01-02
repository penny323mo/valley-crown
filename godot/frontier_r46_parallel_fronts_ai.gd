extends "res://frontier_v36_civic_crossroads_food_access_ai.gd"
## Exact current six-player model only. Native prices, orders, fog, route
## allocation and inherited civic / combat decisions remain authoritative.
const ParallelModel=preload("res://frontier_v45_civic_parallel_fronts_match_candidate.gd")
const ParallelGrowth=preload("res://frontier_r135_parallel_growth.gd")
var parallel_growth=ParallelGrowth.new()
func _lab_model(g)->bool:
	return g!=null and g.get_script()==ParallelModel and g.players.size()==6 and g.parallel_identity_matches() and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()

# Both canonical R102 and balanced axial R218 use authored reflected rows,
# not the inherited ring. Both have base_ring=0, so the legacy helper
# resolves every keep to (0,0);
# its scout points also cluster in the centre. Return only STATIC public
# scenario anchors from the authenticated map. Inherited visibility checks
# must still reveal the actual keep before reading its live health or issuing
# an attack; native order_move remains the sole legal path authority.
# Canonical R102 has seven genuine finite fields at central flag 0.
# The original roster controller's center exclusion was correct for its
# different maps. Admit this exact R102 center through the same live
# owned, visible, uncontested, physical-guard and native gather gates;
# all historical layouts (including R218) retain prior behavior.
func _satellite_first_flag()->int:
	var g=match_state
	if _lab_model(g) and not g.r218_identity() and g.open_identity==ParallelModel.PARALLEL_MODEL_ID and g.map.get_script()==ParallelModel.ParallelMap and g.map.mirror_layout_id==ParallelModel.ParallelMap.CANDIDATE_ID and g.map.hex and g.map.width==337 and g.map.radius==168:
		return 0
	return super._satellite_first_flag()

# Center's world vector is zero, so the historical radial scout
# cannot take even one step there. Use one deterministic public map
# compass heading, independent of any hidden resource position. The
# same existing current-visible free-neighbour and visible-danger
# bounds apply; no scouting from knowledge of live hidden stock.
func _outward_step(seat:int,a:Dictionary,flag:int)->Vector2i:
	if flag!=0 or _satellite_first_flag()!=0:return super._outward_step(seat,a,flag)
	var g=match_state
	var origin:Vector2i=g.outposts[flag].pos
	var heading:Vector2=g.map.world_position(Vector2i(0,-1),1.).normalized()
	var old:Vector2=g.map.world_position(a.pos-origin,1.)
	var choices:Array=[]
	for d:Vector2i in g.map.HEX_DIRS:
		var q:Vector2i=a.pos+d
		if not g._visible(seat,q) or not g._free(q) or g.map.distance(q-origin)>SURVEY_LIMIT or _visible_military(seat,q,5)>0:continue
		var rel:Vector2=g.map.world_position(q-origin,1.)
		if rel.dot(heading)<=old.dot(heading)+.01:continue
		choices.append({"cell":q,"score":rel.dot(heading)-1.5*absf(rel.cross(heading))})
	choices.sort_custom(func(x,y):return x.score>y.score if not is_equal_approx(x.score,y.score) else _canonical_less(seat,x.cell,y.cell,origin))
	if choices.is_empty():return a.pos
	# A single straight current-visible corridor has a unique shortest
	# axial path. Extend at most three cells in that SAME direction,
	# keeping every cell visible/free and clear of visible danger.
	# This lets the existing strict 130-tick paid second-haul policy
	# complete its prospect without extending its guard/deadline.
	var next:Vector2i=choices[0].cell
	var direction:Vector2i=next-a.pos
	for i:int in range(2,4):
		var q:Vector2i=a.pos+direction*i
		if not g._visible(seat,q) or not g._free(q) or g.map.distance(q-origin)>SURVEY_LIMIT or _visible_military(seat,q,5)>0:break
		next=q
	return next

func _r284_authored_assault_scope(i:int)->bool:
	var g=match_state
	return i>=0 and i<6 and _lab_model(g) and (g.r218_identity() or g.large_identity() or (g.open_identity==ParallelModel.PARALLEL_MODEL_ID and g.map.mirror_layout_id==ParallelModel.ParallelMap.CANDIDATE_ID and g.map.base_ring==0 and g.map.hex and g.map.width==337 and g.map.radius==168)) and g.map.get_script()==ParallelModel.ParallelMap and g.map.seats.size()==6 and g.map.home_muster_cells.size()==6

func _known_keep_cell(i:int)->Vector2i:
	if not _r284_authored_assault_scope(i):return super._known_keep_cell(i)
	var row:Dictionary=match_state.map.seats[i]
	return row.keep

func _public_sector(i:int,offset:int=0)->Vector2i:
	if not _r284_authored_assault_scope(i):return super._public_sector(i,offset)
	var map=match_state.map
	var row:Dictionary=map.seats[i]
	var entry:Vector2i=row.entry
	# Existing callers try offsets 0,+2,-2. The authentic three-cell
	# muster drive uses local shoulders +/-1. Mirror via seat_local,
	# never rotate a hidden target, inspect live blockers or guess a route.
	var anchor:Vector2i=entry+map.seat_local(Vector2i(-1,clampi(offset,-1,1)),i)
	return anchor if anchor in map.home_muster_cells[i] else entry

# Native R102 ordinary expansion can meet a numerically stronger visible
# opposing group. Reuse the already-qualified 4P bounded tactical reform
# (no new military rules). Keep the ordinary opening and protected
# expedition/supply guards, home defence and castle decisions superior.
const R102TacticalReform=preload("res://frontier_r66_tactical_regroup.gd")
var r102_tactical_reform
var r102_reform_visited:Dictionary={}
func _init(state,human:int=0,seed_value:int=1):
	super(state,human,seed_value)
	r102_tactical_reform=R102TacticalReform.new(state)
	if _r478_native_scope():state.infantry_visual_action_committed.connect(_r478_observe_actual_keep_hit)

var r102_local_siege_orders:Dictionary={}
var r102_local_siege_visited:Dictionary={}
func _play(seat:int)->void:
	r102_local_siege_visited.erase(seat)
	r448_home_preserve.erase(seat)
	if r102_tactical_reform!=null and _selected(seat) and _satellite_first_flag()==0 and _home_enemy(seat,match_state.players[seat]) and _r448_pursued_homeward(seat).is_empty():
		r102_tactical_reform.cancel(seat)
	r102_reform_visited.erase(seat)
	super._play(seat)
	r448_home_preserve.erase(seat)
	if r102_tactical_reform!=null and not r102_reform_visited.has(seat):
		r102_tactical_reform.cancel(seat)
	if not r102_local_siege_visited.has(seat):_r102_stop_local_siege(seat)

# Real local counterforce for an ongoing multi-unit raid. The inherited
# home_guard excludes only one soldier from all later doctrine branches;
# beyond the nine-cell self-defense radius other nearby paid troops can
# otherwise march toward a distant flag while two enemies hit our keep.
# No saved state, remote recall, injected strength, new fee or hidden map.
func _r102_home_counterforce(seat:int,army:Array)->Array:
	var g=match_state
	if army.is_empty() or not _selected(seat) or _satellite_first_flag()!=0:return army
	var p:Dictionary=g.players[seat]
	if not _home_enemy(seat,p):return army
	var clusters:Dictionary={}
	for e:Dictionary in g.r435_exposed_people():
		if not g._visible(seat,e.pos) or e.hp<=0. or e.kind=="worker" or not g._live(e.seat) or g.allied(seat,e.seat) or e.mode!="attack":continue
		var kind:String=e.attack.get("kind","");var id:int=e.attack.get("id",-1)
		if kind=="keep":
			if id!=seat:continue
		elif kind=="facility":
			if id<0 or id>=g.sites.size():continue
			var site:Dictionary=g.sites[id]
			if site.owner!=seat or site.hp<=0. or not site.done or not g._visible(seat,site.pos) or not g.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)).all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):continue
		else:continue
		var target:Dictionary=g._target(kind,id)
		if target.is_empty() or not g._visible(seat,target.pos) or not g._attack_in_range(kind,target,g.unit_spec(e.kind),e.pos):continue
		var key:String=kind+":"+str(id)
		if not clusters.has(key):clusters[key]={"kind":kind,"id":id,"at":target.pos,"enemies":[]}
		clusters[key].enemies.append(e)
	var active:Array=clusters.values().filter(func(q):return q.enemies.size()>=2)
	if active.is_empty():return army
	active.sort_custom(func(a,b):
		if a.enemies.size()!=b.enemies.size():return a.enemies.size()>b.enemies.size()
		if a.kind!=b.kind:return a.kind=="keep"
		return a.id<b.id)
	var raid:Dictionary=active[0]
	var assigned:Dictionary={};var held:Dictionary={}
	# Existing home_guard may be absent from `army`; its real local attack
	# is still counted. Never cancel a lawful existing counterattack.
	for id:int in p.troop_ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0. or a.kind not in ["spear","bow","horse","armour"] or not g._visible(seat,a.pos) or g.map.distance(a.pos-raid.at)>18 or a.mode!="attack" or a.attack.get("kind","")!="unit":continue
		var foe:int=a.attack.get("id",-1)
		if not raid.enemies.any(func(e):return e.id==foe):continue
		assigned[foe]=int(assigned.get(foe,0))+1;held[id]=true
	var protected:Array=_r165_guard_ids(seat)
	var supply_id:int=int(supply[seat].guard)
	var retained_id:int=int(retained_guards.get(seat,{}).get("guard",-1))
	var ready:Array=army.filter(func(a):return a.seat==seat and a.kind in ["spear","bow","horse","armour"] and a.hp>=.5*float(g.unit_spec(a.kind).hp) and a.mode in ["idle","move"] and not protected.has(a.id) and a.id!=supply_id and a.id!=retained_id and not counter_active.has(a.id) and g._visible(seat,a.pos) and g.map.distance(a.pos-raid.at)<=18)
	# Match a real uncovered attacker, never overcommit to a tiny raid.
	# At most two new responders and four native route attempts per beat.
	var moves:=0;var attempts:=0
	while moves<2 and attempts<4 and held.size()<mini(3,raid.enemies.size()):
		var choices:Array=[]
		for a:Dictionary in ready:
			for e:Dictionary in raid.enemies:
				if assigned.has(e.id):continue
				var d:int=g.map.distance(a.pos-e.pos)
				if d<=18:choices.append({"actor":a,"enemy":e,"d":d})
		choices.sort_custom(func(a,b):return a.d<b.d if a.d!=b.d else (a.actor.id<b.actor.id if a.actor.id!=b.actor.id else a.enemy.id<b.enemy.id))
		if choices.is_empty():break
		var sent:=false
		for row:Dictionary in choices:
			if attempts>=4:break
			attempts+=1
			if not g.attack(seat,row.actor.id,"unit",row.enemy.id):continue
			assigned[row.enemy.id]=1;held[row.actor.id]=true;ready.erase(row.actor);moves+=1
			_op_record(seat,"r102_home_counterforce",row.enemy.id,row.actor.id)
			sent=true;break
		if not sent:break
	return army.filter(func(a):return not held.has(a.id))

# R446: the actual Realm casualty muster used to call _threat_order
# before moving home; a lone/two-person survivor could retain a losing
# attack and never enter the existing local tactical reform. Keep every
# inherited priority and reuse the real visible-disadvantage, safe
# rally, bounded route, timeout and quiet release policy. No new combat
# rule, army minimum for attack, paid queue, free HP, or hidden scouting.
var r446_muster_receipts:Array=[] # observation only
func _r446_muster_order(seat:int,action:String,target:int,actor:int):
	_op_record(seat,action,target,actor)
	var g=match_state
	var unit:Dictionary=g.people[actor]
	var plan:Dictionary=r102_tactical_reform.plans.get(seat,{})
	if r446_muster_receipts.size()>=256:r446_muster_receipts.pop_front()
	r446_muster_receipts.append({"tick":g.ticks,"seat":seat,"actor":actor,"action":action,"target":target,"role":unit.kind,"hp":unit.hp,"pos":unit.pos,"goal":unit.goal,"mode":unit.mode,"started":plan.get("started",-1),"rally":plan.get("at",Vector2i.ZERO),"historical_losses":g.players[seat].troop_ids.filter(func(id):return g.people[id].hp<=0.)})

# R448: during a real short final home rally, crossing the old home
# enemy entry radius must not pull pursued, outnumbered survivors BACK
# into the pursuers when a distinct actual home defender can engage.
# Only protect existing native moves, never send another retreat order.
# Real visible threats to the keep/facility/workers/other units remain
# immediate original authority, including threats not yet in attack range.
var r448_home_preserve:Dictionary={} # ephemeral single decision, never persisted
var r448_home_route_receipts:Array=[] # observations only
func _r448_pursued_homeward(seat:int)->Array:
	var g=match_state
	if get_script().resource_path!="res://frontier_r46_parallel_fronts_ai.gd" or not _selected(seat) or _satellite_first_flag()!=0 or not _lab_model(g) or g.r218_identity() or g.large_identity() or r102_tactical_reform==null:return []
	var p:Dictionary=g.players[seat]
	if not _home_enemy(seat,p) or not _r102_threatened_home_facility(seat,p).is_empty() or satellite_expeditions.has(seat) or retained_guards.has(seat):return []
	var plan:Dictionary=r102_tactical_reform.plans.get(seat,{})
	if plan.is_empty() or plan.flag!=-1 or plan.at!=p.entry or g.ticks-plan.started>=r102_tactical_reform.REGROUP_LIMIT:return []
	var live:Array=p.troop_ids.filter(func(id):return g.people[id].hp>0.)
	if live.size()>=5:return [] # no interference with mature castle doctrine
	var enemies:Array=r102_tactical_reform._contacts(seat)
	if not r102_tactical_reform._rally_valid(seat,plan,enemies):return []
	var routed:Array=[]
	var protected:Array=_r165_guard_ids(seat)
	for id:int in live:
		if not plan.slots.has(id) or id in protected or counter_active.has(id):continue
		var actor:Dictionary=g.people[id]
		var slot:Vector2i=plan.slots[id]
		if actor.kind not in ["spear","bow","horse","armour"] or actor.mode!="move" or actor.goal!=slot or actor.pos==slot or not g._visible(seat,actor.pos):continue
		if g.map.distance(actor.pos-p.entry)>18 or actor.path.size()-actor.cursor>18 or actor.cursor>=actor.path.size() or g.map.distance(slot-p.entry)>r102_tactical_reform.REFORM_RADIUS:continue
		if not r102_tactical_reform._safe_slot(seat,slot,enemies):continue
		routed.append(id)
	if routed.is_empty():return []
	# All visible armed contacts in the original home radius must be
	# pursuing these exact routed actors, not merely moving toward home.
	# Any actual critical structure attack or armed threat in native range
	# of an owned home facility yields to the original immediate defense.
	var pursued:Array=[]
	var local_pursuit:bool=false
	var keep_target:Dictionary=g._target("keep",seat)
	for enemy:Dictionary in enemies:
		var at_home:bool=g.map.distance(enemy.pos-p.entry)<=14
		var action:Dictionary=enemy.attack
		if not keep_target.is_empty() and g._visible(seat,keep_target.pos) and g._attack_in_range("keep",keep_target,g.unit_spec(enemy.kind),enemy.pos):return []
		if enemy.mode=="attack" and action.get("kind","")=="keep" and action.get("id",-1)==seat:return []
		if enemy.mode=="attack" and action.get("kind","")=="facility":
			var site_target:int=action.get("id",-1)
			if site_target>=0 and site_target<g.sites.size():
				var site:Dictionary=g.sites[site_target]
				if g._visible(seat,site.pos) and site.owner==seat and site.hp>0.:return []
		if enemy.mode=="attack" and action.get("kind","")=="unit":
			var unit_target:int=action.get("id",-1)
			if unit_target in routed:
				if unit_target not in pursued:pursued.append(unit_target)
				if at_home:local_pursuit=true
				continue
			if unit_target in p.worker_ids:
				var victim:Dictionary=g.people[unit_target]
				if victim.hp>0. and g.home_survey[seat].has(victim.pos):return []
		if at_home:return []
	if pursued.is_empty() or not local_pursuit:return []
	# Protect only the already routed actors actually being pursued.
	# A distinct healthy local ordinary defender must still be available.
	for id:int in live:
		if id in pursued or id in protected or counter_active.has(id):continue
		var actor:Dictionary=g.people[id]
		if actor.kind not in ["spear","bow","horse","armour"] or actor.hp<.5*float(g.unit_spec(actor.kind).hp) or not g._visible(seat,actor.pos) or g.map.distance(actor.pos-p.entry)>18:continue
		if actor.mode in ["idle","move"] or (actor.mode=="attack" and actor.attack.get("kind","")=="unit" and enemies.any(func(e):return e.id==actor.attack.get("id",-1) and g.map.distance(e.pos-p.entry)<=14)):
			return pursued
	return []

func _r448_hold_routes(seat:int,army:Array)->Array:
	var row:Dictionary=r448_home_preserve.get(seat,{})
	if row.is_empty():return army
	var current:Array=_r448_pursued_homeward(seat)
	var g=match_state
	var defender:Dictionary=g.people.get(row.defender,{})
	if current.is_empty() or not row.actors.all(func(id):return id in current) or defender.is_empty() or defender.hp<=0. or defender.mode!="attack" or defender.attack.get("kind","")!="unit" or defender.attack.get("id",-1)!=row.target:
		r448_home_preserve.erase(seat)
		r102_tactical_reform.cancel(seat)
		return army
	var actor_rows:Array=[]
	for t:Dictionary in army:
		if t.id not in row.actors:continue
		actor_rows.append({"actor":t.id,"hp":t.hp,"pos":t.pos,"goal":t.goal,"mode":t.mode,"remaining":t.path.size()-t.cursor})
	if actor_rows.is_empty():return army
	r102_reform_visited[seat]=true
	if r448_home_route_receipts.size()>=256:r448_home_route_receipts.pop_front()
	r448_home_route_receipts.append({"tick":g.ticks,"seat":seat,"actors":actor_rows,"defender":row.defender,"target":row.target,"plan_started":r102_tactical_reform.plans[seat].started,"keep_hp":g.players[seat].hp})
	return army.filter(func(t):return t.id not in row.actors)

func _muster(seat:int,army:Array):
	if r448_home_preserve.has(seat):
		var remaining:Array=_r448_hold_routes(seat,army)
		if remaining.size()<army.size():
			if not remaining.is_empty():super._muster(seat,remaining)
			return
	var g=match_state
	if get_script().resource_path=="res://frontier_r46_parallel_fronts_ai.gd" and _selected(seat) and _satellite_first_flag()==0 and _lab_model(g) and not g.r218_identity() and not g.large_identity() and r102_tactical_reform!=null and army.size()>0 and army.size()<3:
		var p:Dictionary=g.players[seat]
		var casualties:Array=p.troop_ids.filter(func(id):return g.people[id].hp<=0.)
		# Realm already chose casualty muster after native _defend_home.
		# Never steal a home/facility defender, retained guard, active
		# expedition, or reserved supply guard from its existing priority.
		if not casualties.is_empty() and not _home_enemy(seat,p) and _r102_threatened_home_facility(seat,p).is_empty() and not satellite_expeditions.has(seat) and not retained_guards.has(seat):
			var guard:int=int(supply[seat].guard)
			var mobile:Array=army.filter(func(t):return t.seat==seat and t.hp>0. and t.kind in ["spear","bow","horse","armour"] and t.id!=guard and not counter_active.has(t.id) and g._visible(seat,t.pos))
			# Do not shrink away a protected member or impact a crew route:
			# this optional policy applies only to the full unreserved muster.
			if mobile.size()==army.size():
				r102_reform_visited[seat]=true
				if r102_tactical_reform.tick(seat,mobile,Callable(self,"_r446_muster_order"),true):return
	super._muster(seat,army)

func _expand(seat:int,army:Array):
	if r448_home_preserve.has(seat):
		army=_r448_hold_routes(seat,army)
		if army.is_empty():return
	if _selected(seat) and _satellite_first_flag()==0:
		army=_r102_home_counterforce(seat,army)
		if army.is_empty():return
	if _selected(seat) and _satellite_first_flag()==0 and match_state.ticks>=340 and match_state.players[seat].troop_ids.size()>2 and not _home_enemy(seat,match_state.players[seat]) and r102_tactical_reform!=null:
		r102_reform_visited[seat]=true
		var protected_guard:int=int(retained_guards.get(seat,{}).get("guard",-1))
		var supply_guard:int=int(supply[seat].guard)
		var mobile:Array=army.filter(func(t):return t.hp>0. and t.seat==seat and t.kind!="worker" and t.id!=protected_guard and t.id!=supply_guard)
		if r102_tactical_reform.tick(seat,mobile,Callable(self,"_op_record")):return
	super._expand(seat,army)

# Exact R102 local production-hall opportunity. No visible keep or
# watchtower priority is displaced. An actual paid siege crew already
# stationary in native range and with a physically safe mixed escort
# may attack a fully current-visible completed hostile production hall
# rather than chase its unarmed builder or scout past it. This branch
# never issues a new movement path, reads hidden hall state, or changes
# native combat/fees. Stop ONLY our exact order if this local gate closes.
func _r102_stop_local_siege(seat:int):
	if not r102_local_siege_orders.has(seat):return
	var g=match_state
	var row:Dictionary=r102_local_siege_orders[seat]
	var a:Dictionary=g._actor(seat,int(row.crew))
	if a.is_empty() or a.mode!="attack" or a.attack.get("kind","")!="facility" or a.attack.get("id",-1)!=row.site or _stop_counter(seat,a):
		r102_local_siege_orders.erase(seat)

func _r102_local_siege(seat:int,army:Array)->bool:
	var g=match_state
	if army.is_empty() or not _selected(seat) or _satellite_first_flag()!=0 or g.players[seat].age!=3 or _home_enemy(seat,g.players[seat]):return false
	if _visible_keep(seat,army[0].pos)>=0:return false
	var supply_row:Dictionary=supply[seat]
	var flag:int=int(supply_row.flag)
	if not _flag_secure(seat,flag) or not _guard_actor(seat,flag,int(supply_row.guard)):return false
	if satellite_expeditions.has(seat) or retained_guards.has(seat):return false
	for a:Dictionary in army:
		if counter_active.has(a.id):return false
	var old:Dictionary=r102_local_siege_orders.get(seat,{})
	for crew:Dictionary in army:
		if crew.seat!=seat or crew.kind!="siege_crew" or crew.hp<=0. or not g._visible(seat,crew.pos) or _visible_tower(seat,crew)>=0 or _visible_military(seat,crew.pos,8)>0:continue
		if not old.is_empty() and old.crew!=crew.id:continue
		if crew.mode!="idle" and not (not old.is_empty() and crew.mode=="attack" and crew.attack.get("kind","")=="facility" and crew.attack.get("id",-1)==old.site and crew.goal==crew.pos):continue
		var escort:Array=army.filter(func(a):return a.id!=crew.id and a.id!=int(supply_row.guard))
		if not _mixed(_safe_escort(seat,crew,escort,crew.pos)):continue
		var best:int=-1;var distance:int=999
		for i:int in g.sites.size():
			var site:Dictionary=g.sites[i]
			if not g._visible(seat,site.pos):continue
			if not g._combat_hall(site.kind) or not site.done or site.hp<=0. or g.allied(seat,site.owner):continue
			if not g.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)).all(func(c):return g._visible(seat,c)):continue
			var target:Dictionary=g._target("facility",i)
			if target.is_empty() or not g._attack_in_range("facility",target,g.unit_spec(crew.kind),crew.pos):continue
			var rank:int=g.map.distance(crew.pos-site.pos)
			if rank<distance or (rank==distance and i<best):best=i;distance=rank
		if best<0:continue
		if not old.is_empty() and best!=int(old.site):continue
		if crew.mode=="attack":
			r102_local_siege_visited[seat]=true;return true
		if not g.attack(seat,crew.id,"facility",best):continue
		if crew.goal!=crew.pos:
			_stop_counter(seat,crew);return false
		r102_local_siege_orders[seat]={"crew":crew.id,"site":best}
		r102_local_siege_visited[seat]=true
		_op_record(seat,"r102_local_paid_hall_siege",best,crew.id)
		return true
	return false

func _castle_pressure(seat:int,army:Array):
	if _selected(seat) and _satellite_first_flag()==0:
		army=_r102_home_counterforce(seat,army)
		if army.is_empty():return
	if _r102_local_siege(seat,army):return
	_r102_stop_local_siege(seat)
	if _r478_continue_public_scout(seat,army):return
	super._castle_pressure(seat,army)
	if _r478_divert_remote_assault(seat,army):return
	_r470_native_keep_frontage(seat,army)

# Unlike ordinary attack selection, siege retreat means immediate
# military danger. Native worker actors cannot attack. A currently
# visible worker alone must not abandon a legitimate keep assault.
# Keep all historical modes and the same two-cell radius.
func _crew_immediate_danger(seat:int,t:Dictionary)->bool:
	if not _selected(seat) or _satellite_first_flag()!=0:return super._crew_immediate_danger(seat,t)
	return _visible_military(seat,t.pos,2)>0

# The same immediate military-only danger rule also applies to an
# active watchtower counter escort. A nearby harmless worker must not
# entice all three ordinary guards away from a paid siege crew and make
# the existing physical mixed-escort gate impossible. Preserve the
# native nearest/counter ordering for actual visible hostile military.
func _counter_escort_foe(seat:int,actor:Dictionary)->int:
	if not _selected(seat) or _satellite_first_flag()!=0:return super._counter_escort_foe(seat,actor)
	var chosen:int=super._counter_escort_foe(seat,actor)
	var g=match_state
	if chosen<0 or g.people[chosen].kind!="worker":return chosen
	var best:=INF
	var result:=-1
	for enemy:Dictionary in g.r435_exposed_people():
		if not g._visible(seat,enemy.pos) or enemy.hp<=0. or not g._live(enemy.seat) or g.allied(seat,enemy.seat) or enemy.kind=="worker":continue
		var distance:int=g.map.distance(enemy.pos-actor.pos)
		if distance>4:continue
		var rank:float=float(distance)
		if g.COUNTER.get(actor.kind,"")==enemy.kind or (actor.kind=="horse" and enemy.kind=="siege_crew"):rank-=2.
		if rank<best:best=rank;result=enemy.id
	return result

# Native R102 may legally build paid home facilities beyond the old
# entry-radius defence circle. Treat a CURRENT visible hostile military
# already in the real native attack range of such a facility as home
# danger too. Never infer a hidden enemy's order or health, and preserve
# the original entry-defence response whenever it already applies.
# Elimination retains actor records, but their seat can no longer issue
# orders or advance. Reuse the exact qualified R50 visible-contact rule
# in canonical R102 only; keep the historical R218 behavior unchanged.
func _r50_defeated_contact(a:Dictionary)->bool:
	if _satellite_first_flag()==0 and not match_state._live(int(a.seat)):return true
	return super._r50_defeated_contact(a)

func _r102_threatened_home_facility(seat:int,p:Dictionary)->Dictionary:
	var g=match_state
	var enemies:Array=[]
	for a:Dictionary in g.r435_exposed_people():
		if not g._visible(seat,a.pos):continue
		if a.hp>0. and a.kind!="worker" and not g.allied(seat,a.seat) and not _r50_defeated_contact(a):enemies.append(a)
	if enemies.is_empty():return {}
	var choice:Dictionary={}
	var best:=INF
	for i:int in g.sites.size():
		var s:Dictionary=g.sites[i]
		if s.owner!=seat or not s.done or s.hp<=0. or not g._visible(seat,s.pos):continue
		if not g.site_footprint(s.kind,s.pos,s.get("legacy_pad",false)).all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):continue
		var target:Dictionary=g._target("facility",i)
		if target.is_empty():continue
		for enemy:Dictionary in enemies:
			var spec:Dictionary=g.unit_spec(enemy.kind)
			if spec.is_empty() or not g._attack_in_range("facility",target,spec,enemy.pos):continue
			var rank:float=float(g.map.distance(enemy.pos-p.entry))
			if rank<best or (is_equal_approx(rank,best) and (choice.is_empty() or enemy.id<int(choice.enemy))):
				best=rank;choice={"site":i,"enemy":enemy.id,"at":s.pos}
	return choice

func _home_enemy(seat:int,p:Dictionary)->bool:
	if super._home_enemy(seat,p):return true
	if not _selected(seat) or _satellite_first_flag()!=0:return false
	return not _r102_threatened_home_facility(seat,p).is_empty()

# Shared team sight and local regroup already acknowledge living allies,
# but the ordinary home-defense selector did not yield a single free
# soldier to an allied keep actually being struck. Admit one bounded
# helper, never command the allied roster or empty our own home guard.
# The return value uses the existing home-defense exclusion from the
# mobile army; there is no new saved order, target memory or budget.
func _r102_ally_keep_support(seat:int,p:Dictionary,army:Array)->int:
	var g=match_state
	if not _selected(seat) or _satellite_first_flag()!=0 or _home_enemy(seat,p) or army.size()<4:return -1
	if satellite_expeditions.has(seat) or retained_guards.has(seat) or r102_tactical_reform.plans.has(seat) or not _r359_active_repairs(seat,p).is_empty():return -1
	var protected:Array=_r165_guard_ids(seat)
	var available:Array=army.filter(func(a):return a.seat==seat and a.kind in ["spear","bow","horse","armour"] and a.hp>=.65*float(g.unit_spec(a.kind).hp) and g._visible(seat,a.pos) and not counter_active.has(a.id))
	# Two real healthy ordinary troops must stay inside our original
	# entry defense radius. Neither is an eligible expedition helper.
	var home:Array=available.filter(func(a):return g.map.distance(a.pos-p.entry)<=14 and (a.mode=="idle" or (a.mode=="move" and g.map.distance(a.goal-p.entry)<=14)))
	if home.size()<2:return -1
	var helpers:Array=available.filter(func(a):return not home.any(func(h):return h.id==a.id) and not protected.has(a.id))
	if helpers.is_empty():return -1
	var enemies:Array=[]
	for a:Dictionary in g.r435_exposed_people():
		if not g._visible(seat,a.pos) or a.hp<=0. or a.kind=="worker" or not g._live(a.seat) or g.allied(seat,a.seat):continue
		enemies.append(a)
	if enemies.is_empty():return -1
	var choices:Array=[]
	for i:int in g.players.size():
		if i==seat or not g.allied(seat,i):continue
		var at:Vector2i=_known_keep_cell(i)
		if not g._visible(seat,at) or not g._live(i):continue
		var target:Dictionary=g._target("keep",i)
		if target.is_empty() or target.pos!=at:continue
		var attackers:Array=enemies.filter(func(a):return a.mode=="attack" and a.attack.get("kind","")=="keep" and a.attack.get("id",-1)==i and g._attack_in_range("keep",target,g.unit_spec(a.kind),a.pos))
		if attackers.is_empty():continue
		# Count genuinely visible third-party defenders in their real
		# physical collar, not teammates' plans or unseen reinforcement.
		var local:Array=[]
		for a:Dictionary in g.r435_exposed_people():
			if a.seat==seat or not g.allied(seat,a.seat) or not g._visible(seat,a.pos) or not g._live(a.seat) or a.kind not in ["spear","bow","horse","armour"] or a.hp<.4*float(g.unit_spec(a.kind).hp):continue
			if attackers.any(func(x):return g.map.distance(a.pos-x.pos)<=6):local.append(a)
		# A single free soldier can cover one missing defender, not
		# turn a known overwhelming attack into a suicidal response.
		if attackers.size()!=local.size()+1:continue
		if enemies.filter(func(a):return g.map.distance(a.pos-at)<=10).size()>local.size()+1:continue
		for a:Dictionary in helpers:
			for enemy:Dictionary in attackers:
				var distance:int=g.map.distance(a.pos-enemy.pos)
				if distance>12:continue
				if a.mode=="attack" and a.attack.get("kind","")=="unit" and a.attack.get("id",-1)==enemy.id:return a.id
				if a.mode!="idle":continue
				choices.append({"actor":a,"enemy":enemy,"distance":distance})
	choices.sort_custom(func(a,b):return a.distance<b.distance if a.distance!=b.distance else (a.actor.id<b.actor.id if a.actor.id!=b.actor.id else a.enemy.id<b.enemy.id))
	for row:Dictionary in choices.slice(0,3):
		# Native ordinary attack on an actually seen military unit;
		# don't calculate or command any unseen reinforcement route.
		if not g.attack(seat,row.actor.id,"unit",row.enemy.id):continue
		_op_record(seat,"r102_ally_keep_support",row.enemy.id,row.actor.id)
		return row.actor.id
	return -1

func _defend_home(seat:int,army:Array)->int:
	var pursued:Array=_r448_pursued_homeward(seat)
	if pursued.is_empty():return _r448_existing_defend_home(seat,army)
	var g=match_state
	var available:Array=army.filter(func(a):return a.id not in pursued)
	var defender:int=_r448_existing_defend_home(seat,available)
	# A free potential defender is not enough: require an ACTUAL original
	# native attack against a visible local pursuer. Otherwise immediately
	# return the full force to unchanged original defense.
	if defender>=0 and defender not in _r165_guard_ids(seat) and not counter_active.has(defender):
		var a:Dictionary=g.people[defender]
		var foe:int=int(a.attack.get("id",-1))
		if a.mode=="attack" and a.attack.get("kind","")=="unit" and g.people.has(foe):
			var e:Dictionary=g.people[foe]
			if e.hp>0. and not g.allied(seat,e.seat) and g._visible(seat,e.pos) and g.map.distance(e.pos-g.players[seat].entry)<=14 and e.mode=="attack" and e.attack.get("kind","")=="unit" and e.attack.get("id",-1) in pursued:
				r448_home_preserve[seat]={"actors":pursued,"defender":defender,"target":foe}
				return defender
	r102_tactical_reform.cancel(seat)
	return _r448_existing_defend_home(seat,army)

func _r448_existing_defend_home(seat:int,army:Array)->int:
	var g=match_state
	var p:Dictionary=g.players[seat]
	if not _selected(seat) or _satellite_first_flag()!=0:return super._defend_home(seat,army)
	if super._home_enemy(seat,p):
		# The inherited entry-circle defender is returned immediately on
		# ANY attack, even a harmless worker or nonlocal stale target.
		# Keep the original nearest selection and existing lawful local
		# military attack; only reassign a stale ordinary defender when
		# a real currently visible armed hostile is inside the same
		# entry radius. Protected supply/retained roles stay unchanged.
		var selected:Dictionary={}
		var nearest:=INF
		for t:Dictionary in army:
			var d:float=float(g.map.distance(t.pos-p.entry))
			if d<=18. and d<nearest:selected=t;nearest=d
		if not selected.is_empty() and selected.kind not in ["worker","siege_crew"] and selected.mode=="attack" and selected.id!=int(supply[seat].guard) and selected.id!=int(retained_guards.get(seat,{}).get("guard",-1)):
			var threats:Array=[]
			for a:Dictionary in g.r435_exposed_people():
				if not g._visible(seat,a.pos):continue
				if a.hp<=0. or a.kind=="worker" or not g._live(a.seat) or g.allied(seat,a.seat) or g.map.distance(a.pos-p.entry)>14:continue
				threats.append(a)
			if selected.attack.get("kind","")=="unit" and threats.any(func(a):return a.id==selected.attack.get("id",-1)):return selected.id
			threats.sort_custom(func(x,y):
				var dx:int=g.map.distance(x.pos-selected.pos);var dy:int=g.map.distance(y.pos-selected.pos)
				return dx<dy if dx!=dy else x.id<y.id)
			for a:Dictionary in threats:
				if g.attack(seat,selected.id,"unit",a.id):
					_op_record(seat,"r102_entry_defender_retarget",a.id,selected.id)
					return selected.id
		return super._defend_home(seat,army)
	var threat:Dictionary=_r102_threatened_home_facility(seat,p)
	if threat.is_empty():return _r102_ally_keep_support(seat,p,army)
	var protected_guard:int=int(retained_guards.get(seat,{}).get("guard",-1))
	var supply_guard:int=int(supply[seat].guard)
	# Same existing native home response radius of 18, now measured
	# from the actual threatened paid home facility, not a guessed
	# building/entry. Keep both existing field reserve roles intact.
	var candidates:Array=army.filter(func(t):return t.seat==seat and t.hp>0. and t.kind not in ["worker","siege_crew"] and t.id!=protected_guard and t.id!=supply_guard and g._visible(seat,t.pos) and g.map.distance(t.pos-threat.at)<=18)
	candidates.sort_custom(func(x,y):
		var a:int=g.map.distance(x.pos-threat.at);var b:int=g.map.distance(y.pos-threat.at)
		return a<b if a!=b else x.id<y.id)
	for t:Dictionary in candidates:
		if t.mode=="attack" and t.attack.get("kind","")=="unit" and t.attack.get("id",-1)==threat.enemy:return t.id
		if g.attack(seat,t.id,"unit",threat.enemy):
			_op_record(seat,"r102_paid_facility_defend",threat.enemy,t.id)
			return t.id
	return -1

# When selecting a NEW supply anchor, R102's own productive flag
# with a real currently present eligible guard is a stronger economic
# anchor than a teammate's flag (whose stock the seat cannot gather).
# Never replace an established secure anchor or active expedition;
# existing native supply movement/hold/escort policy remains in charge.
func _supply_guard(seat:int,army:Array)->int:
	var g=match_state
	if not _selected(seat) or _satellite_first_flag()!=0 or army.is_empty() or _home_enemy(seat,g.players[seat]) or satellite_expeditions.has(seat) or retained_guards.has(seat):
		return super._supply_guard(seat,army)
	var plan:Dictionary=supply[seat]
	if _flag_secure(seat,int(plan.flag)):return super._supply_guard(seat,army)
	var p:Dictionary=g.players[seat]
	var need:Array=_need(seat,p)
	var bank:Array=g.bank(seat)
	var selected:Dictionary={}
	for j:int in g.outposts.size():
		var flag:Dictionary=g.outposts[j]
		if not g._visible(seat,flag.pos) or flag.owner!=seat or not _flag_secure(seat,j):continue
		var amounts:Array=[0,0,0]
		for id:int in flag.stocks:
			var n:Dictionary=g.stock[id]
			if not g._visible(seat,n.pos):continue
			if n.kind<0 or n.kind>2 or n.left<=0 or n.owner!=seat or n.source!=j or not g._satellite_flag_access(seat,id):continue
			amounts[n.kind]+=int(n.left)
		var gain:int=0
		for k:int in range(3):gain+=mini(maxi(0,int(need[k])-int(bank[k])),int(amounts[k]))
		if gain<=0:continue
		var guards:Array=army.filter(func(a):return a.seat==seat and a.id in p.troop_ids and _guard_actor(seat,j,a.id))
		if guards.is_empty():continue
		guards.sort_custom(func(a,b):
			var x:int=g.map.distance(a.pos-flag.pos);var y:int=g.map.distance(b.pos-flag.pos)
			return x<y if x!=y else a.id<b.id)
		var distance:int=g.map.distance(army[0].pos-flag.pos)
		if selected.is_empty() or gain>int(selected.gain) or (gain==int(selected.gain) and distance<int(selected.distance)):
			selected={"flag":j,"guard":guards[0].id,"gain":gain,"distance":distance}
	if not selected.is_empty():
		plan.flag=selected.flag;plan.guard=selected.guard;plan.reported=false
	return super._supply_guard(seat,army)

# A physical supply guard already marching out of the protected collar
# is not a secure siege escort. Reuse the exact current guard authority
# already used by actual worker expeditions; do not spend scarce workshop
# or crew funds on a departing, wounded or actively attacking guard.
# Native fees/queues, allied flag ownership and the old mixed force
# requirements remain unchanged. No historical layout is changed.
func _secure_escort(seat:int,p:Dictionary)->Dictionary:
	var proof:Dictionary=super._secure_escort(seat,p)
	if proof.is_empty() or not _selected(seat) or _satellite_first_flag()!=0:return proof
	if not _guard_actor(seat,int(proof.flag),int(proof.guard)):return {}
	return proof

## R165: plan one actual additional civilian payment at the normal
## ordinary recruitment decision, AFTER inherited mandatory civic and
## real counters have had first priority. A plan can reserve only the
## ordinary optional recruit's spend, never the native treasury itself.
const R165_WINDOW_TICKS:=130 # same normal satellite probe interval
const R165_COOLDOWN_TICKS:=260
var r165_plan:Dictionary={}
var r165_next:Dictionary={}
var r165_decision_seat:int=-1
var r165_ordinary_seen:=false
var r165_candidate:Dictionary={}
var r165_orders:Array=[] # observation only
var r165_reason_counts:Dictionary={} # mutually exclusive actual decision outcomes
var r165_latest:Dictionary={}
var r165_gate_counts:Dictionary={} # actual first ordinary context, not decision input
var r165_gate_latest:Dictionary={}

func _r165_record(seat:int,action:String,details:Dictionary):
	var row:Dictionary=details.duplicate(true)
	row.merge({"seat":seat,"tick":match_state.ticks,"action":action},true)
	if r165_orders.size()>=256:r165_orders.pop_front()
	r165_orders.append(row)

func _r165_note(seat:int,reason:String,details:Dictionary={}):
	if not r165_reason_counts.has(seat):r165_reason_counts[seat]={}
	var counts:Dictionary=r165_reason_counts[seat]
	counts[reason]=int(counts.get(reason,0))+1
	var row:Dictionary=details.duplicate(true)
	row.merge({"reason":reason,"tick":match_state.ticks},true)
	r165_latest[seat]=row

func _r165_release(seat:int,why:String):
	if not r165_plan.has(seat):return
	var row:Dictionary=r165_plan[seat]
	_r165_record(seat,"plan_end",{"reason":why,"started":row.started,"deadline":row.until,"bank":match_state.bank(seat),"pause_count":int(row.get("pause_count",0)),"resume_count":int(row.get("resume_count",0))})
	r165_plan.erase(seat)
	r165_next[seat]=match_state.ticks+R165_COOLDOWN_TICKS

## R176: a temporary interruption is not a failed investment. Keep the
## original unextended deadline only as inactive intent, never a locked
## bank or a spend while ordinary/current eligibility is absent.
const R176_TRANSIENT_CONTEXT=["existing_idle_home_worker_priority","actual_recruit_queue_active"]
func _r176_pause_intent(seat:int,why:String,current:Dictionary)->bool:
	if not r165_plan.has(seat):return false
	var g=match_state
	var plan:Dictionary=r165_plan[seat]
	if g.ticks>=int(plan.until):
		_r165_release(seat,"deadline_while_paused")
		return false
	# Only already authenticated current context or two explicitly
	# temporary reasons after hard scope, guard, counter and civic checks.
	# No authority can be inferred from a previous frame or saved plan.
	if current.get("reason","")!="eligible" and current.get("reason","") not in R176_TRANSIENT_CONTEXT:
		_r165_release(seat,String(current.get("reason","hard_context_lost")))
		return false
	if not plan.get("paused",false) or plan.get("pause_reason","")!=why:
		plan["paused"]=true
		plan["pause_reason"]=why
		plan["pause_count"]=int(plan.get("pause_count",0))+1
		plan["last_pause_tick"]=g.ticks
		r165_plan[seat]=plan
		_r165_record(seat,"plan_pause",{"reason":why,"context_reason":current.reason,"started":plan.started,"deadline":plan.until,"pause_count":plan.pause_count,"bank":g.bank(seat),"native_worker_ready":g.players[seat].worker_ready,"inactive_intent_only":true})
	return true

func _r176_pause_without_ordinary(seat:int,p:Dictionary,why:String,ordinary:Dictionary)->bool:
	if not r165_plan.has(seat):return false
	# Re-check actual fresh hard gates but do NOT create a plan, defer a
	# recruit or make a payment outside an actual ordinary callback.
	var current:Dictionary=_r165_context(seat,p,_owned_facility(seat,"barracks"),ordinary.kind,false)
	return _r176_pause_intent(seat,why,current)

func _r176_resume_intent(seat:int,current:Dictionary):
	if not r165_plan.has(seat):return
	var g=match_state
	var plan:Dictionary=r165_plan[seat]
	if not plan.get("paused",false):return
	# Caller has just revalidated every original hard gate and deadline
	# on a genuine ordinary (or full-army) decision. No payment implied.
	if current.reason!="eligible" or g.ticks>=int(plan.until):return
	plan["paused"]=false
	plan["resume_count"]=int(plan.get("resume_count",0))+1
	r165_plan[seat]=plan
	_r165_record(seat,"plan_resume",{"prior_pause_reason":plan.get("pause_reason",""),"started":plan.started,"deadline":plan.until,"resume_count":plan.resume_count,"pause_count":int(plan.get("pause_count",0)),"bank":g.bank(seat),"native_worker_ready":g.players[seat].worker_ready,"fresh_ordinary_context":true})

func _r165_result(reason:String,details:Dictionary={})->Dictionary:
	var row:Dictionary=details.duplicate(true)
	row["reason"]=reason
	return row

func _r165_guard_ids(seat:int)->Array:
	var ids:Array=[]
	var supply_id:int=int(supply[seat].get("guard",-1))
	var retained_id:int=int(retained_guards.get(seat,{}).get("guard",-1))
	for id:int in [supply_id,retained_id]:
		if id<0 or ids.has(id) or not match_state.people.has(id):continue
		var actor:Dictionary=match_state.people[id]
		if actor.seat==seat and actor.hp>0. and actor.kind in ["spear","bow","horse","armour"]:ids.append(id)
	return ids

func _r165_context(seat:int,p:Dictionary,facility:int,kind:String,full_army:bool)->Dictionary:
	var g=match_state
	var bank:Array=g.bank(seat)
	var info:Dictionary={"bank":bank,"age":p.age,"native_worker_ready":p.worker_ready,"facility":facility,"kind":kind,"full_army_path":full_army}
	if not _selected(seat) or not _lab_model(g) or g.map.get_script()!=ParallelModel.ParallelMap or g.map.width!=337 or not g.map.hex:return _r165_result("scope",info)
	if p.age<2 or p.age_ready>0 or p.guild_ready>0:return _r165_result("civic_age_transition",info)
	if p.worker_ready>0:return _r165_result("actual_worker_queue_active",info)
	if _home_enemy(seat,p):return _r165_result("urgent_home_defence",info)
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	var own:Dictionary=_current_force(seat,p)
	var visible:Dictionary=_visible_force(seat)
	var field:int=int(ordinary.field)
	var guards:Array=_r165_guard_ids(seat)
	var spare_field:int=field-guards.size()
	var enemy_field:int=visible.spear+visible.bow+visible.horse+visible.armour+visible.siege_crew
	info.merge({"native_force":own,"visible_enemy":visible,"field":field,"actual_protected_guard_ids":guards,"unreserved_field":spare_field,"visible_enemy_field":enemy_field,"active_expedition":satellite_expeditions.has(seat)},true)
	# Native affordable reinforcement stops at five living ordinary troops;
	# castle doctrine requires four available attackers PLUS a guard. The
	# plan never removes, retasks or counts a reserved guard twice.
	if field<5 or spare_field<4:return _r165_result("minimum_field_or_guard_cover",info)
	if full_army and field<9:return _r165_result("ordinary_cap_not_reached",info)
	if kind!=ordinary.kind:return _r165_result("not_actual_preferred_ordinary_role",info)
	if satellite_expeditions.has(seat) and guards.is_empty():return _r165_result("expedition_without_living_guard",info)
	# Preserve all actually visible inherited counter triggers. Guard
	# priority is actual living cover, not a permanent ban on hiring.
	if visible.siege_crew>0 or visible.horse*2>own.spear or visible.spear*2>own.bow or (visible.bow>=2 and own.armour<2 and own.spear+own.bow+own.horse>=3) or enemy_field>spare_field:return _r165_result("visible_counter_or_pressure",info)
	var mandatory:Dictionary=_reserve_need(seat,p,field,_farm(p),g.siege_workshop(seat))
	info["current_civic_reserve"]=mandatory.kind
	info["actual_budget"]=budget.get(seat,[0,0,0]).duplicate()
	if mandatory.kind!="" or info.actual_budget!=[0,0,0]:return _r165_result("mandatory_civic_or_siege_budget",info)
	if facility<0 or facility>=g.sites.size() or facility!=_owned_facility(seat,"barracks"):return _r165_result("no_exact_owned_barracks",info)
	var site:Dictionary=g.sites[facility]
	if site.owner!=seat or not site.done or site.hp<=0. or not g._visible(seat,site.pos):return _r165_result("barracks_not_current_available",info)
	# An existing military queue keeps priority; do not interfere with
	# its completion. Full-army branch also waits for it to clear.
	if not site.queue.is_empty():return _r165_result("actual_recruit_queue_active",info)
	var pop:int=g.worker_population(seat)
	var cap:int=g.worker_cap(seat)
	var work:Dictionary=parallel_growth._stock(g,seat,p)
	var target:int=mini(12,int(work.slots))
	info.merge({"population":pop,"capacity":cap,"work_slots":work.slots,"work_active":work.active,"material_slots":work.material_slots.duplicate(),"spare_visible_nodes":work.nodes.size(),"target":target},true)
	if pop<8:return _r165_result("native_first_hire_priority",info)
	if pop>=cap:return _r165_result("native_housing_cap",info)
	if pop>=target or work.nodes.is_empty() or work.material_slots[0]<2 or work.material_slots[1]<2:return _r165_result("no_sustainable_spare_home_work",info)
	if work.active<pop-2:return _r165_result("existing_employment_not_established",info)
	# Never pay for a new person to displace genuinely available existing
	# idle home labour. The ordinary inherited employment step handles it.
	var idle:Array=_idle(seat,p)
	if satellite_expeditions.has(seat):
		var protected_worker:int=int(satellite_expeditions[seat].get("worker",-1))
		idle=idle.filter(func(id):return id!=protected_worker)
	info["actual_idle_home_workers"]=idle
	if not idle.is_empty():return _r165_result("existing_idle_home_worker_priority",info)
	# Measure actual known home timber and current collectors/cargo; no
	# hidden stock, projected bank grant or invented production rate.
	var wood_remaining:=0
	var wood_collectors:=0
	var wood_cargo:=0
	for id:int in p.stocks:
		var stock:Dictionary=g.stock[id]
		if not g._visible(seat,stock.pos) or stock.owner!=seat or stock.kind!=1 or stock.source>=0 or stock.has("woodlot_site"):continue
		wood_remaining+=maxi(0,int(stock.left))
	for id:int in p.worker_ids:
		var actor:Dictionary=g.people[id]
		if actor.hp<=0. or not g._visible(seat,actor.pos):continue
		if actor.cargo>0 and actor.material==1:wood_cargo+=int(actor.cargo)
		if actor.mode!="gather" or actor.job<0 or actor.job>=g.stock.size():continue
		var stock:Dictionary=g.stock[actor.job]
		if not g._visible(seat,stock.pos) or stock.owner!=seat or stock.kind!=1 or stock.source>=0 or stock.left<=0 or stock.id not in p.stocks or stock.has("woodlot_site"):continue
		wood_collectors+=1
	# R366: the same authenticated existing plantation provides real
	# remaining timber and one worker. Cargo was ALREADY counted in the
	# worker loop above; do not add it again or count future reseeding.
	var managed_timber:Dictionary=parallel_growth.r366_managed_timber(g,seat,p)
	if not managed_timber.is_empty() and int(work.managed)>0:
		wood_remaining+=int(managed_timber.remaining)
		wood_collectors+=1
	if g.r218_identity():info["actual_managed_timber"]=managed_timber.duplicate(true)
	var fee:Array=g.WORKER_COST.duplicate()
	var claim:Array=g.CLAIM_PRICE.duplicate()
	var goal:Array=_sum(fee,claim)
	# Retain enough actual finite home timber for this fee+claim and one
	# existing native sustainable work slot. Require actual collection or
	# carried wood; do not wait for speculative 128 resource / two workers.
	var wood_short:int=maxi(0,int(goal[1])-int(bank[1]))
	info.merge({"actual_wood_remaining":wood_remaining,"actual_wood_collectors":wood_collectors,"actual_wood_cargo":wood_cargo,"actual_fee":fee,"claim_reserve":claim,"civilian_goal":goal,"wood_shortfall":wood_short},true)
	if wood_remaining<wood_short+parallel_growth.MIN_STOCK_PER_SLOT or (wood_short>0 and wood_collectors==0 and wood_cargo==0):return _r165_result("current_timber_throughput_insufficient",info)
	return _r165_result("eligible",info)

func _r165_prepare_decision(seat:int,p:Dictionary,facility:int,kind:String,full_army:bool)->Dictionary:
	var g=match_state
	var row:Dictionary=_r165_context(seat,p,facility,kind,full_army)
	if not r165_gate_counts.has(seat):r165_gate_counts[seat]={}
	var gates:Dictionary=r165_gate_counts[seat]
	gates[row.reason]=int(gates.get(row.reason,0))+1
	r165_gate_latest[seat]=row.duplicate(true)
	if row.reason!="eligible":
		if row.reason in R176_TRANSIENT_CONTEXT:
			if _r176_pause_intent(seat,row.reason,row):row["r176_intent_paused"]=true
		else:_r165_release(seat,row.reason)
		return row
	if r165_plan.has(seat) and g.ticks>=int(r165_plan[seat].until):
		_r165_release(seat,"deadline")
		return _r165_result("plan_deadline",row)
	if g.ticks<int(r165_next.get(seat,0)):
		return _r165_result("plan_cooldown",row)
	if not r165_plan.has(seat):
		r165_plan[seat]={"started":g.ticks,"until":g.ticks+R165_WINDOW_TICKS,"paused":false,"pause_count":0,"resume_count":0}
		var start_row:Dictionary=row.duplicate(true)
		start_row["started"]=g.ticks;start_row["deadline"]=g.ticks+R165_WINDOW_TICKS
		_r165_record(seat,"plan_start",start_row)
	_r176_resume_intent(seat,row)
	return row

func _r165_commit_after_priorities(seat:int,p:Dictionary,row:Dictionary)->void:
	var g=match_state
	# ALL inherited layers, including recovery/fortification/storehouse/
	# doctrine/satellite, have now finished. Re-read actual current
	# authority and affordability; the initial plan never grants funds.
	var current:Dictionary=_r165_context(seat,p,row.facility,row.kind,row.full_army_path)
	if current.reason!="eligible":
		if current.reason in R176_TRANSIENT_CONTEXT:
			if _r176_pause_intent(seat,current.reason,current):current["r176_intent_paused"]=true
		else:_r165_release(seat,current.reason)
		_r165_note(seat,current.reason,current)
		return
	if not r165_plan.has(seat) or g.ticks>=int(r165_plan[seat].until):
		_r165_release(seat,"deadline")
		_r165_note(seat,"plan_deadline",current)
		return
	if r165_plan[seat].get("paused",false):
		_r165_note(seat,"inactive_intent_cannot_commit",current)
		return
	if not _afford(p,current.actual_fee,current.claim_reserve):
		_r165_note(seat,"plan_wait_actual_funds",current)
		return
	var before:Array=g.bank(seat)
	var pop:int=g.worker_population(seat)
	var plan:Dictionary=r165_plan[seat].duplicate(true)
	if not g.hire_worker(seat):
		_r165_release(seat,"native_hire_rejected")
		_r165_note(seat,"native_hire_rejected",current)
		return
	# Native real fee and queue, with actual existing fee/claim and
	# current living field/guard proof. No synthetic roster mutation.
	_paid_civic(seat,"parallel_planned_paid_worker",pop,before,current.actual_fee)
	_op_record(seat,"competitive_paid_worker",pop,-1)
	parallel_growth.due[seat]=g.ticks+parallel_growth.DECISION_COOLDOWN
	parallel_growth._record(g,seat,"paid_worker",{"population":pop,"capacity":current.capacity,"target":current.target,"demand":current.work_slots,"field":current.field,"before":before,"after":g.bank(seat),"cost":current.actual_fee,"reserve":current.claim_reserve,"ready":p.worker_ready,"r165_ordinary_priority":true,"r165_actual_unreserved_field":current.unreserved_field,"r165_actual_guard_ids":current.actual_protected_guard_ids.duplicate(),"r165_actual_mandatory_reserve":current.current_civic_reserve,"r165_actual_visible_enemy":current.visible_enemy.duplicate(true),"r165_actual_wood_remaining":current.actual_wood_remaining,"r165_actual_wood_collectors":current.actual_wood_collectors,"r176_plan_started":plan.started,"r176_plan_deadline":plan.until,"r176_pause_count":int(plan.get("pause_count",0)),"r176_resume_count":int(plan.get("resume_count",0))})
	_r165_record(seat,"actual_paid_worker",{"before":before,"after":g.bank(seat),"cost":current.actual_fee,"claim_reserve":current.claim_reserve,"ready":p.worker_ready,"field":current.field,"r176_plan_started":plan.started,"r176_plan_deadline":plan.until,"r176_resume_count":int(plan.get("resume_count",0))})
	_r165_release(seat,"paid_worker")
	_r165_note(seat,"actual_paid_worker",current)

func _try_recruit(seat:int,p:Dictionary,facility:int,kind:String)->bool:
	# This is the actual inherited ordinary recruitment call. Prepare
	# only one reserve in that decision. A higher-priority post-ordinary
	# action can still spend the same real bank before civilian payment.
	if r165_decision_seat==seat and not r165_ordinary_seen:
		r165_ordinary_seen=true
		r165_candidate=_r165_prepare_decision(seat,p,facility,kind,false)
		if r165_candidate.reason=="eligible":
			var spec:Dictionary=match_state.unit_spec(kind)
			var population:int=0
			for id:int in p.troop_ids:
				if match_state.people[id].hp>0.:population+=1
			for site:Dictionary in match_state.sites:
				if site.owner==seat:population+=site.queue.size()
			var native_slot:bool=match_state._can_order(seat) and not spec.is_empty() and spec.facility=="barracks" and match_state._live_hall_site(match_state.sites[facility]) and population<match_state.troop_cap(seat)
			r165_candidate["actual_recruit_population"]=population
			r165_candidate["actual_recruit_cap"]=match_state.troop_cap(seat)
			r165_candidate["actual_recruit_slot"]=native_slot
			if native_slot and _afford(p,spec.cost,r165_candidate.claim_reserve) and not _afford(p,spec.cost,r165_candidate.civilian_goal):
				r165_candidate["actual_optional_recruit_deferred"]=true
				_r165_record(seat,"defer_optional_recruit",{"kind":kind,"bank":match_state.bank(seat),"actual_recruit_fee":spec.cost,"civilian_goal":r165_candidate.civilian_goal,"claim_reserve":r165_candidate.claim_reserve,"actual_recruit_population":population,"actual_recruit_cap":match_state.troop_cap(seat)})
				return false # no troop bought; correct native return contract
	return super._try_recruit(seat,p,facility,kind)

func _r165_outer_priority_stamp()->Array:
	# These are the actual post-ordinary inherited scopes which may issue
	# a real paid or no-fee action before optional civilian growth.
	var stamp:Array=[]
	for events:Array in [recovery_orders,fortification_orders,counter_siege_orders,storehouse_orders,doctrine_orders,satellite_orders,home_recall_receipts,secure_composition_receipts]:
		stamp.append([events.size(),"" if events.is_empty() else str(events[-1])])
	return stamp

func _r186_previous_economy(seat:int,p:Dictionary)->void:
	var g=match_state
	var before:Array=g.bank(seat)
	var worker_before:Dictionary={}
	var site_count:int=g.sites.size()
	var ready_before:int=p.worker_ready
	if _selected(seat):
		for id:int in p.worker_ids:
			var a:Dictionary=g.people[id]
			worker_before[id]=[a.mode,a.job,a.phase,a.goal,a.cargo,a.work,a.cursor,a.pace]
	var outer_before:Array=_r165_outer_priority_stamp()
	r165_decision_seat=seat;r165_ordinary_seen=false;r165_candidate={}
	super._economy(seat,p)
	r165_decision_seat=-1
	if not _selected(seat):return
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	var unchanged_spend:bool=before==g.bank(seat) and site_count==g.sites.size() and ready_before==p.worker_ready
	var unchanged_outer:bool=outer_before==_r165_outer_priority_stamp()
	# When actual living field reached the original ordinary cap (nine),
	# no ordinary recruit call is expected. Consider one civilian only
	# after ALL inherited decisions have actually made no commitment.
	if not r165_ordinary_seen and unchanged_spend and unchanged_outer and ordinary.field>=9:
		r165_candidate=_r165_prepare_decision(seat,p,_owned_facility(seat,"barracks"),ordinary.kind,true)
	if not unchanged_spend or not unchanged_outer:
		# An actual higher-priority payment always ends the plan. An
		# inherited no-fee outer action may suspend only an existing
		# plan if all other current hard gates still allow it.
		var paused:bool=false
		if not unchanged_spend:_r165_release(seat,"inherited_priority")
		else:paused=_r176_pause_without_ordinary(seat,p,"inherited_outer_work_priority",ordinary)
		_r165_note(seat,"inherited_paid_priority" if not unchanged_spend else "inherited_outer_work_priority",{"bank_before":before,"bank_after":g.bank(seat),"field":ordinary.field,"age":p.age,"initial_ordinary_gate":r165_candidate.get("reason","not_reached"),"r176_intent_paused":paused})
	elif r165_candidate.is_empty():
		var paused:bool=_r176_pause_without_ordinary(seat,p,"ordinary_not_reached",ordinary)
		_r165_note(seat,"ordinary_not_reached",{"bank":g.bank(seat),"field":ordinary.field,"age":p.age,"r176_intent_paused":paused})
	elif r165_candidate.reason=="eligible":
		_r165_commit_after_priorities(seat,p,r165_candidate)
	else:
		_r165_note(seat,r165_candidate.reason,r165_candidate)
	if before!=g.bank(seat) or site_count!=g.sites.size() or ready_before!=p.worker_ready:return
	# Original R135 normal surplus hiring, housing and employment remain
	# unchanged when this planned-civilian path did not take a payment.
	if g.map.get_script()!=ParallelModel.ParallelMap or g.map.width!=337 or not g.map.hex:return
	if p.age<2 or p.age_ready>0 or p.guild_ready>0 or _home_enemy(seat,p):return
	if satellite_expeditions.has(seat) or retained_guards.has(seat):return
	if ordinary.field<4:return
	var reserve:Dictionary=_reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat))
	if reserve.kind!="" or (budget.has(seat) and budget[seat]!=[0,0,0]):return
	var surplus_reserve:Array=ordinary.goal.duplicate()
	var unchanged:Array=[]
	for id:int in _workers(seat,p):
		var a:Dictionary=g.people[id]
		if worker_before.get(id,[])==[a.mode,a.job,a.phase,a.goal,a.cargo,a.work,a.cursor,a.pace]:
			unchanged.append(id)
	parallel_growth.tick(g,seat,p,ordinary.field,surplus_reserve,unchanged,Callable(self,"_op_record"))
	if r165_plan.has(seat) and ready_before!=p.worker_ready:_r165_release(seat,"original_surplus_paid_worker")

## R186: ordinary late forestry transition, independent of extra-population
## experiments. Only one genuine paid native woodlot/reseed can be selected
## after all existing R176/inherited decisions have actually yielded.
## No new price, actor/resource grant, military threshold, fog or mask.
const R186_FORESTRY_CHECK_TICKS:=52
const R186_FORESTRY_PLOT_TICKS:=130
const R186_FORESTRY_SCAN_BUDGET:=120
const R186_FORESTRY_NATIVE_ATTEMPTS:=3
var r186_forestry_due:Dictionary={}
var r186_forestry_cursor:Dictionary={}
var r186_forestry_reasons:Dictionary={}
var r186_forestry_latest:Dictionary={}
var r186_forestry_orders:Array=[] # observation only

func _r186_note_forestry(seat:int,reason:String,info:Dictionary={}):
	if not r186_forestry_reasons.has(seat):r186_forestry_reasons[seat]={}
	var counts:Dictionary=r186_forestry_reasons[seat]
	counts[reason]=int(counts.get(reason,0))+1
	var row:Dictionary=info.duplicate(true)
	row.merge({"reason":reason,"tick":match_state.ticks},true)
	r186_forestry_latest[seat]=row

func _r186_record_forestry(seat:int,action:String,info:Dictionary):
	var row:Dictionary=info.duplicate(true)
	row.merge({"seat":seat,"tick":match_state.ticks,"action":action},true)
	if r186_forestry_orders.size()>=256:r186_forestry_orders.pop_front()
	r186_forestry_orders.append(row)

func _r186_worker_state(p:Dictionary)->Dictionary:
	var result:Dictionary={}
	for id:int in p.worker_ids:
		var a:Dictionary=match_state.people[id]
		result[id]=[a.mode,a.job,a.phase,a.goal,a.cargo,a.work,a.cursor,a.pace]
	return result

func _r186_growth_stamp()->Array:
	var events:Array=parallel_growth.receipts
	return [events.size(),"" if events.is_empty() else str(events[-1])]

func _r186_visible_timber(seat:int,p:Dictionary)->Dictionary:
	var g=match_state
	var finite:=0
	var field:=0
	var cargo:=0
	# Authored own home wood positions are already known map data; read
	# live owner/amount only after ordinary current native visibility.
	for id:int in p.stocks:
		var n:Dictionary=g.stock[id]
		if n.kind!=1 or n.source>=0:continue
		if not g._visible(seat,n.pos):return {"known":false}
		if n.owner!=seat or n.has("woodlot_site"):return {"known":false}
		finite+=maxi(0,int(n.left))
	# Visible actually held neutral timber is a conservative alternative
	# supply estimate. Unknown/hidden neutral contents are not consulted.
	for n:Dictionary in g.stock:
		if not g._visible(seat,n.pos):continue
		if n.kind!=1 or n.owner!=seat or n.source<0 or n.left<=0:continue
		if g._satellite_flag_access(seat,n.id):field+=int(n.left)
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0. or not g._visible(seat,a.pos):continue
		if a.material==1 and a.cargo>0:cargo+=int(a.cargo)
	return {"known":true,"home_finite":finite,"accessible_visible_neutral":field,"actual_wood_cargo":cargo}

func _r186_live_yard_mask(seat:int)->Dictionary:
	var g=match_state
	var reserved:Dictionary={}
	for yard:Vector2i in g.map.seats[seat].yards:
		# Keep both original native production-role envelopes free for
		# future military expansion; do not merely avoid their centers.
		for role:String in ["barracks","stable"]:
			for q:Vector2i in g.site_footprint(role,yard,true):reserved[q]=true
	return reserved

func _r186_plot_mask(seat:int,p:Dictionary,q:Vector2i,reserved:Dictionary,occupied:Dictionary)->Array:
	var g=match_state
	if not g.home_survey[seat].has(q) or g.map.distance(q-p.keep)<6 or not g._visible(seat,q):return []
	var mask:Array=g.site_footprint("woodlot",q)
	if mask.is_empty() or not g._clears_home_drive(p,mask):return []
	for c:Vector2i in mask:
		if not g.home_survey[seat].has(c) or not g._visible(seat,c) or not g._free(c) or g.live_flag_stock_at(c) or g.map.artery_cells.has(c) or reserved.has(c) or occupied.has(c):return []
	if not g.site_contact("woodlot",q).any(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c) and g._free(c)):return []
	return mask

func _r186_paid_forestry(seat:int,action:String,site_id:int,worker:int,before:Array,cost:Array,reserve:Array,info:Dictionary,mask:Array,prior_generation:int):
	var g=match_state
	var site:Dictionary=g.sites[site_id]
	# Native API has already committed the order/fee. This is only an
	# actual receipt for the existing civic and operation observers.
	_paid_civic(seat,action,site_id,before,cost)
	_op_record(seat,action,site_id,worker)
	_r186_record_forestry(seat,action,{"site":site_id,"worker":worker,"cell":[site.pos.x,site.pos.y],"mask":mask.map(func(c):return [c.x,c.y]),"actual_site_owner":site.owner,"actual_builder":site.builder,"actual_done":site.done,"actual_replanting":site.get("replanting",false),"prior_generation":prior_generation,"before":before,"after":g.bank(seat),"actual_fee":cost.duplicate(),"retained_budget":reserve.duplicate(),"actual_visible_full_home_mask":mask.all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)),"trigger":info.duplicate(true)})

func _r186_try_plant(seat:int,p:Dictionary,ids:Array,before:Array,cost:Array,reserve:Array,info:Dictionary)->bool:
	var g=match_state
	var candidates:Array=g.map.area(p.keep,18)
	candidates.sort_custom(func(x,y):
		var dx:int=g.map.distance(x-p.entry);var dy:int=g.map.distance(y-p.entry)
		return dx<dy if dx!=dy else _canonical_less(seat,x,y,p.keep))
	var reserved:Dictionary=_r186_live_yard_mask(seat)
	var occupied:Dictionary={}
	for a:Dictionary in g.r435_exposed_people():
		if not g._visible(seat,a.pos):continue
		if a.hp>0.:occupied[a.pos]=true
	var cursor:int=int(r186_forestry_cursor.get(seat,0))
	var attempts:=0
	for i:int in mini(R186_FORESTRY_SCAN_BUDGET,candidates.size()):
		var index:int=posmod(cursor+i,candidates.size())
		var q:Vector2i=candidates[index]
		r186_forestry_cursor[seat]=posmod(index+1,candidates.size())
		var mask:Array=_r186_plot_mask(seat,p,q,reserved,occupied)
		if mask.is_empty():continue
		var workers:Array=ids.duplicate()
		workers.sort_custom(func(x,y):
			var dx:int=g.map.distance(g.people[x].pos-q);var dy:int=g.map.distance(g.people[y].pos-q)
			return dx<dy if dx!=dy else x<y)
		for id:int in workers:
			if attempts>=R186_FORESTRY_NATIVE_ATTEMPTS:return false
			attempts+=1
			# Native build_open owns full paid placement, actual collisions,
			# route survival, builder path and transactional fee/rollback.
			if not g.build_open(seat,id,"woodlot",q):continue
			_r186_paid_forestry(seat,"r186_paid_woodlot_plant",g.sites.size()-1,id,before,cost,reserve,info,mask,0)
			return true
	return false

func _r186_forestry_transition(seat:int,p:Dictionary):
	var g=match_state
	if g.ticks<int(r186_forestry_due.get(seat,0)):
		_r186_note_forestry(seat,"cadence_wait")
		return
	r186_forestry_due[seat]=g.ticks+R186_FORESTRY_CHECK_TICKS
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	var info:Dictionary={"bank":g.bank(seat),"field":ordinary.field,"age":p.age,"ordinary_goal":ordinary.goal.duplicate(),"preferred_role":ordinary.kind}
	if not _selected(seat) or not _lab_model(g) or g.map.get_script()!=ParallelModel.ParallelMap or not g.realm_forestry_enabled() or p.age!=3 or p.age_ready>0 or p.guild_ready>0:
		_r186_note_forestry(seat,"scope_or_age",info);return
	# Do not repurpose any active population plan or protected expedition.
	if r165_plan.has(seat) or satellite_expeditions.has(seat) or _home_enemy(seat,p):
		_r186_note_forestry(seat,"existing_plan_expedition_or_home_defence",info);return
	# Keep native ordinary field limit, current actual counters and all
	# mandatory civic/siege fee priorities. Not a paid-villager policy.
	var own:Dictionary=_current_force(seat,p);var enemy:Dictionary=_visible_force(seat)
	if ordinary.field>=9 or enemy.siege_crew>0 or enemy.horse*2>own.spear or enemy.spear*2>own.bow or (enemy.bow>=2 and own.armour<2 and own.spear+own.bow+own.horse>=3) or enemy.spear+enemy.bow+enemy.horse+enemy.armour>ordinary.field:
		_r186_note_forestry(seat,"ordinary_cap_or_visible_counter",info);return
	var mandatory:Dictionary=_reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat))
	if mandatory.kind!="" or budget.get(seat,[0,0,0])!=[0,0,0]:
		_r186_note_forestry(seat,"mandatory_civic_or_siege_budget",info);return
	var hall:int=_owned_facility(seat,"barracks")
	if hall<0 or not g.sites[hall].done or not g._live_hall_site(g.sites[hall]) or not g.sites[hall].queue.is_empty():
		_r186_note_forestry(seat,"ordinary_hall_not_free",info);return
	# If a real ordinary recruit could already be paid with claim reserve,
	# it is not a wood-starvation transition. Preserve original priority.
	if _afford(p,_sum(g.unit_spec("spear").cost,g.CLAIM_PRICE)) or _afford(p,_sum(g.unit_spec("bow").cost,g.CLAIM_PRICE)):
		_r186_note_forestry(seat,"native_recruit_affordable",info);return
	var work:Dictionary=parallel_growth._stock(g,seat,p)
	info["actual_home_material_slots"]=work.material_slots.duplicate()
	if work.material_slots[1]>0:
		_r186_note_forestry(seat,"sustainable_home_timber_slots_remain",info);return
	var timber:Dictionary=_r186_visible_timber(seat,p)
	info["actual_visible_timber"]=timber.duplicate(true)
	if not timber.known:
		_r186_note_forestry(seat,"home_timber_not_currently_known",info);return
	# Actual next preferred ordinary fee + claim, plus a second identical
	# current ordinary fee. This forecasts a finite replacement budget,
	# not a probability or added bank, and is never spent directly.
	var need:int=int(ordinary.goal[1])+int(g.unit_spec(ordinary.kind).cost[1])
	var supply_now:int=int(info.bank[1])+int(timber.home_finite)+int(timber.accessible_visible_neutral)+int(timber.actual_wood_cargo)
	info["two_recruit_one_claim_wood_need"]=need
	info["known_wood_bank_plus_supply"]=supply_now
	if int(info.bank[1])>=int(ordinary.goal[1]) or supply_now>=need:
		_r186_note_forestry(seat,"known_ordinary_wood_supply_sufficient",info);return
	# Existing current market supply beats opening a new slow forestry
	# investment, just as in the original recovery policy.
	var market:int=_owned_facility(seat,"market")
	if market>=0:
		var m:Dictionary=g.sites[market]
		if m.done and g._visible(seat,m.pos):
			if not m.market_order.is_empty() and m.market_order.to==1:
				_r186_note_forestry(seat,"actual_wood_market_order",info);return
			if m.market_order.is_empty():
				for k:int in [0,2]:
					var quote:Dictionary=g.market_quote(k,1)
					if not quote.is_empty() and p.bank[k]>=ordinary.goal[k]+quote.paid and p.bank[1]+quote.amount>=ordinary.goal[1] and p.bank[2 if k==0 else 0]>=ordinary.goal[2 if k==0 else 0]:
						# R366: the old "alternative" only returned; no actual
						# order was sent when ordinary recruitment was stalled.
						# Trade once through the real native queue, never grant timber.
						# Canonical native R102 uses the same paid market model;
						# keep the previous exact R218 admission and reject all
						# unrelated map identities.
						if not g.r218_identity() and not (g.open_identity==ParallelModel.PARALLEL_MODEL_ID and g.map.mirror_layout_id==ParallelModel.ParallelMap.CANDIDATE_ID and g.map.hex and g.map.width==337 and g.map.radius==168):
							_r186_note_forestry(seat,"native_market_alternative",info);return
						if m.owner!=seat or m.kind!="market" or m.hp<=0. or not g.site_footprint("market",m.pos).all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):
							_r186_note_forestry(seat,"market_not_current_home",info);return
						var before_trade:Array=g.bank(seat)
						r186_forestry_due[seat]=g.ticks+R186_FORESTRY_PLOT_TICKS
						if not g.market_trade(seat,market,k,1):
							_r186_note_forestry(seat,"native_wood_exchange_rejected",info);return
						var actual_order:Dictionary=m.market_order.duplicate(true)
						_civic(seat,"realm_market_trade",market)
						market_receipts.append({"tick":g.ticks,"seat":seat,"kind":"exchange","before":before_trade,"after":g.bank(seat),"site":market,"quote":actual_order})
						_r186_record_forestry(seat,"r366_paid_market_wood_exchange",{"site":market,"before":before_trade,"after":g.bank(seat),"quote":actual_order,"ordinary_goal":ordinary.goal.duplicate(),"wood_arrived":false})
						_r186_note_forestry(seat,"actual_native_wood_exchange_queued",info);return
	var ids:Array=_idle(seat,p)
	var protected_worker:int=int(retained_guards.get(seat,{}).get("worker",-1))
	ids=ids.filter(func(id):return id!=protected_worker)
	if ids.is_empty():
		_r186_note_forestry(seat,"no_current_idle_home_worker",info);return
	var existing:int=g.woodlot_site(seat)
	var mask:Array=[]
	var generation:=0
	if existing<0:
		if not g.woodlot_available(seat):
			_r186_note_forestry(seat,"native_woodlot_not_available",info);return
	else:
		var site:Dictionary=g.sites[existing]
		if not g._visible(seat,site.pos) or site.owner!=seat or not site.done or site.hp<=0. or not site.has("timber"):
			_r186_note_forestry(seat,"existing_plantation_unfinished_or_not_current",info);return
		mask=g.site_footprint("woodlot",site.pos)
		if not mask.all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):
			_r186_note_forestry(seat,"existing_plantation_mask_not_current_home",info);return
		if not g.woodlot_replant_available(seat,existing):
			_r186_note_forestry(seat,"existing_managed_timber_or_reseed_unavailable",info);return
		generation=int(g.stock[site.timber].generation)
	var before:Array=g.bank(seat)
	var cost:Array=g.WOODLOT_SPEC.cost.duplicate() if existing<0 else g.WOODLOT_REPLANT_COST.duplicate()
	# Native forestry costs no wood; retain every actual wood unit (even
	# if below claim) plus full next ordinary recruit+claim food/iron.
	# Preserve the same original recovery reserve without inventing wood.
	var reserve:Array=[ordinary.goal[0],before[1],ordinary.goal[2]]
	info["actual_native_fee"]=cost.duplicate();info["retained_budget"]=reserve.duplicate()
	if cost[1]!=0 or not _afford(p,cost,reserve):
		_r186_note_forestry(seat,"actual_forestry_fee_and_ordinary_reserve",info);return
	r186_forestry_due[seat]=g.ticks+R186_FORESTRY_PLOT_TICKS
	if existing<0:
		if _r186_try_plant(seat,p,ids,before,cost,reserve,info):
			_r186_note_forestry(seat,"actual_paid_plant",info);return
		_r186_note_forestry(seat,"bounded_native_plot_not_accepted",info);return
	for id:int in ids.slice(0,R186_FORESTRY_NATIVE_ATTEMPTS):
		if not g.replant_woodlot(seat,id,existing):continue
		_r186_paid_forestry(seat,"r186_paid_woodlot_reseed",existing,id,before,cost,reserve,info,mask,generation)
		_r186_note_forestry(seat,"actual_paid_reseed",info);return
	_r186_note_forestry(seat,"native_reseed_not_accepted",info)

func _r359_previous_economy(seat:int,p:Dictionary)->void:
	# Exact previous R176 source runs first, including all inherited
	# native actions and ordinary population plan. This extra transition
	# sees only an unused decision and cannot overwrite any actual work.
	if not _selected(seat):
		_r186_previous_economy(seat,p)
		return
	var g=match_state
	var before:Array=g.bank(seat)
	var workers:Dictionary=_r186_worker_state(p)
	var sites_before:int=g.sites.size()
	var ready_before:int=p.worker_ready
	var outer:Array=_r165_outer_priority_stamp()
	var growth:Array=_r186_growth_stamp()
	_r186_previous_economy(seat,p)
	if before!=g.bank(seat) or sites_before!=g.sites.size() or ready_before!=p.worker_ready:
		_r186_note_forestry(seat,"prior_paid_site_or_queue_priority");return
	if workers!=_r186_worker_state(p):
		_r186_note_forestry(seat,"prior_worker_order_priority");return
	if outer!=_r165_outer_priority_stamp() or growth!=_r186_growth_stamp():
		_r186_note_forestry(seat,"prior_outer_or_growth_priority");return
	_r186_forestry_transition(seat,p)

## R359: real post-battle restoration in the six-player balanced map.
## Before this, bots never called begin_repair despite the native paid
## worker maintenance command. No instant healing, treasury edits,
## special repair speed, queue bypass, new save fields or hidden intel.
## The inherited combat, civic, growth and timber actions still own
## first priority. Native _repair_tick alone consumes wood and heals.
const R359_REPAIR_SAFE_RADIUS:=16
const R359_REPAIR_MIN_FIELD:=4
const R359_REPAIR_MAX_NATIVE_TRIES:=2

func _r359_repair_scope(seat:int)->bool:
	var g=match_state
	# Standard canonical R102 uses the same native paid repair authority.
	# Keep the prior R218 admission and the exact nonhuman/model/map gates.
	return seat>=0 and seat<6 and _selected(seat) and _lab_model(g) and (g.r218_identity() or (g.open_identity==ParallelModel.PARALLEL_MODEL_ID and g.map.mirror_layout_id==ParallelModel.ParallelMap.CANDIDATE_ID and g.map.radius==168)) and g.map.get_script()==ParallelModel.ParallelMap and g.map.hex and g.map.width==337 and g.repair_enabled()

func _r359_active_repairs(seat:int,p:Dictionary)->Array[int]:
	var g=match_state
	var out:Array[int]=[]
	for id:int in p.worker_ids:
		var a:Dictionary=g.people.get(id,{})
		if not a.is_empty() and a.seat==seat and a.kind=="worker" and a.hp>0. and a.mode=="repair":
			out.append(id)
	return out

func _r359_visible_danger(seat:int,center:Vector2i)->bool:
	var g=match_state
	for a:Dictionary in g.r435_exposed_people():
		if not g._visible(seat,a.pos):continue
		if a.hp>0. and a.kind!="worker" and not g.allied(seat,a.seat) and g.map.distance(a.pos-center)<=R359_REPAIR_SAFE_RADIUS:return true
	return false

func _r359_repair_target(seat:int,p:Dictionary,kind:String,index:int)->Dictionary:
	var g=match_state
	var center:Vector2i
	var footprint:Array
	if kind=="keep" and index==seat:
		center=p.keep
		footprint=g.civic_keep_footprint(seat)
	elif kind=="facility" and index>=0 and index<g.sites.size():
		var site:Dictionary=g.sites[index]
		if not g._visible(seat,site.pos):return {}
		if site.owner!=seat or site.kind not in ["barracks","stable","siege_workshop"] or not site.done or not g._live_hall_site(site):return {}
		center=site.pos
		footprint=g.site_footprint(site.kind,center,site.get("legacy_pad",false))
	else:return {}
	if not g._visible(seat,center) or footprint.is_empty() or not footprint.all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):return {}
	if _r359_visible_danger(seat,center):return {}
	var target:Dictionary=g._repair_target(seat,kind,index)
	if target.is_empty():return {}
	var deficit:float=float(target.max_hp)-float(target.data.hp)
	if deficit<=0.:return {}
	# Native cycles each heal<=8 HP and charge ceil(HP/4) wood.
	# Since a full cycle is exactly two wood, this ceiling is the
	# complete unpaid deficit even when the last cycle is fractional.
	var full_fee:int=ceili(deficit/g.REPAIR_HP_PER_WOOD)
	var next_fee:int=ceili(minf(deficit,g.REPAIR_HP)/g.REPAIR_HP_PER_WOOD)
	if full_fee<=0 or next_fee<=0:return {}
	return {"kind":kind,"index":index,"center":center,"hp":float(target.data.hp),"max_hp":float(target.max_hp),"deficit":deficit,"full_fee":full_fee,"next_fee":next_fee}

func _r359_repair_budget(seat:int,p:Dictionary)->Array:
	var g=match_state
	if p.age<2 or p.age_ready>0 or p.guild_ready>0 or p.worker_ready>0:return []
	if r165_plan.has(seat) or satellite_expeditions.has(seat) or _home_enemy(seat,p):return []
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field<R359_REPAIR_MIN_FIELD:return []
	var own:Dictionary=_current_force(seat,p)
	var enemy:Dictionary=_visible_force(seat)
	var enemy_field:int=enemy.spear+enemy.bow+enemy.horse+enemy.armour+enemy.siege_crew
	if enemy.siege_crew>0 or enemy.horse*2>own.spear or enemy.spear*2>own.bow or (enemy.bow>=2 and own.armour<2 and own.spear+own.bow+own.horse>=3) or enemy_field>ordinary.field:return []
	var mandatory:Dictionary=_reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat))
	if mandatory.kind!="" or budget.get(seat,[0,0,0])!=[0,0,0]:return []
	# Preserve the ordinary unit plus claim reserve AND one additional
	# claim payment which inherited _play may make after _economy.
	# No locking/invention of money; this is a current affordability gate.
	var reserve:Array=_sum(ordinary.goal,g.CLAIM_PRICE)
	return reserve if _afford(p,[0,0,0],reserve) else []

func _r359_repair_workers(seat:int,p:Dictionary,target:Dictionary)->Array[int]:
	var g=match_state
	var idle:Array[int]=[]
	var surplus:Array[int]=[]
	var collectors:Array=[0,0,0]
	var finite_candidates:Array[int]=[]
	for id:int in p.worker_ids:
		var a:Dictionary=g.people.get(id,{})
		if a.is_empty() or a.hp<=0. or a.seat!=seat or a.kind!="worker" or not g.home_survey[seat].has(a.pos) or not g._visible(seat,a.pos):continue
		if a.mode=="gather" and a.job>=0 and a.job<g.stock.size():
			var n:Dictionary=g.stock[a.job]
			if not g._visible(seat,n.pos) or n.owner!=seat or n.source>=0 or n.left<=0 or n.has("farm_site") or n.has("woodlot_site") or not g.home_survey[seat].has(n.pos):continue
			collectors[n.kind]+=1
			# Only an unloaded, not-yet-working finite food/iron
			# seeker, never timber, managed farm/woodlot or loaded worker.
			if n.kind!=1 and a.phase=="seek" and a.cargo==0 and a.work==0.:finite_candidates.append(id)
		elif a.mode=="idle" and a.cargo==0:idle.append(id)
	var protected:int=int(retained_guards.get(seat,{}).get("worker",-1))
	idle=idle.filter(func(id):return id!=protected)
	for id:int in finite_candidates:
		var a:Dictionary=g.people[id]
		# Keep at least two real local collectors of that finite resource.
		if id!=protected and collectors[g.stock[a.job].kind]>=3:surplus.append(id)
	var by_distance=func(x:int,y:int)->bool:
		var dx:int=g.map.distance(g.people[x].pos-target.center)
		var dy:int=g.map.distance(g.people[y].pos-target.center)
		return dx<dy if dx!=dy else x<y
	idle.sort_custom(by_distance)
	surplus.sort_custom(by_distance)
	idle.append_array(surplus)
	return idle

func _r359_guard_existing_repairs(seat:int,p:Dictionary)->bool:
	# Native repair is already saved as the actual worker order. Re-check
	# from live state, not a new AI memory ledger, even after cold restore.
	var g=match_state
	var canceled:=false
	var reserve:Array=_r359_repair_budget(seat,p)
	for id:int in _r359_active_repairs(seat,p):
		var a:Dictionary=g.people[id]
		var order:Dictionary=g.repair_own_state(seat,id)
		var target:Dictionary={} if order.is_empty() else _r359_repair_target(seat,p,order.kind,order.target)
		# Check next native installment; inherited priority purchases do
		# not get interrupted by an open-ended repair. Native cancellation
		# clears only that worker order, no refund or extra payment.
		if reserve.is_empty() or target.is_empty() or not _afford(p,[0,target.next_fee,0],reserve):
			g._stop_repair(a)
			_op_record(seat,"r359_native_repair_yield",int(order.get("target",-1)),id)
			canceled=true
	return canceled

func _r359_restore_after_battle(seat:int,p:Dictionary)->void:
	var g=match_state
	if not _r359_active_repairs(seat,p).is_empty():return
	var reserve:Array=_r359_repair_budget(seat,p)
	if reserve.is_empty():return
	var targets:Array=[]
	var keep:Dictionary=_r359_repair_target(seat,p,"keep",seat)
	# Repair meaningful accumulated damage, not every trivial hit.
	if not keep.is_empty() and keep.deficit>=32.:targets.append(keep)
	for index:int in g.sites.size():
		var target:Dictionary=_r359_repair_target(seat,p,"facility",index)
		if not target.is_empty() and target.deficit>=16. and target.hp/target.max_hp<=.90:targets.append(target)
	# Strategic keep first; then the most damaged production building.
	# Ties are stable by real native site index.
	targets.sort_custom(func(x,y):
		if x.kind!=y.kind:return x.kind=="keep"
		var xr:float=x.hp/x.max_hp;var yr:float=y.hp/y.max_hp
		return xr<yr if xr!=yr else x.index<y.index)
	var attempts:=0
	for target:Dictionary in targets:
		# Start only if the complete actual missing health could be paid
		# from present surplus while preserving normal army/claim fees.
		if not _afford(p,[0,target.full_fee,0],reserve):continue
		for id:int in _r359_repair_workers(seat,p,target):
			if attempts>=R359_REPAIR_MAX_NATIVE_TRIES:return
			attempts+=1
			# Only the original native paid-work API may set the order.
			# Acceptance is NOT a repair payment nor a claim of healed HP.
			if not g.begin_repair(seat,id,target.kind,target.index):continue
			_op_record(seat,"r359_native_repair_order",target.index,id)
			return

# Exact R102 second estate: native cap already permits two, but the
# inherited planner visits only the first farm. Preserve every prior
# paid/civic/military/repair decision and add one genuinely affordable
# sustainable food plot only after finite home berries are exhausted.
var r102_second_farm_due:Dictionary={}
var r102_second_farm_cursor:Dictionary={}

func _r102_second_farm_workers(seat:int,p:Dictionary)->Array:
	var g=match_state
	var ids:Array=[]
	for id:int in _workers(seat,p):
		var a:Dictionary=g.people[id]
		if not g.home_survey[seat].has(a.pos) or not _spare(seat,p,id):continue
		ids.append(id)
	return ids

func _r102_second_farm_plot(seat:int,p:Dictionary,ids:Array)->int:
	var g=match_state
	var candidates:Array=g.map.area(p.keep,18)
	candidates.sort_custom(func(x,y):
		var dx:int=g.map.distance(x-p.entry);var dy:int=g.map.distance(y-p.entry)
		if dx!=dy:return dx<dy
		var a:Vector2i=g.map.seat_local(x-p.entry,seat);var b:Vector2i=g.map.seat_local(y-p.entry,seat)
		return a.x<b.x if a.x!=b.x else a.y<b.y)
	var reserved:Dictionary=_r186_live_yard_mask(seat)
	var occupied:Dictionary={}
	for a:Dictionary in g.r435_exposed_people():
		if g._visible(seat,a.pos) and a.hp>0.:occupied[a.pos]=true
	var start:int=int(r102_second_farm_cursor.get(seat,0))
	var attempts:=0
	for i:int in mini(R186_FORESTRY_SCAN_BUDGET,candidates.size()):
		var index:int=posmod(start+i,candidates.size())
		var q:Vector2i=candidates[index]
		r102_second_farm_cursor[seat]=posmod(index+1,candidates.size())
		if not g.home_survey[seat].has(q) or not g._visible(seat,q) or g.map.distance(q-p.keep)<6:continue
		var mask:Array=g.site_footprint("farm",q)
		if mask.is_empty() or not g._clears_home_drive(p,mask):continue
		if mask.any(func(c):return not g.home_survey[seat].has(c) or not g._visible(seat,c) or not g._free(c) or g.live_flag_stock_at(c) or g.map.artery_cells.has(c) or reserved.has(c) or occupied.has(c)):continue
		if g.site_contact("farm",q).filter(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c) and g._free(c)).size()<g.farm_capacity():continue
		for id:int in ids:
			if attempts>=R186_FORESTRY_NATIVE_ATTEMPTS:return -1
			attempts+=1
			if g.build_open(seat,id,"farm",q):return g.sites.size()-1
	return -1

func _r102_second_farm(seat:int,p:Dictionary)->bool:
	var g=match_state
	if _satellite_first_flag()!=0 or not _selected(seat) or p.age<2 or p.age_ready>0 or p.guild_ready>0 or not g.estate_enabled() or g.farm_capacity()!=2:return false
	if _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat) or r165_plan.has(seat):return false
	if g.ticks<int(r102_second_farm_due.get(seat,0)):return false
	r102_second_farm_due[seat]=g.ticks+R186_FORESTRY_CHECK_TICKS
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field<4:return false
	if _reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat)).kind!="" or budget.get(seat,[0,0,0])!=[0,0,0]:return false
	var enemy:Dictionary=_visible_force(seat);var own:Dictionary=_current_force(seat,p)
	if enemy.siege_crew>0 or enemy.horse*2>own.spear or enemy.spear*2>own.bow or (enemy.bow>=2 and own.armour<2 and own.spear+own.bow+own.horse>=3) or enemy.spear+enemy.bow+enemy.horse+enemy.armour>ordinary.field:return false
	var farms:Array=[]
	for i:int in g.sites.size():
		var s:Dictionary=g.sites[i]
		if s.owner!=seat or s.kind!="farm" or s.hp<=0.:continue
		if not g.site_footprint("farm",s.pos).all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):return false
		farms.append(i)
	if farms.size()>2:return false
	var ids:Array=_r102_second_farm_workers(seat,p)
	if ids.is_empty():return false
	# AgeIII never needs the original guild farm again for research, so
	# the inherited civic planner misses the loss of the last productive
	# farm. Rebuild only a genuine prior completed visible home estate
	# which was destroyed, after the finite local food supply ran out.
	# The same bounded placement, paid fee and prior priorities apply.
	if farms.is_empty():
		if p.age!=3 or p.crop_delivered<=0 or g.farm_count(seat)!=0 or g.bank(seat)[0]>=2*_need(seat,p)[0]:return false
		var destroyed:bool=false
		for old:Dictionary in g.sites:
			if old.owner!=seat or old.kind!="farm" or not g._visible(seat,old.pos):continue
			if old.hp>0. or not old.done or not g.site_footprint("farm",old.pos).all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):continue
			var lost_crop:int=old.get("crop",-1)
			if lost_crop<0 or lost_crop>=g.stock.size() or not g._visible(seat,g.stock[lost_crop].pos):continue
			var historical:Dictionary=g.stock[lost_crop]
			if historical.owner==-1 and historical.left==0 and int(historical.get("produced",0))>0:destroyed=true;break
		if not destroyed:return false
		for id:int in p.stocks:
			var n:Dictionary=g.stock[id]
			if n.kind!=0 or n.source>=0:continue
			if not g._visible(seat,n.pos) or n.owner!=seat or n.left>0:return false
		# Do not spend the military reserve, future claim or one ordinary
		# civilian commitment on rebuilding the economy.
		var recovery_cost:Array=g.ESTATE_FARM_SPEC.cost
		var reserve:Array=_sum(ordinary.goal,g.WORKER_COST)
		if not _afford(p,recovery_cost,reserve):return false
		var before:Array=g.bank(seat)
		r102_second_farm_due[seat]=g.ticks+R186_FORESTRY_PLOT_TICKS
		var rebuild:int=_r102_second_farm_plot(seat,p,ids)
		if rebuild<0:return false
		_paid_civic(seat,"r102_paid_lost_farm_rebuild",rebuild,before,recovery_cost)
		_op_record(seat,"r102_paid_lost_farm_rebuild",rebuild,g.sites[rebuild].builder)
		return true
	if not g.sites[farms[0]].done:return false
	# Existing paid second farm keeps priority over another investment.
	if farms.size()==2:
		var i:int=farms[1];var s:Dictionary=g.sites[i]
		if not s.done:
			var builder:Dictionary=g.people.get(s.builder,{})
			if not builder.is_empty() and builder.hp>0. and builder.mode=="build" and builder.job==i:return false
			for id:int in ids.slice(0,R186_FORESTRY_NATIVE_ATTEMPTS):
				if g.resume_construction(seat,id,i):
					_op_record(seat,"r102_second_farm_resume",i,id);return true
			return false
		var crop:int=s.get("crop",-1)
		if crop<0 or crop>=g.stock.size() or not g._visible(seat,g.stock[crop].pos):return false
		var assigned:int=p.worker_ids.filter(func(id):var a:Dictionary=g.people[id];return a.hp>0. and a.mode=="gather" and a.job==crop).size()
		if assigned>=g.farm_capacity():return false
		for id:int in ids.slice(0,R186_FORESTRY_NATIVE_ATTEMPTS):
			if g.gather(seat,id,crop):
				_op_record(seat,"r102_second_farm_worker",i,id);return true
		return false
	if g.farm_count(seat)>=g.MAX_FARMS or p.crop_delivered<=0 or g.bank(seat)[0]>=2*_need(seat,p)[0]:return false
	var first:Dictionary=g.sites[farms[0]]
	var node:int=first.get("crop",-1)
	if node<0 or node>=g.stock.size() or not g._visible(seat,g.stock[node].pos) or int(g.stock[node].get("produced",0))<=0:return false
	if p.worker_ids.filter(func(id):var a:Dictionary=g.people[id];return a.hp>0. and a.mode=="gather" and a.job==node).size()!=g.farm_capacity():return false
	for id:int in p.stocks:
		var n:Dictionary=g.stock[id]
		if n.kind!=0 or n.source>=0:continue
		if not g._visible(seat,n.pos) or n.owner!=seat or n.left>0:return false
	var cost:Array=g.ESTATE_FARM_SPEC.cost
	if not _afford(p,cost,ordinary.goal):return false
	var before:Array=g.bank(seat)
	r102_second_farm_due[seat]=g.ticks+R186_FORESTRY_PLOT_TICKS
	var site:int=_r102_second_farm_plot(seat,p,ids)
	if site<0:return false
	_paid_civic(seat,"r102_paid_second_farm",site,before,cost)
	_op_record(seat,"r102_paid_second_farm",site,g.sites[site].builder)
	return true

# R102 established economy can support a larger ordinary force than
# the historical early army cap of nine. Only genuine fully staffed
# paid farms, current useful timber and substantial real surplus can
# fund up to three additional ordinary recruits. Existing emergency
# counters, siege/civic investment, repair, housing and civilian
# growth retain first priority; native cap/FIFO/fees still authoritative.
const R102_ESTABLISHED_FIELD_CAP:=12
func _r102_established_food(seat:int,p:Dictionary,growth:Dictionary)->bool:
	var g=match_state
	if growth.material_slots[0]<4 or p.crop_delivered<=0:return false
	var farms:=0
	for site:Dictionary in g.sites:
		if site.owner!=seat or site.kind!="farm" or site.hp<=0.:continue
		if not site.done or not g.site_footprint("farm",site.pos).all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):return false
		var crop:int=site.get("crop",-1)
		if crop<0 or crop>=g.stock.size() or not g._visible(seat,g.stock[crop].pos) or g.stock[crop].owner!=seat or int(g.stock[crop].get("produced",0))<=0:return false
		if p.worker_ids.filter(func(id):var a:Dictionary=g.people[id];return a.hp>0. and a.mode=="gather" and a.job==crop and g._visible(seat,a.pos)).size()!=g.farm_capacity():return false
		farms+=1
	return farms==2

# For an established R102 field of nine or more, the old emergency
# timber transition intentionally stopped before market recovery.
# A real completed market can still refill the ordinary/civilian
# budget when visibly depleted local timber offers no current supply.
# Use normal native paid quote/FIFO. Established market-backed
# reinforcements must retain a fully funded future quote; no invented slots.
var r102_late_wood_due:Dictionary={}
func _r102_late_wood(seat:int,p:Dictionary)->bool:
	var g=match_state
	if _satellite_first_flag()!=0 or not _selected(seat) or p.age!=3 or p.age_ready>0 or p.guild_ready>0 or g.worker_population(seat)<8 or p.worker_ready>0:return false
	if _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat) or r165_plan.has(seat):return false
	if g.ticks<int(r102_late_wood_due.get(seat,0)):return false
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field<9 or ordinary.field>=R102_ESTABLISHED_FIELD_CAP:return false
	var fee:Array=g.unit_spec(ordinary.kind).cost
	var reserve:Array=_sum(ordinary.goal,g.WORKER_COST)
	var full:Array=_sum(fee,reserve)
	var first_recovery:bool=g.bank(seat)[1]<ordinary.goal[1]
	var wanted_wood:int=ordinary.goal[1] if first_recovery else full[1]
	if g.bank(seat)[1]>=wanted_wood:return false
	r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_CHECK_TICKS
	if _reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat)).kind!="" or budget.get(seat,[0,0,0])!=[0,0,0]:return false
	var enemy:Dictionary=_visible_force(seat);var own:Dictionary=_current_force(seat,p)
	if enemy.siege_crew>0 or enemy.horse*2>own.spear or enemy.spear*2>own.bow or (enemy.bow>=2 and own.armour<2 and own.spear+own.bow+own.horse>=3) or enemy.spear+enemy.bow+enemy.horse+enemy.armour>ordinary.field:return false
	var growth:Dictionary=parallel_growth._stock(g,seat,p)
	if growth.material_slots[1]!=0 or not _r102_established_food(seat,p,growth):return false
	var timber:Dictionary=_r186_visible_timber(seat,p)
	if not timber.get("known",false) or timber.home_finite!=0 or timber.accessible_visible_neutral!=0 or timber.actual_wood_cargo!=0:return false
	# Do not speculate about an existing managed plantation's future
	# output or repurpose an already paid forestry plan.
	if g.woodlot_site(seat)>=0:return false
	var hall:int=_owned_facility(seat,"barracks")
	if hall<0 or not g.sites[hall].done or g.sites[hall].hp<=0. or not g._visible(seat,g.sites[hall].pos) or not g.sites[hall].queue.is_empty():return false
	var market:int=_owned_facility(seat,"market")
	if market<0:return false
	var site:Dictionary=g.sites[market]
	if site.owner!=seat or site.kind!="market" or not site.done or site.hp<=0. or not site.market_order.is_empty() or not g.site_footprint("market",site.pos).all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):return false
	# Preserve the original first ordinary-reserve recovery. The later
	# quote must attain the actual late-fee threshold, not merely the
	# ordinary goal; it must retain all spend/reserve AND allow a future
	# replenishment after training. Native bank/ticks alone grant credit.
	var retained:Array=reserve if first_recovery else full
	for kind:int in [2,0]:
		var quote:Dictionary=g.market_quote(kind,1)
		if quote.is_empty() or g.bank(seat)[kind]<retained[kind]+quote.paid or g.bank(seat)[1]+quote.amount<wanted_wood:continue
		var other:int=0 if kind==2 else 2
		if g.bank(seat)[other]<retained[other]:continue
		if not first_recovery:
			var after_quote:Array=g.bank(seat)
			after_quote[kind]-=quote.paid
			if not _r102_funded_wood_quote(after_quote,full,fee[1]):continue
		var before:Array=g.bank(seat)
		r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_PLOT_TICKS
		if not g.market_trade(seat,market,kind,1):return false
		_civic(seat,"realm_market_trade",market)
		_op_record(seat,"r102_established_paid_wood_exchange",market,-1)
		market_receipts.append({"tick":g.ticks,"seat":seat,"kind":"exchange","site":market,"before":before,"after":g.bank(seat),"quote":site.market_order.duplicate(true),"r102_established":true,"reserve":retained.duplicate(),"full_reinforcement_topup":not first_recovery})
		return true
	return false

# Only current bank surplus may fund a normal wood replenishment.
# The quoted amount must replace at least the just-evaluated native fee.
func _r102_funded_wood_quote(bank_now:Array,full:Array,wood_fee:int)->bool:
	var g=match_state
	for kind:int in [2,0]:
		var quote:Dictionary=g.market_quote(kind,1)
		if quote.is_empty() or quote.amount<wood_fee:continue
		var other:int=0 if kind==2 else 2
		if bank_now[kind]>=full[kind]+quote.paid and bank_now[other]>=full[other]:return true
	return false

func _r102_market_timber_ready(seat:int,p:Dictionary,full:Array,wood_fee:int)->bool:
	var g=match_state
	var timber:Dictionary=_r186_visible_timber(seat,p)
	if not timber.get("known",false) or timber.home_finite!=0 or timber.accessible_visible_neutral!=0 or timber.actual_wood_cargo!=0 or g.woodlot_site(seat)>=0:return false
	var market:int=_owned_facility(seat,"market")
	if market<0:return false
	var site:Dictionary=g.sites[market]
	if site.owner!=seat or site.kind!="market" or not site.done or site.hp<=0. or not site.market_order.is_empty() or not g.site_footprint("market",site.pos).all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):return false
	return _r102_funded_wood_quote(g.bank(seat),full,wood_fee)

# Established R102 farms cannot sustain reinforcements if the only
# genuine renewable timber job is silently excluded (one managed slot)
# and every depleted plantation is left unreseeded at field nine.
# Reuse the native paid replant transaction on the already owned plot;
# never count future growth as timber or change the ordinary price/cap.
func _r102_late_managed_replant(seat:int,p:Dictionary)->bool:
	var g=match_state
	if _satellite_first_flag()!=0 or not _selected(seat) or p.age!=3 or p.age_ready>0 or p.guild_ready>0 or g.worker_population(seat)<8 or p.worker_ready>0:return false
	if _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat) or r165_plan.has(seat):return false
	if g.ticks<int(r102_late_wood_due.get(seat,0)):return false
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field<9 or ordinary.field>=R102_ESTABLISHED_FIELD_CAP:return false
	if _reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat)).kind!="" or budget.get(seat,[0,0,0])!=[0,0,0]:return false
	var enemy:Dictionary=_visible_force(seat);var own:Dictionary=_current_force(seat,p)
	if enemy.siege_crew>0 or enemy.horse*2>own.spear or enemy.spear*2>own.bow or (enemy.bow>=2 and own.armour<2 and own.spear+own.bow+own.horse>=3) or enemy.spear+enemy.bow+enemy.horse+enemy.armour>ordinary.field:return false
	var growth:Dictionary=parallel_growth._stock(g,seat,p)
	if growth.material_slots[1]!=0 or not _r102_established_food(seat,p,growth):return false
	var timber:Dictionary=_r186_visible_timber(seat,p)
	if not timber.get("known",false) or timber.home_finite!=0 or timber.accessible_visible_neutral!=0 or timber.actual_wood_cargo!=0:return false
	var hall:int=_owned_facility(seat,"barracks")
	if hall<0 or not g.sites[hall].done or not g._live_hall_site(g.sites[hall]) or not g._visible(seat,g.sites[hall].pos) or not g.sites[hall].queue.is_empty():return false
	var site:int=g.woodlot_site(seat)
	if site<0 or not g.woodlot_replant_available(seat,site):return false
	var plot:Dictionary=g.sites[site]
	var mask:Array=g.site_footprint("woodlot",plot.pos)
	if mask.is_empty() or not mask.all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):return false
	if int(p.get("managed_wood_delivered",0))<=0:return false
	var ids:Array=_idle(seat,p)
	if ids.is_empty():return false
	var before:Array=g.bank(seat)
	var cost:Array=g.WOODLOT_REPLANT_COST.duplicate()
	var reserve:Array=_sum(_sum(ordinary.goal,g.WORKER_COST),g.unit_spec(ordinary.kind).cost)
	reserve[1]=before[1] # no wood payment or hypothetical bank credit
	if cost[1]!=0 or not _afford(p,cost,reserve):return false
	var generation:int=int(g.stock[plot.timber].generation)
	r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_PLOT_TICKS
	for id:int in ids.slice(0,R186_FORESTRY_NATIVE_ATTEMPTS):
		if not g.replant_woodlot(seat,id,site):continue
		_r186_paid_forestry(seat,"r186_paid_woodlot_reseed",site,id,before,cost,reserve,{"field":ordinary.field,"r102_established":true,"actual_visible_timber":timber},mask,generation)
		_r186_note_forestry(seat,"actual_paid_reseed")
		return true
	return false

# Mature R102 can exhaust all finite home material long BEFORE it
# runs out of cash, leaving most villagers idle while a single farm
# accumulates food. The old field<9 forestry and low-food farm gates
# miss this case. Recover real production using actual idle home
# workers, not artificial stock, new slots or a cheaper fee. Existing
# inherited civic, defence, repair, two-farm/reseed rules stay first.
func _r102_recover_idle_industry(seat:int,p:Dictionary)->bool:
	var g=match_state
	if _satellite_first_flag()!=0 or not _selected(seat) or p.age!=3 or p.age_ready>0 or p.guild_ready>0 or p.worker_ready>0:return false
	if _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat) or r165_plan.has(seat) or r102_tactical_reform.plans.has(seat):return false
	if g.ticks<int(r102_late_wood_due.get(seat,0)):return false
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	var field:int=int(ordinary.field)
	if field<9 or field-_r165_guard_ids(seat).size()<4:return false
	if _reserve_need(seat,p,field,_farm(p),g.siege_workshop(seat)).kind!="" or budget.get(seat,[0,0,0])!=[0,0,0]:return false
	var seen:Dictionary=_visible_force(seat)
	if seen.spear+seen.bow+seen.horse+seen.armour+seen.siege_crew>0:return false
	if not _r359_active_repairs(seat,p).is_empty():return false
	var ids:Array=_idle(seat,p)
	if ids.size()<3:return false
	var work:Dictionary=parallel_growth._stock(g,seat,p)
	if work.active>g.worker_population(seat)-3:return false
	# Before a new commitment, finish the last genuinely visible,
	# unassigned finite home bundle even when it is below the inherited
	# 32-unit sustainable-slot census. No route guessing across fog.
	var tails:Array=[]
	var finite:Array=[0,0,0]
	for id:int in p.stocks:
		var n:Dictionary=g.stock[id]
		if n.source>=0 or n.has("farm_site") or n.has("woodlot_site"):continue
		if not g._visible(seat,n.pos) or n.owner!=seat or n.kind<0 or n.kind>2:return false
		finite[n.kind]+=int(n.left)
		if n.left<=0 or n.left>=parallel_growth.MIN_STOCK_PER_SLOT or int(work.assigned.get(id,0))>0:continue
		tails.append(n)
	tails.sort_custom(func(x,y):return x.kind>y.kind if x.kind!=y.kind else x.id<y.id)
	var probes:=0
	for n:Dictionary in tails:
		for id:int in ids:
			if probes>=parallel_growth.MAX_GATHER_PROBES:break
			probes+=1
			if not g.gather(seat,id,n.id):continue
			_op_record(seat,"r102_idle_home_tail_employment",n.id,id)
			r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_CHECK_TICKS
			return true
		if probes>=parallel_growth.MAX_GATHER_PROBES:break
	if finite[1]!=0 or finite[2]!=0:return false
	var timber:Dictionary=_r186_visible_timber(seat,p)
	if not timber.get("known",false) or timber.home_finite!=0 or timber.accessible_visible_neutral!=0:return false
	# Real paid production and current visible ownership. If a farm is
	# lost or unfinished, its existing native recovery takes precedence.
	var farm_count:int=g.farm_count(seat)
	if farm_count<1 or farm_count>2 or p.crop_delivered<=0:return false
	var productive:=0
	for i:int in g.sites.size():
		var site:Dictionary=g.sites[i]
		if site.owner!=seat or site.kind!="farm" or site.hp<=0.:continue
		if not site.done or not g.site_footprint("farm",site.pos).all(func(q):return g.home_survey[seat].has(q) and g._visible(seat,q)):return false
		var crop:int=site.get("crop",-1)
		if crop<0 or not g._visible(seat,g.stock[crop].pos) or g.stock[crop].owner!=seat or int(g.stock[crop].get("produced",0))<=0:return false
		if p.worker_ids.filter(func(id):var a:Dictionary=g.people[id];return a.hp>0. and a.mode=="gather" and a.job==crop and g._visible(seat,a.pos)).size()!=g.farm_capacity():return false
		productive+=1
	if productive!=farm_count:return false
	var reserve:Array=_sum(_sum(ordinary.goal,g.WORKER_COST),g.unit_spec(ordinary.kind).cost)
	var own:Dictionary=_current_force(seat,p)
	if own.horse>=2:reserve=_sum(reserve,g.unit_spec("horse").cost)
	# Restore wood before diverting real scarce building timber. Keep
	# the next two genuine reseeds funded in addition to all above.
	reserve=_sum(reserve,_sum(g.WOODLOT_REPLANT_COST,g.WOODLOT_REPLANT_COST))
	var before:Array=g.bank(seat)
	var plot:int=g.woodlot_site(seat)
	if plot<0:
		# Preserve established two-farm market/reinforcement policy;
		# this is the actual one-farm severe-idle case it misses.
		if farm_count!=1 or timber.actual_wood_cargo!=0 or not g.woodlot_available(seat):return false
		var fee:Array=g.WOODLOT_SPEC.cost
		reserve[1]=maxi(reserve[1],int(before[1]))
		if not _afford(p,fee,reserve):return false
		r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_CHECK_TICKS
		if not _r186_try_plant(seat,p,ids,before,fee,reserve,{"field":field,"idle_home_workers":ids.size(),"r102_idle_industry":true,"finite":finite,"actual_visible_timber":timber}):return false
		r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_PLOT_TICKS
		return true
	var site:Dictionary=g.sites[plot]
	var mask:Array=g.site_footprint("woodlot",site.pos)
	if site.owner!=seat or site.hp<=0. or mask.is_empty() or not mask.all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):return false
	if not site.done or not site.has("timber"):return false
	var node:int=site.timber
	if not g._visible(seat,g.stock[node].pos) or g.stock[node].owner!=seat:return false
	if g.stock[node].left>0:
		# Use a real productive existing paid plot before constructing any
		# further industry. Native exclusivity/route owns the gather.
		if not p.worker_ids.any(func(id):var a:Dictionary=g.people[id];return a.hp>0. and a.mode=="gather" and a.job==node):
			for id:int in ids.slice(0,R186_FORESTRY_NATIVE_ATTEMPTS):
				if not g.gather(seat,id,node):continue
				_op_record(seat,"r102_idle_home_woodlot_employment",node,id)
				r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_CHECK_TICKS
				return true
	if int(p.get("managed_wood_delivered",0))<=0:return false
	if g.stock[node].left==0 and timber.actual_wood_cargo==0 and g.woodlot_replant_available(seat,plot):
		var fee:Array=g.WOODLOT_REPLANT_COST
		var seed_reserve:Array=reserve.duplicate()
		seed_reserve[1]=maxi(seed_reserve[1],int(before[1]))
		if not _afford(p,fee,seed_reserve):return false
		r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_CHECK_TICKS
		for id:int in ids.slice(0,R186_FORESTRY_NATIVE_ATTEMPTS):
			if not g.replant_woodlot(seat,id,plot):continue
			_r186_paid_forestry(seat,"r186_paid_woodlot_reseed",plot,id,before,fee,seed_reserve,{"field":field,"idle_home_workers":ids.size(),"r102_idle_industry":true,"finite":finite,"actual_visible_timber":timber},mask,int(g.stock[node].generation))
			r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_PLOT_TICKS
			return true
		return false
	# A second farm is useful even with a large food bank when a real
	# visible paid market can exchange that surplus and idle residents
	# have no remaining finite jobs. Require actual verified timber
	# delivery first so the cost doesn't strand wood industry.
	if farm_count!=1 or finite[0]!=0 or g.bank(seat)[0]<2*_need(seat,p)[0] or ids.size()<3:return false
	var market:int=_owned_facility(seat,"market")
	if market<0:return false
	var m:Dictionary=g.sites[market]
	if m.owner!=seat or m.kind!="market" or not m.done or m.hp<=0. or not g.site_footprint("market",m.pos).all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):return false
	var fee:Array=g.ESTATE_FARM_SPEC.cost
	if not _afford(p,fee,reserve):return false
	r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_CHECK_TICKS
	var new_farm:int=_r102_second_farm_plot(seat,p,ids)
	if new_farm<0:return false
	_paid_civic(seat,"r102_paid_idle_market_farm",new_farm,before,fee)
	_op_record(seat,"r102_paid_idle_market_farm",new_farm,g.sites[new_farm].builder)
	r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_PLOT_TICKS
	return true

# Native R102 production bottleneck: actual finite timber capacity can
# remain positive yet be saturated/overbooked while wood bank cannot
# fund an ordinary recruit+claim. Preserve the old emergency depletion
# transition and all existing production/worker/repair priorities. One
# eligible ordinary resident, paid native forestry, no new saved state.
func _r102_sustainable_timber_offer(seat:int,p:Dictionary)->Dictionary:
	var g=match_state
	if _satellite_first_flag()!=0 or not _selected(seat) or p.age!=3 or p.age_ready>0 or p.guild_ready>0 or p.worker_ready>0 or g.worker_population(seat)<8:return {}
	if g.ticks<int(r102_late_wood_due.get(seat,0)) or _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat) or r165_plan.has(seat) or r102_tactical_reform.plans.has(seat) or not _r359_active_repairs(seat,p).is_empty():return {}
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	var own:Dictionary=_current_force(seat,p);var seen:Dictionary=_visible_force(seat)
	if ordinary.field<4 or own.spear<1 or own.bow<1 or ordinary.field-_r165_guard_ids(seat).size()<3 or seen.siege_crew>0 or (seen.bow>=2 and own.armour<2 and own.spear+own.bow+own.horse>=3):return {}
	if _reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat)).kind!="" or budget.get(seat,[0,0,0])!=[0,0,0]:return {}
	var hall:int=_owned_facility(seat,"barracks")
	if hall<0 or not g.sites[hall].done or not g._live_hall_site(g.sites[hall]) or not g._visible(seat,g.sites[hall].pos):return {}
	var before:Array=g.bank(seat)
	# Actual W scarcity, not a speculative future shortage. Pay no wood.
	if before[1]>=ordinary.goal[1] or _afford(p,_sum(g.unit_spec("spear").cost,g.CLAIM_PRICE)) or _afford(p,_sum(g.unit_spec("bow").cost,g.CLAIM_PRICE)):return {}
	var work:Dictionary=parallel_growth._stock(g,seat,p)
	if work.active<g.worker_population(seat)-2 or work.material_slots[0]<2:return {}
	var plot:int=g.woodlot_site(seat)
	var action:String="plant";var fee:Array=g.WOODLOT_SPEC.cost.duplicate()
	if plot>=0:
		var site:Dictionary=g.sites[plot]
		if site.owner!=seat or site.hp<=0. or not site.done or not site.has("timber") or not g.site_footprint("woodlot",site.pos).all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):return {}
		var node:int=site.timber
		if node<0 or node>=g.stock.size() or not g._visible(seat,g.stock[node].pos) or g.stock[node].owner!=seat:return {}
		if g.stock[node].left>0:
			if p.worker_ids.any(func(id):var a:Dictionary=g.people[id];return a.hp>0. and a.mode=="gather" and a.job==node):return {}
			action="work";fee=[0,0,0]
		elif g.woodlot_replant_available(seat,plot):action="reseed";fee=g.WOODLOT_REPLANT_COST.duplicate()
		else:return {}
	else:
		# First finish genuinely useful finite timber capacity. The old
		# emergency policy still owns zero-slot/fully exhausted cases.
		if not g.woodlot_available(seat) or work.material_slots[1]<=0 or work.nodes.any(func(n):return n.material==1):return {}
	var redundant:Array=[];var total_wood:=0
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0. or a.mode!="gather" or a.job<0 or a.job>=g.stock.size() or not g._visible(seat,a.pos):continue
		var n:Dictionary=g.stock[a.job]
		if n.owner!=seat or n.kind!=1 or n.source>=0 or n.id not in p.stocks or n.left<=0 or n.has("woodlot_site") or not g._visible(seat,n.pos):continue
		total_wood+=1
		var slots:int=mini(parallel_growth.HOME_NODE_WORKERS,int(n.left/parallel_growth.MIN_STOCK_PER_SLOT))
		var assigned:int=int(work.assigned.get(n.id,0))
		# Never steal the last finite collector or any carried/worked load.
		if assigned>=2 and assigned>slots and a.cargo==0 and a.phase=="seek" and a.work<=0. and g.home_survey[seat].has(a.pos):redundant.append(id)
	if total_wood<2:return {}
	if action=="plant" and total_wood<int(work.material_slots[1]):return {}
	var ids:Array=_idle(seat,p)
	if ids.is_empty():ids=redundant
	if ids.is_empty():return {}
	var reserve:Array=_sum(_sum(ordinary.goal,g.WORKER_COST),_sum(g.WOODLOT_REPLANT_COST,g.WOODLOT_REPLANT_COST))
	reserve[1]=before[1]
	if fee[1]!=0 or not _afford(p,fee,reserve):return {}
	return {"action":action,"plot":plot,"ids":ids,"fee":fee,"reserve":reserve,"bank":before,"field":ordinary.field,"wood_slots":work.material_slots[1],"actual_wood_workers":total_wood,"actual_redundant_seek_workers":redundant.duplicate()}

func _r102_sustainable_timber(seat:int,p:Dictionary)->bool:
	var g=match_state
	var offer:Dictionary=_r102_sustainable_timber_offer(seat,p)
	if offer.is_empty():return false
	var info:Dictionary=offer.duplicate(true);info["r102_sustainable_timber"]=true
	var plot:int=offer.plot
	if offer.action=="plant":
		# Existing full home mask, plot cursor, visible contacts, three
		# native route attempts and ordinary transactional cost authority.
		r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_CHECK_TICKS
		if not _r186_try_plant(seat,p,offer.ids,offer.bank,offer.fee,offer.reserve,info):return false
		r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_PLOT_TICKS
		return true
	var site:Dictionary=g.sites[plot]
	var node:int=site.timber
	if offer.action=="work":
		for id:int in offer.ids.slice(0,R186_FORESTRY_NATIVE_ATTEMPTS):
			if not g.gather(seat,id,node):continue
			_op_record(seat,"r102_sustainable_woodlot_work",node,id)
			r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_CHECK_TICKS
			return true
		return false
	var mask:Array=g.site_footprint("woodlot",site.pos)
	r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_CHECK_TICKS
	for id:int in offer.ids.slice(0,R186_FORESTRY_NATIVE_ATTEMPTS):
		if not g.replant_woodlot(seat,id,plot):continue
		_r186_paid_forestry(seat,"r186_paid_woodlot_reseed",plot,id,offer.bank,offer.fee,offer.reserve,info,mask,int(g.stock[node].generation))
		r102_late_wood_due[seat]=g.ticks+R186_FORESTRY_PLOT_TICKS
		return true
	return false

func _r102_late_force(seat:int,p:Dictionary)->bool:
	var g=match_state
	if _satellite_first_flag()!=0 or not _selected(seat) or p.age!=3 or p.age_ready>0 or p.guild_ready>0 or g.worker_population(seat)<8 or p.worker_ready>0:return false
	if _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat) or r165_plan.has(seat):return false
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field<9 or ordinary.field>=R102_ESTABLISHED_FIELD_CAP:return false
	if _reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat)).kind!="" or budget.get(seat,[0,0,0])!=[0,0,0]:return false
	var enemy:Dictionary=_visible_force(seat);var own:Dictionary=_current_force(seat,p)
	if enemy.siege_crew>0 or enemy.horse*2>own.spear or enemy.spear*2>own.bow or (enemy.bow>=2 and own.armour<2 and own.spear+own.bow+own.horse>=3) or enemy.spear+enemy.bow+enemy.horse+enemy.armour>ordinary.field:return false
	var growth:Dictionary=parallel_growth._stock(g,seat,p)
	if not _r102_established_food(seat,p,growth):return false
	var hall:int=_owned_facility(seat,"barracks")
	if hall<0:return false
	var s:Dictionary=g.sites[hall]
	if not s.done or s.hp<=0. or not g._visible(seat,s.pos) or not s.queue.is_empty():return false
	var fee:Array=g.unit_spec(ordinary.kind).cost
	# Keep the next ordinary recruit, claim and one native civilian fee
	# after this additional purchase; never spend the last reinforcement
	# or housing-growth reserve simply to reach the strategic target.
	var reserve:Array=_sum(ordinary.goal,g.WORKER_COST)
	if not _afford(p,fee,reserve):return false
	if growth.material_slots[1]<2:
		if growth.material_slots[1]==1:
			# A real productive exclusive plantation is precisely one
			# material slot. Keep two real reseed fees funded (enough
			# for the ordinary 38W archer as well as the 20W spear).
			# Current bank alone pays training; no expected timber.
			var managed:Dictionary=parallel_growth.r366_managed_timber(g,seat,p)
			if managed.is_empty() or int(managed.remaining)<=0:return false
			var replant:Array=g.WOODLOT_REPLANT_COST
			reserve=_sum(reserve,_sum(replant,replant))
			if not _afford(p,fee,reserve):return false
		# A paid accessible market may replace zero actual timber slots
		# only when there is no known alternative. Never count hypothetical
		# or queued deliveries. Keep a normal replenishment funded after
		# this additional recruit as well as its full native reserve.
		elif not _r102_market_timber_ready(seat,p,_sum(fee,reserve),fee[1]):return false
	var population:int=p.troop_ids.filter(func(id):return g.people[id].hp>0.).size()
	for f:Dictionary in g.sites:
		if f.owner==seat:population+=f.queue.size()
	if population>=g.troop_cap(seat):return false
	var before:Array=g.bank(seat)
	if not _try_recruit(seat,p,hall,ordinary.kind):return false
	_op_record(seat,"r102_established_paid_reinforcement",hall,-1)
	military_receipts.append({"tick":g.ticks,"seat":seat,"kind":"r102_established_paid_reinforcement","role":ordinary.kind,"site":hall,"before":before,"after":g.bank(seat),"fee":fee.duplicate(),"reserve":reserve.duplicate(),"field":ordinary.field,"native_cap":g.troop_cap(seat),"target":R102_ESTABLISHED_FIELD_CAP})
	return true

# A paid ordinary barracks recruit used to end the entire civilian
# decision, even when the Keep's independent native worker queue was
# idle and the bank could sustain both. Permit one additional normal
# resident in this EXACT mature, peaceful R102 case: paid mixed army,
# existing useful employment, actual housing headroom, and enough bank
# LEFT OVER for TWO further ordinary fees plus claim. No recruit is
# delayed, no existing worker/guard is reassigned, no new cap or state.
func _r102_paid_parallel_hire(seat:int,p:Dictionary,hall:int,ordinary:Dictionary,before:Array)->bool:
	var g=match_state
	if _satellite_first_flag()!=0 or not _selected(seat) or p.age!=3 or p.age_ready>0 or p.guild_ready>0 or p.worker_ready>0:return false
	if g.ticks<int(parallel_growth.due.get(seat,0)) or _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat) or r165_plan.has(seat):return false
	var field:int=int(ordinary.field)
	var pop:int=g.worker_population(seat)
	if field<4 or field>=9 or pop<8 or pop>=mini(12,g.worker_cap(seat)):return false
	if field-_r165_guard_ids(seat).size()<4:return false
	var own:Dictionary=_current_force(seat,p)
	var seen:Dictionary=_visible_force(seat)
	if own.spear<1 or own.bow<1 or seen.spear+seen.bow+seen.horse+seen.armour+seen.siege_crew>0:return false
	if _reserve_need(seat,p,field,_farm(p),g.siege_workshop(seat)).kind!="" or budget.get(seat,[0,0,0])!=[0,0,0]:return false
	if hall<0 or hall!=_owned_facility(seat,"barracks"):return false
	var site:Dictionary=g.sites[hall]
	if site.owner!=seat or not site.done or not g._live_hall_site(site) or not g._visible(seat,site.pos) or site.queue.size()!=1 or site.queue[0].kind!=ordinary.kind:return false
	if ordinary.kind not in ["spear","bow"]:return false
	var military_fee:Array=g.unit_spec(ordinary.kind).cost
	var bank:Array=g.bank(seat)
	if not range(3).all(func(k):return before[k]-bank[k]==military_fee[k]):return false
	var work:Dictionary=parallel_growth._stock(g,seat,p)
	if work.slots<=pop or work.active<pop or work.nodes.is_empty() or work.material_slots[0]<2 or work.material_slots[1]<2 or not _idle(seat,p).is_empty():return false
	var reserve:Array=_sum(ordinary.goal,military_fee)
	var fee:Array=g.WORKER_COST
	if not _afford(p,fee,reserve):return false
	if not g.hire_worker(seat):return false
	_paid_civic(seat,"r102_paid_parallel_worker",pop,bank,fee)
	_op_record(seat,"competitive_paid_worker",pop,-1)
	parallel_growth.due[seat]=g.ticks+parallel_growth.DECISION_COOLDOWN
	parallel_growth._record(g,seat,"paid_worker",{"population":pop,"capacity":g.worker_cap(seat),"target":mini(12,int(work.slots)),"demand":work.slots,"field":field,"before":bank,"after":g.bank(seat),"cost":fee.duplicate(),"reserve":reserve,"ready":p.worker_ready,"r102_parallel_recruit":true,"ordinary_kind":ordinary.kind,"ordinary_fee":military_fee.duplicate(),"actual_hall":hall})
	return true


# Convert only real current FOOD surplus at an already-paid, live,
# visible home market. A target shortfall is computed from actual
# research fee plus the exact replacement/civilian margin; incoming
# quotes are never credited until the normal native market tick.
# Do not spend on a new market or surrender emergency troop/worker
# money for a speculative technology. No separate reservation state.
func _r401_research_topup(seat:int,p:Dictionary,branch:String,cost:Array,margin:Array,ordinary:Dictionary)->bool:
	var g=match_state
	var market:int=_owned_facility(seat,"market")
	if market<0:return false
	var site:Dictionary=g.sites[market]
	if site.owner!=seat or site.kind!="market" or not site.done or site.hp<=0. or not site.market_order.is_empty() or not g.site_footprint("market",site.pos).all(func(q):return g.home_survey[seat].has(q) and g._visible(seat,q)):return false
	var immediate:Array=_sum(ordinary.goal,g.WORKER_COST)
	if branch=="cavalry":immediate=_sum(immediate,g.unit_spec("horse").cost)
	var full:Array=_sum(cost,margin)
	var before:Array=g.bank(seat)
	if not range(3).all(func(k):return before[k]>=immediate[k]):return false
	# These are the only two real deficits a surplus-food exchange
	# can solve. Prefer iron first; the finite ordinary wood collectors
	# still get their usual time and the market can only queue one lot.
	for target:int in [2,1]:
		if before[target]>=full[target]:continue
		var quote:Dictionary=g.market_quote(0,target)
		if quote.is_empty() or int(quote.amount)<=0 or before[0]<full[0]+int(quote.paid):continue
		if not g.market_trade(seat,market,0,target):return false
		_civic(seat,"realm_market_trade",market)
		_op_record(seat,"r401_paid_research_exchange",market)
		market_receipts.append({"tick":g.ticks,"seat":seat,"kind":"exchange","site":market,"before":before,"after":g.bank(seat),"quote":site.market_order.duplicate(true)})
		return true
	return false

# R401 AI military doctrine: only the last otherwise-unused native
# economy decision can fund research, and only for an actual living
# infantry/cavalry composition. Reserve real replacement troops,
# a claim, a civilian and any currently needed housing/forestry upkeep.
# Native R401 owns the branch, tier, age, completed hall, fee and timer.
# No new strategic state, altered damage, production or receipt schema.
func _r102_paid_research(seat:int,p:Dictionary)->bool:
	var g=match_state
	if not g.r401_research_scope() or not _selected(seat) or p.age<2 or p.age_ready>0 or p.guild_ready>0:return false
	# A pending Keep worker is ALREADY fully paid by native hire.
	# On the next otherwise-unused decision research may use its
	# independent queue, but the complete margin still protects an
	# additional worker and ordinary military replacements. The
	# native worker_ready timer is neither inspected for credit nor changed.
	if _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat) or r165_plan.has(seat) or r102_tactical_reform.plans.has(seat) or not _r359_active_repairs(seat,p).is_empty():return false
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	var field:int=int(ordinary.field)
	if field<6 or field-_r165_guard_ids(seat).size()<5:return false
	var seen:Dictionary=_visible_force(seat)
	if seen.spear+seen.bow+seen.horse+seen.armour+seen.siege_crew>0:return false
	var own:Dictionary=_current_force(seat,p)
	var infantry:int=own.spear+own.bow+own.armour
	var cavalry:int=own.horse
	if not _reserve_need(seat,p,field,_farm(p),g.siege_workshop(seat)).kind.is_empty() or budget.get(seat,[0,0,0])!=[0,0,0]:return false
	if p.troop_ids.any(func(id):return counter_active.has(id)):return false
	var pop:int=g.worker_population(seat)
	var work:Dictionary=parallel_growth._stock(g,seat,p)
	if pop<8 or work.active<pop-1 or not _idle(seat,p).is_empty() or work.material_slots[0]<2:return false
	for s:Dictionary in g.sites:
		if s.owner==seat and s.hp>0. and not s.done:return false
	# Reserve BOTH next ordinary replacements using the more expensive
	# component of each actual role; no prediction of a future treasury.
	var spear:Array=g.unit_spec("spear").cost
	var bow:Array=g.unit_spec("bow").cost
	var replacement:Array=[]
	for k:int in 3:replacement.append(maxi(int(spear[k]),int(bow[k])))
	var reserve:Array=_sum(_sum(replacement,replacement),_sum(g.CLAIM_PRICE,g.WORKER_COST))
	reserve[2]=maxi(int(reserve[2]),40)
	var paid_population:int=pop+(1 if p.worker_ready>0 else 0)
	if paid_population>=g.worker_cap(seat) and work.slots>paid_population:
		reserve=_sum(reserve,g._building_spec("housing").cost)
	if work.material_slots[1]<2:
		var timber:Dictionary=parallel_growth.r366_managed_timber(g,seat,p)
		if work.material_slots[1]!=1 or timber.is_empty():return false
		reserve=_sum(reserve,_sum(g.WOODLOT_REPLANT_COST,g.WOODLOT_REPLANT_COST))
	var dominant_cavalry:bool=cavalry>=3 and cavalry>infantry
	var branches:Array=["cavalry","infantry"] if dominant_cavalry else ["infantry","cavalry"]
	var pending:Dictionary=g.r401_research_jobs.get(seat,{})
	if not pending.is_empty():
		# While a real TierI is paid and pending, AgeIII can fund only
		# its same branch's actual next tier. Current project/timing
		# remain untouched; higher-priority economy always wins.
		if p.age<3 or int(pending.tier)!=1:return false
		branches=[pending.branch]
	for branch:String in branches:
		if (branch=="infantry" and infantry<4) or (branch=="cavalry" and cavalry<2):continue
		var facility:String=String(g.R401_RESEARCH[branch].facility)
		var site:int=_owned_facility(seat,facility)
		var row:Dictionary=g.r401_research_offer(seat,site)
		var margin:Array=reserve.duplicate()
		if branch=="cavalry":margin=_sum(margin,g.unit_spec("horse").cost)
		if not pending.is_empty():
			if site!=int(pending.facility) or row.is_empty() or row.get("pending",{})!=pending:return false
			var next_cost:Array=g.R401_RESEARCH[branch].costs[1]
			return _r401_research_topup(seat,p,branch,next_cost,margin,ordinary)
		if row.is_empty() or row.get("complete",false) or not row.get("age_ok",false):continue
		if not row.get("available",false) or not _afford(p,row.cost,margin):
			if _r401_research_topup(seat,p,branch,row.cost,margin,ordinary):return true
			# A majority cavalry army should not spend its scarce research
			# materials on a cheaper secondary branch while its real
			# native cavalry upgrade is still age-eligible and unfunded.
			# Ordinary worker/defense/recruit priorities ran before this.
			if dominant_cavalry and branch=="cavalry":return false
			continue
		var before:Array=g.bank(seat)
		if not g.r401_begin_research(seat,site):continue
		_paid_civic(seat,"r401_paid_military_research",site,before,row.cost)
		_op_record(seat,"paid_military_research",site)
		return true
	return false

# Mature R102 already pays a native population system (14 soldiers,
# +6 per actually completed house); the earlier field-12 policy was
# just an emergency-budget limit. A proven productive Age III economy
# can buy one more normal rank at a time after every existing decision.
# One modest paid military house may enable a second pair; never fill
# six housing bonuses on speculative income or alter native costs/caps.
const R102_PAID_EXTENDED_FIELD:=16
func _r102_paid_extended_force(seat:int,p:Dictionary)->bool:
	var g=match_state
	if _satellite_first_flag()!=0 or not _selected(seat) or p.age!=3 or p.age_ready>0 or p.guild_ready>0 or p.worker_ready>0 or g.worker_population(seat)<10:return false
	if _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat) or r165_plan.has(seat) or r102_tactical_reform.plans.has(seat) or not _r359_active_repairs(seat,p).is_empty():return false
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field<R102_ESTABLISHED_FIELD_CAP or ordinary.field>=R102_PAID_EXTENDED_FIELD or ordinary.field-_r165_guard_ids(seat).size()<8:return false
	if _reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat)).kind!="" or budget.get(seat,[0,0,0])!=[0,0,0]:return false
	var own:Dictionary=_current_force(seat,p)
	var seen:Dictionary=_visible_force(seat)
	if own.spear<2 or own.bow<2 or seen.spear+seen.bow+seen.horse+seen.armour+seen.siege_crew>0:return false
	var work:Dictionary=parallel_growth._stock(g,seat,p)
	if not _r102_established_food(seat,p,work) or work.active<5:return false
	var timber:Dictionary=parallel_growth.r366_managed_timber(g,seat,p)
	if timber.is_empty() or int(timber.remaining)<=0 or int(p.get("managed_wood_delivered",0))<g.WOODLOT_BATCH:return false
	# No expanded field while any local paid construction, production,
	# research, or immediate worker reserve has priority. The normal
	# placement/native queues own all capacity and actual routes.
	var hall:int=_owned_facility(seat,"barracks")
	if hall<0:return false
	var s:Dictionary=g.sites[hall]
	if not s.done or not g._live_hall_site(s) or not g._visible(seat,s.pos) or not s.queue.is_empty():return false
	var population:int=p.troop_ids.filter(func(id):return g.people[id].hp>0.).size()
	for site:Dictionary in g.sites:
		if site.owner!=seat or site.hp<=0.:continue
		if not site.done or not site.queue.is_empty():return false
	if not g.r401_research_jobs.get(seat,{}).is_empty():return false
	var spear:Array=g.unit_spec("spear").cost
	var bow:Array=g.unit_spec("bow").cost
	var replacement:Array=[]
	for k:int in 3:replacement.append(maxi(int(spear[k]),int(bow[k])))
	var reserve:Array=_sum(_sum(replacement,replacement),_sum(g.CLAIM_PRICE,g.WORKER_COST))
	if own.horse>=2:reserve=_sum(reserve,g.unit_spec("horse").cost)
	reserve=_sum(reserve,_sum(g.WOODLOT_REPLANT_COST,g.WOODLOT_REPLANT_COST))
	reserve[2]=maxi(int(reserve[2]),40) # retain actual iron even for ordinary infantry
	var fee:Array=g.unit_spec(ordinary.kind).cost
	var cap:int=g.troop_cap(seat)
	if population<cap:
		if not _afford(p,fee,reserve):return false
		# Use existing exact paid-role receipt envelope (age, living
		# ordinary field), rather than mutate the old field-12 schema.
		if not _paid_role(seat,p,hall,ordinary.kind,{"age":3,"ordinary_field":ordinary.field}):return false
		_op_record(seat,"r102_paid_extended_field",hall)
		return true
	if cap>=R102_PAID_EXTENDED_FIELD or g.housing_count(seat)>0 or population!=cap:return false
	# Military housing is a genuine paid capacity investment, never
	# counted before native completion, and only if we could already
	# pay two additional ordinary infantry after the house as well as
	# the complete replacement/worker/claim/two reseed reserve.
	var cost:Array=g._building_spec("housing").cost
	var protected:Array=_sum(reserve,_sum(replacement,replacement))
	if not _afford(p,cost,protected):return false
	var ids:Array=_idle(seat,p)
	if ids.size()<2:return false
	var before:Array=g.bank(seat)
	var probes:=0
	for offset:Vector2i in parallel_growth.R135_AXIAL_HOUSE_OFFSETS:
		var q:Vector2i=p.entry+g.map.seat_local(offset,seat)
		var mask:Array=g.site_footprint("housing",q)
		if mask.size()!=13 or not mask.all(func(c):return g._visible(seat,c) and g.home_survey[seat].has(c)):continue
		var id:int=ids[posmod(probes,ids.size())]
		probes+=1
		if g.build_open(seat,id,"housing",q):
			var site:int=g.sites.size()-1
			_paid_civic(seat,"r102_paid_military_housing",site,before,cost)
			_op_record(seat,"r102_paid_military_housing",site,id)
			return true
		if probes>=parallel_growth.MAX_PLOT_PROBES:break
	return false

func _economy(seat:int,p:Dictionary)->void:
	if not _r359_repair_scope(seat):
		_r359_previous_economy(seat,p);return
	var g=match_state
	var canceled:bool=false
	if not _r359_active_repairs(seat,p).is_empty():
		canceled=_r359_guard_existing_repairs(seat,p)
	var before:Array=g.bank(seat)
	var workers:Dictionary=_r186_worker_state(p)
	var sites_before:int=g.sites.size()
	var ready_before:int=p.worker_ready
	var outer:Array=_r165_outer_priority_stamp()
	var growth:Array=_r186_growth_stamp()
	var parallel_hall:int=-1
	var parallel_ordinary:Dictionary={}
	if _satellite_first_flag()==0 and p.age==3 and ready_before==0 and g.worker_population(seat)>=8 and g.worker_population(seat)<mini(12,g.worker_cap(seat)):
		var candidate:int=_owned_facility(seat,"barracks")
		if candidate>=0 and g.sites[candidate].queue.is_empty():
			parallel_hall=candidate
			parallel_ordinary=_ordinary_goal(seat,p)
	# Existing native purchases, employment, forestry and recovery first.
	_r359_previous_economy(seat,p)
	if not _r359_active_repairs(seat,p).is_empty():
		_r359_guard_existing_repairs(seat,p)
		return
	# Only an actual newly paid ordinary queue can share this decision;
	# all earlier repair, civic, construction, and outer actions still win.
	if not canceled and parallel_hall>=0 and before!=g.bank(seat) and sites_before==g.sites.size() and ready_before==p.worker_ready and outer==_r165_outer_priority_stamp() and growth==_r186_growth_stamp():
		_r102_paid_parallel_hire(seat,p,parallel_hall,parallel_ordinary,before)
	if canceled or before!=g.bank(seat) or sites_before!=g.sites.size() or ready_before!=p.worker_ready:return
	if workers!=_r186_worker_state(p) or outer!=_r165_outer_priority_stamp() or growth!=_r186_growth_stamp():return
	_r359_restore_after_battle(seat,p)
	# Repair retains its priority; this optional crop investment only uses
	# a still-unused ordinary native decision.
	if workers==_r186_worker_state(p) and _r359_active_repairs(seat,p).is_empty():
		if _r102_second_farm(seat,p):return
		if _r102_late_managed_replant(seat,p):return
		if _r102_recover_idle_industry(seat,p):return
		if _r102_sustainable_timber(seat,p):return
		if _r102_late_wood(seat,p):return
		if _r102_late_force(seat,p):return
		if _r102_paid_research(seat,p):return
		if _r102_paid_extended_force(seat,p):return
		_r445_idle_timber(seat,p)

# R445b: real ordinary reinforcement labour, not extra production capacity.
# Natural seed6 late AgeII/III had idle home workers while existing finite
# timber was visible and the ordinary paid military+claim margin was short
# only in wood. All existing ordinary/civic/repair/forestry choices have
# already yielded; fill ONE actual vacant home timber slot with an empty
# idle worker, not a former farmer or a cargo-bearing collector.
var r445_idle_timber_receipts:Array=[] # observational, not persisted/decision input
func _r445_idle_timber(seat:int,p:Dictionary)->bool:
	var g=match_state
	if get_script().resource_path!="res://frontier_r46_parallel_fronts_ai.gd" or not _selected(seat) or _satellite_first_flag()!=0 or not _lab_model(g) or g.r218_identity() or g.large_identity():return false
	if g.open_identity!=ParallelModel.PARALLEL_MODEL_ID or g.map.mirror_layout_id!=ParallelModel.ParallelMap.CANDIDATE_ID or g.map.get_script()!=ParallelModel.ParallelMap or not g.map.hex or g.map.width!=337 or g.map.radius!=168:return false
	if p.age<2 or _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat) or r165_plan.has(seat) or r102_tactical_reform.plans.has(seat) or not _r359_active_repairs(seat,p).is_empty():return false
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field>=9:return false # ordinary reinforcement, not mature expansion
	if _reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat)).kind!="" or budget.get(seat,[0,0,0])!=[0,0,0]:return false
	var bank:Array=g.bank(seat)
	if bank[1]>=ordinary.goal[1] or bank[0]<ordinary.goal[0] or bank[2]<ordinary.goal[2]:return false
	var hall:int=_owned_facility(seat,"barracks")
	if hall<0:return false
	var facility:Dictionary=g.sites[hall]
	if facility.owner!=seat or not facility.done or not g._live_hall_site(facility) or not g._visible(seat,facility.pos) or not facility.queue.is_empty():return false
	var population:int=p.troop_ids.filter(func(id):return g.people[id].hp>0.).size()
	for site:Dictionary in g.sites:
		if site.owner==seat:population+=site.queue.size()
	if population>=g.troop_cap(seat):return false
	var idle:Array=_idle(seat,p)
	if idle.is_empty():return false
	var work:Dictionary=parallel_growth._stock(g,seat,p)
	var choices:Array=[]
	for option:Dictionary in work.nodes:
		if option.material!=1 or option.assigned>=option.slots:continue
		var node_id:int=option.id
		var n:Dictionary=g.stock[node_id]
		if not g._visible(seat,n.pos) or n.owner!=seat or n.source>=0 or n.id not in p.stocks or n.has("farm_site") or n.has("woodlot_site") or not g.home_survey[seat].has(n.pos):continue
		if _r359_visible_danger(seat,n.pos):continue
		for id:int in idle:
			var a:Dictionary=g.people[id]
			if a.seat!=seat or a.kind!="worker" or a.hp<=0. or a.mode!="idle" or a.cargo!=0 or a.has("repair_order") or _r359_visible_danger(seat,a.pos):continue
			choices.append({"worker":id,"node":node_id,"distance":g.map.distance(a.pos-n.pos),"assigned":option.assigned,"slots":option.slots,"remaining":n.left})
	choices.sort_custom(func(x,y):
		if x.distance!=y.distance:return x.distance<y.distance
		if x.assigned!=y.assigned:return x.assigned<y.assigned
		return x.worker<y.worker if x.worker!=y.worker else x.node<y.node)
	var probes:int=0
	for choice:Dictionary in choices:
		if probes>=parallel_growth.MAX_GATHER_PROBES:break
		probes+=1
		var actor:Dictionary=g.people[choice.worker]
		var before_pos:Vector2i=actor.pos
		# Native gather alone decides whether the real physical route exists.
		# No other job is retasked, no route/cache is generated by this policy.
		if not g.gather(seat,choice.worker,choice.node):continue
		_op_record(seat,"competitive_home_employment",choice.node,choice.worker)
		if r445_idle_timber_receipts.size()>=256:r445_idle_timber_receipts.pop_front()
		r445_idle_timber_receipts.append({"tick":g.ticks,"seat":seat,"worker":choice.worker,"node":choice.node,"bank_before":bank,"bank_after":g.bank(seat),"native_role":ordinary.kind,"native_fee":g.unit_spec(ordinary.kind).cost,"goal":ordinary.goal,"field":ordinary.field,"hall":hall,"position_before":before_pos,"native_goal":actor.goal,"native_mode":actor.mode,"native_job":actor.job,"native_cargo":actor.cargo,"visible_finite_remaining":choice.remaining,"prior_assigned":choice.assigned,"native_slots":choice.slots,"deposited_before":p.deposited[1]})
		return true
	return false

# R470: normal native R102 only. Existing natural conquest evidence has
# multiple same-seat spears/bows/armour sharing identical keep contacts.
# Keep the real inherited assault acceptance, escort, defender/guard,
# attack target, payment, damage and cooldown completely authoritative.
# As the already-qualified duel bot does, use the existing local visible
# frontage helper only for still-approaching ordinary soldiers. No new
# collision, model/save/visibility field, hidden enemy route or Web gate.
var r470_frontage_receipts:Array=[] # bounded observations, never decisions
func _r470_native_keep_frontage(seat:int,army:Array):
	var g=match_state
	if get_script().resource_path!="res://frontier_r46_parallel_fronts_ai.gd" or not _selected(seat) or not _lab_model(g) or g.r218_identity() or g.large_identity() or not g.r410_wall_scope() or g.open_identity!=ParallelModel.PARALLEL_MODEL_ID or g.map.get_script()!=ParallelModel.ParallelMap or g.map.mirror_layout_id!=ParallelModel.ParallelMap.CANDIDATE_ID or not g.map.hex or g.map.width!=337 or g.map.radius!=168 or army.size()<2:return
	if _home_enemy(seat,g.players[seat]) or satellite_expeditions.has(seat) or retained_guards.has(seat) or army.any(func(a):return counter_active.has(a.id)):return
	var candidates:Array=[]
	var p:Dictionary=g.players[seat]
	for t:Dictionary in army:
		if t.hp<=0. or t.seat!=seat or t.kind not in ["spear","bow","horse","armour"] or t.mode!="attack" or t.attack.get("kind","")!="keep" or t.id==int(supply[seat].guard) or counter_active.has(t.id):continue
		var target:Dictionary=g._target("keep",t.attack.get("id",-1))
		if target.is_empty() or g.allied(seat,target.owner) or not g._visible(seat,target.pos) or not g._visible(seat,t.pos) or not g._visible(seat,t.goal):continue
		# The inherited castle field-screen/regroup threshold retains
		# priority even if an older ordinary attack order still exists.
		if _visible_military(seat,target.pos,10)>=army.size():continue
		var spec:Dictionary=g.unit_spec(t.kind)
		# Never move an actor already in native range or with no actual
		# approach. The existing helper owns the six-cell detour ceiling.
		var left:int=t.path.size()-t.cursor
		if left<=0 or left>50 or g._attack_in_range("keep",target,spec,t.pos):continue
		var shared:bool=false
		for id:int in p.troop_ids:
			if id==t.id:continue
			var other:Dictionary=g._actor(seat,id)
			if other.is_empty() or other.mode!="attack" or other.attack!=t.attack:continue
			if other.goal==t.goal or other.pos==t.goal:shared=true;break
		if shared:candidates.append(t)
	if candidates.is_empty():return
	# Short reach retains front contact choice ahead of archers, then
	# stable real actor ID. Re-check live reservations inside each call.
	candidates.sort_custom(func(x,y):
		var xr:int=int(g.unit_spec(x.kind).range);var yr:int=int(g.unit_spec(y.kind).range)
		return xr<yr or (xr==yr and x.id<y.id))
	var known:Dictionary=g._repair_visible_cells(seat)
	var work:Dictionary={"left":1600} # existing duel AI local budget
	var shown:Callable=func(q):return known.has(q) and g._visible(seat,q)
	var accepted:int=0
	for t:Dictionary in candidates:
		if accepted>=2 or work.left<=0:break
		var target:Dictionary=g._target("keep",t.attack.get("id",-1))
		if target.is_empty() or g.allied(seat,target.owner) or not g._visible(seat,target.pos):continue
		var spec:Dictionary=g.unit_spec(t.kind)
		if g._attack_in_range("keep",target,spec,t.pos):continue
		var old_goal:Vector2i=t.goal
		var old_steps:int=t.path.size()-t.cursor
		var old_pace:float=t.pace
		var old_attack:Dictionary=t.attack.duplicate(true)
		var route:Dictionary=g._r351_assault_alt(t,target,"keep",spec,shown,known,work)
		if route.is_empty() or route.goal==old_goal:continue
		if not g._keep_path(t,route,false):continue
		# Same preservation as the human native frontage path; this is
		# already-paid movement, not a new attack, no timing reset.
		t.pace=old_pace;accepted+=1
		_op_record(seat,"r470_native_keep_frontage",int(old_attack.id),int(t.id))
		if r470_frontage_receipts.size()>=128:r470_frontage_receipts.pop_front()
		r470_frontage_receipts.append({"tick":g.ticks,"seat":seat,"actor":t.id,"kind":t.kind,"target":old_attack.id,"from":t.pos,"old_goal":old_goal,"new_goal":t.goal,"old_steps":old_steps,"new_steps":t.path.size(),"new_path":t.path.duplicate(),"pace":t.pace,"same_attack":t.attack==old_attack,"remaining_budget":work.left})

# R478 native normal-six only: do not send an entire distant mixed army
# to a currently-visible low-HP keep already under genuine allied assault.
# R474 actual baseline: 4 remote mobile, 169-185 actual steps remaining,
# live enemy keep192.8HP, four allied current in-range hit actors; keep
# destroyed 100 ticks later, remote four never hit it. Old low-HP target
# is not changed for the actual local attackers. No live hidden-sector
# state, fog change, new movement rule, fee, damage, guard or save schema.
const R478_RECENT_HIT_TICKS:=20
const R478_MIN_APPROACH_TICKS:=180
const R478_MAX_HP:=205.0
const R478_MAX_MOBILE:=8
var r478_actual_visible_hits:Dictionary={} # transient real signal evidence, not saved
var r478_remote_scout_receipts:Array=[] # bounded observations, never decision input

func _r478_native_scope()->bool:
	var g=match_state
	return g!=null and get_script().resource_path=="res://frontier_r46_parallel_fronts_ai.gd" and _lab_model(g) and g.r410_wall_scope() and not g.r218_identity() and not g.large_identity() and g.open_identity==ParallelModel.PARALLEL_MODEL_ID and g.map.get_script()==ParallelModel.ParallelMap and g.map.mirror_layout_id==ParallelModel.ParallelMap.CANDIDATE_ID and g.map.hex and g.map.width==337 and g.map.radius==168

# Native existing infantry_visual_action_committed action=="attack" is
# emitted only AFTER actual HP damage. Per-observer receipt admits only
# other allied actors and targets BOTH current-visible at the actual
# action, not merely a shared controller row or a predicted hit.
func _r478_observe_actual_keep_hit(actor_id:int,tick:int,action:String):
	if action!="attack" or not _r478_native_scope():return
	var g=match_state
	var a:Dictionary=g.people.get(actor_id,{})
	if a.is_empty():return
	for seat:int in g.players.size():
		# Current actual ally and visibility must qualify before consulting
		# attack/target details for this observer.
		if seat==a.seat or not _selected(seat) or not g.allied(seat,a.seat) or not g._visible(seat,a.pos):continue
		if a.hp<=0. or a.kind not in ["spear","bow"] or a.mode!="attack" or a.attack.get("kind","")!="keep":continue
		var id:int=a.attack.get("id",-1)
		if id<0 or id>=g.players.size() or g.allied(seat,id):continue
		# Public authored position used solely for the current sight gate.
		var at:Vector2i=_known_keep_cell(id)
		if not g._visible(seat,at):continue
		var target:Dictionary=g._target("keep",id)
		if target.is_empty() or target.pos!=at or target.data.hp<=0. or not g._attack_in_range("keep",target,g.unit_spec(a.kind),a.pos):continue
		if not r478_actual_visible_hits.has(seat):r478_actual_visible_hits[seat]=[]
		var rows:Array=r478_actual_visible_hits[seat]
		if rows.size()>=32:rows.pop_front()
		rows.append({"actor":actor_id,"ally":a.seat,"target":id,"tick":tick})

func _r478_guarded_mobile(seat:int,army:Array)->bool:
	var g=match_state
	if not _r478_native_scope() or not _selected(seat) or g.players[seat].age!=3 or army.size()<4 or army.size()>R478_MAX_MOBILE:return false
	if _home_enemy(seat,g.players[seat]) or satellite_expeditions.has(seat) or retained_guards.has(seat) or r102_tactical_reform.plans.has(seat):return false
	var plan:Dictionary=supply[seat]
	var guard:int=int(plan.guard)
	var flag:int=int(plan.flag)
	# Native real guard remains at its original actual secure flag.
	# No synthetic permission or taking the protected guard on the scout.
	if guard<0 or not _flag_secure(seat,flag) or not _guard_actor(seat,flag,guard):return false
	var protected:Array=_r165_guard_ids(seat)
	var spear:bool=false;var bow:bool=false
	for a:Dictionary in army:
		if a.seat!=seat or a.hp<=0. or a.kind not in ["spear","bow","armour","horse"] or a.id in protected or counter_active.has(a.id) or a.cargo!=0 or a.hp<.65*float(g.unit_spec(a.kind).hp) or not g._visible(seat,a.pos) or _visible_military(seat,a.pos,9)>0:return false
		if a.kind=="spear":spear=true
		if a.kind=="bow":bow=true
	return spear and bow

# Return only actual visible allies still executing legal in-range keep
# attack, excluding own cohort. Fresh diversion needs recent linked
# native damage for >=3 actors, no defenders. Continuing a previously
# accepted ordinary scout after save may use their CURRENT in-range
# orders; no new diversion until new actual damage signal arrives.
func _r478_pressure(seat:int,id:int,recent_required:bool)->Dictionary:
	var g=match_state
	if id<0 or id>=g.players.size() or g.allied(seat,id):return {}
	var at:Vector2i=_known_keep_cell(id)
	if not g._visible(seat,at):return {}
	var target:Dictionary=g._target("keep",id)
	if target.is_empty() or target.pos!=at or target.data.hp<=0. or target.data.hp>R478_MAX_HP or _visible_military(seat,at,10)>0:return {}
	var actual:Array=[]
	var seen:Array=r478_actual_visible_hits.get(seat,[])
	for a:Dictionary in g.r435_exposed_people():
		if a.seat==seat or not g.allied(seat,a.seat) or not g._visible(seat,a.pos) or a.hp<=0. or a.kind not in ["spear","bow"] or not g._live(a.seat) or a.mode!="attack" or a.attack.get("kind","")!="keep" or a.attack.get("id",-1)!=id:continue
		if not g._attack_in_range("keep",target,g.unit_spec(a.kind),a.pos):continue
		var latest:int=-1
		for r:Dictionary in seen:
			if r.actor==a.id and r.ally==a.seat and r.target==id and g.ticks-int(r.tick)<=R478_RECENT_HIT_TICKS:latest=maxi(latest,int(r.tick))
		if recent_required and latest<0:continue
		# After restoring the native saved ordinary scout route, no
		# synthetic damage history is recovered; current active cooldown
		# plus physical in-range attack must still support continuation.
		if not recent_required and latest<0 and a.cool<=0.:continue
		actual.append({"actor":a.id,"ally":a.seat,"last_actual_hit_tick":latest,"pos":a.pos,"kind":a.kind})
	if actual.size()<3:return {}
	return {"id":id,"hp":target.data.hp,"at":at,"allied":actual,"target":target}

func _r478_public_alternate(seat:int,army:Array,old:Dictionary)->Dictionary:
	var g=match_state
	var current:Dictionary=campaigns[seat]
	var choice:Dictionary={}
	for i:int in g.map.player_count:
		# Static public authored opponent sector, not actual hidden owner,
		# HP, occupants, resources, routes or even whether keep still lives.
		if i==old.id or g.map.seats[i].team==g.map.seats[seat].team or current.cleared.has(i) or current.blocked_sector.get(i,0)>g.ticks:continue
		if g._visible(seat,_known_keep_cell(i)):continue
		var waypoint:Vector2i=_public_sector(i)
		var rank:int=0;var nearer:bool=true
		for a:Dictionary in army:
			var spec:Dictionary=g.unit_spec(a.kind)
			var direct:int=maxi(0,g.map.distance(a.pos-old.at)-g._attack_center_reach("keep",spec))
			var remaining:int=a.path.size()-a.cursor
			var alternate:int=g.map.distance(a.pos-waypoint)
			# Current native proof has 242-309 lower-bound ETA. 180
			# ticks stays conservative against quarter-HP and three
			# actually-current allied hit actors; no prediction of a
			# guaranteed collapse, no future stock or unseen enemy read.
			var eta:int=ceili(maxf(0.,float(direct)-a.pace)/(float(spec.speed)*g.DT))
			if remaining<60 or eta<R478_MIN_APPROACH_TICKS or alternate+20>direct or alternate+20>remaining:nearer=false;break
			rank+=alternate
		if nearer and (choice.is_empty() or rank<int(choice.rank) or (rank==int(choice.rank) and i<int(choice.sector))):choice={"sector":i,"point":waypoint,"rank":rank}
	return choice

func _r478_divert_remote_assault(seat:int,army:Array)->bool:
	# Cheap existing order/HP/scope gates before costly local threat
	# scans. No additional route search on ordinary intact campaigns.
	if not _r478_native_scope() or not _selected(seat) or army.size()<4 or army.size()>R478_MAX_MOBILE:return false
	var g=match_state
	var attack:Dictionary=army[0].attack
	if attack.get("kind","")!="keep":return false
	var old:Dictionary=_r478_pressure(seat,int(attack.id),true)
	if old.is_empty() or not _r478_guarded_mobile(seat,army):return false
	for a:Dictionary in army:
		if a.mode!="attack" or a.attack!=attack or g._attack_in_range("keep",old.target,g.unit_spec(a.kind),a.pos):return false
	var alternate:Dictionary=_r478_public_alternate(seat,army,old)
	if alternate.is_empty():return false
	var waypoint:Vector2i=alternate.point
	# Only the already-selected public scout point is preflighted
	# with the existing ordinary movement path authority. Do NOT use
	# hidden route length/cells to rank sectors or inspect their contents.
	# Same synchronous destination for all; no terrain changes between
	# native validation and order_move. No direct _keep_path/mode setter.
	for a:Dictionary in army:
		if g._search(a.pos,[waypoint],-1,seat).is_empty():return false
	var accepted:Array=[]
	var evidence:Array=[]
	for a:Dictionary in army:
		var prior:int=a.path.size()-a.cursor
		var from:Vector2i=a.pos
		if not g.order_move(seat,a.id,waypoint):
			# Native authority retains the final word. Unexpected partial
			# rejection can only return actual accepted actors to the
			# still-visible same original lawful native attack.
			for id:int in accepted:g.attack(seat,id,"keep",old.id)
			return false
		accepted.append(a.id)
		evidence.append({"actor":a.id,"from":from,"prior_steps":prior,"actual_goal":a.goal,"actual_scout_steps":a.path.size(),"public_distance":g.map.distance(from-waypoint)})
	if accepted.size()!=army.size():return false
	campaigns[seat].sector=alternate.sector
	campaigns[seat].flag=-1
	for id:int in accepted:_op_record(seat,"r478_remote_public_scout",alternate.sector,id)
	if r478_remote_scout_receipts.size()>=64:r478_remote_scout_receipts.pop_front()
	r478_remote_scout_receipts.append({"tick":g.ticks,"seat":seat,"old_keep":old.id,"old_hp":old.hp,"allied_actual_hits":old.allied,"sector":alternate.sector,"public_point":waypoint,"actors":evidence,"supply_flag":supply[seat].flag,"supply_guard":supply[seat].guard})
	return true

func _r478_continue_public_scout(seat:int,army:Array)->bool:
	if not _r478_native_scope() or not _selected(seat) or army.size()<4 or army.size()>R478_MAX_MOBILE:return false
	var g=match_state
	var sector:int=int(campaigns[seat].sector)
	if sector<0 or sector>=g.map.player_count or g.map.seats[sector].team==g.map.seats[seat].team or campaigns[seat].cleared.has(sector) or g._visible(seat,_known_keep_cell(sector)):return false
	var waypoint:Vector2i=_public_sector(sector)
	var ids:Array=[]
	for a:Dictionary in army:
		if a.mode!="move" or a.goal!=waypoint:return false
		ids.append(a.id)
	# Existing persistent campaign receipt confirms this exact native
	# scout order. No private saved schema; no synthetic receipt for
	# pre-existing move, no extra steering when original guard is lost.
	var recognized:Dictionary={}
	for k:int in range(campaign_orders.size()-1,maxi(-1,campaign_orders.size()-129),-1):
		var r:Array=campaign_orders[k]
		if int(r[1])!=seat or int(r[4]) not in ids or recognized.has(int(r[4])):continue
		if r[2]!="r478_remote_public_scout" or int(r[3])!=sector:return false
		recognized[int(r[4])]=true
		if recognized.size()==ids.size():break
	if recognized.size()!=ids.size() or not _r478_guarded_mobile(seat,army):return false
	# Remain on the already-authorized public scout only while another
	# genuinely observed vulnerable keep still has current allied in-range
	# attacks and no visible defenders. If pressure ends, alternate
	# becomes visible, or home/guard/local conditions change, inherited
	# normal keep/field screen/defence decisions immediately resume.
	for i:int in g.map.player_count:
		if i!=sector and not _r478_pressure(seat,i,false).is_empty():return true
	return false
