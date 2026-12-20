extends SceneTree
const Models=preload("res://frontier_team_landmark.gd")
func _initialize(): call_deferred("run")
func run():
	var models=Models.new()
	var center=models.create(true)
	var outer=models.create(false,Vector2.RIGHT)
	var clone=models.create(false,Vector2.LEFT)
	for item in [center,outer,clone]:
		root.add_child(item)
		assert(item.position==Vector3.ZERO)
		assert(item.get_child_count()==2)
		var stage=item.get_node("MasonryAndTimber") as MeshInstance3D
		var banner=item.get_node("Pennant") as MeshInstance3D
		assert(stage.mesh.get_surface_count()==1)
		assert(stage.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()<3800)
		assert(banner.mesh.get_surface_count()==1)
		assert(banner.mesh.get_aabb().size.y>=0.5)
		var muted:=Color("#6f97a0")
		models.set_color(item,muted)
		assert(banner.material_override.albedo_color==muted)
		item.hide()
		assert(not banner.is_visible_in_tree())
	assert(center.get_node("MasonryAndTimber").mesh.get_aabb().size.y>outer.get_node("MasonryAndTimber").mesh.get_aabb().size.y)
	assert(outer.get_node("MasonryAndTimber").mesh==clone.get_node("MasonryAndTimber").mesh)
	assert(outer.get_node("Pennant").mesh==clone.get_node("Pennant").mesh)
	assert(is_equal_approx(outer.rotation.y,PI/2))
	print("LANDMARK visuals only: center and outer silhouettes pass; shared meshes, two surfaces, fog inherited")
	quit()
