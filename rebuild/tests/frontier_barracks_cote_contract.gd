extends SceneTree
const Settlement=preload("res://frontier_settlement.gd")
func _initialize():
	call_deferred("run")
func run():
	var holder:=Node3D.new()
	root.add_child(holder)
	var lib:=Settlement.new()
	for team in [0,1]:
		var origin:=Vector3(team*7,0,4)
		var model:=lib.build(holder,origin,"barracks",team)
		assert(model!=null and model.position==origin)
		var cote:=model.get_node("BarracksSignalCote") as MeshInstance3D
		var mesh:=cote.mesh
		assert(mesh.get_surface_count()==1 and mesh.get_faces().size()==378)
		var bounds:=mesh.get_aabb()
		assert(bounds.position.x>-1.31 and bounds.end.x<1.31)
		assert(bounds.position.z>-.60 and bounds.end.z<.60)
		assert(bounds.position.y<1.04 and bounds.end.y>2.08 and bounds.end.y<2.14)
		var colors:=mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR] as PackedColorArray
		assert(colors.has(Color("#4b899e") if team==0 else Color("#ac6848")))
		assert(cote.get_child_count()==0)
	var stable:=lib.build(holder,Vector3.ZERO,"stable",0)
	assert(stable!=null and not stable.has_node("BarracksSignalCote"))
	print("Authored Barracks Signal Cote: original host anchor and plan, two team fabrics, 126 tris / one surface")
	quit()
