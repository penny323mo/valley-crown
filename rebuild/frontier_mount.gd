extends RefCounted
## Original chestnut cavalry, oriented along -Z like the ground-order adapter.
static var mats:Dictionary={}
static var sphere:SphereMesh
static func mat(tint:Color)->StandardMaterial3D:
	if not mats.has(tint):
		var m=StandardMaterial3D.new();m.albedo_color=tint;m.roughness=0.91;mats[tint]=m
	return mats[tint]

static func oval(parent:Node3D,p:Vector3,axes:Vector3,tint:Color)->MeshInstance3D:
	if sphere==null:
		sphere=SphereMesh.new();sphere.radius=1.0;sphere.height=2.0;sphere.radial_segments=10;sphere.rings=6
	var n=MeshInstance3D.new();n.mesh=sphere;n.position=p;n.scale=axes;n.material_override=mat(tint);parent.add_child(n)
	return n

static func limb(parent:Node3D,a:Vector3,b:Vector3,rx:float,tint:Color)->MeshInstance3D:
	var n=oval(parent,(a+b)/2,Vector3(rx,rx,a.distance_to(b)/2+0.028),tint)
	n.look_at(parent.to_global(b),Vector3.RIGHT)
	return n

static func build(view:Node3D,tint:Color):
	var body=Node3D.new();view.add_child(body)
	var coat=Color("#62422d");var lower=Color("#382c23");var dark=Color("#262322")
	oval(body,Vector3(0,0.64,0.05),Vector3(0.23,0.24,0.49),coat)
	oval(body,Vector3(0,0.66,0.34),Vector3(0.25,0.24,0.26),coat)
	oval(body,Vector3(0,0.72,-0.26),Vector3(0.22,0.27,0.24),coat)
	limb(body,Vector3(0,0.73,-0.23),Vector3(0,1.07,-0.48),0.159,coat)
	limb(body,Vector3(0,1.10,-0.48),Vector3(0,0.96,-0.76),0.105,coat)
	oval(body,Vector3(0,0.958,-0.72),Vector3(0.088,0.060,0.103),lower)
	for x in [-0.065,0.065]:
		limb(body,Vector3(x,1.12,-0.48),Vector3(x*1.19,1.27,-0.45),0.024,lower)
		oval(body,Vector3(x*1.48,1.086,-0.546),Vector3(0.012,0.011,0.014),dark)
		limb(body,Vector3(x*1.35,1.02,-0.68),Vector3(x*1.30,1.22,-0.27),0.011,lower)
	limb(body,Vector3(0,0.85,-0.30),Vector3(0,1.16,-0.47),0.053,dark)
	limb(body,Vector3(0,0.72,0.48),Vector3(0,0.26,0.76),0.058,dark)
	var legs:Array[Node3D]=[]
	for z in [-0.27,0.32]:
		for x in [-0.14,0.14]:
			var hip=Node3D.new();hip.position=Vector3(x,0.63,z);body.add_child(hip)
			var elbow=Vector3(0,-0.30,0.076 if z>0 else -0.045)
			var hoof=Vector3(0,-0.57,0.021)
			limb(hip,Vector3.ZERO,elbow,0.069,coat)
			limb(hip,elbow,hoof,0.036,lower)
			oval(hip,hoof,Vector3(0.056,0.042,0.072),dark)
			legs.append(hip)
	oval(body,Vector3(0,0.85,0.05),Vector3(0.253,0.064,0.245),tint.darkened(0.24))
	oval(body,Vector3(0,0.915,0.07),Vector3(0.151,0.087,0.194),lower)
	var rider=Node3D.new();body.add_child(rider);rider.position=Vector3(0,0.99,0.075)
	oval(rider,Vector3(0,0.202,-0.025),Vector3(0.164,0.244,0.111),tint.darkened(0.12))
	oval(rider,Vector3(0,0.426,-0.062),Vector3(0.087,0.108,0.086),Color("#bfa282"))
	oval(rider,Vector3(0,0.482,-0.067),Vector3(0.093,0.086,0.093),Color("#68696b"))
	for x in [-0.173,0.173]:
		limb(rider,Vector3(x*0.52,-0.015,0.02),Vector3(x,-0.15,-0.09),0.063,lower)
		limb(rider,Vector3(x,-0.15,-0.09),Vector3(x*1.11,-0.31,0.049),0.043,dark)
		limb(rider,Vector3(x*0.80,0.291,-0.016),Vector3(x*0.74,0.139,-0.306),0.047,tint.darkened(0.12))
	limb(rider,Vector3(0.217,-0.28,0.34),Vector3(0.177,0.67,-0.53),0.018,Color("#6f5539"))
	limb(rider,Vector3(0.177,0.67,-0.53),Vector3(0.166,0.775,-0.61),0.027,Color("#989da1"))
	view.set_meta("mount_body",body);view.set_meta("mount_legs",legs)

static func animate(view:Node3D,moving:bool):
	var body:Node3D=view.get_meta("mount_body")
	var legs:Array=view.get_meta("mount_legs")
	var phase=Time.get_ticks_msec()*0.017 + (view.get_instance_id()%97)*0.19
	var stride=0.43 if moving else 0.0
	for i in legs.size():
		legs[i].rotation.x=sin(phase+(PI if i==1 or i==2 else 0.0))*stride
	body.position.y=(absf(sin(phase))*0.063) if moving else 0.0
	body.rotation.x=(sin(phase)*0.041) if moving else 0.0
