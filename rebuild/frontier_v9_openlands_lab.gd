extends "res://frontier_map_layout.gd"
## NEW source-derived geometry-only experiment from exact recovered V9.
## Never accepted by old models/codec; no economy or render changes.
const OPENLANDS_IDS:={2:"v9_openlands_lab_2p_v1",4:"v9_openlands_lab_4p_v1",6:"v9_openlands_lab_6p_v1"}
const OPENLANDS_SPEC:={2:[false,94,64,16,3],4:[false,104,72,20,3],6:[true,134,90,24,4]}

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
	if profile_id in ["spacious","stronghold"] and not spacious_geometry():return false
	if count==2:
		if not _valley_static_valid():geometry_error="openlands actual local geometry rejected";return false
	elif count==4:
		if not _valley_square_static_valid():geometry_error="openlands actual local geometry rejected";return false
	else:
		if not _valley_hex_static_valid():geometry_error="openlands actual local geometry rejected";return false
	return true
