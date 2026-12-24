extends RefCounted
## Four finite physical timber bundles represented by four real textured pines.
## The source is the existing licensed CC0 atlas/bark and original Flora mesh.
func build(parent:Node3D,at:Vector3,flora)->Node3D:
	if not flora.load_assets():return null
	var holder:=Node3D.new();holder.name="ManagedWoodlot";holder.position=at;parent.add_child(holder)
	var ground:=MeshInstance3D.new();ground.name="ManagedForestFloor"
	var plane:=PlaneMesh.new();plane.size=Vector2(2.60,2.35);ground.mesh=plane;ground.position.y=.045
	var soil:=StandardMaterial3D.new();soil.albedo_texture=flora.ground();soil.albedo_color=Color("#b4a787");soil.roughness=.96;soil.uv1_scale=Vector3(1.8,1.8,1)
	ground.material_override=soil;holder.add_child(ground)
	var trees:Array[MeshInstance3D]=[];var stumps:Array[MeshInstance3D]=[]
	for i:int in 4:
		var local:=Vector3(-.62 if i%2==0 else .62,0,-.55 if i<2 else .55)
		var tree:MeshInstance3D=flora.tree(holder,local)
		if tree==null:holder.queue_free();return null
		tree.name="ManagedPine%d"%i;tree.scale=Vector3.ONE*.65;tree.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;trees.append(tree)
		var stump:=MeshInstance3D.new();stump.name="CutStump%d"%i
		var cylinder:=CylinderMesh.new();cylinder.height=.14;cylinder.top_radius=.08;cylinder.bottom_radius=.10;cylinder.radial_segments=8;cylinder.rings=0
		stump.mesh=cylinder;stump.position=local+Vector3.UP*.07;stump.material_override=flora.bark
		holder.add_child(stump);stumps.append(stump)
	holder.set_meta("trees",trees);holder.set_meta("stumps",stumps)
	update(holder,32)
	return holder
func update(holder:Node3D,remaining:int):
	var trees:Array=holder.get_meta("trees",[]);var stumps:Array=holder.get_meta("stumps",[])
	var count:=clampi(ceili(float(remaining)/8.),0,4)
	for i:int in trees.size():trees[i].visible=i<count;stumps[i].visible=i>=count
