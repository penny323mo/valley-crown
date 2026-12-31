extends RefCounted
## Original Team barracks. One surface, no colliders, no imported art.
const FINISH=preload("res://frontier_masonry_finish.gdshader")
const STONE=Color("#7e7564")
const OAK=Color("#564132")
const SLATE=Color("#485d67")
const SLOT=Color("#2e261f")
var tool:SurfaceTool

func tri(a:Vector3,b:Vector3,c:Vector3,pigment:Color,kind:float=0.0):
	var normal:Vector3=(c-a).cross(b-a).normalized()
	for v in [a,b,c]:
		tool.set_normal(normal);tool.set_color(pigment)
		tool.set_uv(Vector2(kind,0.0));tool.add_vertex(v)

func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,pigment:Color,kind:float=0.0):
	tri(a,b,c,pigment,kind);tri(a,c,d,pigment,kind)

func solid(at:Vector3,size:Vector3,paint:Color,kind:float=0.0):
	var h:=size*0.5
	for face in [[Vector3.RIGHT,Vector3.UP,Vector3.BACK],[Vector3.LEFT,Vector3.UP,Vector3.FORWARD],[Vector3.UP,Vector3.BACK,Vector3.RIGHT],[Vector3.DOWN,Vector3.FORWARD,Vector3.RIGHT],[Vector3.BACK,Vector3.RIGHT,Vector3.UP],[Vector3.FORWARD,Vector3.LEFT,Vector3.UP]]:
		var n:Vector3=face[0];var u:Vector3=face[1]*h;var v:Vector3=face[2]*h
		var p:=at+n*h
		quad(p-u-v,p-u+v,p+u+v,p+u-v,paint.darkened(0.09 if absf(n.y)<0.5 else 0.0),kind)

# The roof runs north–south, exposing a tall gable and a sheltered round
# entrance at normal game camera height instead of another long blue box.
const WALL=Color("#8e8272")
const PLINTH=Color("#6b6256")
const DRESS=Color("#a79a82")
const IRON=Color("#3e3b38")
const TILE=Color("#4b514f")
const TILE_LIT=Color("#606260")

func face_roof(cx:float, zh:float, xh:float, eave:float, peak:float, zc:float, tile:Color):
	var a:=Vector3(cx-xh,eave,zc-zh)
	var b:=Vector3(cx-xh,eave,zc+zh)
	var c:=Vector3(cx,eave+peak,zc+zh)
	var d:=Vector3(cx,eave+peak,zc-zh)
	var f:=Vector3(cx+xh,eave,zc+zh)
	var g:=Vector3(cx+xh,eave,zc-zh)
	quad(a,b,c,d,tile,2.0)
	quad(f,g,d,c,tile.darkened(0.20),2.0)
	# A true edge thickness and a shallow raised ridge remove paper roof.
	var down:=Vector3.DOWN*.058
	quad(b,c,c+down,b+down,IRON,2.0)
	quad(c,f,f+down,c+down,IRON,2.0)
	quad(d,a,a+down,d+down,IRON,2.0)
	quad(g,d,d+down,g+down,IRON,2.0)
	solid(Vector3(cx,eave+peak-.017,zc),Vector3(.067,.060,zh*2),tile.lightened(.09),2.0)

func portal(cx:float,front:float,banner:Color):
	const R=.225
	const TOP=.365
	var center:=Vector3(cx,TOP,front)
	var retreat:=Vector3.FORWARD*.135
	# Spring line rises out of shared jamb piers. These are real arch
	# apertures with an inner reveal, not a painted dark rectangle.
	for i in 9:
		var a:=PI*float(i)/9
		var b:=PI*float(i+1)/9
		var u:=Vector3(cos(a),sin(a),0)
		var v:=Vector3(cos(b),sin(b),0)
		var ai:=center+u*R
		var bi:=center+v*R
		var ao:=center+u*(R+.088)
		var bo:=center+v*(R+.088)
		quad(ai,bi,bo,ao,DRESS.lightened(.075 if i==4 else 0))
		quad(bi,ai,ai+retreat,bi+retreat,PLINTH.darkened(.28))
		var up_y:=.725
		quad(ao,bo,Vector3(bo.x,up_y,front),Vector3(ao.x,up_y,front),WALL)
	for s in [-1.0,1.0]:
		var x:float=cx+s*(R+.05)
		solid(Vector3(x,.223,front-.039),Vector3(.102,.295,.11),DRESS.darkened(.055))
		solid(Vector3(x,.074,front-.026),Vector3(.154,.148,.163),PLINTH)
		solid(Vector3(cx+s*.376,.361,front-.04),Vector3(.117,.728,.093),WALL.darkened(.072))
	var z:=front-.20
	quad(Vector3(cx-R,.13,z),Vector3(cx+R,.13,z),Vector3(cx+R,.63,z),Vector3(cx-R,.63,z),SLOT,1)
	solid(Vector3(cx,.059,front+.056),Vector3(.608,.118,.243),PLINTH)
	solid(Vector3(cx,.142,front+.012),Vector3(.493,.052,.184),DRESS.darkened(.19))
	var v:=Vector3(cx-.073,.72,front+.009)
	quad(v,v+Vector3(.146,0,0),v+Vector3(.146,.257,0),v+Vector3(0,.257,0),banner.darkened(.12),3.0)
	tri(v,v+Vector3(.146,0,0),v+Vector3(.073,-.045,0),banner,3.0)

func nave(cx:float,banner:Color):
	var roof_tile:=Color("#795c46") if banner.r>banner.b else TILE_LIT
	var front:=.456
	solid(Vector3(cx,.074,-.020),Vector3(1.005,.148,.967),PLINTH)
	solid(Vector3(cx,.439,-.463),Vector3(.985,.72,.115),WALL.darkened(.11))
	for s in [-1.0,1.0]:
		solid(Vector3(cx+s*.438,.421,-.021),Vector3(.112,.708,.934),WALL)
		solid(Vector3(cx+s*.443,.69,.24),Vector3(.123,.062,.231),DRESS.darkened(.10))
		solid(Vector3(cx+s*.454,.599,.24),Vector3(.108,.132,.115),SLOT,1)
	solid(Vector3(cx,.769,front-.039),Vector3(.973,.116,.077),WALL)
	for z in [-.512,front]:
		tri(Vector3(cx-.487,.817,z),Vector3(cx+.487,.817,z),Vector3(cx,1.38,z),WALL)
	solid(Vector3(cx,1.06,front+.005),Vector3(.118,.158,.018),SLOT,1)
	portal(cx,front,banner)
	face_roof(cx,.547,.561,.829,.597,-.027,roof_tile)

func wing(x:float,banner:Color):
	var roof_tile:=Color("#695140") if banner.r>banner.b else TILE.darkened(.11)
	# One lower timber annex houses equipment; split bays with diagonal
	# framing remain distinct from the vertical round-arch drill entrance.
	solid(Vector3(x,.086,-.136),Vector3(1.089,.172,.688),PLINTH)
	solid(Vector3(x,.395,-.155),Vector3(.986,.512,.635),Color("#776449"),1)
	for q in [-.44,0,.44]:
		solid(Vector3(x+float(q),.392,.189),Vector3(.097,.571,.075),OAK.darkened(.20),1)
	for s in [-1.0,1.0]:
		var a:=Vector3(x+s*.06,.219,.232)
		var b:=Vector3(x+s*.407,.548,.232)
		var w:=Vector3(-.028*s,.029,0)
		quad(a-w,a+w,b+w,b-w,OAK.darkened(.13),1)
	solid(Vector3(x,.624,.179),Vector3(1.086,.114,.109),OAK.darkened(.11),1)
	var a:=Vector3(x-.558,.662,.263)
	var b:=Vector3(x+.558,.662,.263)
	var c:=Vector3(x+.558,1.011,-.513)
	var d:=Vector3(x-.558,1.011,-.513)
	quad(a,b,c,d,roof_tile,2)
	quad(a,a+Vector3.DOWN*.052,b+Vector3.DOWN*.052,b,IRON,2)
	solid(Vector3(x,.188,.268),Vector3(.39,.056,.197),DRESS.darkened(.22))
	var post:=Vector3(x-.348,.68,-.459)
	solid(post+Vector3.UP*.142,Vector3(.149,.284,.144),PLINTH)
	solid(post+Vector3.UP*.285,Vector3(.192,.053,.175),DRESS.darkened(.19))

func mount(holder:Node3D,banner:Color):
	tool=SurfaceTool.new();tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var flip:=1.0 if posmod(roundi(holder.position.x+holder.position.z),2)==0 else -1.0
	nave(flip*-.531,banner)
	wing(flip*.526,banner)
	var mat:=ShaderMaterial.new()
	mat.shader=FINISH
	tool.set_material(mat);tool.index()
	var model:=MeshInstance3D.new();model.name="OriginalTrainingHall";model.mesh=tool.commit()
	holder.add_child(model)
