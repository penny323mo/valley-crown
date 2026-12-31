extends "res://frontier_map_layout.gd"
## Independent R077 High Marches six-player geometry candidate. No existing route or save acceptance.
## Never accepted by old models/codec; no economy or render changes.
const OPENLANDS_IDS:={6:"v13_high_marches_6p_geometry_v2"}
const REAR_WOOD_BELTS:={6:[Vector2i(34,-16),Vector2i(31,-5),Vector2i(26,5),Vector2i(18,16)]}
const OPENLANDS_SPEC:={6:[true,164,125,24,4]}
const MARCHES_PADS=[Vector2i(0,-14),Vector2i(-17,17),Vector2i(12,-15),Vector2i(-2,14),Vector2i(22,-11),Vector2i(10,11)]

func valley_square_team_layout()->bool:
	return false
func valley_hex_team_layout()->bool:
	return player_count==6 and mirror_layout_id==OPENLANDS_IDS[6] and profile_id=="stronghold" and resource_profile=="belt" and resource_pattern==0 and landscape_profile=="plain"

func setup(count:int,requested_profile:String="compact",requested_resources:String="classic",requested_landscape:String="plain",requested_pattern:int=0,requested_layout_identity:String=LEGACY_LAYOUT)->bool:
	if not OPENLANDS_IDS.has(count) or requested_layout_identity!=OPENLANDS_IDS[count] or requested_profile!="stronghold" or requested_resources!="belt" or requested_landscape!="plain" or requested_pattern!=0:return false
	mirror_layout_id=requested_layout_identity
	resource_profile=requested_resources
	resource_pattern=requested_pattern
	landscape_profile=requested_landscape;pond_cells.clear();pond_centers.clear();highland_cells.clear()
	profile_id=requested_profile
	keep_radius=3 if profile_id=="stronghold" else 2
	keep_entry_offset=5 if profile_id=="stronghold" else 4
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
			if valley_hex_team_layout():
				offset=VALLEY_STOCKS_6[resources.size()]
				if resources.size()==1:offset=Vector2i(-9,10)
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
		for p in area(keep,keep_radius):solid[index(p)]=1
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
	for i in count:
		neutral.append(rotate(Vector2i(23,23),seat_turns(i)))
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
	for y in range(-42,43):
		for x in range(-42,43):
			var local:=Vector2i(x,y)
			var w:=world_position(local,1.)
			if pow(absf(w.x)/31.,4.)+pow(absf(w.y)/23.,4.)>1.0 and pow(absf(x)/22.,4.)+pow(absf(y)/14.,4.)>1.0:continue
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
	for y in range(-42,43):
		for x in range(-42,43):
			var p:=Vector2i(x,y)
			if not _green_local(p):continue
			for seat in player_count:
				var cell:Vector2i=seats[seat].keep+seat_local(p,seat)
				if not district_cells[seat].has(cell) or not can_walk(cell):geometry_error="front green not lawful";return false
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
		for point in flank:
			if distance(point-entry)<=3:continue
			for c in area(point,2):
				if distance(c-entry)>3:forbidden[c]=true
		var second_outer:Vector2i=neutral[seat+1 if mirrored_local_seat(seat) else posmod(seat-1,player_count)+1]
		var other:=spacious_path(entry,second_outer,turn,forbidden,cache)
		if other.is_empty():geometry_error="no second independent width3 outer route";return false
		artery_paths.append([main,flank,other])
		for points in [main,flank,other]:
			for point in points:
				for c in area(point,1):artery_cells[c]=true
	if not spacious_fit_yards():geometry_error="no six legal mirrored plot masks";return false
	return true


func _green_local(local:Vector2i)->bool:
	var p:=world_position(local,1.)
	return p.x>=-13.0 and p.x<=-5.0 and absf(p.y)<=4.0
func spacious_pad_clear(local:Vector2i)->bool:
	if not super.spacious_pad_clear(local):return false
	return not area(local,yard_radius).any(func(c):return _green_local(c))

func spacious_pad_search(order:Array,candidates:Array,chosen:Array,index_:int,budget:Array)->bool:
	if index_==order.size():return true
	if budget[0]<=0:return false
	budget[0]-=1
	var i:int=order[index_]
	for p in candidates[i]:
		if chosen.any(func(q):return q!=null and distance(p-q)<12):continue
		chosen[i]=p
		if spacious_pad_search(order,candidates,chosen,index_+1,budget):return true
		chosen[i]=null
	return false

func spacious_fit_yards()->bool:
	var original:Array=MARCHES_PADS
	var sets:Array=[]
	for i in original.size():
		var opts:Array=area(original[i],7).filter(func(c):return spacious_pad_clear(c))
		opts.sort_custom(func(a,b):
			var da:=distance(a-original[i]);var db:=distance(b-original[i])
			if da!=db:return da<db
			var wa:=world_position(a-original[i],1.).length_squared();var wb:=world_position(b-original[i],1.).length_squared()
			if not is_equal_approx(wa,wb):return wa<wb
			return a.x<b.x if a.x!=b.x else a.y<b.y)
		if opts.is_empty():return false
		sets.append(opts)
	var order:Array=range(original.size())
	order.sort_custom(func(a,b):return sets[a].size()<sets[b].size() if sets[a].size()!=sets[b].size() else a<b)
	var chosen:Array=[];chosen.resize(6);chosen.fill(null)
	if not spacious_pad_search(order,sets,chosen,0,[50000]):return false
	for seat in player_count:
		var rows:Array[Vector2i]=[]
		for offset in chosen:rows.append(seats[seat].keep+seat_local(offset,seat))
		seats[seat].yards=rows
	return true
