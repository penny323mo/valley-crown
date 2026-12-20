extends SceneTree
const Landmark=preload("res://frontier_team_landmark.gd")
func _initialize():
	call_deferred("run")

func fail(msg:String):
	printerr(msg)
	quit(1)

func run():
	var factory=Landmark.new()
	var center=factory.create(true,Vector2.ZERO)
	var clone=factory.create(true,Vector2.RIGHT)
	var outer=factory.create(false,Vector2.LEFT)
	for item in [center,clone,outer]:root.add_child(item)
	var court=center.get_node("MasonryAndTimber") as MeshInstance3D
	var cloth=center.get_node("Pennant") as MeshInstance3D
	var roadside=outer.get_node("MasonryAndTimber") as MeshInstance3D
	var stone=court.mesh.get_aabb()
	var silk=cloth.mesh.get_aabb()
	if center.position!=Vector3.ZERO or center.rotation!=Vector3.ZERO or center.get_child_count()!=2:
		fail("Court must retain its neutral anchor and the old two-surface node API");return
	if not is_equal_approx(clone.rotation.y,PI/2) or clone.get_node("MasonryAndTimber").mesh!=court.mesh:
		fail("Court must reuse geometry under existing orientation API");return
	if court.mesh.get_surface_count()!=1 or cloth.mesh.get_surface_count()!=1 or roadside.mesh.get_surface_count()!=1:
		fail("Court decoration may not add draw surfaces");return
	if stone.position.y< -0.001 or stone.end.y>3.151 or stone.size.x>2.43 or stone.size.z>3.84:
		fail("Court art escaped the existing anchor envelope: "+str(stone));return
	if silk.size.x<1.21 or silk.size.x>1.42 or silk.size.y<1.03 or silk.size.z<0.32:
		fail("Canvas no longer has a broad, physically canted silhouette: "+str(silk));return
	var stone_index:int=court.mesh.surface_get_array_index_len(0)
	var canvas_index:int=cloth.mesh.surface_get_array_index_len(0)
	if stone_index<1800 or stone_index>2450 or canvas_index<95 or canvas_index>145:
		fail("Unexpected geometry or draw budget: "+str([stone_index,canvas_index]));return
	var vertices:PackedVector3Array=court.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var stone_colors:PackedColorArray=court.mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR]
	var count=0
	var grains:Dictionary={}
	for i in vertices.size():
		var p=vertices[i]
		if absf(p.x)<0.18 and p.y>0.45 and p.y<1.10 and p.z> -0.87 and p.z< -0.54:
			fail("A face seals the central arch aperture: "+str(p));return
		if p.y>1.35 and p.y<1.65 and p.z> -0.86 and p.z< -0.55:count+=1
		grains[stone_colors[i].to_html()]=true
	if count<20 or grains.size()<9:
		fail("No full voussoir silhouette or masonry value separation");return
	var tint=Color("#73949c")
	factory.set_color(center,tint)
	if cloth.material_override.albedo_color!=tint:
		fail("Existing ownership tint must still reach the pennant");return
	center.hide()
	if cloth.is_visible_in_tree() or court.is_visible_in_tree() or not outer.is_visible_in_tree():
		fail("Visibility still belongs to the existing independent landmark fog");return
	print(JSON.stringify({"triangle_indices":[stone_index,canvas_index],"mesh_extents":str(stone),"cloth_extents":str(silk),
		"masonry_values":grains.size(),"arch_crown_vertices":count,"scope":"actual geometry only; no camera or gameplay changes"}))
	quit(0)
