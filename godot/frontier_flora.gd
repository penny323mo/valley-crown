extends RefCounted
# Compact original geometry using Poly Haven CC0 photograph-derived needles,
# bark, forest floor and six scanned rock variants. See LANDSCAPE-CREDITS.md.
const PinePhotoDetail=preload("res://frontier_r93_pine_photo_detail.gd")
const ASSET_ROOT="res://art/landscape/"
var trees:Array[ArrayMesh]=[]
var rocks:Array[Mesh]=[]
var erosion_rocks:Array[Mesh]=[]
var needle:StandardMaterial3D
var bark:StandardMaterial3D
var ready=false
func load_assets()->bool:
	if ready:return true
	for name in ["pine_atlas.png","pine_bark.jpg","forest.jpg"]:
		if not ResourceLoader.exists(ASSET_ROOT+name):return false
	needle=StandardMaterial3D.new()
	needle.albedo_texture=PinePhotoDetail.photo()
	if needle.albedo_texture==null:needle.albedo_texture=load(ASSET_ROOT+"pine_atlas.png")
	needle.albedo_color=Color("#aeb99b")
	needle.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	needle.alpha_scissor_threshold=0.27
	needle.cull_mode=BaseMaterial3D.CULL_DISABLED
	needle.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	needle.roughness=1.0
	needle.metallic_specular=0.0
	bark=StandardMaterial3D.new();bark.albedo_texture=PinePhotoDetail.bark()
	if bark.albedo_texture==null:bark.albedo_texture=load(ASSET_ROOT+"pine_bark.jpg")
	bark.albedo_color=Color("#a3927d");bark.roughness=1.0;bark.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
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
	load_assets()
	if rocks.is_empty() and erosion_rocks.is_empty():
		for i in 5:erosion_rocks.append(eroded_stone(i))
	var source:Array[Mesh]=erosion_rocks if rocks.is_empty() else rocks
	var n=MeshInstance3D.new();n.mesh=source[absi(token)%source.size()]
	var bounds=n.mesh.get_aabb()
	var factor=size/maxf(bounds.size.x,bounds.size.z)
	n.scale=Vector3.ONE*factor
	parent.add_child(n);n.rotation.y=float(absi(token)%61)*0.15
	var base=Vector3(bounds.get_center().x,bounds.position.y,bounds.get_center().z)
	n.position=p-n.basis*base-Vector3.UP*0.045
	for i in n.mesh.get_surface_count():
		var old=n.mesh.surface_get_material(i)
		if old is StandardMaterial3D and not rocks.is_empty():
			var m=old.duplicate() as StandardMaterial3D
			m.normal_scale=0.23;m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS;m.metallic_specular=0.06
			n.set_surface_override_material(i,m)
	return n
# Art fallback: an asymmetric fractured outcrop silhouette, not a regular prism.
# The silhouette and banded/blended vertex colour work in WebGL without downloads.
func eroded_stone(variant:int)->ArrayMesh:
	var rng=RandomNumberGenerator.new();rng.seed=77137+variant*719
	var ring_count=5
	var sides=11
	var rings:Array[PackedVector3Array]=[]
	var layer_radius=[0.85,1.0,0.88,0.63,0.23]
	var layer_y=[0.0,0.16,0.33,0.46,0.52]
	var slope=rng.randf_range(-0.19,0.22)
	var flatten=rng.randf_range(0.65,0.97)
	var base_jitter:PackedFloat32Array=[]
	for k in sides:base_jitter.append(rng.randf_range(0.79,1.18))
	for layer in ring_count:
		var profile:PackedVector3Array=[]
		for k in sides:
			var a=TAU*float(k)/sides+0.08*sin(k*2.1+layer*1.38)
			var radius=base_jitter[k]*float(layer_radius[layer])*rng.randf_range(0.88,1.10)*0.55
			var x=cos(a)*radius+float(layer)*slope*0.25
			var z=sin(a)*radius*flatten-0.036*layer
			var y=float(layer_y[layer])+x*slope+(0.035*sin(a*2.0+variant) if layer>0 else 0.0)
			profile.append(Vector3(x,y,z))
		rings.append(profile)
	var material=StandardMaterial3D.new()
	material.vertex_color_use_as_albedo=true;material.roughness=0.96;material.metallic_specular=0.02
	var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(material)
	var dark=Color("#494b43").srgb_to_linear()
	var warm=Color("#827768").srgb_to_linear()
	var moss=Color("#646447").srgb_to_linear()
	for layer in ring_count-1:
		for k in sides:
			var j=(k+1)%sides
			var a=rings[layer][k];var b=rings[layer][j]
			var c=rings[layer+1][j];var d=rings[layer+1][k]
			for tri in [[a,b,c],[a,c,d]]:
				var facet=rng.randf_range(0.08,0.52)+0.14*layer
				for point:Vector3 in tri:
					var stain=dark.lerp(warm,clampf(facet+rng.randf_range(-0.09,0.12),0.0,1.0))
					if layer<2:stain=stain.lerp(moss,rng.randf_range(0.17,0.49))
					st.set_color(stain);st.add_vertex(point)
	var tip=Vector3(slope,0.54,-0.144)
	for k in sides:
		var j=(k+1)%sides
		for point in [rings[ring_count-1][k],rings[ring_count-1][j],tip]:
			st.set_color(warm.lerp(moss,rng.randf_range(0.16,0.39)));st.add_vertex(point)
	st.generate_normals()
	return st.commit()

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
