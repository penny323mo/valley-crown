extends RefCounted
const TIMBER="#48382b"
const MORTAR="#9b8d73"
const PARGE="#b4a084"
var pines:Array[ArrayMesh]=[]
var stone:ShaderMaterial
var shingle:ShaderMaterial

func bind() -> void:
	if stone!=null:return
	stone=weathered(Vector3(0.28,0.235,0.179),Vector3(0.37,0.316,0.24),Vector2(3.5,6.8))
	shingle=weathered(Vector3(0.13,0.10,0.088),Vector3(0.255,0.183,0.144),Vector2(11,15))
func weathered(dark:Vector3,light:Vector3,sc:Vector2)->ShaderMaterial:
	var s=Shader.new()
	s.code="""shader_type spatial; render_mode specular_disabled;
	uniform vec3 dark; uniform vec3 light; uniform vec2 scale;
	varying vec3 p;
	void vertex(){p=VERTEX;}
	float r(vec2 b){return fract(sin(dot(b,vec2(23.24,39.67)))*43758.54);}
	void fragment(){
		vec2 c=UV*scale; c.x+=mod(floor(c.y),2.0)*0.5;
		vec2 f=fract(c); float cut=smoothstep(0.02,0.17,min(min(f.x,1.0-f.x),min(f.y,1.0-f.y)));
		float shade=r(floor(c))*0.6+r(floor(p.xz*50.0))*0.12+0.21;
		ALBEDO=mix(dark*0.72,mix(dark,light,shade),cut);ROUGHNESS=0.95;
	}"""
	var m=ShaderMaterial.new();m.shader=s;m.set_shader_parameter("dark",dark);m.set_shader_parameter("light",light);m.set_shader_parameter("scale",sc)
	return m
func beam(r:Node3D,n:Node3D,a:Vector3,b:Vector3,w:float,color:String):
	var rod:MeshInstance3D=r.block(n,(a+b)*0.5,Vector3(w,a.distance_to(b),w),color)
	rod.quaternion=Quaternion(Vector3.UP,(b-a).normalized())
func gable(r:Node3D,n:Node3D,w:float,d:float,y:float,h:float):
	var vertices=PackedVector3Array()
	for side in [-1,1]:
		var a=Vector3(-w/2,y,side*d/2);var b=Vector3(w/2,y,side*d/2);var c=Vector3(0,y+h,side*d/2)
		if side==1:vertices.append_array(PackedVector3Array([b,a,c]))
		else:vertices.append_array(PackedVector3Array([a,b,c]))
	var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v in vertices:st.add_vertex(v)
	st.generate_normals()
	r.mesh(n,st.commit(),Vector3.ZERO,PARGE)

func structure(r:Node3D,holder:Node3D,p:Vector3,kind:String,team:int)->Node3D:
	bind()
	var n=Node3D.new();holder.add_child(n);n.position=p
	var w=1.35;var d=1.18;var eave=0.91;var rise=0.54
	if kind=="barracks":w=2.2;d=1.63;eave=1.17;rise=0.73
	elif kind=="stable":w=1.90;d=1.58;eave=0.94;rise=0.58
	elif kind=="storehouse":w=1.45;d=1.56;eave=0.86;rise=0.5
	r.block(n,Vector3(0,0.14,0),Vector3(w+0.07,0.28,d+0.10),MORTAR).material_override=stone
	r.block(n,Vector3(0,(eave+0.26)*0.5,0),Vector3(w,eave-0.26,d),PARGE)
	gable(r,n,w,d,eave,rise)
	for sx in [-1,1]:
		var z:float=sx*(d/2+0.012)
		beam(r,n,Vector3(-w*0.49,eave,z),Vector3(w*0.49,eave,z),0.063,TIMBER)
		beam(r,n,Vector3(-w*0.44,0.24,z),Vector3(w*0.44,0.24,z),0.064,TIMBER)
		for x in [-w*0.47,0.0,w*0.47]:
			beam(r,n,Vector3(x,0.22,z),Vector3(x,eave,z),0.067,TIMBER)
		for x in [-1,1]:
			beam(r,n,Vector3(x*w*0.43,0.30,z),Vector3(x*w*0.22,eave-0.07,z),0.054,TIMBER)
	for side in [-1,1]:
		var roof:MeshInstance3D=r.block(n,Vector3(side*w*0.25,eave+rise*0.5,0),Vector3(Vector2(w*0.5,rise).length()+0.13,0.065,d+0.32),"#573f32")
		roof.rotation.z=-side*atan2(rise,w*0.5);roof.material_override=shingle
	r.block(n,Vector3(0,eave+rise,0),Vector3(0.11,0.10,d+0.25),TIMBER)
	var door=0.26 if kind=="cottage" else 0.45
	r.block(n,Vector3(0,0.36,d/2+0.045),Vector3(door,0.60,0.071),"#382b21")
	var bay=-w*0.27
	r.block(n,Vector3(bay,0.62,d/2+0.04),Vector3(0.18,0.25,0.064),"#554738")
	if kind=="cottage":r.block(n,Vector3(w*0.20,eave+rise*0.82,-0.18),Vector3(0.20,0.58,0.22),MORTAR).material_override=stone
	elif kind=="barracks":
		var hue="#59727a" if team==0 else "#8d493b"
		r.block(n,Vector3(w*0.36,eave*0.71,d/2+0.11),Vector3(0.28,0.42,0.035),hue)
	elif kind=="stable":
		for i in 4:r.block(n,Vector3(w*0.3,0.43+i*0.115,d/2+0.06),Vector3(0.52,0.043,0.076),TIMBER)
	return n

func woodland(r:Node3D,p:Vector3)->Node3D:
	if pines.is_empty():
		for i in 4:pines.append(pine_mesh(i))
	var k=absi(hash(p))%4
	var n=MeshInstance3D.new();n.mesh=pines[k];r.add_child(n);n.position=p
	n.rotation.y=float(absi(hash(p.z))%61)*0.103
	n.scale=Vector3.ONE*(0.81+float(absi(hash(p.x))%42)*0.01)
	return n
func pine_mesh(seed_value:int)->ArrayMesh:
	var rng=RandomNumberGenerator.new();rng.seed=655+seed_value
	var trunk=CylinderMesh.new();trunk.height=2.42;trunk.bottom_radius=0.11;trunk.top_radius=0.018;trunk.radial_segments=7
	var st=SurfaceTool.new();st.create_from(trunk,0)
	var mesh_trunk=ArrayMesh.new();st.commit(mesh_trunk)
	var brown=StandardMaterial3D.new();brown.albedo_color=Color("#534638");brown.roughness=0.99
	var mesh_out=ArrayMesh.new()
	st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(brown);st.append_from(mesh_trunk,0,Transform3D(Basis.IDENTITY,Vector3(0,1.21,0)));st.commit(mesh_out)
	for tint in ["#304633","#405443","#4e604a"]:
		var leaves=StandardMaterial3D.new();leaves.albedo_color=Color(tint);leaves.cull_mode=BaseMaterial3D.CULL_DISABLED;leaves.roughness=0.99
		st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(leaves)
		for level in 8:
			for j in 3:
				var angle=level*2.399+j*TAU/3.0+rng.randf_range(-0.12,0.12)
				var edge=Vector3(cos(angle),0,sin(angle));var across=edge.cross(Vector3.UP)
				var span=(0.83-level*0.087)*rng.randf_range(0.87,1.17)
				var root=Vector3(0,0.83+level*0.21,0)
				var tip=root+edge*span-Vector3.UP*(0.17-rng.randf_range(0,0.14))
				for split in [0.24,0.52,0.79]:
					var mid=root.lerp(tip,split);var side_span=span*(0.42-split*0.27)
					var left=mid+across*side_span-edge*span*0.18-Vector3.UP*0.06
					var right=mid-across*side_span-edge*span*0.18-Vector3.UP*0.06
					for v in [root,left,mid+Vector3.UP*0.17,mid+Vector3.UP*0.17,left,tip,root,mid+Vector3.UP*0.14,right,mid+Vector3.UP*0.14,tip,right]:st.add_vertex(v)
		st.generate_normals();st.commit(mesh_out)
	return mesh_out
func resource(r:Node3D,holder:Node3D,p:Vector3,material_index:int,stock_count:int)->Node3D:
	var n=Node3D.new();holder.add_child(n);n.position=p
	var rng=RandomNumberGenerator.new();rng.seed=963+stock_count+absi(hash(p))
	for i in clampi(ceili(stock_count/17.0),2,7):
		var x=rng.randf_range(-0.44,0.44);var z=rng.randf_range(-0.44,0.44)
		if material_index==1:
			var log:MeshInstance3D=r.pillar(n,Vector3(x,0.09+i*0.021,z),0.083,0.64,"#65503a",0.9,7)
			log.rotation.z=PI/2;log.rotation.y=rng.randf_range(-0.28,0.28)
		elif material_index==2:
			var ore:MeshInstance3D=r.pillar(n,Vector3(x,0.08,z),0.19,0.23,"#545d5e",0.43,6)
			ore.rotation_degrees=Vector3(12,i*21,-11)
		else:
			var leaves=SphereMesh.new();leaves.radius=0.15;leaves.height=0.23;leaves.radial_segments=7;leaves.rings=4
			r.mesh(n,leaves,Vector3(x,0.13,z),"#455034")
			for k in 3:
				var fruit=SphereMesh.new();fruit.radius=0.029;fruit.height=0.047;fruit.radial_segments=5;fruit.rings=3
				r.mesh(n,fruit,Vector3(x+sin(k*2.0)*0.105,0.21,z+cos(k*2.0)*0.091),"#9c5142")
	return n
