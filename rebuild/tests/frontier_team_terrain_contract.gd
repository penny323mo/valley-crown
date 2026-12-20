extends SceneTree

const Map=preload("res://frontier_map_layout.gd")
const Terrain=preload("res://frontier_team_terrain.gd")

func _initialize():call_deferred("run")

func run():
	for n in [2,4,6]:
		var layout=Map.new()
		assert(layout.setup(n))
		var before:PackedByteArray=layout.solid.duplicate()
		var start=Time.get_ticks_usec()
		var terrain=Terrain.new()
		var land=terrain.build(layout,0.85)
		var elapsed=Time.get_ticks_usec()-start
		root.add_child(land)
		assert(before==layout.solid)
		assert(land.get_child_count()==5)
		var visual=land.get_node("ContinuousLandscape")
		var m:Mesh=visual.mesh
		assert(m.get_surface_count()==1)
		var arrays:Array=m.surface_get_arrays(0)
		assert(arrays[Mesh.ARRAY_VERTEX].size()==7261)
		assert(arrays[Mesh.ARRAY_NORMAL][0].y>0.99)
		assert(arrays[Mesh.ARRAY_INDEX].size()==43164)
		for seat in layout.seats:
			for yard in seat.yards:
				var p=layout.world_position(yard,0.85)
				assert(terrain._ridge(p)==0.0)
			for node in seat.resources:
				var p=layout.world_position(node.cell,0.85)
				assert(terrain._ridge(p)==0.0)
		for name in ["ShoreFirs","ShoreTrunks","BankRocks"]:
			assert(land.get_node(name).multimesh.instance_count>0)
		print(JSON.stringify({"players":n,"vertices":arrays[Mesh.ARRAY_VERTEX].size(),"triangle_count":arrays[Mesh.ARRAY_INDEX].size()/3,
			"tree_layers":land.get_node("ShoreFirs").multimesh.instance_count,"rocks":land.get_node("BankRocks").multimesh.instance_count,
			"setup_ms":float(elapsed)*0.001,"drawables":land.get_child_count()}))
		land.free()
	quit()
