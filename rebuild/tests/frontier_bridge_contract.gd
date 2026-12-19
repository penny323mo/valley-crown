extends SceneTree
const Grid=preload("res://frontier_grid.gd")
func _initialize():call_deferred("run")
func run():
	var r=load("res://realm.tscn").instantiate()
	root.add_child(r)
	var bridge=r.get_node("CentralClapperBridge") as MeshInstance3D
	assert(bridge!=null and bridge.mesh.get_surface_count()==1)
	assert(r.map_props.any(func(p):return p.visual==bridge and p.point==r.Match.SITES[2]))
	var a=bridge.mesh.get_aabb()
	assert(a.position.x <= -1.42 and a.end.x >= 2.20 and a.end.x <= 2.25)
	assert(a.end.y<0.45 and a.end.y>0.39)
	var grid=Grid.new(true)
	var verts=bridge.mesh.get_faces()
	assert(verts.size()/3<1450)
	for v in verts:
		if v.y<=0.075:continue
		var board:Vector2=r.board(v)
		assert(board.y<Grid.GAP_Y.x or board.y>Grid.GAP_Y.y,"No high masonry inside any legal bridge lane")
		assert(grid.channel(board),"Raised masonry stays within the existing river/build-blocked footprint")
	for x in range(-30,183,6):
		for z in [3.03,3.12,3.45,3.73,3.83]:
			var p=Vector2(480.0+float(x)/100.0*33.0,255.0+float(z)*33.0)
			assert(not grid.is_water(p) and grid.movement_at(p,false)==1.0)
	for left in [true,false]:
		var u=Vector2(350,369) if left else Vector2(638,369)
		var v=Vector2(638,369) if left else Vector2(350,369)
		assert(grid.route(u,v)==PackedVector2Array([v]),"Bridge must remain straight and traversable both directions")
	assert(grid.ford_ground(Grid.FORD) and grid.movement_at(Grid.FORD,false)==0.62)
	print("Central causeway: native envelope, ",verts.size()/3," triangles, west/east route retained and north ford unaffected")
	quit()
