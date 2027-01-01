extends RefCounted
## Rigid axle articulation of the existing licensed source, not a new mesh asset.
## One cached five-surface mesh; four rigid bones (one chassis, three axles).
const SOURCE="res://art/frontier_donor/covered-ram-game.glb"
const SHA="a5cf618cf157aeccea1754d878b3afe8ca315d9edcf73039f02a08f223bfc4f4"
const CENTERS=[-2.1,0.,2.1]
const RADIUS=.51*.145
const EXPECTED={"Oak":[1500,480,480,480],"Oak_Dark":[396,256,256,256],"Iron":[560,736,736,736],"Cord":[336,0,0,0],"Hide":[96,0,0,0]}
const COMPONENTS={"Oak":[44,64],"Oak_Dark":[128],"Iron":[48,320]}
static var prepared:ArrayMesh
static var source_mesh:Mesh
static var binds:Skin
static var failed:=false

static func scope(v)->bool:
	if OS.has_feature("web") or v.staff_overview or v.sim==null or not v.sim.siege_enabled() or not OS.get_cmdline_user_args().is_empty() or not v.has_method("_lab_scope") or not bool(v.call("_lab_scope")):return false
	return String(v.get_script().resource_path)=="res://frontier_r51_spacing_view.gd" and v.sim.players.size()==4 and v.sim.open_identity=="v17_civic_crossroads_timber_model_4p_v1"

static func _root(parents:PackedInt32Array,x:int)->int:
	while parents[x]!=x:x=parents[x]
	return x

static func _roles(a:Array,name:String)->PackedInt32Array:
	var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	if p.is_empty() or ix.is_empty() or ix.size()%3!=0:return PackedInt32Array()
	var parent:=PackedInt32Array();parent.resize(p.size())
	for i in p.size():parent[i]=i
	# Weld UV/normal seams only for component recognition. Original vertices,
	# original indices and every original attribute remain intact.
	var weld:Dictionary={}
	for i in p.size():
		var key:=Vector3i(roundi(p[i].x*100000.),roundi(p[i].y*100000.),roundi(p[i].z*100000.))
		if weld.has(key):parent[i]=int(weld[key])
		else:weld[key]=i
	for i in range(0,ix.size(),3):
		var r:=_root(parent,ix[i]);var s:=_root(parent,ix[i+1]);var t:=_root(parent,ix[i+2])
		parent[s]=r;parent[t]=r
	var groups:Dictionary={}
	for i in range(0,ix.size(),3):
		var r:=_root(parent,ix[i])
		if not groups.has(r):groups[r]={"triangles":0,"low":p[ix[i]],"high":p[ix[i]]}
		var g:Dictionary=groups[r];g.triangles+=1
		for k in 3:
			var pt:=p[ix[i+k]]
			g.low=g.low.min(pt);g.high=g.high.max(pt)
	var role_for:Dictionary={}
	var counts:Array=[0,0,0,0]
	for id in groups:
		var g:Dictionary=groups[id];var lo:Vector3=g.low;var hi:Vector3=g.high;var role:=0
		if COMPONENTS.has(name) and int(g.triangles) in COMPONENTS[name] and (lo.x>1.33 or hi.x< -1.33) and hi.y<1.021:
			for row in 3:
				var center:float=CENTERS[row]
				if lo.z>=center-.511 and hi.z<=center+.511:role=row+1;break
		role_for[id]=role;counts[role]+=int(g.triangles)
	if counts!=EXPECTED[name]:return PackedInt32Array()
	var roles:=PackedInt32Array();roles.resize(p.size())
	for i in ix:
		roles[i]=int(role_for[_root(parent,i)])
	return roles

static func _prepare(mesh:Mesh)->bool:
	if prepared!=null:return mesh==source_mesh
	if failed:return false
	failed=true
	if FileAccess.get_sha256(SOURCE)!=SHA or mesh==null or mesh.get_surface_count()!=5:return false
	var candidate:=ArrayMesh.new();var materials:Dictionary={}
	for s in mesh.get_surface_count():
		var mat:Material=mesh.surface_get_material(s)
		if mat==null or not EXPECTED.has(mat.resource_name) or materials.has(mat.resource_name):return false
		materials[mat.resource_name]=true
		var a:Array=mesh.surface_get_arrays(s)
		var roles:=_roles(a,mat.resource_name)
		if roles.is_empty():return false
		var bones:=PackedInt32Array();bones.resize(roles.size()*4)
		var weights:=PackedFloat32Array();weights.resize(roles.size()*4)
		for i in roles.size():bones[i*4]=roles[i];weights[i*4]=1.
		a[Mesh.ARRAY_BONES]=bones;a[Mesh.ARRAY_WEIGHTS]=weights
		candidate.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		candidate.surface_set_material(s,mat)
	var skin:=Skin.new()
	skin.add_bind(0,Transform3D.IDENTITY)
	for z in CENTERS:skin.add_bind(skin.get_bind_count(),Transform3D(Basis.IDENTITY,-Vector3(0.,.51,z)))
	prepared=candidate;source_mesh=mesh;binds=skin;failed=false
	return true

static func attach(actor:Node3D,visual:Node3D)->bool:
	var meshes:Array=visual.find_children("*","MeshInstance3D",true,false)
	if visual is MeshInstance3D:meshes.push_front(visual)
	if meshes.size()!=1:return false
	var node:MeshInstance3D=meshes[0]
	if node.skin!=null or not _prepare(node.mesh):return false
	var rig:=Skeleton3D.new();rig.name="NativeRamRigidAxles";node.add_child(rig)
	rig.add_bone("Chassis")
	rig.set_bone_rest(0,Transform3D.IDENTITY)
	for row in 3:
		var bone:=row+1;var pivot:=Vector3(0.,.51,CENTERS[row])
		rig.add_bone("Axle%d"%row);rig.set_bone_parent(bone,0)
		rig.set_bone_rest(bone,Transform3D(Basis.IDENTITY,pivot));rig.set_bone_pose_position(bone,pivot)
	node.mesh=prepared;node.skin=binds;node.skeleton=node.get_path_to(rig)
	# Wheels rotate within the original round tire envelope; no culling bound growth.
	node.custom_aabb=source_mesh.get_aabb()
	actor.set_meta("native_ram_wheel_rig",rig);actor.set_meta("native_ram_wheel_angle",0.)
	return true

static func roll(actor:Node3D,previous:Vector3,delta:float,max_step:float)->void:
	if not actor.has_meta("native_ram_wheel_rig") or delta<=0. or not actor.visible:return
	var shift:=actor.position-previous;shift.y=0.
	if shift.length_squared()<.00000025 or shift.length()>max_step:return
	var forward:=actor.basis.z;forward.y=0.
	if forward.length_squared()<.001:return
	var angle:=wrapf(float(actor.get_meta("native_ram_wheel_angle",0.))+shift.dot(forward.normalized())/RADIUS,-PI,PI)
	var rig:Skeleton3D=actor.get_meta("native_ram_wheel_rig")
	for bone in range(1,4):rig.set_bone_pose_rotation(bone,Quaternion(Vector3.RIGHT,angle))
	actor.set_meta("native_ram_wheel_angle",angle)
