extends RefCounted
## Original fieldstone watch compound. Decorative geometry only.
const STONE=[Color("#7f7566"),Color("#8e8474"),Color("#746c60"),Color("#a09885")]
const MORTAR=Color("#625d52")
const OAK=Color("#503d30")
const SLATE=[Color("#4b5354"),Color("#575b5b"),Color("#646769")]
var st:SurfaceTool

func start():
	st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)

func triangle(a:Vector3,b:Vector3,c:Vector3,tint:Color):
	var n:Vector3=(c-a).cross(b-a).normalized()
	for v in [a,b,c]:
		st.set_normal(n);st.set_color(tint);st.add_vertex(v)

func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,tint:Color):
	triangle(a,b,c,tint);triangle(a,c,d,tint)

func block(p:Vector3,sz:Vector3,tint:Color):
	var h:=sz*0.5
	for f in [[Vector3.RIGHT,Vector3.UP,Vector3.BACK],[Vector3.LEFT,Vector3.UP,Vector3.FORWARD],[Vector3.UP,Vector3.BACK,Vector3.RIGHT],[Vector3.DOWN,Vector3.FORWARD,Vector3.RIGHT],[Vector3.BACK,Vector3.RIGHT,Vector3.UP],[Vector3.FORWARD,Vector3.LEFT,Vector3.UP]]:
		var n:Vector3=f[0];var a:Vector3=f[1];var b:Vector3=f[2]
		var c:=p+n*h;var u:=a*h;var v:=b*h
		quad(c-u-v,c-u+v,c+u+v,c+u-v,tint.darkened(0.10 if n.y<0.75 else 0.0))

func ring(center:Vector3,bottom:float,top:float,lo:float,hi:float,tones:Array,row:int):
	for i in 12:
		var a:=TAU*(float(i)+0.15)/12.0;var b:=TAU*(float(i)+1.15)/12.0
		var u:=Vector3(cos(a),0,sin(a));var v:=Vector3(cos(b),0,sin(b))
		quad(center+u*lo+Vector3.UP*bottom,center+v*lo+Vector3.UP*bottom,center+v*hi+Vector3.UP*top,center+u*hi+Vector3.UP*top,tones[posmod(i*3+row,tones.size())])

func strip(lo:float,hi:float,z:float,row_count:int,rng:RandomNumberGenerator):
	for row in row_count:
		var x:=lo
		while x<hi-0.006:
			var end:=minf(hi,x+rng.randf_range(0.13,0.246))
			if end-x>0.01:
				block(Vector3((end+x)*0.5,0.052+row*0.094,z+rng.randf_range(-0.005,0.006)),Vector3(end-x-0.006,0.087,0.126),STONE[rng.randi_range(0,3)])
			x=end

func arch():
	# Individual voussoirs surround a true aperture, with dark inner stone.
	var depth:=Vector3(0,0,-0.237)
	var center:=Vector3(0.14,0.65,0.399)
	for i in 9:
		var aa:=PI*(float(i)+0.025)/9.0
		var bb:=PI*(float(i)+0.975)/9.0
		var u:=Vector3(cos(aa),sin(aa),0)
		var v:=Vector3(cos(bb),sin(bb),0)
		var ai:=center+u*0.206;var bi:=center+v*0.206
		var ao:=center+u*0.337;var bo:=center+v*0.337
		var color:Color=STONE[3] if i==4 else STONE[i%4]
		quad(ai,bi,bo,ao,color)
		quad(ai+depth,ao+depth,bo+depth,bi+depth,color.darkened(0.16))
		quad(bi,ai,ai+depth,bi+depth,color.darkened(0.29))
		quad(ao,bo,bo+depth,ao+depth,color.lightened(0.05))
		quad(ai,ao,ao+depth,ai+depth,color.darkened(0.13))
		quad(bo,bi,bi+depth,bo+depth,color.darkened(0.13))

func finish(holder:Node3D,part_name:String):
	var m:=StandardMaterial3D.new()
	m.vertex_color_use_as_albedo=true;m.vertex_color_is_srgb=true
	m.roughness=0.97;m.metallic_specular=0.09
	m.cull_mode=BaseMaterial3D.CULL_DISABLED
	st.set_material(m);st.index()
	var view:=MeshInstance3D.new();view.name=part_name;view.mesh=st.commit();holder.add_child(view)

func attach(holder:Node3D,banner:Color):
	var rng:=RandomNumberGenerator.new();rng.seed=16374
	var p:=Vector3(-0.80,0,-0.49)
	start()
	ring(p,0.0,0.16,0.56,0.51,STONE,0)
	for row in 14:
		var a:=0.16+float(row)*0.105;var r:=0.512-float(row)*0.005
		ring(p,a,a+0.105,r,r-0.005,STONE,row+1)
	ring(p,1.63,1.72,0.447,0.516,STONE,2)
	ring(p,1.72,1.78,0.516,0.558,[OAK],0)
	ring(p,1.78,1.96,0.558,0.363,SLATE,0)
	ring(p,1.96,2.17,0.363,0.152,SLATE,1)
	ring(p,2.17,2.30,0.152,0.027,SLATE,2)
	block(Vector3(-0.80,2.325,-0.49),Vector3(0.045,0.058,0.045),OAK)
	block(Vector3(-0.80,1.276,-0.018),Vector3(0.076,0.28,0.027),OAK.darkened(0.32))
	block(Vector3(-0.80,1.125,0.0),Vector3(0.171,0.042,0.051),STONE[3])
	# Roofed lookout, gate court and a low return remain joined.
	block(Vector3(-0.236,0.37,-0.235),Vector3(0.303,0.738,0.724),MORTAR)
	block(Vector3(0.53,0.39,-0.205),Vector3(0.292,0.775,0.742),MORTAR)
	strip(-0.402,-0.057,0.264,9,rng);strip(0.371,0.685,0.264,9,rng)
	arch()
	block(Vector3(0.138,0.992,0.236),Vector3(1.01,0.064,0.150),STONE[1])
	block(Vector3(0.14,1.037,0.241),Vector3(1.09,0.078,0.211),STONE[3])
	block(Vector3(0.691,0.28,-0.36),Vector3(0.12,0.52,0.214),MORTAR)
	block(Vector3(0.855,0.26,-0.282),Vector3(0.271,0.521,0.66),MORTAR)
	block(Vector3(0.852,0.221,-0.738),Vector3(0.22,0.44,0.438),MORTAR)
	for i in 4:
		block(Vector3(0.856,0.563,-0.525+i*0.158),Vector3(0.330,0.091,0.150),STONE[i])
	block(Vector3(0.528,0.637,0.357),Vector3(0.187,0.285,0.023),banner.darkened(0.18))
	block(Vector3(0.528,0.790,0.357),Vector3(0.231,0.035,0.040),OAK)
	finish(holder,"WatchAndGateCourt")

	start()
	block(Vector3(-0.025,0.194,-1.006),Vector3(1.827,0.386,0.155),MORTAR)
	for row in 4:
		var x:float=-0.939
		while x<0.887:
			var end:=minf(0.887,x+rng.randf_range(0.268,0.430))
			if end-x>0.01:
				block(Vector3((x+end)*0.5,0.064+0.091*row,-1.003),Vector3(end-x-0.006,0.086,0.215),STONE[rng.randi_range(0,3)])
			x=end
	block(Vector3(-0.025,0.414,-1.001),Vector3(1.875,0.059,0.244),STONE[3])
	finish(holder,"RearBoundaryWall")
