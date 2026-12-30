extends SceneTree
## Isolated native source audit, never included in a shipped scene or PCK.
const Timber=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const FoodAccess=preload("res://frontier_v35_civic_crossroads_food_access_match.gd")
const CELL:=0.85
var result=[]
var failed=[]
func _initialize():call_deferred("run")
func coord(p:Vector2i)->Array:return [p.x,p.y]
func model_for(n:int):
	var Script=FoodAccess if n==6 else Timber
	var g=Script.new()
	if not g.setup(n,"grand_estates_realm","stronghold","belt","plain",Script.VALLEY_COMPACT_HALL_COMBAT,0,Script.OPEN_MODEL_PROFILE,Script.OPEN_MODEL_IDS[n]):
		failed.append({"count":n,"reason":g.open_failure});return null
	return g
func best_steps(g,dist:PackedInt32Array,points:Array)->int:
	var best:=2147483647
	for c:Vector2i in points:
		if not g._free(c):continue
		var v:int=dist[g.map.index(c)]
		if v>=0:best=mini(best,v)
	return -1 if best==2147483647 else best
func candidate_centers(g,seat:int,kind:String)->Array[Vector2i]:
	# Static necessary filters for build_open. Does NOT certify global route,
	# worker cargo/path, cost, age, cap, or simultaneous placements.
	var rows:Array[Vector2i]=[]
	var p:Dictionary=g.players[seat]
	var occupied:Dictionary={}
	for a:Dictionary in g.people.values():
		if a.hp>0.0:occupied[a.pos]=true
	for c:Vector2i in g.home_survey[seat]:
		if not g._free(c) or not g._visible(seat,c):continue
		if c in g.map.seats[seat].yards:continue # genuine open ground, not suggested pads
		if g.outposts.any(func(f):return g.map.distance(c-f.pos)<=g.map.yard_radius+2):continue
		var mask:Array=g.site_footprint(kind,c)
		if mask.any(func(q):return not g.home_survey[seat].has(q) or not g._visible(seat,q) or not g._free(q) or g.live_flag_stock_at(q) or occupied.has(q) or g.map.artery_cells.has(q)):continue
		var blocked:=false
		for player:Dictionary in g.players:
			if g.map.distance(c-player.entry)>g.map.yard_radius+1:continue
			if player.seat!=seat or not g._clears_home_drive(player,mask):blocked=true;break
		if blocked:continue
		if not g.site_contact(kind,c).any(func(q):return g._free(q)):continue
		rows.append(c)
	return rows
func summarize_candidates(g,seat:int,kind:String)->Dictionary:
	var rows:=candidate_centers(g,seat,kind);var e:Vector2i=g.players[seat].entry
	var near:=0;var mid:=0;var far:=0;var farthest:=0
	for c:Vector2i in rows:
		var d:int=g.map.distance(c-e);farthest=maxi(farthest,d)
		if d<10:near+=1
		elif d<20:mid+=1
		else:far+=1
	return {"footprint_cells":g.role_masks[kind].size(),"candidate_count":rows.size(),"near_0_9_steps":near,"mid_10_19_steps":mid,"far_20_plus_steps":far,"farthest_radial_steps":farthest}
func metrics(g,p:Dictionary)->Dictionary:
	var d:PackedInt32Array=g.map.distances_from(p.entry)
	var reachable:int=g.map.spacious_reach(p.entry,g.map.district_cells[p.seat]).size()
	var free:=0
	for c:Vector2i in g.home_survey[p.seat]:
		if g._free(c):free+=1
	var cell_area:float=CELL*CELL*(sqrt(3.)/2. if g.map.hex else 1.)
	var amounts:=[0,0,0];var contacts:Array=[[],[],[]]
	for id:int in p.stocks:
		var s:Dictionary=g.stock[id];amounts[s.kind]+=s.left
		contacts[s.kind].append(best_steps(g,d,g.map.area(s.pos,3)))
	for values:Array in contacts:values.sort()
	var friends:Array=[];var enemies:Array=[];var enemy_entry:Array=[];var peer_steps:Array=[]
	for q:Dictionary in g.players:
		if p.seat==q.seat:continue
		var distance:int=best_steps(g,d,g.civic_keep_exterior(q.seat));var entry:int=d[g.map.index(q.entry)]
		peer_steps.append({"seat":q.seat,"team":q.team,"role":q.role,"keep_contact_steps":distance,"entry_steps":entry,"keep_contact_path_m":snappedf(distance*CELL,.01),"entry_path_m":snappedf(entry*CELL,.01)})
		if g.allied(p.seat,q.seat):friends.append(distance)
		else:enemies.append(distance);enemy_entry.append(entry)
	friends.sort();enemies.sort();enemy_entry.sort()
	var flag_paths:Array=[]
	for f:Dictionary in g.outposts:flag_paths.append(d[g.map.index(f.pos)])
	var wide:Array=[]
	for lane:Array in g.map.artery_paths[p.seat]:
		wide.append({"steps":lane.size()-1,"full_width_three":lane.all(func(c):return g.map.area(c,1).all(func(q):return g._free(q)))})
	var candidates:Dictionary={}
	for kind:String in ["housing","barracks","stable","farm","market","watchtower","woodlot","siege_workshop"]:
		if g.role_masks.has(kind):candidates[kind]=summarize_candidates(g,p.seat,kind)
	var stock_cells:=0
	for id:int in p.stocks:stock_cells+=g.map.stock_mask[g.stock[id].pos].size()
	return {"seat":p.seat,"team":p.team,"role":p.role,"entry":coord(p.entry),"keep":coord(p.keep),"bank":p.bank.duplicate(),"stock_amounts_food_wood_iron":amounts,"stock_contact_steps":contacts,"stock_footprint_cells":stock_cells,"worker_count":p.worker_ids.size(),"troop_count":p.troop_ids.size(),"district_cells":g.home_survey[p.seat].size(),"free_district_cells":free,"reachable_district_cells":reachable,"reachable_district_area_m2":snappedf(reachable*cell_area,.01),"ally_keep_contact_steps":friends,"enemy_keep_contact_steps":enemies,"enemy_entry_steps":enemy_entry,"peer_steps":peer_steps,"flag_steps":flag_paths,"routes":wide,"placements_static_candidates":candidates}
func exercise_open_housing(g)->Dictionary:
	# Actual native paid open-ground reservations (not completion) only on
	# isolated seat0 native model. No altered resources, ticks or masks.
	var p:Dictionary=g.players[0];var entry:Vector2i=p.entry;var attempts:Array=[]
	for band:Array in [[12,19],[20,99]]:
		var options:Array[Vector2i]=candidate_centers(g,0,"housing").filter(func(c):var d:int=g.map.distance(c-entry);return d>=band[0] and d<=band[1])
		options.sort_custom(func(a,b):var da:int=g.map.distance(a-entry);var db:int=g.map.distance(b-entry);return da>db if da!=db else (a.x<b.x if a.x!=b.x else a.y<b.y))
		if options.is_empty():attempts.append({"band":band,"no_static_candidate":true});continue
		var worker:int=p.worker_ids[attempts.size()]
		var before:Array=p.bank.duplicate();var n:int=g.sites.size()
		var c:Vector2i=options[0]
		var ok:bool=g.build_open(0,worker,"housing",c)
		var mask:Array=g.site_footprint("housing",c)
		var row:Dictionary={"band":band,"cell":coord(c),"radial_steps":g.map.distance(c-entry),"bank_before":before,"bank_after":p.bank.duplicate(),"native_paid_reservation":ok,"new_site":g.sites.size()==n+1,"native_blockers":mask.filter(func(q):return g.blockers.has(q)).size(),"mask_cells":mask.size(),"worker_mode":g.people[worker].mode}
		if ok:row["cost_delta"]=[before[0]-p.bank[0],before[1]-p.bank[1],before[2]-p.bank[2]]
		attempts.append(row)
	return {"scope":"isolated actual paid native housing reservations at most one attempt per band; no completion or simultaneous multi-role qualification","attempts":attempts}
func run():
	for n:int in [2,4,6]:
		var begun:=Time.get_ticks_msec();var g=model_for(n)
		if g==null:continue
		print("R43_SETUP ",n," ",Time.get_ticks_msec()-begun,"ms ",g.open_identity)
		var rows:Array=[]
		for p:Dictionary in g.players:
			rows.append(metrics(g,p))
		var flags:Array=[]
		for f:Dictionary in g.outposts:
			var amount:=[0,0,0]
			for id:int in f.stocks:amount[g.stock[id].kind]+=g.stock[id].left
			flags.append({"pos":coord(f.pos),"amounts_food_wood_iron":amount})
		var walkable:=0;var interior:=0
		for y:int in range(-g.map.radius+1,g.map.radius):
			for x:int in range(-g.map.radius+1,g.map.radius):
				var c:=Vector2i(x,y)
				if g.map.distance(c)>=g.map.radius:continue
				interior+=1
				if g._free(c):walkable+=1
		var q:Dictionary={"count":n,"model_identity":g.open_identity,"geometry_identity":g.map.mirror_layout_id,"width":g.map.width,"radius":g.map.radius,"base_ring":g.map.base_ring,"keep_radius":g.map.keep_radius,"cell_m":CELL,"hex":g.map.hex,"interior_cells":interior,"walkable_cells":walkable,"walkable_percent":snappedf(100.*walkable/interior,.01),"satellites":g.satellite_fields.size(),"seat_metrics":rows,"neutral_flags":flags,"home_open_housing":exercise_open_housing(g)}
		result.append(q);print("R43_AUDIT_DONE ",n," ",Time.get_ticks_msec()-begun,"ms")
	print("R43_MAP_LAYOUT_AUDIT ",JSON.stringify({"scope":"copied native source exact typed model setup, actual static paths/cells and paid reservation probes; not active PCK or live browser; 2P V17 source-only not public","models":result,"failures":failed}))
	quit(0 if failed.is_empty() else 1)
