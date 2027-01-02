extends "res://frontier_v35_civic_crossroads_food_access_match.gd"
## Isolated opt-in native candidate. Existing V35/default map, save codec,
## views, AI script identities, menus, web bridge and PCK are unchanged.
## This source must be parsed and qualified in an isolated project first.
const ParallelMap=preload("res://frontier_v45_civic_parallel_fronts_geometry_candidate.gd")
const PARALLEL_MODEL_PROFILE:="v102_parallel_fronts_equal_neutral_model_profile_v1"
const PARALLEL_MODEL_ID:="v102_parallel_fronts_equal_neutral_model_v1"
const LARGE_MODEL_ID="vc_large_parallel_research_model_v1"
const LARGE_MODEL_PROFILE="vc_large_parallel_research_model_profile_v1"
static func large_native_requested()->bool:return ParallelMap.large_native_requested()
static func large_save_native_requested()->bool:return ParallelMap.large_save_native_requested()
func large_identity()->bool:
	return large_native_requested() and open_identity==LARGE_MODEL_ID and development_profile==LARGE_MODEL_PROFILE and map!=null and map.get_script()==ParallelMap and map.candidate_ready and map.mirror_layout_id==ParallelMap.LARGE_ID and map.radius==194 and map.width==389 and map.hex
const R218_MODEL_ID="v218_parallel_fronts_equal_service_model_v1"
var r218_access_evidence:Dictionary={}
static func r218_native_requested()->bool:return ParallelMap.r218_native_requested()
static func r218_variant_requested()->bool:return ParallelMap.r218_variant_requested()
static func r272_web_requested()->bool:return ParallelMap.r272_web_requested()
func r218_identity()->bool:
	return r218_variant_requested() and open_identity==R218_MODEL_ID and map.get_script()==ParallelMap and map.candidate_ready and map.mirror_layout_id==ParallelMap.R218_ID
func parallel_identity_matches()->bool:
	return (open_identity==PARALLEL_MODEL_ID and map.get_script()==ParallelMap and map.candidate_ready and map.mirror_layout_id==ParallelMap.CANDIDATE_ID) or r218_identity() or large_identity()
const PARALLEL_JOBS:=[0,0,1,4,2,5,3]
const NEUTRAL_NODES:=49

func _parallel_abort(reason_text:String)->bool:
	open_failure=reason_text
	open_ready=false;roster_ready=false;satellite_ready=false
	storehouse_scope=false;doctrine_scope=false;fortified_scope=false
	_doctrine_initializing=false;_roster_boot=false
	players.clear();people.clear();stock.clear();outposts.clear();sites.clear();flag_stock_cells.clear()
	satellite_fields.clear();home_survey.clear();home_sight_indices.clear();blockers.clear()
	roster_plan.clear();role_masks.clear();deployment_reachable.clear()
	# A failed setup cannot be treated as an active match, even if a caller
	# ignores the boolean result.
	winner=2;reason="parallel_setup_failed"
	return false

func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
	var alternate:bool=requested_layout_identity==R218_MODEL_ID and r218_variant_requested()
	var large:bool=requested_layout_identity==LARGE_MODEL_ID and large_native_requested()
	if count!=6 or (requested_layout_identity!=PARALLEL_MODEL_ID and not alternate and not large) or requested_development!=(LARGE_MODEL_PROFILE if large else PARALLEL_MODEL_PROFILE) or profile!="grand_estates_realm" or map_profile!="stronghold" or resource_profile!="belt" or landscape_profile!="plain" or requested_settlement!=VALLEY_COMPACT_HALL_COMBAT or map_pattern!=0:return false
	r218_access_evidence.clear()
	_r401_reset_research()
	r420_hub_admitted=false;r420_hubs.clear();r435_refuge.clear();r440_worker_rallies.clear()
	open_ready=false;open_identity="";open_failure=""
	roster_ready=false;roster_identity="";roster_plan.clear();roster_failure="";_roster_used.clear()
	storehouse_scope=false;doctrine_scope=false;fortified_scope=false
	satellite_ready=false;satellite_layout_identity="";satellite_fields.clear()
	_roster_boot=false;_doctrine_initializing=false;_fortified_initializing=false
	var candidate:=ParallelMap.new()
	if not candidate.setup(count,map_profile,resource_profile,landscape_profile,map_pattern,ParallelMap.LARGE_ID if large else (ParallelMap.R218_ID if alternate else ParallelMap.CANDIDATE_ID)):return _parallel_abort("parallel geometry: "+candidate.geometry_error)
	map=candidate
	_doctrine_initializing=true
	var ok:=_allocate_parallel(count,profile,requested_settlement,requested_development)
	_doctrine_initializing=false
	if not ok:return _parallel_abort("parallel native allocation rejected")
	role_masks["storehouse"]=_storehouse_mask()
	open_identity=requested_layout_identity;roster_identity=requested_layout_identity
	storehouse_scope=true;doctrine_scope=true;fortified_scope=true
	satellite_layout_identity=open_identity+"-fields";satellite_ready=true
	roster_ready=true;open_ready=true;deployment_dirty=true
	if not roster_enabled():return _parallel_abort("parallel exact scope rejected")
	# Every static objective and stock service contact is physically reachable
	# from the first entry in the complete initial world. This is a developer
	# setup gate, not a hidden map query exposed through a player command.
	var distance_:PackedInt32Array=map.distances_from(players[0].entry)
	for p:Dictionary in players:
		if distance_[map.index(p.entry)]<0:return _parallel_abort("parallel home route disconnected")
	for flag:Dictionary in outposts:
		if distance_[map.index(flag.pos)]<0:return _parallel_abort("parallel objective route disconnected")
	for s:Dictionary in stock:
		var contacts:Array=map.area(s.pos,3) if s.source<0 else satellite_contacts(s.id)
		if not contacts.any(func(c):return map.can_walk(c) and distance_[map.index(c)]>=0):return _parallel_abort("parallel stock route disconnected")
	for p:Dictionary in players:
		if p.worker_ids.size()!=7 or p.troop_ids.size()!=2:return _parallel_abort("parallel roster count")
		for i:int in p.worker_ids.size():
			var a:Dictionary=people[p.worker_ids[i]]
			if a.mode!="gather" or a.job!=p.stocks[PARALLEL_JOBS[i]]:return _parallel_abort("parallel native opening job rejected")
	if alternate and not _r218_verify_actual_service():return _parallel_abort("R218 actual iron service fairness held")
	if r410_wall_scope():
		var wall_mask:Array[Vector2i]=[Vector2i.LEFT,Vector2i.ZERO,Vector2i.RIGHT]
		role_masks[R410_WALL]=wall_mask
		role_masks[R411_GATE]=wall_mask.duplicate()
		role_masks[R420_HUB]=_storehouse_mask()
	return true

func openlands_enabled()->bool:
	return open_ready and parallel_identity_matches() and players.size()==6 and (development_profile==PARALLEL_MODEL_PROFILE or large_identity()) and economy_profile=="grand_estates_realm" and victory_profile=="conquest" and map.profile_id=="stronghold" and map.resource_profile=="belt" and map.landscape_profile=="plain" and map.resource_pattern==0 and valley_compact_hall_combat_enabled()

func satellite_enabled()->bool:
	return satellite_ready and satellite_layout_identity==open_identity+"-fields" and doctrine_enabled() and satellite_fields.size()==NEUTRAL_NODES

func _satellite_flag_access(seat:int,node:int)->bool:
	# This new explicit map has physical finite neutral stocks at all seven
	# flags, including center. Old V35 satellite access excludes center;
	# preserve all native ownership/sight/liveness/contest gates here.
	if not satellite_enabled() or not _can_order(seat) or not satellite_fields.has(node):return false
	var target:Dictionary=stock[node]
	var flag:int=target.source
	if flag<0 or flag>=outposts.size() or target.owner!=seat:return false
	var site:Dictionary=outposts[flag]
	return site.owner==seat and site.hp>0. and _visible(seat,site.pos) and not _flag_contested(flag)

func _clears_home_drive(player:Dictionary,footprint:Array[Vector2i])->bool:
	if map.get_script()!=ParallelMap or not map.candidate_ready:return false
	# The mirrored row is a reflection, not just a ring rotation. Protect
	# the exact transformed canonical muster drive without guessing axes.
	return not map.home_muster_cells[int(player.seat)].any(func(c):return c in footprint)

func _allocate_parallel(count:int,profile:String,requested_settlement:String,requested_development:String)->bool:
	economy_profile=profile
	settlement_profile=requested_settlement
	development_profile=requested_development
	forward_depots.clear()
	victory_profile="conquest"
	team_report=map.describe_teams()
	if not team_report.valid:return false
	role_masks.clear()
	for kind in BUILD:role_masks[kind]=Footprint.cells(map,kind,true,false,settlement_profile)
	if grand_economy():role_masks["housing"]=Footprint.cells(map,"housing",true)
	if guild_enabled():role_masks["farm"]=Footprint.cells(map,"farm",true,estate_enabled())
	if forestry_enabled():role_masks["woodlot"]=Footprint.cells(map,"woodlot",true)
	if siege_enabled():role_masks["siege_workshop"]=Footprint.cells(map,"siege_workshop",true)
	if market_enabled():role_masks["market"]=Footprint.cells(map,"market",true)
	if watchtower_enabled():role_masks["watchtower"]=Footprint.cells(map,"watchtower",true)
	home_survey.clear();home_sight_indices.clear();home_food_handoff_seat=-1
	players.clear();people.clear();stock.clear();outposts.clear();flag_stock_cells.clear();sites.clear();blockers.clear()
	deployment_reachable.clear();deployment_dirty=true
	next_id=1;ticks=0;time=0.;hold=[0.,0.];winner=-1;reason=""
	for i:int in count:
		var template:Dictionary=map.seats[i]
		var player={"seat":i,"team":template.team,"role":template.role,"keep":template.keep,"entry":template.entry,"hp":HOME_HP,"bank":GRAND_BANK.duplicate(),"deposited":[0,0,0],"stocks":[],"worker_ids":[],"troop_ids":[],"pledges":[]}
		player.worker_ready=0
		if guild_enabled():
			player.age=1;player.age_ready=0;player.crop_delivered=0;player.guild_ready=0;player.guild_site=-1
		if charter_enabled():
			player.charter_choice="";player.charter_pending="";player.charter_site=-1;player.charter_ready=0
		players.append(player)
		var survey:Dictionary=map.district_cells[i].duplicate()
		var survey_indices:=PackedInt32Array()
		for c:Vector2i in survey:survey_indices.append(map.index(c))
		home_survey.append(survey);home_sight_indices.append(survey_indices)
		for node:Dictionary in template.resources:
			var nr:=_create_stock(node.cell,node.kind,node.amount,i,-1)
			player.stocks.append(nr)
		if player.stocks.size()!=10:return false
		var opening:Array=map.opening_roster[i]
		for j:int in 7:
			# V35 inherited spawn delegates ordinary authoritative spawn when
			# _roster_boot is false. Exact candidate cell passed once, not a
			# post-spawn teleport or cosmetic actor offset.
			var id:=super._spawn(i,"worker",opening[j])
			player.worker_ids.append(id)
			if not gather(i,id,player.stocks[PARALLEL_JOBS[j]]):return false
		for j:int in 2:
			player.troop_ids.append(super._spawn(i,"spear" if j==0 else "bow",opening[7+j]))
		_roster_used.append(9)
	for p:Vector2i in map.neutral:
		outposts.append({"pos":p,"owner":-1,"hp":0.,"stocks":[]})
	for field:Dictionary in map.neutral_stock_rows:
		var center:Vector2i=field.center
		var flag:int=field.flag
		if flag<0 or flag>=outposts.size() or flag_stock_cells.has(center) or not map.stock_mask.has(center):return false
		var node:=_create_stock(center,int(field.kind),int(field.amount),-1,flag)
		# Geometry has already allocated the exact radius-one physical masks.
		# Never reinsert counters or block cells a second time.
		outposts[flag].stocks.append(node);flag_stock_cells[center]=node
		satellite_fields[node]={"center":center,"radius":int(field.radius),"kind":int(field.kind),"amount":int(field.amount),"proposed_outer_flag":flag}
	if satellite_fields.size()!=NEUTRAL_NODES:return false
	for flag:int in outposts.size():
		var sums:=[0,0,0]
		for node:int in outposts[flag].stocks:sums[stock[node].kind]+=stock[node].left
		if sums!=[230,260,85] or outposts[flag].stocks.size()!=7:return false
	# Native actual committed resource equality gate, prior to publication.
	for seat:int in players.size():
		var home_total:Array=[0,0,0]
		for id:int in players[seat].stocks:home_total[stock[id].kind]+=stock[id].left
		if home_total!=[660,840,240]:return false
		var route_total:Array=[0,0,0]
		var objective_ids:Array=[]
		var route_lengths:Array=[]
		for path:Array in map.artery_paths[seat]:
			var objective:int=map.neutral.find(path[-1])
			if objective<0 or objective in objective_ids:return false
			objective_ids.append(objective)
			route_lengths.append(path.size()-1)
			for id:int in outposts[objective].stocks:route_total[stock[id].kind]+=stock[id].left
		if route_lengths!=([57,77,82] if map.mirror_layout_id==ParallelMap.LARGE_ID else [46,65,70]) or route_total!=[690,780,255]:return false
	roster_plan={"plan_id":(LARGE_MODEL_ID if map.mirror_layout_id==ParallelMap.LARGE_ID else (R218_MODEL_ID if map.mirror_layout_id==ParallelMap.R218_ID else PARALLEL_MODEL_ID))+"-opening","seats":map.opening_roster.duplicate(true)}
	return true

# Setup-only actual native BFS and actual satellite contact ring, never
# exposed as live opponent data or used by AI to peek into current fog.
func _r218_verify_actual_service()->bool:
	if ticks!=0 or not r218_identity() or not roster_enabled():return false
	var rows:Array=[]
	var exact_flag_steps=[
		[115,65,45,70,160,205,250],
		[45,155,110,65,70,115,160],
		[110,245,200,155,65,45,70]]
	for seat:int in players.size():
		var p:Dictionary=players[seat]
		if p.bank!=[115,110,24]:return false
		var steps:PackedInt32Array=map.distances_from(p.entry)
		var flag_steps:Array=[]
		for f:Dictionary in outposts:flag_steps.append(steps[map.index(f.pos)])
		if flag_steps!=exact_flag_steps[seat%3]:return false
		var service:Array=[]
		var flags:Array=[]
		for lane:Array in map.artery_paths[seat]:
			var j:int=map.neutral.find(lane[-1])
			if j<0:return false
			var bonus:int=-1
			for id:int in outposts[j].stocks:
				var s:Dictionary=stock[id]
				if s.kind==2 and s.left==65 and s.source==j and s.owner==-1:
					if bonus>=0:return false
					bonus=id
			if bonus<0:return false
			var best:int=999999
			for c:Vector2i in satellite_contacts(bonus):
				if map.can_walk(c) and steps[map.index(c)]>=0:best=mini(best,steps[map.index(c)])
			service.append(best);flags.append(j)
		if service!=[43,44,87]:return false
		rows.append({"seat":seat,"assigned_lane_flags":flags,"actual_native_bonus_contact_steps":service,"actual_flag_shortest_steps":flag_steps})
	r218_access_evidence={"schema":"vc-r218-actual-native-initial-iron-access/1","actual_model_setup_tick":ticks,"rows":rows,"actual_equal_per_lane":true,"actual_native_home_and_stock_totals_unchanged":true,"scope":"initial native service only; no actual battle outcome or Web runtime proof"}
	return true

# R341: only actual R218 unit-to-unit pursuit. Use the same native
# current-sight route authority as production-hall pursuit/repair.
# The target must remain live and currently visible; never seek its
# hidden location, HP, or hidden blockers. Existing structure attacks,
# native counter/hit/cooldown rules and other models stay inherited.
func _r341_r102_unit_pursuit()->bool:
	return open_identity==PARALLEL_MODEL_ID and map!=null and map.get_script()==ParallelMap and map.mirror_layout_id==ParallelMap.CANDIDATE_ID and map.hex and map.width==337 and map.radius==168 and parallel_identity_matches()

# Native R102 keeps eliminated actor IDs and HP for history; those
# seats cannot act. The normal barracks foundation must not be vetoed
# by that historical record. All live actors, terrain, sight, routes,
# charges and every other building/model retain existing authority.
func construction_actor_blocks(kind:String,actor:Dictionary)->bool:
	if kind=="barracks" and _r341_r102_unit_pursuit() and openlands_enabled():
		return actor.hp>0.0 and _live(actor.seat)
	return super.construction_actor_blocks(kind,actor)

func _r341_unit_pursuit_active()->bool:
	# Keep the exact prior R218 behavior. R102 uses a separately bounded
	# current-visible approach that preserves the pursuer's actual sight.
	return (r218_identity() or _r341_r102_unit_pursuit()) and openlands_enabled()

func _r341_sighted_approach(a:Dictionary,target:Dictionary,spec:Dictionary)->Dictionary:
	var start:Vector2i=a.pos
	var enemy:Vector2i=target.pos
	# A distant actor may have sight supplied by another current team
	# observer. Its ordinary current-visible full route is unchanged.
	# For the R102 near pursuit, do not choose a detour which will itself
	# remove direct sight. R218 retains its existing native route logic.
	if not _r341_r102_unit_pursuit() or map.distance(start-enemy)>8:
		return _repair_path(a.seat,start,_attack_land("unit",target,spec))
	var known:=_repair_visible_cells(a.seat)
	var passages:=_route_passages(a.seat)
	var previous:Dictionary={start:start}
	var q:Array[Vector2i]=[start]
	var cursor:int=0
	var best:Vector2i=start
	var best_distance:int=map.distance(start-enemy)
	# At most the native radius-eight hex disk, 217 cells. No hidden path
	# probes. Choose the shortest fully valid attack approach where possible;
	# otherwise move only toward a strictly closer already-visible point.
	# Actual movement can reveal the remaining route on subsequent ticks.
	while cursor<q.size():
		var at:Vector2i=q[cursor];cursor+=1
		if _free(at) and _attack_in_range("unit",target,spec,at):
			best=at;break
		var distance:int=map.distance(at-enemy)
		if _free(at) and distance<best_distance:
			best=at;best_distance=distance
		for direction:Vector2i in Layout.HEX_DIRS:
			var next:Vector2i=at+direction
			if previous.has(next) or map.distance(next-enemy)>8 or not known.has(next) or not (_free(next) or passages.has(next)):continue
			previous[next]=at;q.append(next)
	if best==start:
		return {"goal":start,"cells":[]} if _free(start) and _attack_in_range("unit",target,spec,start) else {}
	var path:Array[Vector2i]=[]
	var cur:Vector2i=best
	while cur!=start:
		path.append(cur);cur=previous[cur]
	path.reverse()
	return {"goal":best,"cells":path}

func _r341_current_hostile_unit(seat:int,target_id:int)->Dictionary:
	var target:Dictionary=_target("unit",target_id)
	if target.is_empty() or not _visible(seat,target.pos):return {}
	if not _live(int(target.owner)) or allied(seat,int(target.owner)) or float(target.data.hp)<=0.0:return {}
	return target

# Initial rejection is transactional: the existing actor mode, goal,
# march, repair/drop state and attack order remain untouched.
func attack(seat:int,id:int,kind:String,target_id:int)->bool:
	if kind=="facility" and target_id>=0 and target_id<sites.size() and sites[target_id].kind in [R410_WALL,R411_GATE,R420_HUB]:return _r410_wall_attack(seat,id,target_id)
	if kind!="unit" or not _r341_unit_pursuit_active():return super.attack(seat,id,kind,target_id)
	var a:Dictionary=_actor(seat,id)
	if a.is_empty() or a.kind=="worker":return false
	var target:=_r341_current_hostile_unit(seat,target_id)
	if target.is_empty():return false
	var spec:Dictionary=unit_spec(String(a.kind))
	if spec.is_empty():return false
	var route:Dictionary=_r341_sighted_approach(a,target,spec)
	if not _keep_path(a,route):return false
	a.attack={"kind":"unit","id":target_id};a.mode="attack"
	return true

func _r341_unit_route_current(a:Dictionary,target:Dictionary,spec:Dictionary)->bool:
	var path:Array=a.path
	var cursor:int=int(a.cursor)
	if a.goal==a.pos or cursor<0 or cursor>=path.size():return false
	if not _visible(a.seat,a.goal) or not _free(a.goal):return false
	var local_sight:bool=_r341_r102_unit_pursuit() and map.distance(a.pos-target.pos)<=8
	if not _attack_in_range("unit",target,spec,a.goal):
		# A partial visible approach is valid only while it can still make
		# strict progress on the actual visible target, never a stale route.
		if not local_sight or map.distance(a.goal-target.pos)>=map.distance(a.pos-target.pos):return false
	# Same native walking clock. Validate the next physical step even if
	# no step completes this tick, plus every step that could complete
	# from retained pace. This avoids _walk's global repair fallback and
	# never walks a stale route through now-unseen cells.
	var step_budget:int=maxi(1,floori(maxf(0.0,float(a.pace))+float(spec.speed)*DT+0.00001))
	var previous:Vector2i=a.pos
	for k:int in range(cursor,mini(path.size(),cursor+step_budget)):
		var cell:Vector2i=path[k]
		if map.distance(cell-previous)!=1 or not _visible(a.seat,cell) or not _route_step_allowed(a.seat,cell,a.goal) or (local_sight and map.distance(cell-target.pos)>8):return false
		previous=cell
	return true

func _r341_halt_unit_pursuit(a:Dictionary):
	# Match the inherited stop-on-lost-target contract. No target snapshot
	# or new actor/save field; the ordinary idle state can take a new order.
	a.mode="idle"
	_clear_path(a)

func _attack_tick(a:Dictionary):
	var order:Dictionary=a.attack
	if order.get("kind","")=="facility" and order.id>=0 and order.id<sites.size() and sites[order.id].kind in [R410_WALL,R411_GATE,R420_HUB]:
		_r410_wall_attack_tick(a);return
	if order.get("kind","")!="unit" or not _r341_unit_pursuit_active():
		super._attack_tick(a)
		return
	var target:=_r341_current_hostile_unit(a.seat,int(order.id))
	if target.is_empty():
		_r341_halt_unit_pursuit(a)
		return
	var spec:Dictionary=unit_spec(String(a.kind))
	if spec.is_empty():
		_r341_halt_unit_pursuit(a)
		return
	# There is only one damage implementation. On a legal current tile
	# already in native range, inherited combat owns every hit/counter,
	# cooldown, death, repair cancellation and visual committed signal.
	if _free(a.pos) and _attack_in_range("unit",target,spec,a.pos):
		super._attack_tick(a)
		return
	if not _r341_unit_route_current(a,target,spec):
		var route:Dictionary=_r341_sighted_approach(a,target,spec)
		if not _keep_path(a,route,false) or not _r341_unit_route_current(a,target,spec):
			_r341_halt_unit_pursuit(a)
			return
	_walk(a,float(spec.speed))

# R477 explicit stop for ONE current own unloaded civilian. Reuse the
# already-authorized R102 new-order path installer; no cargo, paid work,
# resources, construction reservation or worker position may be changed.
# Loaded delivery is deliberately refused, not silently discarded or paid.
func r477_worker_stop_offer(seat:int,id:int,private_view:Node=null)->Dictionary:
	if not _r341_r102_unit_pursuit() or not r348_military_stop_scope(seat,not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty(),private_view):return {}
	if id not in players[seat].worker_ids:return {}
	var a:Dictionary=_actor(seat,id,true)
	if a.is_empty() or not _visible(seat,a.pos):return {}
	if a.cargo!=0 or a.material!=-1 or a.has("crop_origin") or a.has("woodlot_origin") or a.has("satellite_origin"):return {"id":id,"enabled":false,"reason":"delivery"}
	if a.mode=="build" or a.mode=="repair" or a.mode=="depot_build" or r435_refuge.has(id):return {"id":id,"enabled":false,"reason":"paid_work"}
	if a.mode=="idle":return {"id":id,"enabled":false,"reason":"idle"}
	if a.mode not in ["move","gather"] or (a.mode=="gather" and (a.phase!="seek" or a.job<0 or a.job>=stock.size())) or not a.attack.is_empty():return {}
	return {"id":id,"enabled":true,"reason":"unloaded_order"}

func r477_stop_worker(seat:int,id:int,private_view:Node=null)->bool:
	var offer:Dictionary=r477_worker_stop_offer(seat,id,private_view)
	if offer.is_empty() or not offer.enabled:return false
	var a:Dictionary=_actor(seat,id,true)
	# Exact same empty-path ordinary installer as native military stop.
	# This releases stale traffic/optional delivery path claims through
	# the inherited new-command cleanup; it does not route or teleport.
	if not _keep_path(a,{"goal":a.pos,"cells":[]}):return false
	a.mode="idle";a.job=-1;a.attack={};a.phase="seek";a.work=0.
	a.erase("farm_contact")
	return true

# Native R102 independent paid military doctrine (same branch economy as R76).
const R401_RESEARCH={
	"infantry":{"facility":"barracks","kinds":["spear","bow","armour"],"costs":[[40,25,12],[65,45,30]],"ticks":[200,320],"factors":[1.0,.85,.72]},
	"cavalry":{"facility":"stable","kinds":["horse"],"costs":[[45,20,15],[70,35,35]],"ticks":[220,340],"factors":[1.0,.80,.68]}
}
var r401_research_tiers:Dictionary={}
var r401_research_jobs:Dictionary={}

func _r401_reset_research():
	r401_research_tiers.clear();r401_research_jobs.clear()

func r401_research_scope()->bool:
	return not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and get_script().resource_path=="res://frontier_v45_civic_parallel_fronts_match_candidate.gd" and _r341_r102_unit_pursuit() and players.size()==6

func r401_research_branch(site_id:int)->String:
	if site_id<0 or site_id>=sites.size():return ""
	for branch:String in R401_RESEARCH:
		if sites[site_id].kind==R401_RESEARCH[branch].facility:return branch
	return ""

func r401_research_level(seat:int,branch:String)->int:
	if not r401_research_scope() or not R401_RESEARCH.has(branch):return 0
	return int(r401_research_tiers.get(seat,{}).get(branch,0))

func r401_research_offer(seat:int,facility:int)->Dictionary:
	if not r401_research_scope() or not _can_order(seat):return {}
	var branch:=r401_research_branch(facility)
	if branch.is_empty():return {}
	var s:Dictionary=sites[facility]
	if s.owner!=seat or not s.done or s.hp<=0.0 or not _live_hall_site(s) or not _visible(seat,s.pos):return {}
	var level:=r401_research_level(seat,branch);var spec:Dictionary=R401_RESEARCH[branch]
	var pending:Dictionary=r401_research_jobs.get(seat,{})
	if level>=2:return {"branch":branch,"level":level,"facility":facility,"complete":true,"available":false,"pending":pending.duplicate(true)}
	var next:=level+1;var fee:Array=spec.costs[level].duplicate()
	var age_ok:bool=players[seat].age>=next+1
	var affordable:bool=range(3).all(func(i):return players[seat].bank[i]>=fee[i])
	return {"branch":branch,"level":level,"next":next,"facility":facility,"complete":false,"cost":fee,"ticks":spec.ticks[level],"factor":spec.factors[next],"required_age":next+1,"age_ok":age_ok,"affordable":affordable,"pending":pending.duplicate(true),"available":age_ok and affordable and pending.is_empty()}

func r401_begin_research(seat:int,facility:int)->bool:
	var row:=r401_research_offer(seat,facility)
	if row.is_empty() or not row.get("available",false):return false
	if not _pay(seat,row.cost):return false
	# One paid independent project per player, associated with actual
	# completed building. Existing production queues and rally stay intact.
	r401_research_jobs[seat]={"branch":row.branch,"tier":row.next,"facility":facility,"ready_tick":ticks+int(row.ticks)}
	return true

func _r401_research_tick():
	if not r401_research_scope():return
	for seat:int in r401_research_jobs.keys():
		var job:Dictionary=r401_research_jobs[seat]
		var f:int=job.facility
		# Lost building/eliminated owner: pending project canceled, no refund,
		# no completion or reset of already learned branch tiers.
		if not _live(seat) or f<0 or f>=sites.size() or sites[f].owner!=seat or not sites[f].done or not _live_hall_site(sites[f]) or sites[f].hp<=0.0 or r401_research_branch(f)!=job.branch:
			r401_research_jobs.erase(seat);continue
		if ticks<int(job.ready_tick):continue
		var learned:Dictionary=r401_research_tiers.get(seat,{})
		learned[job.branch]=job.tier;r401_research_tiers[seat]=learned
		r401_research_jobs.erase(seat)

func _guild_tick():
	super._guild_tick()
	_r401_research_tick()
	_r435_prune()

func training_seconds(seat:int,kind:String)->float:
	var normal:float=super.training_seconds(seat,kind)
	if not r401_research_scope() or not _live(seat) or normal<=0.0:return normal
	for branch:String in R401_RESEARCH:
		var spec:Dictionary=R401_RESEARCH[branch]
		if kind not in spec.kinds:continue
		var level:=r401_research_level(seat,branch)
		if level==0:return normal
		# Future queue entries only: no shortening of already paid queue
		# rows. Existing global military charter can stack, bounded to 65%
		# original training time so the combined economy stays reasonable.
		var floor_time:float=ceilf(float(unit_spec(kind).time)*.65/DT-0.000001)*DT
		return maxf(floor_time,snappedf(normal*float(spec.factors[level]),DT))
	return normal

# R467: cancel only the not-yet-started tail of an actual paid FIFO.
# No head refund, no active/blocked deployment cancel, no enemy/AI
# refund, no price override and no new persisted state. R102 only.
func r467_cancel_tail_offer(seat:int,facility:int)->Dictionary:
	if seat!=0 or not _r341_r102_unit_pursuit() or not openlands_enabled() or not _can_order(seat) or facility<0 or facility>=sites.size():return {}
	var site:Dictionary=sites[facility]
	if site.owner!=seat or not site.done or site.hp<=0. or not _live_hall_site(site) or not _visible(seat,site.pos) or site.kind not in ["barracks","stable"] or site.queue.size()<2 or site.queue.size()>4:return {}
	var tail:Dictionary=site.queue[-1]
	var kind:String=tail.get("kind","")
	# Prices for these three kinds are immutable UNIT costs; research
	# modifies future training duration only, never the charged price.
	if kind not in ["spear","bow","horse"] or tail.has("retry_at") or float(tail.get("left",0.))<=0.:return {}
	var spec:Dictionary=unit_spec(kind)
	if spec.is_empty() or spec.facility!=site.kind:return {}
	var fee:Array=spec.cost.duplicate()
	for k:int in 3:
		# Preserve checkpoint economy bound (MAX_TICKS*10).
		if players[seat].bank[k]+int(fee[k])>1000000000:return {}
	var kinds:Array=[]
	for item:Dictionary in site.queue:kinds.append(item.kind)
	return {"facility":facility,"kind":kind,"fee":fee,"queue_count":site.queue.size(),"queue_kinds":kinds,"tail":tail.duplicate(true)}

func r467_cancel_paid_tail(seat:int,facility:int,expected:Dictionary)->bool:
	var fresh:Dictionary=r467_cancel_tail_offer(seat,facility)
	if fresh.is_empty() or fresh!=expected:return false
	# Synchronous transaction: actual paid unstarted order removed,
	# original head/remainder not edited. No spawn or paid callback.
	sites[facility].queue.pop_back()
	for k:int in 3:players[seat].bank[k]+=int(fresh.fee[k])
	return true

# One private native short-wall model slice. No gate, new UI, or public
# route. Reserve three exact horizontal axial cells through existing
# global physical occupancy and anti-severance; no seat-aware exceptions.
const R410_WALL="r410_wall_axis0"
const R410_WALL_SPEC={"cost":[0,30,0],"seconds":12.0,"hp":160.0}
const R410_WALL_MAX=6 # Six separately paid and validated 3-cell native sections per seat.
const R411_GATE="r411_gate_axis0"
const R411_GATE_SPEC={"cost":[0,45,0],"seconds":15.0,"hp":200.0}
const R411_GATE_MAX=1
func r410_wall_scope()->bool:
	return not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and get_script().resource_path=="res://frontier_v45_civic_parallel_fronts_match_candidate.gd" and _r341_r102_unit_pursuit() and openlands_enabled()

func _building_spec(kind:String)->Dictionary:
	if kind==R410_WALL:return R410_WALL_SPEC if r410_wall_scope() else {}
	if kind==R411_GATE:return R411_GATE_SPEC if r410_wall_scope() else {}
	if kind==R420_HUB:return R420_HUB_SPEC if r420_hub_scope() else {}
	return super._building_spec(kind)

func foundation_size(kind:String,legacy_pad:bool=false)->Vector2:
	if kind==R420_HUB and r420_hub_scope() and not legacy_pad:return STOREHOUSE_DIMS
	if kind in [R410_WALL,R411_GATE] and r410_wall_scope() and not legacy_pad:return Vector2(2.38,.35)
	return super.foundation_size(kind,legacy_pad)

func _build_site(a:Dictionary,kind:String,center:Vector2i,pad:int)->bool:
	if kind==R420_HUB:return _r420_build_hub(a,center,pad)
	if kind not in [R410_WALL,R411_GATE]:return super._build_site(a,kind,center,pad)
	# Parent build_open owns current full sight, static roads/flag/home
	# collars and ordinary worker authority before entering this callback.
	if not r410_wall_scope() or pad>=0 or a.cargo!=0:return false
	var seat:int=a.seat
	var spec:=_building_spec(kind)
	var cap:int=R411_GATE_MAX if kind==R411_GATE else R410_WALL_MAX
	if sites.filter(func(s):return s.owner==seat and s.kind==kind and s.hp>0.).size()>=cap:return false
	var blocked:=site_footprint(kind,center)
	if blocked.size()!=3 or not blocked.all(func(c):return _visible(seat,c) and _free(c) and not live_flag_stock_at(c)):return false
	if r435_exposed_people().any(func(b):return b.hp>0. and _live(b.seat) and b.pos in blocked):return false
	for p:Vector2i in blocked:blockers[p]=true
	if not _open_routes_survive(players[seat].entry,seat):
		for p:Vector2i in blocked:blockers.erase(p)
		return false
	var path:=_repair_path(seat,a.pos,site_contact(kind,center))
	if path.is_empty() or not _pay(seat,spec.cost):
		for p:Vector2i in blocked:blockers.erase(p)
		return false
	deployment_dirty=true
	var site_id:int=sites.size()
	sites.append({"owner":seat,"kind":kind,"pos":center,"exit":path.goal,"legacy_pad":false,"remaining":spec.seconds,"builder":a.id,"queue":[],"done":false,"hp":spec.hp})
	_keep_path(a,path)
	a.job=site_id;a.mode="build"
	return true

func _target(kind:String,index:int)->Dictionary:
	if kind=="facility" and index>=0 and index<sites.size() and sites[index].kind in [R410_WALL,R411_GATE,R420_HUB]:
		var s:Dictionary=sites[index]
		if s.kind==R420_HUB and not r420_hub_scope():return {}
		return {"data":s,"owner":s.owner,"pos":s.pos} if r410_wall_scope() and s.hp>0. and _live(s.owner) else {}
	return super._target(kind,index)

func _estate_farm_target(kind:String,target:Dictionary)->bool:
	return (kind=="facility" and target.data.kind in [R410_WALL,R411_GATE,R420_HUB] and r410_wall_scope()) or super._estate_farm_target(kind,target)

func _r410_wall_attack(seat:int,id:int,target_id:int)->bool:
	var a:=_actor(seat,id)
	var s:Dictionary=sites[target_id]
	if not r410_wall_scope() or a.is_empty() or a.kind=="worker" or allied(seat,s.owner) or s.hp<=0. or not _live(s.owner) or not site_footprint(s.kind,s.pos).all(func(c):return _visible(seat,c)):return false
	var target:=_target("facility",target_id)
	if target.is_empty():return false
	var path:=_repair_path(seat,a.pos,_attack_land("facility",target,unit_spec(a.kind)))
	if not _keep_path(a,path):return false
	a.attack={"kind":"facility","id":target_id};a.mode="attack"
	return true

func _r410_wall_attack_tick(a:Dictionary):
	var s:Dictionary=sites[a.attack.id]
	if not r410_wall_scope() or allied(a.seat,s.owner) or s.hp<=0. or not _live(s.owner) or (not _free(a.pos) and not _route_passages(a.seat).has(a.pos)) or not site_footprint(s.kind,s.pos).all(func(c):return _visible(a.seat,c)):
		a.mode="idle";_clear_path(a);return
	var target:=_target("facility",a.attack.id)
	var spec:=unit_spec(a.kind)
	if not _free(a.pos) or not _attack_in_range("facility",target,spec,a.pos):
		if not _attack_in_range("facility",target,spec,a.goal) or not _visible(a.seat,a.goal) or not _free(a.goal) or a.cursor>=a.path.size() or not _visible(a.seat,a.path[a.cursor]) or not _route_step_allowed(a.seat,a.path[a.cursor],a.goal):
			var path:=_repair_path(a.seat,a.pos,_attack_land("facility",target,spec))
			if not _keep_path(a,path,false):a.mode="idle";_clear_path(a);return
		_walk(a,spec.speed);return
	# Existing native damage/cooldown/target destruction, not new combat.
	super._attack_tick(a)

func _destroy_house(index:int):
	if index<0 or index>=sites.size() or sites[index].kind not in [R410_WALL,R411_GATE,R420_HUB]:
		super._destroy_house(index);return
	var s:Dictionary=sites[index]
	s.hp=0.
	if s.kind==R420_HUB and r420_hubs.has(index):r420_hubs[index].local={}
	if s.kind==R420_HUB:r440_worker_rallies.erase(index)
	_cancel_target_repairs(s.owner,"facility",index)
	for c:Vector2i in site_footprint(s.kind,s.pos):
		# A later replacement on an old historical wall is never erased
		# by repeating a stale internal destruction callback.
		if not sites.any(func(other):return not is_same(other,s) and other.get("hp",1.)>0. and c in site_footprint(other.kind,other.pos,other.legacy_pad)):blockers.erase(c)
	deployment_dirty=true
	var builder:Dictionary=people.get(s.builder,{})
	if not builder.is_empty() and builder.mode=="build" and builder.job==index:
		# Initial and resumed wall builders are unloaded.
		_clear_path(builder);builder.mode="idle";builder.job=-1
	s.builder=-1

func _lose_keep(seat:int):
	if seat==0:r440_worker_rallies.clear()
	# Explicit game consequence: an intact keep is the refuge's physical
	# protection; actual keep defeat kills its occupants, never revives or
	# invisibly relocates a villager. Approaching workers keep old defeat
	# semantics. Ordinary defeated actor history remains in people.
	for id:int in r435_refuge.keys():
		var a:Dictionary=people[id]
		if a.seat!=seat:continue
		if r435_refuge[id].phase=="inside":a.hp=0.
		r435_refuge.erase(id)
	if r410_wall_scope():
		for i:int in sites.size():
			if sites[i].owner==seat and sites[i].kind in [R410_WALL,R411_GATE,R420_HUB] and sites[i].hp>0.:_destroy_house(i)
	super._lose_keep(seat)


# R411 explicit actor-seat passages. Construction, neutral route flood,
# endpoint queries and all older models keep globally closed occupancy.
# No temporary blocker mutation. Only genuine completed, living allied
# center in current sight may be used by the shared transit authority.
func _route_passages(seat:int)->Dictionary:
	var passable:Dictionary={}
	if not r410_wall_scope() or not _live(seat):return passable
	for site:Dictionary in sites:
		if site.kind==R411_GATE and site.done and site.hp>0. and _live(site.owner) and allied(seat,site.owner) and _visible(seat,site.pos) and map.can_walk(site.pos) and blockers.has(site.pos):
			passable[site.pos]=true
	return passable


# R414 exact native paid fortification maintenance. This is the existing
# repair clock/fee/worker authority, not a separate healing mechanic.
# Current full footprint sight, own completed living site, unloaded owned
# worker and legal external contact are still required; gate occupancy
# and passage permission are never altered by a repair order.
func r414_fort_repair_kind(kind:String)->bool:
	return kind in [R410_WALL,R411_GATE] and r410_wall_scope()

func _repair_target(seat:int,kind:String,index:int)->Dictionary:
	if kind!="facility" or index<0 or index>=sites.size() or sites[index].kind not in [R410_WALL,R411_GATE]:
		return super._repair_target(seat,kind,index)
	var site:Dictionary=sites[index]
	if not r414_fort_repair_kind(site.kind) or not repair_enabled() or not _can_order(seat) or site.owner!=seat or not site.done or site.hp<=0.:return {}
	var hp:float=_building_spec(site.kind).hp
	if site.hp>=hp or not site_footprint(site.kind,site.pos).all(func(c):return _visible(seat,c)):return {}
	return {"data":site,"max_hp":hp,"contacts":site_contact(site.kind,site.pos)}

func r414_fort_repair_quote(seat:int,index:int)->Dictionary:
	if index<0 or index>=sites.size() or not r414_fort_repair_kind(sites[index].kind):return {}
	var target:=_repair_target(seat,"facility",index)
	if target.is_empty():return {}
	var amount:float=minf(REPAIR_HP,target.max_hp-target.data.hp)
	return {"amount":amount,"wood":ceili(amount/REPAIR_HP_PER_WOOD),"left":target.max_hp-target.data.hp}

# Native standard R102 research vertical slice: one paid worker-production hub
# at an actually secure owned outer flag. No extra stock/cap/keep.
const R420_HUB="r420_frontier_hub"
const R420_HUB_SPEC={"cost":[50,70,20],"seconds":18.0,"hp":190.0,"unit":""}
const R420_FOUND_MIN=4
const R420_FOUND_MAX=7
const R420_FOUNDER_RADIUS=9
var r420_hub_admitted:=false
var r420_hubs:Dictionary={}
func r420_hub_scope()->bool:
	return r420_hub_admitted and r410_wall_scope() and players.size()==6

# Native normal entry and normal strict model restore are the only callers.
func r420_admit_hub()->bool:
	if not r410_wall_scope() or players.size()!=6 or not role_masks.has(R420_HUB):return false
	r420_hub_admitted=true
	return true

func _r420_secure(seat:int,flag:int)->bool:
	if not r420_hub_scope() or not _can_order(seat) or flag<=0 or flag>=outposts.size():return false
	var f:Dictionary=outposts[flag]
	return _visible(seat,f.pos) and f.owner==seat and f.hp>0. and not _flag_contested(flag)

func _r420_flag(seat:int,center:Vector2i)->int:
	var best:=-1
	var dist:=R420_FOUND_MAX+1
	for i:int in range(1,outposts.size()):
		var d:int=map.distance(center-outposts[i].pos)
		if d>=R420_FOUND_MIN and d<dist and _r420_secure(seat,i):
			best=i;dist=d
	return best

func _r420_slot(seat:int)->bool:
	for i:int in r420_hubs:
		var s:Dictionary=sites[i]
		if s.owner!=seat:continue
		# No hidden slot release from secret destruction.
		if s.hp>0. or not site_footprint(R420_HUB,s.pos).all(func(c):return _visible(seat,c)):return false
	return true

func _r420_build_hub(a:Dictionary,center:Vector2i,pad:int)->bool:
	var seat:int=a.seat
	if not r420_hub_scope() or pad>=0 or a.cargo!=0 or a.kind!="worker" or players[seat].age<2 or not _r420_slot(seat):return false
	var flag:=_r420_flag(seat,center)
	if flag<0 or map.distance(a.pos-outposts[flag].pos)>R420_FOUNDER_RADIUS:return false
	var cells:=site_footprint(R420_HUB,center)
	if cells.is_empty() or not cells.all(func(c):return _visible(seat,c) and _free(c) and not live_flag_stock_at(c)):return false
	if r435_exposed_people().any(func(b):return b.hp>0. and _live(b.seat) and b.pos in cells):return false
	for c:Vector2i in cells:blockers[c]=true
	var contacts:Array=site_contact(R420_HUB,center).filter(func(c):return _visible(seat,c) and _free(c))
	if contacts.size()<2 or not _open_routes_survive(players[seat].entry,seat,contacts,2):
		for c:Vector2i in cells:blockers.erase(c)
		return false
	var path:=_repair_path(seat,a.pos,contacts)
	var before:Array=bank(seat)
	if path.is_empty() or not _pay(seat,R420_HUB_SPEC.cost):
		for c:Vector2i in cells:blockers.erase(c)
		return false
	var i:int=sites.size()
	sites.append({"owner":seat,"kind":R420_HUB,"pos":center,"exit":path.goal,"legacy_pad":false,"remaining":R420_HUB_SPEC.seconds,"builder":a.id,"queue":[],"done":false,"hp":R420_HUB_SPEC.hp})
	r420_hubs[i]={"flag":flag,"foundation":{"tick":ticks,"founder":a.id,"before":before,"after":bank(seat)},"local":{}}
	deployment_dirty=true
	_keep_path(a,path);a.job=i;a.mode="build"
	return true

func r420_found_hub(seat:int,worker:int,flag:int,center:Vector2i)->bool:
	return _r420_flag(seat,center)==flag and flag>0 and build_open(seat,worker,R420_HUB,center)

func _r420_ready(seat:int,i:int)->bool:
	if not r420_hub_scope() or not _can_order(seat) or not r420_hubs.has(i) or i<0 or i>=sites.size():return false
	var s:Dictionary=sites[i]
	return s.kind==R420_HUB and s.owner==seat and s.done and s.hp>0. and _r420_secure(seat,r420_hubs[i].flag) and site_footprint(R420_HUB,s.pos).all(func(c):return _visible(seat,c))

func _r420_pending(seat:int)->int:
	var count:=0
	for i:int in r420_hubs:
		if sites[i].owner==seat and sites[i].hp>0. and not r420_hubs[i].local.is_empty():count+=1
	return count

func hire_worker(seat:int)->bool:
	if r420_hub_scope() and _can_order(seat) and worker_population(seat)+_r420_pending(seat)>=worker_cap(seat):return false
	return super.hire_worker(seat)

func r420_hire_local_worker(seat:int,i:int)->bool:
	if not _r420_ready(seat,i) or not r420_hubs[i].local.is_empty():return false
	if worker_population(seat)+int(players[seat].worker_ready>0)+_r420_pending(seat)>=worker_cap(seat):return false
	var before:Array=bank(seat)
	if not _pay(seat,WORKER_COST):return false
	r420_hubs[i].local={"tick":ticks,"left":WORKER_TICKS,"before":before,"after":bank(seat)}
	return true

func _hire_tick():
	super._hire_tick()
	if not r420_hub_scope():return
	for i:int in r420_hubs:
		var record:Dictionary=r420_hubs[i]
		var s:Dictionary=sites[i]
		var local:Dictionary=record.local
		if local.is_empty() or not _r420_ready(s.owner,i):continue
		# Owned current uncontested flag only; retain prepaid queue while
		# contested, hidden, blocked or new housing capacity lost.
		if local.left>0:local.left-=1
		if local.left>0 or worker_population(s.owner)>=worker_cap(s.owner):continue
		for c:Vector2i in site_contact(R420_HUB,s.pos):
			if not _visible(s.owner,c) or not _free(c) or r435_exposed_people().any(func(a):return a.hp>0. and _live(a.seat) and a.pos==c):continue
			var id:int=_spawn(s.owner,"worker",c)
			players[s.owner].worker_ids.append(id)
			record.local={}
			_r440_worker_born(s.owner,id,i)
			break

func resume_construction(seat:int,worker:int,site_id:int)->bool:
	if site_id<0 or site_id>=sites.size() or sites[site_id].kind!=R420_HUB:return super.resume_construction(seat,worker,site_id)
	var a:=_actor(seat,worker,true);var s:Dictionary=sites[site_id]
	if not r420_hub_scope() or a.is_empty() or a.mode=="build" or a.cargo>0 or s.owner!=seat or s.done or s.hp<=0. or not r420_hubs.has(site_id):return false
	var flag:int=r420_hubs[site_id].flag
	if not _r420_secure(seat,flag) or map.distance(a.pos-outposts[flag].pos)>R420_FOUNDER_RADIUS or not site_footprint(R420_HUB,s.pos).all(func(c):return _visible(seat,c)):return false
	var old:Dictionary=people.get(s.builder,{})
	if not old.is_empty() and old.hp>0. and old.mode=="build" and old.job==site_id:return false
	var path:=_repair_path(seat,a.pos,site_contact(R420_HUB,s.pos))
	if not _keep_path(a,path):return false
	s.builder=worker;s.exit=path.goal;a.job=site_id;a.mode="build"
	return true

func _work_build(a:Dictionary):
	if a.job<0 or a.job>=sites.size() or sites[a.job].kind!=R420_HUB:super._work_build(a);return
	var s:Dictionary=sites[a.job]
	if s.done:return
	if s.hp<=0. or s.builder!=a.id or a.cargo>0 or not r420_hub_scope() or not r420_hubs.has(a.job):_clear_path(a);a.mode="idle";a.job=-1;return
	if not _r420_secure(a.seat,r420_hubs[a.job].flag) or not site_footprint(R420_HUB,s.pos).all(func(c):return _visible(a.seat,c)):return
	var contacts:=site_contact(R420_HUB,s.pos)
	if not a.goal in contacts or not _visible(a.seat,a.goal) or not _free(a.goal) or (a.pos!=a.goal and (a.cursor>=a.path.size() or not _visible(a.seat,a.path[a.cursor]) or not _route_step_allowed(a.seat,a.path[a.cursor],a.goal))):
		var path:=_repair_path(a.seat,a.pos,contacts)
		if not _keep_path(a,path,false):_halt_construction(a,s);return
		s.exit=path.goal
	super._work_build(a)


# R435 real worker refuge: no extra building, healing, combat fire or
# population slot. A paid roster worker physically walks to one exact
# visible legal keep contact before entering. Exposed until arrival.
const R435_REFUGE_CAP:=5
var r435_refuge:Dictionary={}

func r435_refuge_scope()->bool:return r420_hub_scope()

func r435_actor_exposed(id:int)->bool:
	return not r435_refuge.has(id) or r435_refuge[id].phase!="inside"

func r435_exposed_people()->Array:
	return people.values() if r435_refuge.is_empty() else people.values().filter(func(a):return r435_actor_exposed(a.id))

func r435_refuge_contacts(seat:int)->Array:
	if not r435_refuge_scope() or not _can_order(seat):return []
	var keep:Vector2i=players[seat].keep
	var radius:int=map.keep_radius+1
	# Exact existing native keep repair contact geometry, only currently
	# visible free physical cells. No hidden terrain/actor probe.
	return map.area(keep,radius).filter(func(c):return map.distance(c-keep)==radius and _visible(seat,c) and _free(c))

func r435_refuge_count(seat:int)->int:
	return r435_refuge.keys().filter(func(id):return people.has(id) and people[id].seat==seat).size()

func _r435_contact_free(seat:int,id:int,c:Vector2i)->bool:
	if not c in r435_refuge_contacts(seat):return false
	if r435_exposed_people().any(func(a):return a.id!=id and a.hp>0. and _live(a.seat) and a.pos==c):return false
	# Distinct reserved approach endpoints for one resident each.
	return not r435_refuge.keys().any(func(other):return other!=id and people[other].seat==seat and r435_refuge[other].phase=="approach" and r435_refuge[other].contact==c)

func r435_refuge_order(seat:int,id:int)->bool:
	var a:Dictionary=_actor(seat,id,true)
	if not r435_refuge_scope() or a.is_empty() or a.cargo!=0 or a.mode in ["build","repair","depot_build"] or r435_refuge.has(id) or r435_refuge_count(seat)>=R435_REFUGE_CAP:return false
	var contacts:Array=r435_refuge_contacts(seat).filter(func(c):return _r435_contact_free(seat,id,c))
	var route:Dictionary=_repair_path(seat,a.pos,contacts)
	if route.is_empty() or not _keep_path(a,route):return false
	a.mode="move";a.attack={};a.job=-1
	# No harvested produce discarded: a.cargo==0 and existing native
	# accepted move only. Clear old empty-work farm contact if needed.
	a.erase("farm_contact");a.phase="seek";a.work=0.
	r435_refuge[id]={"phase":"approach","contact":route.goal,"tick":ticks}
	return true

func _keep_path(a:Dictionary,found:Dictionary,new_command:bool=true)->bool:
	if not r435_actor_exposed(a.id):return false
	var ok:bool=super._keep_path(a,found,new_command)
	# A different accepted ordinary command cancels an approaching
	# reservation; a rejected command never changes the refuge.
	if ok and new_command:r435_refuge.erase(a.id)
	return ok

func _walk(a:Dictionary,speed:float)->bool:
	var row:Dictionary=r435_refuge.get(a.id,{})
	if not row.is_empty() and row.phase=="approach":
		if a.mode!="move" or a.goal!=row.contact or not _r435_contact_free(a.seat,a.id,row.contact):
			r435_refuge.erase(a.id);_clear_path(a);return true
		if a.pos!=a.goal and (a.cursor>=a.path.size() or not _visible(a.seat,a.path[a.cursor]) or not _route_step_allowed(a.seat,a.path[a.cursor],a.goal)):
			var re:=_repair_path(a.seat,a.pos,[row.contact])
			if re.is_empty() or not _keep_path(a,re,false):
				r435_refuge.erase(a.id);_clear_path(a);return true
	return super._walk(a,speed)

func _r242_finish_manual_move(a:Dictionary)->bool:
	var row:Dictionary=r435_refuge.get(a.id,{})
	if row.is_empty() or row.phase!="approach":return super._r242_finish_manual_move(a)
	if a.hp<=0. or a.cargo!=0 or a.pos!=row.contact or not _r435_contact_free(a.seat,a.id,row.contact):
		r435_refuge.erase(a.id);return false
	# Arrival through actual native walk. This is the interior state
	# transition via a legitimate exterior contact, not a movement shortcut.
	# Keep center is solid and intrinsically unwalkable. Exposed predicate
	# removes this historical occupant from physical/fog/target queries.
	a.pos=players[a.seat].keep
	_clear_path(a);a.mode="idle";a.job=-1;a.attack={};a.work=0.
	row.phase="inside";row["entered"]=ticks
	return true

func r435_refuge_exit(seat:int,id:int)->bool:
	if not r435_refuge_scope() or not _can_order(seat) or not r435_refuge.has(id) or r435_refuge[id].phase!="inside" or not people.has(id):return false
	var a:Dictionary=people[id]
	if a.seat!=seat or a.kind!="worker" or a.hp<=0. or a.cargo!=0:return false
	var contact:Vector2i=r435_refuge[id].contact
	var cells:Array=r435_refuge_contacts(seat)
	cells.sort_custom(func(x,y):var dx:int=map.distance(x-contact);var dy:int=map.distance(y-contact);return dx<dy if dx!=dy else (x.x<y.x if x.x!=y.x else x.y<y.y))
	for c:Vector2i in cells:
		if not _r435_contact_free(seat,id,c):continue
		# Explicit legal exterior reappearance of SAME existing actor.
		# No spawn, no heal, no fee or resource mutation.
		r435_refuge.erase(id);a.pos=c;_clear_path(a);a.mode="idle";a.job=-1
		return true
	return false

func _r435_prune():
	if r435_refuge.is_empty():return
	for id:int in r435_refuge.keys():
		var a:Dictionary=people.get(id,{})
		var row:Dictionary=r435_refuge[id]
		if a.is_empty() or a.hp<=0. or not _live(a.seat) or (row.phase=="approach" and (a.mode!="move" or a.goal!=row.contact)):
			r435_refuge.erase(id)

# R440 native normal human worker resource-job rally. Independent from
# normal military ground rally: a resource preference, no extra spend,
# no reassignment of existing workers, and only native gather at birth.
# Source -1 is own home keep; nonnegative is own completed R420 hub.
var r440_worker_rallies:Dictionary={}

func r440_worker_rally_scope()->bool:return r420_hub_scope()

func r440_rally_source_visible(seat:int,source:int)->bool:
	if not r440_worker_rally_scope() or seat!=0 or not _can_order(seat):return false
	if source==-1:return _visible(seat,players[seat].keep)
	if source<0 or source>=sites.size() or not r420_hubs.has(source):return false
	var site:Dictionary=sites[source]
	return site.kind==R420_HUB and site.owner==seat and site.hp>0. and site.done and site_footprint(R420_HUB,site.pos).all(func(c):return _visible(seat,c))

func _r440_home_target(seat:int,node:int)->bool:
	var n:Dictionary=stock[node]
	if n.source>=0 or not home_survey[seat].has(n.pos):return false
	if node in players[seat].stocks:return true
	if n.has("farm_site") or n.has("woodlot_site"):
		var sid:int=n.get("farm_site",n.get("woodlot_site",-1))
		if sid<0 or sid>=sites.size():return false
		var site:Dictionary=sites[sid]
		return site.owner==seat and site.done and site.hp>0. and _visible(seat,site.pos)
	return false

func r440_rally_target_valid(seat:int,source:int,node:int)->bool:
	if not r440_rally_source_visible(seat,source) or node<0 or node>=stock.size():return false
	var n:Dictionary=stock[node]
	# Visibility before live ownership/quantity. No hidden depletion,
	# capture or building destruction oracle through the preference UI.
	if not _visible(seat,n.pos) or n.owner!=seat or n.left<=0:return false
	if source==-1:return _r440_home_target(seat,node)
	var flag:int=r420_hubs[source].flag
	return _r420_ready(seat,source) and n.source==flag and node in outposts[flag].stocks and satellite_fields.has(node) and _satellite_available(seat,node)

func r440_set_worker_rally(seat:int,source:int,node:int)->bool:
	# Preference only; a later native birth owns actual route/contact
	# admission, capacity and gather order. No worker/stock/bank changes.
	if not r440_rally_target_valid(seat,source,node):return false
	r440_worker_rallies[source]=node
	return true

func r440_clear_worker_rally(seat:int,source:int)->bool:
	if not r440_rally_source_visible(seat,source) or not r440_worker_rallies.has(source):return false
	r440_worker_rallies.erase(source)
	return true

func r440_worker_rally_state(seat:int,source:int)->Dictionary:
	if not r440_rally_source_visible(seat,source):return {}
	var node:int=int(r440_worker_rallies.get(source,-1))
	if node<0:return {"configured":false,"available":false}
	var live:bool=r440_rally_target_valid(seat,source,node)
	# Only expose target id/type/pose if currently legally visible/owned.
	# A stale preference is reported generically and may be cleared.
	return {"configured":true,"available":true,"node":node,"kind":stock[node].kind,"position":stock[node].pos} if live else {"configured":true,"available":false}

func _r440_worker_born(seat:int,id:int,source:int):
	if not r440_worker_rally_scope() or seat!=0 or not r440_worker_rallies.has(source):return
	var node:int=r440_worker_rallies[source]
	if not r440_rally_target_valid(seat,source,node):return
	# Normal typed/native route and gather contact/slot validations own
	# actual assignment. If a path/slot fails the newborn remains idle;
	# preference persists and does not retask other workers or retry.
	gather(seat,id,node)
