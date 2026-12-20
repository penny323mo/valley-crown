extends SceneTree
func _initialize():call_deferred("run")
const THREE=["barracks","stable","cottage"]
func run():
	var scene=load("res://realm.tscn").instantiate()
	root.add_child(scene)
	scene.set_process(false)
	scene.begin("riders")
	var plot_counts:Array[int]=[]
	var resource_routes:Array=[]
	for team in 2:
		var home:int=team*4
		var at:Vector2=scene.Match.SITES[home]
		var legal:int=0
		for x in range(-180,181,6):
			for z in range(-180,181,6):
				var delta:=Vector2(x,z)
				if delta.length_squared()>180.0*180.0:continue
				var point:Vector2=at+delta
				if scene.clear_plot(scene.field(point),"stable"):legal+=1
		plot_counts.append(legal)
		assert(legal>=900,"Each capital needs at least 900 sampled viable stable centres; samples are not distinct plots")
		var paths:Array[float]=[]
		for kind in 3:
			var resource:Vector2=scene.labor.gathering_point(team,home,kind)
			var route:PackedVector2Array=scene.route_grid.route(at,resource)
			assert(not route.is_empty() and route[-1].distance_to(resource)<0.1)
			var distance:float=0.0
			var prev:=at
			for p in route:
				assert(not scene.route_grid.is_water(p))
				distance+=prev.distance_to(p);prev=p
			paths.append(snappedf(distance,0.01))
		resource_routes.append(paths)
		# Actually register a three-building footprint in independent dry zones.
		var inward:float=1.0 if team==0 else -1.0
		var anchors=[at+Vector2(inward*84.0,-114),at+Vector2(inward*119.0,122),at+Vector2(inward*164.0,4)]
		var placed:Array[Vector3]=[]
		for i in THREE.size():
			var p:Vector3=scene.field(anchors[i])
			assert(scene.clear_plot(p,THREE[i]),"Expected open home shoulder: %s %s" % [team,THREE[i]])
			assert(placed.all(func(other):return p.distance_to(other)>=2.55),"Independent construction footprints")
			scene.add_foundation(p,THREE[i],team)
			placed.append(p)
			assert(not scene.clear_plot(p,THREE[i]))
		var center_road:Vector2=at+Vector2(inward*76.0,4)
		var passage:PackedVector2Array=scene.route_grid.route(at,center_road)
		assert(not passage.is_empty() and passage[-1].distance_to(center_road)<0.1)
		assert(placed.all(func(other):return other.distance_to(scene.field(center_road))>=2.5))
	assert(resource_routes[0]==resource_routes[1])
	assert(scene.Match.STOCK[0]==scene.Match.STOCK[4])
	assert(not scene.clear_plot(scene.field(Vector2(455,296)),"stable"),"River is still not buildable")
	print(JSON.stringify({"large_plot_candidates":plot_counts,"sample_board_step":6,"radius":180,"starter_resource_routes":resource_routes,"stock":scene.Match.STOCK[0],"reserved_footprints":3}))
	quit()
