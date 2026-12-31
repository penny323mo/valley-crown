extends RefCounted
## Folded Wardens brigandine and dyed coat on one mesh. Broad material zones
## are sculpted, not a tangle of pixels or disjoint shoulder blocks.
const Finish=preload("res://frontier_watch_material.gdshader")
const IRON=Color("#535c62")
const RIDGE=Color("#747d80")
const SEAM=Color("#333e42")
const LEATHER=Color("#584434")
const UNDERSHIRT=Color("#493d34")
static var cache:Dictionary={}
static var surface:ShaderMaterial

static func v(s:SurfaceTool,p:Vector3,t:Color,finish:float):
	s.set_color(Color(t.r,t.g,t.b,finish))
	s.add_vertex(p)

static func panel(s:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,t:Color,f:float):
	for p in [a,b,c,a,c,d]:v(s,p,t,f)

static func shell(s:SurfaceTool,rings:Array,dyed:Color):
	var count=20
	for i in range(rings.size()-1):
		var a=rings[i];var b=rings[i+1]
		for j in count:
			var t0=TAU*float(j)/count
			var t1=TAU*float(j+1)/count
			var p=a[0]+Vector3(cos(t0)*a[1],sin(t0*6.0)*0.008,sin(t0)*a[2])
			var q=a[0]+Vector3(cos(t1)*a[1],sin(t1*6.0)*0.008,sin(t1)*a[2])
			var r=b[0]+Vector3(cos(t1)*b[1],0.0,sin(t1)*b[2])
			var u=b[0]+Vector3(cos(t0)*b[1],0.0,sin(t0)*b[2])
			var cloth=dyed.darkened(0.095*float((j+i)%3))
			panel(s,p,u,r,q,cloth,0.15)

static func segment(s:SurfaceTool,zsign:float,left:float,right:float,top:float,bottom:float,depth:float,paired:bool):
	var mid=(left+right)*0.5
	var corner=depth-0.021
	var a=Vector3(left,top-0.019,zsign*corner)
	var b=Vector3(mid,top,zsign*(depth+0.003))
	var c=Vector3(right,top-0.014,zsign*corner)
	var d=Vector3(right*0.91,bottom,zsign*(corner+0.010))
	var e=Vector3(mid,bottom-0.011,zsign*(depth+0.011))
	var f=Vector3(left*0.94,bottom+0.005,zsign*(corner+0.011))
	panel(s,a,b,e,f,IRON.lightened(0.055 if paired else 0.005),0.93)
	panel(s,b,c,d,e,IRON.darkened(0.10 if paired else 0.04),0.93)
	panel(s,f,e,e+Vector3(0,-0.012,-zsign*0.009),f+Vector3(0,-0.012,-zsign*0.009),RIDGE,0.94)
	panel(s,e,d,d+Vector3(0,-0.011,-zsign*0.014),e+Vector3(0,-0.012,-zsign*0.009),RIDGE.darkened(0.19),0.94)

static func apron(s:SurfaceTool,zsign:float,dyed:Color):
	# Two broad tasset-cloth falls remain legible if weave detail disappears.
	for i in [-1.0,1.0]:
		var a=Vector3(i*0.007,-0.034,zsign*0.178)
		var b=Vector3(i*0.128,-0.045,zsign*0.144)
		var c=Vector3(i*0.137,-0.203,zsign*0.134)
		var d=Vector3(i*0.019,-0.238,zsign*0.167)
		var fold0=Vector3(i*0.064,-0.041,zsign*0.177)
		var fold1=Vector3(i*0.069,-0.222,zsign*0.182)
		panel(s,a,fold0,fold1,d,dyed,0.16)
		panel(s,fold0,b,c,fold1,dyed.darkened(0.18),0.16)
		panel(s,d,fold1,fold1+Vector3(0,-0.023,0),d+Vector3(0,-0.023,0),Color("#a89175"),0.13)
		panel(s,fold1,c,c+Vector3(0,-0.020,0),fold1+Vector3(0,-0.023,0),Color("#786b5b"),0.13)

static func build(tint:Color)->ArrayMesh:
	if cache.has(tint):return cache[tint]
	var s=SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var dyed=tint.darkened(0.33).lerp(Color("#746a5b"),0.20)
	shell(s,[[Vector3(0,-0.22,0),0.155,0.130],
		[Vector3(0,-0.129,0),0.176,0.144],
		[Vector3(0,-0.022,0.002),0.209,0.149],
		[Vector3(0,0.090,-0.003),0.221,0.137],
		[Vector3(0,0.148,-0.001),0.183,0.129],
		[Vector3(0,0.183,0.005),0.124,0.099]],dyed)
	for zsign in [-1.0,1.0]:
		# Wide cold slabs separated by darker overlap seam, not solid plastic blocks.
		segment(s,zsign,-0.169,0.170,0.151,0.063,0.156,true)
		segment(s,zsign,-0.188,0.185,0.055,-0.031,0.170,false)
		apron(s,zsign,dyed)
		for side in [-1.0,1.0]:
			var p=Vector3(side*0.100,0.187,zsign*0.068)
			var q=Vector3(side*0.207,0.106,zsign*0.072)
			var r=Vector3(side*0.202,0.064,zsign*0.115)
			var t=Vector3(side*0.130,0.086,zsign*0.135)
			panel(s,p,q,r,t,RIDGE.darkened(0.19 if side<0.0 else 0.08),0.94)
			panel(s,q,q+Vector3(side*0.013,-0.042,-zsign*0.03),r+Vector3(side*0.009,-0.029,-zsign*0.02),r,SEAM,0.94)
		# Dark waist strap crosses both fanned cloth panels beneath breastplate.
		panel(s,Vector3(-0.146,-0.067,zsign*0.146),Vector3(0.146,-0.067,zsign*0.146),
			Vector3(0.146,-0.099,zsign*0.147),Vector3(-0.146,-0.099,zsign*0.147),LEATHER,0.55)
		panel(s,Vector3(-0.053,-0.064,zsign*0.180),Vector3(0.053,-0.064,zsign*0.180),
			Vector3(0.053,-0.100,zsign*0.180),Vector3(-0.053,-0.100,zsign*0.180),LEATHER,0.55)
	s.generate_normals()
	if surface==null:
		surface=ShaderMaterial.new()
		surface.shader=Finish
	s.set_material(surface)
	s.index()
	var model=s.commit()
	cache[tint]=model
	return model
