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
	for tint in ["#233428","#283d31","#304738"]:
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

# Keep the scanned mesh and UVs. Explicitly damp high-frequency albedo,
# normals and roughness at the 30-100 px building footprint.
var scan_materials:Dictionary={}
func calm_scan(source:Material,mode:String="settled")->Material:
	if not source is StandardMaterial3D:return source
	var key=str(source.get_instance_id())+mode
	if scan_materials.has(key):return scan_materials[key]
	var m=source.duplicate() as StandardMaterial3D
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if mode=="unlit":
		m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	else:
		m.normal_scale=0.14
		m.roughness_texture=null
		m.roughness=0.92
		m.metallic_specular=0.06
		if m.albedo_texture and mode!="normals":
			var img=m.albedo_texture.get_image()
			if img:
				if img.is_compressed():img.decompress()
				img.clear_mipmaps()
				img.resize(96,96,Image.INTERPOLATE_LANCZOS)
				img.generate_mipmaps()
				m.albedo_texture=ImageTexture.create_from_image(img)
	scan_materials[key]=m
	return m

func ribbon(r:Node3D,points:Array,width:float,y:float,kind:int)->MeshInstance3D:
	var s=SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var edges=[]
	var along=0.0
	for i in points.size():
		var p:Vector3=points[i]
		if i>0:along+=p.distance_to(points[i-1])
		var a:Vector3=(p-points[i-1]).normalized() if i>0 else (points[1]-p).normalized()
		var b:Vector3=(points[i+1]-p).normalized() if i<points.size()-1 else a
		var miter=(a+b).normalized().cross(Vector3.UP)
		var spread=width*0.5/maxf(0.65,miter.dot(a.cross(Vector3.UP)))
		edges.append([p+miter*spread+Vector3.UP*y,p-miter*spread+Vector3.UP*y,along])
	for i in range(edges.size()-1):
		var a:Array=edges[i];var b:Array=edges[i+1]
		for v in [[a[0],0,a[2]],[a[1],1,a[2]],[b[0],0,b[2]],[a[1],1,a[2]],[b[1],1,b[2]],[b[0],0,b[2]]]:
			s.set_uv(Vector2(v[1],v[2]));s.set_normal(Vector3.UP);s.add_vertex(v[0])
	var n=MeshInstance3D.new();n.mesh=s.commit()
	var sh=Shader.new();sh.code="""shader_type spatial; render_mode cull_disabled, specular_disabled;
	uniform int kind;
	void fragment(){
		float center=abs(UV.x-0.5)*2.0;
		float waves=sin(UV.y*8.0+UV.x*14.0)*0.05+sin(UV.y*17.5-UV.x*23.0)*0.025;
		float mask=1.-smoothstep(0.64+waves,1.0,center);
		if(kind==0){
			float mud=0.5+sin(UV.y*6.3+UV.x*10.0)*0.28+sin(UV.y*15.3)*0.1;
			ALBEDO=mix(vec3(0.21,0.155,0.10),vec3(0.32,0.24,0.162),mud);
		}else{
			float drift=UV.y-TIME*0.32;
			float current=sin(drift*10.0+UV.x*33.0+sin(drift*2.1)*2.0);
			float surface=sin(drift*25.0+UV.x*51.0+sin(drift*5.0)*2.7);
			float shimmer=pow(max(0.0,0.54*current+0.46*surface),3.3)*(1.0-center*0.87);
			float shoal=smoothstep(0.22,0.70,center+waves);
			ALBEDO=mix(vec3(0.052,0.115,0.126),vec3(0.116,0.202,0.182),shoal)+0.009*current+vec3(0.050,0.072,0.069)*shimmer;
		}
		ROUGHNESS=kind==0?0.94:0.49; ALPHA=mask;
	}"""
	var sm=ShaderMaterial.new();sm.shader=sh;sm.set_shader_parameter("kind",kind);n.material_override=sm
	n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;r.add_child(n);return n

func yard(r:Node3D,p:Vector3,i:int):
	var phase=float(i)*0.67
	var rng=RandomNumberGenerator.new();rng.seed=721+i*59
	# Sparse verge stones mark an already-used clearing, not a gameplay disc.
	for j in range(9):
		var a=phase+float(j)*TAU/9.0
		if cos(a)>0.72 or sin(a)>0.55:continue
		var pos=p+Vector3(cos(a),0.045,sin(a))*rng.randf_range(0.97,1.50)
		var n:MeshInstance3D=r.pillar(r.buildings,pos,rng.randf_range(0.07,0.14),rng.randf_range(0.10,0.20),"#655d4b",0.61,5)
		n.rotation.y=a
