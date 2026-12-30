extends RefCounted
## Original open-front western market hall. Ground footprint and door approach
## coincide with the previous rear dwelling; trade props are decorative only.
const Roof=preload("res://frontier_roof.gd")
const Grounding=preload("res://frontier_grounding.gd")
const STONE=Color("#82766a")
const PLASTER=Color("#a3967b")
const OAK=Color("#46352a")
const LINEN=Color("#81775e")
const DYE=Color("#486166")
const WICKER=Color("#67503a")
static var market_mesh:ArrayMesh
static var roof_mesh:Mesh
var st:=SurfaceTool.new()

func part(pos:Vector3,size:Vector3,tint:Color,tilt:float=0.0) -> void:
	var basis:=Basis(Vector3.FORWARD,tilt)
	var h:=size*0.5
	for face in [[Vector3.RIGHT,Vector3.UP,Vector3.BACK],[Vector3.LEFT,Vector3.UP,Vector3.FORWARD],
		[Vector3.UP,Vector3.BACK,Vector3.RIGHT],[Vector3.DOWN,Vector3.FORWARD,Vector3.RIGHT],
		[Vector3.BACK,Vector3.RIGHT,Vector3.UP],[Vector3.FORWARD,Vector3.LEFT,Vector3.UP]]:
		var n:Vector3=face[0];var u:Vector3=face[1];var v:Vector3=face[2]
		var front:=n*h;var a:=u*h;var b:=v*h
		for p in [front-a-b,front-a+b,front+a+b,front-a-b,front+a+b,front+a-b]:
			st.set_normal(basis*n)
			st.set_color(tint)
			st.add_vertex(pos+basis*p)

func sheet(a:Vector3,b:Vector3,c:Vector3,d:Vector3,color:Color) -> void:
	var normal:Vector3=(c-a).cross(b-a).normalized()
	for p in [a,b,c,a,c,d]:
		st.set_normal(normal);st.set_color(color);st.add_vertex(p)

func build(parent:Node3D,anchor:Vector3)->Node3D:
	var house:=Node3D.new()
	house.name="WestMarketHall"
	house.position=anchor
	parent.add_child(house)
	if market_mesh==null:market_mesh=make_market()
	var fabric_and_beams:=MeshInstance3D.new()
	fabric_and_beams.name="MasonryAndOpenMarket"
	fabric_and_beams.mesh=market_mesh
	house.add_child(fabric_and_beams)
	if roof_mesh==null:
		var roof:RefCounted=Roof.new()
		roof.tile_field(-0.975,0.975,Vector3(0,1.402,-0.292),1.0,0.48,0.453,2.1)
		roof.tile_field(-0.975,0.975,Vector3(0,1.402,-0.292),-1.0,0.469,0.453,0.4)
		roof.attach(house,false)
		roof_mesh=house.get_node("WeatheredRoof").mesh
	else:
		var roof_view:=MeshInstance3D.new()
		roof_view.name="WeatheredRoof";roof_view.mesh=roof_mesh
		house.add_child(roof_view)
	Grounding.pad_at(house,Grounding.PAD["rider_cottage"],"rider_cottage")
	return house

func make_market(rear_only:bool=false)->ArrayMesh:
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Old complete market unchanged by default. Private authored stalls
	# need a free, grounded walk-in forebay: only trim the old slab's
	# excess front in the replacement rear visual; retain old query mesh.
	if rear_only:part(Vector3(0,0.045,-0.265),Vector3(1.81,0.09,0.94),STONE.darkened(0.21))
	else:part(Vector3(0,0.045,-0.145),Vector3(1.81,0.09,1.18),STONE.darkened(0.21))
	# Rear store and side returns contrast with an actually recessed public face.
	part(Vector3(0,0.462,-0.569),Vector3(1.75,0.77,0.205),PLASTER.darkened(0.17))
	for side in [-1.0,1.0]:
		part(Vector3(side*0.822,0.47,-0.386),Vector3(0.131,0.77,0.536),PLASTER)
		part(Vector3(side*0.888,0.13,-0.395),Vector3(0.048,0.235,0.61),STONE)
		sheet(Vector3(side*0.88,0.879,-0.697),Vector3(side*0.88,1.372,-0.292),
			Vector3(side*0.88,0.879,0.173),Vector3(side*0.88,0.879,-0.03),PLASTER.darkened(0.12))
		part(Vector3(side*0.861,0.806,-0.278),Vector3(0.081,0.09,0.775),OAK)
		part(Vector3(side*0.875,0.56,-0.345),Vector3(0.057,0.63,0.08),OAK)
	for z in [-0.675,0.162]:
		part(Vector3(0,0.884,z),Vector3(1.79,0.104,0.111),OAK)
	part(Vector3(0,1.414,-0.291),Vector3(1.992,0.037,0.047),OAK)
	if rear_only:return finish_market_mesh()
	# Shared blue-gray cloth over two open timber bays: rigged over the
	# crossbeam and down to the eaves, not just a coloured rectangle.
	for x in [-0.805,0.142,0.791]:
		part(Vector3(x,0.470,0.634),Vector3(0.087,0.76,0.087),OAK)
		part(Vector3(x,0.082,0.634),Vector3(0.142,0.159,0.14),STONE)
	for x in [-0.805,0.791]:
		part(Vector3(x,0.859,0.603),Vector3(0.076,0.086,0.246),OAK)
	part(Vector3(-0.014,0.849,0.654),Vector3(1.763,0.075,0.087),OAK)
	for i in 9:
		var x:float=-0.89+float(i)*0.193
		var tint=DYE if i in [0,1,2,5,6,8] else LINEN
		var sag:float=0.012+0.016*sin(float(i)*1.72)
		sheet(Vector3(x,1.010,0.101),Vector3(x+0.193,1.010,0.101),
			Vector3(x+0.193,0.900-sag,0.426),Vector3(x,0.901-sag,0.426),tint)
		sheet(Vector3(x,0.901-sag,0.426),Vector3(x+0.193,0.900-sag,0.426),
			Vector3(x+0.193,0.870,0.727),Vector3(x,0.870,0.727),tint.darkened(0.08))
		sheet(Vector3(x,0.870,0.727),Vector3(x+0.193,0.870,0.727),
			Vector3(x+0.193,0.819-sag,0.714),Vector3(x,0.819-sag,0.714),tint.darkened(0.18))
	# Lived-in shaded trade face. Counter on the left only: the right bay stays
	# physically and visually open along the existing approach.
	part(Vector3(-0.435,0.281,0.43),Vector3(0.721,0.317,0.231),OAK.lightened(0.13))
	part(Vector3(-0.435,0.455,0.43),Vector3(0.783,0.067,0.277),OAK.lightened(0.26))
	for i in 3:
		var x:float=-0.697+float(i)*0.205
		part(Vector3(x,0.52,0.435),Vector3(0.147,0.093,0.174),WICKER.lightened(0.13))
		part(Vector3(x,0.568,0.435),Vector3(0.109,0.031,0.115),[Color("#8b7a50"),Color("#79534a"),Color("#7a8060")][i])
	for x in [0.377,0.641]:
		part(Vector3(x,0.266,-0.408),Vector3(0.214,0.243,0.216),WICKER)
		part(Vector3(x,0.402,-0.408),Vector3(0.23,0.027,0.233),OAK.lightened(0.19))
	part(Vector3(0.46,0.065,0.485),Vector3(0.269,0.099,0.197),STONE.lightened(0.06))
	return finish_market_mesh()

func finish_market_mesh()->ArrayMesh:
	var m:=StandardMaterial3D.new()
	m.vertex_color_use_as_albedo=true
	m.vertex_color_is_srgb=true
	m.cull_mode=BaseMaterial3D.CULL_DISABLED
	m.roughness=0.96
	m.metallic_specular=0.08
	st.set_material(m);st.index()
	return st.commit()
