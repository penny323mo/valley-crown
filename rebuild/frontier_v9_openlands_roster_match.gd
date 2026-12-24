extends "res://frontier_v9_roster_lab_match.gd"
## NEW exact private model with already measured Openlands geometry,
## ordinary V9 allocation and the separately measured roster.
const OpenMap=preload("res://frontier_v9_openlands_lab.gd")
const OPEN_MODEL_PROFILE:="v9_openlands_roster_lab_v1"
const OPEN_MODEL_IDS:={2:"v9_openlands_roster_2p_v1",4:"v9_openlands_roster_4p_v1",6:"v9_openlands_roster_6p_v1"}
const FIELD_OFFSETS:={2:[9,13,17],4:[9,13,17],6:[7,9,11]}
var open_identity:=""
var open_ready:=false
var open_failure:=""

func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
	if not OPEN_MODEL_IDS.has(count) or requested_layout_identity!=OPEN_MODEL_IDS[count] or requested_development!=OPEN_MODEL_PROFILE or profile!="grand_estates_realm" or map_profile!="stronghold" or resource_profile!="belt" or landscape_profile!="plain" or requested_settlement!=VALLEY_COMPACT_HALL_COMBAT or map_pattern!=0:return false
	open_ready=false;open_identity="";open_failure=""
	roster_ready=false;roster_identity="";roster_plan.clear();roster_failure="";_roster_used.clear()
	storehouse_scope=false;doctrine_scope=false;fortified_scope=false
	satellite_ready=false;satellite_layout_identity="";satellite_fields.clear()
	_doctrine_initializing=false;_fortified_initializing=false
	for i:int in count:_roster_used.append(0)
	var candidate:=OpenMap.new()
	if not candidate.setup(count,map_profile,resource_profile,landscape_profile,map_pattern,OpenMap.OPENLANDS_IDS[count]):open_failure="geometry rejected "+candidate.geometry_error;return false
	map=candidate
	_roster_boot=true;_doctrine_initializing=true
	var ok:=_allocate_openlands(count,profile,requested_settlement,requested_development)
	_doctrine_initializing=false;_roster_boot=false
	if not ok or not roster_failure.is_empty() or roster_plan.is_empty() or not _roster_used.all(func(v):return v==9):open_failure="actual initial roster/allocation rejected "+roster_failure;return false
	for p:Dictionary in players:
		for i:int in p.worker_ids.size():
			var a:Dictionary=people[p.worker_ids[i]]
			if a.mode!="gather" or a.job!=p.stocks[Roster.JOBS[i]]:open_failure="actual ordinary initial job rejected";return false
	role_masks["storehouse"]=_storehouse_mask()
	if not _attach_open_fields():return false
	storehouse_scope=true;doctrine_scope=true;fortified_scope=true
	open_identity=requested_layout_identity;roster_identity=requested_layout_identity
	satellite_layout_identity=open_identity+"-fields";satellite_ready=true
	roster_ready=true;open_ready=true;deployment_dirty=true
	return roster_enabled()

func openlands_enabled()->bool:
	return open_ready and OPEN_MODEL_IDS.get(players.size(),"")==open_identity and map.get_script()==OpenMap and map.mirror_layout_id==OpenMap.OPENLANDS_IDS.get(players.size(),"") and development_profile==OPEN_MODEL_PROFILE and economy_profile=="grand_estates_realm" and victory_profile=="conquest" and map.profile_id=="stronghold" and map.resource_profile=="belt" and map.landscape_profile=="plain" and map.resource_pattern==0 and valley_compact_hall_combat_enabled()
func doctrine_enabled()->bool:
	return openlands_enabled() and fortified_scope and doctrine_scope and storehouse_scope and role_masks.has("storehouse") and not production_halls_enabled() and not forward_depot_enabled()
func satellite_enabled()->bool:
	return satellite_ready and satellite_layout_identity==open_identity+"-fields" and doctrine_enabled() and satellite_fields.size()==3*players.size()
func roster_enabled()->bool:
	return roster_ready and roster_identity==open_identity and satellite_enabled() and storehouse_enabled()

func _attach_open_fields()->bool:
	# Explicit existing V9 semantic finite fields at the same ordinal
	# axial offsets from each actual wider outer flag. New geometry must
	# independently qualify; old absolute seeds not reused as map identity.
	var n:=players.size()
	@warning_ignore("integer_division")
	var ring:int=map.base_ring/2
	var records:Array=[]
	var covered:Dictionary={}
	for kind:int in 3:
		for i:int in n:
			var d:int=FIELD_OFFSETS[n][kind]
			var local:=Vector2i(0,map.inner_ring+7+d) if n==2 else Vector2i(ring+d,ring+d)
			var c:Vector2i=map.rotate(local,map.seat_turns(i))
			var radius_:int=[1,2,1][kind]
			for q:Vector2i in map.area(c,radius_):
				if not map.can_walk(q) or map.artery_cells.has(q) or covered.has(q) or flag_stock_cells.has(q):open_failure="new actual field mask collision";return false
				for district:Dictionary in home_survey:
					if district.has(q):open_failure="new field overlaps known home";return false
				for flag:Vector2i in map.neutral:
					if map.distance(q-flag)<=map.yard_radius+3:open_failure="new field touches protected flag";return false
				covered[q]=true
			records.append({"center":c,"radius":radius_,"kind":kind,"amount":[180,210,65][kind],"proposed_outer_flag":i+1,"neighbour_seats":[0,1] if n==2 else [i,(i+1)%n]})
	if covered.size()!=SatelliteGeometry.MASK_COUNTS[n]:open_failure="new field mask count";return false
	for f:Dictionary in records:
		var node:=_create_stock(f.center,f.kind,f.amount,-1,f.proposed_outer_flag)
		var mask:Array=map.area(f.center,f.radius)
		map.stock_mask[f.center]=mask
		for q:Vector2i in mask:
			var index:int=map.index(q)
			map.stock_cover[index]=1;map.solid[index]=1
		outposts[f.proposed_outer_flag].stocks.append(node)
		flag_stock_cells[f.center]=node
		satellite_fields[node]=f
	# Preserve global legal connected home/stock/flag routes after actual
	# masks. These are model geometry checks, not AI hidden information.
	for seat:int in n:
		if not _open_routes_survive(players[seat].entry,seat):open_failure="new fields sever actual routes";return false
	return satellite_fields.size()==3*n

# Exact recovered V9 TeamMatch allocation body, actual initial _spawn
# dispatches the separately qualified new roster plan, not visual offsets.
func _allocate_openlands(count:int,profile:String,requested_settlement:String,requested_development:String)->bool:
	economy_profile=profile
	settlement_profile=requested_settlement
	development_profile=requested_development
	forward_depots.clear()
	victory_profile="conquest" if profile in ["grand_estates_military","grand_estates_realm","grand_estates_realm_charter"] else "standard"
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
	home_survey.clear()
	home_sight_indices.clear()
	home_food_handoff_seat=-1
	players.clear()
	people.clear()
	stock.clear()
	outposts.clear()
	flag_stock_cells.clear()
	sites.clear()
	blockers.clear()
	deployment_reachable.clear()
	deployment_dirty=true
	next_id=1
	ticks=0
	time=0.0
	hold=[0.0,0.0]
	winner=-1
	reason=""
	for i in count:
		var template:Dictionary=map.seats[i]
		var player={"seat":i,"team":template.team,"role":template.role,"keep":template.keep,
			"entry":template.entry,"hp":HOME_HP,"bank":(GRAND_BANK if grand_economy() else INITIAL_BANK).duplicate(),"deposited":[0,0,0],
			"stocks":[],"worker_ids":[],"troop_ids":[],"pledges":[]}
		if grand_economy():player.worker_ready=0
		if guild_enabled():
			player.age=1;player.age_ready=0;player.crop_delivered=0;player.guild_ready=0;player.guild_site=-1
		if economy_profile=="grand_guilds_forestry":player.managed_wood_delivered=0 # Realm initializes only on a real delivery
		if charter_enabled():player.charter_choice="";player.charter_pending="";player.charter_site=-1;player.charter_ready=0
		players.append(player)
		var survey:Dictionary={}
		var survey_indices:=PackedInt32Array()
		if map.profile_id in ["spacious","stronghold"]:
			survey=map.district_cells[i].duplicate()
			for c:Vector2i in survey:survey_indices.append(map.index(c))
		else:
			# Live local sight belongs to the surviving team home, not the camera.
			for dx in range(-22,23):
				for dy in range(-14,15):
					# Rounded envelope includes connected approaches and actual plot masks.
					if pow(absf(dx)/22.0,4)+pow(absf(dy)/14.0,4)>1.0:continue
					var p:Vector2i=template.keep+map.rotate(Vector2i(dx,dy),i)
					if map.distance(p)>=map.radius:continue
					survey[p]=true
					survey_indices.append(map.index(p))
		home_survey.append(survey)
		home_sight_indices.append(survey_indices)
		for node in template.resources:
			var nr=_create_stock(node.cell,node.kind,node.amount*(1 if map.resource_profile=="belt" else (3 if grand_economy() and node.kind!=2 else (2 if grand_economy() else 1))),i,-1)
			player.stocks.append(nr)
		for j in (GRAND_WORKERS if grand_economy() else 5):
			var id=_spawn(i,"worker",template.entry)
			player.worker_ids.append(id)
			# Split opening cutters across both forests so one exhausted pile does not strand both.
			gather(i,id,player.stocks[([0,0,1,4,2,5,3] if grand_economy() else [0,0,1,4,2])[j]])
		for unit in ["spear","bow"]:
			player.troop_ids.append(_spawn(i,unit,template.entry))
	for p in map.neutral:
		var site={"pos":p,"owner":-1,"hp":0.0,"stocks":[]}
		var i=outposts.size()
		var offsets:Array=[Vector2i(-4,0),Vector2i(0,4),Vector2i(4,0)]
		if i==0:
			offsets=[Vector2i(-4,0),Vector2i(0,-4),Vector2i(-2,-2)]
		for kind in 3:
			var target:Vector2i=p+map.rotate(offsets[kind],(2*(i-1) if count==2 and i>0 else maxi(i-1,0)))
			# V2 isolated mirror geometry: exact physical neutral attachments,
			# no new stock, fee or ownership rule. Existing map gate is false;
			# qualify explicit model/map version before any public activation.
			if map.mirror_six_team_layout() or map.valley_hex_team_layout():target=_mirrored_neutral_stock_cell(i,kind)
			elif map.mirror_four_team_layout() or map.valley_square_team_layout():target=_mirrored_four_neutral_stock_cell(i,kind)
			var allotment:int=[50,50,20][kind]
			if i==0:allotment=[25,25,10][kind]
			var primary:=_create_stock(target,kind,allotment,-1,i)
			flag_stock_cells[target]=primary
			site.stocks.append(primary)
			if i==0:
				var twin:=_create_stock(-target,kind,allotment,-1,i)
				flag_stock_cells[-target]=twin
				site.stocks.append(twin)
		outposts.append(site)
	return true
