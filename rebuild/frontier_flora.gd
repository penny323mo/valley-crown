extends RefCounted
# Compact original geometry using Poly Haven CC0 photograph-derived needles,
# bark, forest floor and six scanned rock variants. See LANDSCAPE-CREDITS.md.
const ASSET_ROOT="res://art/landscape/"
var trees:Array[ArrayMesh]=[]
var rocks:Array[Mesh]=[]
var needle:StandardMaterial3D
var bark:StandardMaterial3D
var ready=false
func load_assets()->bool:
	if ready:return true
	for name in ["pine_atlas.png","pine_bark.jpg","forest.jpg"]:
		if not ResourceLoader.exists(ASSET_ROOT+name):return false
	needle=StandardMaterial3D.new()
	needle.albedo_texture=load(ASSET_ROOT+"pine_atlas.png")
	needle.albedo_color=Color("#aeb99b")
	needle.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	needle.alpha_scissor_threshold=0.27
	needle.cull_mode=BaseMaterial3D.CULL_DISABLED
	needle.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	needle.roughness=1.0
	needle.metallic_specular=0.0
	bark=StandardMaterial3D.new();bark.albedo_texture=load(ASSET_ROOT+"pine_bark.jpg");bark.albedo_color=Color("#a3927d");bark.roughness=1.0
	for i in 4:trees.append(branch_tree(i))
	var pack=load(ASSET_ROOT+"rocks.gltf") as PackedScene if ResourceLoader.exists(ASSET_ROOT+"rocks.gltf") else null
	if pack==null:ready=true;return true
	var obj=pack.instantiate()
	for n in obj.find_children("*","MeshInstance3D",true,false):
		if n.mesh:rocks.append(n.mesh)
	obj.free()
	ready=true
	return ready
func ground()->Texture2D:
	return load(ASSET_ROOT+"forest.jpg") if ResourceLoader.exists(ASSET_ROOT+"forest.jpg") else null
func tree(parent:Node3D,p:Vector3)->MeshInstance3D:
	if not load_assets():return null
	var v=absi(hash(p))
	var n=MeshInstance3D.new();n.mesh=trees[v%trees.size()];parent.add_child(n);n.position=p
	n.rotation.y=TAU*float(v%128)/128.0
	n.scale=Vector3.ONE*(0.75+0.43*float(v%53)/53.0)
	return n
func boulder(parent:Node3D,p:Vector3,size:float,token:int)->MeshInstance3D:
	if not load_assets() or rocks.is_empty():return null
	var n=MeshInstance3D.new();n.mesh=rocks[absi(token)%rocks.size()]
	var bounds=n.mesh.get_aabb()
	var factor=size/maxf(bounds.size.x,bounds.size.z)
	n.scale=Vector3.ONE*factor
	parent.add_child(n);n.rotation.y=float(absi(token)%61)*0.15
	var base=Vector3(bounds.get_center().x,bounds.position.y,bounds.get_center().z)
	n.position=p-n.basis*base-Vector3.UP*0.045
	for i in n.mesh.get_surface_count():
		var old=n.mesh.surface_get_material(i)
		if old is StandardMaterial3D:
			var m=old.duplicate() as StandardMaterial3D
			m.normal_scale=0.23;m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS;m.metallic_specular=0.06
			n.set_surface_override_material(i,m)
	return n
func card(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,flip:bool):
	var n=(b-a).cross(c-a).normalized()
	for row in [[a,Vector2(0,1)],[b,Vector2(1,1)],[c,Vector2(1,0)],[a,Vector2(0,1)],[c,Vector2(1,0)],[d,Vector2(0,0)]]:
		var uv:Vector2=row[1]
		st.set_normal(n);st.set_uv(Vector2(1.0-uv.x,uv.y) if flip else uv);st.add_vertex(row[0])
func branch_tree(variant:int)->ArrayMesh:
	var out=ArrayMesh.new()
	var rng=RandomNumberGenerator.new();rng.seed=2781+variant*293
	var height=rng.randf_range(1.80,2.38)
	var trunk=CylinderMesh.new();trunk.height=height;trunk.radial_segments=7;trunk.rings=0;trunk.bottom_radius=0.075;trunk.top_radius=0.010
	var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(bark)
	st.append_from(trunk,0,Transform3D(Basis.IDENTITY,Vector3.UP*height*0.5));st.commit(out)
	st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(needle)
	for level in 8:
		var t=float(level)/8.0
		for branch in (5 if level<3 else 4):
			var az=2.399963*level+float(branch)*TAU/(5.0 if level<3 else 4.0)+rng.randf_range(-0.19,0.19)
			var forward=Vector3(cos(az),0,sin(az));var cross=Vector3.UP.cross(forward)
			var start=Vector3.UP*(0.62+t*(height-0.56))
			var length=lerpf(0.62,0.12,t)*rng.randf_range(0.83,1.18)
			var tip=start+forward*length-Vector3.UP*(0.13*(1.0-t))
			var spread=length*0.42
			card(st,start-cross*spread*0.66,start+cross*spread*0.66,tip+cross*spread,tip-cross*spread,branch%2==0)
			card(st,start-Vector3.UP*spread*0.5,start+Vector3.UP*spread,tip+Vector3.UP*spread*0.52,tip-Vector3.UP*spread*0.52,level%2==0)
	st.commit(out)
	return out
