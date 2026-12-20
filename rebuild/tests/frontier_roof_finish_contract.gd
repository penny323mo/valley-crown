extends SceneTree

const Roof = preload("res://frontier_roof.gd")

func _initialize():
	call_deferred("run")

func run():
	for clay in [false,true]:
		var holder := Node3D.new()
		root.add_child(holder)
		var roof := Roof.new()
		roof.tile_field(-0.975,0.975,Vector3(0,1.402,-0.292),1.0,0.48,0.453,2.1)
		roof.tile_field(-0.975,0.975,Vector3(0,1.402,-0.292),-1.0,0.469,0.453,0.4)
		roof.attach(holder,clay)
		var roof_mesh: ArrayMesh = (holder.get_node("WeatheredRoof") as MeshInstance3D).mesh
		assert(roof_mesh.get_surface_count() == 1, "Roof planes and verge boards must use one opaque draw.")
		assert(roof_mesh.get_faces().size() == 48, "Expected two uninterrupted slopes, with an eave and two finished verges each.")
		var b := roof_mesh.get_aabb()
		assert(is_equal_approx(b.position.x,-0.975) and is_equal_approx(b.end.x,0.975))
		assert(is_equal_approx(b.position.z,-0.761) and is_equal_approx(b.end.z,0.188))
		assert(is_equal_approx(b.end.y,1.402), "No floating edge above the original ridge.")
		var data := roof_mesh.surface_get_arrays(0)
		var colors: PackedColorArray = data[Mesh.ARRAY_COLOR]
		var indices: PackedInt32Array = data[Mesh.ARRAY_INDEX]
		var normals: PackedVector3Array = data[Mesh.ARRAY_NORMAL]
		var counts := [0,0,0,0,0]
		for i in indices.size():
			assert(is_equal_approx(normals[indices[i]].length(),1.0))
			if colors[indices[i]].r < 0.5:
				assert(normals[indices[i]].y > 0.0, "Slope must face up, with back-face culling intact.")
				counts[0] += 1
			elif normals[indices[i]].x > 0.99:
				counts[1] += 1
			elif normals[indices[i]].x < -0.99:
				counts[2] += 1
			elif normals[indices[i]].z > 0.99:
				counts[3] += 1
			elif normals[indices[i]].z < -0.99:
				counts[4] += 1
		assert(counts == [12,12,12,6,6], "Both verges and eaves must face outward.")
		var mat := roof_mesh.surface_get_material(0) as ShaderMaterial
		assert(is_equal_approx(float(mat.get_shader_parameter("clay")),1.0 if clay else 0.0))
		holder.free()
	print("Roof finish: closed outward-facing verges and eaves, preserved authored bounds, no extra surfaces, distinct slate/clay uniforms.")
	quit()
