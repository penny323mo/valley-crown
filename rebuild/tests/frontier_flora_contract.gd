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
	var rock=f.boulder(n,Vector3(2,0,1),0.80,0)
	if rock==null or rock.mesh.get_aabb().size.y<=0.2:
		printerr("natural rock missing or flat");quit(1);return
	if f.rocks.is_empty():
		var a=f.erosion_rocks[0].surface_get_arrays(0)
		var b=f.erosion_rocks[1].surface_get_arrays(0)
		if f.erosion_rocks.size()!=5 or a[Mesh.ARRAY_VERTEX]==b[Mesh.ARRAY_VERTEX] or a[Mesh.ARRAY_COLOR].size()!=a[Mesh.ARRAY_VERTEX].size():
			printerr("fallback rock layouts lost variant or material");quit(1);return
	print("FLORA_OK variants=",f.trees.size()," surfaces=",o.mesh.get_surface_count()," vertices=",count," heights=",heights," licensed_ground=",f.ground().get_size())
	quit(0)
