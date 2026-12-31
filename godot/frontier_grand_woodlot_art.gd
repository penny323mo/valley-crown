extends RefCounted
## Four finite physical timber bundles represented by four real textured pines.
## Trees and stock depletion schedule are unchanged. R205 optional genuine
## licensed fresh stump replaces only the old 8-sided cylinder prop.
const STUMP_SOURCE="res://art/native-r205-woodlot/tevy-tree-stump-fresh-lod1-standard.glb"
const STUMP_TRIANGLES:int=2500
const STUMP_SOURCE_SIZE=Vector3(1.147,.630,1.208)
# Bounds smaller than each existing managed-pine slot. Four nonoverlapping
# roots fit the unchanged 2.60 x 2.35 native display floor; center and
# ground anchor stay exactly at each prior cylinder base.
const STUMP_MAX=Vector3(.36,.20,.36)
static var stump_pack:PackedScene
static var stump_source_checked:bool=false

func _r205_corners(b:AABB)->Array[Vector3]:
	var out:Array[Vector3]=[]
	for x:float in [b.position.x,b.end.x]:
		for y:float in [b.position.y,b.end.y]:
			for z:float in [b.position.z,b.end.z]:out.append(Vector3(x,y,z))
	return out

func _r205_stump(holder:Node3D,local:Vector3,index:int)->Node3D:
	if not stump_source_checked:
		stump_source_checked=true
		if ResourceLoader.exists(STUMP_SOURCE,"PackedScene"):stump_pack=ResourceLoader.load(STUMP_SOURCE,"PackedScene") as PackedScene
	if stump_pack==null:return null
	var authored:=stump_pack.instantiate() as Node3D
	if authored==null:return null
	# Separate wrapper preserves all actual imported authored transforms,
	# even if the importer promotes the sole mesh node into scene root.
	var root:=Node3D.new()
	root.visible=false;holder.add_child(root);root.add_child(authored)
	var meshes:Array=root.find_children("*","MeshInstance3D",true,false)
	if meshes.size()!=1:
		root.free();return null
	var bounds:=AABB();var first:=true;var tris:int=0;var roles:Dictionary={}
	for child:Node in root.find_children("*","Node",true,false):
		if child is CollisionObject3D or child is Camera3D or child is Light3D or child is AnimationPlayer:
			root.free();return null
	for node:MeshInstance3D in meshes:
		if node.mesh==null:
			root.free();return null
		for slot:int in node.mesh.get_surface_count():
			if node.mesh.surface_get_primitive_type(slot)!=Mesh.PRIMITIVE_TRIANGLES:
				root.free();return null
			var a:Array=node.mesh.surface_get_arrays(slot)
			var ids=a[Mesh.ARRAY_INDEX]
			var count:int=ids.size() if ids!=null and not ids.is_empty() else a[Mesh.ARRAY_VERTEX].size()
			var mat:=node.get_active_material(slot) as StandardMaterial3D
			if count<=0 or count%3!=0 or mat==null or mat.resource_name!="tree_stump_fresh_lod1" or mat.albedo_texture==null or mat.normal_texture==null or mat.roughness_texture==null or mat.ao_texture==null:
				root.free();return null
			# Current source converter proves original publisher LOD1 maps:
			# color1024, normal320, ORM128. These are not original 2K;
			# do not fabricate texture quality or accept a wrong material.
			if mat.albedo_texture.get_size()!=Vector2(1024,1024) or mat.normal_texture.get_size()!=Vector2(320,320) or mat.roughness_texture.get_size()!=Vector2(128,128) or mat.ao_texture.get_size()!=Vector2(128,128):
				root.free();return null
			tris+=int(count/3);roles[mat.resource_name]=true
		var rel:Transform3D=root.global_transform.affine_inverse()*node.global_transform
		for corner:Vector3 in _r205_corners(node.mesh.get_aabb()):
			var pos:Vector3=rel*corner
			if first:bounds=AABB(pos,Vector3.ZERO);first=false
			else:bounds=bounds.expand(pos)
		# Same no-shadow policy as four original managed pines; original
		# cylinder cast a shadow, retain it for actual stump.
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	if first or tris!=STUMP_TRIANGLES or roles.is_empty() or bounds.size.distance_to(STUMP_SOURCE_SIZE)>.06:
		root.free();return null
	var factor:float=minf(STUMP_MAX.x/bounds.size.x,minf(STUMP_MAX.y/bounds.size.y,STUMP_MAX.z/bounds.size.z))
	if not is_finite(factor) or factor<=0. or factor>1.:
		root.free();return null
	var origin:=Vector3(bounds.get_center().x,bounds.position.y,bounds.get_center().z)
	root.transform=Transform3D(Basis.from_scale(Vector3.ONE*factor),local-origin*factor)
	var fitted:=bounds.size*factor
	if fitted.x>STUMP_MAX.x+.0001 or fitted.y>STUMP_MAX.y+.0001 or fitted.z>STUMP_MAX.z+.0001:
		root.free();return null
	# No collision/query nodes added. Native stock and cells are untouched.
	root.name="R205AuthenticCutStump%d"%index
	root.set_meta("r205_native_source_triangles",tris)
	root.set_meta("r205_actual_fitted_size",fitted)
	root.set_meta("r205_actual_model_roles",roles.keys())
	return root

func build(parent:Node3D,at:Vector3,flora)->Node3D:
	if not flora.load_assets():return null
	var holder:=Node3D.new();holder.name="ManagedWoodlot";holder.position=at;parent.add_child(holder)
	var ground:=MeshInstance3D.new();ground.name="ManagedForestFloor"
	var plane:=PlaneMesh.new();plane.size=Vector2(2.60,2.35);ground.mesh=plane;ground.position.y=.045
	var soil:=StandardMaterial3D.new();soil.albedo_texture=flora.ground();soil.albedo_color=Color("#b4a787");soil.roughness=.96;soil.uv1_scale=Vector3(1.8,1.8,1)
	ground.material_override=soil;holder.add_child(ground)
	var trees:Array[MeshInstance3D]=[];var stumps:Array[Node3D]=[]
	for i:int in 4:
		var local:=Vector3(-.62 if i%2==0 else .62,0,-.55 if i<2 else .55)
		var tree:MeshInstance3D=flora.tree(holder,local)
		if tree==null:holder.queue_free();return null
		tree.name="ManagedPine%d"%i;tree.scale=Vector3.ONE*.65;tree.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;trees.append(tree)
		var authored:Node3D=_r205_stump(holder,local,i)
		if authored==null:
			var stump:=MeshInstance3D.new();stump.name="CutStump%d"%i
			var cylinder:=CylinderMesh.new();cylinder.height=.14;cylinder.top_radius=.08;cylinder.bottom_radius=.10;cylinder.radial_segments=8;cylinder.rings=0
			stump.mesh=cylinder;stump.position=local+Vector3.UP*.07;stump.material_override=flora.bark
			holder.add_child(stump);authored=stump
		stumps.append(authored)
	holder.set_meta("trees",trees);holder.set_meta("stumps",stumps)
	update(holder,32)
	return holder
func update(holder:Node3D,remaining:int):
	var trees:Array=holder.get_meta("trees",[]);var stumps:Array=holder.get_meta("stumps",[])
	var count:=clampi(ceili(float(remaining)/8.),0,4)
	for i:int in trees.size():trees[i].visible=i<count;stumps[i].visible=i>=count
