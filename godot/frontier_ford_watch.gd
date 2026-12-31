extends RefCounted
## Original ruined watchpoint on an upstream bedrock rib, not a building.
## It uses the old ford's reveal controller and neither exposes new sight
## nor occupies a previously walkable/buildable point.
const OFFSET=Vector3(0.24,0,-1.48)
const BED=[Color("#535748"),Color("#676b58"),Color("#71705e")]
const MASON=[Color("#817866"),Color("#938874"),Color("#777060"),Color("#a09986")]
const MORTAR=Color("#635e52")
const TIMBER=Color("#513e2e")
static var cached:ArrayMesh
var st:=SurfaceTool.new()

func make()->MeshInstance3D:
	if cached==null:cached=build_mesh()
	var art:=MeshInstance3D.new()
	art.name="NorthFordWatchRuin"
	art.position=OFFSET
	art.mesh=cached
	return art

func tri(a:Vector3,b:Vector3,c:Vector3,color:Color)->void:
	var norm:Vector3=(c-a).cross(b-a).normalized()
	for v in [a,b,c]:
		st.set_color(color);st.set_normal(norm);st.add_vertex(v)

func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,color:Color)->void:
	tri(a,b,c,color);tri(a,c,d,color)

func part(p:Vector3,size:Vector3,color:Color)->void:
	var h:=size*0.5
	for face in [[Vector3.RIGHT,Vector3.UP,Vector3.BACK],[Vector3.LEFT,Vector3.UP,Vector3.FORWARD],
		[Vector3.UP,Vector3.BACK,Vector3.RIGHT],[Vector3.DOWN,Vector3.FORWARD,Vector3.RIGHT],
		[Vector3.BACK,Vector3.RIGHT,Vector3.UP],[Vector3.FORWARD,Vector3.LEFT,Vector3.UP]]:
		var n:Vector3=face[0];var b:Vector3=face[1];var d:Vector3=face[2]
		var k:=p+n*h;var u:=b*h;var v:=d*h
		quad(k-u-v,k-u+v,k+u+v,k+u-v,color.darkened(0.11 if n.y<0.8 else 0.0))

func rock_island()->void:
	var rim=[Vector3(-0.49,0.012,-0.46),Vector3(-0.18,0.011,-0.63),Vector3(0.24,0.014,-0.57),
		Vector3(0.54,0.019,-0.37),Vector3(0.62,0.029,-0.04),Vector3(0.53,0.012,0.28),
		Vector3(0.37,0.013,0.56),Vector3(0.09,0.012,0.66),Vector3(-0.32,0.014,0.52),
		Vector3(-0.53,0.014,0.27),Vector3(-0.59,0.015,-0.06)]
	for i in rim.size():
		var j:int=(i+1)%rim.size()
		var a:Vector3=rim[i];var b:Vector3=rim[j]
		var ah:=Vector3(a.x*0.81,0.267+0.025*sin(float(i)*1.93),a.z*0.79)
		var bh:=Vector3(b.x*0.81,0.267+0.025*sin(float(j)*1.93),b.z*0.79)
		quad(a,b,bh,ah,BED[i%BED.size()].darkened(0.09))
		tri(Vector3(0,0.309,0.0),ah,bh,BED[j%BED.size()])

func courses(lo:float,hi:float,z:float,count:int,rng:RandomNumberGenerator)->void:
	for level in count:
		var x:=lo
		while x<hi-0.008:
			var step:float=minf(hi,x+rng.randf_range(0.118,0.217))
			if step-x>0.009:
				part(Vector3((x+step)*0.5,0.347+0.092*float(level),z+rng.randf_range(-0.003,0.006)),
					Vector3(step-x-0.006,0.085,0.096),MASON[rng.randi_range(0,MASON.size()-1)])
			x=step

func arch_ring()->void:
	# One surviving stone arch, genuine opening underneath (no painted hole).
	var center_y:=0.845
	var front:=0.234
	var back:=0.093
	for i in 9:
		var theta:=PI*(float(i)+0.040)/9.0;var omega:=PI*(float(i)+0.96)/9.0
		var tint:Color=MASON[3] if i==4 else MASON[i%MASON.size()]
		var inner_a:=Vector3(cos(theta)*0.201,center_y+sin(theta)*0.201,front)
		var inner_b:=Vector3(cos(omega)*0.201,center_y+sin(omega)*0.201,front)
		var outer_a:=Vector3(cos(theta)*0.337,center_y+sin(theta)*0.337,front)
		var outer_b:=Vector3(cos(omega)*0.337,center_y+sin(omega)*0.337,front)
		var deep:=Vector3(0,0,back-front)
		quad(inner_a,inner_b,outer_b,outer_a,tint)
		quad(outer_a,outer_b,outer_b+deep,outer_a+deep,tint.lightened(0.04))
		quad(inner_b,inner_a,inner_a+deep,inner_b+deep,tint.darkened(0.24))
		quad(inner_a,outer_a,outer_a+deep,inner_a+deep,tint.darkened(0.12))
		quad(outer_b,inner_b,inner_b+deep,outer_b+deep,tint.darkened(0.12))
	part(Vector3(0,1.183,0.163),Vector3(0.118,0.055,0.136),MASON[3])

func build_mesh()->ArrayMesh:
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	rock_island()
	var rng:=RandomNumberGenerator.new();rng.seed=4511442
	# Broken wall returns and one canted set of stones admit a glimpse
	# through the surviving arch to the water beyond.
	part(Vector3(-0.315,0.514,0.030),Vector3(0.119,0.423,0.497),MORTAR)
	part(Vector3(0.320,0.470,0.056),Vector3(0.134,0.335,0.436),MORTAR)
	courses(-0.372,-0.192,0.169,6,rng)
	courses(0.192,0.376,0.170,6,rng)
	courses(-0.355,0.325,-0.235,2,rng)
	courses(-0.360,-0.129,-0.228,4,rng)
	part(Vector3(-0.252,0.722,-0.144),Vector3(0.154,0.095,0.189),MASON[3])
	part(Vector3(0.004,0.332,0.188),Vector3(0.632,0.059,0.197),MASON[1])
	part(Vector3(0.044,0.246,0.351),Vector3(0.479,0.102,0.148),MASON[0])
	part(Vector3(-0.012,0.157,0.466),Vector3(0.375,0.071,0.127),MASON[2])
	arch_ring()
	# A broken unlit signal brazier against the side, not a recruitable post.
	part(Vector3(-0.318,0.746,-0.139),Vector3(0.048,0.215,0.048),TIMBER)
	part(Vector3(-0.318,0.864,-0.139),Vector3(0.185,0.030,0.175),TIMBER.darkened(0.33))
	var surface:=StandardMaterial3D.new()
	surface.vertex_color_use_as_albedo=true
	surface.vertex_color_is_srgb=true
	surface.cull_mode=BaseMaterial3D.CULL_DISABLED
	surface.roughness=0.97
	surface.metallic_specular=0.08
	st.set_material(surface);st.index()
	return st.commit()
