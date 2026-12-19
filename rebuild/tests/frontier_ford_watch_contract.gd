extends SceneTree
const Grid=preload("res://frontier_grid.gd")
func _initialize():call_deferred("run")
func run():
	var r=load("res://realm.tscn").instantiate()
	root.add_child(r)
	var ford=r.get_node("NorthernGravelFord") as MeshInstance3D
	var model=ford.get_node("NorthFordWatchRuin") as MeshInstance3D
	assert(model!=null and model.mesh.get_surface_count()==1)
	assert(r.map_props.any(func(p):return p.visual==ford and p.point==Grid.FORD))
	var watch_point:Vector2=r.board(model.global_position)
	assert(r.map_props.any(func(p):return p.visual==model and p.point==watch_point))
	var shell=model.mesh.get_faces()
	assert(shell.size()/3<1000)
	for vertex in shell:
		if vertex.y<=0.040:continue
		var p:Vector2=r.board(model.global_transform*vertex)
		assert(r.route_grid.is_water(p),"Raised watch masonry must not displace usable ford or shoreline: "+str(p))
	assert(model.mesh.get_aabb().end.y>1.15)
	r.begin("wardens")
	r.scout.reset();r.apply_fog()
	assert(not ford.is_visible_in_tree() and not model.is_visible_in_tree())
	r.scout.step(0,[{"pos":Grid.FORD,"radius":20.0}],true);r.apply_fog()
	assert(ford.is_visible_in_tree() and not model.is_visible_in_tree())
	r.scout.reset()
	r.scout.step(0,[{"pos":watch_point,"radius":20.0}],true);r.apply_fog()
	assert(not ford.is_visible_in_tree() and not model.is_visible_in_tree())
	r.scout.step(0,[{"pos":Grid.FORD,"radius":60.0}],true);r.apply_fog()
	assert(model.is_visible_in_tree())
	r.scout.step(0,[],true);r.apply_fog()
	assert(r.scout.state(Grid.FORD)==r.Scout.EXPLORED and model.is_visible_in_tree())
	assert(r.route_grid.movement_at(Grid.FORD,false)==0.62 and r.route_grid.movement_at(Grid.FORD,true)==0.84)
	print("North watchpoint: ",shell.size()/3," tris; all raised geometry over already-blocked water, former ford visibility and wading intact")
	quit()
