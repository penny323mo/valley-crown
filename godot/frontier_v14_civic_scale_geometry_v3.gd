extends "res://frontier_map_layout.gd"
## R105 independent typed civic-scale geometry-only candidate. No runtime model/codec/route binding.
## Never accepted by old models/codec; no economy or render changes.
const OPENLANDS_IDS:={2:"v14_civic_scale_2p_geometry_v2",4:"v14_civic_scale_4p_geometry_v2",6:"v14_civic_scale_6p_geometry_v3_gate_relief"}
const REAR_WOOD_BELTS:={2:[Vector2i(18,-17),Vector2i(18,-6),Vector2i(18,6),Vector2i(18,17)],4:[Vector2i(21,-18),Vector2i(21,-6),Vector2i(21,6),Vector2i(21,18)],6:[Vector2i(34,-16),Vector2i(31,-5),Vector2i(26,5),Vector2i(18,16)]}
var civic_keep_cells:Array=[]
const OPENLANDS_SPEC:={2:[false,98,64,16,3],4:[false,128,72,20,3],6:[true,168,90,24,4]}

func valley_square_team_layout()->bool:
	return player_count==4 and mirror_layout_id==OPENLANDS_IDS[4] and profile_id=="stronghold" and resource_profile=="belt" and resource_pattern==0 and landscape_profile=="plain"
func valley_hex_team_layout()->bool:
	return player_count==6 and mirror_layout_id==OPENLANDS_IDS[6] and profile_id=="stronghold" and resource_profile=="belt" and resource_pattern==0 and landscape_profile=="plain"

func setup(count:int,requested_profile:String="compact",requested_resources:String="classic",requested_landscape:String="plain",requested_pattern:int=0,requested_layout_identity:String=LEGACY_LAYOUT)->bool:
	if not OPENLANDS_IDS.has(count) or requested_layout_identity!=OPENLANDS_IDS[count] or requested_profile!="stronghold" or requested_resources!="belt" or requested_landscape!="plain" or requested_pattern!=0:return false
	mirror_layout_id=requested_layout_identity
	resource_profile=requested_resources
	resource_pattern=requested_pattern
	landscape_profile=requested_landscape;pond_cells.clear();pond_centers.clear();highland_cells.clear()
	profile_id=requested_profile
	keep_radius=4
	keep_entry_offset=5 if count==6 else 6
	civic_keep_cells.clear()
	district_cells.clear();artery_paths.clear();artery_cells.clear();geometry_error=""
	player_count=count
	var spec:Array=OPENLANDS_SPEC[count]
	hex=spec[0]
	radius=spec[1]
	base_ring=spec[2]
	inner_ring=spec[3]
	yard_radius=spec[4]
	# Leave two wider shoulders where independent foundations can narrow the main road.
	central_gate_half_width=6 if profile_id in ["spacious","stronghold"] or count in [4,6] else 4
	width=2*radius+1
	seats.clear()
	neutral.clear()
	solid.resize(width*width)
	solid.fill(0)
	stock_mask.clear()
	stock_cover.clear()
	reclaimed.clear()
	for y in range(-radius,radius+1):
		for x in range(-radius,radius+1):
			var p=Vector2i(x,y)
			var radial=distance(p)
			if radial>radius-1:
				solid[index(p)]=1
				continue
			var gate=mini(absi(x),absi(y))
			if hex:gate=mini(gate,absi(x+y))
			if absi(radial-inner_ring)<=2 and gate>central_gate_half_width:solid[index(p)]=1
			# Highland sectors enlarge the real central ring into thick rocky
			# ridges with the same rotationally symmetric broad traversable gates.
			# Core and all four/six radial passes stay clear on every seat.
			if landscape_profile=="highlands" and ((absi(radial-inner_ring)<=2 and gate>central_gate_half_width) or (radial>=inner_ring-5 and radial<=inner_ring+(4 if count==2 else 5) and gate>central_gate_half_width+2)):
				solid[index(p)]=1
				highland_cells[p]=true
			# River variant only: actual blocked banks become a shallow circular
			# river with wide radial fords. A broader outer shelf is kept off
			# the safe gates, preserving dry corridors.
			if landscape_profile=="river" and (absi(radial-inner_ring)<=2 and gate>central_gate_half_width or absi(radial-inner_ring)==3 and gate>central_gate_half_width+1):
				solid[index(p)]=1
				pond_cells[p]=-1
	for i in count:
		var turns=seat_turns(i)
		var keep=rotate(Vector2i(base_ring,0),turns)
		var entry=rotate(Vector2i(base_ring-keep_entry_offset,0),turns)
		var yards:Array[Vector2i]=[]
		var resources:Array=[]
		for offset in (HEX_PADS if hex else SQUARE_PADS):
			yards.append(keep+seat_local(offset,i))
		for row in PILES:
			var offset:Vector2i=row[0]
			if landscape_profile=="woodlands":
				offset.x+=-2 if offset.x<0 else 2
				if row[1]!=1:offset.y+=-1 if offset.y<0 else 1
			# Keep both stocks and all yards; open one axial tile at the 4-seat inside choke.
			if count==4 and row[0]==Vector2i(-16,0):offset.x-=1
			offset=VALLEY_STOCKS_2[resources.size()] if count==2 else pattern_offset(offset,int(row[1]))
			if valley_square_team_layout():offset=VALLEY_STOCKS_4[resources.size()]
			if valley_hex_team_layout():offset=VALLEY_STOCKS_6[resources.size()]
			var target=keep+seat_local(offset,i)
			resources.append({"cell":target,"kind":row[1],"amount":row[2]})
			# Keep the pine grove buffer unchanged. Food and iron clusters use
			# the central one-cell ring, matching their smaller ground footprint.
			# Keep the 6-seat inner iron outcrop's existing route screen:
			# trimming it cuts a cell from both adjacent seat-to-seat approaches.
			var tight:bool=count in [4,6] and row[1]!=1
			if count==6 and row[0]==Vector2i(-16,10):tight=false
			var stock_radius:=1 if tight else 2
			stock_mask[target]=area(target,stock_radius)
		if resource_profile=="belt":
			for row:Dictionary in resources:
				row.amount=[330,140,120][row.kind]
			# Five-cell pitch: no overlapping radius-two timber footprints.
			for local:Vector2i in [Vector2i(-16,-5),Vector2i(-16,5),Vector2i(16,-5),Vector2i(16,5)]:
				if landscape_profile=="woodlands":local.x+=-2 if local.x<0 else 2
				local=VALLEY_STOCKS_2[resources.size()] if count==2 else pattern_offset(local,1)
				if valley_square_team_layout():local=VALLEY_STOCKS_4[resources.size()]
				if valley_hex_team_layout():local=VALLEY_STOCKS_6[resources.size()]
				# Preserve the first six opening stocks exactly; only later independent timber belts are moved behind the keep.
				local=REAR_WOOD_BELTS[count][resources.size()-6]
				var target:Vector2i=keep+seat_local(local,i)
				resources.append({"cell":target,"kind":1,"amount":140})
				stock_mask[target]=area(target,2)
		# Hex new typed only: physically retain original width3 gate's one
		# outer-ring clearance cell. No hidden collider or decorative prop
		# there. Future new typed model/view MUST use this exact mask for
		# occupied geometry, target and placement; old radial authority is
		# intentionally not accepted for this new identity.
		var mask:=area(keep,keep_radius)
		if count==6:
			var gate_clear:=area(entry,1)
			mask=mask.filter(func(c):return not c in gate_clear)
			if mask.size()!=60 or mask.any(func(c):return distance(c-keep)<=3 and c in gate_clear):geometry_error="exact one-cell axial front gate relief failed";return false
		civic_keep_cells.append(mask)
		for p:Vector2i in mask:solid[index(p)]=1
		seats.append({"keep":keep,"entry":entry,"yards":yards,"resources":resources})
	if landscape_profile=="ponds" and not _make_balanced_ponds():geometry_error="no symmetric physical pond layout";return false
	if landscape_profile=="river" and not _index_river_components():geometry_error="invalid river components";return false
	static_solid=solid.duplicate()
	for center in stock_mask:
		for tile in stock_mask[center]:
			var i:=index(tile)
			stock_cover[i]=int(stock_cover.get(i,0))+1
			solid[i]=1
	neutral.append(Vector2i.ZERO)
	if count==2:
		neutral.append(Vector2i(0,inner_ring+7))
		neutral.append(Vector2i(0,-inner_ring-7))
	else:
		for i in count:
			var sum:Vector2i=seats[i].keep+seats[(i+1)%count].keep
			@warning_ignore("integer_division")
			var midpoint=Vector2i(sum.x/2,sum.y/2)
			neutral.append(midpoint)
	var default_teams=contiguous_assignment()
	for i in player_count:
		seats[i]["team"]=default_teams[i]
		seats[i]["role"]=role_for_seat(default_teams,i)
	if profile_id in ["spacious","stronghold"] and not regional_geometry():return false
	if count==2:
		if not _valley_static_valid():geometry_error="openlands actual local geometry rejected";return false
	elif count==4:
		if not _valley_square_static_valid():geometry_error="openlands actual local geometry rejected";return false
	else:
		if not _valley_hex_static_valid():geometry_error="openlands actual local geometry rejected";return false
	return true

func regional_geometry()->bool:
	var canonical:Array[Vector2i]=[]
	# Broad connected superellipse in physical coordinates, equivalent
	# shape for square and axial hex maps. Includes original home core.
	for y in range(-44,45):
		for x in range(-44,45):
			var local:=Vector2i(x,y)
			var w:=world_position(local,1.)
			if pow(absf(w.x)/32.,4.)+pow(absf(w.y)/24.,4.)>1.0 and pow(absf(x)/22.,4.)+pow(absf(y)/14.,4.)>1.0:continue
			var valid:=true
			for seat in player_count:
				if not spacious_sector(seat,seats[seat].keep+seat_local(local,seat)):valid=false;break
			if valid:canonical.append(local)
	for seat in player_count:
		var district:Dictionary={}
		for c in canonical:district[seats[seat].keep+seat_local(c,seat)]=true
		var reached:=spacious_reach(seats[seat].entry,district)
		for c in district.keys():
			if can_walk(c) and not reached.has(c):
				geometry_error="regional free land disconnected";return false
		if not district.has(seats[seat].entry):
			geometry_error="entry not connected to home district";return false
		district_cells.append(district)
	var cache:Dictionary={}
	for seat in player_count:
		var entry:Vector2i=seats[seat].entry
		var turn:=seat_turns(seat)
		var main:=_valley_hex_main(entry,turn,cache) if valley_hex_team_layout() else spacious_path(entry,Vector2i.ZERO,turn,{},cache,true)
		if main.is_empty():geometry_error="no width3 central route";return false
		var forbidden:Dictionary={}
		for point in main:
			if distance(point-entry)<=3:continue
			for c in area(point,2):
				if distance(c-entry)>3:forbidden[c]=true
		# 2-player outer flags N/S, choose same rotated equivalent
		# clockwise branch per side; 4/6 neutral order already mirrored.
		var outer:Vector2i=neutral[posmod(seat-1,player_count)+1 if mirrored_local_seat(seat) else seat+1]
		var flank:=spacious_path(entry,outer,turn,forbidden,cache)
		if flank.is_empty():geometry_error="no independent width3 outer route";return false
		artery_paths.append([main,flank])
		for points in [main,flank]:
			for point in points:
				for c in area(point,1):artery_cells[c]=true
	if not spacious_fit_yards():geometry_error="no six legal mirrored plot masks";return false
	return true


# New typed layout only: preserve actual finite stock servicing corridors
# when selecting six legal independent suggested plots. These are NOT new
# blockers, artery cells, restrictions on open placement, resource moves,
# grants, or gameplay routes. They simply choose better static suggested
# pad locations so all ten real stock contacts remain short after six
# full reservations. Use actual BFS and exact rotational symmetry.
var civic_stock_service_cells:Dictionary={}
func civic_stock_service_plan()->bool:
	civic_stock_service_cells.clear()
	var home:Dictionary=seats[0];var domain:Dictionary=district_cells[0];var start:Vector2i=home.entry
	if not domain.has(start) or not can_walk(start):return false
	var queue:Array[Vector2i]=[start];var prev:Dictionary={start:start};var depth:Dictionary={start:0};var cursor:=0;var dirs:Array=HEX_DIRS if hex else SQUARE_DIRS
	while cursor<queue.size():
		var p:Vector2i=queue[cursor];cursor+=1
		for d:Vector2i in dirs:
			var q:Vector2i=p+seat_local(d,0)
			if prev.has(q) or not domain.has(q) or not can_walk(q):continue
			prev[q]=p;depth[q]=int(depth[p])+1;queue.append(q)
	for row:Dictionary in home.resources:
		var best:=Vector2i.ZERO;var best_distance:=2147483647;var chosen:=false
		for c:Vector2i in area(row.cell,3):
			if not depth.has(c):continue
			var d:int=depth[c]
			if not chosen or d<best_distance:
				chosen=true;best=c;best_distance=d
			elif d==best_distance:
				var p:=seat_local(c-home.keep,0);var q:=seat_local(best-home.keep,0)
				if p.x<q.x or (p.x==q.x and p.y<q.y):best=c
		if not chosen:return false
		var at:=best
		while true:
			# seat_local(...,0) is exact self-inverse (identity for duel,
			# canonical mirror reflection in square/axial multi-seat maps).
			var local:=seat_local(at-home.keep,0);civic_stock_service_cells[local]=true
			if at==start:break
			at=prev[at]
	# Fail closed: actual canonical service cells must rotate into every
	# seat's exact walkable district, without cutting a stock/keep/terrain.
	for local:Vector2i in civic_stock_service_cells:
		for seat:int in player_count:
			var c:Vector2i=seats[seat].keep+seat_local(local,seat)
			if not district_cells[seat].has(c) or not can_walk(c):return false
	return true
func civic_pad_clear(local:Vector2i)->bool:
	if not spacious_pad_clear(local):return false
	return not area(local,yard_radius).any(func(c):return civic_stock_service_cells.has(c))
func spacious_fit_yards()->bool:
	if not civic_stock_service_plan():geometry_error="civic canonical finite stock service routes unavailable";return false
	var original:Array=HEX_PADS if hex else SQUARE_PADS
	var sets:Array=[]
	for i:int in original.size():
		var opts:Array=area(original[i],16).filter(func(c):return civic_pad_clear(c))
		opts.sort_custom(func(a,b):
			var da:=distance(a-original[i]);var db:=distance(b-original[i])
			if da!=db:return da<db
			var wa:=world_position(a-original[i],1.).length_squared();var wb:=world_position(b-original[i],1.).length_squared()
			if not is_equal_approx(wa,wb):return wa<wb
			return a.x<b.x if a.x!=b.x else a.y<b.y)
		if opts.is_empty():geometry_error="civic service preserving plot options absent";return false
		sets.append(opts)
	var order:Array=range(original.size())
	order.sort_custom(func(a,b):return sets[a].size()<sets[b].size() if sets[a].size()!=sets[b].size() else a<b)
	var chosen:Array=[];chosen.resize(6);chosen.fill(null)
	if not spacious_pad_search(order,sets,chosen,0,[50000]):geometry_error="civic service preserving six exact masks not found";return false
	for seat:int in player_count:
		var rows:Array[Vector2i]=[]
		for offset:Vector2i in chosen:rows.append(seats[seat].keep+seat_local(offset,seat))
		seats[seat].yards=rows
	return true
