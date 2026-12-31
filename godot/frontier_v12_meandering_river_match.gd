extends "res://frontier_v10_regional_match.gd"
## Distinct private typed model. No old setup/codec or product menu altered.
const Plains=preload("res://frontier_v10_regional_match.gd")
const River2=preload("res://frontier_v12_meandering_river_geometry_lab.gd")
const River46=preload("res://frontier_v12_meandering_river_geometry_lab.gd")
const RIVER_MODEL_PROFILE="v12_meandering_river_model_lab_v1"
const RIVER_MODEL_IDS={2:"v12_meandering_river_model_2p_lab_v1",4:"v12_meandering_river_model_4p_lab_v1",6:"v12_meandering_river_model_6p_lab_v1"}
const RIVER_MAP_IDS={2:"v12_meandering_river_2p_geometry_lab_v2",4:"v12_meandering_river_4p_geometry_lab_v2",6:"v12_meandering_river_6p_geometry_lab_v2"}
const RIVER_LANDSCAPE="meandering_river_lab_v2"
var river_ready:=false
var river_bootstrap_sha:=""
var river_fields_plan:Array=[]
var river_initial_source_exact:=false
func exact_river_map()->bool:
	return map!=null and map.get_script()==(River2 if map.player_count==2 else River46) and map.mirror_layout_id==RIVER_MAP_IDS.get(map.player_count,"") and map.landscape_profile==RIVER_LANDSCAPE
func _cell_rows(cells:Dictionary)->Array:
	var points:Array=cells.keys()
	points.sort_custom(func(a:Vector2i,b:Vector2i):return a.x<b.x if a.x!=b.x else a.y<b.y)
	var rows:Array=[]
	for p:Vector2i in points:rows.append([p.x,p.y])
	return rows
func river_fingerprint()->String:
	if not exact_river_map():return ""
	var roads:Array=[]
	for row:Array in map.artery_paths:
		var lanes:Array=[]
		for lane:Array in row:
			var points:Array=[]
			for p:Vector2i in lane:points.append([p.x,p.y])
			lanes.append(points)
		roads.append(lanes)
	return JSON.stringify({"layout":map.mirror_layout_id,"static":map.static_solid.hex_encode().sha256_text(),"river":_cell_rows(map.river_surface),"water":_cell_rows(map.river_blocked),"decks":_cell_rows(map.bridge_cells),"dry":_cell_rows(map.dry_island),"roads":roads,"reserve":_cell_rows(map.artery_cells)}).sha256_text()
func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
	if not RIVER_MODEL_IDS.has(count) or requested_layout_identity!=RIVER_MODEL_IDS[count] or requested_development!=RIVER_MODEL_PROFILE or profile!="grand_estates_realm" or map_profile!="stronghold" or resource_profile!="belt" or landscape_profile!=RIVER_LANDSCAPE or requested_settlement!=VALLEY_COMPACT_HALL_COMBAT or map_pattern!=0:return false
	river_ready=false;river_bootstrap_sha="";river_initial_source_exact=false;river_fields_plan.clear()
	open_ready=false;open_identity="";open_failure=""
	roster_ready=false;roster_identity="";roster_plan.clear();roster_failure="";_roster_used.clear()
	storehouse_scope=false;doctrine_scope=false;fortified_scope=false
	satellite_ready=false;satellite_layout_identity="";satellite_fields.clear()
	_doctrine_initializing=false;_fortified_initializing=false
	# Actual fresh, unplayed public Plains blueprint. No prior save/user
	# data or live hidden-state input. It is a separate model discarded
	# after independent fresh allocation, not a mutated existing game.
	var blueprint:=Plains.new()
	if not blueprint.setup(count,profile,map_profile,resource_profile,"plain",requested_settlement,0,Plains.OPEN_MODEL_PROFILE,Plains.OPEN_MODEL_IDS[count]):open_failure="exact independent Plains blueprint "+blueprint.open_failure;return false
	var candidate=(River2.new() if count==2 else River46.new())
	if not candidate.from_exact_regional_model(blueprint):open_failure="exact qualified river geometry "+candidate.failure;return false
	map=candidate;river_bootstrap_sha=river_fingerprint()
	if river_bootstrap_sha.is_empty():open_failure="river identity";return false
	# Exact actual nine-role plan already produced by the existing Plains
	# planner. New independent model starts each real actor at its original
	# legal contact cell, verified against actual fresh River map below.
	roster_plan=blueprint.roster_plan.duplicate(true)
	for i:int in count:_roster_used.append(0)
	for sid:int in blueprint.satellite_fields:
		river_fields_plan.append({"id":sid,"record":blueprint.satellite_fields[sid].duplicate(true),"stock":blueprint.stock[sid].duplicate(true)})
	_roster_boot=true;_doctrine_initializing=true
	var ok:=_allocate_openlands(count,profile,requested_settlement,requested_development)
	_doctrine_initializing=false;_roster_boot=false
	if not ok or not roster_failure.is_empty() or roster_plan.is_empty() or not _roster_used.all(func(v):return v==9):open_failure="actual independent River allocation "+roster_failure;return false
	for p:Dictionary in players:
		for i:int in p.worker_ids.size():
			var a:Dictionary=people[p.worker_ids[i]]
			if a.mode!="gather" or a.job!=p.stocks[Roster.JOBS[i]] or not map.can_walk(a.pos):open_failure="actual ordinary opening job/position";return false
	role_masks["storehouse"]=_storehouse_mask()
	if not _attach_river_fields():return false
	# Compare complete actual opening identities, worker routes and funds;
	# river collision/reservations intentionally differ only outside home.
	if players!=blueprint.players or people!=blueprint.people or stock!=blueprint.stock or outposts!=blueprint.outposts or home_survey!=blueprint.home_survey or satellite_fields!=blueprint.satellite_fields:
		open_failure="actual opening Plains/River gameplay identities drift";return false
	river_initial_source_exact=true
	storehouse_scope=true;doctrine_scope=true;fortified_scope=true
	open_identity=requested_layout_identity;roster_identity=requested_layout_identity
	satellite_layout_identity=open_identity+"-fields";satellite_ready=true
	roster_ready=true;open_ready=true;river_ready=true;deployment_dirty=true
	for seat in count:
		if not _open_routes_survive(players[seat].entry,seat):open_failure="actual River stock and home route guard";river_ready=false;return false
	return roster_enabled()
func _attach_river_fields()->bool:
	if river_fields_plan.size()!=5*players.size():open_failure="river stock plan count";return false
	for row:Dictionary in river_fields_plan:
		var f:Dictionary=row.record
		var node:=_create_stock(f.center,f.kind,f.amount,-1,f.proposed_outer_flag)
		if node!=row.id or stock[node]!=row.stock:open_failure="actual river stock id/amount";return false
		var mask:Array=map.area(f.center,f.radius)
		# Geometry already included the exact one real satellite footprint;
		# do not add a second cover, resource or duplicate collision.
		if map.stock_mask.get(f.center,[])!=mask:open_failure="river physical stock mask";return false
		for q:Vector2i in mask:
			var i:int=map.index(q)
			if map.stock_cover.get(i,0)!=1 or map.static_solid[i]!=0 or map.solid[i]!=1:open_failure="river stock coverage";return false
		outposts[f.proposed_outer_flag].stocks.append(node)
		flag_stock_cells[f.center]=node
		satellite_fields[node]=f
	return true
func openlands_enabled()->bool:
	return river_ready and river_initial_source_exact and open_ready and RIVER_MODEL_IDS.get(players.size(),"")==open_identity and exact_river_map() and development_profile==RIVER_MODEL_PROFILE and economy_profile=="grand_estates_realm" and victory_profile=="conquest" and map.profile_id=="stronghold" and map.resource_profile=="belt" and map.resource_pattern==0 and valley_compact_hall_combat_enabled() and not river_bootstrap_sha.is_empty()
