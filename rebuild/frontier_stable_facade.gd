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
	tool=SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Low continuous footings, upper weatherboard panels and three distinct
	# horse-height entries opening onto one working forecourt. Roof structure
	# is a long hipped range, not a cottage with a colored roof.
	solid(Vector3(0,.061,0),Vector3(2.586,.12,1.63),ASHLAR.darkened(.20))
	solid(Vector3(0,.259,-.666),Vector3(2.47,.27,.15),ASHLAR)
	solid(Vector3(0,.537,-.666),Vector3(2.47,.285,.135),OAK.darkened(.14),1.0)
	for side in [-1.0,1.0]:
		var wall:float=side*1.153
		solid(Vector3(wall,.243,-.170),Vector3(.166,.24,1.13),ASHLAR)
		solid(Vector3(wall,.534,-.226),Vector3(.137,.344,1.018),OAK.lightened(.045),1.0)
	for x in [-1.17,-.39,.39,1.17]:
		solid(Vector3(x,.441,.304),Vector3(.105,.625,.124),OAK.darkened(.13),1.0)
		solid(Vector3(x,.192,.304),Vector3(.147,.142,.175),ASHLAR)
	for x in [-.78,0.0,.78]:
		# A recessed feed wall makes the opening read as a dark working bay.
		# The aperture remains real; the front floor leads out to the yard.
		solid(Vector3(x,.131,.484),Vector3(.645,.022,.342),FLOOR,3.0)
		solid(Vector3(x,.145,.523),Vector3(.435,.020,.164),STRAW.darkened(.12),1.0)
		solid(Vector3(x,.414,-.213),Vector3(.647,.51,.034),SOOT,3.0)
		solid(Vector3(x,.224,-.380),Vector3(.521,.16,.209),OAK,1.0)
		solid(Vector3(x,.174,.705),Vector3(.65,.047,.120),ASHLAR.darkened(.09))
		head(Vector3(x-.297,.526,.345),Vector3(x-.175,.643,.345),.061,OAK)
		head(Vector3(x+.297,.526,.345),Vector3(x+.175,.643,.345),.061,OAK)
	for x in [-.39,.39]:
		solid(Vector3(x,.300,.498),Vector3(.073,.09,.286),OAK,1.0)
	solid(Vector3(0,.690,.300),Vector3(2.47,.129,.175),OAK,1.0)
	# Restrained asymmetric overhang leaves 0.45 m of visible apron in
	# geometry space; hips narrow toward both ends when read from above.
	var ridge_z:float=-.255
	var ridge_y:float=1.244
	var eave_y:float=.744
	var eave_x:float=1.296
	var inner_x:float=.775
	var rear_z:float=-.827
	var front_z:float=.363
	for z in [rear_z,front_z]:
		var side:float=signf(z-ridge_z)
		for course in 3:
			var u:float=float(course)/3.0
			var v:float=float(course+1)/3.0
			var x0:float=lerpf(eave_x,inner_x,u)
			var x1:float=lerpf(eave_x,inner_x,v)
			var z0:float=lerpf(z,ridge_z,u)
			var z1:float=lerpf(z,ridge_z,v)
			var y0:float=lerpf(eave_y,ridge_y,u)
			var y1:float=lerpf(eave_y,ridge_y,v)
			var a:=Vector3(-x0,y0,z0)
			var b:=Vector3(x0,y0,z0)
			var c:=Vector3(x1,y1,z1)
			var d:=Vector3(-x1,y1,z1)
			var tone:=TILE.lightened(.040 if course%2==0 else .012)
			if side>0.0:
				quad(b,a,d,c,tone,2.0)
			else:
				quad(a,b,c,d,tone.darkened(.11),2.0)
	tri(Vector3(-eave_x,eave_y,front_z),Vector3(-eave_x,eave_y,rear_z),Vector3(-inner_x,ridge_y,ridge_z),TILE.darkened(.13),2.0)
	tri(Vector3(eave_x,eave_y,rear_z),Vector3(eave_x,eave_y,front_z),Vector3(inner_x,ridge_y,ridge_z),TILE.darkened(.13),2.0)
	solid(Vector3(0,ridge_y,ridge_z),Vector3(1.504,.044,.071),TILE.lightened(.10),2.0)
	solid(Vector3(0,.642,.409),Vector3(.117,.124,.033),banner.darkened(.12),3.0)
	var finish:=ShaderMaterial.new()
	finish.shader=FINISH
	tool.set_material(finish)
	tool.index()
	var facade:=MeshInstance3D.new()
	facade.name="DoubleBayStable"
	facade.mesh=tool.commit()
	parent.add_child(facade)
