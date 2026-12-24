extends RefCounted
## Shapespark CC0 actual shrub branch cards, custom fruit shapes. Presentation only.
const DONOR="res://art/landscape/authentic-berry-shrub.glb"
const Original=preload("res://frontier_team_stock_art.gd")
static var foliage:Mesh
static var materials:Array[StandardMaterial3D]=[]
static var berry_mesh:Mesh
static var berry_mat:StandardMaterial3D
static func _load()->bool:
	if foliage!=null:return true
	var packed=load(DONOR) as PackedScene
	if packed==null:return false
	var source=packed.instantiate()
	for m in source.find_children("*","MeshInstance3D",true,false):
		if m.mesh!=null:foliage=m.mesh;break
	source.free()
	if foliage==null or foliage.get_surface_count()!=2:return false
	for i in foliage.get_surface_count():
		var m=foliage.surface_get_material(i) as StandardMaterial3D
		if m==null or m.albedo_texture==null:return false
		var finish=m.duplicate() as StandardMaterial3D
		finish.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		finish.alpha_scissor_threshold=.13
		finish.cull_mode=BaseMaterial3D.CULL_DISABLED
		finish.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		finish.roughness=.92
		finish.metallic_specular=.10
		materials.append(finish)
	var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var fruit=Original.new()
	# Red clustered berries are visible on several canopy shoulders, not a flat icon.
	for cluster in [Vector3(-.29,.45,.22),Vector3(-.24,.48,-.23),Vector3(.24,.37,.32),Vector3(.20,.36,-.31),Vector3(.05,.32,.51)]:
		for j in 5:
			var angle=TAU*float(j)/5.
			var p=cluster+Vector3(cos(angle)*.078,sin(float(j)*2.1)*.024,sin(angle)*.078)
			fruit.fruit(st,p,.056,Color("#d84a2a") if j%2==0 else Color("#f17d3a"))
	st.generate_normals();st.index();berry_mesh=st.commit()
	berry_mat=StandardMaterial3D.new();berry_mat.vertex_color_use_as_albedo=true
	berry_mat.roughness=.82;berry_mat.metallic_specular=.14
	return true
static func make(variant:int,at:Vector3)->Node3D:
	if not _load():return null
	var p=Node3D.new()
	p.name="AuthenticBerryThicket";p.set_meta("realm_photo_berry",true);p.position=at;p.rotation.y=.17+variant*.37
	var leaf=MeshInstance3D.new();leaf.mesh=foliage
	for i in materials.size():leaf.set_surface_override_material(i,materials[i])
	p.add_child(leaf)
	var fruit=MeshInstance3D.new();fruit.mesh=berry_mesh;fruit.material_override=berry_mat;p.add_child(fruit)
	return p
