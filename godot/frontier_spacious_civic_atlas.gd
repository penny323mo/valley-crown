extends RefCounted
## Immutable static geography art only. No Match, live stock/actors, current
## placements, sight, economy, or time. All route centres actual physical
## static terrain; surface decoration never modifies navigation.
const OPENLANDS_MAP=preload("res://frontier_v9_openlands_lab.gd")
var layout
var unit:float
var static_open:=PackedByteArray()
var atlas:ImageTexture
var legal_mask:ImageTexture
var image:Image
var exact_cpu_legal_image:Image
var routes:Array[Dictionary]=[]
var ready:=false
var primary_segments:=0
var minor_segments:=0

# Optional static, three-times-resolution road artwork. Existing image,
# atlas, legal_mask and road_at() remain the canonical minimap API.
const MATURE_SUBDIVISION:=3
const MATURE_PIXEL_LIMIT:=1500000
var mature_atlas:ImageTexture
var mature_image:Image
var mature_width:=0
var mature_bytes:=PackedByteArray()
var mature_curves:Array[Dictionary]=[]
var mature_bends:=0
var mature_fallbacks:=0
var mature_samples:=0
# Optional exact-G projection without round endpoint cap artefacts.
var projected_wheel_image:Image
var projected_wheel_atlas:ImageTexture
var projected_wheel_bytes:=PackedByteArray()

func can_walk(c:Vector2i)->bool:
	return layout.distance(c)<layout.radius and static_open[layout.index(c)]==1

func cell_at(p:Vector2)->Vector2i:
	var w:=p/unit
	if not layout.hex:return Vector2i(roundi(w.x),roundi(w.y))
	var r:=w.y/(sqrt(3.)*.5);var q:=w.x-r*.5;var s:=-q-r
	var rounded:=Vector3(roundf(q),roundf(r),roundf(s));var delta:=(rounded-Vector3(q,r,s)).abs()
	if delta.x>delta.y and delta.x>delta.z:rounded.x=-rounded.y-rounded.z
	elif delta.y>delta.z:rounded.y=-rounded.x-rounded.z
	return Vector2i(int(rounded.x),int(rounded.y))

func static_masks():
	# Reconstruct exact original authored finite stock masks without
	# reading mutable stock_mask/stock_cover/solid/reclaimed.
	static_open.resize(layout.width*layout.width);static_open.fill(0)
	for i in static_open.size():static_open[i]=int(layout.static_solid[i]==0)
	for seat in layout.seats:
		for role in seat.resources.size():
			var record:Dictionary=seat.resources[role]
			var tight:bool=layout.player_count in [4,6] and record.kind!=1 and not (layout.player_count==6 and role==2)
			for c:Vector2i in layout.area(record.cell,1 if tight else 2):static_open[layout.index(c)]=0

func tree(origin:Vector2i)->PackedInt32Array:
	var previous:=PackedInt32Array();previous.resize(static_open.size());previous.fill(-1)
	if not can_walk(origin):return previous
	var dirs:Array=layout.HEX_DIRS if layout.hex else layout.SQUARE_DIRS
	var queue:=PackedInt32Array([layout.index(origin)]);previous[queue[0]]=queue[0]
	var cursor:=0
	while cursor<queue.size():
		var index:int=queue[cursor];cursor+=1
		var p:Vector2i=layout.decode(index)
		for delta:Vector2i in dirs:
			var c:=p+delta
			if not can_walk(c):continue
			var j:int=layout.index(c)
			if previous[j]>=0:continue
			previous[j]=index;queue.append(j)
	return previous

func path(origin:Vector2i,target:Vector2i,previous:PackedInt32Array)->Array[Vector2i]:
	var result:Array[Vector2i]=[]
	if layout.distance(target)>=layout.radius or previous[layout.index(target)]<0:return result
	var index:int=layout.index(target);var start:int=layout.index(origin)
	for step in previous.size():
		result.append(layout.decode(index))
		if index==start:result.reverse();return result
		index=previous[index]
		if index<0:break
	return []

func line_clear(a:Vector2i,b:Vector2i,primary:bool)->bool:
	var wa:Vector2=layout.world_position(a,unit);var wb:Vector2=layout.world_position(b,unit)
	var steps:=maxi(1,ceili(wa.distance_to(wb)/(.20*unit)))
	for i in range(steps+1):
		var c:=cell_at(wa.lerp(wb,float(i)/steps))
		if not can_walk(c) or (primary and not layout.artery_cells.has(c)):return false
	return true

func smooth_route(points:Array,primary:bool)->Array[Vector2i]:
	var result:Array[Vector2i]=[]
	if points.is_empty():return result
	result.append(points[0]);var cursor:=0
	while cursor<points.size()-1:
		# Short bounded greedy smoothing; every sample remains within
		# actual static traversable/reserved cells, no fake diagonal shortcut.
		var next:=mini(points.size()-1,cursor+12)
		while next>cursor+1 and not line_clear(points[cursor],points[next],primary):next-=1
		if not line_clear(points[cursor],points[next],primary):return []
		result.append(points[next]);cursor=next
	return result

func append_route(points:Array,primary:bool,seat:int,role:String)->bool:
	var smooth:=smooth_route(points,primary)
	if smooth.size()<2:return false
	routes.append({"points":points.duplicate(),"smooth":smooth,"primary":primary,"seat":seat,"role":role})
	if primary:primary_segments+=smooth.size()-1
	else:minor_segments+=smooth.size()-1
	return true

func routes_build()->bool:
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
	var reflected_openlands:bool=layout.get_script()==OPENLANDS_MAP and ((layout.player_count==4 and layout.mirror_layout_id==OPENLANDS_MAP.OPENLANDS_IDS[4] and layout.valley_square_team_layout()) or (layout.player_count==6 and layout.mirror_layout_id==OPENLANDS_MAP.OPENLANDS_IDS[6] and layout.valley_hex_team_layout()))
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

func raster_segment(a:Vector2,b:Vector2,primary:bool):
	var half:float=1.50 if primary else .80
	var lo:=Vector2i(floori((minf(a.x,b.x)-half)/unit)+layout.radius,floori((minf(a.y,b.y)-half)/unit)+layout.radius)
	var hi:=Vector2i(ceili((maxf(a.x,b.x)+half)/unit)+layout.radius,ceili((maxf(a.y,b.y)+half)/unit)+layout.radius)
	var segment:=b-a
	for y in range(maxi(0,lo.y),mini(layout.width-1,hi.y)+1):
		for x in range(maxi(0,lo.x),mini(layout.width-1,hi.x)+1):
			var p:=Vector2(x-layout.radius,y-layout.radius)*unit
			var c:=cell_at(p)
			if not can_walk(c) or (primary and not layout.artery_cells.has(c)):continue
			var t:=clampf((p-a).dot(segment)/maxf(.0001,segment.length_squared()),0.,1.)
			var distance:=p.distance_to(a+t*segment)
			if distance>=half:continue
			var v:=1.-smoothstep(half*.31,half,distance)
			var old:=image.get_pixel(x,y)
			if primary:old.r=maxf(old.r,v)
			else:old.g=maxf(old.g,v)
			image.set_pixel(x,y,old)

func patch(p:Vector2,centre:Vector2,radii:Vector2,phase:float)->float:
	var local:Vector2=(p-centre)/radii
	var radius:float=local.length()
	# Max wave amplitude is .17; beyond 1.30 even the most negative
	# wave yields >1.12. That original smoothstep is exactly 1.0,
	# so a distant patch contributes precisely zero without two trig calls.
	if radius>1.30:return 0.
	var wave:=.10*sin(p.x*.42+p.y*.28+phase)+.07*cos(p.x*.32-p.y*.50-phase)
	return 1.-smoothstep(.52,1.12,radius+wave)

func _macro_origins()->Array[Vector2]:
	var origins:Array[Vector2]=[]
	for seat in layout.seats:origins.append(layout.world_position(seat.keep,unit))
	return origins

func macro(p:Vector2)->Vector2:
	return _macro_with_origins(p,_macro_origins())

func _macro_with_origins(p:Vector2,origins:Array[Vector2])->Vector2:
	var best:=INF;var origin:=Vector2.ZERO
	for at:Vector2 in origins:
		var d:=p.distance_squared_to(at)
		if d<best:best=d;origin=at
	# All four local patch centres plus their largest nonzero physical
	# radius are inside 22m: max is sqrt(11²+6²)+1.30*6.6 <21.12m.
	# An ordinary nonzero origin provides an orthonormal local basis.
	# The generous remaining margin preserves the exact zero even at
	# float precision; keep the existing zero-origin fallback semantics.
	if origin!=Vector2.ZERO and best>22.*22.:return Vector2.ZERO
	var inward:Vector2=-origin.normalized();var across:=inward.orthogonal();var rel:=p-origin
	var local:=Vector2(rel.dot(inward),rel.dot(across))
	var meadow:=maxf(patch(local,Vector2(1,6.2),Vector2(6.2,4.6),.6),patch(local,Vector2(-9,-5.5),Vector2(5.8,5.1),2.2)*.76)
	var fallow:=maxf(patch(local,Vector2(3,-6.6),Vector2(6.4,4.8),1.7),patch(local,Vector2(-11,6),Vector2(6.6,5.0),.8)*.70)
	return Vector2(meadow,fallow)

func build(map_layout,scale_unit:float)->bool:
	layout=map_layout;unit=scale_unit;ready=false
	routes.clear();primary_segments=0;minor_segments=0
	if layout.profile_id not in ["spacious","stronghold"]:return false
	static_masks()
	if not routes_build():return false
	image=Image.create(layout.width,layout.width,false,Image.FORMAT_RGBA8);image.fill(Color(0,0,0,0))
	var legality:=Image.create(layout.width,layout.width,false,Image.FORMAT_R8);legality.fill(Color.BLACK)
	for i in static_open.size():
		var c:Vector2i=layout.decode(i)
		if can_walk(c):legality.set_pixelv(c+Vector2i.ONE*layout.radius,Color(1. if layout.artery_cells.has(c) else .5,0,0))
	# Exact unchanging seat geometry for this synchronous atlas raster only.
	# No persistent map state or memoized world/fog data.
	var macro_origins:=_macro_origins()
	for y in layout.width:
		for x in layout.width:
			var p:=Vector2(x-layout.radius,y-layout.radius)*unit
			var m:=_macro_with_origins(p,macro_origins);image.set_pixel(x,y,Color(0,0,m.x,m.y))
	for route:Dictionary in routes:
		var points:Array=route.smooth
		for i in points.size()-1:raster_segment(layout.world_position(points[i],unit),layout.world_position(points[i+1],unit),route.primary)
	exact_cpu_legal_image=legality # Exact same original pre-upload image, retained locally only.
	atlas=ImageTexture.create_from_image(image);legal_mask=ImageTexture.create_from_image(legality)
	ready=true
	return true

# Every subsegment is verified against the immutable static walk mask.
# This is a second visual path, not a replacement for actual unit paths.
func mature_world_line_clear(a:Vector2,b:Vector2,primary:bool)->bool:
	# Match the independent test grid, plus denser conservative sampling.
	# Hex boundaries grazed by a sub-cell bend can be narrower than 0.125 cells.
	for stride:float in [.06,.019]:
		var n:=maxi(1,ceili(a.distance_to(b)/(stride*unit)))
		for i:int in range(n+1):
			var c:=cell_at(a.lerp(b,float(i)/n))
			if not can_walk(c) or (primary and not layout.artery_cells.has(c)):return false
	return true

func mature_texel_world(x:int,y:int)->Vector2:
	return ((Vector2(x,y)+Vector2.ONE*.5)/float(MATURE_SUBDIVISION)-Vector2.ONE*(float(layout.radius)+.5))*unit

func mature_world_texel(p:Vector2)->Vector2:
	return (p/unit+Vector2.ONE*(float(layout.radius)+.5))*float(MATURE_SUBDIVISION)-Vector2.ONE*.5

func mature_segment_curve(a:Vector2,b:Vector2,primary:bool,phase:float,mirror:float)->PackedVector2Array:
	var distance:=a.distance_to(b)
	var normal:=a.direction_to(b).orthogonal()
	var steps:=clampi(ceili(distance/(.75*unit)-.0001),2,48)
	var amplitude:=minf((.36 if primary else .55)*unit,distance*.13)
	var points:=PackedVector2Array([a])
	if distance<2.0*unit-.0001:
		points.append(b)
		return points if mature_world_line_clear(a,b,primary) else PackedVector2Array()
	for i:int in range(1,steps):
		var t:=float(i)/steps
		var lateral:=amplitude*mirror*sin(PI*t)*sin(phase+TAU*t*.62)
		points.append(a.lerp(b,t)+normal*lateral)
	points.append(b)
	for i:int in points.size()-1:
		if not mature_world_line_clear(points[i],points[i+1],primary):
			mature_fallbacks+=1
			return PackedVector2Array([a,b]) if mature_world_line_clear(a,b,primary) else PackedVector2Array()
	mature_bends+=1
	return points

func mature_put(at:int,channel:int,value:float):
	if value<=0.:return
	var byte:=clampi(roundi(value*255.),0,255)
	if byte>mature_bytes[at+channel]:mature_bytes[at+channel]=byte

# Scan only each short curve leg's bounded rectangle, not every pixel for
# every route. Existing legal mask prevents even an antialiased pixel from
# becoming a new blocked/reserved road cell. Channel contract:
# R=reserved broad worn bed G=reserved pair of wheel ruts
# B=reserved disintegrating verge A=walkable narrow feeder trail.
func mature_raster_leg(a:Vector2,b:Vector2,primary:bool,phase:float,along:float):
	var max_half:=1.58 if primary else .78
	var lo:=mature_world_texel(Vector2(minf(a.x,b.x),minf(a.y,b.y))-Vector2.ONE*max_half).floor()
	var hi:=mature_world_texel(Vector2(maxf(a.x,b.x),maxf(a.y,b.y))+Vector2.ONE*max_half).ceil()
	var segment:=b-a
	var factor:=maxf(.000001,segment.length_squared())
	var leg:=segment.length()
	for y:int in range(maxi(0,int(lo.y)),mini(mature_width-1,int(hi.y))+1):
		for x:int in range(maxi(0,int(lo.x)),mini(mature_width-1,int(hi.x))+1):
			mature_samples+=1
			var p:=mature_texel_world(x,y)
			var c:=cell_at(p)
			if not can_walk(c) or (primary and not layout.artery_cells.has(c)):continue
			var raw_t:float=(p-a).dot(segment)/factor
			var t:=clampf(raw_t,0.,1.)
			var distance:=p.distance_to(a+segment*t)
			if distance>max_half:continue
			var u:float=along+t*leg
			# Continuous route-length phase survives short raster-leg boundaries.
			var ripple:=.075*sin(2.1*u+phase)+.045*sin(4.6*u-phase)
			var at: int=(y*mature_width+x)*4
			if primary:
				var ridge:float=distance+ripple
				var bed:float=(1.-smoothstep(.91,1.41,ridge))*(.58+.42*smoothstep(.05,.32,distance))
				var rut_width:float=.45+.055*sin(u*1.42+phase)
				# Two narrow ridges measured perpendicular to the centreline;
				# the grass median is never a new gameplay reservation.
				var wheel:float=(1.-smoothstep(.10,.25,abs(distance-rut_width)))*(1.-smoothstep(.91,1.22,ridge))
				var verge:float=smoothstep(.83,1.06,ridge)*(1.-smoothstep(1.18,1.57,ridge))
				verge*=.53+.47*(.5+.5*sin(u*2.9+phase))
				mature_put(at,0,bed)
				mature_put(at,1,wheel)
				# The old distance has a round endpoint cap. Neighboring
				# short legs feed their longitudinal cap distance into
				# the lateral wheel max, painting over the grass median.
				# For this optional channel only, accept perpendicular
				# distance along the true existing leg, never its cap.
				if not projected_wheel_bytes.is_empty() and raw_t>=0. and raw_t<=1.:
					var slot:int=y*mature_width+x
					var candidate:int=clampi(roundi(wheel*255.),0,255)
					if candidate>projected_wheel_bytes[slot]:projected_wheel_bytes[slot]=candidate
				mature_put(at,2,verge)
			else:
				var trail:float=(1.-smoothstep(.12,.71,distance+ripple*.55))*(.77+.23*sin(u*1.24+phase))
				mature_put(at,3,trail)

func mature_canonical_world(p:Vector2,seat:int)->Vector2:
	var q:=p.rotated(-float(layout.seat_turns(seat))*TAU/(6. if layout.hex else 4.))
	if layout.mirrored_local_seat(seat):q.y=-q.y
	return q

func build_mature_roads(projected_wheel:bool=false)->bool:
	mature_atlas=null;mature_image=null;mature_width=0
	projected_wheel_image=null;projected_wheel_atlas=null;projected_wheel_bytes.clear()
	mature_bytes.clear();mature_curves.clear();mature_bends=0;mature_fallbacks=0;mature_samples=0
	if not ready or layout.profile_id!="stronghold" or layout.resource_profile!="belt" or layout.landscape_profile!="plain" or layout.resource_pattern!=0:return false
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

func road_at(p:Vector2,cell:Vector2i)->Vector2:
	if not ready or not can_walk(cell):return Vector2.ZERO
	var uv:Vector2=p/unit+Vector2.ONE*float(layout.radius)
	var x:=clampi(roundi(uv.x),0,layout.width-1);var y:=clampi(roundi(uv.y),0,layout.width-1)
	var t:=image.get_pixel(x,y)
	return Vector2(t.r if layout.artery_cells.has(cell) else 0.,t.g)
