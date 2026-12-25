extends RefCounted
## Separate authored desert fortress, Vinish.Dev CC BY4 source. Existing
## Ash-specific sandstone PBR overrides, preserved exact LOD index levels,
## no new asset or arbitrary faction tint. New civic typed geometry only.
const Real=preload("res://frontier_recovery_real_keep.gd")
const Budget=preload("res://frontier_realm_town_budget.gd")
const Curtain=preload("res://frontier_realm_curtain_compound.gd")
const Civic=preload("res://frontier_v14_civic_scale_match.gd")
const NODE="CivicTallAsh"
const ROLES=["Sandstone","Sand_Trim","Door_Wood","Iron","Void"]
const TRIS=[4906,923,84,528,1559]
const HORIZONTAL_X:=2.90
const HORIZONTAL_Z:=2.325
const WIDTH:=6.
const DEPTH:=4.8
const CHAMFER:=.75
static var mesh:ArrayMesh
static var reason:=""
static var metrics:Dictionary={}
static func supported(p:Vector3)->bool:
	var x:=absf(p.x);var z:=absf(p.z)
	return x<=WIDTH*.5+.00001 and z<=DEPTH*.5+.00001 and x+z<=WIDTH*.5+DEPTH*.5-CHAMFER+.00001 and p.y>=-.0001
static func exact_lods(src:Mesh,i:int)->Dictionary:
	# Godot 4.6.3 exact imported mesh private storage: existing array of
	# thresholds and index bytes. Fail closed on unknown layouts, preserve
	# every index; threshold scaled conservatively to normalized world size.
	var surfaces:Variant=src.get("_surfaces")
	if not surfaces is Array or i>=surfaces.size():return {}
	var data:Dictionary=surfaces[i]
	var raw:Variant=data.get("lods")
	if not raw is Array or raw.is_empty() or raw.size()%2!=0:return {}
	var count:int=data.index_count
	var index_data:PackedByteArray=data.index_data
	if count<=0 or index_data.size()%count!=0:return {}
	var stride:int=index_data.size()/count
	if stride not in [2,4]:return {}
	var result:Dictionary={}
	for j:int in range(0,raw.size(),2):
		var threshold:float=float(raw[j])
		var bits:PackedByteArray=raw[j+1]
		if threshold<=0. or bits.is_empty() or bits.size()%(stride*3)!=0:return {}
		var idx:=PackedInt32Array()
		for k:int in range(0,bits.size(),stride):
			var v:int=bits.decode_u16(k) if stride==2 else bits.decode_u32(k)
			if v<0 or v>=src.surface_get_array_len(i):return {}
			idx.append(v)
		# Physical warp Jacobian maximum < .35 from raw donor world units;
		# this conservative scalar retains high detail longer than raw fit.
		result[threshold*.35]=idx
	return result
static func prepare()->bool:
	if mesh!=null:return true
	reason=""
	var holder:=Node3D.new()
	if not Real.attach(holder,Color("#ca7266"),3.60,true,true,false,"off",false):holder.free();reason="existing authored ash material source absent";return false
	var prior:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
	if prior==null or prior.mesh==null or prior.mesh.get_surface_count()!=5:holder.free();reason="exact ash source mismatch";return false
	var src:Mesh=prior.mesh
	var bbox:=src.get_aabb()
	if not bbox.size.is_equal_approx(Vector3(26.88778,13.74355,26.88778)):
		holder.free();reason="raw exact ash bounds";return false
	var scale_v:=Vector3(5.8,3.8,4.65)/bbox.size
	var origin:=Vector3(bbox.get_center().x,bbox.position.y,bbox.get_center().z)
	var scale_j:=Basis.from_scale(scale_v)
	var out:=ArrayMesh.new();var shadow:=ArrayMesh.new()
	var min_det:=INF;var max_j:=0.;var lod_count:=0;var mat_receipts:Array=[]
	for i:int in 5:
		var a:=src.surface_get_arrays(i)
		if src.surface_get_material(i).resource_name!=ROLES[i] or a[Mesh.ARRAY_INDEX].size()!=TRIS[i]*3:holder.free();reason="exact ash material/index";return false
		var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
		var tang:Variant=a[Mesh.ARRAY_TANGENT]
		if normals.size()!=p.size():holder.free();reason="actual normals absent";return false
		for j:int in p.size():
			var q:Vector3=(p[j]-origin)*scale_v
			var x:=q.x;var z:=q.z
			var nx:=x/HORIZONTAL_X;var nz:=z/HORIZONTAL_Z
			var xx:=1.-.12*pow(nz,4.);var zz:=1.-.12*pow(nx,4.)
			var xz:float=-.48*x*pow(nz,3.)/HORIZONTAL_Z
			var zx:float=-.48*z*pow(nx,3.)/HORIZONTAL_X
			var local_j:=Basis(Vector3(xx,0.,zx),Vector3.UP,Vector3(xz,0.,zz))
			var det:=local_j.determinant();min_det=minf(min_det,det)
			if det<=.54:holder.free();reason="nonpositive warp Jacobian";return false
			var J:=local_j*scale_j
			# Frobenius bound on the XZ plane and Y separately.
			var upper:=maxf(sqrt(J.x.length_squared()+J.z.length_squared()),J.y.length())
			max_j=maxf(max_j,upper)
			p[j]=Vector3(x*xx,q.y,z*zz)
			if not supported(p[j]):holder.free();reason="actual ash vertex outside chamfer";return false
			var n:Vector3=(J.inverse().transposed()*normals[j]).normalized()
			normals[j]=n
			if tang is PackedFloat32Array and tang.size()==p.size()*4:
				var t:=J*Vector3(tang[j*4],tang[j*4+1],tang[j*4+2]);t=(t-n*n.dot(t)).normalized()
				tang[j*4]=t.x;tang[j*4+1]=t.y;tang[j*4+2]=t.z
		a[Mesh.ARRAY_VERTEX]=p;a[Mesh.ARRAY_NORMAL]=normals
		if tang is PackedFloat32Array:a[Mesh.ARRAY_TANGENT]=tang
		var levels:=exact_lods(src,i)
		if levels.is_empty():holder.free();reason="exact imported LOD index stream "+str(i);return false
		lod_count+=levels.size()
		var mat:=prior.get_active_material(i) as StandardMaterial3D
		if mat==null or (i<=2 and (mat.albedo_texture==null or mat.normal_texture==null)):
			holder.free();reason="actual Ash material map missing "+str(i);return false
		mat_receipts.append({"role":ROLES[i],"albedo":mat.albedo_texture.resource_path if mat.albedo_texture!=null else "","normal":mat.normal_texture.resource_path if mat.normal_texture!=null else "","normal_enabled":mat.normal_enabled})
		Budget.append_one(out,shadow,a,mat,levels)
	holder.free()
	if lod_count!=15 or max_j>.35 or out.get_surface_count()!=5:reason="LOD/Jacobian render budget "+str([lod_count,max_j]);return false
	out.shadow_mesh=shadow;mesh=out
	metrics={"triangles":8000,"draw_surfaces":5,"shadow_surfaces":5,"lod_thresholds":lod_count,"min_warp_det":min_det,"max_world_j_bound":max_j,"bounds":str(mesh.get_aabb()),"materials":mat_receipts}
	return true
static func mount(g,seat:int,holder:Node3D)->MeshInstance3D:
	if g==null or g.get_script()!=Civic or not g.openlands_enabled() or seat<0 or seat>=g.players.size() or g.players[seat].team!=1 or holder==null or holder.has_node(NODE) or not prepare():return null
	var p:Dictionary=g.players[seat]
	var node:=MeshInstance3D.new();node.name=NODE;node.mesh=mesh;holder.add_child(node)
	node.global_transform=Curtain.seat_transform(g.map,p.keep,p.entry,.85)
	return node
