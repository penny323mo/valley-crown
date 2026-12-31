extends "res://frontier_compact_satellite_match.gd"
## NEW exact private model with already measured Openlands geometry,
## ordinary V9 allocation and the separately measured roster.
const OpenMap=preload("res://frontier_v15_civic_crossroads_geometry.gd")
const OPEN_MODEL_PROFILE:="v17_civic_crossroads_timber_model_v1"
const OPEN_MODEL_IDS:={2:"v17_civic_crossroads_timber_model_2p_v1",4:"v17_civic_crossroads_timber_model_4p_v1",6:"v17_civic_crossroads_timber_model_6p_v1"}
const VARIANT_ID:="crossroads_timber_frontier"
const VariantPlan=preload("res://frontier_resource_variant_plan.gd")
const Pockets=preload("res://frontier_v15_civic_crossroads_pockets.gd")
const Roster=preload("res://frontier_v15_civic_crossroads_roster.gd")
var roster_identity:=""
var roster_plan:Dictionary={}
var roster_failure:=""
var roster_ready:=false
var _roster_boot:=false
var _roster_used:Array[int]=[]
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
	return satellite_ready and satellite_layout_identity==open_identity+"-fields" and doctrine_enabled() and satellite_fields.size()==5*players.size()
func roster_enabled()->bool:
	return roster_ready and roster_identity==open_identity and satellite_enabled() and storehouse_enabled()

func _attach_open_fields()->bool:
	# New explicit budget-balanced scenario. Geometry candidate is chosen
	# with exact real legal masks across all rotated sectors before allocation.
	var n:=players.size()
	var ordinary:=Pockets.choose(map,home_survey)
	var records:=VariantPlan.transform(ordinary,VARIANT_ID)
	if records.size()!=ordinary.size() or not Pockets.legal(map,home_survey,records):open_failure="typed timber layout rejected";return false
	if records.size()!=5*n:open_failure="no legal symmetric outer pockets";return false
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
	return satellite_fields.size()==5*n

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

# A real intact controlled outer flag supplies only four-cell local
# current sight, matching the existing military contest radius. No
# auto-survey of its distant finite resources and no remembered-source
# access. Existing old models are never dispatched here.
const FLAG_LOCAL_SIGHT:=4
func pocket_flag_sight_sources(seat:int)->Array[Vector2i]:
	var result:Array[Vector2i]=[]
	if not satellite_enabled() or seat<0 or seat>=players.size() or not _live(seat):return result
	for i:int in range(1,outposts.size()):
		var flag:Dictionary=outposts[i];var owner:int=flag.owner
		if owner>=0 and owner<players.size() and flag.hp>0.0 and _live(owner) and allied(seat,owner):result.append(flag.pos)
	return result

func _visible(seat:int,p:Vector2i)->bool:
	if super._visible(seat,p):return true
	for c:Vector2i in pocket_flag_sight_sources(seat):
		if map.distance(c-p)<=FLAG_LOCAL_SIGHT:return true
	return false

func _repair_visible_cells(seat:int)->Dictionary:
	var visible:=super._repair_visible_cells(seat)
	for c:Vector2i in pocket_flag_sight_sources(seat):
		for q:Vector2i in map.area(c,FLAG_LOCAL_SIGHT):visible[q]=true
	return visible

# Same previously qualified authoritative spawn dispatch; only exact new roster source binding.
func _spawn(seat:int,kind:String,at:Vector2i)->int:
	if not _roster_boot:return super._spawn(seat,kind,at)
	if roster_plan.is_empty() and roster_failure.is_empty():
		roster_plan=Roster.plan(map)
		if roster_plan.is_empty():roster_failure="no exact common 9-role opening geometry"
	if not roster_failure.is_empty():return super._spawn(seat,kind,at)
	var role:int=_roster_used[seat]
	if role<0 or role>=9 or kind!=("worker" if role<7 else ("spear" if role==7 else "bow")):
		roster_failure="unexpected actual opening spawn role";return super._spawn(seat,kind,at)
	_roster_used[seat]+=1
	# Ordinary authoritative spawn from selected legal cell before first
	# actual tick. No teleport after game start; all later births unchanged.
	return super._spawn(seat,kind,roster_plan.seats[seat][role])

# Exact new typed keep authority: no radius fallback. The six-seat front
# relief remains genuine walkable exterior, not an invisible keep target.
func civic_keep_footprint(seat:int)->Array[Vector2i]:
	var result:Array[Vector2i]=[]
	if not openlands_enabled() or seat<0 or seat>=players.size():return result
	result.assign(map.civic_keep_cells[seat])
	return result

func civic_keep_at(viewer:int,cell:Vector2i)->int:
	if not openlands_enabled() or not _can_order(viewer) or not _visible(viewer,cell):return -1
	for p:Dictionary in players:
		if p.hp>0.0 and _visible(viewer,p.keep) and cell in civic_keep_footprint(p.seat):return p.seat
	return -1

func civic_keep_exterior(seat:int,reach:int=1)->Array[Vector2i]:
	var mask:=civic_keep_footprint(seat)
	var own:Dictionary={}
	for c:Vector2i in mask:own[c]=true
	var cells:Dictionary={}
	for c:Vector2i in mask:
		for q:Vector2i in map.area(c,reach):
			if not own.has(q) and map.can_walk(q):cells[q]=true
	var result:Array[Vector2i]=[]
	result.assign(cells.keys())
	return result

func _repair_target(seat:int,kind:String,index:int)->Dictionary:
	if kind!="keep":return super._repair_target(seat,kind,index)
	if not repair_enabled() or not _can_order(seat) or index!=seat:return {}
	var keep:Dictionary=players[seat]
	if not _visible(seat,keep.keep) or keep.hp<=0.0 or keep.hp>=HOME_HP:return {}
	return {"data":keep,"max_hp":HOME_HP,"contacts":civic_keep_exterior(seat)}

func _attack_land(kind:String,target:Dictionary,spec:Dictionary)->Array[Vector2i]:
	if kind!="keep":return super._attack_land(kind,target,spec)
	return civic_keep_exterior(int(target.owner),maxi(1,int(spec.range)-1))

func _attack_in_range(kind:String,target:Dictionary,spec:Dictionary,pos:Vector2i)->bool:
	if kind!="keep":return super._attack_in_range(kind,target,spec,pos)
	if not _free(pos):return false
	var distance_limit:=maxi(1,int(spec.range)-1)
	for c:Vector2i in civic_keep_footprint(int(target.owner)):
		if map.distance(pos-c)<=distance_limit:return true
	return false

func civic_keep_info(viewer:int,cell:Vector2i)->Dictionary:
	var target:=civic_keep_at(viewer,cell)
	if target<0:return {}
	var keep:Dictionary=players[target]
	return {"seat":target,"hp":keep.hp,"max_hp":HOME_HP}


# R242: exact fresh-only current duel, explicit human ground intent. The
# existing gather/delivery job and cargo provenance remain the authority.
# No new actor/save field; no ordinary order_move or bot rule changes.
signal r243_loaded_waypoint_stopped(actor_id:int,cell:Vector2i,cargo:int,material:int,job:int,native_tick:int)

func r242_loaded_worker_eligible(seat:int,id:int)->bool:
	if get_script().resource_path!="res://frontier_v17_civic_crossroads_timber_match.gd" or not open_ready or open_identity!=OPEN_MODEL_IDS[2] or players.size()!=2 or seat!=0 or seat!=home_food_handoff_seat:return false
	var a:Dictionary=_actor(seat,id,true)
	if a.is_empty() or a.mode not in ["gather","move"] or a.phase!="deliver" or a.cargo<=0 or a.material not in [0,1,2] or a.job<0 or a.job>=stock.size():return false
	return stock[a.job].kind==a.material and _visible(seat,a.pos)

func r242_manual_loaded_ground_move(seat:int,id:int,to:Vector2i)->bool:
	if not r242_loaded_worker_eligible(seat,id) or not _visible(seat,to) or not _free(to):return false
	var a:Dictionary=people[id]
	if a.pos==to:return false
	var route:Dictionary=_repair_path(seat,a.pos,[to])
	if not _keep_path(a,route):return false
	# _keep_path clears previous optional warehouse/forward destination,
	# not physical cargo, source job or farm/woodlot/satellite provenance.
	a.mode="move";a.attack={}
	return true

func _walk(a:Dictionary,speed:float)->bool:
	if a.mode=="move" and r242_loaded_worker_eligible(a.seat,a.id) and a.pos!=a.goal:
		# Do not replan through undisclosed topology on a blocked manual leg.
		# If no current visible route survives, resume delivery from here.
		if a.cursor>=a.path.size() or not _visible(a.seat,a.path[a.cursor]) or not _free(a.path[a.cursor]):
			if not _keep_path(a,_repair_path(a.seat,a.pos,[a.goal]),false):
				_clear_path(a);return true
	return super._walk(a,speed)

func _r242_finish_manual_move(a:Dictionary)->bool:
	if not r242_loaded_worker_eligible(a.seat,a.id):return false
	# This is arrival at the real manual waypoint (or a blocked-leg stop),
	# NOT deposit. Re-enter existing native delivery, which recomputes the
	# actual legal current destination and only credits at physical arrival.
	r243_loaded_waypoint_stopped.emit(a.id,a.pos,a.cargo,a.material,a.job,ticks)
	a.mode="gather"
	_go_home(a)
	return true

# Exact current fresh-only 1v1 home stock approaches. The old nearest
# approach can be shared indefinitely by several workers harvesting the
# same pile. Reserve only a live working/seeking peer's actual goal and
# select an ordinary equally/next closest physical contact. No new actor
# field, occupancy rule, fee, stock, movement speed or save identity.
func _duel_home_contact_scope()->bool:
	return get_script().resource_path=="res://frontier_v17_civic_crossroads_timber_match.gd" and map!=null and map.get_script()==OpenMap and map.player_count==2 and map.radius==98 and map.width==197 and map.mirror_layout_id==OpenMap.OPENLANDS_IDS[2] and not map.hex and (_roster_boot or (open_ready and open_identity==OPEN_MODEL_IDS[2]))

func gather(seat:int,id:int,node:int)->bool:
	if not _duel_home_contact_scope() or seat<0 or seat>=players.size() or node<0 or node>=stock.size() or node not in players[seat].stocks:
		return super.gather(seat,id,node)
	var a:Dictionary=_actor(seat,id,true)
	var target:Dictionary=stock[node]
	if a.is_empty() or a.mode=="build" or a.cargo>0 or target.owner!=seat or target.source>=0 or target.left<=0 or target.has("farm_site") or target.has("woodlot_site") or satellite_fields.has(node):
		return super.gather(seat,id,node)
	var claimed:Dictionary={}
	for other_id:int in players[seat].worker_ids:
		if other_id==id:continue
		var peer:Dictionary=people[other_id]
		if peer.hp>0. and peer.mode=="gather" and peer.phase=="seek" and peer.job==node:
			claimed[peer.goal]=true
	if claimed.is_empty():
		return super.gather(seat,id,node)
	var contacts:Array=map.area(target.pos,3)
	var original:Dictionary=_search(a.pos,contacts)
	if original.is_empty():return false
	if not claimed.has(original.goal):
		return _duel_install_home_contact(a,node,original)
	var alternate:Dictionary={}
	var local_goal:=Vector2i.ZERO
	# Only on an actual conflict: compare true legal path lengths to free
	# unreserved approaches. Resolve equal lengths in the same local frame
	# for both 180-degree mirrored opening seats.
	for cell:Vector2i in contacts:
		if claimed.has(cell) or not _free(cell):continue
		var route:Dictionary=_search(a.pos,[cell])
		if route.is_empty():continue
		var local:Vector2i=cell-target.pos if seat==0 else target.pos-cell
		if alternate.is_empty() or route.cells.size()<alternate.cells.size() or (route.cells.size()==alternate.cells.size() and (local.y<local_goal.y or (local.y==local_goal.y and local.x<local_goal.x))):
			alternate=route
			local_goal=local
	# Saturated or newly blocked pile retains its old availability.
	return _duel_install_home_contact(a,node,original if alternate.is_empty() else alternate)

func _duel_install_home_contact(a:Dictionary,node:int,route:Dictionary)->bool:
	# Same native ordinary gather transaction fields, only the legal goal
	# differs. Normal loading, finite stock depletion and return unchanged.
	if not _keep_path(a,route):return false
	a.mode="gather"
	a.job=node
	a.phase="seek"
	a.work=0.0
	return true
