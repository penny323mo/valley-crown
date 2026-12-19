extends SceneTree
const Settlement=preload("res://frontier_settlement.gd")

func _initialize():call_deferred("run")

func run():
	var creator=Settlement.new()
	var holder=Node3D.new()
	root.add_child(holder)
	var roof_count=0
	for role in ["cottage","barracks","stable","storehouse"]:
		var position=Vector3(3,0,-2)
		var building=creator.build(holder,position,role,1 if role=="cottage" else 0)
		if not building or building.position!=position or not building.has_node("FoundationContact") or not building.has_node("WornDoorApron"):
			printerr("Missing grounded role or shifted placement: ",role)
			quit(1)
			return
		for mesh in building.find_children("*","MeshInstance3D",true,false):
			if not mesh.mesh:continue
			for i in mesh.mesh.get_surface_count():
				var source=mesh.mesh.surface_get_material(i) as StandardMaterial3D
				if source==null:continue
				var name=source.resource_name.to_lower()
				if not name.contains("thatch") and not name.contains("tile_red"):continue
				var revised=mesh.get_surface_override_material(i) as StandardMaterial3D
				if revised==null or not revised.albedo_color.v<source.albedo_color.v or revised.albedo_texture!=source.albedo_texture:
					printerr("Roof contrast not applied with original texture: ",name)
					quit(1)
					return
				roof_count+=1
	if roof_count<3:
		printerr("No material overrides on the authored roofs")
		quit(1)
		return
	var realm=load("res://realm.tscn").instantiate()
	root.add_child(realm)
	var compound=realm.buildings.get_node_or_null("WestWatchCompound")
	var commons=realm.buildings.get_node_or_null("WestCommons") as MeshInstance3D
	if compound==null or commons==null or compound.position!=realm.field(realm.Match.SITES[0]) or commons not in realm.site_props[0]:
		printerr("The authored watch compound lost its position or owned commons")
		quit(1)
		return
	var back_wall=compound.get_node_or_null("RearBoundaryWall") as MeshInstance3D
	if back_wall==null or (back_wall.transform*back_wall.mesh.get_aabb()).end.z>0.05:
		printerr("Watch compound masonry intrudes into the front village approach")
		quit(1)
		return
	if commons in realm.site_props[4]:
		printerr("The west commons must not be disclosed by visibility at the east site")
		quit(1)
		return
	if commons.position!=compound.position or commons.mesh==null or commons.mesh.get_surface_count()!=1:
		printerr("West commons must be anchored to the keep and use one ground surface")
		quit(1)
		return
	var commons_bounds=commons.transform*commons.mesh.get_aabb()
	var east_approach=Vector2(-7,1)
	var footprint=Rect2(Vector2(commons_bounds.position.x,commons_bounds.position.z),Vector2(commons_bounds.size.x,commons_bounds.size.z))
	if not is_equal_approx(commons_bounds.position.y,0.019) or commons_bounds.size.y>0.0001 or not footprint.has_point(east_approach):
		printerr("Commons support mesh must reach the east road approach at grade")
		quit(1)
		return
	var workshop=realm.buildings.get_node_or_null("WestLoadingWorkshop")
	var position=compound.position+Vector3(-0.50,0,1.77)
	if workshop==null or workshop.position!=position or not workshop.has_node("FoundationContact") or workshop not in realm.site_props[0] or position not in realm.obstacles:
		printerr("Workshop must remain grounded at the original west stockyard anchor, retain fog ownership and block its existing footprint")
		quit(1)
		return
	print("Grounding role checks passed: 4, checked roof surfaces: ",roof_count,", compound and commons same fog group; flat road approach")
	quit(0)
