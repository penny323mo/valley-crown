extends RefCounted
## New Wardens frontline recruit surfaces on the live animated base rig.
## The old blue board is removed from the rendered mesh only. All skin
## bindings, other triangles, animation data and gameplay stay unchanged.
static var stripped:Dictionary={}
static var gear:Dictionary={}
static var surface:StandardMaterial3D
const GRIP_CENTER=Vector3(0.077,-0.039,0.017)
const GRIP_SIZE=Vector3(0.151,0.029,0.035)

static func coat_triangle(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,tint:Color):
	for p in [a,b,c]:
		st.set_color(tint)
		st.add_vertex(p)

static func quad(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,tint:Color):
	coat_triangle(st,a,b,c,tint)
	coat_triangle(st,a,c,d,tint)

static func part(st:SurfaceTool,at:Vector3,size:Vector3,tint:Color):
	var box=BoxMesh.new()
	box.size=size
	var arrays=box.surface_get_arrays(0)
	var verts:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	for i in arrays[Mesh.ARRAY_INDEX]:
		st.set_color(tint)
		st.add_vertex(verts[i]+at)

static func finish(st:SurfaceTool)->ArrayMesh:
	st.generate_normals()
	if surface==null:
		surface=StandardMaterial3D.new()
		surface.vertex_color_use_as_albedo=true
		surface.vertex_color_is_srgb=true
		surface.cull_mode=BaseMaterial3D.CULL_DISABLED
		surface.roughness=0.86
		surface.metallic_specular=0.16
	st.set_material(surface)
	st.index()
	return st.commit()

static func heater_shape(tint:Color)->ArrayMesh:
	if gear.has(tint):return gear[tint]
	var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var outline=[Vector2(-0.244,0.355),Vector2(0,0.362),Vector2(0.244,0.355),
		Vector2(0.273,0.223),Vector2(0.228,-0.073),Vector2(0.133,-0.249),
		Vector2(0,-0.387),Vector2(-0.133,-0.249),Vector2(-0.228,-0.073),Vector2(-0.273,0.223)]
	var facing=tint.darkened(0.29).lerp(Color("#6b5b47"),0.30)
	var grain=Color("#614933")
	var edge=Color("#b29c78")
	var clean=Color("#a79e88")
	# Curved laminated wood, inset from the hide edge; not a thin painted quad.
	for i in outline.size():
		var a:Vector2=outline[i];var b:Vector2=outline[(i+1)%outline.size()]
		var al=Vector3(a.x,a.y,0.068);var bl=Vector3(b.x,b.y,0.068)
		var af=Vector3(a.x,a.y,0.102);var bf=Vector3(b.x,b.y,0.102)
		var ai=Vector3(a.x*0.89,a.y*0.91,0.116);var bi=Vector3(b.x*0.89,b.y*0.91,0.116)
		coat_triangle(st,ai,bi,Vector3(0,0.021,0.161),facing.lightened(0.08 if i%3==0 else 0.01))
		quad(st,af,bf,bi,ai,edge.darkened(0.14 if i in [4,5,6,7] else 0.0))
		quad(st,al,bl,bf,af,Color("#4f493d"))
		coat_triangle(st,bl,al,Vector3(0,0.008,0.124),grain.darkened(0.04*(i%4)))
	# Narrow ash cross-braces on the reverse terminate at the physical handle.
	part(st,Vector3(0,0.197,0.081),Vector3(0.392,0.042,0.044),grain.lightened(0.16))
	part(st,Vector3(0,-0.155,0.082),Vector3(0.267,0.038,0.042),grain)
	# Align the handle with the flesh between wrist and fingers. The inherited
	# prop bone begins at the wrist (x=0), not at the centre of the palm.
	part(st,GRIP_CENTER,GRIP_SIZE,Color("#493324"))
	for x in [-0.010,0.164]:
		part(st,Vector3(x,GRIP_CENTER.y,0.071),Vector3(0.035,0.058,0.116),Color("#635445"))
	# Broad pale bent iron strap reads as a structured shield face at phone scale.
	var pattern=[[Vector3(-0.075,0.326,0.123),Vector3(0.075,0.326,0.123),Vector3(0.074,0.035,0.171),Vector3(-0.074,0.035,0.171)],
		[Vector3(-0.074,0.035,0.171),Vector3(0.074,0.035,0.171),Vector3(0.044,-0.278,0.126),Vector3(-0.044,-0.278,0.126)]]
	for q in pattern:quad(st,q[0],q[1],q[2],q[3],clean)
	for x in [-1.0,1.0]:
		quad(st,Vector3(x*0.09,0.108,0.162),Vector3(x*0.202,0.207,0.125),
			Vector3(x*0.174,0.137,0.139),Vector3(x*0.089,0.066,0.164),clean.darkened(0.06))
	for i in 10:
		var a=TAU*i/10.0;var b=TAU*(i+1)/10.0
		var rear=Vector3(cos(a)*0.069,0.031+sin(a)*0.078,0.174)
		var next=Vector3(cos(b)*0.069,0.031+sin(b)*0.078,0.174)
		coat_triangle(st,rear,next,Vector3(0,0.026,0.203),Color("#776d5a").lightened(0.035*(i%3)))
	var mesh=finish(st)
	gear[tint]=mesh
	return mesh

static func folded_surcoat(tint:Color,side:float)->ArrayMesh:
	var key=["coat",tint,side]
	if gear.has(key):return gear[key]
	var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Split falls are fitted independently to the actual thighs, so the opening
	# follows the walk rather than binding the legs into a plate / static skirt.
	var cloth=tint.darkened(0.34).lerp(Color("#65574e"),0.32)
	var hem=Color("#b5a17b")
	var rings=[
		[Vector3(-0.087*side,0.07,0.145),Vector3(0.025*side,0.07,0.16),Vector3(0.102*side,0.07,0.104),Vector3(0.117*side,0.07,-0.086),Vector3(0.034*side,0.07,-0.133),Vector3(-0.073*side,0.07,-0.119)],
		[Vector3(-0.056*side,-0.135,0.138),Vector3(0.080*side,-0.124,0.147),Vector3(0.145*side,-0.144,0.095),Vector3(0.150*side,-0.144,-0.087),Vector3(0.068*side,-0.133,-0.127),Vector3(-0.050*side,-0.129,-0.109)],
		[Vector3(-0.060*side,-0.321,0.113),Vector3(0.088*side,-0.324,0.138),Vector3(0.123*side,-0.303,0.091),Vector3(0.132*side,-0.304,-0.090),Vector3(0.067*side,-0.331,-0.131),Vector3(-0.049*side,-0.318,-0.112)]
	]
	for i in range(5):
		quad(st,rings[0][i],rings[0][i+1],rings[1][i+1],rings[1][i],cloth.lightened(0.045*(i%3)))
		var a:Vector3=rings[2][i];var b:Vector3=rings[2][i+1]
		var top_a=a+Vector3(0,0.035,0);var top_b=b+Vector3(0,0.035,0)
		quad(st,rings[1][i],rings[1][i+1],top_b,top_a,cloth.darkened(0.034*(i%3)))
		quad(st,top_a,top_b,b,a,hem.darkened(0.06*(i%3)))
	var mesh=finish(st)
	gear[key]=mesh
	return mesh

static func only_board(i:int,joints:PackedInt32Array,weights:PackedFloat32Array,bind:int,stride:int)->bool:
	var best=-1.0;var bone=-1
	for j in stride:
		var q=i*stride+j
		if weights[q]>best:
			best=weights[q]
			bone=joints[q]
	return bone==bind

static func cut_board(src:ArrayMesh,bind:int)->Dictionary:
	var key=[src.get_instance_id(),bind]
	if stripped.has(key):return stripped[key]
	var reduced=ArrayMesh.new()
	var removed=0
	for slot in src.get_surface_count():
		if src.surface_get_primitive_type(slot)!=Mesh.PRIMITIVE_TRIANGLES:return {}
		var a=src.surface_get_arrays(slot)
		var vertices:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var joints:PackedInt32Array=a[Mesh.ARRAY_BONES]
		var weights:PackedFloat32Array=a[Mesh.ARRAY_WEIGHTS]
		var indices:PackedInt32Array=a[Mesh.ARRAY_INDEX]
		if indices.is_empty() or joints.is_empty() or joints.size()!=weights.size():return {}
		@warning_ignore("integer_division")
		var stride=joints.size()/vertices.size()
		if stride!=4:return {}
		var kept=PackedInt32Array()
		for i in range(0,indices.size(),3):
			var x=indices[i];var y=indices[i+1];var z=indices[i+2]
			if only_board(x,joints,weights,bind,stride) and only_board(y,joints,weights,bind,stride) and only_board(z,joints,weights,bind,stride):
				removed+=1
			else:
				kept.append(x);kept.append(y);kept.append(z)
		if kept.is_empty():return {}
		a[Mesh.ARRAY_INDEX]=kept
		reduced.add_surface_from_arrays(src.surface_get_primitive_type(slot),a)
		reduced.surface_set_material(slot,src.surface_get_material(slot))
	if removed<24 or removed>65:return {}
	var result={"mesh":reduced,"removed":removed}
	stripped[key]=result
	return result

static func attach_part(skeleton:Skeleton3D,bone:String,id:String,mesh:Mesh):
	var index=skeleton.find_bone(bone)
	if index<0:return
	var socket=BoneAttachment3D.new()
	socket.name=id
	socket.bone_name=bone
	skeleton.add_child(socket)
	var render=MeshInstance3D.new()
	render.mesh=mesh
	render.basis=skeleton.get_bone_global_rest(index).basis.orthonormalized().inverse()
	socket.add_child(render)

static func apply(rig:Node3D,tint:Color,authentic:Mesh=null,actual_grip:Mesh=null,add_coat:bool=true)->int:
	var bones=rig.find_children("*","Skeleton3D",true,false)
	if bones.is_empty():return 0
	var skeleton=bones[0] as Skeleton3D
	var fields=skeleton.find_children("*","MeshInstance3D",true,false)
	for child in fields:
		var body=child as MeshInstance3D
		if not body.mesh is ArrayMesh or body.skin==null:continue
		var guard_bind=-1
		for i in body.skin.get_bind_count():
			if body.skin.get_bind_name(i)=="prop_shield":guard_bind=i;break
		if guard_bind<0 or skeleton.find_bone("prop_shield")<0:continue
		var change=cut_board(body.mesh,guard_bind)
		if change.is_empty():continue
		body.mesh=change.mesh
		if authentic!=null and actual_grip!=null:
			attach_part(skeleton,"prop_shield","AuthenticVinishCurvedShield",authentic)
			attach_part(skeleton,"prop_shield","ExactOriginalShieldGrip",actual_grip)
		else:attach_part(skeleton,"prop_shield","WardensHeaterShield",heater_shape(tint))
		if add_coat:
			attach_part(skeleton,"thigh_l","WardensSurcoatLeft",folded_surcoat(tint,1.0))
			attach_part(skeleton,"thigh_r","WardensSurcoatRight",folded_surcoat(tint,-1.0))
		return change.removed
	return 0
