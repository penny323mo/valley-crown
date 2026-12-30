extends "res://frontier_map_layout.gd"
## R105 independent typed civic-scale geometry-only candidate. No runtime model/codec/route binding.
## Never accepted by old models/codec; no economy or render changes.
const OPENLANDS_IDS:={2:"v15_civic_crossroads_2p_geometry_v1",4:"v15_civic_crossroads_4p_geometry_v1",6:"v15_civic_crossroads_6p_geometry_v1"}
const R192_RIVER_ID="v192_civic_ring_river_4p_geometry_v1"
var r192_river_ready=false
var r192_river_receipt:Dictionary={}
var crossroads_ridges:Dictionary={}
const CrossFoot=preload("res://frontier_team_role_occupancy.gd")
const REAR_WOOD_BELTS:={2:[Vector2i(18,-17),Vector2i(18,-6),Vector2i(18,6),Vector2i(18,17)],4:[Vector2i(21,-18),Vector2i(21,-6),Vector2i(21,6),Vector2i(21,18)],6:[Vector2i(34,-16),Vector2i(31,-5),Vector2i(26,5),Vector2i(18,16)]}
var civic_keep_cells:Array=[]
const OPENLANDS_SPEC:={2:[false,98,64,16,3],4:[false,128,72,20,3],6:[true,168,90,24,4]}

func valley_square_team_layout()->bool:
	return player_count==4 and (mirror_layout_id==OPENLANDS_IDS[4] and landscape_profile=="plain" or r192_river_ready and mirror_layout_id==R192_RIVER_ID and landscape_profile=="river") and profile_id=="stronghold" and resource_profile=="belt" and resource_pattern==0
func valley_hex_team_layout()->bool:
	return player_count==6 and mirror_layout_id==OPENLANDS_IDS[6] and profile_id=="stronghold" and resource_profile=="belt" and resource_pattern==0 and landscape_profile=="plain"

func setup(count:int,requested_profile:String="compact",requested_resources:String="classic",requested_landscape:String="plain",requested_pattern:int=0,requested_layout_identity:String=LEGACY_LAYOUT)->bool:
	if not OPENLANDS_IDS.has(count) or requested_layout_identity!=OPENLANDS_IDS[count] or requested_profile!="stronghold" or requested_resources!="belt" or requested_landscape!="plain" or requested_pattern!=0:return false
	r192_river_ready=false;r192_river_receipt.clear()
	mirror_layout_id=requested_layout_identity
	resource_profile=requested_resources
	resource_pattern=requested_pattern
	landscape_profile=requested_landscape;pond_cells.clear();pond_centers.clear();highland_cells.clear()
	profile_id=requested_profile
	keep_radius=4
	keep_entry_offset=5 if count==6 else 6
	civic_keep_cells.clear();crossroads_ridges.clear()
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
	if not _crossroads_ridge_plan():geometry_error="no qualified whole symmetric ridge orbit";return false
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
		for point:Vector2i in flank:
			if distance(point-entry)<=3:continue
			for c:Vector2i in area(point,2):
				if distance(c-entry)>3:forbidden[c]=true
		var second_outer:Vector2i=neutral[seat+1 if mirrored_local_seat(seat) else posmod(seat-1,player_count)+1]
		var other:Array[Vector2i]=spacious_path(entry,second_outer,turn,forbidden,cache)
		if other.is_empty():geometry_error="no third independent width3 route";return false
		artery_paths.append([main,flank,other])
		for points in [main,flank,other]:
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
	if player_count in [4,6] and not _crossroads_refine_yards(sets,chosen):geometry_error="no bounded single-yard capacity improvement";return false
	for seat:int in player_count:
		var rows:Array[Vector2i]=[]
		for offset:Vector2i in chosen:rows.append(seats[seat].keep+seat_local(offset,seat))
		seats[seat].yards=rows
	return true


# Private static candidate. Never called by legacy models; no runtime override.
# Whole orbit must qualify. Pocket candidate contacts are conservative union.
func _crossroads_protected()->Dictionary:
	var held:Dictionary={}
	for district:Dictionary in district_cells:
		for c:Vector2i in district:held[c]=true
	for c:Vector2i in artery_cells:
		for q:Vector2i in area(c,1):held[q]=true
	for center:Vector2i in stock_mask:
		for q:Vector2i in area(center,3):held[q]=true
	for flag:Vector2i in neutral:
		for q:Vector2i in area(flag,9):held[q]=true
	# Exact existing Civic pocket planner trial patterns, including contacts.
	var patterns:Array=[[9,5,12,7,16],[9,7,13,7,17],[10,6,14,8,17],[10,8,14,8,18],[11,6,15,8,19]]
	if hex:patterns=[[6,4,8,6,11],[7,4,9,6,11],[7,5,9,7,12],[8,5,10,7,12],[8,7,11,7,13]]
	var base:Vector2i=neutral[1]
	for p:Array in patterns:
		var offsets:Array=[[p[0],p[1]],[p[0],-p[1]],[p[2],p[3]],[p[2],-p[3]],[p[4],0]]
		for row:Array in offsets:
			var d:int=row[0];var tangent:int=row[1]
			var local:Vector2i=base+(Vector2i(tangent,d) if player_count==2 else Vector2i(d+tangent,d-tangent))
			for seat:int in player_count:
				for q:Vector2i in area(rotate(local,seat_turns(seat)),3):held[q]=true
	return held

func _crossroads_orbit(center:Vector2i,rx:int,ry:int)->Dictionary:
	var result:Dictionary={}
	for dy:int in range(-ry,ry+1):
		for dx:int in range(-rx,rx+1):
			if dx*dx*ry*ry+dy*dy*rx*rx>rx*rx*ry*ry:continue
			var c:=center+Vector2i(dx,dy)
			var r:=Vector2i(c.x+c.y,-c.y) if hex else Vector2i(c.x,-c.y)
			for seat:int in player_count:
				result[rotate(c,seat_turns(seat))]=true
				result[rotate(r,seat_turns(seat))]=true
	return result

func _crossroads_ridge_plan()->bool:
	var inside:=0;var before:=0
	for y:int in range(-radius+1,radius):
		for x:int in range(-radius+1,radius):
			var p:=Vector2i(x,y)
			if distance(p)>=radius:continue
			inside+=1
			if can_walk(p):before+=1
	var held:Dictionary=_crossroads_protected()
	var minimum:=ceili(float(inside)*0.01)
	var reserve_pockets:int=int(player_count)*(35 if hex else 45)
	var maximum:=before-reserve_pockets-ceili(float(inside)*0.92)
	if maximum<minimum:return false
	# Deterministic bounded coarse search of whole, off-home ellipse orbits.
	# Largest option not forced: candidate must fit real space. No clipping.
	for size:Vector2i in [Vector2i(8,12),Vector2i(10,16),Vector2i(7,10)]:
		for x:int in range(inner_ring+10,radius-15,6):
			for y:int in range(12,x+1,6):
				var center:=Vector2i(x,y)
				if distance(center)+maxi(size.x,size.y)+3>=radius:continue
				var trial:Dictionary=_crossroads_orbit(center,size.x,size.y)
				if trial.size()<minimum or trial.size()>maximum:continue
				if trial.keys().any(func(c):return held.has(c) or not can_walk(c)):continue
				for c:Vector2i in trial:
					var idx:int=index(c);solid[idx]=1;static_solid[idx]=1
				var steps:PackedInt32Array=distances_from(seats[0].entry)
				var reached:=0
				for d:int in steps:
					if d>=0:reached+=1
				if reached==before-trial.size():crossroads_ridges=trial;return true
				# Revert ONLY new candidate cells previously proven free. Reject this orbit.
				for c:Vector2i in trial:
					var idx:int=index(c);solid[idx]=0;static_solid[idx]=0
	return false


# Private geometric capacity refinement; no gameplay/state or roads altered.
func _crossroads_reserved(chosen:Array)->Dictionary:
	var reserved:Dictionary={}
	for local:Vector2i in chosen:
		var center:Vector2i=seats[0].keep+seat_local(local,0)
		for c:Vector2i in area(center,yard_radius):reserved[c]=true
	return reserved

func _crossroads_reach(reserved:Dictionary)->Dictionary:
	var domain:Dictionary=district_cells[0];var start:Vector2i=seats[0].entry
	if reserved.has(start) or not domain.has(start) or not can_walk(start):return {}
	var seen:Dictionary={start:0};var q:Array[Vector2i]=[start];var at:=0;var dirs:Array=HEX_DIRS if hex else SQUARE_DIRS
	while at<q.size():
		var p:Vector2i=q[at];at+=1
		for d:Vector2i in dirs:
			var c:=p+d
			if seen.has(c) or reserved.has(c) or not domain.has(c) or not can_walk(c):continue
			seen[c]=int(seen[p])+1;q.append(c)
	return seen

func _crossroads_contact(reached:Dictionary,center:Vector2i)->int:
	var best:=2147483647
	for c:Vector2i in area(center,3):
		if reached.has(c):best=mini(best,int(reached[c]))
	return best

func _crossroads_role_at(center:Vector2i,offsets:Array[Vector2i],reached:Dictionary)->bool:
	if not reached.has(center) or artery_cells.has(center):return false
	for d:Vector2i in offsets:
		var c:=center+d
		if not reached.has(c) or artery_cells.has(c):return false
		if neutral.any(func(flag):return distance(c-flag)<=1):return false
	return CrossFoot.perimeter(self,offsets,center).any(func(c):return reached.has(c))

func _crossroads_refine_yards(sets:Array,chosen:Array)->bool:
	var original:Array=chosen.duplicate();var base_reserved:Dictionary=_crossroads_reserved(original)
	var whole:Dictionary=_crossroads_reach({});var baseline:Dictionary=_crossroads_reach(base_reserved)
	if baseline.size()+base_reserved.size()!=whole.size():return false
	var roles:Array[String]=["farm","stable","woodlot","siege_workshop","barracks","market","housing","watchtower"]
	var footprints:Dictionary={}
	for kind:String in roles:footprints[kind]=CrossFoot.cells(self,kind,true,kind=="farm","valley_compact_hall_combat")
	var required:int=3 if player_count==4 else 4
	var tried:=0
	for pad:int in original.size():
		var local:Vector2i=original[pad]
		for replacement:Vector2i in sets[pad]:
			if replacement==local or distance(replacement-local)>3:continue
			if original.any(func(c):return c!=local and distance(replacement-c)<=2*yard_radius):continue
			tried+=1
			if tried>96:return false
			var trial:Array=original.duplicate();trial[pad]=replacement
			var reserved:Dictionary=_crossroads_reserved(trial);var reached:Dictionary=_crossroads_reach(reserved)
			if reserved.size()!=base_reserved.size() or reached.size()+reserved.size()!=whole.size():continue
			var valid:=true
			for stock:Dictionary in seats[0].resources:
				if _crossroads_contact(reached,stock.cell)>_crossroads_contact(baseline,stock.cell):valid=false;break
			if not valid:continue
			for c:Vector2i in trial:
				var center:Vector2i=seats[0].keep+seat_local(c,0)
				if not area(center,yard_radius+1).any(func(q):return distance(q-center)==yard_radius+1 and reached.has(q)):valid=false;break
			if not valid:continue
			var changed_centers:Dictionary={}
			for c:Vector2i in [local,replacement]:
				var center:Vector2i=seats[0].keep+seat_local(c,0)
				for q:Vector2i in area(center,yard_radius+5):changed_centers[q]=true
			for kind:String in roles:
				var offsets:Array[Vector2i]=footprints[kind];var gain:=0
				for center:Vector2i in changed_centers:
					gain+=int(_crossroads_role_at(center,offsets,reached))-int(_crossroads_role_at(center,offsets,baseline))
				var target:int=required if kind=="farm" or (player_count==6 and kind in ["stable","woodlot","siege_workshop"]) else 0
				if gain<target:valid=false;break
			if not valid:continue
			chosen[pad]=replacement
			return true
	return false

# Private fresh map only. D4 orbit eligibility and full dry reachability are
# measured against the actual allocated map, never simulated decoration.
func r192_apply_native_river(extra_protected:Dictionary)->bool:
	if hex or player_count!=4 or width!=257 or inner_ring!=20 or mirror_layout_id!=OPENLANDS_IDS[4] or landscape_profile!="plain" or not pond_cells.is_empty():return false
	var protected:Dictionary=extra_protected.duplicate()
	for c:Vector2i in artery_cells:protected[c]=true
	for home:Dictionary in district_cells:
		for c:Vector2i in home:protected[c]=true
	for footprint:Array in stock_mask.values():
		for c:Vector2i in footprint:protected[c]=true
	for footprint:Array in civic_keep_cells:
		for c:Vector2i in footprint:protected[c]=true
	for flag:Vector2i in neutral:
		for c:Vector2i in area(flag,3):protected[c]=true
	var before:=distances_from(seats[0].entry)
	var water:Dictionary={}
	var fresh:Dictionary={}
	for y:int in range(-23,24):
		for x:int in range(-23,24):
			var c:=Vector2i(x,y)
			var radial:=distance(c)
			var gate:=mini(absi(x),absi(y))
			if absi(radial-inner_ring)<=2 and gate>central_gate_half_width:
				if protected.has(c) or static_solid[index(c)]!=1 or solid[index(c)]!=1:return false
				water[c]=true
			elif absi(radial-inner_ring)==3 and gate>central_gate_half_width+1:
				var orbit:Dictionary={}
				for p:Vector2i in [c,Vector2i(c.y,c.x)]:
					for t:int in range(4):orbit[rotate(p,t)]=true
				var valid=true
				for q:Vector2i in orbit:
					if protected.has(q) or not can_walk(q) or static_solid[index(q)]!=0 or before[index(q)]<0:valid=false;break
				if valid:
					for q:Vector2i in orbit:fresh[q]=true
	if fresh.size()<64:return false
	for c:Vector2i in fresh:
		water[c]=true
		solid[index(c)]=1;static_solid[index(c)]=1
	for c:Vector2i in water:pond_cells[c]=-1
	var valid:=_index_river_components() and pond_centers.size()==4
	var after:=distances_from(seats[0].entry)
	var before_count:=0
	var after_count:=0
	for i:int in before.size():
		if before[i]>=0:before_count+=1
		if after[i]>=0:after_count+=1
		if before[i]>=0 and after[i]<0 and not fresh.has(decode(i)):valid=false
	if after_count!=before_count-fresh.size():valid=false
	for c:Vector2i in artery_cells:
		if not can_walk(c) or after[index(c)]<0:valid=false
	for c:Vector2i in water:
		for t:int in range(4):
			if not water.has(rotate(c,t)) or not water.has(rotate(Vector2i(c.y,c.x),t)):valid=false
	var report:=describe_teams()
	if not report.get("valid",false) or report.near_landmark_counts[0]!=report.near_landmark_counts[1]:valid=false
	for landmark:Dictionary in report.get("landmarks",[]):
		if landmark.steps_by_seat.any(func(n):return n<0):valid=false
		var opposite:int=landmark.opposed_landmark
		if opposite<0 or landmark.advantage_steps!=-report.landmarks[opposite].advantage_steps:valid=false
	if not valid:
		for c:Vector2i in fresh:solid[index(c)]=0;static_solid[index(c)]=0
		pond_cells.clear();pond_centers.clear();return false
	landscape_profile="river";mirror_layout_id=R192_RIVER_ID;r192_river_ready=true
	r192_river_receipt={"schema":"vc-r192-native-ring-river/1","water":water.size(),"new_blocked":fresh.size(),"components":pond_centers.size(),"dry_before":before_count,"dry_after":after_count,"protected":protected.size(),"normal_routes":report,"all_prior_dry_except_new_water_connected":true,"d4_exact":true}
	return true
