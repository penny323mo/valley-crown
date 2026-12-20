extends SceneTree
func _initialize():call_deferred("run")

func hits(vertices:PackedVector3Array,a:Vector3,b:Vector3)->Array[Vector3]:
	var found:Array[Vector3]=[]
	for i in range(0,vertices.size(),3):
		var p=Geometry3D.segment_intersects_triangle(a,b,vertices[i],vertices[i+1],vertices[i+2])
		if p!=null:found.append(p)
	return found

func run():
	var realm=load("res://realm.tscn").instantiate()
	root.add_child(realm)
	var keep=realm.buildings.get_node("WestWatchCompound") as Node3D
	assert(keep.position==realm.field(realm.Match.SITES[0]))
	assert(keep in realm.site_props[0] and keep not in realm.site_props[4])
	assert(keep.has_node("FoundationContact"))
	var watch=keep.get_node("WatchAndGateCourt") as MeshInstance3D
	var rear=keep.get_node("RearBoundaryWall") as MeshInstance3D
	var shell=watch.mesh.get_faces()
	assert(watch.mesh.get_surface_count()==1 and rear.mesh.get_surface_count()==1)
	assert(watch.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
	var bounds=watch.mesh.get_aabb().merge(rear.mesh.get_aabb())
	assert(bounds.position.x>=-1.438 and bounds.end.x<=1.047)
	assert(bounds.position.z>=-1.174 and bounds.end.z<=0.503)
	assert(bounds.position.y>=-0.001 and bounds.end.y<=2.451)
	assert(rear.mesh.get_aabb().end.z<=0.05)
	for y in [0.55,0.74,0.82]:
		assert(hits(shell,Vector3(0.14,y,0.53),Vector3(0.14,y,-0.14)).is_empty(),"Gate must be a real open arch at this height: "+str(y))
	assert(not hits(shell,Vector3(0.51,0.55,0.53),Vector3(0.51,0.55,-0.14)).is_empty(),"Jamb must actually be present")
	assert(not hits(shell,Vector3(0.14,0.93,0.53),Vector3(0.14,0.93,-0.14)).is_empty(),"Arch has a keystone at normal height")
	var roof=hits(shell,Vector3(-0.60,2.45,-0.49),Vector3(-0.60,1.77,-0.49))
	assert(roof.any(func(p):return p.y>1.95 and p.y<2.25),"Off-axis ray cannot pass through the slate roof")
	print("Original watch compound: eaves, real aperture, crown, floor outline and old fog ownership verified; graphical shadow requires render check")
	quit()
