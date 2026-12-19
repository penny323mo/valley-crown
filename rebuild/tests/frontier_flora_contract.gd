extends SceneTree
const Flora=preload("res://frontier_flora.gd")
func _initialize():call_deferred("run")
func run():
	var f=Flora.new()
	if not f.load_assets() or f.ground()==null:printerr("missing licensed assets");quit(1);return
	var n=Node3D.new();root.add_child(n)
	var o=f.tree(n,Vector3.ZERO)
	var heights=[]
	for m in f.trees:heights.append(m.get_aabb().size.y)
	var count=0
	for i in o.mesh.get_surface_count():
		count+=o.mesh.surface_get_array_len(i)
	print("FLORA_OK variants=",f.trees.size()," surfaces=",o.mesh.get_surface_count()," vertices=",count," heights=",heights," licensed_ground=",f.ground().get_size())
	quit(0)
