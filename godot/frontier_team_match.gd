extends RefCounted
signal resource_deposited(owner:int,worker:int,kind:int,amount:int,crop_origin:int)
# R368 current human home material continuation: observation of actual
# accepted native assignment only, not a harvested/deposited resource.
signal r368_home_material_handoff_committed(owner:int,worker:int,kind:int,previous_node:int,next_node:int,native_tick:int)
signal market_delivered(owner:int,site:int,from_kind:int,to_kind:int,amount:int)
signal building_repaired(owner:int,worker:int,kind:String,target:int,amount:float,wood_cost:int)
signal watchtower_fired(owner:int,site:int,target:int,amount:float)
signal forward_depot_delivered(owner:int,worker:int,flag:int,kind:int,amount:int)
# Presentation-only event, never stored in actors/saves, no target identity.
signal mounted_visual_action_committed(actor_id:int,source_tick:int)
# R67 presentation-only signal, actual post-damage only; never serialized.
signal infantry_visual_action_committed(actor_id:int,source_tick:int,action:String)
# Presentation-only paid acceptance, not an order, saved field or extra fee.
signal paid_order_visual_committed(owner:int,kind:String,cell:Vector2i,source_tick:int)
## Native team simulation prototype, intentionally not connected to the live
## two-player Realm. Commands are seat-authorized; this is not a network server.
const Layout=preload("res://frontier_map_layout.gd")
const Footprint=preload("res://frontier_team_role_occupancy.gd")
const ValleyEstateGate=preload("res://frontier_valley_estate_gate.gd")
const DT=0.1
const MARKET_SPEC={"cost":[0,90,25],"seconds":22.0,"unit":"","hp":185.0}
const MARKET_TRADE_TICKS:=80
const MARKET_LOT:=40
const MARKET_WEIGHTS:=[1,1,2]
const CHARTER_COST:=[50,30,20]
const CHARTER_TICKS:=200
const CHARTER_CROP_BUNDLE:=10
const CHARTER_TRAIN_FACTOR:=0.8
const FORWARD_DEPOT_COST:=[0,60,20]
const FORWARD_DEPOT_TICKS:=200
const REPAIR_TICKS:=30
const REPAIR_HP:=8.0
const REPAIR_HP_PER_WOOD:=4.0
const WATCHTOWER_SPEC={"cost":[0,80,25],"seconds":18.0,"unit":"","hp":220.0}
const WATCHTOWER_MAX:=2
const WATCHTOWER_RANGE:=6
const WATCHTOWER_SIGHT:=6
const WATCHTOWER_INTERVAL:=12
const WATCHTOWER_HIT:=8.0
const HOLD=120.0
const CLAIM_PRICE=[15,25,0]
const INITIAL_BANK=[75,75,18]
const HOME_HP=820.0
const OUTPOST_HP=160.0
const BUILD={
	"barracks":{"cost":[0,70,0],"seconds":19.0,"unit":"spear"},
	"stable":{"cost":[0,84,0],"seconds":23.0,"unit":"horse"},
}
const VALLEY_COMPACT_HALL_COMBAT_READY:=true
const VALLEY_COMPACT_HALL_COMBAT:="valley_compact_hall_combat"
const COMBAT_HALL_BUILD={
	"barracks":{"cost":[0,70,0],"seconds":19.0,"unit":"spear","hp":220.0},
	"stable":{"cost":[0,84,0],"seconds":23.0,"unit":"horse","hp":190.0},
}
const UNIT={
	"spear":{"hp":95.0,"hit":12.0,"speed":7.0,"range":2,"cost":[30,20,0],"time":6.0,"facility":"barracks"},
	"bow":{"hp":66.0,"hit":13.0,"speed":6.0,"range":4,"cost":[20,38,0],"time":7.0,"facility":"barracks"},
	"horse":{"hp":116.0,"hit":18.0,"speed":10.0,"range":2,"cost":[43,12,15],"time":9.0,"facility":"stable"},
}
const COUNTER={"spear":"horse","horse":"bow","bow":"spear"}
const WORKER_SPEED=6.0
const LOAD=2.5
const BUNDLE=6
# Explicit fresh model-only economy variant; existing setup(count) is unchanged.
const GRAND_BANK=[115,110,24]
const GRAND_WORKERS=7
const GRAND_BUNDLE=8
const GRAND_WORKER_CAP=12
const GRAND_TROOP_CAP=14
const GRAND_HOUSING_WORKERS=3
const GRAND_HOUSING_TROOPS=6
const GRAND_MAX_HOUSES=6
const GRAND_HOUSE={"cost":[0,45,0],"seconds":12.0,"unit":"","hp":180.0}
const WORKER_COST=[35,15,0]
const WORKER_TICKS=120
# New distinct optional earned progression, never active in classic/Grand.
const AGE2_COST=[80,60,30]
const AGE2_TICKS=180
const FARM_SPEC={"cost":[0,50,0],"seconds":16.0,"unit":"","hp":160.0}
const ESTATE_FARM_SPEC={"cost":[0,100,0],"seconds":16.0,"unit":"","hp":160.0}
const FARM_LOAD=7.5
const GUILD_COST=[0,0,40]
const GUILD_TICKS=240
const GUILD_FOOD_REQUIRED=24
const GUILD_FARM_LOAD=6.0
const MAX_FARMS=2
const WOODLOT_SPEC={"cost":[45,0,8],"seconds":24.0,"unit":"","hp":160.0}
const WOODLOT_LOAD=12.0
const GUILD_WOODLOT_LOAD=9.0
const WOODLOT_BATCH=32
const WOODLOT_REPLANT_COST=[20,0,4]
const WOODLOT_REPLANT_SECONDS=12.0

const ARMOUR_SPEC={"hp":145.0,"hit":15.0,"speed":5.3,"range":1,"cost":[55,18,32],"time":11.5,"facility":"barracks"}
const ARMOUR_BOW_FACTOR:=.82
const SIEGE_WORKSHOP_SPEC={"cost":[0,100,30],"seconds":28.0,"unit":"siege_crew","hp":210.0}
const SIEGE_CREW_SPEC={"hp":140.0,"hit":4.0,"structure_hit":30.0,"speed":3.5,"range":2,"cost":[45,65,30],"time":18.0,"facility":"siege_workshop","cooldown":1.5}

var map=Layout.new()
var players:Array=[]
var people:Dictionary={}
var stock:Array=[]
var outposts:Array=[]
var sites:Array=[]
var flag_stock_cells:Dictionary={}
var blockers:Dictionary={}
var role_masks:Dictionary={}
var deployment_reachable:Dictionary={}
var deployment_dirty:=true
var next_id=1
var ticks=0
var time=0.0
var hold=[0.0,0.0]
var winner=-1
var reason=""
var team_report={}
var home_survey:Array[Dictionary]=[]
var home_sight_indices:Array[PackedInt32Array]=[]
var home_food_handoff_seat:=-1
var economy_profile:="classic"
var settlement_profile:="classic"
var victory_profile:="standard"
var development_profile:="standard"
var forward_depots:Dictionary={}

# Two independent explicit options; preserve existing standalone call
# shapes setup(count,"grand") and setup(count,"spacious").
func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
	if requested_settlement==VALLEY_COMPACT_HALL_COMBAT and (not VALLEY_COMPACT_HALL_COMBAT_READY or requested_layout_identity not in [Layout.VALLEY_ESTATES_LAYOUT,Layout.VALLEY_ESTATES_SQUARE_LAYOUT,Layout.VALLEY_ESTATES_HEX_LAYOUT]):return false
	# Explicit per-match identity; legacy calls remain identical even when
	# qualification gate true. No silent reinterpretation of old saves.
	if requested_layout_identity not in [Layout.LEGACY_LAYOUT,Layout.MIRROR_FOUR_LAYOUT,Layout.MIRROR_SIX_LAYOUT,Layout.VALLEY_ESTATES_LAYOUT,Layout.VALLEY_ESTATES_SQUARE_LAYOUT,Layout.VALLEY_ESTATES_HEX_LAYOUT]:return false
	if requested_layout_identity==Layout.VALLEY_ESTATES_HEX_LAYOUT and (not Layout.VALLEY_ESTATES_HEX_READY or profile!="grand_estates_realm" or count!=6 or map_profile!="stronghold" or resource_profile!="belt" or landscape_profile!="plain" or requested_settlement not in ["classic",VALLEY_COMPACT_HALL_COMBAT] or map_pattern!=0 or requested_development!="standard"):return false
	if requested_layout_identity==Layout.VALLEY_ESTATES_SQUARE_LAYOUT and (not Layout.VALLEY_ESTATES_SQUARE_READY or profile!="grand_estates_realm" or count!=4 or map_profile!="stronghold" or resource_profile!="belt" or landscape_profile!="plain" or requested_settlement not in ["classic",VALLEY_COMPACT_HALL_COMBAT] or map_pattern!=0 or requested_development!="standard"):return false
	if requested_layout_identity==Layout.VALLEY_ESTATES_LAYOUT and (not Layout.VALLEY_ESTATES_READY or profile!="grand_estates_realm" or count!=2 or map_profile!="stronghold" or resource_profile!="belt" or landscape_profile!="plain" or requested_settlement not in ["classic",VALLEY_COMPACT_HALL_COMBAT] or map_pattern!=0 or requested_development!="standard"):return false
	if requested_layout_identity not in [Layout.LEGACY_LAYOUT,Layout.VALLEY_ESTATES_LAYOUT,Layout.VALLEY_ESTATES_SQUARE_LAYOUT,Layout.VALLEY_ESTATES_HEX_LAYOUT] and (not Layout.MIRROR_LAYOUT_READY or profile!="grand_estates_realm" or count!=(4 if requested_layout_identity==Layout.MIRROR_FOUR_LAYOUT else 6) or map_profile!="stronghold" or resource_profile!="belt" or landscape_profile not in ["plain","woodlands"] or requested_settlement!="classic" or map_pattern!=0 or requested_development!="standard"):return false
	if requested_development not in ["standard","forward_depot"] or (requested_development=="forward_depot" and (landscape_profile=="highlands" or requested_settlement!="classic" or map_pattern!=0 or profile not in ["grand_estates_realm","grand_estates_realm_charter"] or map_profile!="stronghold" or resource_profile!="belt")):return false
	if landscape_profile=="highlands" and (requested_settlement!="classic" or map_pattern!=0):return false
	if requested_settlement not in ["classic","production_halls","production_halls_combat",VALLEY_COMPACT_HALL_COMBAT] or (requested_settlement in ["production_halls","production_halls_combat"] and (profile not in ["grand_estates_realm","grand_estates_realm_charter"] or map_profile!="stronghold" or resource_profile!="belt" or (requested_settlement=="production_halls" and map_pattern!=0))):return false
	if map_pattern<0 or map_pattern>4 or (map_pattern>0 and (profile not in ["grand_estates_realm","grand_estates_realm_charter"] or map_profile!="stronghold" or resource_profile!="belt")):return false
	if profile=="spacious":
		if map_profile!="compact":return false
		profile="classic";map_profile="spacious"
	if landscape_profile not in ["plain","ponds","woodlands","river","highlands"] or (landscape_profile=="ponds" and (profile not in ["grand_estates","grand_estates_military","grand_estates_realm","grand_estates_realm_charter"] or map_profile!="stronghold" or resource_profile!="belt")):return false
	if landscape_profile in ["woodlands","river","highlands"] and (profile not in ["grand_estates_realm","grand_estates_realm_charter"] or map_profile!="stronghold" or resource_profile!="belt"):return false
	if resource_profile not in ["classic","belt"] or (resource_profile=="belt" and (profile not in ["grand","grand_guilds","grand_estates","grand_estates_military","grand_estates_market","grand_estates_realm","grand_estates_realm_charter"] or map_profile not in ["spacious","stronghold"])):return false
	if profile not in ["classic","grand","grand_guilds","grand_guilds_forestry","grand_estates","grand_estates_military","grand_estates_market","grand_estates_realm","grand_estates_realm_charter"] or map_profile not in ["compact","spacious","stronghold"] or count not in ([2,4,6] if map_profile in ["spacious","stronghold"] else [4,6]):return false
	if profile=="grand_guilds_forestry" and map_profile!="spacious":return false
	if profile in ["grand_estates","grand_estates_military","grand_estates_market","grand_estates_realm","grand_estates_realm_charter"] and map_profile!="stronghold":return false
	if profile in ["grand_estates_military","grand_estates_market","grand_estates_realm","grand_estates_realm_charter"] and resource_profile!="belt":return false
	if map_profile=="compact":
		if not map.setup(count):return false
	else:
		var candidate=Layout.new()
		if not candidate.setup(count,map_profile,resource_profile,landscape_profile,map_pattern,requested_layout_identity):return false
		if requested_layout_identity==Layout.VALLEY_ESTATES_LAYOUT and not ValleyEstateGate.accepts(candidate):return false
		if requested_layout_identity==Layout.VALLEY_ESTATES_SQUARE_LAYOUT and not ValleyEstateGate.accepts_square(candidate):return false
		if requested_layout_identity==Layout.VALLEY_ESTATES_HEX_LAYOUT and not ValleyEstateGate.accepts_hex(candidate):return false
		map=candidate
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
	r_guard_advance.clear()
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

# Exact global mirror G=(q,-q-r) for team counterpairs on 6P axial map.
# Pairs flag1↔5 and 2↔4 keep the first side's original resource
# positions; fixed boundary flags3/6 use their own common mirror axis.
# Center has existing ± pairs, each must be invariant as a same-kind set.
func _mirrored_neutral_stock_cell(flag:int,kind:int)->Vector2i:
	if flag==0:return [Vector2i(-4,2),Vector2i(0,-4),Vector2i(-6,3)][kind]
	if flag in [3,6]:
		var sign_x:=1 if map.neutral[flag].x>0 else -1
		var axis:Array[Vector2i]=[Vector2i(-4,2),Vector2i(4,-2),Vector2i(6,-3)]
		return map.neutral[flag]+axis[kind]*sign_x
	# Only flags4/5 use the counterpart coordinates; 1/2 remain original.
	var canonical:int={1:1,2:2,4:2,5:1}[flag]
	var offsets:Array[Vector2i]=[Vector2i(-4,0),Vector2i(0,4),Vector2i(4,0)]
	var point:Vector2i=map.neutral[canonical]+map.rotate(offsets[kind],canonical-1)
	return Vector2i(point.x,-point.x-point.y) if flag in [4,5] else point

# Exact global square mirror G=(-y,-x) for 4P team counterpairs.
# Flag1↔3 preserve the original first side; fixed boundary flags2/4
# use the common reflection axis. Center retains actual +/- kind pairs.
# Cardinal movement distance4 preserved for two kinds, iron6 is an
# explicit positional tradeoff instead of a passive economic change.
func _mirrored_four_neutral_stock_cell(flag:int,kind:int)->Vector2i:
	if flag==0:return [Vector2i(-2,2),Vector2i(-2,-2),Vector2i(-3,3)][kind]
	if flag in [2,4]:
		var sign_x:=1 if map.neutral[flag].x>0 else -1
		var axis:Array[Vector2i]=[Vector2i(-2,2),Vector2i(2,-2),Vector2i(3,-3)]
		return map.neutral[flag]+axis[kind]*sign_x
	var offsets:Array[Vector2i]=[Vector2i(-4,0),Vector2i(0,4),Vector2i(4,0)]
	var point:Vector2i=map.neutral[1]+offsets[kind]
	return Vector2i(-point.y,-point.x) if flag==3 else point

func _create_stock(at:Vector2i,kind:int,n:int,owner:int,source:int)->int:
	var id=stock.size()
	stock.append({"id":id,"pos":at,"kind":kind,"left":n,"owner":owner,"source":source})
	return id

func _spawn(seat:int,kind:String,at:Vector2i)->int:
	var id=next_id
	next_id+=1
	var worker=kind=="worker"
	people[id]={"id":id,"seat":seat,"kind":kind,"hp":30.0 if worker else unit_spec(kind).hp,"pos":at,
		"goal":at,"path":[],"cursor":0,"pace":0.0,"mode":"idle","cool":0.0,
		"job":-1,"phase":"seek","work":0.0,"cargo":0,"material":-1,"attack":{}}
	return id

func _live(seat:int)->bool:
	return seat>=0 and seat<players.size() and players[seat].hp>0.0

func _can_order(seat:int)->bool:
	return winner<0 and _live(seat)

func allied(a:int,b:int)->bool:
	return a>=0 and a<players.size() and b>=0 and b<players.size() and players[a].team==players[b].team

# Exact native successor may exclude sheltered people from physical
# queries. Historical models return the original ordered values unchanged.
func r435_actor_exposed(_id:int)->bool:return true
func r435_exposed_people()->Array:return people.values()

func _actor(seat:int,id:int,worker_only:bool=false)->Dictionary:
	if not _can_order(seat) or not people.has(id) or not r435_actor_exposed(id):return {}
	var a:Dictionary=people[id]
	if a.seat!=seat or a.hp<=0.0 or (worker_only and a.kind!="worker"):return {}
	return a

func bank(seat:int)->Array:
	return players[seat].bank.duplicate() if seat>=0 and seat<players.size() else []

func _pay(seat:int,cost:Array)->bool:
	var b:Array=players[seat].bank
	for i in 3:
		if b[i]<cost[i]:return false
	for i in 3:b[i]-=cost[i]
	return true

func _free(p:Vector2i)->bool:
	return map.can_walk(p) and not blockers.has(p)

# Explicit transit only. Global occupancy/placement/deployment and all
# movement endpoints remain _free. Older models expose no passages.
func _route_passages(_seat:int)->Dictionary:return {}
func _route_step_allowed(seat:int,p:Vector2i,goal:Vector2i)->bool:
	return _free(p) or (p!=goal and _route_passages(seat).has(p))


# Scratch BFS arrays contain no cached route, visibility or occupancy.
# Each call uses a fresh epoch and live physical solid/blockers, same
# neighbor generation order and first accepted goal as the old search.
var _bfs_seen:=PackedInt32Array()
var _bfs_target:=PackedInt32Array()
var _bfs_parent:=PackedInt32Array()
var _bfs_blocked:=PackedInt32Array()
var _bfs_queue:=PackedInt32Array()
var _bfs_epoch:=0

func _search(start:Vector2i,candidates:Array,home_gather_seat:int=-1,route_seat:int=-1)->Dictionary:
	var passages:=_route_passages(route_seat)
	var r:int=map.radius
	var w:int=map.width
	# Old function permits odd blocked/border start values. Preserve exact
	# behavior defensively, while normal interior actors use flat scratch.
	if start.x<=-r or start.x>=r or start.y<=-r or start.y>=r or w<=0:
		return _search_reference(start,candidates,route_seat)
	var board_size:=w*w
	if _bfs_seen.size()!=board_size:
		_bfs_seen.resize(board_size);_bfs_seen.fill(0)
		_bfs_target.resize(board_size);_bfs_target.fill(0)
		_bfs_parent.resize(board_size)
		_bfs_blocked.resize(board_size);_bfs_blocked.fill(0)
		_bfs_queue.resize(board_size)
		_bfs_epoch=0
	if _bfs_epoch>=2147483646:
		_bfs_seen.fill(0);_bfs_target.fill(0);_bfs_blocked.fill(0);_bfs_epoch=0
	_bfs_epoch+=1
	var epoch:=_bfs_epoch
	var any_goal:=false
	for p:Vector2i in candidates:
		if not _free(p):continue
		_bfs_target[(p.y+r)*w+p.x+r]=epoch
		any_goal=true
	if not any_goal:return {}
	var start_index:=(start.y+r)*w+start.x+r
	if _bfs_target[start_index]==epoch:return {"goal":start,"cells":[]}
	_bfs_seen[start_index]=epoch
	# Stamp the actual current blocker set under this call's fresh epoch.
	# No path, occupancy or visibility result survives another search.
	# Unexpected non-cell keys keep the prior dictionary predicate.
	var flat_blockers:=true
	for key in blockers:
		if not key is Vector2i:flat_blockers=false;break
		var blocked_cell:Vector2i=key
		if passages.has(blocked_cell):continue
		if abs(blocked_cell.x)<=r and abs(blocked_cell.y)<=r:
			_bfs_blocked[(blocked_cell.y+r)*w+blocked_cell.x+r]=epoch
	_bfs_queue[0]=start_index
	var cursor:=0
	var tail:=1
	var dirs:Array=Layout.HEX_DIRS if map.hex else Layout.SQUARE_DIRS
	# Explicit private mirrored-home gather tie order only. All nodes, goal
	# filtering, physical blockers and BFS length remain authoritative.
	# Do not change global move/attack/build/repair/neutral cargo ordering.
	if home_gather_seat>=0 and home_gather_seat<players.size() and map.team_symmetry_layout():
		var local_dirs:Array[Vector2i]=[]
		for d:Vector2i in dirs:local_dirs.append(map.seat_local(d,home_gather_seat))
		dirs=local_dirs
	var solid:PackedByteArray=map.solid
	var offsets:=PackedInt32Array()
	for d:Vector2i in dirs:offsets.append(d.y*w+d.x)
	while cursor<tail:
		var at_index:int=_bfs_queue[cursor];cursor+=1
		for offset:int in offsets:
			# Non-start queue cells only come from current in-grid free
			# terrain; permanently solid outer ring prevents row wrap.
			var land_index:int=at_index+offset
			if _bfs_seen[land_index]==epoch or solid[land_index]!=0:continue
			if flat_blockers:
				if _bfs_blocked[land_index]==epoch:continue
			elif blockers.has(map.decode(land_index)) and not passages.has(map.decode(land_index)):continue
			_bfs_seen[land_index]=epoch
			_bfs_parent[land_index]=at_index
			if _bfs_target[land_index]==epoch:
				var path:Array[Vector2i]=[]
				var cur:=land_index
				while cur!=start_index:
					path.append(map.decode(cur));cur=_bfs_parent[cur]
				path.reverse()
				return {"goal":map.decode(land_index),"cells":path}
			_bfs_queue[tail]=land_index
			tail+=1
	return {}

func _search_reference(start:Vector2i,candidates:Array,route_seat:int=-1)->Dictionary:
	var passages:=_route_passages(route_seat)
	# One breadth-first search finds the closest valid target approach. Real
	# movement traverses this returned sequence, never the straight line.
	var goals={}
	for p in candidates:
		if _free(p):goals[p]=true
	if goals.is_empty():return {}
	if goals.has(start):return {"goal":start,"cells":[]}
	var previous={}
	previous[start]=start
	var q:Array[Vector2i]=[start]
	var i=0
	var dirs=Layout.HEX_DIRS if map.hex else Layout.SQUARE_DIRS
	while i<q.size():
		var at=q[i]
		i+=1
		for d in dirs:
			var land=at+d
			if previous.has(land) or not (_free(land) or passages.has(land)):continue
			previous[land]=at
			if goals.has(land):
				var path:Array[Vector2i]=[]
				var cur:Vector2i=land
				while cur!=start:
					path.append(cur)
					cur=previous[cur]
				path.reverse()
				return {"goal":land,"cells":path}
			q.append(land)
	return {}

# A shared move-only pace never carries into rally, attack or a later order.
func _detach_march(a:Dictionary):
	# A new order detaches this actor only. Its success or failure may rely
	# on fogged ground, so it must not signal through another actor's speed.
	a.erase("march")
	a.erase("march_speed")

func pace_mixed_march(seat:int,selected:Array,accepted:Array):
	# Use visibly chosen unit classes, not hidden route length or successful
	# path count, to choose the speed. Path contents never set another unit's pace.
	var kinds:Dictionary={}
	var slowest:=INF
	for id in selected:
		var a:Dictionary=_actor(seat,id)
		if a.is_empty() or a.kind=="worker":continue
		kinds[a.kind]=true
		slowest=minf(slowest,float(unit_spec(a.kind).speed))
	if not kinds.has("horse") or kinds.size()<2:return
	var march:Dictionary={"valid":true}
	for id in accepted:
		var a:Dictionary=_actor(seat,id)
		if a.is_empty() or a.kind=="worker" or a.mode!="move":continue
		a.march=march
		a.march_speed=slowest

func _check_marches(ids:Array):
	for id in ids:
		var a:Dictionary=people[id]
		var march:Dictionary=a.get("march",{})
		if march.is_empty() or not march.valid:continue
		if a.hp<=0.0 or not _live(a.seat) or (a.mode!="move" and a.pos!=a.goal):
			march.valid=false

func _keep_path(a:Dictionary,found:Dictionary,new_command:bool=true)->bool:
	if found.is_empty():return false
	if new_command:
		r_guard_advance.erase(a.id)
		_detach_march(a)
		a.erase("repair_order")
		if forward_depot_enabled():
			if a.mode=="depot_build":_forward_cancel_builder(a,false)
			a.erase("forward_drop")
	a.goal=found.goal
	a.path=found.cells
	a.cursor=0
	a.pace=0.0
	return true

func _clear_path(a:Dictionary):
	_detach_march(a)
	a.goal=a.pos
	a.path=[]
	a.cursor=0
	a.pace=0.0

func _walk(a:Dictionary,speed:float)->bool:
	if a.pos==a.goal:return true
	if a.cursor>=a.path.size() or not _route_step_allowed(a.seat,a.path[a.cursor],a.goal):
		var gather_seat:=_home_gather_route_seat(a,a.job) if a.mode=="gather" else -1
		if not _keep_path(a,_search(a.pos,[a.goal],gather_seat,a.seat),false):return false
	a.pace+=speed*DT
	while a.pace>=1.0-0.00001 and a.cursor<a.path.size():
		var p:Vector2i=a.path[a.cursor]
		if not _route_step_allowed(a.seat,p,a.goal):break
		a.pace-=1.0
		a.pos=p
		a.cursor+=1
	return a.pos==a.goal

# Realm-only physical maintenance. One unloaded owned worker per target,
# visible-only route, and discrete three-second paid work intervals.
func repair_enabled()->bool:
	return economy_profile in ["grand_estates_realm","grand_estates_realm_charter"]

func _repair_target(seat:int,kind:String,index:int)->Dictionary:
	if not repair_enabled() or not _can_order(seat):return {}
	if kind=="keep":
		if index!=seat:return {}
		var keep:Dictionary=players[seat]
		if not _visible(seat,keep.keep) or keep.hp<=0.0 or keep.hp>=HOME_HP:return {}
		var radius:int=map.keep_radius+1
		return {"data":keep,"max_hp":HOME_HP,"contacts":map.area(keep.keep,radius).filter(func(c):return map.distance(c-keep.keep)==radius)}
	if kind!="facility" or index<0 or index>=sites.size():return {}
	var s:Dictionary=sites[index]
	if s.owner!=seat or (s.kind not in ["housing","farm","market","siege_workshop","watchtower","woodlot"] and not _combat_hall(s.kind)) or not s.done or not _visible(seat,s.pos):return {}
	var ceiling:float=_building_spec(s.kind).hp
	if s.hp<=0.0 or s.hp>=ceiling:return {}
	return {"data":s,"max_hp":ceiling,"contacts":site_contact(s.kind,s.pos,s.get("legacy_pad",false))}

func _repair_visible_cells(seat:int)->Dictionary:
	var visible:Dictionary={}
	# map.area(center,radius) translates the same ordered grid offsets for
	# each center. Compute each geometry template once per synchronous
	# query, then stamp only the exact current authorized sources below.
	# No cross-query map, actor, tower, visibility or order cache.
	var home_offsets:Array[Vector2i]=[]
	var actor_offsets:Array[Vector2i]=[]
	var tower_offsets:Array[Vector2i]=[]
	for ally:Dictionary in players:
		if ally.hp<=0.0 or not allied(seat,ally.seat):continue
		for c:Vector2i in home_survey[ally.seat]:visible[c]=true
		if home_offsets.is_empty():home_offsets=map.area(Vector2i.ZERO,10)
		for offset:Vector2i in home_offsets:visible[ally.entry+offset]=true
	for a:Dictionary in r435_exposed_people():
		if a.hp<=0.0 or not _live(a.seat) or not allied(seat,a.seat):continue
		if actor_offsets.is_empty():actor_offsets=map.area(Vector2i.ZERO,8)
		for offset:Vector2i in actor_offsets:visible[a.pos+offset]=true
	for center:Vector2i in tower_sight_sources(seat):
		if tower_offsets.is_empty():tower_offsets=map.area(Vector2i.ZERO,WATCHTOWER_SIGHT)
		for offset:Vector2i in tower_offsets:visible[center+offset]=true
	return visible

func _repair_path(seat:int,start:Vector2i,contacts:Array)->Dictionary:
	var passages:=_route_passages(seat)
	# Search only genuinely visible cells. A hidden occupation or obstacle
	# cannot change acceptance, the selected contact, or exposed route.
	var visible:=_repair_visible_cells(seat)
	var goals:Dictionary={}
	for c:Vector2i in contacts:
		if visible.has(c) and _free(c):goals[c]=true
	if goals.is_empty():return {}
	if goals.has(start):return {"goal":start,"cells":[]}
	var previous:Dictionary={start:start}
	var q:Array[Vector2i]=[start]
	var cursor:=0
	var dirs:Array=Layout.HEX_DIRS if map.hex else Layout.SQUARE_DIRS
	while cursor<q.size():
		var at:Vector2i=q[cursor];cursor+=1
		for d:Vector2i in dirs:
			var land:Vector2i=at+d
			if previous.has(land) or not visible.has(land) or not (_free(land) or passages.has(land)):continue
			previous[land]=at
			if goals.has(land):
				var path:Array[Vector2i]=[]
				var cur:=land
				while cur!=start:
					path.append(cur);cur=previous[cur]
				path.reverse()
				return {"goal":land,"cells":path}
			q.append(land)
	return {}

func _repair_reserved(seat:int,worker:int,kind:String,index:int)->bool:
	for id:int in players[seat].worker_ids:
		if id==worker:continue
		var other:Dictionary=people[id]
		if other.hp<=0.0 or other.mode!="repair":continue
		var job:Dictionary=other.get("repair_order",{})
		if job.get("kind","")==kind and job.get("target",-1)==index:return true
	return false

func repair_own_state(seat:int,worker:int)->Dictionary:
	var a:=_actor(seat,worker,true)
	if a.is_empty() or a.mode!="repair":return {}
	var job:Dictionary=a.get("repair_order",{})
	if job.is_empty() or _repair_target(seat,job.kind,job.target).is_empty():return {}
	return job.duplicate()

func begin_repair(seat:int,worker:int,kind:String,index:int)->bool:
	var a:=_actor(seat,worker,true)
	if a.is_empty() or a.mode=="build" or a.cargo>0:return false
	var target:=_repair_target(seat,kind,index)
	if target.is_empty() or _repair_reserved(seat,worker,kind,index):return false
	if a.mode=="repair":
		var current:Dictionary=a.get("repair_order",{})
		if current.get("kind","")==kind and current.get("target",-1)==index:return false
	var amount:=minf(REPAIR_HP,target.max_hp-target.data.hp)
	if players[seat].bank[1]<ceili(amount/REPAIR_HP_PER_WOOD):return false
	var path:=_repair_path(seat,a.pos,target.contacts)
	if not _keep_path(a,path):return false
	a.mode="repair";a.job=-1;a.attack={}
	a.repair_order={"kind":kind,"target":index,"left":REPAIR_TICKS}
	return true

func _stop_repair(a:Dictionary):
	_clear_path(a);a.mode="idle";a.job=-1;a.erase("repair_order")

func _cancel_target_repairs(seat:int,kind:String,index:int):
	if not repair_enabled():return
	for id:int in players[seat].worker_ids:
		var a:Dictionary=people[id]
		var job:Dictionary=a.get("repair_order",{})
		if a.mode=="repair" and job.get("kind","")==kind and job.get("target",-1)==index:_stop_repair(a)

func _repair_tick(a:Dictionary):
	var job:Dictionary=a.get("repair_order",{})
	if job.is_empty() or a.cargo>0:_stop_repair(a);return
	var target:=_repair_target(a.seat,job.kind,job.target)
	if target.is_empty():_stop_repair(a);return
	var amount:=minf(REPAIR_HP,target.max_hp-target.data.hp)
	var fee:=ceili(amount/REPAIR_HP_PER_WOOD)
	if fee<=0 or players[a.seat].bank[1]<fee:_stop_repair(a);return
	if a.pos!=a.goal:
		# Prevent the generic movement helper from ever choosing an
		# unseen replacement route when a newly occupied tile blocks us.
		if a.cursor>=a.path.size() or not _visible(a.seat,a.path[a.cursor]) or not _route_step_allowed(a.seat,a.path[a.cursor],a.goal):
			var reroute:=_repair_path(a.seat,a.pos,target.contacts)
			if not _keep_path(a,reroute,false):_stop_repair(a);return
		if not _walk(a,WORKER_SPEED):return
	if not a.pos in target.contacts or not _visible(a.seat,a.pos) or not _free(a.pos):
		var reroute:=_repair_path(a.seat,a.pos,target.contacts)
		if not _keep_path(a,reroute,false):_stop_repair(a)
		job.left=REPAIR_TICKS
		return
	job.left-=1
	if job.left>0:return
	# Re-evaluate actual damage each completed interval. Never prepay,
	# refund, add stock, or heal more than the actual surviving deficit.
	if not _pay(a.seat,[0,fee,0]):_stop_repair(a);return
	target.data.hp=minf(target.max_hp,target.data.hp+amount)
	building_repaired.emit(a.seat,a.id,job.kind,job.target,amount,fee)
	if target.data.hp>=target.max_hp:_stop_repair(a)
	else:job.left=REPAIR_TICKS

func order_move(seat:int,id:int,to:Vector2i)->bool:
	var a=_actor(seat,id)
	if a.is_empty() or a.cargo>0 or a.mode=="build":return false
	# Do not let an exact ground order probe an enemy's exhausted stock
	# through unexplored ground. Ordinary scouting paths are still allowed.
	if map.reclaimed.has(to) and not _visible(seat,to):return false
	if not _keep_path(a,_search(a.pos,[to],-1,a.seat)):return false
	a.mode="move"
	a.attack={}
	a.job=-1
	return true

# R348: explicit human stop, only exact current native 2/4/6 product
# models. Existing model command APIs own this validated new idle order.
# No AI, stance, automatic counter, cost or persistent field is added.
func r348_military_stop_scope(seat:int,native_r102:bool=false,private_r402_view:Node=null)->bool:
	if seat!=0 or not _can_order(seat) or home_food_handoff_seat!=seat or map==null or get_script()==null:return false
	if economy_profile!="grand_estates_realm" or victory_profile!="conquest" or not has_method("openlands_enabled") or not bool(call("openlands_enabled")) or not has_method("roster_enabled") or not bool(call("roster_enabled")) or not has_method("satellite_enabled") or not bool(call("satellite_enabled")):return false
	match get_script().resource_path:
		"res://frontier_v17_civic_crossroads_timber_match.gd":
			return players.size()==2 and get("open_identity")=="v17_civic_crossroads_timber_model_2p_v1" and not map.hex and map.width==197 and map.radius==98 and map.mirror_layout_id=="v15_civic_crossroads_2p_geometry_v1"
		"res://frontier_r50_timber_reserved_contacts_candidate.gd":
			return players.size()==4 and get("open_identity")=="v17_civic_crossroads_timber_model_4p_v1" and not map.hex and map.width==257 and map.radius==128 and map.mirror_layout_id=="v15_civic_crossroads_4p_geometry_v1" and has_method("traffic_scope") and bool(call("traffic_scope")) and has_method("throughput_scope") and bool(call("throughput_scope"))
		"res://frontier_v45_civic_parallel_fronts_match_candidate.gd":
			# Separate actual current-view witness; no existing default caller
			# can opt a Web model in merely by passing native_r102=true.
			var private_r402:bool=OS.has_feature("web") and is_instance_valid(private_r402_view) and private_r402_view.is_inside_tree() and private_r402_view.get_tree().current_scene==private_r402_view and private_r402_view.get_script()!=null and private_r402_view.get_script().resource_path=="res://frontier_r46_parallel_fronts_view.gd" and private_r402_view.get("sim")==self and private_r402_view.has_method("r402_web_route_gate_valid") and bool(private_r402_view.call("r402_web_route_gate_valid",false))
			if (native_r102 and not OS.has_feature("web")) or private_r402:
				# Explicit local view opt-in only. Keep every existing default
				# R218/structure-assault/material-handoff caller unchanged.
				return players.size()==6 and map.hex and map.width==337 and map.radius==168 and map.mirror_layout_id=="v102_parallel_fronts_equal_neutral_geometry_v1" and get("open_identity")=="v102_parallel_fronts_equal_neutral_model_v1" and has_method("parallel_identity_matches") and bool(call("parallel_identity_matches"))
			return players.size()==6 and map.hex and map.width==337 and map.radius==168 and has_method("r218_identity") and bool(call("r218_identity"))
	return false

func r348_military_stop_offer(seat:int,ids:Array,native_r102:bool=false,private_r402_view:Node=null)->Dictionary:
	if not r348_military_stop_scope(seat,native_r102,private_r402_view) or ids.is_empty() or ids.size()>64:return {}
	var roster:Dictionary={};var active:Array[int]=[];var chosen:Array[int]=[]
	# All selected actors must be live, owned human military, not workers
	# or other players. Validate the complete selection before any mutation.
	for id:Variant in ids:
		if not id is int or roster.has(id) or id not in players[seat].troop_ids:return {}
		var a:Dictionary=_actor(seat,int(id))
		if a.is_empty() or a.kind not in ["spear","bow","horse","armour","siege_crew"] or a.cargo!=0 or a.mode not in ["move","attack","idle"] or not _visible(seat,a.pos):return {}
		chosen.append(id);roster[id]=true
		if a.mode in ["move","attack"] or r_guard_advance.has(id):active.append(id)
	return {"ids":chosen,"active":active}

func r348_stop_military(seat:int,ids:Array,native_r102:bool=false,private_r402_view:Node=null)->Array[int]:
	var offer:=r348_military_stop_offer(seat,ids,native_r102,private_r402_view)
	if offer.is_empty() or offer.active.is_empty():return []
	var stopped:Array[int]=[]
	# There is no yield between full authorization and ordinary path
	# installation. A nonempty {goal,cells} always accepts in the exact
	# parent installer; R49 also drops cached traffic state on a new order.
	# Stopping does not move the actor, spend/refund stock, change health,
	# reset attack cooldown, toggle fog, cancel a paid production queue,
	# or detach other members of its former move-only cohort.
	for id:int in offer.active:
		var a:Dictionary=_actor(seat,id)
		_keep_path(a,{"goal":a.pos,"cells":[]})
		a.mode="idle";a.attack={};a.job=-1
		stopped.append(id)
	return stopped

# Native guarded advance is a continuation of already accepted
# ordinary movement. Engage only currently visible hostile units already in
# weapon range, never pursue into fog. Other new orders supersede it.
var r_guard_advance:Dictionary={}
func r_guard_advance_arm(seat:int,ids:Array,native_r102:bool=false)->int:
	var offer:=r348_military_stop_offer(seat,ids,native_r102)
	if offer.is_empty() or OS.has_feature("web") or players.size() not in [4,6]:return 0
	var count:=0
	for id:int in offer.ids:
		var a:Dictionary=_actor(seat,id)
		if a.mode!="move" or a.pos==a.goal:continue
		r_guard_advance[id]={"goal":a.goal,"contact":-1}
		count+=1
	return count

# Strict detached checkpoint admission for native exact owners only. Do
# not require current visibility here: a target can die or leave sight
# after this actor's turn, and the next actual tick decides whether to resume.
func r_guard_advance_saved_valid(plans:Variant)->bool:
	if not plans is Dictionary or plans.is_empty() or players.size() not in [4,6] or plans.size()>players[0].troop_ids.size():return false
	for id:Variant in plans:
		if not id is int or id not in players[0].troop_ids or not people.has(id):return false
		var a:Dictionary=people[id]
		if a.seat!=0 or a.kind not in ["spear","bow","horse","armour","siege_crew"] or a.cargo!=0:return false
		var row:Variant=plans[id]
		if not row is Dictionary or row.size()!=2 or not row.has("goal") or not row.has("contact") or not row.goal is Vector2i or not row.contact is int:return false
		if map.distance(row.goal)>=map.radius or map.crossroads_ridges.has(row.goal):return false
		if row.contact==-1:
			if a.mode not in ["move","idle"] or a.goal!=row.goal or (a.mode=="idle" and a.pos!=row.goal):return false
		else:
			if row.contact<1 or not people.has(row.contact) or allied(0,people[row.contact].seat) or a.mode not in ["attack","idle"]:return false
			if a.mode=="attack" and a.attack!={"kind":"unit","id":row.contact}:return false
	return true

func _guard_advance_tick(a:Dictionary):
	var id:int=a.id
	if not r_guard_advance.has(id):return
	var plan:Dictionary=r_guard_advance[id]
	var spec:Dictionary=unit_spec(a.kind)
	var target:Dictionary=_target("unit",int(plan.contact))
	if int(plan.contact)>=0:
		if a.mode=="attack" and not target.is_empty() and _visible(a.seat,target.pos) and _live(target.owner) and target.data.hp>0. and not allied(a.seat,target.owner) and _attack_in_range("unit",target,spec,a.pos):return
		# Resume the original accepted individual formation slot. If it is
		# now unknown or blocked, stop rather than invent a hidden detour.
		var route:Dictionary=_repair_path(a.seat,a.pos,[plan.goal]) if _visible(a.seat,plan.goal) else {}
		if route.is_empty():
			r_guard_advance.erase(id);_clear_path(a);a.mode="idle";a.attack={};return
		_keep_path(a,route);a.mode="move";a.attack={};a.job=-1
		plan.contact=-1;r_guard_advance[id]=plan
	if a.mode!="move" or a.pos==plan.goal:
		r_guard_advance.erase(id);return
	# Search nearby actors only. Distance first, then current sight before
	# examining ownership/HP. Stable nearest-target tie by actual ID.
	var best:=-1;var nearest:=2147483647
	for foe:Dictionary in r435_exposed_people():
		var d:int=map.distance(a.pos-foe.pos)
		if d>int(spec.range) or not _visible(a.seat,foe.pos):continue
		if foe.hp<=0. or not _live(foe.seat) or allied(a.seat,foe.seat) or not _attack_in_range("unit",{"pos":foe.pos},spec,a.pos):continue
		if d<nearest or (d==nearest and foe.id<best):best=foe.id;nearest=d
	if best>=0 and attack(a.seat,id,"unit",best):
		plan.contact=best;r_guard_advance[id]=plan

func _deposit_target(a:Dictionary)->Vector2i:
	var seat:int=a.seat
	if a.job>=0 and a.job<stock.size():
		var source:int=stock[a.job].source
		if source>=0 and outposts[source].owner==seat:return outposts[source].pos
	return players[seat].entry

# Only the actual immutable home stock list populated by setup qualifies.
# Dynamic farms/woodlots, neutral/captured stocks and all other orders see
# exactly the old search order. No visibility/HP/stock quantity decision.
func _home_gather_route_seat(a:Dictionary,node:int)->int:
	if not map.team_symmetry_layout() or a.kind!="worker" or node<0 or node>=stock.size():return -1
	var seat:int=a.seat
	if seat<0 or seat>=players.size() or node not in players[seat].stocks:return -1
	var s:Dictionary=stock[node]
	return seat if s.owner==seat and s.source<0 else -1

func _go_home(a:Dictionary):
	a.phase="deliver"
	if forward_depot_enabled() and _start_forward_delivery(a):return
	_keep_path(a,_search(a.pos,[_deposit_target(a)],_home_gather_route_seat(a,a.job),a.seat))

func gather(seat:int,id:int,node:int)->bool:
	var a=_actor(seat,id,true)
	if a.is_empty() or a.mode=="build" or a.cargo>0 or node<0 or node>=stock.size():return false
	var target:Dictionary=stock[node]
	if target.owner!=seat or target.left<=0:return false
	if realm_forestry_enabled() and target.has("woodlot_site"):return _realm_woodlot_gather(a,target)
	var estate_contact:=[]
	if target.has("farm_site") or target.has("woodlot_site"):
		var site:Dictionary=sites[target.get("farm_site",target.get("woodlot_site",-1))]
		if not guild_enabled() or site.hp<=0.0 or not site.done or not _visible(seat,site.pos):return false
		var assigned:=0;var occupied:Dictionary={}
		for other_id:int in players[seat].worker_ids:
			if other_id==a.id:continue
			var other:Dictionary=people[other_id]
			if other.hp>0.0 and other.mode=="gather" and other.job==node:
				assigned+=1
				if estate_enabled() and other.has("farm_contact"):occupied[other.farm_contact]=true
		if assigned>=farm_capacity():return false
		if estate_enabled():
			for p:Vector2i in site_contact("farm",site.pos):
				if not occupied.has(p) and _visible(seat,p):estate_contact.append(p)
			if estate_contact.is_empty():return false
	var around=estate_contact if estate_enabled() and target.has("farm_site") else (map.area(target.pos,3) if target.source<0 else [target.pos])
	if not _keep_path(a,_search(a.pos,around,_home_gather_route_seat(a,node),a.seat)):return false
	if estate_enabled() and target.has("farm_site"):a.farm_contact=a.goal
	a.mode="gather"
	a.job=node
	a.phase="seek"
	a.work=0.0
	return true

func _realm_woodlot_gather(a:Dictionary,target:Dictionary)->bool:
	var site:Dictionary=sites[target.woodlot_site]
	if site.owner!=a.seat or site.hp<=0.0 or not site.done or not _visible(a.seat,site.pos):return false
	for id:int in players[a.seat].worker_ids:
		if id==a.id:continue
		var other:Dictionary=people[id]
		if other.hp>0 and other.mode=="gather" and other.job==target.id:return false
	var contacts:=site_contact("woodlot",site.pos).filter(func(c):return _visible(a.seat,c) and _free(c))
	if not _keep_path(a,_repair_path(a.seat,a.pos,contacts)):return false
	a.mode="gather";a.job=target.id;a.phase="seek";a.work=0.0
	return true

func enable_home_food_handoff(seat:int):
	# The local controller explicitly declares its human seat after setup.
	# Bot workers retain the existing independent economy scheduler.
	home_food_handoff_seat=seat if seat>=0 and seat<players.size() else -1

# R368: same visible material handoff after a real exhausted finite
# HOME stock. No neutral capture, managed farm/woodlot, hidden stock,
# hidden travel, fee, resource grant or saved policy field.
const R368_HOME_MATERIAL_PROBES:=3
func _r368_home_material_scope(seat:int)->bool:
	# Current exact 2/4 and privately admitted balanced six use existing
	# authority. The ordinary native 6P title route is also a current
	# canonical mode, with distinct exact identity from the private route.
	if r348_military_stop_scope(seat):return true
	return seat==0 and _can_order(seat) and home_food_handoff_seat==seat and get_script()!=null and get_script().resource_path=="res://frontier_v45_civic_parallel_fronts_match_candidate.gd" and economy_profile=="grand_estates_realm" and victory_profile=="conquest" and map!=null and players.size()==6 and map.hex and map.width==337 and map.radius==168 and map.mirror_layout_id=="v102_parallel_fronts_equal_neutral_geometry_v1" and get("open_identity")=="v102_parallel_fronts_equal_neutral_model_v1" and has_method("parallel_identity_matches") and bool(call("parallel_identity_matches")) and has_method("openlands_enabled") and bool(call("openlands_enabled")) and has_method("roster_enabled") and bool(call("roster_enabled")) and has_method("satellite_enabled") and bool(call("satellite_enabled"))
func _r368_continue_home_material(a:Dictionary,target:Dictionary)->bool:
	var seat:int=a.seat
	if not _r368_home_material_scope(seat):return false
	var p:Dictionary=players[seat]
	if a.id not in p.worker_ids or a.kind!="worker" or a.hp<=0. or a.mode!="gather" or a.phase!="seek" or a.cargo!=0 or a.has("repair_order"):return false
	if not home_survey[seat].has(a.pos) or not _visible(seat,a.pos):return false
	var old_node:int=a.job
	if old_node<0 or old_node>=stock.size() or target.id!=old_node or old_node not in p.stocks:return false
	if not home_survey[seat].has(target.pos) or not _visible(seat,target.pos):return false
	if target.owner!=seat or target.source>=0 or target.kind not in [1,2] or target.left>0 or target.has("farm_site") or target.has("woodlot_site"):return false
	var demand:Dictionary={}
	for id:int in p.worker_ids:
		if id==a.id:continue
		var other:Dictionary=people.get(id,{})
		if other.is_empty() or other.seat!=seat or other.kind!="worker" or other.hp<=0. or other.mode!="gather" or not _visible(seat,other.pos):continue
		demand[other.job]=int(demand.get(other.job,0))+1
	var candidates:Array=[]
	var seen:Dictionary={}
	for id:int in p.stocks:
		if id==old_node or id<0 or id>=stock.size() or seen.has(id):continue
		seen[id]=true
		var n:Dictionary=stock[id]
		# Read live amount/owner only after exact current home visibility.
		if not home_survey[seat].has(n.pos) or not _visible(seat,n.pos):continue
		if n.id!=id or n.owner!=seat or n.kind!=target.kind or n.source>=0 or n.left<=0 or n.has("farm_site") or n.has("woodlot_site"):continue
		var rank:int=map.distance(a.pos-n.pos)+5*int(demand.get(id,0))
		candidates.append({"id":id,"rank":rank})
	candidates.sort_custom(func(x,y):return x.rank<y.rank if x.rank!=y.rank else x.id<y.id)
	# Only the original native gather command can change an actual job.
	# Preflight its exact normal finite-home route. Refuse an automatic
	# assignment if the entire candidate route/goal is not currently visible
	# inside surveyed home. Native R50 may still apply its ordinary visible
	# traffic-contact planner after acceptance, with no new routing rules.
	for choice:Dictionary in candidates.slice(0,R368_HOME_MATERIAL_PROBES):
		var id:int=choice.id
		var n:Dictionary=stock[id]
		var found:Dictionary=_search(a.pos,map.area(n.pos,3),_home_gather_route_seat(a,id),a.seat)
		if found.is_empty() or not home_survey[seat].has(found.goal) or not _visible(seat,found.goal):continue
		if not found.cells.all(func(c):return home_survey[seat].has(c) and _visible(seat,c)):continue
		if not gather(seat,a.id,id):continue
		# Native paid-work timing/physical loading and delivery continue,
		# with no synthetic inventory or bank mutation at this event.
		r368_home_material_handoff_committed.emit(seat,a.id,n.kind,old_node,id,ticks)
		return true
	return false

func _continue_home_food(a:Dictionary,target:Dictionary)->bool:
	# Existing food continuation remains byte-for-byte; authenticated
	# current human wood/iron now has its own bounded finite-home branch.
	if target.kind in [1,2]:return _r368_continue_home_material(a,target)
	if a.seat!=home_food_handoff_seat or target.kind!=0 or target.source>=0 or target.owner!=a.seat or target.left>0:return false
	for id in players[a.seat].stocks:
		var next:Dictionary=stock[id]
		if next.id==target.id or next.kind!=target.kind or next.owner!=a.seat or next.source>=0 or next.left<=0:continue
		if not _visible(a.seat,next.pos):continue
		if gather(a.seat,a.id,next.id):return true
	return false

func _work_gather(a:Dictionary):
	if a.phase=="deliver":
		if forward_depot_enabled() and a.has("forward_drop") and _forward_delivery_tick(a):return
		var destination=_deposit_target(a)
		if a.goal!=destination:_keep_path(a,_search(a.pos,[destination],_home_gather_route_seat(a,a.job),a.seat))
		if _walk(a,WORKER_SPEED) and a.pos==destination:
			_deposit_cargo(a)
			a.phase="seek"
			a.work=0.0
			var node:Dictionary=stock[a.job]
			if not gather(a.seat,a.id,node.id) and not _continue_home_food(a,node):a.mode="idle"
		return
	var target:Dictionary=stock[a.job]
	if target.owner!=a.seat or target.left<=0:
		if not _continue_home_food(a,target):a.mode="idle"
		return
	if realm_forestry_enabled() and target.has("woodlot_site"):
		var site:Dictionary=sites[target.woodlot_site]
		if not site.done or site.hp<=0 or site.owner!=a.seat:a.mode="idle";return
		var contacts:=site_contact("woodlot",site.pos)
		if not a.goal in contacts or not _visible(a.seat,a.goal) or not _free(a.goal) or (a.pos!=a.goal and (a.cursor>=a.path.size() or not _visible(a.seat,a.path[a.cursor]) or not _route_step_allowed(a.seat,a.path[a.cursor],a.goal))):
			if not gather(a.seat,a.id,target.id):a.mode="idle"
			return
	# A legal new foundation may occupy the old approach tile without
	# closing the stock. Seek the same owned stock from another open tile.
	# A failed re-route releases the task instead of pathfinding every tick.
	if not _free(a.goal):
		if not gather(a.seat,a.id,target.id):a.mode="idle"
		return
	if not _walk(a,WORKER_SPEED):return
	a.work+=DT
	if a.work<(farm_load(a.seat) if target.has("farm_site") else (woodlot_load(a.seat) if target.has("woodlot_site") else LOAD))-0.00001:return
	a.cargo=mini(target.left,GRAND_BUNDLE if grand_economy() else BUNDLE)
	# Farm stock.left is an existing virtual crop availability sentinel, not
	# a free finite bank. Only actual owned farm labor after normal load.
	if charter_enabled() and players[a.seat].charter_choice=="economy" and target.has("farm_site"):
		a.cargo=CHARTER_CROP_BUNDLE
	if target.has("farm_site"):
		# One real farmer produces a crop only after the normal work clock.
		# Preserve immutable origin through subsequent paid building orders.
		target.produced+=a.cargo
		a.crop_origin=target.id
	elif target.has("woodlot_site"):
		target.left-=a.cargo
		target.produced+=a.cargo
		a.woodlot_origin=target.id
	else:target.left-=a.cargo
	# A fully cut starting grove leaves usable ground. Keep the other
	# resource reservations unchanged (some screen the 6-seat lanes).
	# The final carried bundle still walks home normally.
	if target.left==0 and target.source<0 and target.kind==1 and not target.has("woodlot_site") and map.release_exhausted_stock(target.pos):
		deployment_dirty=true
	a.material=target.kind
	_go_home(a)

func _deposit_cargo(a:Dictionary):
	var deposited_kind:int=a.material
	var deposited_amount:int=a.cargo
	var deposited_crop:int=a.get("crop_origin",-1)
	players[a.seat].bank[a.material]+=a.cargo
	players[a.seat].deposited[a.material]+=a.cargo
	if guild_enabled():
		var origin:int=a.get("crop_origin",-1)
		if origin>=0 and origin<stock.size() and a.material==0 and stock[origin].get("farm_owner",-1)==a.seat:
			players[a.seat].crop_delivered+=a.cargo
		a.erase("crop_origin")
	if forestry_enabled():
		var origin:int=a.get("woodlot_origin",-1)
		if origin>=0 and origin<stock.size() and a.material==1 and stock[origin].get("woodlot_owner",-1)==a.seat:
			players[a.seat].managed_wood_delivered=players[a.seat].get("managed_wood_delivered",0)+a.cargo
		a.erase("woodlot_origin")
	a.cargo=0
	a.material=-1
	if forward_depot_enabled():a.erase("forward_drop")
	if deposited_amount>0:resource_deposited.emit(a.seat,a.id,deposited_kind,deposited_amount,deposited_crop)

# Explicit additional territorial logistics. Native outpost source>=0
# already deposits at its own flag; those historic routes are untouched.
func forward_depot_enabled()->bool:return development_profile=="forward_depot"

func _forward_flag_live(seat:int,flag:int)->bool:
	if not forward_depot_enabled() or not _can_order(seat) or flag<=0 or flag>=outposts.size():return false
	var f:Dictionary=outposts[flag]
	# Visibility first: no hidden ownership, HP or contested occupancy probe.
	return _visible(seat,f.pos) and f.owner==seat and f.hp>0 and not _flag_contested(flag) and _free(f.pos)

func forward_depot_own_state(seat:int)->Dictionary:
	if not forward_depot_enabled() or seat<0 or seat>=players.size() or not forward_depots.has(seat):return {}
	var d:Dictionary=forward_depots[seat]
	if not _visible(seat,outposts[d.flag].pos):return {"flag":d.flag,"status":"unobserved"}
	return {"flag":d.flag,"status":"ready" if d.done and _forward_flag_live(seat,d.flag) and not d.destroyed else ("disabled" if d.done else "building"),"worker":d.worker,"left":d.left,"destroyed":d.destroyed}

func forward_depot_available(seat:int,flag:int)->bool:
	return _forward_flag_live(seat,flag) and players[seat].age==3 and not forward_depots.has(seat)

func begin_forward_depot(seat:int,worker:int,flag:int)->bool:
	var a:=_actor(seat,worker,true)
	if a.is_empty() or a.mode in ["build","depot_build"] or a.cargo>0 or not forward_depot_available(seat,flag):return false
	var path:=_repair_path(seat,a.pos,[outposts[flag].pos])
	if path.is_empty() or not _pay(seat,FORWARD_DEPOT_COST):return false
	_keep_path(a,path)
	a.mode="depot_build";a.job=flag;a.attack={}
	forward_depots[seat]={"flag":flag,"worker":worker,"left":FORWARD_DEPOT_TICKS,"done":false,"destroyed":false}
	return true

func _forward_cancel_builder(a:Dictionary,stop:bool=true):
	var d:Dictionary=forward_depots.get(a.seat,{})
	if not d.is_empty() and not d.done and d.worker==a.id:forward_depots.erase(a.seat)
	if stop:
		_clear_path(a);a.mode="idle";a.job=-1

func abandon_forward_depot(seat:int)->bool:
	if not forward_depot_enabled() or not _can_order(seat) or not forward_depots.has(seat):return false
	var d:Dictionary=forward_depots[seat]
	# Same result for an intact or secretly destroyed unobserved reservation.
	if not d.done and people.has(d.worker) and people[d.worker].mode=="depot_build":_forward_cancel_builder(people[d.worker])
	forward_depots.erase(seat)
	return true

func _forward_depot_ready(seat:int,flag:int)->bool:
	if not _forward_flag_live(seat,flag):return false
	var d:Dictionary=forward_depots.get(seat,{})
	return not d.is_empty() and d.flag==flag and d.done and not d.destroyed

func assign_forward_depot(seat:int,worker:int,flag:int)->bool:
	var a:=_actor(seat,worker,true)
	if not forward_depot_enabled() or a.is_empty() or a.cargo>0 or a.mode in ["build","depot_build"] or not _forward_depot_ready(seat,flag):return false
	a.forward_depot_flag=flag
	return true

func clear_forward_depot_assignment(seat:int,worker:int)->bool:
	var a:=_actor(seat,worker,true)
	if not forward_depot_enabled() or a.is_empty() or a.cargo>0 or not a.has("forward_depot_flag"):return false
	a.erase("forward_depot_flag")
	return true

func _forward_builder_tick(a:Dictionary):
	var d:Dictionary=forward_depots.get(a.seat,{})
	if d.is_empty() or d.done or d.worker!=a.id or a.cargo>0 or not _forward_flag_live(a.seat,d.flag):
		_forward_cancel_builder(a);return
	var point:Vector2i=outposts[d.flag].pos
	if a.pos!=point:
		if a.goal!=point or a.cursor>=a.path.size() or not _visible(a.seat,a.path[a.cursor]) or not _route_step_allowed(a.seat,a.path[a.cursor],a.goal):
			if not _keep_path(a,_repair_path(a.seat,a.pos,[point]),false):_forward_cancel_builder(a);return
		if not _walk(a,WORKER_SPEED):return
	if not _forward_flag_live(a.seat,d.flag):_forward_cancel_builder(a);return
	d.left-=1
	if d.left<=0:
		d.left=0;d.done=true;d.worker=-1
		a.mode="idle";a.job=-1

func _forward_depot_tick():
	for seat:int in forward_depots.keys():
		var d:Dictionary=forward_depots[seat]
		if not _live(seat):forward_depots.erase(seat);continue
		if not d.done:
			var a:Dictionary=people.get(d.worker,{})
			if a.is_empty() or a.hp<=0 or a.mode!="depot_build" or not _forward_flag_live(seat,d.flag):
				if not a.is_empty() and a.mode=="depot_build":_forward_cancel_builder(a)
				forward_depots.erase(seat)
		elif d.destroyed and _visible(seat,outposts[d.flag].pos):
			# Hidden destruction cannot release the slot earlier than an intact
			# hidden depot; an explicit owner abandonment is always available.
			forward_depots.erase(seat)

func _start_forward_delivery(a:Dictionary)->bool:
	if a.cargo<=0 or a.job<0 or a.job>=stock.size() or stock[a.job].source>=0:return false
	var flag:int=a.get("forward_depot_flag",-1)
	if not _forward_depot_ready(a.seat,flag):return false
	var path:=_repair_path(a.seat,a.pos,[outposts[flag].pos])
	if not _keep_path(a,path):return false
	a.forward_drop=flag
	return true

func _forward_delivery_tick(a:Dictionary)->bool:
	var flag:int=a.forward_drop
	if a.cargo<=0 or not _forward_depot_ready(a.seat,flag):
		a.erase("forward_drop");return false
	var point:Vector2i=outposts[flag].pos
	if a.pos!=point:
		if a.goal!=point or a.cursor>=a.path.size() or not _visible(a.seat,a.path[a.cursor]) or not _route_step_allowed(a.seat,a.path[a.cursor],a.goal):
			if not _keep_path(a,_repair_path(a.seat,a.pos,[point]),false):a.erase("forward_drop");return false
		if not _walk(a,WORKER_SPEED):return true
	if not _forward_depot_ready(a.seat,flag):a.erase("forward_drop");return false
	var delivered_kind:int=a.material
	var delivered_amount:int=a.cargo
	_deposit_cargo(a)
	forward_depot_delivered.emit(a.seat,a.id,flag,delivered_kind,delivered_amount)
	a.phase="seek";a.work=0.0
	var node:Dictionary=stock[a.job]
	if not gather(a.seat,a.id,node.id) and not _continue_home_food(a,node):a.mode="idle"
	return true

func grand_economy()->bool:return economy_profile in ["grand","grand_guilds","grand_guilds_forestry","grand_estates","grand_estates_military","grand_estates_market","grand_estates_realm","grand_estates_realm_charter"]
func guild_enabled()->bool:return economy_profile in ["grand_guilds","grand_guilds_forestry","grand_estates","grand_estates_military","grand_estates_market","grand_estates_realm","grand_estates_realm_charter"]
func realm_forestry_enabled()->bool:return economy_profile in ["grand_estates_realm","grand_estates_realm_charter"]
func forestry_enabled()->bool:return economy_profile=="grand_guilds_forestry" or realm_forestry_enabled()
func estate_enabled()->bool:return economy_profile in ["grand_estates","grand_estates_military","grand_estates_market","grand_estates_realm","grand_estates_realm_charter"]
func market_enabled()->bool:return economy_profile in ["grand_estates_market","grand_estates_realm","grand_estates_realm_charter"]
func charter_enabled()->bool:return economy_profile=="grand_estates_realm_charter"
func siege_enabled()->bool:return economy_profile in ["grand_estates_military","grand_estates_realm","grand_estates_realm_charter"]
func armory_enabled()->bool:return economy_profile in ["grand_estates_military","grand_estates_realm","grand_estates_realm_charter"]
func farm_capacity()->int:return 2 if estate_enabled() else 1

func unit_spec(kind:String)->Dictionary:
	# Legacy public UNIT table stays exactly the same. Only this explicit
	# profile exposes the additional fictional game unit.
	if kind=="siege_crew" and siege_enabled():return SIEGE_CREW_SPEC
	if kind=="armour" and armory_enabled():return ARMOUR_SPEC
	return UNIT.get(kind,{})

func siege_workshop(seat:int)->int:
	if not siege_enabled() or not _live(seat):return -1
	for i:int in sites.size():
		var s:Dictionary=sites[i]
		if s.owner==seat and s.kind=="siege_workshop" and s.hp>0.0:return i
	return -1

func siege_workshop_available(seat:int)->bool:
	return siege_enabled() and _can_order(seat) and players[seat].age==3 and siege_workshop(seat)<0

func siege_own_state(seat:int)->Dictionary:
	if not siege_enabled() or seat<0 or seat>=players.size():return {}
	var index:=siege_workshop(seat)
	var ids:Array=[]
	for id:int in players[seat].troop_ids:
		var a:Dictionary=people[id]
		if a.kind=="siege_crew" and a.hp>0.0 and _live(seat):ids.append(id)
	return {"workshop":index,"available":siege_workshop_available(seat),"done":index>=0 and sites[index].done,
		"crew_ids":ids,"queued":sites[index].queue.size() if index>=0 else 0}

func woodlot_site(seat:int)->int:
	if not forestry_enabled() or not _live(seat):return -1
	for i:int in sites.size():
		var s:Dictionary=sites[i]
		if s.owner==seat and s.kind=="woodlot" and s.hp>0.0:return i
	return -1

func woodlot_available(seat:int)->bool:
	if not forestry_enabled() or not _can_order(seat) or woodlot_site(seat)>=0:return false
	if players[seat].age==3:return true
	if players[seat].age<2:return false
	for i:int in players[seat].stocks:
		if stock[i].kind==1 and stock[i].left>0:return false
	return true

func woodlot_load(seat:int)->float:
	return GUILD_WOODLOT_LOAD if forestry_enabled() and players[seat].age==3 else WOODLOT_LOAD

func woodlot_own_state(seat:int)->Dictionary:
	if not forestry_enabled() or seat<0 or seat>=players.size():return {}
	var i:=woodlot_site(seat)
	var done:bool=i>=0 and sites[i].done
	var produced:int=0
	# Lifetime production remains factual after a destroyed plot.
	for node:Dictionary in stock:
		if node.get("woodlot_owner",-1)==seat:produced+=node.produced
	var remaining:int=stock[sites[i].timber].left if i>=0 and sites[i].has("timber") else 0
	var generation:int=stock[sites[i].timber].generation if i>=0 and sites[i].has("timber") else 0
	return {"site":i,"done":done,"available":woodlot_available(seat),"produced":produced,"delivered":players[seat].get("managed_wood_delivered",0),
		"remaining":remaining,"generation":generation,"replant_available":woodlot_replant_available(seat,i),
		"plant_left":sites[i].remaining if i>=0 and not done else 0.0}

func woodlot_replant_available(seat:int,index:int)->bool:
	if not forestry_enabled() or not _can_order(seat) or index<0 or index>=sites.size():return false
	var s:Dictionary=sites[index]
	if s.owner!=seat or s.kind!="woodlot" or not s.done or s.hp<=0.0 or not s.has("timber"):return false
	if stock[s.timber].left!=0 or not _visible(seat,s.pos):return false
	for c:Vector2i in site_footprint(s.kind,s.pos):
		if not _visible(seat,c):return false
	return true

func replant_woodlot(seat:int,worker:int,index:int)->bool:
	# Exactly one real paid reseeding job per exhausted plantation. A
	# pre-existing stock remains empty until the builder walks and works;
	# prior loaded timber may still be physically returned.
	var a:=_actor(seat,worker,true)
	if a.is_empty() or a.mode=="build" or a.cargo>0 or not woodlot_replant_available(seat,index):return false
	var s:Dictionary=sites[index]
	var contacts:=site_contact(s.kind,s.pos,false)
	var path:=_repair_path(seat,a.pos,contacts) if realm_forestry_enabled() else _search(a.pos,contacts,-1,a.seat)
	if path.is_empty() or not _pay(seat,WOODLOT_REPLANT_COST):return false
	_keep_path(a,path)
	s.done=false;s.replanting=true;s.remaining=WOODLOT_REPLANT_SECONDS;s.builder=worker;s.exit=path.goal
	a.job=index;a.mode="build"
	return true


func age2_available(seat:int)->bool:
	if not guild_enabled() or not _can_order(seat):return false
	var p:Dictionary=players[seat]
	return p.age==1 and p.age_ready==0 and sites.any(func(s):return s.owner==seat and s.kind=="barracks" and s.done and _live_hall_site(s))

func begin_age2(seat:int)->bool:
	if not age2_available(seat) or not _pay(seat,AGE2_COST):return false
	players[seat].age_ready=ticks+AGE2_TICKS
	return true

func farm_count(seat:int)->int:
	if not guild_enabled() or not _live(seat):return 0
	return sites.filter(func(s):return s.owner==seat and s.kind=="farm" and s.hp>0.0).size()

func guild_own_state(seat:int)->Dictionary:
	if not guild_enabled() or seat<0 or seat>=players.size():return {}
	var p:Dictionary=players[seat]
	return {"age":p.age,"age_left":maxi(0,p.age_ready-ticks),"crop_delivered":p.crop_delivered,"guild_left":maxi(0,p.guild_ready-ticks),"guild_site":p.guild_site}

func guild_available(seat:int,site:int)->bool:
	if not guild_enabled() or not _can_order(seat) or site<0 or site>=sites.size():return false
	var p:Dictionary=players[seat];var s:Dictionary=sites[site]
	return p.age==2 and p.guild_ready==0 and p.crop_delivered>=GUILD_FOOD_REQUIRED and s.owner==seat and s.kind=="farm" and s.done and s.hp>0.0 and _visible(seat,s.pos)

func begin_guild(seat:int,site:int)->bool:
	if not guild_available(seat,site) or not _pay(seat,GUILD_COST):return false
	players[seat].guild_ready=ticks+GUILD_TICKS
	players[seat].guild_site=site
	return true

func farm_load(seat:int)->float:
	return GUILD_FARM_LOAD if guild_enabled() and players[seat].age==3 else FARM_LOAD

func _guild_tick():
	if not guild_enabled():return
	for p:Dictionary in players:
		if not _live(p.seat):continue
		if p.age_ready>0 and ticks>=p.age_ready:
			p.age_ready=0;p.age=2
		if p.guild_ready>0:
			var s:Dictionary=sites[p.guild_site]
			if s.hp<=0.0 or s.owner!=p.seat or not s.done:
				p.guild_ready=0;p.guild_site=-1
			elif ticks>=p.guild_ready:
				p.guild_ready=0;p.guild_site=-1;p.age=3


func watchtower_enabled()->bool:
	return economy_profile in ["grand_estates_realm","grand_estates_realm_charter"]

func watchtower_count(seat:int)->int:
	if not watchtower_enabled() or not _live(seat):return 0
	return sites.filter(func(s):return s.owner==seat and s.kind=="watchtower" and s.hp>0.0).size()

func _building_spec(kind:String)->Dictionary:
	if _combat_hall(kind):return COMBAT_HALL_BUILD[kind]
	if kind=="watchtower":return WATCHTOWER_SPEC if watchtower_enabled() else {}
	if kind=="market":return MARKET_SPEC if market_enabled() else {}
	if kind=="siege_workshop" and siege_enabled():return SIEGE_WORKSHOP_SPEC
	return WOODLOT_SPEC if kind=="woodlot" and forestry_enabled() else ((ESTATE_FARM_SPEC if estate_enabled() else FARM_SPEC) if kind=="farm" and guild_enabled() else (GRAND_HOUSE if kind=="housing" and grand_economy() else BUILD.get(kind,{})))

func market_count(seat:int)->int:
	if not market_enabled() or not _live(seat):return 0
	return sites.filter(func(s):return s.owner==seat and s.kind=="market" and s.hp>0.0).size()

# Fixed, symmetric published exchange ratio; source amount is fully paid
# upfront, result is only earned at an intact owned market after actual ticks.
# Integer rounding + 25% spread in resource value prevents trade loops.
func market_quote(from_kind:int,to_kind:int)->Dictionary:
	if not market_enabled() or from_kind not in [0,1,2] or to_kind not in [0,1,2] or from_kind==to_kind:return {}
	var amount:=floori(float(MARKET_LOT*MARKET_WEIGHTS[from_kind])*.75/float(MARKET_WEIGHTS[to_kind]))
	return {"from":from_kind,"to":to_kind,"paid":MARKET_LOT,"amount":amount}

func market_trade(seat:int,site_id:int,from_kind:int,to_kind:int)->bool:
	if not market_enabled() or not _can_order(seat) or site_id<0 or site_id>=sites.size():return false
	var site:Dictionary=sites[site_id]
	if site.owner!=seat or site.kind!="market" or not site.done or site.hp<=0.0 or not _visible(seat,site.pos) or not site.market_order.is_empty():return false
	if charter_enabled() and players[seat].charter_pending!="":return false
	var quote:=market_quote(from_kind,to_kind)
	if quote.is_empty():return false
	var fee:=[0,0,0];fee[from_kind]=quote.paid
	if not _pay(seat,fee):return false
	quote["ready"]=ticks+MARKET_TRADE_TICKS
	site.market_order=quote
	return true

# One mutually exclusive actual paid charter through owned completed
# AgeII Market. Existing Realm mode does not acquire extra player state.
func charter_available(seat:int,site_id:int)->bool:
	if not charter_enabled() or not _can_order(seat) or site_id<0 or site_id>=sites.size():return false
	var p:Dictionary=players[seat];var site:Dictionary=sites[site_id]
	return p.age>=2 and p.charter_choice=="" and p.charter_pending=="" and site.owner==seat and site.kind=="market" and site.done and site.hp>0 and _visible(seat,site.pos) and site.market_order.is_empty()

func begin_charter(seat:int,site_id:int,choice:String)->bool:
	if choice not in ["economy","military"] or not charter_available(seat,site_id):return false
	if not _pay(seat,CHARTER_COST):return false
	var p:Dictionary=players[seat]
	p.charter_pending=choice;p.charter_site=site_id;p.charter_ready=ticks+CHARTER_TICKS
	return true

func charter_own_state(seat:int)->Dictionary:
	if not charter_enabled() or seat<0 or seat>=players.size():return {}
	var p:Dictionary=players[seat]
	return {"choice":p.charter_choice,"pending":p.charter_pending,"site":p.charter_site,"left":maxi(0,p.charter_ready-ticks),"live":_live(seat)}

func _clear_charter_pending(p:Dictionary):
	p.charter_pending="";p.charter_site=-1;p.charter_ready=0

func _charter_tick():
	if not charter_enabled():return
	for p:Dictionary in players:
		if not _live(p.seat) or p.charter_pending=="":continue
		var site:Dictionary=sites[p.charter_site]
		if site.owner!=p.seat or site.kind!="market" or not site.done or site.hp<=0:
			_clear_charter_pending(p);continue
		if ticks>=p.charter_ready:
			p.charter_choice=p.charter_pending
			_clear_charter_pending(p)

func training_seconds(seat:int,kind:String)->float:
	var spec:=unit_spec(kind)
	if spec.is_empty():return 0.0
	if charter_enabled() and _live(seat) and players[seat].charter_choice=="military":return snappedf(float(spec.time)*CHARTER_TRAIN_FACTOR,DT)
	return float(spec.time)

func _market_tick():
	for index:int in sites.size():
		var s:Dictionary=sites[index]
		if s.kind!="market" or not s.done or s.hp<=0.0 or not _live(s.owner) or s.market_order.is_empty():continue
		if ticks<s.market_order.ready:continue
		var order:Dictionary=s.market_order
		players[s.owner].bank[order.to]+=order.amount
		s.market_order={}
		market_delivered.emit(s.owner,index,order.from,order.to,order.amount)

func housing_count(seat:int,completed_only:bool=false)->int:
	if not grand_economy() or not _live(seat):return 0
	var count:=0
	for s:Dictionary in sites:
		if s.owner==seat and s.kind=="housing" and s.hp>0.0 and (not completed_only or s.done):count+=1
	return count

func worker_population(seat:int)->int:
	if not _live(seat):return 0
	var count:=0
	for id in players[seat].worker_ids:
		if people[id].hp>0.0:count+=1
	return count

func worker_cap(seat:int)->int:
	return GRAND_WORKER_CAP+GRAND_HOUSING_WORKERS*housing_count(seat,true) if grand_economy() else 5

func troop_cap(seat:int)->int:
	return GRAND_TROOP_CAP+GRAND_HOUSING_TROOPS*housing_count(seat,true) if grand_economy() else 10

func hire_worker(seat:int)->bool:
	if not grand_economy() or not _can_order(seat):return false
	var p:Dictionary=players[seat]
	if p.worker_ready>0 or worker_population(seat)>=worker_cap(seat) or not _pay(seat,WORKER_COST):return false
	p.worker_ready=ticks+WORKER_TICKS
	if paid_order_visual_committed.has_connections():paid_order_visual_committed.emit(seat,"train",p.entry,ticks)
	return true

func _hire_tick():
	if not grand_economy():return
	for p:Dictionary in players:
		if p.worker_ready<=0 or ticks<p.worker_ready:continue
		p.worker_ready=0
		if not _live(p.seat):continue
		# Same normal home spawn as the ordinary opening; find a clear, visible
		# nearby cell if the entry itself is occupied. Paid queues are grandfathered.
		var at:Vector2i=p.entry
		for c:Vector2i in map.area(p.entry,4):
			if not _free(c) or not _visible(p.seat,c):continue
			if not r435_exposed_people().any(func(a):return a.hp>0.0 and a.pos==c):at=c;break
		var born_id:int=_spawn(p.seat,"worker",at)
		p.worker_ids.append(born_id)
		_r440_worker_born(p.seat,born_id,-1)

# Optional native successor job-rally hook. No historical mode behavior,
# normal worker queue, fee, spawn cell, cap or military rally changes.
func _r440_worker_born(_seat:int,_id:int,_source:int):pass

func production_halls_enabled()->bool:return settlement_profile in ["production_halls","production_halls_combat"]

func production_hall_combat_enabled()->bool:return settlement_profile=="production_halls_combat"

func valley_compact_hall_combat_enabled()->bool:return settlement_profile==VALLEY_COMPACT_HALL_COMBAT and VALLEY_COMPACT_HALL_COMBAT_READY
func hall_combat_active()->bool:return production_hall_combat_enabled() or valley_compact_hall_combat_enabled()
func _combat_hall(kind:String)->bool:return hall_combat_active() and COMBAT_HALL_BUILD.has(kind)

func _live_hall_site(s:Dictionary)->bool:
	return not _combat_hall(s.kind) or (s.get("hp",0.0)>0.0 and not s.get("ruined",false))

func _large_hall(kind:String)->bool:return production_halls_enabled() and kind in ["barracks","stable"]

func build(seat:int,worker:int,kind:String,pad:int)->bool:
	var a=_actor(seat,worker,true)
	if a.is_empty() or a.mode=="build" or not BUILD.has(kind):return false
	var reserved:Array=map.seats[seat].yards
	if pad<0 or pad>=reserved.size() or pad in players[seat].pledges:return false
	if _large_hall(kind) and not site_footprint(kind,reserved[pad],true).all(func(p):return _visible(seat,p)):return false
	var accepted:bool=_build_site(a,kind,reserved[pad],pad)
	if accepted and paid_order_visual_committed.has_connections():paid_order_visual_committed.emit(seat,"build",reserved[pad],ticks)
	return accepted

func build_open(seat:int,worker:int,kind:String,center:Vector2i)->bool:
	# Open-ground placements are separate from suggested AI yards. The slot
	# placement API used by existing bots and older clients stays unchanged.
	var allow_forward:bool=economy_profile in ["grand_estates_realm","grand_estates_realm_charter"]
	var a=_actor(seat,worker,true)
	if a.is_empty() or a.mode=="build" or _building_spec(kind).is_empty() or not _visible(seat,center):return false
	if kind=="housing":
		if housing_count(seat)>=GRAND_MAX_HOUSES or (not allow_forward and not home_survey[seat].has(center)):return false
	if kind=="farm":
		if players[seat].age<2 or farm_count(seat)>=MAX_FARMS or (not allow_forward and not home_survey[seat].has(center)):return false
	if kind=="woodlot" and (not woodlot_available(seat) or (not allow_forward and not home_survey[seat].has(center))):return false
	if kind=="siege_workshop" and (not siege_workshop_available(seat) or (not allow_forward and not home_survey[seat].has(center))):return false
	if kind=="market" and (not market_enabled() or players[seat].age<2 or market_count(seat)>=1 or (not allow_forward and not home_survey[seat].has(center))):return false
	if kind=="watchtower" and (not watchtower_enabled() or players[seat].age<2 or watchtower_count(seat)>=WATCHTOWER_MAX):return false
	var footprint:=site_footprint(kind,center)
	# A partly fogged foundation cannot probe hidden unit or building occupancy.
	for cell in footprint:
		if not _visible(seat,cell) or (not allow_forward and kind in ["housing","farm","woodlot","siege_workshop","market"] and not home_survey[seat].has(cell)):return false
	if map.profile_id in ["spacious","stronghold"] and footprint.any(func(c):return map.artery_cells.has(c)):return false
	for i in outposts.size():
		var flag:Dictionary=outposts[i]
		if map.distance(center-flag.pos)>map.yard_radius+2:continue
		# The large perimeter still protects neutral, contested and central
		# objectives. A seat can develop a captured outer station, but never
		# cover its physical flag collar or interrupt live resource access.
		if i==0 or not _visible(seat,flag.pos) or flag.owner!=seat or _flag_contested(i):return false
		if site_footprint(kind,center).any(func(c):return map.distance(c-flag.pos)<=1):return false
	for player in players:
		if map.distance(center-player.entry)>map.yard_radius+1:continue
		# Only your own home shoulders are freed. Keep a full three-tile
		# muster/traffic strip through the middle of the old exclusion.
		if player.seat!=seat or not _clears_home_drive(player,footprint):return false
	var accepted:bool=_build_site(a,kind,center,-1)
	if accepted and paid_order_visual_committed.has_connections():paid_order_visual_committed.emit(seat,"build",center,ticks)
	return accepted

func _clears_home_drive(player:Dictionary,footprint:Array[Vector2i])->bool:
	var along:=map.rotate(Vector2i.RIGHT,map.seat_turns(int(player.seat)))
	var across:=map.rotate(Vector2i.DOWN,map.seat_turns(int(player.seat)))
	for x in range(-map.yard_radius-2,2):
		for y in range(-1,2):
			if player.entry+x*along+y*across in footprint:return false
	return true

func _flag_contested(id:int)->bool:
	var flag:Dictionary=outposts[id]
	for actor in r435_exposed_people():
		if actor.hp<=0.0 or actor.kind=="worker" or not _live(actor.seat):continue
		if not allied(flag.owner,actor.seat) and _visible(flag.owner,actor.pos) and map.distance(actor.pos-flag.pos)<=4:return true
	return false

func live_flag_stock_at(cell:Vector2i)->bool:
	var i:int=flag_stock_cells.get(cell,-1)
	return i>=0 and stock[i].left>0

# A complete physical flood is needed by authoritative open construction,
# hypothetical preview occupancy and troop deployment. The exact current
# map passability and current blockers are captured only for this synchronous
# call. No actor, visibility, path answer or new persistent state is cached.
# The same directional discovery order preserves dictionary iteration order.
func _physical_reachable(origin:Vector2i,extra:Dictionary={},result:Dictionary={})->Dictionary:
	result.clear()
	var radius:int=map.radius
	var width:int=map.width
	if radius<1 or origin.x<=-radius or origin.x>=radius or origin.y<=-radius or origin.y>=radius:
		return _physical_reachable_reference(origin,extra,result)
	var passable:PackedByteArray=map._distance_passability(false)
	if passable.is_empty() or passable.size()!=width*width:
		return _physical_reachable_reference(origin,extra,result)
	for mask:Dictionary in [blockers,extra]:
		for raw in mask:
			if not raw is Vector2i:return _physical_reachable_reference(origin,extra,result)
			var cell:Vector2i=raw
			if map.distance(cell)<radius:passable[map.index(cell)]=0
	var first:int=map.index(origin)
	# The reference deliberately includes a possibly blocked start.
	passable[first]=0
	var queue:=PackedInt32Array()
	queue.resize(width*width)
	queue[0]=first
	var offsets:=PackedInt32Array([1,width,width-1,-1,-width,1-width] if map.hex else [1,width,-1,-width])
	var head:=0
	var tail:=1
	while head<tail:
		var here:int=queue[head]
		head+=1
		for offset:int in offsets:
			var neighbour:int=here+offset
			if passable[neighbour]==0:continue
			passable[neighbour]=0
			queue[tail]=neighbour
			tail+=1
	for i:int in tail:result[map.decode(queue[i])]=true
	return result

func _physical_reachable_reference(origin:Vector2i,extra:Dictionary,result:Dictionary)->Dictionary:
	result.clear()
	result[origin]=true
	var queue:Array[Vector2i]=[origin]
	var head:=0
	var dirs=Layout.HEX_DIRS if map.hex else Layout.SQUARE_DIRS
	while head<queue.size():
		var here:Vector2i=queue[head]
		head+=1
		for d:Vector2i in dirs:
			var neighbour:Vector2i=here+d
			if result.has(neighbour) or not _free(neighbour) or extra.has(neighbour):continue
			result[neighbour]=true
			queue.append(neighbour)
	return result

func _open_routes_survive(origin:Vector2i,seat:int=-1,required_contacts:Array=[],minimum_contacts:int=-1)->bool:
	# One flood over real occupied cells. Require all home entries, remaining
	# live resource approaches and neutral objectives to stay connected.
	var seen:=_physical_reachable(origin)
	if not required_contacts.is_empty() and required_contacts.filter(func(c):return seen.has(c)).size()<(farm_capacity() if minimum_contacts<0 else minimum_contacts):return false
	for player in players:
		if player.hp>0.0 and not seen.has(player.entry):return false
	for flag in outposts:
		if not seen.has(flag.pos):return false
	for pile in stock:
		if pile.left<=0:continue
		if pile.source>=0:
			# A foundation may not cut public routes to a visible, active bounty.
			# Ignore unseen bounties here so rules can't probe their depletion.
			if seat>=0 and _visible(seat,pile.pos) and not seen.has(pile.pos):return false
			continue
		if pile.owner<0 or not _live(pile.owner):continue
		if estate_enabled() and pile.has("farm_site"):
			if site_contact("farm",pile.pos).filter(func(cell):return seen.has(cell)).size()<farm_capacity():return false
		elif realm_forestry_enabled() and pile.has("woodlot_site"):
			# Only actual currently known own/team plantings add a constraint;
			# never reveal a hidden hostile plantation through approval.
			if seat>=0 and allied(seat,pile.owner) and _visible(seat,pile.pos) and not site_contact("woodlot",pile.pos).any(func(c):return seen.has(c)):return false
		elif not map.area(pile.pos,3).any(func(cell):return seen.has(cell)):return false
	if realm_forestry_enabled() and seat>=0:
		for s:Dictionary in sites:
			if s.kind=="woodlot" and s.hp>0.0 and allied(seat,s.owner) and _visible(seat,s.pos):
				if not site_contact("woodlot",s.pos).any(func(c):return seen.has(c)):return false
	return true

func site_footprint(kind:String,center:Vector2i,legacy_pad:bool=false)->Array[Vector2i]:
	if legacy_pad and not _large_hall(kind):return map.area(center,map.yard_radius)
	var cells:Array[Vector2i]=[]
	for offset in role_masks[kind]:cells.append(center+offset)
	return cells

func site_contact(kind:String,center:Vector2i,legacy_pad:bool=false)->Array[Vector2i]:
	if legacy_pad and not _large_hall(kind):
		var radius:int=map.yard_radius+1
		return map.area(center,radius).filter(func(p):return map.distance(p-center)==radius)
	return Footprint.perimeter(map,role_masks[kind],center)

func foundation_size(kind:String,legacy_pad:bool=false)->Vector2:
	if legacy_pad and not _large_hall(kind):return Vector2(3.5,3.4)
	return Footprint.profile_dims(kind,estate_enabled(),settlement_profile)

# Existing construction occupancy predicate; legacy models retain exact
# positive-HP behavior unless an exact model explicitly handles defeated
# historical actors. No change to movement, damage, resources or records.
func construction_actor_blocks(kind:String,actor:Dictionary)->bool:
	return actor.hp>0.0

func _build_site(a:Dictionary,kind:String,center:Vector2i,pad:int)->bool:
	var seat:int=a.seat
	var worker:int=a.id
	var blocked:=site_footprint(kind,center,pad>=0)
	for p in blocked:
		if not _free(p) or live_flag_stock_at(p):return false
	for b in r435_exposed_people():
		if b.pos in blocked and construction_actor_blocks(kind,b):return false
	# Find work positions around the now-reserved footprint. Failure rolls
	# back provisional blockers and never transfers any of the build cost.
	for p in blocked:blockers[p]=true
	var estate_contacts:Array=[]
	var realm_lot:bool=realm_forestry_enabled() and kind=="woodlot"
	var minimum_contacts:int=1 if realm_lot else farm_capacity()
	if (estate_enabled() and kind=="farm") or realm_lot:
		estate_contacts=site_contact(kind,center).filter(func(c):return _visible(seat,c) and _free(c))
		if estate_contacts.size()<minimum_contacts:
			for p in blocked:blockers.erase(p)
			return false
	if pad<0 and not _open_routes_survive(players[seat].entry,seat,estate_contacts,minimum_contacts):
		for p in blocked:blockers.erase(p)
		return false
	var approaches:=site_contact(kind,center,pad>=0)
	var deliver:Dictionary={}
	var start:Vector2i=a.pos
	if a.cargo>0:
		start=_deposit_target(a)
		deliver=_search(a.pos,[start],-1,a.seat)
	var path=_repair_path(seat,start,approaches) if realm_lot else _search(start,approaches,-1,seat)
	if path.is_empty() or (a.cargo>0 and deliver.is_empty()) or not _pay(seat,_building_spec(kind).cost):
		for p in blocked:blockers.erase(p)
		return false
	if pad>=0:players[seat].pledges.append(pad)
	deployment_dirty=true
	var i=sites.size()
	sites.append({"owner":seat,"kind":kind,"pos":center,"exit":path.goal,
		"legacy_pad":pad>=0,"remaining":_building_spec(kind).seconds,"builder":worker,"queue":[],"done":false})
	if kind in ["housing","farm","woodlot","siege_workshop","market","watchtower"] or _combat_hall(kind):sites[i].hp=_building_spec(kind).hp
	if _combat_hall(kind):sites[i].paid_pad=pad;sites[i].ruined=false
	if kind=="watchtower":sites[i].watch_ready=0
	if kind=="market":sites[i].market_order={}
	_keep_path(a,deliver if a.cargo>0 else path)
	a.job=i
	a.mode="build"
	return true

func resume_construction(seat:int,worker:int,site_id:int)->bool:
	# A paid foundation survives a lost builder. Reassignment requires an
	# owned, living, unloaded worker and an actually reachable work position.
	var a=_actor(seat,worker,true)
	if a.is_empty() or a.mode=="build" or a.cargo>0 or site_id<0 or site_id>=sites.size():return false
	var site:Dictionary=sites[site_id]
	if site.owner!=seat or site.done or site.get("hp",1.0)<=0.0:return false
	var previous:Dictionary=people.get(site.builder,{})
	if not previous.is_empty() and previous.hp>0.0 and previous.mode=="build" and previous.job==site_id:return false
	var approaches:=site_contact(site.kind,site.pos,site.get("legacy_pad",false))
	var realm_lot:bool=realm_forestry_enabled() and site.kind=="woodlot"
	if realm_lot and not site_footprint(site.kind,site.pos).all(func(c):return _visible(seat,c)):return false
	var path=_repair_path(seat,a.pos,approaches) if realm_lot else _search(a.pos,approaches,-1,a.seat)
	if not _keep_path(a,path):return false
	site.builder=worker
	site.exit=path.goal
	a.job=site_id
	a.mode="build"
	return true

func _halt_construction(a:Dictionary,site:Dictionary):
	_clear_path(a)
	a.mode="idle"
	site.builder=-1 # Retain the paid structure for explicit resume.

func _work_build(a:Dictionary):
	var site:Dictionary=sites[a.job]
	if site.done:return
	if _combat_hall(site.kind) and not _live_hall_site(site):
		if a.cargo>0:
			_keep_path(a,_search(a.pos,[players[a.seat].entry],-1,a.seat));a.mode="house_lost_delivery"
		else:_clear_path(a);a.mode="idle";a.job=-1
		return
	if a.cargo>0:
		# Finish the existing delivery before taking the paid site; depositing
		# early or simply discarding a bundle changes the match economy.
		if not _walk(a,WORKER_SPEED):return
		var contacts:=site_contact(site.kind,site.pos,site.get("legacy_pad",false))
		var realm_lot:bool=realm_forestry_enabled() and site.kind=="woodlot"
		var path=_repair_path(a.seat,a.pos,contacts) if realm_lot else _search(a.pos,contacts,-1,a.seat)
		_deposit_cargo(a)
		if path.is_empty():
			_halt_construction(a,site)
			return
		_keep_path(a,path)
		site.exit=path.goal
		return
	# A second paid foundation can occupy our intended approach, or cut
	# the path to it. Keep the existing contact whenever it is reachable.
	var realm_lot:bool=realm_forestry_enabled() and site.kind=="woodlot"
	if a.pos!=a.goal and (a.cursor>=a.path.size() or not _route_step_allowed(a.seat,a.path[a.cursor],a.goal) or (realm_lot and not _visible(a.seat,a.path[a.cursor]))):
		var path:=_repair_path(a.seat,a.pos,[a.goal]) if realm_lot else _search(a.pos,[a.goal],-1,a.seat)
		if path.is_empty():
			var contacts:=site_contact(site.kind,site.pos,site.get("legacy_pad",false))
			path=_repair_path(a.seat,a.pos,contacts) if realm_lot else _search(a.pos,contacts,-1,a.seat)
			if path.is_empty():
				_halt_construction(a,site)
				return
			site.exit=path.goal
		_keep_path(a,path)
	if not _walk(a,WORKER_SPEED):return
	site.remaining=maxf(0.0,site.remaining-DT)
	if site.remaining<=0.00001:
		site.done=true
		a.mode="idle"
		# A complete facility has its own spawn point and FIFO.
		site.exit=a.pos
		if guild_enabled() and site.kind=="farm":
			var crop:=_create_stock(site.pos,0,GRAND_BUNDLE,site.owner,-1)
			stock[crop].farm_site=a.job
			stock[crop].farm_owner=site.owner
			stock[crop].produced=0
			site.crop=crop
		if forestry_enabled() and site.kind=="woodlot":
			if site.get("replanting",false):
				var timber:Dictionary=stock[site.timber]
				timber.left=WOODLOT_BATCH
				timber.generation+=1
				site.replanting=false
			else:
				var timber:=_create_stock(site.pos,1,WOODLOT_BATCH,site.owner,-1)
				stock[timber].woodlot_site=a.job
				stock[timber].woodlot_owner=site.owner
				stock[timber].produced=0
				stock[timber].generation=1
				site.timber=timber

func train(seat:int,facility:int,kind:String)->bool:
	if not _can_order(seat) or facility<0 or facility>=sites.size():return false
	var spec:=unit_spec(kind)
	if spec.is_empty():return false
	if kind=="siege_crew" and (not siege_enabled() or players[seat].age!=3):return false
	if kind=="armour" and (not armory_enabled() or players[seat].age<2):return false
	var s:Dictionary=sites[facility]
	if s.owner!=seat or not s.done or s.kind!=spec.facility or s.queue.size()>=4:return false
	if (s.kind=="siege_workshop" and s.hp<=0.0) or not _live_hall_site(s):return false
	var population=0
	for id in players[seat].troop_ids:
		if people[id].hp>0.0:population+=1
	for other in sites:
		if other.owner==seat:population+=other.queue.size()
	if population>=troop_cap(seat) or not _pay(seat,spec.cost):return false
	s.queue.append({"kind":kind,"left":training_seconds(seat,kind)})
	if paid_order_visual_committed.has_connections():paid_order_visual_committed.emit(seat,"train",s.pos,ticks)
	return true

func _deployment_routes()->Dictionary:
	if not deployment_dirty:return deployment_reachable
	deployment_dirty=false
	deployment_reachable.clear()
	# Crown Court is a permanent strategic anchor, independent of the
	# owner's home entry and present on both team map profiles.
	var crown:=Vector2i.ZERO
	if not _free(crown):return deployment_reachable
	return _physical_reachable(crown,{},deployment_reachable)

func facility_deployment(s:Dictionary,occupied:Dictionary={})->Dictionary:
	if not _live_hall_site(s):return {}
	# Construction contact remains the worker's actual endpoint. Deployment
	# uses the current clear exterior, not that worker's approach tie-break.
	var seat:int=s.owner
	var center:Vector2i=s.pos
	var dirs=Layout.HEX_DIRS if map.hex else Layout.SQUARE_DIRS
	var choices:Array=[]
	var reachable:=_deployment_routes()
	var legacy_pad:bool=s.get("legacy_pad",false)
	for c in site_contact(s.kind,center,legacy_pad):
		if not reachable.has(c) or occupied.has(c):continue
		var clear:int=dirs.filter(func(d):return _free(c+d)).size()
		var future_yard:=false
		for i in map.seats[seat].yards.size():
			if i in players[seat].pledges:continue
			var offset:Vector2i=c-map.seats[seat].yards[i]
			if (map.distance(offset)<=map.yard_radius if legacy_pad else offset in role_masks["stable"]):
				future_yard=true
				break
		var canonical:Vector2i=map.rotate(c-center,posmod(-map.seat_turns(seat),6 if map.hex else 4))
		choices.append({"cell":c,"clear":mini(clear,4 if map.hex else 3),"conflict":future_yard,
			"recall_steps":map.distance(c-players[seat].entry),"key":canonical})
	choices.sort_custom(func(a:Dictionary,b:Dictionary):
		if a.clear!=b.clear:return a.clear>b.clear
		if a.conflict!=b.conflict:return not a.conflict
		if a.recall_steps!=b.recall_steps:return a.recall_steps<b.recall_steps
		return a.key.y<b.key.y or (a.key.y==b.key.y and a.key.x<b.key.x))
	return {} if choices.is_empty() else {"cell":choices[0].cell}

# A production order belongs to one owned finished building, not to a
# global unit type. Rallying never targets fog, enemy units or resources.
func can_edit_rally(seat:int,facility:int)->bool:
	if not _can_order(seat) or facility<0 or facility>=sites.size():return false
	var s:Dictionary=sites[facility]
	return s.owner==seat and s.done and (s.kind!="siege_workshop" or s.hp>0.0) and _live_hall_site(s) and _visible(seat,s.pos)

func set_rally(seat:int,facility:int,to:Vector2i)->bool:
	if not can_edit_rally(seat,facility) or not _visible(seat,to):return false
	if not _free(to) or not _deployment_routes().has(to):return false
	sites[facility].rally=to
	return true

func clear_rally(seat:int,facility:int)->bool:
	if not can_edit_rally(seat,facility):return false
	sites[facility].erase("rally")
	return true

func _train_tick():
	# Live cell occupancy is sampled lazily for paid deployments only. Do
	# not affect route search, movement, or the exploratory deployment helper.
	var occupied:Dictionary={}
	var occupancy_ready:=false
	for s in sites:
		if not s.done or not _live(s.owner) or s.queue.is_empty() or (s.kind=="siege_workshop" and s.hp<=0.0) or not _live_hall_site(s):continue
		var item:Dictionary=s.queue[0]
		item.left=maxf(0.0,item.left-DT)
		if item.left<=0.00001 and ticks>=int(item.get("retry_at",0)):
			item.left=0.0
			if not occupancy_ready:
				for actor:Dictionary in r435_exposed_people():
					if actor.hp>0.0:occupied[actor.pos]=true
				occupancy_ready=true
			var deployment:=facility_deployment(s,occupied)
			if deployment.is_empty():
				item.retry_at=ticks+10
				continue
			var troop_id:=_spawn(s.owner,item.kind,deployment.cell)
			# A second facility completing in this same tick must not reuse it.
			occupied[deployment.cell]=true
			players[s.owner].troop_ids.append(troop_id)
			s.queue.pop_front()
			# If the marker falls out of current sight there is no order.
			# If later blocked, a trained soldier still spawns with no lost fee.
			if s.has("rally") and _visible(s.owner,s.rally) and _free(s.rally):
				order_move(s.owner,troop_id,s.rally)

func tower_sight_sources(seat:int)->Array[Vector2i]:
	# Only actual completed living friendly/team watches. No hidden enemy
	# positions, snapshots, permanent exploration, or sight from foundations.
	var result:Array[Vector2i]=[]
	if not watchtower_enabled() or seat<0 or seat>=players.size():return result
	for s:Dictionary in sites:
		if s.kind=="watchtower" and s.done and s.hp>0.0 and _live(s.owner) and allied(seat,s.owner):result.append(s.pos)
	return result

func _visible(seat:int,p:Vector2i)->bool:
	for ally in players:
		if ally.hp<=0.0 or not allied(seat,ally.seat):continue
		if map.distance(ally.entry-p)<=10 or home_survey[ally.seat].has(p):return true
	for actor in r435_exposed_people():
		if actor.hp>0.0 and _live(actor.seat) and allied(seat,actor.seat) and map.distance(actor.pos-p)<=8:return true
	for center:Vector2i in tower_sight_sources(seat):
		if map.distance(center-p)<=WATCHTOWER_SIGHT:return true
	return false

func _target(kind:String,index:int)->Dictionary:
	match kind:
		"unit":
			if people.has(index) and r435_actor_exposed(index):return {"data":people[index],"owner":people[index].seat,"pos":people[index].pos}
		"keep":
			if _live(index):return {"data":players[index],"owner":index,"pos":players[index].keep}
		"outpost":
			if index>=0 and index<outposts.size() and outposts[index].owner>=0:
				return {"data":outposts[index],"owner":outposts[index].owner,"pos":outposts[index].pos}
		"facility":
			if grand_economy() and index>=0 and index<sites.size():
				var s:Dictionary=sites[index]
				if (s.kind in ["housing","farm","woodlot","siege_workshop","market","watchtower"] or _combat_hall(s.kind)) and s.hp>0.0 and _live_hall_site(s) and _live(s.owner):return {"data":s,"owner":s.owner,"pos":s.pos}
	return {}

# Match legacy melee=one cell beyond radius2, bow=three cells beyond.
# Stronghold's greater solid mask must not make melee unable to reach a wall.
func _attack_center_reach(kind:String,spec:Dictionary)->int:
	if kind=="keep" and map.profile_id=="stronghold":return map.keep_radius+maxi(1,int(spec.range)-1)
	return int(spec.range)+1 if kind in ["keep","facility"] else int(spec.range)

func _estate_farm_target(kind:String,target:Dictionary)->bool:
	return kind=="facility" and ((estate_enabled() and target.data.kind=="farm") or target.data.kind=="watchtower" or _combat_hall(target.data.kind) or (realm_forestry_enabled() and target.data.kind=="woodlot"))

func _attack_land(kind:String,target:Dictionary,spec:Dictionary)->Array[Vector2i]:
	if not _estate_farm_target(kind,target):return map.area(target.pos,_attack_center_reach(kind,spec))
	var land:Dictionary={}
	for p:Vector2i in site_footprint(target.data.kind,target.pos,target.data.get("legacy_pad",false)):
		for q:Vector2i in map.area(p,maxi(1,int(spec.range)-1)):land[q]=true
	var result:Array[Vector2i]=[]
	for q:Vector2i in land:result.append(q)
	return result

func _attack_in_range(kind:String,target:Dictionary,spec:Dictionary,pos:Vector2i)->bool:
	if not _estate_farm_target(kind,target):return map.distance(pos-target.pos)<=_attack_center_reach(kind,spec)
	for p:Vector2i in site_footprint(target.data.kind,target.pos,target.data.get("legacy_pad",false)):
		if map.distance(pos-p)<=maxi(1,int(spec.range)-1):return true
	return false

func attack(seat:int,id:int,kind:String,target_id:int)->bool:
	var a=_actor(seat,id)
	if a.is_empty() or a.kind=="worker":return false
	var target=_target(kind,target_id)
	if target.is_empty() or target.data.hp<=0.0 or allied(seat,target.owner) or not _visible(seat,target.pos):return false
	var land:=_attack_land(kind,target,unit_spec(a.kind))
	var path=_repair_path(seat,a.pos,land) if kind=="facility" and _combat_hall(target.data.kind) else _search(a.pos,land,-1,a.seat)
	if path.is_empty():return false
	a.attack={"kind":kind,"id":target_id}
	a.mode="attack"
	_keep_path(a,path)
	return true

# R351: bring the existing four-seat assault-frontage behavior to the
# exact human two/six native routes. Never alter damage, range, target
# selection or normal acceptance. The extra courtesy routing is local,
# bounded, current-visible and only used after an ordinary accepted order.
func _r351_assault_alt(a:Dictionary,target:Dictionary,kind:String,spec:Dictionary,shown:Callable,known:Dictionary,budget:Dictionary)->Dictionary:
	var steps:int=a.path.size()-a.cursor
	if steps<0 or steps>50 or int(budget.left)<=0:return {}
	var reserved:Dictionary={}
	# Own roster only. Never reserve hostile or hidden actor goals.
	for id:int in players[a.seat].worker_ids+players[a.seat].troop_ids:
		if id==a.id:continue
		var other:Dictionary=_actor(a.seat,id)
		if other.is_empty():continue
		if known.has(other.pos):reserved[other.pos]=true
		if other.mode!="idle" and known.has(other.goal):reserved[other.goal]=true
	if not reserved.has(a.goal):return {}
	var goals:Dictionary={}
	for p:Vector2i in _attack_land(kind,target,spec):
		if not known.has(p) or reserved.has(p) or not bool(shown.call(p)) or not _free(p):continue
		if _attack_in_range(kind,target,spec,p):goals[p]=true
	if goals.is_empty() or not known.has(a.pos):return {}
	# Native geometry chooses square or axial hex adjacency; bound each
	# detour to six extra cells and total work across this one group tap.
	var bound:int=mini(56,steps+6)
	var passages:=_route_passages(a.seat)
	var dirs:Array=Layout.HEX_DIRS if map.hex else Layout.SQUARE_DIRS
	var q:Array[Vector2i]=[a.pos]
	var previous:Dictionary={a.pos:a.pos};var depth:Dictionary={a.pos:0}
	var head:=0
	while head<q.size() and int(budget.left)>0:
		var at:Vector2i=q[head];head+=1;budget.left=int(budget.left)-1
		var length:int=int(depth[at])+1
		if length>bound:continue
		for d:Vector2i in dirs:
			var cell:Vector2i=at+d
			if previous.has(cell) or reserved.has(cell) or not known.has(cell) or not bool(shown.call(cell)) or not (_free(cell) or passages.has(cell)):continue
			previous[cell]=at;depth[cell]=length
			if goals.has(cell):
				var route:Array[Vector2i]=[]
				var p:Vector2i=cell
				while p!=a.pos:
					route.append(p);p=previous[p]
				route.reverse()
				return {"goal":cell,"cells":route}
			q.append(cell)
	return {}

func r351_structure_group_attack(seat:int,ids:Array,kind:String,target_id:int,shown:Callable,native_r102:bool=false)->Dictionary:
	# The four-seat R232 path remains exactly as before. Single military,
	# workers/mixed cohorts, unit pursuit and old modes use old dispatch.
	if players.size() not in [2,6] or ids.size()<2 or kind not in ["keep","facility","outpost"] or not shown.is_valid():return {}
	var allow_native:bool=native_r102 and has_method("r410_wall_scope") and bool(call("r410_wall_scope"))
	var offer:=r348_military_stop_offer(seat,ids,allow_native)
	if offer.is_empty():return {}
	for id:int in offer.ids:
		if not bool(shown.call(people[id].pos)):return {}
	var target:=_target(kind,target_id)
	if target.is_empty() or not _visible(seat,target.pos) or not bool(shown.call(target.pos)):return {}
	if allied(seat,target.owner) or target.data.hp<=0.0:return {}
	var ordered:Array=offer.ids.duplicate()
	# Short-range troops pick the contested close frontage before archers.
	# Normal attack() retains each actual role, cost, reach and cooldown.
	ordered.sort_custom(func(x:int,y:int):
		var xr:int=int(unit_spec(people[x].kind).range);var yr:int=int(unit_spec(people[y].kind).range)
		return xr<yr or (xr==yr and x<y))
	var result:Dictionary={"accepted":[],"spread":[]}
	var known:Dictionary={}
	var known_ready:=false
	var budget:Dictionary={"left":18000}
	for id:int in ordered:
		if not attack(seat,id,kind,target_id):continue
		result.accepted.append(id)
		var a:=_actor(seat,id)
		if a.is_empty() or a.mode!="attack" or a.attack!={"kind":kind,"id":target_id}:continue
		var spec:=unit_spec(a.kind)
		# Already in actual range: keep current physical position and firing.
		if _attack_in_range(kind,target,spec,a.pos):continue
		if not known_ready:
			known=_repair_visible_cells(seat);known_ready=true
		var route:=_r351_assault_alt(a,target,kind,spec,shown,known,budget)
		# No extra route? Keep ordinary accepted attack and its original path.
		if route.is_empty():continue
		var pace:float=a.pace
		if _keep_path(a,route,false):
			a.pace=pace;result.spread.append(id)
	return result

func _lose_outpost(j:int):
	var s:Dictionary=outposts[j]
	if forward_depot_enabled() and forward_depots.has(s.owner) and forward_depots[s.owner].flag==j:
		forward_depots[s.owner].destroyed=true
	s.owner=-1
	s.hp=0.0
	for k in s.stocks:stock[k].owner=-1

func _destroy_production_hall(index:int):
	if index<0 or index>=sites.size():return
	var s:Dictionary=sites[index]
	if not _combat_hall(s.kind) or s.get("ruined",false):return
	s.hp=0.0;s.ruined=true
	_cancel_target_repairs(s.owner,"facility",index)
	# Paid queues and rally are destroyed, not refunded. A new ordinary
	# plot order charges the usual cost and creates a different site ID.
	s.queue.clear();s.erase("rally")
	var pad:int=s.paid_pad
	if pad>=0:players[s.owner].pledges.erase(pad)
	for p in site_footprint(s.kind,s.pos,s.get("legacy_pad",false)):blockers.erase(p)
	deployment_dirty=true
	var builder:Dictionary=people.get(s.builder,{})
	if not builder.is_empty() and builder.mode=="build" and builder.job==index:
		if builder.cargo>0:
			_keep_path(builder,_search(builder.pos,[players[builder.seat].entry],-1,builder.seat))
			builder.mode="house_lost_delivery"
		else:_clear_path(builder);builder.mode="idle";builder.job=-1
	s.builder=-1

func _destroy_house(index:int):
	var s:Dictionary=sites[index]
	if _combat_hall(s.kind):_destroy_production_hall(index);return
	if s.kind not in ["housing","farm","woodlot","siege_workshop","market","watchtower"]:return
	s.hp=0.0
	_cancel_target_repairs(s.owner,"facility",index)
	if s.kind=="market":
		s.market_order={}
		if charter_enabled() and players[s.owner].charter_site==index:_clear_charter_pending(players[s.owner])
	if s.kind=="farm" and s.has("crop"):
		stock[s.crop].left=0;stock[s.crop].owner=-1
	if s.kind=="woodlot" and s.has("timber"):
		stock[s.timber].left=0;stock[s.timber].owner=-1
		s.replanting=false
	if s.kind=="siege_workshop":
		s.queue.clear();s.erase("rally")
	for p in site_footprint(s.kind,s.pos):blockers.erase(p)
	deployment_dirty=true
	var builder:Dictionary=people.get(s.builder,{})
	if not builder.is_empty() and builder.mode=="build" and builder.job==index:
		# Loaded worker continues real paid-delivery path to home.
		if builder.cargo>0:
			_keep_path(builder,_search(builder.pos,[players[builder.seat].entry],-1,builder.seat))
			builder.mode="house_lost_delivery"
		else:_clear_path(builder);builder.mode="idle"
	s.builder=-1

func _lose_keep(seat:int):
	if forward_depot_enabled():forward_depots.erase(seat)
	if repair_enabled():
		for id:int in players[seat].worker_ids:
			if people[id].mode=="repair":_stop_repair(people[id])
	if charter_enabled():
		_clear_charter_pending(players[seat]);players[seat].charter_choice=""
	if grand_economy():
		players[seat].worker_ready=0
		for i in sites.size():
			if sites[i].owner==seat and (sites[i].kind in ["housing","farm","woodlot","siege_workshop","market","watchtower"] or _combat_hall(sites[i].kind)) and sites[i].hp>0.0:_destroy_house(i)
		if guild_enabled():
			players[seat].age_ready=0;players[seat].guild_ready=0;players[seat].guild_site=-1
	for i in outposts.size():
		if outposts[i].owner==seat:_lose_outpost(i)

func _attack_tick(a:Dictionary):
	var order:Dictionary=a.attack
	var target=_target(order.kind,order.id)
	if target.is_empty() or target.data.hp<=0.0 or allied(a.seat,target.owner) or not _visible(a.seat,target.pos):
		a.mode="idle"
		_clear_path(a)
		return
	var spec:Dictionary=unit_spec(a.kind)
	var hall_target:bool=order.kind=="facility" and _combat_hall(target.data.kind)
	if not _free(a.pos) and _route_passages(a.seat).has(a.pos):
		# Gate is transit, not a firing/attack destination. Existing
		# current-visibility policy for a structure contact is retained.
		if a.goal==a.pos or not _free(a.goal) or a.cursor>=a.path.size() or not _route_step_allowed(a.seat,a.path[a.cursor],a.goal):
			var retreat:=_repair_path(a.seat,a.pos,_attack_land(order.kind,target,spec)) if hall_target else _search(a.pos,_attack_land(order.kind,target,spec),-1,a.seat)
			if not _keep_path(a,retreat,false):a.mode="idle";_clear_path(a);return
		_walk(a,spec.speed);return
	if hall_target:
		if not _free(a.pos):
			a.mode="idle";_clear_path(a);return
		if not _attack_in_range(order.kind,target,spec,a.pos):
			if not _attack_in_range(order.kind,target,spec,a.goal) or not _visible(a.seat,a.goal) or not _free(a.goal) or a.cursor>=a.path.size() or not _visible(a.seat,a.path[a.cursor]) or not _route_step_allowed(a.seat,a.path[a.cursor],a.goal):
				var route:=_repair_path(a.seat,a.pos,_attack_land(order.kind,target,spec))
				if not _keep_path(a,route,false):a.mode="idle";_clear_path(a);return
			_walk(a,spec.speed)
			return
	if not _attack_in_range(order.kind,target,spec,a.pos):
		if not _attack_in_range(order.kind,target,spec,a.goal) or (((order.kind=="keep" and map.profile_id=="stronghold") or _estate_farm_target(order.kind,target)) and not _free(a.goal)):
			_keep_path(a,_search(a.pos,_attack_land(order.kind,target,spec),-1,a.seat))
		_walk(a,spec.speed)
		return
	if a.cool>0.00001:return
	var counter:bool=order.kind=="unit" and (target.data.kind==COUNTER.get(a.kind,"") or (a.kind=="horse" and target.data.kind=="siege_crew"))
	var boost:float=1.9 if counter else 1.0
	var hit:float=spec.get("structure_hit",spec.hit) if order.kind in ["keep","outpost","facility"] else spec.hit
	var received:float=ARMOUR_BOW_FACTOR if armory_enabled() and order.kind=="unit" and target.data.kind=="armour" and a.kind=="bow" else 1.0
	var actual_prior_target_hp:float=float(target.data.hp)
	target.data.hp=maxf(0.0,target.data.hp-hit*boost*received)
	a.cool=spec.get("cooldown",1.0)
	# Same existing committed native game action; no visual event during approach.
	# No listener/default cost or model/save field, and no target/path/amount.
	if float(target.data.hp)<actual_prior_target_hp and infantry_visual_action_committed.has_connections():
		if a.kind in ["spear","bow"]:infantry_visual_action_committed.emit(int(a.id),ticks,"attack")
		if order.kind=="unit" and target.data.kind in ["spear","bow"]:infantry_visual_action_committed.emit(int(order.id),ticks,"hit" if target.data.hp>0. else "death")
	if a.kind=="horse" and float(target.data.hp)<actual_prior_target_hp and mounted_visual_action_committed.has_connections():
		mounted_visual_action_committed.emit(int(a.id),ticks)
	if target.data.hp>0.0:return
	if order.kind=="unit" and target.data.mode=="repair":_stop_repair(target.data)
	if order.kind=="outpost":_lose_outpost(order.id)
	elif order.kind=="keep":_lose_keep(order.id)
	elif order.kind=="facility":_destroy_house(order.id)

func _watchtower_tick():
	# Fixed local game abstraction: only completed living owned structures,
	# only currently visible hostile military. Tower does not permanently reveal
	# fog or attack workers, buildings, flags, allied units, or unseen enemies.
	# The completed physical watch contributes only its own local six-cell sight.
	for i:int in sites.size():
		var s:Dictionary=sites[i]
		if s.kind!="watchtower" or not s.done or s.hp<=0.0 or not _live(s.owner) or ticks<s.watch_ready:continue
		var target:Dictionary={}
		var best:int=WATCHTOWER_RANGE+1
		for u:Dictionary in r435_exposed_people():
			if u.hp<=0.0 or u.kind=="worker" or not _live(u.seat) or allied(s.owner,u.seat):continue
			var distance:int=map.distance(u.pos-s.pos)
			if distance>WATCHTOWER_RANGE or distance>best:continue
			if not _visible(s.owner,u.pos):continue
			if distance==best and not target.is_empty() and u.id>=target.id:continue
			best=distance;target=u
		if target.is_empty():continue
		var hit:float=WATCHTOWER_HIT*(ARMOUR_BOW_FACTOR if target.kind=="armour" else 1.0)
		var dealt:float=minf(target.hp,hit)
		target.hp=maxf(0.0,target.hp-hit)
		s.watch_ready=ticks+WATCHTOWER_INTERVAL
		if dealt>0. and target.kind in ["spear","bow"] and infantry_visual_action_committed.has_connections():infantry_visual_action_committed.emit(int(target.id),ticks,"hit" if target.hp>0. else "death")
		watchtower_fired.emit(s.owner,i,target.id,dealt)

func claim(seat:int,id:int)->bool:
	if not _can_order(seat) or id<0 or id>=outposts.size():return false
	var s:Dictionary=outposts[id]
	if s.owner>=0:return false
	var present=false
	for a in r435_exposed_people():
		if a.hp<=0.0 or a.kind=="worker" or not _live(a.seat) or map.distance(a.pos-s.pos)>4:continue
		if not allied(seat,a.seat):return false
		if a.seat==seat:present=true
	if not present or not _pay(seat,CLAIM_PRICE):return false
	s.owner=seat
	s.hp=OUTPOST_HP
	for k in s.stocks:stock[k].owner=seat
	return true

func team_flags()->Array:
	var counts=[0,0]
	for site in outposts:
		if site.owner>=0:counts[players[site.owner].team]+=1
	return counts

func _result():
	var living=[0,0]
	for player in players:
		if player.hp>0.0:living[player.team]+=1
	for team in 2:
		if living[team]==0:
			winner=1-team
			reason="keeps"
			return
	if victory_profile=="conquest":return
	var majority=floori(float(outposts.size())*0.5)+1
	var flags=team_flags()
	for team in 2:
		hold[team]=hold[team]+DT if flags[team]>=majority else 0.0
		if hold[team]>=HOLD-0.00001:
			winner=team
			reason="territory"
			return

# Optional human-specific move completion. Ordinary model default unchanged.
func _r242_finish_manual_move(_a:Dictionary)->bool:return false

func advance_ticks(count:int=1):
	# Fixed 100 ms simulation clock; callers cannot add jobs by large dt/wall jumps.
	for i in clampi(count,0,12000):
		if winner>=0:return
		ticks+=1
		time=float(ticks)*DT
		var ids=people.keys()
		_check_marches(ids)
		for id in ids:
			var a:Dictionary=people[id]
			if a.hp<=0.0 or not _live(a.seat) or not r435_actor_exposed(id):
				r_guard_advance.erase(id);continue
			if not r_guard_advance.is_empty():_guard_advance_tick(a)
			a.cool=maxf(0.0,a.cool-DT)
			match a.mode:
				"move":
					var speed:float=WORKER_SPEED if a.kind=="worker" else unit_spec(a.kind).speed
					var march:Dictionary=a.get("march",{})
					if not march.is_empty():
						if march.valid:speed=a.march_speed
						else:_detach_march(a)
					if _walk(a,speed):
						if not _r242_finish_manual_move(a):a.mode="idle"
						a.erase("march")
						a.erase("march_speed")
				"gather":_work_gather(a)
				"build":_work_build(a)
				"repair":_repair_tick(a)
				"depot_build":_forward_builder_tick(a)
				"attack":_attack_tick(a)
				"house_lost_delivery":
					if _walk(a,WORKER_SPEED) and a.pos==players[a.seat].entry:
						_deposit_cargo(a);a.mode="idle"
		_hire_tick()
		_guild_tick()
		_train_tick()
		if market_enabled():_market_tick()
		if charter_enabled():_charter_tick()
		if watchtower_enabled():_watchtower_tick()
		if forward_depot_enabled():_forward_depot_tick()
		_result()

# Explicit read-only barracks preview. Original paid API above unchanged.
# No live blockers, BFS scratch, actor, bank, save, or model field is written.
func _preview_barracks_free(p:Vector2i,extra:Dictionary)->bool:
	return map.can_walk(p) and not blockers.has(p) and not extra.has(p)

func _preview_barracks_path_exists(start:Vector2i,candidates:Array,extra:Dictionary)->bool:
	var goals:Dictionary={}
	for p:Vector2i in candidates:
		if _preview_barracks_free(p,extra):goals[p]=true
	if goals.is_empty():return false
	if goals.has(start):return true
	var seen:Dictionary={start:true}
	var q:Array[Vector2i]=[start]
	var i:=0
	var dirs:Array=Layout.HEX_DIRS if map.hex else Layout.SQUARE_DIRS
	while i<q.size():
		var at:Vector2i=q[i];i+=1
		for d:Vector2i in dirs:
			var land:=at+d
			if seen.has(land) or not _preview_barracks_free(land,extra):continue
			seen[land]=true
			if goals.has(land):return true
			q.append(land)
	return false

func _preview_barracks_routes_survive(origin:Vector2i,seat:int,extra:Dictionary)->bool:
	# One flood over real occupied cells. Require all home entries, remaining
	# live resource approaches and neutral objectives to stay connected.
	var seen:=_physical_reachable(origin,extra)
	for player in players:
		if player.hp>0.0 and not seen.has(player.entry):return false
	for flag in outposts:
		if not seen.has(flag.pos):return false
	for pile in stock:
		if pile.left<=0:continue
		if pile.source>=0:
			# A foundation may not cut public routes to a visible, active bounty.
			# Ignore unseen bounties here so rules can't probe their depletion.
			if seat>=0 and _visible(seat,pile.pos) and not seen.has(pile.pos):return false
			continue
		if pile.owner<0 or not _live(pile.owner):continue
		if estate_enabled() and pile.has("farm_site"):
			if site_contact("farm",pile.pos).filter(func(cell):return seen.has(cell)).size()<farm_capacity():return false
		elif realm_forestry_enabled() and pile.has("woodlot_site"):
			# Only actual currently known own/team plantings add a constraint;
			# never reveal a hidden hostile plantation through approval.
			if seat>=0 and allied(seat,pile.owner) and _visible(seat,pile.pos) and not site_contact("woodlot",pile.pos).any(func(c):return seen.has(c)):return false
		elif not map.area(pile.pos,3).any(func(cell):return seen.has(cell)):return false
	if realm_forestry_enabled() and seat>=0:
		for s:Dictionary in sites:
			if s.kind=="woodlot" and s.hp>0.0 and allied(seat,s.owner) and _visible(seat,s.pos):
				if not site_contact("woodlot",s.pos).any(func(c):return seen.has(c)):return false
	return true


func preview_open_barracks(seat:int,worker:int,center:Vector2i)->bool:
	# Exact non-pad 4-player square stronghold/spacious barracks only.
	# Native paid route remains final judge; return generic bool only.
	if players.size()!=4 or map.hex or map.profile_id not in ["spacious","stronghold"] or production_halls_enabled():return false
	var a:Dictionary=_actor(seat,worker,true)
	if a.is_empty() or a.mode=="build" or _building_spec("barracks").is_empty() or not _visible(seat,center):return false
	if center in map.seats[seat].yards:return false
	var footprint:=site_footprint("barracks",center)
	for cell:Vector2i in footprint:
		if not _visible(seat,cell):return false
	if footprint.any(func(c):return map.artery_cells.has(c)):return false
	for i in outposts.size():
		var flag:Dictionary=outposts[i]
		if map.distance(center-flag.pos)>map.yard_radius+2:continue
		if i==0 or not _visible(seat,flag.pos) or flag.owner!=seat or _flag_contested(i):return false
		if footprint.any(func(c):return map.distance(c-flag.pos)<=1):return false
	for player in players:
		if map.distance(center-player.entry)>map.yard_radius+1:continue
		if player.seat!=seat or not _clears_home_drive(player,footprint):return false
	var extra:Dictionary={}
	for p:Vector2i in footprint:
		if not _free(p) or live_flag_stock_at(p):return false
		extra[p]=true
	for b in r435_exposed_people():
		if b.hp>0.0 and b.pos in footprint:return false
	if not _preview_barracks_routes_survive(players[seat].entry,seat,extra):return false
	var start:Vector2i=a.pos
	if a.cargo>0:
		start=_deposit_target(a)
		if not _preview_barracks_path_exists(a.pos,[start],extra):return false
	if not _preview_barracks_path_exists(start,site_contact("barracks",center),extra):return false
	var cost:Array=_building_spec("barracks").cost
	for i in 3:
		if players[seat].bank[i]<cost[i]:return false
	return true
