extends "res://frontier_r49_timber_native_traffic_candidate.gd"
## Distinct dormant R50 source-only policy: proactive ordinary home stock
## contact reservations and economical visible routes. Keep R49 hard walk
## occupancy and bounded traffic/HOLD behavior intact.
const THROUGHPUT_ID:="vc-r50-timber-reserved-contacts/1"
const PLAN_EXTRA:=4
const PLAN_MAX_DEPTH:=56
const PLAN_TRACE_LIMIT:=256
var throughput_requested:=false
var throughput_plans:Array=[]
var throughput_counts:Dictionary={}
var throughput_hold_samples:Array=[]

# R76 independent paid military production research. Existing AgeIII
# market charter remains a distinct global policy; no shared/base save ABI.
const R76_RESEARCH={
	"infantry":{"facility":"barracks","kinds":["spear","bow","armour"],"costs":[[40,25,12],[65,45,30]],"ticks":[200,320],"factors":[1.0,.85,.72]},
	"cavalry":{"facility":"stable","kinds":["horse"],"costs":[[45,20,15],[70,35,35]],"ticks":[220,340],"factors":[1.0,.80,.68]}
}
var r76_research_tiers:Dictionary={}
var r76_research_jobs:Dictionary={}

func _r76_reset_research():
	r76_research_tiers.clear();r76_research_jobs.clear()

func r76_research_scope()->bool:
	return throughput_scope() and get_script().resource_path=="res://frontier_r50_timber_reserved_contacts_candidate.gd" and players.size()==4

func r76_research_branch(site_id:int)->String:
	if site_id<0 or site_id>=sites.size():return ""
	for branch:String in R76_RESEARCH:
		if sites[site_id].kind==R76_RESEARCH[branch].facility:return branch
	return ""

func r76_research_level(seat:int,branch:String)->int:
	if not r76_research_scope() or not R76_RESEARCH.has(branch):return 0
	return int(r76_research_tiers.get(seat,{}).get(branch,0))

func r76_research_offer(seat:int,facility:int)->Dictionary:
	if not r76_research_scope() or not _can_order(seat):return {}
	var branch:=r76_research_branch(facility)
	if branch.is_empty():return {}
	var s:Dictionary=sites[facility]
	if s.owner!=seat or not s.done or s.hp<=0.0 or not _live_hall_site(s) or not _visible(seat,s.pos):return {}
	var level:=r76_research_level(seat,branch);var spec:Dictionary=R76_RESEARCH[branch]
	var pending:Dictionary=r76_research_jobs.get(seat,{})
	if level>=2:return {"branch":branch,"level":level,"facility":facility,"complete":true,"available":false,"pending":pending.duplicate(true)}
	var next:=level+1;var fee:Array=spec.costs[level].duplicate()
	var age_ok:bool=players[seat].age>=next+1
	var affordable:bool=range(3).all(func(i):return players[seat].bank[i]>=fee[i])
	return {"branch":branch,"level":level,"next":next,"facility":facility,"complete":false,"cost":fee,"ticks":spec.ticks[level],"factor":spec.factors[next],"required_age":next+1,"age_ok":age_ok,"affordable":affordable,"pending":pending.duplicate(true),"available":age_ok and affordable and pending.is_empty()}

func r76_begin_research(seat:int,facility:int)->bool:
	var row:=r76_research_offer(seat,facility)
	if row.is_empty() or not row.get("available",false):return false
	if not _pay(seat,row.cost):return false
	# One paid independent project per player, associated with actual
	# completed building. Existing production queues and rally stay intact.
	r76_research_jobs[seat]={"branch":row.branch,"tier":row.next,"facility":facility,"ready_tick":ticks+int(row.ticks)}
	return true

func _r76_research_tick():
	if not r76_research_scope():return
	for seat:int in r76_research_jobs.keys():
		var job:Dictionary=r76_research_jobs[seat]
		var f:int=job.facility
		# Lost building/eliminated owner: pending project canceled, no refund,
		# no completion or reset of already learned branch tiers.
		if not _live(seat) or f<0 or f>=sites.size() or sites[f].owner!=seat or not sites[f].done or not _live_hall_site(sites[f]) or sites[f].hp<=0.0 or r76_research_branch(f)!=job.branch:
			r76_research_jobs.erase(seat);continue
		if ticks<int(job.ready_tick):continue
		var learned:Dictionary=r76_research_tiers.get(seat,{})
		learned[job.branch]=job.tier;r76_research_tiers[seat]=learned
		r76_research_jobs.erase(seat)

func _guild_tick():
	super._guild_tick()
	_r76_research_tick()

func training_seconds(seat:int,kind:String)->float:
	var normal:float=super.training_seconds(seat,kind)
	if not r76_research_scope() or not _live(seat) or normal<=0.0:return normal
	for branch:String in R76_RESEARCH:
		var spec:Dictionary=R76_RESEARCH[branch]
		if kind not in spec.kinds:continue
		var level:=r76_research_level(seat,branch)
		if level==0:return normal
		# Future queue entries only: no shortening of already paid queue
		# rows. Existing global military charter can stack, bounded to 65%
		# original training time so the combined economy stays reasonable.
		var floor_time:float=ceilf(float(unit_spec(kind).time)*.65/DT-0.000001)*DT
		return maxf(floor_time,snappedf(normal*float(spec.factors[level]),DT))
	return normal

func _reset_throughput():
	throughput_plans.clear();throughput_counts.clear();throughput_hold_samples.clear()

func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
	# The ordinary old API remains dormant, including R49 traffic policy.
	throughput_requested=false;_reset_throughput();_r76_reset_research()
	return super.setup(count,profile,map_profile,resource_profile,landscape_profile,requested_settlement,map_pattern,requested_development,requested_layout_identity)

func setup_candidate()->bool:
	throughput_requested=false;_reset_throughput();_r76_reset_research()
	if not super.setup_candidate():return false
	throughput_requested=true
	# Native roster already allocated ALL seats and opening workers. Plan
	# against all committed contacts, including those allocated later than
	# this worker; no earlier speculative actors or altered spawn geometry.
	for seat:int in players.size():
		for id:int in _owned_traffic_ids(seat):
			var a:Dictionary=people[id]
			if _ordinary_home_seek(a):_throughput_home_plan(a,false,"opening")
	return throughput_scope()

func throughput_scope()->bool:
	return throughput_requested and traffic_scope()

# Historical HP/cargo/IDs remain recorded when a keep is defeated.
# The owner cannot act, so those actors must not block new ordinary
# construction in exact R50. Storehouse has separate authority and is
# deliberately unchanged until independently qualified.
func construction_actor_blocks(kind:String,actor:Dictionary)->bool:
	if not r76_research_scope() or kind=="storehouse":return super.construction_actor_blocks(kind,actor)
	return actor.hp>0.0 and _live(actor.seat)

# R257: exact 4P human single-loaded-worker ground detour. Preserve the
# ordinary native cargo/source job throughout, including compatible managed
# origins. The existing satellite codec requires gather/deliver at the
# flag/keep; no new waypoint mode for that cargo without a new codec proof.
const R257_VISIBLE_PATH_LIMIT:=56
func r257_loaded_worker_eligible(seat:int,id:int)->bool:
	if not r76_research_scope() or seat!=0 or seat!=home_food_handoff_seat:return false
	var a:Dictionary=_actor(seat,id,true)
	if a.is_empty() or a.mode not in ["gather","move"] or a.phase!="deliver" or a.cargo<=0 or a.material not in [0,1,2] or a.job<0 or a.job>=stock.size():return false
	if a.has("satellite_origin") or satellite_fields.has(a.job) or a.has("forward_drop") or (a.mode=="move" and a.has("storehouse_drop")):return false
	var source:Dictionary=stock[a.job]
	if source.id!=a.job or source.kind!=a.material or source.source>=0:return false
	if source.has("farm_site"):
		return a.material==0 and a.get("crop_origin",-1)==a.job and source.get("farm_owner",-1)==seat and not a.has("woodlot_origin")
	if source.has("woodlot_site"):
		return a.material==1 and a.get("woodlot_origin",-1)==a.job and source.get("woodlot_owner",-1)==seat and not a.has("crop_origin")
	return a.job in players[seat].stocks and source.owner==seat and not a.has("crop_origin") and not a.has("woodlot_origin")

func _r257_current_route(a:Dictionary,to:Vector2i)->Dictionary:
	if not _visible(a.seat,a.pos) or not _visible(a.seat,to) or not _free(to):return {}
	var occupied:Dictionary=_owned_traffic_cells(a)
	if occupied.has(to):return {}
	var bound:int=mini(R257_VISIBLE_PATH_LIMIT,map.distance(to-a.pos)+8)
	if bound<=0:return {}
	return _traffic_find(a,occupied,{to:bound},bound)

func r257_manual_loaded_ground_move(seat:int,id:int,to:Vector2i)->bool:
	if not r257_loaded_worker_eligible(seat,id):return false
	var a:Dictionary=people[id]
	if a.pos==to:return false
	var route:Dictionary=_r257_current_route(a,to)
	if not _keep_path(a,route):return false
	# Existing _keep_path detaches ordinary commands and clears a former
	# optional warehouse destination, but retains real cargo/origin/job.
	a.mode="move";a.attack={}
	return true

func _walk(a:Dictionary,speed:float)->bool:
	if a.mode!="move" or not r257_loaded_worker_eligible(a.seat,a.id):return super._walk(a,speed)
	if a.pos==a.goal:return true
	# Do not enter R49's ordinary global-path recovery on a now hidden or
	# blocked step of this specific manual leg. Visible own-collision BFS
	# only; if route fails, stop here and resume original physical delivery.
	var invalid:bool=a.cursor>=a.path.size()
	var next_steps:int=maxi(1,floori(float(a.pace)+speed*DT+.00001))
	for i:int in range(a.cursor,mini(a.cursor+next_steps,a.path.size())):
		if not _visible(a.seat,a.path[i]) or not _free(a.path[i]):invalid=true;break
	if invalid and not _keep_path(a,_r257_current_route(a,a.goal),false):
		_clear_path(a);return true
	# Existing R49 actual hard same-seat occupancy and bounded detours.
	# A persistent collision ends only the requested detour, not delivery.
	var arrived:bool=super._walk(a,speed)
	if arrived:return true
	var traffic:Dictionary=traffic_states.get(a.id,{})
	if traffic.get("hold",false) and int(traffic.get("wait",0))>=HOLD_STREAK:
		_clear_path(a);return true
	return false

func _traffic_idle_worker_yield(a:Dictionary,state:Dictionary,other:Dictionary)->bool:
	# This explicit human detour may not command a second idle worker.
	if a.mode=="move" and r257_loaded_worker_eligible(a.seat,a.id):return false
	return super._traffic_idle_worker_yield(a,state,other)

func _r242_finish_manual_move(a:Dictionary)->bool:
	if not r257_loaded_worker_eligible(a.seat,a.id):return super._r242_finish_manual_move(a)
	# Actual stopped cell is only a waypoint if it equals the accepted goal;
	# no early deposit. Resume real original native keep/warehouse selection.
	r243_loaded_waypoint_stopped.emit(a.id,a.pos,a.cargo,a.material,a.job,ticks)
	a.mode="gather"
	_go_home(a)
	return true

func _native_home_job(a:Dictionary)->bool:
	return a.kind=="worker" and _home_gather_route_seat(a,a.job)>=0 and not stock[a.job].has("farm_site") and not stock[a.job].has("woodlot_site")

func _claiming_seek(a:Dictionary)->bool:
	return a.hp>0.0 and a.kind=="worker" and a.mode=="gather" and a.phase=="seek"

func _other_contact_claims(a:Dictionary)->Dictionary:
	# Native own roster only. One priority claimant per currently shared
	# goal: lowest ID. A lower ID retains its original legal contact; higher
	# ID finds a distinct one rather than traveling to occupied destination.
	var claims:Dictionary={}
	var ids:Array=_owned_traffic_ids(a.seat)
	# A worker already physically working the contact wins over a new
	# claimant regardless of ID. Then resolve future duplicates by ID.
	for id:int in ids:
		var b:Dictionary=people[id]
		if _claiming_seek(b) and b.pos==b.goal and not claims.has(b.goal):claims[b.goal]=id
	for id:int in ids:
		var b:Dictionary=people[id]
		if not _claiming_seek(b):continue
		var goal:Vector2i=b.goal
		if not claims.has(goal):claims[goal]=id
	# Do not block this actor's winning reservation on duplicate contact.
	for p:Vector2i in claims.keys():
		if claims[p]==a.id:claims.erase(p)
	return claims

func _stationary_traffic(a:Dictionary)->Dictionary:
	# Only owned idle actors and actual stationary seek/build/repair/attack
	# contacts: avoid reservations that will still occupy the route, not
	# every transient moving worker. The R49 hard step gate still checks
	# all current owned actor positions, including the moving ones.
	var blocked:Dictionary={}
	for id:int in _owned_traffic_ids(a.seat):
		if id==a.id:continue
		var b:Dictionary=people[id]
		if b.hp<=0.0:continue
		if b.mode=="idle" or (b.pos==b.goal and b.mode in ["gather","build","repair","attack","depot_build"]):
			blocked[b.pos]=id
	return blocked

func _path_hits(path:Array,cursor:int,blocked:Dictionary,except_goal:Vector2i,common_delivery:bool)->bool:
	for i:int in range(cursor,path.size()):
		var p:Vector2i=path[i]
		if common_delivery and p==except_goal and i==path.size()-1:continue
		if blocked.has(p):return true
	return false

func _throughput_plan_note(a:Dictionary,why:String,event:String,before:Vector2i,before_steps:int,detail:Dictionary={}):
	var key:String=why+"/"+event
	throughput_counts[key]=int(throughput_counts.get(key,0))+1
	if throughput_plans.size()>=PLAN_TRACE_LIMIT:throughput_plans.pop_front()
	var cells:Array=[]
	for p:Vector2i in a.path:cells.append(_traffic_cell_json(p))
	throughput_plans.append({"tick":ticks,"seat":a.seat,"id":a.id,"job":a.job,"stock_kind":int(stock[a.job].kind),"phase":a.phase,"why":why,"event":event,"old_goal":_traffic_cell_json(before),"new_goal":_traffic_cell_json(a.goal),"old_remaining":before_steps,"new_remaining":a.path.size()-a.cursor,"path":cells,"detail":detail})

func _throughput_home_plan(a:Dictionary,delivery:bool,why:String)->bool:
	if not throughput_scope() or not _native_home_job(a):return false
	if delivery:
		# Do not override typed storehouse/satellite/forward delivery choice.
		# Only an ordinary loaded home haul returning to the exact own entry.
		if a.mode!="gather" or a.phase!="deliver" or a.cargo<=0 or a.has("storehouse_drop") or a.has("forward_drop") or a.goal!=players[a.seat].entry:return false
	elif not _ordinary_home_seek(a):return false
	var before:Vector2i=a.goal
	var count:int=a.path.size()-a.cursor
	if count<0 or count+PLAN_EXTRA>PLAN_MAX_DEPTH:return false
	var claims:Dictionary=_other_contact_claims(a)
	var blocked:Dictionary=_stationary_traffic(a)
	for p:Vector2i in claims:blocked[p]=claims[p]
	var occupied:Dictionary=_owned_traffic_cells(a)
	var goal_reserved:bool=not delivery and (claims.has(before) or occupied.has(before))
	var crosses:bool=_path_hits(a.path,a.cursor,blocked,before,delivery)
	if not goal_reserved and not crosses:return false
	var targets:Dictionary={}
	var bound:int=count+PLAN_EXTRA
	if delivery:
		# Goal may currently contain a delivery peer: plan the lane toward
		# the original common entry, but R49 will never execute an occupied
		# final step. Work/deposit still requires exact native arrival.
		blocked.erase(before)
		if _visible(a.seat,before) and _free(before):targets[before]=bound
	else:
		# Legal native same stock radius3. No enemy lookup, arbitrary
		# resource, remote harvest, adjacent delivery or cargo mutation.
		for p:Vector2i in map.area(stock[a.job].pos,3):
			if claims.has(p) or occupied.has(p) or not _visible(a.seat,p) or not _free(p):continue
			targets[p]=bound
	var found:Dictionary=_traffic_find(a,blocked,targets,bound)
	var flags:Dictionary={"goal_reserved":goal_reserved,"crosses_work_contact":crosses,"blocked_cells":blocked.size(),"claim_cells":claims.size()}
	if found.is_empty():
		# Retain original native accepted route; R49 hard gate and bounded
		# HOLD still apply. Never add a false accepted contact or pass-through.
		_throughput_plan_note(a,why,"no_bounded_alternative",before,count,flags)
		return false
	if delivery and found.goal!=before:return false
	if found.goal==before and found.cells==a.path.slice(a.cursor):return false
	var pace:float=a.pace
	if not _keep_path(a,found,false):return false
	a.pace=pace
	_throughput_plan_note(a,why,"planned",before,count,flags)
	return true

func gather(seat:int,id:int,node:int)->bool:
	# All native gather eligibility/cargo/stock rules are evaluated first.
	if not super.gather(seat,id,node):return false
	var a:Dictionary=people[id]
	if throughput_scope():_throughput_home_plan(a,false,"seek_assignment")
	return true

func _go_home(a:Dictionary):
	# The existing native physical load and exact deposit choice comes first.
	super._go_home(a)
	if throughput_scope():_throughput_home_plan(a,true,"home_delivery")

# R104: a returning farmer can encounter an own actor occupying the real
# paid crop perimeter. Continue the same crop/job via a currently visible
# legal alternate. This is an existing R49 blocked-step recovery only;
# no new order, crop generation, payment, move of the blocker or teleport.
func _r104_retarget_paid_crop_contact(a:Dictionary,state:Dictionary,occupied:Dictionary)->bool:
	if not throughput_scope() or not estate_enabled() or not guild_enabled() or a.kind!="worker" or a.mode!="gather" or a.phase!="seek" or a.cargo!=0 or a.hp<=0. or not _can_order(a.seat):return false
	if a.job<0 or a.job>=stock.size() or not occupied.has(a.goal) or a.get("farm_contact",Vector2i(2147483647,2147483647))!=a.goal:return false
	var blocker:int=int(occupied[a.goal])
	if not people.has(blocker):return false
	var other:Dictionary=people[blocker]
	if other.seat!=a.seat or other.hp<=0. or other.pos!=a.goal:return false
	var crop:Dictionary=stock[a.job]
	if crop.id!=a.job or crop.kind!=0 or crop.source>=0 or crop.left<=0 or crop.owner!=a.seat or crop.get("farm_owner",-1)!=a.seat:return false
	var farm:int=int(crop.get("farm_site",-1))
	if farm<0 or farm>=sites.size():return false
	var site:Dictionary=sites[farm]
	if site.kind!="farm" or site.owner!=a.seat or not site.done or site.get("hp",0.)<=0. or site.get("ruined",false) or site.get("crop",-1)!=a.job or site.pos!=crop.pos or not _visible(a.seat,site.pos):return false
	if not site_footprint("farm",site.pos).all(func(c):return _visible(a.seat,c)):return false
	var contacts:=site_contact("farm",site.pos)
	if a.goal not in contacts or not _visible(a.seat,a.goal) or not _visible(a.seat,a.pos) or not _free(a.pos):return false
	# Exact current own positions and existing goals are exclusion cells.
	# Also preserve every other live same-crop worker's assigned contact,
	# even if currently delivering (the base gather authority reserves it).
	var reserved:Dictionary=_owned_traffic_cells(a,true)
	for id:int in players[a.seat].worker_ids:
		if id==a.id or not people.has(id):continue
		var peer:Dictionary=people[id]
		if peer.seat!=a.seat or peer.hp<=0. or peer.mode!="gather" or peer.job!=a.job or not peer.has("farm_contact"):continue
		reserved[peer.farm_contact]=id
	var remaining:int=a.path.size()-a.cursor
	if remaining<1:return false
	var bound:int=mini(CONTACT_SEARCH,remaining+REJOIN_EXTRA)
	var limits:Dictionary={}
	for p:Vector2i in contacts:
		if p==a.goal or reserved.has(p) or not _visible(a.seat,p) or not _free(p):continue
		limits[p]=bound
	var found:Dictionary=_traffic_find(a,reserved,limits,bound)
	if found.is_empty() or not limits.has(found.goal):return false
	# Reuse exact native contiguous, visible legal BFS and inherited hard
	# collision step gate. Keep original worker phase/job/work/cargo and
	# existing attempt/HOLD state, update only its genuine farm reservation.
	var old_goal:Vector2i=a.goal
	var pace:float=a.pace
	if not _keep_path(a,found,false):return false
	a.pace=pace
	a.farm_contact=a.goal
	state.goal=a.goal
	_traffic_note(a,"same_paid_crop_contact",a.goal,blocker,{"crop":a.job,"farm":farm,"previous_goal":_traffic_cell_json(old_goal),"new_path_steps":found.cells.size(),"bounded_path_limit":bound})
	return true

# A paid native repair may target a perimeter contact occupied by an
# own stationary troop. R49's hard traffic fence correctly blocks the
# overlap, but the old repair mode never retargets a different exterior
# contact. Reuse the existing bounded own-roster, current-visible
# repair target and path authority; do not move the blocker or change
# the paid repair interval, HP, fee or repair reservation.
func _r1020_retarget_repair_contact(a:Dictionary,state:Dictionary,occupied:Dictionary)->bool:
	if not r76_research_scope() or a.kind!="worker" or a.mode!="repair" or a.cargo!=0 or a.hp<=0. or not _can_order(a.seat) or not occupied.has(a.goal):return false
	var job:Dictionary=a.get("repair_order",{})
	if job.get("kind","")!="facility":return false
	var index:int=int(job.get("target",-1))
	var target:Dictionary=_repair_target(a.seat,"facility",index)
	if target.is_empty() or a.goal not in target.contacts or not _visible(a.seat,a.goal) or not _visible(a.seat,a.pos) or not _free(a.pos):return false
	var site:Dictionary=sites[index]
	if site.owner!=a.seat or not site.done or site.hp<=0. or not site_footprint(site.kind,site.pos,site.get("legacy_pad",false)).all(func(c):return _visible(a.seat,c)):return false
	var blocker:int=int(occupied[a.goal])
	var own:Dictionary=people.get(blocker,{})
	if own.is_empty() or own.seat!=a.seat or own.hp<=0. or own.pos!=a.goal:return false
	var reserved:Dictionary=_owned_traffic_cells(a,true)
	var limits:Dictionary={}
	var bound:int=mini(CONTACT_SEARCH,a.path.size()-a.cursor+REJOIN_EXTRA)
	if bound<=0:return false
	for c:Vector2i in target.contacts:
		if c==a.goal or reserved.has(c) or not _visible(a.seat,c) or not _free(c):continue
		limits[c]=bound
	var found:Dictionary=_traffic_find(a,reserved,limits,bound)
	if found.is_empty() or not limits.has(found.goal):return false
	var old_goal:Vector2i=a.goal
	var pace:float=a.pace
	if not _keep_path(a,found,false):return false
	a.pace=pace
	state.goal=a.goal
	_traffic_note(a,"same_native_repair_contact",a.goal,blocker,{"site":index,"previous_goal":_traffic_cell_json(old_goal),"new_path_steps":found.cells.size(),"bounded_path_limit":bound})
	return true

# R88: a real paid builder may choose another legal perimeter contact
# when its original paid work contact is occupied by an own stationary
# guard or another own actor. Reuse R49's bounded same-seat visible BFS,
# ordinary pace, hard occupancy gate and existing attempt/HOLD budget.
func _traffic_retarget_contact(a:Dictionary,state:Dictionary,occupied:Dictionary)->bool:
	if super._traffic_retarget_contact(a,state,occupied):return true
	if _r104_retarget_paid_crop_contact(a,state,occupied):return true
	if _r1020_retarget_repair_contact(a,state,occupied):return true
	if not throughput_scope() or a.kind!="worker" or a.mode!="build" or a.cargo!=0 or a.hp<=0. or not _can_order(a.seat):return false
	if a.job<0 or a.job>=sites.size() or not occupied.has(a.goal):return false
	var site:Dictionary=sites[a.job]
	if site.owner!=a.seat or site.builder!=a.id or site.done or site.get("hp",1.0)<=0. or not _live_hall_site(site) or site.exit!=a.goal:return false
	if not _visible(a.seat,site.pos):return false
	# Existing site_contact is the authoritative work perimeter. Do not
	# create a new contact, move any blocker, pay twice or alter site time.
	var contacts:=site_contact(site.kind,site.pos,site.get("legacy_pad",false))
	if a.goal not in contacts:return false
	var reserved:=_owned_traffic_cells(a,true)
	var limits:Dictionary={}
	for p:Vector2i in contacts:
		if p==a.goal or reserved.has(p) or not _visible(a.seat,p) or not _free(p):continue
		limits[p]=CONTACT_SEARCH
	var found:=_traffic_find(a,reserved,limits,CONTACT_SEARCH)
	if found.is_empty() or not limits.has(found.goal):return false
	var old_goal:Vector2i=a.goal
	var pace:float=a.pace
	if not _keep_path(a,found,false):return false
	a.pace=pace
	# Preserve the same order's attempts/HOLD, but attach its existing
	# traffic state to the genuine new contact. Native work and completion
	# continue only after physical arrival at this newly accepted goal.
	site.exit=a.goal
	state.goal=a.goal
	_traffic_note(a,"same_paid_site_contact",a.goal,int(occupied[old_goal]),{"site":a.job,"previous_goal":_traffic_cell_json(old_goal),"new_path_steps":found.cells.size()})
	return true

# Exact 4P human group assault: ordinary native target admission first.
# Spread approach contacts only if the same target's ordinary goal competes
# with a current own position/goal. Real attacks, damage and range unchanged.
func r232_assault_contact(seat:int,id:int,kind:String,target_id:int,shown:Callable)->bool:
	if not attack(seat,id,kind,target_id):return false
	if not r76_research_scope() or seat!=0 or kind not in ["keep","facility","outpost"]:return true
	var a:Dictionary=_actor(seat,id)
	if a.is_empty() or a.kind=="worker" or a.mode!="attack" or a.attack!={"kind":kind,"id":target_id}:return true
	var target:Dictionary=_target(kind,target_id)
	if target.is_empty() or not _visible(seat,target.pos) or not bool(shown.call(target.pos)):return true
	var spec:Dictionary=unit_spec(a.kind)
	# An actor already within its native range needs no repositioning or
	# loss of attack time; its current occupied cell is reserved for peers.
	if _attack_in_range(kind,target,spec,a.pos):return true
	var reserved:Dictionary=_owned_traffic_cells(a,true)
	if not reserved.has(a.goal):return true
	var steps:int=a.path.size()-a.cursor
	if steps<0 or steps>50:return true
	var bound:int=mini(56,steps+6)
	var limits:Dictionary={}
	for p:Vector2i in _attack_land(kind,target,spec):
		if p==a.goal or reserved.has(p) or not _visible(seat,p) or not bool(shown.call(p)):continue
		if _free(p) and _attack_in_range(kind,target,spec,p):limits[p]=bound
	if limits.is_empty():return true
	var found:Dictionary=_traffic_find(a,reserved,limits,bound)
	# Native pathfinder checks the model fog; also require presentation
	# current sight on every chosen cell before installing the courtesy path.
	if found.is_empty() or not limits.has(found.goal):return true
	if not found.cells.all(func(p):return bool(shown.call(p)) and _visible(seat,p)):return true
	var before:Vector2i=a.goal
	var pace:float=a.pace
	if _keep_path(a,found,false):
		a.pace=pace
		_traffic_note(a,"same_assault_contact",a.goal,-1,{"kind":kind,"target":target_id,"previous_goal":_traffic_cell_json(before),"new_path_steps":found.cells.size(),"bounded_path_limit":bound})
	return true

# Passive source for actual damage-committed unit-contact presentation.
# Existing native simulation and target HP mechanics remain in super.
signal r249_unit_strike_committed(actor_id:int,target_id:int,source_tick:int,source_cell:Vector2i,target_cell:Vector2i,role:String)
func _attack_tick(a:Dictionary):
	if not r249_unit_strike_committed.has_connections() or not r76_research_scope() or a.kind not in ["bow","spear","horse","armour"] or a.attack.get("kind","")!="unit":
		super._attack_tick(a);return
	var target_id:int=int(a.attack.get("id",-1))
	var t:Dictionary=people.get(target_id,{})
	if t.is_empty() or t.hp<=0.:
		super._attack_tick(a);return
	var prior_hp:float=t.hp
	var source_cell:Vector2i=a.pos
	var target_cell:Vector2i=t.pos
	var role:String=a.kind
	# Native may chase, reject, cool down or deal a hit. Only a genuine
	# synchronous HP decrease on this exact target emits anything.
	super._attack_tick(a)
	if float(t.hp)<prior_hp:
		r249_unit_strike_committed.emit(int(a.id),target_id,ticks,source_cell,target_cell,role)

func _traffic_note(a:Dictionary,event:String,to:Vector2i,blocker:int=-1,detail:Dictionary={}):
	super._traffic_note(a,event,to,blocker,detail)
	if not throughput_scope():return
	var resource:int=int(stock[a.job].kind) if a.mode=="gather" and a.job>=0 and a.job<stock.size() else -1
	var key:String=str(a.mode)+"/"+str(a.phase)+"/"+str(resource)+"/"+event
	throughput_counts[key]=int(throughput_counts.get(key,0))+1
	if event!="hold":return
	var blocker_info:Dictionary={}
	if blocker>=0 and people.has(blocker):
		var b:Dictionary=people[blocker]
		if b.seat==a.seat:
			var route:Array=[]
			for p:Vector2i in b.path:route.append(_traffic_cell_json(p))
			blocker_info={"id":b.id,"mode":b.mode,"phase":b.phase,"job":b.job,"cargo":b.cargo,"pos":_traffic_cell_json(b.pos),"goal":_traffic_cell_json(b.goal),"path":route,"cursor":b.cursor,"pace":b.pace}
	var own_route:Array=[]
	for p:Vector2i in a.path:own_route.append(_traffic_cell_json(p))
	if throughput_hold_samples.size()>=PLAN_TRACE_LIMIT:throughput_hold_samples.pop_front()
	throughput_hold_samples.append({"tick":ticks,"seat":a.seat,"id":a.id,"mode":a.mode,"phase":a.phase,"job":a.job,"stock_kind":resource,"cargo":a.cargo,"pos":_traffic_cell_json(a.pos),"goal":_traffic_cell_json(a.goal),"path":own_route,"cursor":a.cursor,"pace":a.pace,"to":_traffic_cell_json(to),"blocker":blocker_info,"detail":detail})
