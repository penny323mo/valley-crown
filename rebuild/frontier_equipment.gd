extends RefCounted
## Original vertex-colored wardrobe. One merged draw surface per attachment.
static var surface:StandardMaterial3D
static var meshes:Dictionary={}
const BRUSHED=Color("#626769")
const DARK_IRON=Color("#414748")
const OCHRE=Color("#ad8050")
const RATTAN=Color("#bd945e")

static func attach(rig:Node3D,kind:String,tint:Color)->int:
	var skeletons=rig.find_children("*","Skeleton3D",true,false)
	if skeletons.is_empty():return 0
	var skeleton=skeletons[0] as Skeleton3D
	var fitted=0
	if kind=="spear":
		fitted+=fit(skeleton,"Head",pack("helm",tint))
		fitted+=fit(skeleton,"spine_03",pack("mantle",tint))
	elif kind=="labor":
		fitted+=fit(skeleton,"Head",pack("hood",tint))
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

static func profiles(s:SurfaceTool,rings:Array,step:int,base:Color,secondary:Color,weave:bool=false):
	for i in range(rings.size()-1):
		for j in step:
			var a=TAU*j/step
			var b=TAU*(j+1)/step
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

static func pack(kind:String,team:Color)->Mesh:
	var tag=kind+team.to_html()
	if meshes.has(tag):return meshes[tag]
	var s=SurfaceTool.new();s.begin(Mesh.PRIMITIVE_TRIANGLES)
	if kind=="helm":
		profiles(s,[[Vector3(0,0.062,0),0.184,0.180],[Vector3(0,0.103,0),0.186,0.178],[Vector3(0,0.211,0),0.151,0.152],[Vector3(0,0.312,0),0.052,0.047],[Vector3(0,0.342,0),0.001,0.001]],12,BRUSHED,DARK_IRON)
	elif kind=="hood":
		profiles(s,[[Vector3(0,-0.022,0.019),0.178,0.155],[Vector3(0,0.091,0.021),0.160,0.148],[Vector3(0,0.243,0.021),0.144,0.145],[Vector3(0,0.285,0.070),0.022,0.035]],12,Color("#6d5944"),Color("#82715a"))
	elif kind=="mantle":
		profiles(s,[[Vector3(0,-0.237,0.038),0.20,0.149],[Vector3(0,-0.109,0.031),0.266,0.168],[Vector3(0,-0.043,0.025),0.320,0.159],[Vector3(0,0.017,0.017),0.235,0.117],[Vector3(0,0.053,0.012),0.147,0.089]],10,team.darkened(0.38),team.darkened(0.26))
	else:
		var rows=[]
		for i in 12:
			var progress=float(i)/11.0
			rows.append([Vector3(0,-0.39+progress*0.60,0.22+progress*0.04),0.14+progress*0.112+(0.013 if i%2==1 else 0.0),0.096+progress*0.080])
		profiles(s,rows,12,RATTAN,OCHRE,true)
		profiles(s,[[Vector3(0,0.16,0.26),0.253,0.172],[Vector3(0,0.20,0.26),0.264,0.181],[Vector3(0,0.24,0.26),0.242,0.166]],12,Color("#68492d"),OCHRE)
	s.generate_normals()
	if surface==null:
		surface=StandardMaterial3D.new();surface.vertex_color_use_as_albedo=true;surface.roughness=0.94
		surface.cull_mode=BaseMaterial3D.CULL_DISABLED
	s.set_material(surface)
	var result=s.commit()
	meshes[tag]=result
	return result
