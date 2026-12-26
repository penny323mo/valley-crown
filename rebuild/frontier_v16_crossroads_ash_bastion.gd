extends RefCounted
## Crossroads V2-only Ash bastion. Actual licensed existing Ash mesh,
## coherent wider closed wooden gate and raised corner towers. A global
## seam-identical deformation preserves physical support and source topology.
const MatteCap=preload("res://frontier_v16_crossroads_ash_matte_cap.gdshader")
const Coping=preload("res://frontier_v16_crossroads_ash_coping_plan.gd")
const Real=preload("res://frontier_recovery_real_keep.gd")
const Budget=preload("res://frontier_realm_town_budget.gd")
const Curtain=preload("res://frontier_realm_curtain_compound.gd")
const Civic=preload("res://frontier_v14_civic_scale_match.gd")
const NODE="CrossroadsAshBastion"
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
# Smoothstep with analytic derivative: one function for each coincident
# point, irrespective of material. Plateau over existing actual towers.
static func ramp(lo:float,hi:float,p:float)->Vector2:
	var t:=clampf((p-lo)/(hi-lo),0.,1.)
	return Vector2(t*t*(3.-2.*t),6.*t*(1.-t)/(hi-lo))
static func bastion(q:Vector3)->Dictionary:
	var x:=q.x;var y:=q.y;var z:=q.z
	var gz:=ramp(1.,1.9,z)
	# R143b: height-only monotonic course mapping. R143's spatial height
	# field bent separately triangulated caps/backing into one another.
	# Every original horizontal course now maps to one common Y plane,
	# preserving physical layer order, central maximum and corner peaks.
	var course:=ramp(.5,3.,y)
	var h:=y*(1.-pow(y/3.8,4.));var dh:=1.-5.*pow(y/3.8,4.)
	var lift:=.165*course.x*h
	var dy:=1.+.165*(course.y*h+course.x*dh)
	# Widen the authentic gate leaves and masonry together. No extra object,
	# no opening through the closed native wooden doors, no seam splitting.
	var u:=clampf(absf(x)/1.10,0.,1.);var p:=pow(1.-u*u,2.)
	var X:=x*(1.+.30*p*gz.x)
	var dXdx:=1.+.30*(1.-u*u)*(1.-5.*u*u)*gz.x
	var dXdz:=x*.30*p*gz.y
	var nx:=X/HORIZONTAL_X;var nz:=z/HORIZONTAL_Z
	var xx:=1.-.12*pow(nz,4.);var zz:=1.-.12*pow(nx,4.)
	var xz:float=-.48*X*pow(nz,3.)/HORIZONTAL_Z
	var zx:float=-.48*z*pow(nx,3.)/HORIZONTAL_X
	return {"position":Vector3(X*xx,y+lift,z*zz),"jacobian":Basis(Vector3(xx*dXdx,0.,zx*dXdx),Vector3(0.,dy,0.),Vector3(xz+xx*dXdz,0.,zz+zx*dXdz))}
static func jacobian_bound(J:Basis)->float:
	# Rigorous per-vertex upper on spectral norm from Gram row sums.
	var xx:=J.x.length_squared();var yy:=J.y.length_squared();var zz:=J.z.length_squared()
	var xy:=absf(J.x.dot(J.y));var xz:=absf(J.x.dot(J.z));var yz:=absf(J.y.dot(J.z))
	return sqrt(maxf(xx+xy+xz,maxf(yy+xy+yz,zz+xz+yz)))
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
	var min_det:=INF;var max_j:=0.;var max_coping_j:=0.;var lod_count:=0;var mat_receipts:Array=[];var coping_lods:Array=[]
	for i:int in 5:
		var a:=src.surface_get_arrays(i)
		if src.surface_get_material(i).resource_name!=ROLES[i] or a[Mesh.ARRAY_INDEX].size()!=TRIS[i]*3:holder.free();reason="exact ash material/index";return false
		var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
		var tang:Variant=a[Mesh.ARRAY_TANGENT]
		if normals.size()!=p.size():holder.free();reason="actual normals absent";return false
		var tag:Dictionary={};var planned:Dictionary={}
		if i==0:
			tag=Coping.classify(p)
			if tag.is_empty():holder.free();reason="raw merlon source records";return false
			planned=Coping.split(a[Mesh.ARRAY_INDEX],tag,true)
			if planned.is_empty():holder.free();reason="actual exact 176 merlon groups not classified";return false
		for j:int in p.size():
			var raw_pos:Vector3=p[j];var local_scale:=Basis.IDENTITY;var adapted:=false
			if i==0:
				var graft:=Coping.reshape(raw_pos,tag.ids[j],tag.lower[j]==1)
				raw_pos=graft.p;local_scale=graft.J;adapted=graft.adapted
			var q:Vector3=(raw_pos-origin)*scale_v
			var warped:=bastion(q)
			var local_j:Basis=warped.jacobian
			var det:=local_j.determinant();min_det=minf(min_det,det)
			if det<=.30:holder.free();reason="nonpositive bastion Jacobian";return false
			var J:=local_j*scale_j*local_scale
			var upper:=jacobian_bound(local_j*scale_j)
			max_j=maxf(max_j,upper)
			if adapted:max_coping_j=maxf(max_coping_j,jacobian_bound(J))
			p[j]=warped.position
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
		if i==0:
			var body:PackedInt32Array=planned.body
			var merlons:PackedInt32Array=planned.merged
			var total:=body.duplicate();total.append_array(merlons)
			a[Mesh.ARRAY_INDEX]=total
			# The actual imported role0 lower LODs contain *only* authored
			# structural roof/curtain/body faces: 674, 195 and 45 triangles.
			# Keep those exact index streams/thresholds and their unchanged
			# vertex positions. The larger merlons replace only high detail.
			# The previous LOD budget HOLD was from falsely appending all
			# 1584 new decorative triangles to these zero-decoration LODs.
			var expected:Array[int]=[674,195,45]
			var ordinal:=0
			for k:float in levels:
				var was:PackedInt32Array=levels[k]
				var split:=Coping.split(was,tag,false)
				if split.is_empty() or split.body!=was or ordinal>=expected.size() or int(was.size()/3)!=expected[ordinal]:holder.free();reason="actual authored role0 lower LOD structural mismatch "+str(k);return false
				coping_lods.append({"threshold":k,"old":int(was.size()/3),"new":int(was.size()/3),"structural_stream_exact":true,"merlon_triangles":0})
				ordinal+=1
			if ordinal!=3:holder.free();reason="actual authored role0 lower LOD count";return false
		var mat:=prior.get_active_material(i) as StandardMaterial3D
		if mat==null or (i<=2 and (mat.albedo_texture==null or mat.normal_texture==null)):
			holder.free();reason="actual Ash material map missing "+str(i);return false
		var render_mat:Material=mat
		if i in [0,1]:
			var cap_diff:=load("res://art/fort/textures/modular_fort_01_trim_diff_1k.jpg") as Texture2D
			var cap_normal:=load("res://art/fort/textures/modular_fort_01_trim_nor_gl_1k.jpg") as Texture2D
			if cap_diff==null or cap_normal==null:holder.free();reason="exact CC0 capstone maps missing";return false
			var role_mat:=ShaderMaterial.new();role_mat.shader=MatteCap
			role_mat.resource_name=ROLES[i]
			role_mat.set_shader_parameter("side_diff",mat.albedo_texture)
			role_mat.set_shader_parameter("side_normal",mat.normal_texture)
			role_mat.set_shader_parameter("cap_diff",cap_diff)
			role_mat.set_shader_parameter("cap_normal",cap_normal)
			role_mat.set_shader_parameter("side_scale",.20 if i==0 else .30)
			role_mat.set_shader_parameter("cap_scale",.82)
			role_mat.set_shader_parameter("side_relief",.19)
			role_mat.set_shader_parameter("cap_relief",.065)
			render_mat=role_mat
		mat_receipts.append({"role":ROLES[i],"albedo":mat.albedo_texture.resource_path if mat.albedo_texture!=null else "","normal":mat.normal_texture.resource_path if mat.normal_texture!=null else "","normal_enabled":mat.normal_enabled,"matte_cap":i in [0,1]})
		Budget.append_one(out,shadow,a,render_mat,levels)
	holder.free()
	if lod_count!=15 or max_j>.35 or out.get_surface_count()!=5 or shadow.get_surface_count()!=5 or not out.get_aabb().position.is_equal_approx(Vector3(-2.842849,0.,-2.27919)) or not out.get_aabb().size.is_equal_approx(Vector3(5.685623,3.8,4.558301)):reason="LOD/Jacobian render budget "+str([lod_count,max_j]);return false
	out.shadow_mesh=shadow;mesh=out
	metrics={"triangles":5360,"merlon_source_groups":176,"rebuilt_merlons":132,"coping_lod_counts":coping_lods,"max_coping_j_bound":max_coping_j,"draw_surfaces":5,"shadow_surfaces":5,"lod_thresholds":lod_count,"min_warp_det":min_det,"max_world_j_bound":max_j,"bounds":str(mesh.get_aabb()),"materials":mat_receipts}
	return true
