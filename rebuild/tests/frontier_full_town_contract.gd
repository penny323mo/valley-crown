extends SceneTree
## Reserve every build footprint, then measure routes as if all yards were filled.
## The solo live Realm has its own navigation; this tests generated team maps.

const Layout=preload("res://frontier_map_layout.gd")
var checks:=0
var failures:=0

func _initialize():call_deferred("run")

func verify(passed:bool,context:String):
	checks+=1
	if not passed:
		failures+=1
		printerr(context)

func reachable_edges(g, p:Vector2i, ring:int, from:PackedInt32Array)->int:
	var count:=0
	for c in g.area(p,ring):
		if g.distance(c-p)==ring and g.can_walk(c) and from[g.index(c)]>=0:
			count+=1
	return count

func run():
	for count in [2,4,6]:
		var g=Layout.new()
		verify(g.setup(count),"Missing expected map size")
		var original:Array[PackedInt32Array]=[]
		for seat in g.seats:original.append(g.distances_from(seat.entry))
		var filled:=0
		for seat in g.seats:
			for p in seat.yards:
				for c in g.area(p,g.yard_radius):
					verify(g.can_walk(c),"Town footprint overlap or pre-existing blocker at "+str(c))
					g.solid[g.index(c)]=1
				filled+=1
		var min_yard_edges:=9999
		var min_resource_edges:=9999
		var max_rival_detour:=0
		var max_flag_detour:=0
		var critical:Array=[]
		for id in count:
			var seat:Dictionary=g.seats[id]
			var from:PackedInt32Array=g.distances_from(seat.entry)
			var outer:PackedInt32Array=g.distances_from(seat.entry,true)
			var resource_edges:Array=[]
			var yard_edges:Array=[]
			var flag_steps:Array=[]
			var nearest_rival:=9999
			var nearest_rival_outer:=9999
			for y in seat.yards:
				var edges:=reachable_edges(g,y,g.yard_radius+1,from)
				verify(edges>=4,"Occupied yard loses meaningful egress at seat "+str(id))
				min_yard_edges=mini(min_yard_edges,edges)
				yard_edges.append(edges)
			for node in seat.resources:
				var edges:=reachable_edges(g,node.cell,3,from)
				verify(edges>=4,"A fully built town chokes off a starting resource at seat "+str(id))
				min_resource_edges=mini(min_resource_edges,edges)
				resource_edges.append(edges)
			for flag in g.neutral:
				var k:int=g.index(flag)
				var added:int=from[k]-original[id][k]
				verify(from[k]>=0 and added>=0 and added<=8,"A fully built town chokes flag movement at seat "+str(id))
				max_flag_detour=maxi(max_flag_detour,added)
				flag_steps.append(from[k])
			for other in count:
				if g.seats[other].team==seat.team:continue
				var k:int=g.index(g.seats[other].entry)
				var added:int=from[k]-original[id][k]
				verify(from[k]>0 and outer[k]>0 and added>=0 and added<=12,"A fully built town chokes rival or flanking route at seat "+str(id))
				if from[k]>0:nearest_rival=mini(nearest_rival,from[k])
				if outer[k]>0:nearest_rival_outer=mini(nearest_rival_outer,outer[k])
				max_rival_detour=maxi(max_rival_detour,added)
			flag_steps.sort()
			critical.append([yard_edges,resource_edges,flag_steps,nearest_rival,nearest_rival_outer])
		var half:int=int(count) >> 1
		for i in half:
			verify(critical[i]==critical[i+half],"Opposing town positions differ after both teams build out")
		print(JSON.stringify({"players":count,"all_yards_filled":filled,"min_yard_exit_cells":min_yard_edges,
			"min_reachable_resource_edge_cells":min_resource_edges,"max_neutral_route_extra_steps":max_flag_detour,
			"max_rival_route_extra_steps":max_rival_detour}))
	var negative=Layout.new()
	negative.setup(6)
	var resource:Vector2i=negative.seats[0].resources[0].cell
	for c in negative.area(resource,3):negative.solid[negative.index(c)]=1
	verify(reachable_edges(negative,resource,3,negative.distances_from(negative.seats[0].entry))==0,
		"The audit must detect deliberate obstruction around a resource")
	print(JSON.stringify({"checks":checks,"failures":failures,"scope":"all generated map construction yards occupied"}))
	quit(0 if failures==0 else 1)
