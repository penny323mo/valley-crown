extends RefCounted
## Original vertex-colored wardrobe. One merged draw surface per attachment.
const AshArcher=preload("res://frontier_ash_archer.gd")
static var materials:Dictionary={}
static var meshes:Dictionary={}
const BRUSHED=Color("#626769")
const DARK_IRON=Color("#414748")
const OCHRE=Color("#ad8050")
const RATTAN=Color("#bd945e")

static func attach(rig:Node3D,kind:String,tint:Color,faction:String="wardens")->int:
	var skeletons=rig.find_children("*","Skeleton3D",true,false)
	if skeletons.is_empty():return 0
	var skeleton=skeletons[0] as Skeleton3D
	var fitted=0
	var rider=faction=="riders"
	if kind=="spear":
		fitted+=fit(skeleton,"Head",pack("rider_cap" if rider else "helm",tint))
		fitted+=fit(skeleton,"spine_03",pack("rider_armor" if rider else "mantle",tint))
	elif kind=="bow":
		fitted+=fit(skeleton,"spine_03",AshArcher.gear(tint) if rider else pack("watch_bow",tint))
	elif kind=="labor":
		fitted+=fit(skeleton,"Head",pack("rider_coif" if rider else "hood",tint))
		fitted+=fit(skeleton,"spine_03",pack("basket",tint))
	return fitted

static func fit(skeleton:Skeleton3D,bone:String,mesh:Mesh)->int:
	var index=skeleton.find_bone(bone)
	if index<0:return 0
	var slot=BoneAttachment3D.new()
	slot.name="Wardrobe_"+bone
	slot.bone_name=bone
	skeleton.add_child(slot)
	var n=MeshInstance3D.new()
	n.mesh=mesh
	# Equipment is authored in rest-world axes relative to the bone head.
	n.basis=skeleton.get_bone_global_rest(index).basis.orthonormalized().inverse()
	slot.add_child(n)
	return 1

static func profiles(s:SurfaceTool,rings:Array,step:int,base:Color,secondary:Color,weave:bool=false,open_face:bool=false):
	for i in range(rings.size()-1):
		for j in step:
			var a=TAU*j/step
			var b=TAU*(j+1)/step
			if open_face and i<2 and sin((a+b)*0.5)>0.59:continue
			var p=sample_ring(rings[i],a);var q=sample_ring(rings[i],b)
			var r=sample_ring(rings[i+1],a);var t=sample_ring(rings[i+1],b)
			var band=((i+j)%2==0) if weave else (i==0 or i==rings.size()-2)
			var shade=secondary if band else base
			if weave and j%3==0:shade=shade.darkened(0.13)
			for point in [p,r,q,q,r,t]:
				s.set_color(shade)
				s.add_vertex(point)
static func sample_ring(r:Array,a:float)->Vector3:
	return r[0]+Vector3(cos(a)*r[1],0,sin(a)*r[2])

# Keep the inherited skinned hand props untouched. Armour is fitted only to measured
# head/torso geometry (rest-space head width 0.181 m; old cap width 0.372 m).
static func panel(s:SurfaceTool,corners:Array,tone:Color):
	for i in [0,1,2,0,2,3]:
		s.set_color(tone)
		s.add_vertex(corners[i])

static func helm(s:SurfaceTool):
	profiles(s,[[Vector3(0,0.105,0.000),0.101,0.114],
		[Vector3(0,0.117,0.000),0.107,0.119],
		[Vector3(0,0.132,0.000),0.106,0.116],
		[Vector3(0,0.186,-0.010),0.092,0.099],
		[Vector3(0,0.234,-0.018),0.054,0.063],
		[Vector3(0,0.259,-0.018),0.010,0.014],
		[Vector3(0,0.263,-0.018),0.001,0.001]],24,BRUSHED,DARK_IRON)
	# Nasal iron folded down from the brow; actual nose reaches z=0.133 rest-offset.
	var apex=Vector3(0,0.044,0.154)
	panel(s,[Vector3(-0.026,0.122,0.119),Vector3(0,0.127,0.136),apex,Vector3(-0.015,0.049,0.143)],BRUSHED.lightened(0.14))
	panel(s,[Vector3(0,0.127,0.136),Vector3(0.026,0.122,0.119),Vector3(0.015,0.049,0.143),apex],DARK_IRON)
	# Thin lobed cap seam follows each dome ring. Larger hue contrast hid the face in the old model.
	var rings=[[0.136,0.108,0.116,0.0],[0.187,0.094,0.099,-0.010],[0.234,0.055,0.064,-0.018],[0.260,0.011,0.015,-0.018]]
	for k in 4:
		var dir=PI*0.5+k*PI*0.5
		for i in range(rings.size()-1):
			var verts=[]
			for q in [[i,-1],[i,1],[i+1,1],[i+1,-1]]:
				var v=rings[q[0]]
				var a=dir+0.062*q[1]
				verts.append(Vector3(cos(a)*v[1],v[0],sin(a)*v[2]+v[3]))
			panel(s,verts,Color("#77807b"))

static func hood(s:SurfaceTool):
	# Front opening avoids pulling a cylindrical lip over the villager's nose/mouth.
	profiles(s,[[Vector3(0,-0.043,-0.006),0.132,0.103],
		[Vector3(0,0.030,-0.008),0.111,0.105],
		[Vector3(0,0.111,-0.013),0.104,0.118],
		[Vector3(0,0.155,-0.015),0.101,0.112],
		[Vector3(0,0.199,-0.021),0.080,0.092],
		[Vector3(0,0.221,-0.024),0.051,0.064],
		[Vector3(0,0.226,-0.023),0.009,0.020]],20,Color("#746553"),Color("#443b30"),false,true)
	for side in [-1.0,1.0]:
		panel(s,[Vector3(side*0.105,0.101,0.063),Vector3(side*0.091,0.106,0.084),Vector3(side*0.101,-0.040,0.073),Vector3(side*0.119,-0.045,0.055)],Color("#a59173"))

static func coat(s:SurfaceTool,team:Color):
	# Cross the shoulders instead of the previous 64 cm-wide single-profile bib.
	profiles(s,[[Vector3(0,-0.168,0.004),0.164,0.146],[Vector3(0,-0.089,0.002),0.193,0.155],
		[Vector3(0,0.024,0.012),0.221,0.149],[Vector3(0,0.106,0.004),0.214,0.137],
		[Vector3(0,0.171,-0.001),0.152,0.118],[Vector3(0,0.195,-0.008),0.093,0.081]],
		20,Color("#716958"),Color("#49463b"))
	var cloth=team.darkened(0.23).lerp(Color("#82725f"),0.37)
	# Split centre-facing textile ends let the undercoat show and read as real clothes.
	for side in [-1.0,1.0]:
		panel(s,[Vector3(side*0.052,0.156,0.095),Vector3(side*0.121,0.134,0.123),
			Vector3(side*0.122,0.028,0.139),Vector3(side*0.053,0.031,0.161)],cloth)
		panel(s,[Vector3(side*0.053,0.031,0.161),Vector3(side*0.122,0.028,0.139),
			Vector3(side*0.109,-0.166,0.117),Vector3(side*0.063,-0.193,0.149)],cloth.darkened(0.12))
	panel(s,[Vector3(-0.13,-0.084,0.129),Vector3(0.134,-0.084,0.131),
		Vector3(0.135,-0.12,0.130),Vector3(-0.131,-0.120,0.130)],Color("#4e3827"))
	panel(s,[Vector3(-0.027,-0.084,0.167),Vector3(0.026,-0.084,0.167),
		Vector3(0.026,-0.119,0.167),Vector3(-0.027,-0.119,0.167)],OCHRE)

# A lower, flat-crowned riding cap and a muted cloth neck wrap distinguish the
# Riders from the high tapered steel guard helmet at the same team color.
static func riding_head(s:SurfaceTool,team:Color,civilian:bool):
	var wool = Color("#78513e") if civilian else Color("#655149")
	var trim = (Color("#a18366") if civilian else Color("#a39277")).lerp(team,0.18)
	profiles(s,[[Vector3(0,0.106,-0.012),0.106,0.121],
		[Vector3(0,0.125,-0.014),0.111,0.123],
		[Vector3(0,0.165,-0.017),0.105,0.118],
		[Vector3(0,0.187,-0.023),0.096,0.112],
		[Vector3(0,0.221,-0.031),0.084,0.099],
		[Vector3(0,0.227,-0.035),0.053,0.070],
		[Vector3(0,0.228,-0.035),0.001,0.001]],18,wool,trim)
	# Open front: cloth tail drapes only from the two rear quadrants.
	var layers=[[-0.014,0.125,0.082], [0.032,0.120,0.10], [0.090,0.116,0.112], [0.14,0.105,0.112]]
	for i in range(layers.size()-1):
		for j in range(9,18):
			var a=TAU*j/18.0
			var b=TAU*(j+1)/18.0
			var low=layers[i]
			var high=layers[i+1]
			panel(s,[Vector3(cos(a)*low[1],low[0]+0.017*cos(a),sin(a)*low[2]-0.017),
				Vector3(cos(b)*low[1],low[0]+0.017*cos(b),sin(b)*low[2]-0.017),
				Vector3(cos(b)*high[1],high[0],sin(b)*high[2]-0.017),
				Vector3(cos(a)*high[1],high[0],sin(a)*high[2]-0.017)],
				wool.lightened(0.13) if i==0 else wool.darkened(0.09))
	# Wrapped top seam runs diagonally, not another peaked cap.
	panel(s,[Vector3(-0.089,0.205,0.014),Vector3(-0.064,0.228,-0.018),
		Vector3(0.054,0.229,-0.081),Vector3(0.081,0.208,-0.09)],trim.darkened(0.16))

static func riding_kit(s:SurfaceTool,team:Color,bow:bool):
	var saddle = Color("#51423a")
	var bridle = Color("#9a7a54")
	var dyed = Color("#75513e").lerp(team,0.25)
	if not bow:
		# Three clear rows of individually shaped leather lames, not a smooth circular cape.
		for row in 3:
			var y=0.104-0.082*row
			for j in 10:
				var a=TAU*j/10.0
				var b=TAU*(j+0.90)/10.0
				panel(s,[Vector3(cos(a)*0.200,y,sin(a)*0.157),Vector3(cos(b)*0.200,y,sin(b)*0.157),
					Vector3(cos(b)*0.185,y-0.074,sin(b)*0.171),Vector3(cos(a)*0.185,y-0.080,sin(a)*0.171)],
					saddle.lerp(dyed,0.22+float((j+row)%3)*0.17))
	# One sloping shoulder weather panel for melee, tapering scarf wrap for bows.
	var reach=0.222 if not bow else 0.194
	panel(s,[Vector3(-0.077,0.199,-0.052),Vector3(-reach,0.066,-0.037),
		Vector3(-0.173,-0.006,0.111),Vector3(-0.066,0.163,0.092)],dyed)
	panel(s,[Vector3(-0.077,0.199,-0.052),Vector3(-0.066,0.080,-0.174),
		Vector3(-0.169,-0.024,-0.137),Vector3(-reach,0.066,-0.037)],dyed.darkened(0.15))
	panel(s,[Vector3(-0.100,0.166,0.128),Vector3(-0.067,0.175,0.139),
		Vector3(0.151,-0.176,0.125),Vector3(0.106,-0.180,0.146)],bridle)
	panel(s,[Vector3(-0.092,0.161,-0.150),Vector3(-0.059,0.177,-0.163),
		Vector3(0.132,-0.179,-0.144),Vector3(0.091,-0.172,-0.164)],bridle.darkened(0.22))

static func bow_harness(s:SurfaceTool,team:Color):
	# Narrow vertical quiver-harness ribbons down the back and chest, no new
	# weapon meshes or fake prop sockets over the existing bow.
	var cloth=Color("#746d58").lerp(team,0.30)
	for side in [-1.0,1.0]:
		panel(s,[Vector3(-0.105,0.181,side*0.13),Vector3(-0.054,0.169,side*0.17),
			Vector3(0.128,-0.178,side*0.151),Vector3(0.074,-0.173,side*0.172)],cloth)
		panel(s,[Vector3(-0.136,-0.102,side*0.14),Vector3(0.140,-0.102,side*0.14),
			Vector3(0.142,-0.134,side*0.14),Vector3(-0.14,-0.134,side*0.14)],Color("#544436"))

static func pack(kind:String,team:Color)->Mesh:
	var tag=kind+team.to_html()
	if meshes.has(tag):return meshes[tag]
	var s=SurfaceTool.new();s.begin(Mesh.PRIMITIVE_TRIANGLES)
	if kind=="helm":helm(s)
	elif kind=="hood":hood(s)
	elif kind=="mantle":coat(s,team)
	elif kind=="rider_cap":riding_head(s,team,false)
	elif kind=="rider_coif":riding_head(s,team,true)
	elif kind=="rider_armor" or kind=="rider_bow":riding_kit(s,team,kind=="rider_bow")
	elif kind=="watch_bow":bow_harness(s,team)
	else:
		var rows=[]
		for i in 12:
			var progress=float(i)/11.0
			rows.append([Vector3(0,-0.39+progress*0.60,0.22+progress*0.04),0.14+progress*0.112+(0.013 if i%2==1 else 0.0),0.096+progress*0.080])
		profiles(s,rows,12,RATTAN,OCHRE,true)
		profiles(s,[[Vector3(0,0.16,0.26),0.253,0.172],[Vector3(0,0.20,0.26),0.264,0.181],[Vector3(0,0.24,0.26),0.242,0.166]],12,Color("#68492d"),OCHRE)
	s.generate_normals()
	var steel=kind=="helm"
	if not materials.has(steel):
		var mat=StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo=true
		mat.vertex_color_is_srgb=true
		mat.roughness=0.72 if steel else 0.94
		mat.metallic=0.29 if steel else 0.0
		mat.metallic_specular=0.32 if steel else 0.07
		mat.cull_mode=BaseMaterial3D.CULL_DISABLED
		materials[steel]=mat
	s.set_material(materials[steel])
	s.index()
	var result=s.commit()
	meshes[tag]=result
	return result
