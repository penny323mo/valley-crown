extends RefCounted
## Original western valley clapper causeway. Broad stone deck and two
## low cutwater parapets. All vertical masonry stays outside the route gap.
const CENTER_Z=3.45
const FOUNDATION=Color("#605d51")
const WET=[Color("#6c6a5c"),Color("#737165"),Color("#66685d"),Color("#777666")]
const FACE=[Color("#807965"),Color("#837f71"),Color("#736d5f"),Color("#918775")]
const CAP=[Color("#8d8471"),Color("#9b907c"),Color("#7e7b6d")]
static var cached:ArrayMesh
var st:=SurfaceTool.new()

func make()->MeshInstance3D:
	if cached==null:cached=make_mesh()
	var node:=MeshInstance3D.new()
	node.name="CentralClapperBridge"
	node.mesh=cached
	return node

func stone_box(p:Vector3,size:Vector3,color:Color) -> void:
	var h:=size*0.5
	for face in [[Vector3.RIGHT,Vector3.UP,Vector3.BACK],[Vector3.LEFT,Vector3.UP,Vector3.FORWARD],
		[Vector3.UP,Vector3.BACK,Vector3.RIGHT],[Vector3.DOWN,Vector3.FORWARD,Vector3.RIGHT],
		[Vector3.BACK,Vector3.RIGHT,Vector3.UP],[Vector3.FORWARD,Vector3.LEFT,Vector3.UP]]:
		var n:Vector3=face[0];var a:Vector3=face[1];var b:Vector3=face[2]
		var front:=n*h;var u:=a*h;var v:=b*h
		var shade:=color.darkened(0.13 if absf(n.y)<0.5 else (0.28 if n.y<0.0 else 0.0))
		for q in [front-u-v,front-u+v,front+u+v,front-u-v,front+u+v,front+u-v]:
			st.set_normal(n)
			st.set_color(shade)
			st.add_vertex(p+q)

func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,tint:Color) -> void:
	var n:Vector3=(c-a).cross(b-a).normalized()
	for v in [a,b,c,a,c,d]:
		st.set_normal(n)
		st.set_color(tint)
		st.add_vertex(v)

func cap_fan(center:Vector3,a:Vector3,b:Vector3,tint:Color) -> void:
	var n:Vector3=(b-center).cross(a-center).normalized()
	for p in [center,a,b]:
		st.set_normal(n)
		st.set_color(tint)
		st.add_vertex(p)

func cutwater(x:float,side:float) -> void:
	# Blunt triangular buttress with a sloped upper face.
	var footprint=[Vector2(x-0.15,0.579),Vector2(x+0.15,0.579),Vector2(x+0.118,0.705),
		Vector2(x,0.794),Vector2(x-0.118,0.705)]
	if side<0.0:footprint.reverse()
	for i in footprint.size():
		var a:Vector2=footprint[i];var b:Vector2=footprint[(i+1)%footprint.size()]
		var ah:float=0.29-(a.y-0.579)*0.74
		var bh:float=0.29-(b.y-0.579)*0.74
		quad(Vector3(a.x,0.035,CENTER_Z+side*a.y),Vector3(b.x,0.035,CENTER_Z+side*b.y),
			Vector3(b.x,bh,CENTER_Z+side*b.y),Vector3(a.x,ah,CENTER_Z+side*a.y),FACE[i%FACE.size()])
		cap_fan(Vector3(x,0.261,CENTER_Z+side*0.640),Vector3(a.x,ah,CENTER_Z+side*a.y),
			Vector3(b.x,bh,CENTER_Z+side*b.y),CAP[i%CAP.size()])
	# Separate cap on the buttress face, still outside the wheel and troop lane.
	stone_box(Vector3(x,0.270,CENTER_Z+side*0.606),Vector3(0.33,0.041,0.176),CAP[1])

func deck(styled:RandomNumberGenerator) -> void:
	# Foundation tops do not exceed the old deck or hide feet. Flat course
	# reaches both dry sides to meet the existing west/east cart road.
	stone_box(Vector3(0.398,0.024,CENTER_Z),Vector3(3.68,0.044,1.024),FOUNDATION)
	for row in 3:
		var z:float=CENTER_Z+(float(row)-1.0)*0.334
		var x:float=-1.445
		while x<2.229:
			var end:float=minf(2.235,x+styled.randf_range(0.27,0.44))
			var trim:float=end-x-0.008
			if trim>0.005:
				var settle:float=styled.randf_range(0.001,0.014)
				stone_box(Vector3((end+x)*0.5,0.050+settle,z),Vector3(trim,0.016,0.323),WET[styled.randi_range(0,WET.size()-1)])
			x=end
	# Well-worn wheel strips, recessed flush stone finish, not a second route.
	for side in [-1.0,1.0]:
		for i in 8:
			stone_box(Vector3(-1.29+float(i)*0.46,0.066,CENTER_Z+side*0.19),
				Vector3(0.30,0.008,0.074),WET[(i+1)%WET.size()].darkened(0.12))

func parapet(side:float,styled:RandomNumberGenerator) -> void:
	var z:float=CENTER_Z+side*0.586
	stone_box(Vector3(0.882,0.152,z),Vector3(1.447,0.216,0.132),FOUNDATION)
	for row in 3:
		var x:float=0.157
		while x<1.607:
			var end:float=minf(1.607,x+styled.randf_range(0.198,0.320))
			var trim:float=end-x-0.009
			if trim>0.004:
				stone_box(Vector3((end+x)*0.5,0.103+float(row)*0.075,z),
					Vector3(trim,0.069,0.164),FACE[styled.randi_range(0,FACE.size()-1)])
			x=end
	for i in 5:
		stone_box(Vector3(0.28+float(i)*0.30,0.296,z),Vector3(0.292,0.049,0.211),CAP[i%CAP.size()])
	for x in [0.30,1.44]:
		cutwater(x,side)
		stone_box(Vector3(x,0.344,z),Vector3(0.222,0.113,0.219),FACE[1])
		stone_box(Vector3(x,0.420,z),Vector3(0.269,0.042,0.235),CAP[0])

func make_mesh() -> ArrayMesh:
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rng:=RandomNumberGenerator.new();rng.seed=502371
	deck(rng)
	parapet(-1.0,rng)
	parapet(1.0,rng)
	var material:=StandardMaterial3D.new()
	material.vertex_color_use_as_albedo=true
	material.vertex_color_is_srgb=true
	material.roughness=0.97
	material.metallic_specular=0.075
	st.set_material(material);st.index()
	return st.commit()
