extends RefCounted
## Deterministic, standalone topology for a future map selection. Not linked to
## the two-player Realm, current save format, rendering, networking or lobby.
## Square 4-neighbour geometry for 2/4 seats; axial hex 6-neighbour for 6.
const PROFILES = {
	2: [false,50,30,12,3],
	4: [false,64,44,15,3],
	6: [true,86,56,18,4],
}
# New explicitly private spacious map, recreated from public Main076007c8.
# Local resources and physical keep radius remain unchanged.
const SPACIOUS_PROFILES={
	2:[false,68,38,12,3],
	4:[false,82,52,15,3],
	6:[true,100,66,18,4],
}
const SQUARE_DIRS = [Vector2i(1,0),Vector2i(0,1),Vector2i(-1,0),Vector2i(0,-1)]
# Lab-only map candidate. Never load existing saves with this experimental
# layout without a separately qualified explicit map version.
const MIRROR_LAYOUT_READY:=true
const LEGACY_LAYOUT:="legacy"
# Private, source-only qualification identity; omitted from any public UI or codec.
const VALLEY_ESTATES_LAYOUT:="valley_estates_v1"
const VALLEY_ESTATES_READY:=true
# Private 4P candidate passed strict independent source geometry only.
# Separate 6P identity is now privately source-screened. No UI/save bindings.
const VALLEY_ESTATES_SQUARE_LAYOUT:="valley_estates_square_v1"
const VALLEY_ESTATES_HEX_LAYOUT:="valley_estates_hex_v1"
const VALLEY_ESTATES_SQUARE_READY:=true
# Explicit private source-screened test gate only; separate from saved mirrors.
const VALLEY_ESTATES_HEX_READY:=true
const VALLEY_STOCKS_6=[Vector2i(-17,-11),Vector2i(-11,3),Vector2i(-23,8),Vector2i(16,-12),Vector2i(-21,13),Vector2i(19,8),Vector2i(-21,3),Vector2i(-16,3),Vector2i(-26,13),Vector2i(-16,13)]
const VALLEY_HEX_INNER_APPROACH:=Vector2i(-23,-2)
const VALLEY_STOCKS_4=[Vector2i(-15,-10),Vector2i(-12,-1),Vector2i(-14,9),Vector2i(20,-13),Vector2i(4,8),Vector2i(13,13),Vector2i(-12,-6),Vector2i(-12,4),Vector2i(-1,8),Vector2i(9,8)]
const VALLEY_STOCKS_2=[Vector2i(-16,-12),Vector2i(-18,-1),Vector2i(-18,11),Vector2i(7,-8),Vector2i(12,10),Vector2i(7,12),Vector2i(-18,-6),Vector2i(-18,4),Vector2i(12,5),Vector2i(12,15)]
const MIRROR_FOUR_LAYOUT:="mirror_square_v1"
const MIRROR_SIX_LAYOUT:="mirror_hex_v1"
var mirror_layout_id:=LEGACY_LAYOUT
const HEX_DIRS = [Vector2i(1,0),Vector2i(0,1),Vector2i(-1,1),Vector2i(-1,0),Vector2i(0,-1),Vector2i(1,-1)]
const SQUARE_PADS = [Vector2i(-8,-7),Vector2i(0,-9),Vector2i(8,-7),Vector2i(-8,7),Vector2i(0,9),Vector2i(8,7)]
const HEX_PADS = [Vector2i(-9,-8),Vector2i(0,-11),Vector2i(9,-8),Vector2i(-9,8),Vector2i(0,11),Vector2i(9,8)]
# Stock arrays preserve the live game's food/wood/iron order. Values are map
# design data, not a claim of match pacing or balance for an unbuilt mode.
const PILES = [
	[Vector2i(-16,-10),0,110], [Vector2i(-16,0),1,140], [Vector2i(-16,10),2,60],
	[Vector2i(16,-10),2,60], [Vector2i(16,0),1,140], [Vector2i(16,10),0,110],
]
var player_count=0
var hex=false
var radius=0
var base_ring=0
var inner_ring=0
var yard_radius=0
var central_gate_half_width=4
var width=0
var seats:Array=[]
var neutral:Array[Vector2i]=[]
var solid=PackedByteArray()
# Only resource contributions are removable. Borders, banks and keeps stay
# solid even if a resource mask ever overlaps them.
var stock_mask:Dictionary={}
var stock_cover:Dictionary={}
var static_solid=PackedByteArray()
var reclaimed:Dictionary={}
var profile_id:="compact"
var resource_profile:="classic"
var landscape_profile:="plain"
var resource_pattern:=0
var highland_cells:Dictionary={}
var pond_cells:Dictionary={}
var pond_centers:Array[Vector2i]=[]
var keep_radius:=2
var keep_entry_offset:=4
var district_cells:Array[Dictionary]=[]
var artery_paths:Array=[]
var artery_cells:Dictionary={}
var geometry_error:=""

func seat_turns(seat:int)->int:
	return seat*2 if player_count==2 else seat

func mirror_six_team_layout()->bool:
	return MIRROR_LAYOUT_READY and mirror_layout_id==MIRROR_SIX_LAYOUT and player_count==6 and profile_id=="stronghold" and resource_profile=="belt" and resource_pattern==0 and landscape_profile in ["plain","woodlands"]

func mirror_four_team_layout()->bool:
	return MIRROR_LAYOUT_READY and mirror_layout_id==MIRROR_FOUR_LAYOUT and player_count==4 and profile_id=="stronghold" and resource_profile=="belt" and resource_pattern==0 and landscape_profile in ["plain","woodlands"]

func mirror_team_layout()->bool:return mirror_four_team_layout() or mirror_six_team_layout()

# Separate symmetry predicate: old codec uses mirror_team_layout() unchanged,
# so this new private layout still fails closed for save_model().
func valley_square_team_layout()->bool:
	return VALLEY_ESTATES_SQUARE_READY and mirror_layout_id==VALLEY_ESTATES_SQUARE_LAYOUT and player_count==4 and profile_id=="stronghold" and resource_profile=="belt" and resource_pattern==0 and landscape_profile=="plain"

func team_symmetry_layout()->bool:
	return mirror_team_layout() or valley_square_team_layout() or valley_hex_team_layout()

func valley_hex_team_layout()->bool:
	return VALLEY_ESTATES_HEX_READY and mirror_layout_id==VALLEY_ESTATES_HEX_LAYOUT and player_count==6 and profile_id=="stronghold" and resource_profile=="belt" and resource_pattern==0 and landscape_profile=="plain"

func mirrored_local_seat(seat:int)->bool:
	return ((mirror_six_team_layout() or valley_hex_team_layout()) and seat in [0,3,4]) or ((mirror_four_team_layout() or valley_square_team_layout()) and seat in [0,2])

func seat_local(p:Vector2i,seat:int)->Vector2i:
	if mirrored_local_seat(seat):p=Vector2i(p.x+p.y,-p.y) if hex else Vector2i(p.x,-p.y)
	return rotate(p,seat_turns(seat))

func setup(count:int,requested_profile:String="compact",requested_resources:String="classic",requested_landscape:String="plain",requested_pattern:int=0,requested_layout_identity:String=LEGACY_LAYOUT)->bool:
	if requested_layout_identity not in [LEGACY_LAYOUT,MIRROR_FOUR_LAYOUT,MIRROR_SIX_LAYOUT,VALLEY_ESTATES_LAYOUT,VALLEY_ESTATES_SQUARE_LAYOUT,VALLEY_ESTATES_HEX_LAYOUT]:return false
	if requested_layout_identity==VALLEY_ESTATES_HEX_LAYOUT and (not VALLEY_ESTATES_HEX_READY or count!=6 or requested_profile!="stronghold" or requested_resources!="belt" or requested_landscape!="plain" or requested_pattern!=0):return false
	if requested_layout_identity==VALLEY_ESTATES_SQUARE_LAYOUT and (not VALLEY_ESTATES_SQUARE_READY or count!=4 or requested_profile!="stronghold" or requested_resources!="belt" or requested_landscape!="plain" or requested_pattern!=0):return false
	if requested_layout_identity==VALLEY_ESTATES_LAYOUT and (not VALLEY_ESTATES_READY or count!=2 or requested_profile!="stronghold" or requested_resources!="belt" or requested_landscape!="plain" or requested_pattern!=0):return false
	if requested_layout_identity not in [LEGACY_LAYOUT,VALLEY_ESTATES_LAYOUT,VALLEY_ESTATES_SQUARE_LAYOUT,VALLEY_ESTATES_HEX_LAYOUT] and (not MIRROR_LAYOUT_READY or count!=(4 if requested_layout_identity==MIRROR_FOUR_LAYOUT else 6) or requested_profile!="stronghold" or requested_resources!="belt" or requested_landscape not in ["plain","woodlands"] or requested_pattern!=0):return false
	if requested_landscape=="highlands" and requested_pattern!=0:return false
	if requested_pattern<0 or requested_pattern>4 or (requested_pattern>0 and (requested_profile!="stronghold" or requested_resources!="belt")):return false
	if requested_landscape not in ["plain","ponds","woodlands","river","highlands"] or (requested_landscape in ["ponds","woodlands","river","highlands"] and (requested_profile!="stronghold" or requested_resources!="belt")):return false
	if not PROFILES.has(count) or requested_profile not in ["compact","spacious","stronghold"] or requested_resources not in ["classic","belt"] or (requested_resources=="belt" and requested_profile not in ["spacious","stronghold"]):return false
	mirror_layout_id=requested_layout_identity
	resource_profile=requested_resources
	resource_pattern=requested_pattern
	landscape_profile=requested_landscape;pond_cells.clear();pond_centers.clear();highland_cells.clear()
	profile_id=requested_profile
	keep_radius=3 if profile_id=="stronghold" else 2
	keep_entry_offset=5 if profile_id=="stronghold" else 4
	district_cells.clear();artery_paths.clear();artery_cells.clear();geometry_error=""
	player_count=count
	var spec:Array=SPACIOUS_PROFILES[count] if profile_id in ["spacious","stronghold"] else PROFILES[count]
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
			offset=VALLEY_STOCKS_2[resources.size()] if mirror_layout_id==VALLEY_ESTATES_LAYOUT else pattern_offset(offset,int(row[1]))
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
				local=VALLEY_STOCKS_2[resources.size()] if mirror_layout_id==VALLEY_ESTATES_LAYOUT else pattern_offset(local,1)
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
	if mirror_layout_id==VALLEY_ESTATES_LAYOUT and not _valley_static_valid():geometry_error="valley estate geometry rejected";return false
	if valley_square_team_layout() and not _valley_square_static_valid():geometry_error="valley square estate geometry rejected";return false
	if valley_hex_team_layout() and not _valley_hex_static_valid():geometry_error="valley hex estate geometry rejected";return false
	return true

func _valley_square_static_valid()->bool:
	if player_count!=4 or stock_mask.size()!=40:return false
	for i in stock_cover:
		if stock_cover[i]!=1 or static_solid[i]!=0:return false
	# Exact canonical domain intersection, as spacious_geometry(), not just
	# the post-pruned accessible cells. Fail on an enclosed free region.
	var canonical:Array[Vector2i]=[]
	for y in range(-34,35):
		for x in range(-34,35):
			var local:=Vector2i(x,y)
			var w:=world_position(local,1.)
			if pow(absf(w.x)/26.,4.)+pow(absf(w.y)/18.,4.)>1.0 and pow(absf(x)/22.,4.)+pow(absf(y)/14.,4.)>1.0:continue
			var valid:=true
			for seat in player_count:
				if not spacious_sector(seat,seats[seat].keep+seat_local(local,seat)):valid=false;break
			if valid:canonical.append(local)
	for seat in player_count:
		var district:Dictionary=district_cells[seat]
		var reached:=spacious_reach(seats[seat].entry,district)
		for local:Vector2i in canonical:
			var p:Vector2i=seats[seat].keep+seat_local(local,seat)
			if can_walk(p) and not reached.has(p):return false
		for row:Dictionary in seats[seat].resources:
			if not stock_mask[row.cell].all(func(c):return district.has(c)):return false
			if not area(row.cell,3).any(func(c):return reached.has(c)):return false
		for lane in artery_paths[seat]:
			for c:Vector2i in lane:
				if not area(c,1).all(func(q):return can_walk(q)):return false
	return true

func _valley_hex_static_valid()->bool:
	if player_count!=6 or stock_mask.size()!=60:return false
	for i in stock_cover:
		if stock_cover[i]!=1 or static_solid[i]!=0:return false
	# Exact canonical domain intersection, as spacious_geometry(), not just
	# the post-pruned accessible cells. Fail on an enclosed free region.
	var canonical:Array[Vector2i]=[]
	for y in range(-34,35):
		for x in range(-34,35):
			var local:=Vector2i(x,y)
			var w:=world_position(local,1.)
			if pow(absf(w.x)/26.,4.)+pow(absf(w.y)/18.,4.)>1.0 and pow(absf(x)/22.,4.)+pow(absf(y)/14.,4.)>1.0:continue
			var valid:=true
			for seat in player_count:
				if not spacious_sector(seat,seats[seat].keep+seat_local(local,seat)):valid=false;break
			if valid:canonical.append(local)
	for seat in player_count:
		var district:Dictionary=district_cells[seat]
		var reached:=spacious_reach(seats[seat].entry,district)
		for local:Vector2i in canonical:
			var p:Vector2i=seats[seat].keep+seat_local(local,seat)
			if can_walk(p) and not reached.has(p):return false
		for row:Dictionary in seats[seat].resources:
			if not stock_mask[row.cell].all(func(c):return district.has(c)):return false
			if not area(row.cell,3).any(func(c):return reached.has(c)):return false
		for lane in artery_paths[seat]:
			for c:Vector2i in lane:
				if not area(c,1).all(func(q):return can_walk(q)):return false
	return true

func _valley_static_valid()->bool:
	if player_count!=2 or stock_mask.size()!=20:return false
	for i in stock_cover:
		if stock_cover[i]!=1 or static_solid[i]!=0:return false
	for seat in player_count:
		var district:Dictionary=district_cells[seat]
		var reached:=spacious_reach(seats[seat].entry,district)
		# Compare against unpruned canonical home domain so erased inaccessible
		# free cells are not mistaken for intentional fog boundary.
		for y in range(-34,35):
			for x in range(-34,35):
				if pow(absf(x)/26.,4.)+pow(absf(y)/18.,4.)>1.0 and pow(absf(x)/22.,4.)+pow(absf(y)/14.,4.)>1.0:continue
				var local:=Vector2i(x,y)
				var c:Vector2i=seats[seat].keep+seat_local(local,seat)
				if spacious_sector(seat,c) and can_walk(c) and not reached.has(c):return false
		for row:Dictionary in seats[seat].resources:
			if not area(row.cell,3).any(func(c):return reached.has(c)):return false
		for lane in artery_paths[seat]:
			for c:Vector2i in lane:
				if not area(c,1).all(func(q):return can_walk(q)):return false
	return true

# Same formation mirrored by each seat rotation: no per-seat RNG advantage.
# Lab-only optional variants preserve exact old default and stock quantities.
func pattern_offset(local:Vector2i,kind:int)->Vector2i:
	if resource_pattern==0:return local
	var sign_x:=1 if local.x>0 else -1
	match resource_pattern:
		1:
			local.x+=sign_x*3
			if kind!=1:local.y+=1 if local.y>0 else -1
		2:
			local.x-=sign_x*3
			if kind!=1:local.y+=1 if local.y>0 else -1
		3:
			if kind==1 and local.y!=0:local.x+=sign_x*3
			elif kind!=1:local.y+=3 if local.y>0 else -3
		4:
			# Six actual radius-two timber stocks form one compact outer
			# 2x3 inward forest, separate nonoverlap masks and equal capacity.
			# Keep/nonwood unchanged; retain original central route screening.
			if kind==1:
				local.x=(-16 if sign_x<0 else -21)+(2 if player_count==2 else 0)
				# Axial 2x3 touching circles enclose 12 unreachable cells.
				# Bend two inner stock centers by one cell, opening a real
				# walkable corridor while the six masks remain connected.
				if hex and sign_x>0 and local.y>=0:local.x-=1
	return local

# A real static water obstacle, not an impassable decoration. Each seat
# receives an identical rotated shoreline, before width-three routes/yards
# are planned. No changes to stock amounts, keep or player locations.
# Index connected actual water segments in deterministic order. No dynamic
# actor state or hidden terrain enters the topology.
func _index_river_components()->bool:
	var todo:Array=pond_cells.keys()
	todo.sort_custom(func(a:Vector2i,b:Vector2i)->bool:return index(a)<index(b))
	var dirs:Array=HEX_DIRS if hex else SQUARE_DIRS
	for c:Vector2i in todo:
		if pond_cells[c]>=0:continue
		var component:=pond_centers.size()
		var q:Array[Vector2i]=[c];pond_cells[c]=component
		var cursor:=0;var total:=Vector2.ZERO
		while cursor<q.size():
			var at:=q[cursor];cursor+=1;total+=Vector2(at)
			for d:Vector2i in dirs:
				var next:=at+d
				if pond_cells.has(next) and pond_cells[next]<0:
					pond_cells[next]=component;q.append(next)
		var midpoint:=Vector2i((total/float(q.size())).round())
		pond_centers.append(midpoint)
	return pond_centers.size()>=4 and pond_cells.size()>30

func _make_balanced_ponds()->bool:
	var shape:Array[Vector2i]=[]
	for y in range(-4,5):
		for x in range(-4,5):
			var q:=Vector2i(x,y);var p:=world_position(q,1.)
			var shore:=p.x*p.x/10.8+p.y*p.y/7.1
			if shore<=1.+.09*sin(p.x*1.9+p.y*.83):shape.append(q)
	var footprints:Dictionary={}
	for row:Array in stock_mask.values():
		for c:Vector2i in row:footprints[c]=true
	# Candidate placement uses public static geometry only, not live actors.
	for local in [Vector2i(7,13),Vector2i(5,14),Vector2i(9,13),Vector2i(6,12),Vector2i(8,11),Vector2i(10,14)]:
		var all_cells:Dictionary={};var centers:Array[Vector2i]=[];var legal:=true
		for seat in player_count:
			var turn=seat_turns(seat);var center:Vector2i=seats[seat].keep+rotate(local,turn)
			centers.append(center)
			for d in shape:
				var p:Vector2i=center+rotate(d,turn)
				if distance(p)>=radius-2 or solid[index(p)]!=0 or footprints.has(p) or all_cells.has(p) or distance(p-seats[seat].keep)<keep_radius+3:
					legal=false;break
				all_cells[p]=seat
			if not legal:break
		if not legal:continue
		for p in all_cells:
			solid[index(p)]=1;pond_cells[p]=all_cells[p]
		pond_centers=centers
		return true
	return false

# Actual public local survey eligibility, no live opponent or depleted
# stock information. Every seat uses the same rotated canonical mask.
func spacious_sector(seat:int,p:Vector2i)->bool:
	if distance(p)>=radius:return false
	for flag:Vector2i in neutral:
		if distance(p-flag)<=yard_radius+3:return false
	var own:=world_position(p-seats[seat].keep,1.).length_squared()
	for other in player_count:
		if other==seat:continue
		if own+.01>=world_position(p-seats[other].keep,1.).length_squared():return false
	return true

func spacious_reach(start:Vector2i,mask:Dictionary)->Dictionary:
	var seen:Dictionary={}
	if not mask.has(start) or not can_walk(start):return seen
	var queue:Array[Vector2i]=[start];seen[start]=true
	var cursor:=0
	var dirs:Array=HEX_DIRS if hex else SQUARE_DIRS
	while cursor<queue.size():
		var p:Vector2i=queue[cursor];cursor+=1
		for d:Vector2i in dirs:
			var q:=p+d
			if seen.has(q) or not mask.has(q) or not can_walk(q):continue
			seen[q]=true;queue.append(q)
	return seen

func spacious_wide(c:Vector2i,cache:Dictionary)->bool:
	if cache.has(c):return cache[c]
	var ok:=can_walk(c) and area(c,1).all(func(q):return can_walk(q))
	cache[c]=ok
	return ok

func spacious_path(start:Vector2i,target:Vector2i,turn:int,forbidden:Dictionary,cache:Dictionary,crown:bool=false)->Array[Vector2i]:
	var empty:Array[Vector2i]=[]
	if forbidden.has(target) or not spacious_wide(start,cache) or not spacious_wide(target,cache):return empty
	var queue:Array[Vector2i]=[start];var prev:Dictionary={start:start}
	var cursor:=0
	var dirs:Array=HEX_DIRS if hex else SQUARE_DIRS
	if crown:dirs=[Vector2i(-1,0),Vector2i(0,-1),Vector2i(1,-1),Vector2i(-1,1),Vector2i(0,1),Vector2i(1,0)] if hex else [Vector2i(-1,0),Vector2i(0,-1),Vector2i(0,1),Vector2i(1,0)]
	while cursor<queue.size():
		var p:Vector2i=queue[cursor];cursor+=1
		if p==target:
			var result:Array[Vector2i]=[target]
			while result[-1]!=start:result.append(prev[result[-1]])
			result.reverse();return result
		for d:Vector2i in dirs:
			var q:=p+(seat_local(d,turn) if team_symmetry_layout() else rotate(d,turn))
			if prev.has(q) or forbidden.has(q) or not spacious_wide(q,cache):continue
			prev[q]=p;queue.append(q)
	return empty

# Only new private hex map reserves a deterministic two-segment public corridor
# along the timber flank, preserving the civic fan. Independent physical
# width3 BFS for each leg and no repeated center overlap. No old path changes.
func _valley_hex_main(entry:Vector2i,turn:int,cache:Dictionary)->Array[Vector2i]:
	var empty:Array[Vector2i]=[]
	var target:Vector2i=seats[turn].keep+seat_local(VALLEY_HEX_INNER_APPROACH,turn)
	var first:=spacious_path(entry,target,turn,{},cache,true)
	if first.is_empty():return empty
	var reserved:Dictionary={}
	for j in range(first.size()-1):reserved[first[j]]=true
	var tail:=spacious_path(target,Vector2i.ZERO,turn,reserved,cache,true)
	if tail.is_empty():return empty
	for j in range(1,tail.size()):first.append(tail[j])
	return first

func spacious_pad_clear(local:Vector2i)->bool:
	for i in player_count:
		var center:Vector2i=seats[i].keep+seat_local(local,i)
		for c:Vector2i in area(center,yard_radius):
			if not district_cells[i].has(c) or not can_walk(c) or artery_cells.has(c):return false
	return true

func spacious_pad_search(order:Array,candidates:Array,chosen:Array,index_:int,budget:Array)->bool:
	if index_==order.size():return true
	if budget[0]<=0:return false
	budget[0]-=1
	var i:int=order[index_]
	for p in candidates[i]:
		if chosen.any(func(q):return q!=null and distance(p-q)<=2*yard_radius):continue
		chosen[i]=p
		if spacious_pad_search(order,candidates,chosen,index_+1,budget):return true
		chosen[i]=null
	return false

func spacious_fit_yards()->bool:
	var original:Array=HEX_PADS if hex else SQUARE_PADS
	var sets:Array=[]
	for i in original.size():
		var opts:Array=area(original[i],12).filter(func(c):return spacious_pad_clear(c))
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

func spacious_geometry()->bool:
	var canonical:Array[Vector2i]=[]
	# Broad connected superellipse in physical coordinates, equivalent
	# shape for square and axial hex maps. Includes original home core.
	for y in range(-34,35):
		for x in range(-34,35):
			var local:=Vector2i(x,y)
			var w:=world_position(local,1.)
			if pow(absf(w.x)/26.,4.)+pow(absf(w.y)/18.,4.)>1.0 and pow(absf(x)/22.,4.)+pow(absf(y)/14.,4.)>1.0:continue
			var valid:=true
			for seat in player_count:
				if not spacious_sector(seat,seats[seat].keep+seat_local(local,seat)):valid=false;break
			if valid:canonical.append(local)
	for seat in player_count:
		var district:Dictionary={}
		for c in canonical:district[seats[seat].keep+seat_local(c,seat)]=true
		var reached:=spacious_reach(seats[seat].entry,district)
		for c in district.keys():
			if can_walk(c) and not reached.has(c):district.erase(c)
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

## Remove one exhausted starting site. Remaining stock masks and base terrain
## stay solid; repeated release of the same center has no effect.
func release_exhausted_stock(center:Vector2i)->bool:
	if not stock_mask.has(center):return false
	var opened:=false
	for tile in stock_mask[center]:
		var i:=index(tile)
		var cover:=int(stock_cover[i])-1
		if cover==0:
			stock_cover.erase(i)
			if static_solid[i]==0:
				solid[i]=0
				reclaimed[tile]=true
				opened=true
		else:stock_cover[i]=cover
	stock_mask.erase(center)
	return opened


func rotate(p:Vector2i,turns:int)->Vector2i:
	for i in turns:
		p=Vector2i(-p.y,p.x+p.y) if hex else Vector2i(-p.y,p.x)
	return p

func distance(p:Vector2i)->int:
	var d=maxi(absi(p.x),absi(p.y))
	return maxi(d,absi(p.x+p.y)) if hex else d

func area(center:Vector2i,r:int)->Array[Vector2i]:
	var result:Array[Vector2i]=[]
	for y in range(-r,r+1):
		for x in range(-r,r+1):
			var p=Vector2i(x,y)
			if distance(p)<=r:result.append(center+p)
	return result

func index(p:Vector2i)->int:
	return (p.y+radius)*width+p.x+radius

func decode(id:int)->Vector2i:
	@warning_ignore("integer_division")
	var row=id/width
	return Vector2i(id%width-radius,row-radius)

func can_walk(p:Vector2i,flank_only:bool=false)->bool:
	if distance(p)>radius-1 or (flank_only and distance(p)<=inner_ring+2):return false
	return solid[index(p)]==0

# Capture actual current walkability exactly once. Every perimeter cell is
# outside the original radius-1 domain (also on the axial hex grid), so
# only an interior index can enter the flat queue; its neighbours never wrap
# rows or step outside the allocation. No persistent map or fog cache.
func _distance_passability(flank_only:bool)->PackedByteArray:
	if radius<1 or width!=2*radius+1 or solid.size()!=width*width:return PackedByteArray()
	var walkable:=PackedByteArray()
	walkable.resize(width*width)
	walkable.fill(0)
	for y:int in range(1,width-1):
		for x:int in range(1,width-1):
			var i:int=y*width+x
			if solid[i]!=0:continue
			if can_walk(Vector2i(x-radius,y-radius),flank_only):walkable[i]=1
	return walkable

func _distances_with_passability(origin:Vector2i,flank_only:bool,walkable:PackedByteArray)->PackedInt32Array:
	if walkable.size()!=width*width or walkable.is_empty():return _distances_from_legacy(origin,flank_only)
	var steps:=PackedInt32Array()
	steps.resize(width*width)
	steps.fill(-1)
	if not can_walk(origin,flank_only):return steps
	var start:=index(origin)
	if walkable[start]==0:return steps
	var offsets:=PackedInt32Array([1,width,width-1,-1,-width,1-width] if hex else [1,width,-1,-width])
	var queue:=PackedInt32Array()
	queue.resize(width*width)
	queue[0]=start
	steps[start]=0
	var cursor:=0
	var tail:=1
	while cursor<tail:
		var here:int=queue[cursor]
		cursor+=1
		var next_step:int=steps[here]+1
		for offset:int in offsets:
			var neighbour:int=here+offset
			if steps[neighbour]>=0 or walkable[neighbour]==0:continue
			steps[neighbour]=next_step
			queue[tail]=neighbour
			tail+=1
	return steps

func distances_from(origin:Vector2i,flank_only:bool=false)->PackedInt32Array:
	# Immediate snapshot from actual current solid state, also after any
	# exhausted resource is released. The synchronous call cannot go stale.
	return _distances_with_passability(origin,flank_only,_distance_passability(flank_only))

func _distances_from_legacy(origin:Vector2i,flank_only:bool=false)->PackedInt32Array:
	var steps=PackedInt32Array()
	steps.resize(width*width)
	steps.fill(-1)
	if not can_walk(origin,flank_only):return steps
	var queue=PackedInt32Array([index(origin)])
	steps[queue[0]]=0
	var cursor=0
	var neighbors=HEX_DIRS if hex else SQUARE_DIRS
	while cursor<queue.size():
		var id=queue[cursor]
		cursor+=1
		var p=decode(id)
		for offset in neighbors:
			var q=p+offset
			if not can_walk(q,flank_only):continue
			var next=index(q)
			if steps[next]>=0:continue
			steps[next]=steps[id]+1
			queue.append(next)
	return steps

func world_position(p:Vector2i,cell_size:float)->Vector2:
	# Equal physical neighbour spacings around six seats.
	if hex:return Vector2(float(p.x)+0.5*float(p.y),sqrt(3.0)*0.5*float(p.y))*cell_size
	return Vector2(p)*cell_size


## A versus team occupies a contiguous half of the ring. For 4/6 seats, an
## alternating layout has the same unlabelled distance histogram but exposes
## every seat to a nearer rival than ally. Reject that layout explicitly.
func contiguous_assignment()->Array[int]:
	var assignment:Array[int]=[]
	for i in player_count:
		assignment.append(0 if 2*i<player_count else 1)
	return assignment

func validate_team_assignment(assignment:Array)->bool:
	if player_count not in [2,4,6] or assignment.size()!=player_count:return false
	if assignment.any(func(team): return typeof(team)!=TYPE_INT or team not in [0,1]):return false
	@warning_ignore("integer_division")
	var half=player_count/2
	if assignment.count(0)!=half:return false
	var transitions=0
	for i in player_count:
		if assignment[i]!=assignment[(i+1)%player_count]:transitions+=1
		if assignment[i]==assignment[(i+half)%player_count]:return false
	return transitions==2

func role_for_seat(assignment:Array,seat:int)->String:
	var team:int=assignment[seat]
	var ccw=assignment[(seat+player_count-1)%player_count]!=team
	var cw=assignment[(seat+1)%player_count]!=team
	if ccw and cw:return "solo"
	if ccw:return "flank_ccw"
	if cw:return "flank_cw"
	return "support"

func describe_teams(assignment:Array=[])->Dictionary:
	if assignment.is_empty():assignment=contiguous_assignment()
	if not validate_team_assignment(assignment):
		return {"valid":false,"reason":"two_contiguous_equal_halves_required"}
	@warning_ignore("integer_division")
	var half=player_count/2
	# The opposed seat and opposed landmark rotate 180 degrees in either grid.
	var half_turn=3 if hex else 2
	var normal:Array[PackedInt32Array]=[]
	var outside:Array[PackedInt32Array]=[]
	# Both exact passability sets are identical for all seats within this
	# synchronous report. Reuse only these local snapshots, never a saved
	# path or a cached answer across a map/stock/blocker change.
	var normal_walk:=_distance_passability(false)
	var outer_walk:=_distance_passability(true)
	for seat in seats:
		normal.append(_distances_with_passability(seat.entry,false,normal_walk))
		outside.append(_distances_with_passability(seat.entry,true,outer_walk))
	var report_seats:Array=[]
	for i in player_count:
		var allies:Array=[]
		var enemies:Array=[]
		var allies_outer:Array=[]
		var enemies_outer:Array=[]
		for j in player_count:
			if j==i:continue
			var target=index(seats[j].entry)
			if assignment[i]==assignment[j]:
				allies.append(normal[i][target])
				allies_outer.append(outside[i][target])
			else:
				enemies.append(normal[i][target])
				enemies_outer.append(outside[i][target])
		allies.sort()
		enemies.sort()
		allies_outer.sort()
		enemies_outer.sort()
		report_seats.append({"seat":i,"team":assignment[i],"role":role_for_seat(assignment,i),
			"opposed_seat":(i+half)%player_count,"ally_steps":allies,"rival_steps":enemies,
			"ally_outer_steps":allies_outer,"rival_outer_steps":enemies_outer})
	var landmarks:Array=[]
	var pool=[0,0]
	var shared=0
	for i in neutral.size():
		var landmark=neutral[i]
		var physical=index(landmark)
		var steps_by_seat:Array=[]
		var by_team=[[],[]]
		for j in player_count:
			var cost=normal[j][physical]
			steps_by_seat.append(cost)
			by_team[assignment[j]].append(cost)
		by_team[0].sort()
		by_team[1].sort()
		var earliest=[by_team[0][0],by_team[1][0]]
		var advantage:int=earliest[1]-earliest[0]
		var category="center" if i==0 else "shared"
		if advantage==0:
			shared+=1
		else:
			var advantaged=0 if advantage>0 else 1
			pool[advantaged]+=1
			category="near_team_%d"%advantaged
		landmarks.append({"landmark":i,"cell":landmark,"class":category,
			"opposed_landmark":neutral.find(rotate(landmark,half_turn)),
			"steps_by_seat":steps_by_seat,"ranked_access_by_team":by_team,
			"earliest_by_team":earliest,"advantage_steps":advantage})
	return {"valid":true,"assignment":assignment.duplicate(),"seats":report_seats,"landmarks":landmarks,
		"near_landmark_counts":pool,"shared_landmarks":shared}
