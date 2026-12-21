extends RefCounted
## Original Team stable facade. Static render mesh only; legacy Realm GLB is untouched.
const FINISH=preload("res://frontier_masonry_finish.gdshader")
const ASHLAR=Color("#8e8270")
const WATTLE=Color("#a59678")
const OAK=Color("#695139")
const SOOT=Color("#272520")
const TILE=Color("#6a4332")
const FLOOR=Color("#473729")
const STRAW=Color("#7f683d")
var tool:SurfaceTool

func tri(a:Vector3,b:Vector3,c:Vector3,tint:Color,kind:float):
	var n:Vector3=(c-a).cross(b-a).normalized()
	for v in [a,b,c]:
		tool.set_normal(n);tool.set_color(tint)
		tool.set_uv(Vector2(kind,0));tool.add_vertex(v)

func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,tint:Color,kind:float):
	tri(a,b,c,tint,kind);tri(a,c,d,tint,kind)

func solid(at:Vector3,size:Vector3,tint:Color,kind:float=0.0):
	var h:=size*0.5
	for face in [[Vector3.RIGHT,Vector3.UP,Vector3.BACK],[Vector3.LEFT,Vector3.UP,Vector3.FORWARD],[Vector3.UP,Vector3.BACK,Vector3.RIGHT],[Vector3.DOWN,Vector3.FORWARD,Vector3.RIGHT],[Vector3.BACK,Vector3.RIGHT,Vector3.UP],[Vector3.FORWARD,Vector3.LEFT,Vector3.UP]]:
		var n:Vector3=face[0];var u:Vector3=face[1]*h;var v:Vector3=face[2]*h
		var p:=at+n*h
		quad(p-u-v,p-u+v,p+u+v,p+u-v,tint.darkened(0.10 if n.y<0.5 else 0.0),kind)

func head(a:Vector3,b:Vector3,w:float,col:Color):
	var n:Vector3=(b-a).normalized().cross(Vector3.BACK)*w*.5
	quad(a+n,a-n,b-n,b+n,col,1.0)

func mount(parent:Node3D,banner:Color):
	tool=SurfaceTool.new();tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	solid(Vector3(0,0.063,0),Vector3(2.48,.124,1.54),ASHLAR.darkened(.14))
	solid(Vector3(0,.485,-.589),Vector3(2.38,.72,.17),ASHLAR)
	for side in [-1.0,1.0]:
		var x:float=side*1.115
		solid(Vector3(x,.365,-.037),Vector3(.17,.49,1.25),ASHLAR.lightened(.075))
		solid(Vector3(x,.733,-.037),Vector3(.17,.26,1.25),WATTLE,0.0)
		solid(Vector3(x,.589,-.037),Vector3(.193,.081,1.26),OAK.darkened(.09),1.0)
	for x in [-1.10,0.0,1.10]:
		solid(Vector3(x,.237,.604),Vector3(.18,.23,.30),ASHLAR.lightened(.08))
		solid(Vector3(x,.427,.588),Vector3(.142,.307,.215),OAK,1.0)
	# Open working pens occupy the real front third. The roof does not
	# overhang these split gates. At the game's overhead angle, players see
	# two dark deep rectangles and a divider, not a strip under an eave.
	for x in [-.55,.55]:
		solid(Vector3(x,.131,.375),Vector3(.92,.025,.699),FLOOR,3.0)
		solid(Vector3(x,.155,.370),Vector3(.54,.025,.285),STRAW,1.0)
		solid(Vector3(x,.452,.020),Vector3(.85,.647,.044),SOOT,3.0)
		solid(Vector3(x-signf(x)*.254,.258,.702),Vector3(.336,.249,.064),OAK.lightened(.12),1.0)
		solid(Vector3(x-signf(x)*.254,.389,.702),Vector3(.36,.061,.079),OAK.darkened(.07),1.0)
		head(Vector3(x-.395,.490,.360),Vector3(x-.245,.641,.360),.066,OAK)
		head(Vector3(x+.395,.490,.360),Vector3(x+.245,.641,.360),.066,OAK)
	for x in [-1.10,0.0,1.10]:
		solid(Vector3(x,.318,.407),Vector3(.100,.115,.684),OAK,1.0)
	solid(Vector3(0,.734,.181),Vector3(2.38,.104,.128),OAK,1.0)
	# The rear shelter has a steep rear roof and a short front slope, with
	# no full-width forward canopy. Coarse two-tone fired tiles are real
	# lapped courses; few large strips retain contrast without fine shimmer.
	for side in [-1.0,1.0]:
		var edge:float=.277 if side>0 else .804
		for course in 4:
			var q0:=float(course)/4.0
			var q1:=float(course+1)/4.0
			var z0:float=lerpf(side*edge,-.231,q0)
			var z1:float=lerpf(side*edge,-.231,q1)
			var y0:=lerpf(.823,1.337,q0)
			var y1:=lerpf(.823,1.337,q1)
			var a:=Vector3(-1.244,y0,z0);var b:=Vector3(1.244,y0,z0)
			var c:=Vector3(1.244,y1,z1);var d:=Vector3(-1.244,y1,z1)
			var tint=TILE.lightened((.052 if course%2==0 else .012)+(.018 if side>0 else 0.0))
			if side>0:
				quad(b,a,d,c,tint,2.0)
				quad(b,a,a-Vector3.UP*.032,b-Vector3.UP*.032,tint.darkened(.27),2.0)
			else:
				quad(a,b,c,d,tint,2.0)
				quad(a,b,b-Vector3.UP*.032,a-Vector3.UP*.032,tint.darkened(.27),2.0)
	tri(Vector3(-1.191,.823,.277),Vector3(-1.191,.823,-.804),Vector3(-1.191,1.337,-.231),WATTLE,0.0)
	tri(Vector3(1.191,.823,-.804),Vector3(1.191,.823,.277),Vector3(1.191,1.337,-.231),WATTLE,0.0)
	solid(Vector3(0,1.333,-.231),Vector3(2.46,.072,.105),TILE.lightened(.12),2.0)
	solid(Vector3(0,.654,.267),Vector3(.118,.173,.048),banner.darkened(.12),3.0)
	var finish:=ShaderMaterial.new();finish.shader=FINISH
	tool.set_material(finish);tool.index()
	var facade:=MeshInstance3D.new();facade.name="DoubleBayStable";facade.mesh=tool.commit()
	parent.add_child(facade)
