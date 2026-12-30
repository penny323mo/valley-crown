extends "res://frontier_v35_civic_crossroads_food_access_match.gd"
## Isolated opt-in native candidate. Existing V35/default map, save codec,
## views, AI script identities, menus, web bridge and PCK are unchanged.
## This source must be parsed and qualified in an isolated project first.
const ParallelMap=preload("res://frontier_v45_civic_parallel_fronts_geometry_candidate.gd")
const PARALLEL_MODEL_PROFILE:="v102_parallel_fronts_equal_neutral_model_profile_v1"
const PARALLEL_MODEL_ID:="v102_parallel_fronts_equal_neutral_model_v1"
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
	if count!=6 or requested_layout_identity!=PARALLEL_MODEL_ID or requested_development!=PARALLEL_MODEL_PROFILE or profile!="grand_estates_realm" or map_profile!="stronghold" or resource_profile!="belt" or landscape_profile!="plain" or requested_settlement!=VALLEY_COMPACT_HALL_COMBAT or map_pattern!=0:return false
	open_ready=false;open_identity="";open_failure=""
	roster_ready=false;roster_identity="";roster_plan.clear();roster_failure="";_roster_used.clear()
	storehouse_scope=false;doctrine_scope=false;fortified_scope=false
	satellite_ready=false;satellite_layout_identity="";satellite_fields.clear()
	_roster_boot=false;_doctrine_initializing=false;_fortified_initializing=false
	var candidate:=ParallelMap.new()
	if not candidate.setup(count,map_profile,resource_profile,landscape_profile,map_pattern,ParallelMap.CANDIDATE_ID):return _parallel_abort("parallel geometry: "+candidate.geometry_error)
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
	return true

func openlands_enabled()->bool:
	return open_ready and open_identity==PARALLEL_MODEL_ID and players.size()==6 and map.get_script()==ParallelMap and map.candidate_ready and map.mirror_layout_id==ParallelMap.CANDIDATE_ID and development_profile==PARALLEL_MODEL_PROFILE and economy_profile=="grand_estates_realm" and victory_profile=="conquest" and map.profile_id=="stronghold" and map.resource_profile=="belt" and map.landscape_profile=="plain" and map.resource_pattern==0 and valley_compact_hall_combat_enabled()

func satellite_enabled()->bool:
	return satellite_ready and satellite_layout_identity==PARALLEL_MODEL_ID+"-fields" and doctrine_enabled() and satellite_fields.size()==NEUTRAL_NODES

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
		if route_lengths!=[46,65,70] or route_total!=[690,780,255]:return false
	roster_plan={"plan_id":PARALLEL_MODEL_ID+"-opening","seats":map.opening_roster.duplicate(true)}
	return true
