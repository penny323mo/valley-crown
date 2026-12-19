extends RefCounted
## Original cavalry geometry; the entire coat, tail, eyes and bridle are one
## matte surface. Shapes are authored in the existing mount's bind axes -Z forward.
static var cache:Dictionary={}
static var surface:StandardMaterial3D
const CHESTNUT=Color("#755139")
const SHADE=Color("#473325")
const MANE=Color("#302b28")
const STRAP=Color("#3f342c")
const NOSE=Color("#584339")
const BLAZE=Color("#a7876c")
# Physical z, vertical centre, half-width, top and underside depths. Every ring
# joins its neighbours to sculpt ribs, brisket, crest, throatlatch and jaw.
const COAT_SECTIONS=[
	[-0.875,1.005,0.022,0.038,0.036],
	[-0.836,1.015,0.075,0.057,0.053],
	[-0.759,1.043,0.080,0.067,0.063],
	[-0.676,1.079,0.084,0.086,0.076],
	[-0.585,1.086,0.105,0.125,0.117],
	[-0.521,1.043,0.123,0.199,0.172],
	[-0.450,0.920,0.139,0.302,0.218],
	[-0.370,0.791,0.165,0.334,0.270],
	[-0.281,0.720,0.207,0.289,0.250],
	[-0.169,0.691,0.227,0.246,0.251],
	[-0.034,0.658,0.237,0.217,0.253],
	[0.127,0.644,0.226,0.214,0.249],
	[0.281,0.673,0.247,0.215,0.217],
	[0.406,0.694,0.225,0.181,0.174],
	[0.505,0.705,0.171,0.130,0.130],
	[0.568,0.728,0.061,0.048,0.057],
]
const CREST=[
	Vector3(0,1.251,-0.540),Vector3(-0.014,1.263,-0.45),Vector3(-0.020,1.176,-0.361),
	Vector3(-0.016,1.076,-0.274),Vector3(-0.014,0.984,-0.171),Vector3(-0.012,0.940,-0.12)
]

static func tri(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,ca:Color,cb:Color,cc:Color):
	for sample in [[a,ca],[b,cb],[c,cc]]:
		st.set_color(sample[1])
		st.add_vertex(sample[0])

static func quad(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,color:Color):
	tri(st,a,b,c,color,color,color)
	tri(st,a,c,d,color,color,color)

static func coat_point(row:Array,a:float)->Vector3:
	var r=cos(a)
	var side=sin(a)
	var neck=row[0]< -0.33 and row[0]> -0.61
	var depth=(row[3] if r>=0.0 else row[4])
	var muscle=1.0+0.045*sin(2.0*a)*(0.65 if neck else 0.30)
	return Vector3(side*row[2]*muscle,row[1]+r*depth,row[0])

static func coat_hue(p:Vector3,a:float)->Color:
	var shade=0.24+0.27*smoothstep(0.02,0.91,cos(a))
	var cap=CHESTNUT.lerp(SHADE,0.39-shade*0.40)
	var dapples=sin(38.0*p.y+11.0*p.z)*cos(25.0*p.x-13.0*p.z)
	var shoulder=smoothstep(0.16,0.30,absf(p.x))*smoothstep(0.52,0.81,p.y)
	var hue=cap.lightened(0.15*shoulder+0.043*dapples)
	if p.z< -0.716:
		hue=hue.lerp(NOSE,smoothstep(0.718,0.876,-p.z)*0.70)
	if p.z< -0.56 and absf(p.x)<0.043 and cos(a)>0.82:
		hue=hue.lerp(BLAZE,0.48+0.12*dapples)
	return hue

static func ear(st:SurfaceTool,side:float):
	var base=Vector3(side*0.068,1.205,-0.565)
	var inner=base+Vector3(side*-0.027,0.026,-0.013)
	var outer=base+Vector3(side*0.035,0.031,-0.013)
	var peak=base+Vector3(side*0.043,0.192,-0.041)
	var fold=base+Vector3(side*0.014,0.095,-0.064)
	tri(st,inner,fold,peak,CHESTNUT,BLAZE,CHESTNUT)
	tri(st,fold,outer,peak,BLAZE,SHADE,CHESTNUT)
	tri(st,outer,inner,peak,SHADE,SHADE,CHESTNUT)
	tri(st,inner,outer,fold,SHADE,SHADE,BLAZE)

static func lash(st:SurfaceTool,a:Vector3,b:Vector3,w:float,color:Color):
	var edge=(b-a).normalized().cross(Vector3.RIGHT).normalized()*w
	if edge.length_squared()<0.000001:edge=Vector3.UP*w
	quad(st,a-edge,b-edge,b+edge,a+edge,color)

static func tail(st:SurfaceTool):
	var outline=[
		[Vector3(0,0.744,0.541),0.074,0.068],
		[Vector3(0.013,0.657,0.650),0.080,0.073],
		[Vector3(0.035,0.517,0.712),0.064,0.055],
		[Vector3(0.073,0.369,0.777),0.055,0.046],
		[Vector3(0.105,0.239,0.809),0.038,0.030],
		[Vector3(0.12,0.182,0.823),0.006,0.012]
	]
	for i in range(outline.size()-1):
		for j in 8:
			var a=TAU*j/8.0;var b=TAU*(j+1)/8.0
			var x=outline[i];var y=outline[i+1]
			var p=x[0]+Vector3(cos(a)*x[1],0,sin(a)*x[2])
			var q=x[0]+Vector3(cos(b)*x[1],0,sin(b)*x[2])
			var r=y[0]+Vector3(cos(b)*y[1],0,sin(b)*y[2])
			var t=y[0]+Vector3(cos(a)*y[1],0,sin(a)*y[2])
			quad(st,p,q,r,t,MANE.lightened(0.095*(j%3)))
	# Layered tail tips end at slightly different lengths.
	for i in 5:
		var x=0.062+float(i)*0.021
		tri(st,Vector3(x,0.286,0.821),Vector3(x+0.018,0.281,0.824),Vector3(x+0.033,0.171+0.007*(i%3),0.839),MANE,MANE.lightened(0.08),MANE)

static func finish(st:SurfaceTool)->Mesh:
	st.generate_normals()
	if surface==null:
		surface=StandardMaterial3D.new()
		surface.vertex_color_use_as_albedo=true
		surface.vertex_color_is_srgb=true
		surface.roughness=0.91
		surface.metallic_specular=0.095
		surface.cull_mode=BaseMaterial3D.CULL_DISABLED
	st.set_material(surface)
	st.index()
	return st.commit()

static func coat()->Mesh:
	if cache.has("anatomy"):return cache.anatomy
	var s=SurfaceTool.new();s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var steps=20
	for i in range(COAT_SECTIONS.size()-1):
		for j in steps:
			var a=TAU*j/steps;var b=TAU*(j+1)/steps
			var p=coat_point(COAT_SECTIONS[i],a);var q=coat_point(COAT_SECTIONS[i],b)
			var r=coat_point(COAT_SECTIONS[i+1],b);var t=coat_point(COAT_SECTIONS[i+1],a)
			tri(s,p,q,r,coat_hue(p,a),coat_hue(q,b),coat_hue(r,b))
			tri(s,p,r,t,coat_hue(p,a),coat_hue(r,b),coat_hue(t,a))
	for index in [0,COAT_SECTIONS.size()-1]:
		var row=COAT_SECTIONS[index]
		var c=Vector3(0,row[1],row[0])
		for j in steps:
			var a=TAU*j/steps;var b=TAU*(j+1)/steps
			var p=coat_point(row,a);var q=coat_point(row,b)
			if index==0:tri(s,c,q,p,NOSE,NOSE,SHADE)
			else:tri(s,c,p,q,SHADE,CHESTNUT,CHESTNUT)
	for sign in [-1.0,1.0]:
		ear(s,sign)
		var shade=MANE.lightened(0.04)
		var eye=Vector3(sign*0.101,1.144,-0.591)
		tri(s,eye+Vector3(sign*0.005,0.012,0.006),eye+Vector3(0,-0.013,-0.018),eye+Vector3(0,-0.014,0.019),shade,MANE,MANE)
		var nostril=Vector3(sign*0.067,1.009,-0.812)
		tri(s,nostril+Vector3(sign*0.009,0.012,0.013),nostril+Vector3(sign*0.003,-0.010,-0.007),nostril+Vector3(sign*0.008,-0.007,0.019),MANE,MANE,MANE)
		lash(s,Vector3(sign*0.090,1.006,-0.758),Vector3(sign*0.107,1.176,-0.591),0.009,STRAP)
		lash(s,Vector3(sign*0.091,1.012,-0.748),Vector3(sign*0.112,1.215,-0.473),0.008,STRAP)
		lash(s,Vector3(sign*0.108,1.024,-0.744),Vector3(sign*0.120,1.029,-0.221),0.006,STRAP)
	for i in range(CREST.size()-1):
		var a=CREST[i];var b=CREST[i+1]
		quad(s,a+Vector3(0.044,0.0,-0.006),b+Vector3(0.034,0.0,0),b+Vector3(0.0,0.036,0),a+Vector3(0.0,0.038,0.009),MANE.lightened(0.08))
		quad(s,a+Vector3(0.0,0.038,0.009),b+Vector3(0.0,0.036,0),b+Vector3(-0.074,-0.128,0.015),a+Vector3(-0.070,-0.116,0.006),MANE)
		tri(s,a+Vector3(-0.072,-0.093,0.01),b+Vector3(-0.074,-0.120,0.015),a.lerp(b,0.60)+Vector3(-0.11,-0.16,0.075),MANE,MANE.lightened(0.07),MANE)
	tail(s)
	var model=finish(s)
	cache.anatomy=model
	return model

static func limb(kind:String)->Mesh:
	if cache.has(kind):return cache[kind]
	var profiles=[
		[-0.98,0.65,0.64],[-0.81,1.04,0.93],[-0.47,1.04,0.97],
		[-0.06,0.83,0.83],[0.31,0.70,0.72],[0.71,0.68,0.70],[1.0,0.55,0.60]
	] if kind=="upper" else [
		[-1.0,0.69,0.77],[-0.70,0.93,1.01],[-0.35,0.75,0.82],
		[0.17,0.63,0.69],[0.63,0.70,0.79],[0.88,0.93,0.92],[1.0,0.70,0.78]
	]
	var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(profiles.size()-1):
		for j in 9:
			var a=TAU*j/9.0;var b=TAU*(j+1)/9.0
			var x=profiles[i];var y=profiles[i+1]
			var p=Vector3(cos(a)*x[1],sin(a)*x[2],x[0])
			var q=Vector3(cos(b)*x[1],sin(b)*x[2],x[0])
			var r=Vector3(cos(b)*y[1],sin(b)*y[2],y[0])
			var t=Vector3(cos(a)*y[1],sin(a)*y[2],y[0])
			var color=CHESTNUT.lerp(SHADE,float(i)/float(profiles.size()))
			if kind!="upper":color=SHADE.lerp(MANE,float(i)/float(profiles.size())*0.62)
			quad(st,p,q,r,t,color.lightened(0.025*(j%5)))
	var mesh=finish(st)
	cache[kind]=mesh
	return mesh

static func hoof()->Mesh:
	if cache.has("hoof"):return cache.hoof
	var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 10:
		var a=TAU*i/10.0;var b=TAU*(i+1)/10.0
		var p=Vector3(cos(a)*0.91,-1.0,sin(a)*0.96-0.07)
		var q=Vector3(cos(b)*0.91,-1.0,sin(b)*0.96-0.07)
		var r=Vector3(cos(b)*0.73,0.82,sin(b)*0.74+0.09)
		var t=Vector3(cos(a)*0.73,0.82,sin(a)*0.74+0.09)
		quad(st,p,q,r,t,MANE.lightened(0.03*(i%3)))
		tri(st,r,Vector3(0,0.82,0.08),t,MANE,MANE,MANE)
		tri(st,p,Vector3(0,-1.0,-0.08),q,MANE,MANE,MANE)
	var mesh=finish(st)
	cache.hoof=mesh
	return mesh
