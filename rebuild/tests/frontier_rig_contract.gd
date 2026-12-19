extends SceneTree
const U=preload("res://frontier_units.gd")
func _initialize():call_deferred("run")
func run():
	var p=Node3D.new();root.add_child(p)
	for kind in ["spear","bow","labor"]:
		var unit=U.build(kind,0,p)
		assert(unit!=null)
		assert(int(unit.get_meta("wardrobe_parts",0))==(0 if kind=="bow" else 2))
		var a=unit.get_meta("rig_anim")
		assert(a.has_animation("idle") and a.has_animation("walk"))
		if kind=="labor":
			assert(a.has_animation("carry_walk") and a.has_animation("gather_food") and a.has_animation("gather_wood"))
			U.update_labor(unit,{"carry":6.0,"phase":"home","load":0.0,"kind":0},Vector3.ZERO)
			U.update_labor(unit,{"carry":6.0,"phase":"home","load":0.0,"kind":0},Vector3.ONE)
			assert(a.current_animation=="carry_walk")
		else:
			assert(a.has_animation("attack"))
			U.update_troop(unit,{"wait":0.94},Vector3.ZERO);assert(a.current_animation=="attack")
	var mounted=U.build("horse",1,p)
	assert(mounted!=null and mounted.has_node("Selection"))
	print("Rig runtime checks passed")
	quit()
