extends RefCounted
# Simulation coordinates, with an actual river corridor crossing on the bridge.
const GAP_Y=Vector2(354,383)
const FORD_Y=Vector2(129,159)
const FORD=Vector2(451,144)
const BENDS=[Vector2(447,-108),Vector2(483,24),Vector2(447,156),Vector2(488.25,288),Vector2(513,380.4),Vector2(496.5,486),Vector2(575.7,618)]
var grid=AStarGrid2D.new()
var shallow=false
func _init(enable_ford:bool=false):
	shallow=enable_ford
	grid.region=Rect2i(2,5,92,42)
	grid.cell_size=Vector2(10,10)
	grid.diagonal_mode=AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	grid.update()
	for y in range(grid.region.position.y,grid.region.end.y):
		for x in range(grid.region.position.x,grid.region.end.x):
			var p=Vector2(x,y)*10
			if is_water(p):grid.set_point_solid(Vector2i(x,y))
			elif ford_ground(p):grid.set_point_weight_scale(Vector2i(x,y),1.30)
func ford_ground(p:Vector2)->bool:
	return shallow and p.y>=FORD_Y.x and p.y<=FORD_Y.y and p.distance_to(FORD)<42.0 and channel(p)
func movement_at(p:Vector2,mounted:bool)->float:
	if not ford_ground(p):return 1.0
	return 0.84 if mounted else 0.62
func is_water(p:Vector2)->bool:
	if (p.y>=GAP_Y.x and p.y<=GAP_Y.y) or ford_ground(p):return false
	return channel(p)
func channel(p:Vector2)->bool:
	for i in range(BENDS.size()-1):
		if Geometry2D.get_closest_point_to_segment(p,BENDS[i],BENDS[i+1]).distance_to(p)<30.0:return true
	return false
func nearest(p:Vector2)->Vector2i:
	var id=Vector2i((p/10.0).round()).clamp(grid.region.position,grid.region.end-Vector2i.ONE)
	if not grid.is_point_solid(id):return id
	var candidate=id
	var best=INF
	for y in range(-5,6):
		for x in range(-5,6):
			var k=id+Vector2i(x,y)
			if grid.region.has_point(k) and not grid.is_point_solid(k) and Vector2(k).distance_squared_to(p/10.0)<best:
				candidate=k;best=Vector2(k).distance_squared_to(p/10.0)
	return candidate
func route(a:Vector2,b:Vector2)->PackedVector2Array:
	var id=nearest(b)
	var final=b if not is_water(b) else Vector2(id)*10.0
	var straight=true
	for i in range(1,maxi(2,ceili(a.distance_to(final)/5)+1)):
		if is_water(a.lerp(final,float(i)/maxi(2,ceili(a.distance_to(final)/5)+1))):straight=false;break
	if straight:return PackedVector2Array([final])
	var path=grid.get_point_path(nearest(a),id)
	if not path.is_empty():path.append(final)
	return path
