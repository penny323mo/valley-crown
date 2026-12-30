extends SceneTree
## Asset import/resource binding only. No game scene, model, input, GPU or screenshot.
func _initialize():
	_run.call_deferred()
func _run():
	var result:Dictionary={"schema":"vc-r79-title-asset-import-binding/1","native_engine":Engine.get_version_info().string,"actual_pixels":false,"actual_gpu":false,"gameplay":false,"source_asset":"res://art/native-r76-title/tevy-castle-keep-lod1-standard.glb"}
	var packed:=load(result.source_asset) as PackedScene
	if packed==null:
		result["pass"]=false
		print("R79_TITLE_ASSET_IMPORT_PROOF "+JSON.stringify(result))
		quit(1)
		return
	var holder:=Node3D.new()
	root.add_child(holder)
	var castle:=packed.instantiate() as Node3D
	holder.add_child(castle)
	var nodes:=castle.find_children("*","MeshInstance3D",true,false)
	if castle is MeshInstance3D:nodes.push_front(castle)
	var count:=0
	var triangles:=0
	var material_names:Array[String]=[]
	var detail:Array=[]
	var combined:=AABB()
	var bounds_ok:=false
	var structural:=false
	for n:Node in nodes:
		var mi:=n as MeshInstance3D
		if mi==null or mi.mesh==null:continue
		count+=1
		var b:=mi.global_transform*mi.get_aabb()
		combined=combined.merge(b) if bounds_ok else b
		bounds_ok=true
		for i in mi.mesh.get_surface_count():
			var a:Array=mi.mesh.surface_get_arrays(i)
			var indices:PackedInt32Array=a[Mesh.ARRAY_INDEX]
			var vertices:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
			var tris:=indices.size()/3 if not indices.is_empty() else vertices.size()/3
			triangles+=int(tris)
			var mat:=mi.mesh.surface_get_material(i) as StandardMaterial3D
			if mat==null:continue
			var name:=mat.resource_name
			if not name in material_names:material_names.append(name)
			if name=="stone_l1":structural=true
			var pixels:=Vector2.ZERO
			if mat.albedo_texture!=null:pixels=mat.albedo_texture.get_size()
			detail.append({"node":String(mi.name),"slot":i,"material":name,"triangles":tris,"texture_pixels":[pixels.x,pixels.y]})
	var icon:=load("res://art/native-r76-title/royal-emblem.png") as Texture2D
	var artwork:=load("res://art/native-r76-title/valley-title-artwork.webp") as Texture2D
	var icon_size:=icon.get_size() if icon!=null else Vector2.ZERO
	var art_size:=artwork.get_size() if artwork!=null else Vector2.ZERO
	var expected_min:=Vector3(-16.20000076,-.05103232,-12.0993824)
	var expected_max:=Vector3(16.20000076,27.80076178,12.30012638)
	var bounds_correct:=bounds_ok and combined.position.distance_to(expected_min)<.005 and combined.end.distance_to(expected_max)<.005
	result.merge({"actual_mesh_nodes":count,"actual_triangles":triangles,"actual_material_names":material_names,"actual_material_slots":detail,"actual_structural_stone_l1":structural,"actual_bounds_min":[combined.position.x,combined.position.y,combined.position.z],"actual_bounds_max":[combined.end.x,combined.end.y,combined.end.z],"actual_bounds_match_source":bounds_correct,"actual_logo_dimensions":[icon_size.x,icon_size.y],"actual_keyart_dimensions":[art_size.x,art_size.y],"pass":count==8 and triangles==15600 and structural and bounds_correct and icon_size==Vector2(180,180) and art_size==Vector2(1599,900)})
	print("R79_TITLE_ASSET_IMPORT_PROOF "+JSON.stringify(result))
	holder.queue_free()
	quit(0 if result.pass else 1)
