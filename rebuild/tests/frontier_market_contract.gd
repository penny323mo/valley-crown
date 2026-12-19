extends SceneTree
func _initialize():call_deferred("run")
func run():
	var r=load("res://realm.tscn").instantiate()
	root.add_child(r)
	var at:Vector3=r.field(r.Match.SITES[0])+Vector3(1.7,0,-1.25)
	var hall=r.buildings.get_node("WestMarketHall") as Node3D
	assert(hall.position==at and is_equal_approx(hall.rotation.y,-0.54))
	assert(hall in r.site_props[0] and hall not in r.site_props[4])
	assert(r.obstacles.count(at)==1)
	assert(hall.has_node("FoundationContact") and hall.has_node("WornDoorApron"))
	var body=hall.get_node("MasonryAndOpenMarket").mesh as ArrayMesh
	var roof=hall.get_node("WeatheredRoof").mesh as ArrayMesh
	var b=body.get_aabb().merge(roof.get_aabb())
	assert(b.position.x>=-1.02 and b.end.x<=1.02 and b.position.z>=-0.811 and b.end.z<=0.811 and b.position.y>=0.0 and b.end.y<=1.445)
	assert(body.get_surface_count()==1 and roof.get_surface_count()==1)
	var vertices=body.get_faces()
	var outside=Vector3(0.48,0.44,0.75)
	var inside=Vector3(0.48,0.44,0.21)
	for i in range(0,vertices.size(),3):
		assert(Geometry3D.segment_intersects_triangle(outside,inside,vertices[i],vertices[i+1],vertices[i+2])==null,"Hall right bay needs a real opening")
	print("Market authored: footprint inside original rear building, one reserved obstacle, west-only art, grounded, open right bay; ",vertices.size()/3," body triangles")
	quit()
