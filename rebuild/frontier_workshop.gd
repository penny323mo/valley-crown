extends RefCounted
const Roof=preload("res://frontier_roof.gd")
const Grounding=preload("res://frontier_grounding.gd")
const COLORS=["#8c8070","#645748","#48382b","#756451","#77685c","#65564b","#958068","#726452"]
var batches:Array[SurfaceTool]=[]

func box(slot:int,p:Vector3,sz:Vector3,rot:float=0.0):
	var b=BoxMesh.new()
	b.size=sz
	batches[slot].append_from(b,0,Transform3D(Basis(Vector3.RIGHT,rot),p))

func build(parent:Node3D,p:Vector3)->Node3D:
	batches.clear()
	for i in COLORS.size():
		var s=SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		batches.append(s)
	var n=Node3D.new()
	n.name="WestLoadingWorkshop"
	n.position=p
	parent.add_child(n)
	# +Z opens toward the working lane. Slate over the rear store, split shingles over the bay.
	box(0,Vector3(0,0.06,0),Vector3(1.48,0.12,1.17))
	box(0,Vector3(0,0.11,0.69),Vector3(1.40,0.13,0.25))
	box(1,Vector3(0,0.64,-0.49),Vector3(1.31,1.04,0.08))
	for side in [-1,1]:
		box(1,Vector3(0.65*side,0.60,-0.20),Vector3(0.085,0.93,0.56))
		for z in [-0.51,0.04,0.59]:
			box(2,Vector3(0.65*side,0.59,z),Vector3(0.095,1.04,0.095))
		box(2,Vector3(0.65*side,0.94,0.35),Vector3(0.075,0.073,0.59),-0.23)
		box(2,Vector3(0.65*side,0.89,0.47),Vector3(0.048,0.044,0.34),-0.77)
		# Gable infill in stepped horizontal timber courses, hidden behind shingle edges.
		for course in 8:
			var h=float(course)*0.039
			box(3,Vector3(side*0.651,1.255+h,-0.19),Vector3(0.057,0.053,0.84-h*2.67))
	box(2,Vector3(0,1.02,0.57),Vector3(1.41,0.094,0.101))
	box(2,Vector3(0,1.49,-0.19),Vector3(1.56,0.060,0.074))
	# Functional alcove: loaded threshold, paired storage bins, visible tools and shelf.
	box(4,Vector3(-0.40,0.40,-0.20),Vector3(0.31,0.045,0.38))
	box(2,Vector3(-0.40,0.19,-0.20),Vector3(0.24,0.24,0.28))
	for i in 3:
		box(6+i%2,Vector3(-0.44+float(i)*0.085,0.46,-0.19),Vector3(0.065,0.085,0.16),0.08*i)
	for i in 2:
		var x=0.31+float(i)*0.19
		box(5,Vector3(x,0.23,0.25),Vector3(0.165,0.23,0.20))
		box(2,Vector3(x,0.27,0.25),Vector3(0.173,0.025,0.207))
		box(2,Vector3(x,0.17,0.25),Vector3(0.173,0.024,0.207))
	var combined=ArrayMesh.new()
	for slot in COLORS.size():
		var material=StandardMaterial3D.new()
		material.albedo_color=Color(COLORS[slot])
		material.roughness=0.93
		material.metallic_specular=0.12
		batches[slot].set_material(material)
		batches[slot].commit(combined)
	batches.clear()
	var visual=MeshInstance3D.new()
	visual.mesh=combined
	n.add_child(visual)
	var roof:=Roof.new()
	roof.tile_field(-0.80,0.80,Vector3(0,1.56,-0.19),-1.0,0.465,0.345,0.6)
	roof.tile_field(-0.80,0.80,Vector3(0,1.56,-0.19),1.0,0.465,0.345,1.4)
	roof.tile_field(-0.80,0.80,Vector3(0,1.205,0.22),1.0,0.53,0.207,1.8)
	roof.attach(n,true)
	Grounding.apply(n,"storehouse")
	return n
