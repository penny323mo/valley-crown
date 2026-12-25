extends "res://frontier_spacious_civic_atlas.gd"
## Regional-only reflected route projection. Original atlas untouched.
const River=preload("res://frontier_v12_meandering_river_match.gd")
var river_static_fields:Array=[]
func exact_map()->bool:
	return layout!=null and layout.get_script()==(River.River2 if layout.player_count==2 else River.River46) and layout.mirror_layout_id==River.RIVER_MAP_IDS.get(layout.player_count,"")
func static_masks():
	super.static_masks()
	if not exact_map() or river_static_fields.size()!=5*layout.player_count:return
	for row:Dictionary in river_static_fields:
		var f:Dictionary=row.record
		for q:Vector2i in layout.area(f.center,f.radius):static_open[layout.index(q)]=0
func routes_build()->bool:
	if not exact_map() or river_static_fields.size()!=5*layout.player_count:return false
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
	var reflected_openlands:bool=exact_map() and layout.player_count in [4,6] and layout.team_symmetry_layout()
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
	if not exact_map():return []
	var result:Array[Vector2i]=[]
	if points.is_empty():return result
	result.append(points[0]);var cursor:=0
	while cursor<points.size()-1:
		var next:=mini(points.size()-1,cursor+12)
		while next>cursor+1 and not regional_dense_clear(points[cursor],points[next],primary):next-=1
		if not regional_dense_clear(points[cursor],points[next],primary):return []
		result.append(points[next]);cursor=next
	return result

# Exact original mature raster construction with only River-specific scope.
func build_mature_roads(projected_wheel:bool=false)->bool:
	mature_atlas=null;mature_image=null;mature_width=0
	projected_wheel_image=null;projected_wheel_atlas=null;projected_wheel_bytes.clear()
	mature_bytes.clear();mature_curves.clear();mature_bends=0;mature_fallbacks=0;mature_samples=0
	if not ready or not exact_map() or layout.profile_id!="stronghold" or layout.resource_profile!="belt" or layout.landscape_profile!=River.RIVER_LANDSCAPE or layout.resource_pattern!=0:return false
	# Width and pixel budget bounded even if an experimental map grows.
	mature_width=layout.width*MATURE_SUBDIVISION
	if mature_width*mature_width>MATURE_PIXEL_LIMIT:return false
	mature_bytes.resize(mature_width*mature_width*4);mature_bytes.fill(0)
	if projected_wheel:
		projected_wheel_bytes.resize(mature_width*mature_width);projected_wheel_bytes.fill(0)
	var feeder_number:Dictionary={}
	var groups:Dictionary={}
	for route_id:int in routes.size():
		var route:Dictionary=routes[route_id]
		var points:Array=route.smooth
		var primary:bool=route.primary
		# Route-local, not world-coordinate phase. Mirror handedness flips
		# on reflected seat routes; no runtime RNG or mutable stock data.
		var phase_base:float=.73 if route.role=="crown" else (2.31 if route.role=="outer" else 1.19)
		var mirror:float=-1. if layout.mirrored_local_seat(route.seat) else 1.
		var group_index:int=-1
		if not primary:
			group_index=int(feeder_number.get(route.seat,0))
			feeder_number[route.seat]=group_index+1
		for ordinal:int in points.size()-1:
			var a:Vector2=layout.world_position(points[ordinal],unit)
			var b:Vector2=layout.world_position(points[ordinal+1],unit)
			var phase:float=phase_base+float(ordinal)*1.37
			var curved:=mature_segment_curve(a,b,primary,phase,mirror)
			if curved.size()<2:
				mature_bytes.clear();mature_curves.clear();return false
			var index:=mature_curves.size()
			mature_curves.append({"route":route_id,"ordinal":ordinal,"primary":primary,"a":a,"b":b,"points":curved,"phase_base":phase_base})
			if not primary:
				# Every geometrically corresponding seat must make the same
				# bend/fallback decision. Group only genuinely equivalent
				# authored endpoints, using the exact world rotation/reflection.
				var ca:=mature_canonical_world(a,route.seat)
				var cb:=mature_canonical_world(b,route.seat)
				var key:Vector3i=Vector3i(group_index,ordinal,route.smooth.size())
				if not groups.has(key):groups[key]=[]
				groups[key].append({"index":index,"a":ca,"b":cb})
	for members:Array in groups.values():
		for item:Dictionary in members:
			var rec:Dictionary=mature_curves[item.index]
			if rec.points.size()==2:continue
			var shared_fallback:=false
			for peer:Dictionary in members:
				if item.a.distance_to(peer.a)>.002 or item.b.distance_to(peer.b)>.002:continue
				if mature_curves[peer.index].points.size()==2:shared_fallback=true;break
			if shared_fallback:
				if not mature_world_line_clear(rec.a,rec.b,false):
					mature_bytes.clear();mature_curves.clear();return false
				rec.points=PackedVector2Array([rec.a,rec.b])
				mature_curves[item.index]=rec
				mature_fallbacks+=1
	# Raster after all seats' geometry has been reconciled.
	mature_bends=0
	var last_route:=-1
	var along:=0.
	for record:Dictionary in mature_curves:
		if record.route!=last_route:
			last_route=record.route;along=0.
		var curved:PackedVector2Array=record.points
		if curved.size()>2:mature_bends+=1
		for k:int in curved.size()-1:
			var leg_a:Vector2=curved[k];var leg_b:Vector2=curved[k+1]
			mature_raster_leg(leg_a,leg_b,record.primary,record.phase_base,along)
			along+=leg_a.distance_to(leg_b)
	# ImageTexture is generated once at build; no mip chain or per-frame rebuild.
	mature_image=Image.create_from_data(mature_width,mature_width,false,Image.FORMAT_RGBA8,mature_bytes)
	if mature_image==null:return false
	mature_atlas=ImageTexture.create_from_image(mature_image)
	if projected_wheel:
		projected_wheel_image=Image.create_from_data(mature_width,mature_width,false,Image.FORMAT_R8,projected_wheel_bytes)
		if projected_wheel_image!=null:projected_wheel_atlas=ImageTexture.create_from_image(projected_wheel_image)
	projected_wheel_bytes.clear()
	# Keep receipts/texture but release independent raster buffer.
	mature_bytes.clear()
	return mature_atlas!=null

