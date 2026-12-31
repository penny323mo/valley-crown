extends "res://frontier_spacious_civic_atlas.gd"
## Regional-only reflected route projection. Original atlas untouched.
const RegionalMap=preload("res://frontier_v10_openlands_regional_geometry_v2.gd")
func routes_build()->bool:
	if layout==null or layout.get_script()!=RegionalMap or layout.mirror_layout_id!=RegionalMap.OPENLANDS_IDS.get(layout.player_count, ""):return false
	for seat in layout.player_count:
		for i in layout.artery_paths[seat].size():
			var points:Array=layout.artery_paths[seat][i]
			if not append_route(points,true,seat,"crown" if i==0 else "outer"):return false
	# Compute only one canonical static initial feeder tree, rotate true
	# physical resource contact routes for every symmetric seat.
	var entry:Vector2i=layout.seats[0].entry;var previous:=tree(entry)
	var feeders:Array=[]
	for role in layout.seats[0].resources.size():
		var record:Dictionary=layout.seats[0].resources[role]
		var tight:bool=layout.player_count in [4,6] and record.kind!=1 and not (layout.player_count==6 and role==2)
		var radius:=1 if tight else 2
		var best:Array=[]
		for q:Vector2i in layout.area(record.cell,radius+1):
			if layout.distance(q-record.cell)!=radius+1 or not can_walk(q):continue
			var found:=path(entry,q,previous)
			if not found.is_empty() and (best.is_empty() or found.size()<best.size()):best=found
		if best.is_empty():return false
		feeders.append(best)
	# City resources use actual reflected seat transforms, not uniformly
	# rotated world coordinates. Seat0 itself may be reflected. Undo its
	# local reflection (an involution), then apply the actual recipient
	# seat transform. This changes art route placement only: no model,
	# stock, terrain, resource mask, sight or navigation writes.
	var city:bool=layout.mirror_layout_id in ["valley_estates_v1","valley_estates_square_v1","valley_estates_hex_v1"]
	# Exact new Openlands square/hex maps retain the original reflected
	# seat-local geometry, despite their intentionally new map identities.
	# Do not widen old model/codec scope or other experimental layouts.
	var reflected_openlands:bool=layout.get_script()==RegionalMap and ((layout.player_count==4 and layout.mirror_layout_id==RegionalMap.OPENLANDS_IDS[4] and layout.valley_square_team_layout()) or (layout.player_count==6 and layout.mirror_layout_id==RegionalMap.OPENLANDS_IDS[6] and layout.valley_hex_team_layout()))
	city=city or reflected_openlands
	for seat in layout.player_count:
		for role in feeders.size():
			var points:Array=feeders[role]
			var actual:Array[Vector2i]=[]
			for c:Vector2i in points:
				if city:
					var canonical:=c
					# The canonical seat has actual turn 0 in all qualified maps.
					if layout.seat_turns(0)!=0:return false
					if layout.mirrored_local_seat(0):
						canonical=Vector2i(c.x+c.y,-c.y) if layout.hex else Vector2i(c.x,-c.y)
					actual.append(layout.seat_local(canonical,seat))
				else:actual.append(layout.rotate(c,layout.seat_turns(seat)))
			if city:
				var record:Dictionary=layout.seats[seat].resources[role]
				var tight:bool=layout.player_count in [4,6] and record.kind!=1 and not (layout.player_count==6 and role==2)
				var radius:=1 if tight else 2
				if actual.is_empty() or actual[0]!=layout.seats[seat].entry or layout.distance(actual[-1]-record.cell)!=radius+1:return false
			if not append_route(actual,false,seat,"resource_feeder"):return false
	return true


## Only the exact wider six-seat Regional geometry needs the stricter
## shortcut test. Keep old 2/4 art byte-equivalent and all authoritative
## authored path cells untouched. Dense mature-world legality is a second
## necessary test, never a weaker path or clipping workaround.
func regional_dense_clear(a:Vector2i,b:Vector2i,primary:bool)->bool:
	return line_clear(a,b,primary) and mature_world_line_clear(layout.world_position(a,unit),layout.world_position(b,unit),primary)

func smooth_route(points:Array,primary:bool)->Array[Vector2i]:
	if layout==null or layout.get_script()!=RegionalMap or layout.player_count!=6:return super.smooth_route(points,primary)
	var result:Array[Vector2i]=[]
	if points.is_empty():return result
	result.append(points[0]);var cursor:=0
	while cursor<points.size()-1:
		var next:=mini(points.size()-1,cursor+12)
		while next>cursor+1 and not regional_dense_clear(points[cursor],points[next],primary):next-=1
		if not regional_dense_clear(points[cursor],points[next],primary):return []
		result.append(points[next]);cursor=next
	return result
