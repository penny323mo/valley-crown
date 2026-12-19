extends RefCounted
## Original chestnut cavalry, oriented along -Z like the ground-order adapter.
static var mats:Dictionary={}
static var sphere:SphereMesh
const HIP_UPPER=0.337
const HIP_LOWER=0.303
const HOOF_SOLE=0.045
const WRIST=Vector3(0.160,0.159,-0.286)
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
	var legs:Array[Dictionary]=[]
	for z in [-0.27,0.32]:
		for x in [-0.14,0.14]:
			var hip=Vector3(x,0.63,z)
			var knee=hip+Vector3(0,-0.30,0.076 if z>0 else -0.045)
			var ankle=hip+Vector3(0,-0.57,0.021)
			var lower_limb=limb(body,knee,ankle,0.036,lower)
			var upper_limb=limb(body,hip,knee,0.069,coat)
			var hoof=oval(body,ankle,Vector3(0.056,HOOF_SOLE,0.072),dark)
			legs.append({"hip":hip,"upper":upper_limb,"lower":lower_limb,"hoof":hoof})

	oval(body,Vector3(0,0.85,0.05),Vector3(0.253,0.064,0.245),tint.darkened(0.24))
	oval(body,Vector3(0,0.915,0.07),Vector3(0.151,0.087,0.194),lower)
	var rider=Node3D.new();body.add_child(rider);rider.position=Vector3(0,0.99,0.075)
	oval(rider,Vector3(0,0.202,-0.025),Vector3(0.164,0.244,0.111),tint.darkened(0.12))
	oval(rider,Vector3(0,0.426,-0.062),Vector3(0.087,0.108,0.086),Color("#bfa282"))
	oval(rider,Vector3(0,0.482,-0.067),Vector3(0.093,0.086,0.093),Color("#68696b"))
	for x in [-0.173,0.173]:
		limb(rider,Vector3(x*0.52,-0.015,0.02),Vector3(x,-0.15,-0.09),0.063,lower)
		limb(rider,Vector3(x,-0.15,-0.09),Vector3(x*1.11,-0.31,0.049),0.043,dark)
	# The left hand remains toward the reins. The active, right hand and shaft
	# share the exact same swept grip socket, rather than two loose meshes.
	limb(rider,Vector3(-0.139,0.291,-0.006),Vector3(-0.174,0.177,-0.136),0.047,tint.darkened(0.12))
	limb(rider,Vector3(-0.174,0.177,-0.136),Vector3(-0.132,0.160,-0.282),0.039,lower)
	oval(rider,Vector3(-0.132,0.160,-0.282),Vector3(0.040,0.039,0.046),dark)
	var shoulder=Vector3(0.139,0.291,-0.006)
	var elbow=Vector3(0.203,0.155,-0.13)
	var arm=limb(rider,shoulder,elbow,0.047,tint.darkened(0.12))
	var forearm=limb(rider,elbow,WRIST,0.039,lower)
	var socket=Node3D.new();socket.name="LanceGrip";rider.add_child(socket)
	oval(socket,Vector3.ZERO,Vector3(0.039,0.038,0.048),dark).name="RightGlove"
	var lance=Node3D.new();socket.add_child(lance);lance.name="Lance"
	limb(lance,Vector3(0,0,0.39),Vector3(0,0,-0.79),0.017,Color("#73583c")).name="ContinuousShaft"
	limb(lance,Vector3(0,0,-0.769),Vector3(0,0,-0.98),0.028,Color("#a4a7a6")).name="LanceHead"
	view.set_meta("mount_body",body)
	view.set_meta("mount_legs",legs)
	view.set_meta("mount_rider",rider)
	view.set_meta("mount_arm",arm)
	view.set_meta("mount_forearm",forearm)
	view.set_meta("mount_grip",socket)
	view.set_meta("mount_lance",lance)
	view.set_meta("mount_shoulder",shoulder)
	pose(view,false,0.0,0.0)

static func reposition(n:MeshInstance3D,a:Vector3,b:Vector3,rx:float):
	var axis=(b-a).normalized()
	var ref=Vector3.RIGHT if absf(axis.x)<0.96 else Vector3.UP
	var right=ref.cross(axis).normalized()
	n.transform=Transform3D(Basis(right*rx,axis.cross(right)*rx,axis*(a.distance_to(b)*0.5+0.028)),(a+b)*0.5)

static func update_leg(body:Node3D,row:Dictionary,reach:float,lift:float,lead:float):
	var hip:Vector3=row.hip
	# Derive the contact target in the mount root frame and cancel the body bob
	# and pitch. A supporting hoof stays at the ground while the torso moves.
	var target=Vector3(hip.x,HOOF_SOLE+lift,hip.z+reach)
	var local=body.transform.affine_inverse()*target
	var axis=Vector2(local.y-hip.y,local.z-hip.z)
	var distance=clampf(axis.length(),0.13,HIP_UPPER+HIP_LOWER-0.002)
	var along=axis.normalized()
	var offset=(HIP_UPPER*HIP_UPPER-HIP_LOWER*HIP_LOWER+distance*distance)/(distance*2.0)
	var flare=sqrt(maxf(0.0,HIP_UPPER*HIP_UPPER-offset*offset))
	# Forelimbs and hocks fold in opposing directions, in the actual sagittal plane.
	var bend=Vector2(-along.y,along.x)*lead
	var y_z=Vector2(hip.y,hip.z)+along*offset+bend*flare
	var knee=Vector3(hip.x,y_z.x,y_z.y)
	reposition(row.upper,hip,knee,0.069)
	reposition(row.lower,knee,local,0.036)
	var hoof:MeshInstance3D=row.hoof
	hoof.position=local
	# Keep hoof sole level with terrain and let the toe unroll only in flight.
	hoof.rotation.x=-body.rotation.x+signf(reach)*lift*1.25

static func pose(view:Node3D,moving:bool,phase:float,cooldown:float):
	var body:Node3D=view.get_meta("mount_body")
	var legs:Array=view.get_meta("mount_legs")
	var rider:Node3D=view.get_meta("mount_rider")
	var grip:Node3D=view.get_meta("mount_grip")
	# The simulation records impact when cooldown is reset to 1.0. Show full
	# lowered reach immediately, then recover; don't pretend to change hit timing.
	var thrust=smoothstep(0.47,0.86,clampf(cooldown,0.0,1.0))
	if moving:thrust*=0.35
	var lope=sin(phase)
	body.position.y=(absf(lope)*0.039) if moving else 0.0
	body.rotation.x=(lope*0.037 if moving else 0.0)+0.025*thrust
	for i in legs.size():
		var a=phase+[0.00,PI,PI*1.21,PI*0.21][i]
		var stride=cos(a)*0.24 if moving else 0.0
		var lift=maxf(sin(a),0.0)*0.143 if moving else 0.0
		update_leg(body,legs[i],stride,lift,-1.0 if i<2 else 1.0)
	rider.rotation.x=-0.145*thrust+(0.018*lope if moving else 0.0)
	grip.position=WRIST+Vector3(0.015*thrust,-0.020*thrust,-0.159*thrust)
	var lance:Node3D=view.get_meta("mount_lance")
	lance.rotation=Vector3(lerpf(0.95,0.035,thrust),lerpf(-0.15,0.015,thrust),0.0)
	var shoulder:Vector3=view.get_meta("mount_shoulder")
	var bend=Vector3(0.226-0.037*thrust,0.169,lerpf(-0.131,-0.221,thrust))
	reposition(view.get_meta("mount_arm"),shoulder,bend,0.047)
	reposition(view.get_meta("mount_forearm"),bend,grip.position,0.039)

static func animate(view:Node3D,moving:bool,cooldown:float=0.0):
	var phase=Time.get_ticks_msec()*0.017 + (view.get_instance_id()%97)*0.19
	pose(view,moving,phase,cooldown)
