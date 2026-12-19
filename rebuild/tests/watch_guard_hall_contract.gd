extends SceneTree
func _initialize():
	call_deferred("run")

func run():
	var scene = load("res://realm.tscn").instantiate()
	root.add_child(scene)
	scene.set_process(false)
	scene.begin("wardens")
	var at = Vector3(-8,0,2.4)
	scene.production_building("barracks",at,scene.buildings,0)
	var hall = scene.buildings.get_node_or_null("WatchGuardHall")
	if hall == null or hall.position != at or hall.get_child_count() != 5 or not hall.has_node("WeatheredRoof") or not hall.has_node("FoundationContact"):
		printerr("Barracks anchor, cloth or foundation mismatch")
		quit(1);return
	for slot in [0,1,2]:
		var inst = hall.get_child(slot)
		var mesh = inst.mesh
		if not mesh is ArrayMesh or mesh.get_surface_count() != 1 or mesh.surface_get_array_len(0) <= 10:
			printerr("Barracks geometry incomplete");quit(1);return
		var bounds = mesh.get_aabb()
		var radius = scene.BUILD["barracks"].radius
		for i in range(8):
			var q = bounds.get_endpoint(i)
			if Vector2(q.x,q.z).length() > radius or q.y < -0.04 or q.y > 1.9:
				printerr("Barracks geometry exceeds gameplay envelope: ",q);quit(1);return
	print("Original Watch hall: exact placement and bounded three-surface asset")
	quit()
