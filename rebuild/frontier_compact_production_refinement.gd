extends RefCounted
## R132b source-authentic stable apertures and roof, no simulation changes.
const ORIGINAL_HERALDRY=preload("res://frontier_production_hall_role_art.gd")
static var stable_mesh:ArrayMesh
static var board_panels:ArrayMesh
static var threshold_mesh:ArrayMesh
static var failure:=""
static var proof:Dictionary={}

static func normal_tangent(a:Array,i:int,jac_z:float,jac_y:float):
	var norms:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
	if norms.size()<=i:return
	var n:=norms[i];n.z=(n.z-jac_y*n.y)/jac_z;norms[i]=n.normalized();a[Mesh.ARRAY_NORMAL]=norms
	if a[Mesh.ARRAY_TANGENT]==null:return
	var ts:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
	if ts.size()!=(norms.size()*4):return
	var q:=i*4;var t:=Vector3(ts[q],ts[q+1]+jac_y*ts[q+2],jac_z*ts[q+2]);t=(t-norms[i]*t.dot(norms[i])).normalized()
	ts[q]=t.x;ts[q+1]=t.y;ts[q+2]=t.z;a[Mesh.ARRAY_TANGENT]=ts

static func roof(a:Array)->int:
	var pp:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var changed:=0
	for i in pp.size():
		var p:=pp[i]
		if p.z<=.15:continue
		# Shorten the actual front eave ALONG its source roof pitch; no
		# protruding gable/raised separate roof piece. Ridge and rear stay exact.
		var t:=clampf((p.z-.15)/2.80,0.,1.)
		var d:=.42*t*t*(3.-2.*t);var dd:=.42*6.*t*(1.-t)/2.80
		p.z-=d;p.y+=1.145*d;pp[i]=p
		normal_tangent(a,i,1.-dd,1.145*dd)
		changed+=1
	a[Mesh.ARRAY_VERTEX]=pp
	return changed

static func doors(a:Array,iron:bool)->int:
	var pp:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var nn:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
	var tangents:PackedFloat32Array=a[Mesh.ARRAY_TANGENT] if a[Mesh.ARRAY_TANGENT]!=null else PackedFloat32Array()
	var changed:=0;var rot:=Basis(Vector3.UP,deg_to_rad(-48.))
	for i in pp.size():
		var p:=pp[i]
		if p.y<.03 or p.y>(1.18 if iron else 1.36) or p.z<2.245 or p.z>2.345:continue
		for x:float in [-3.0,0.,3.0]:
			if absf(p.x-x)>.77:continue
			var hinge:=Vector3(x-.75,0.,2.283)
			pp[i]=hinge+rot*(p-hinge)
			if nn.size()==pp.size():nn[i]=(rot*nn[i]).normalized()
			if tangents.size()==pp.size()*4:
				var idx:=i*4;var t:=rot*Vector3(tangents[idx],tangents[idx+1],tangents[idx+2]);tangents[idx]=t.x;tangents[idx+1]=t.y;tangents[idx+2]=t.z
			changed+=1;break
	a[Mesh.ARRAY_VERTEX]=pp;a[Mesh.ARRAY_NORMAL]=nn
	if tangents.size()==pp.size()*4:a[Mesh.ARRAY_TANGENT]=tangents
	return changed

static func front_wall(a:Array)->Dictionary:
	var pp:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var nn:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var old:PackedInt32Array=a[Mesh.ARRAY_INDEX];var remain:=PackedInt32Array();var removed:Array=[]
	for k in range(0,old.size(),3):
		var ids:Array=[old[k],old[k+1],old[k+2]]
		var p:=pp[ids[0]];var q:=pp[ids[1]];var r:=pp[ids[2]]
		var wide:=maxf(p.x,maxf(q.x,r.x))-minf(p.x,minf(q.x,r.x))>8.8
		var tall:=maxf(p.y,maxf(q.y,r.y))-minf(p.y,minf(q.y,r.y))>2.8
		if wide and tall and absf(p.z-2.25)<.003 and absf(q.z-2.25)<.003 and absf(r.z-2.25)<.003:
			removed.append(ids)
		else:
			for index in ids:remain.append(index)
	if removed.size()!=2 or uv.size()!=pp.size() or nn.size()!=pp.size():return {}
	a[Mesh.ARRAY_INDEX]=remain
	var ids:Array=removed[0]
	var x0:=Vector2(pp[ids[0]].x,pp[ids[0]].y);var x1:=Vector2(pp[ids[1]].x,pp[ids[1]].y);var x2:=Vector2(pp[ids[2]].x,pp[ids[2]].y)
	return {"x":[x0,x1,x2],"uv":[uv[ids[0]],uv[ids[1]],uv[ids[2]]],"winding":signf((pp[ids[1]]-pp[ids[0]]).cross(pp[ids[2]]-pp[ids[0]]).dot(nn[ids[0]])),"normal":nn[ids[0]],"removed":2}

static func source_uv(p:Vector3,src:Dictionary)->Vector2:
	var a:Vector2=src.x[0];var b:Vector2=src.x[1];var c:Vector2=src.x[2];var u:=Vector2(p.x,p.y)-a;var v:=b-a;var w:=c-a;var den:=v.cross(w)
	var v1:=u.cross(w)/den;var v2:=v.cross(u)/den
	return src.uv[0]+(src.uv[1]-src.uv[0])*v1+(src.uv[2]-src.uv[0])*v2

static func board_quad(st:SurfaceTool,src:Dictionary,x0:float,x1:float,y0:float,y1:float,z:float):
	var q:Array=[Vector3(x1,y1,z),Vector3(x0,y1,z),Vector3(x0,y0,z),Vector3(x1,y0,z)]
	var ids:Array=[0,1,2,0,2,3] if float(src.winding)>0. else [0,2,1,0,3,2]
	for i in ids:
		st.set_normal(src.normal);st.set_uv(source_uv(q[i],src));st.add_vertex(q[i])

static func make_boards(src:Dictionary,mat:Material)->ArrayMesh:
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Restore original source UV-affine board wall outside three genuine bays;
	# keep original timber structural frame/upper doors and iron hardware.
	for row in [[-4.4856,-3.75],[-2.25,-.75],[.75,2.25],[3.75,4.4856]]:
		board_quad(st,src,row[0],row[1],.0144,2.8856,2.25)
	for x in [-3.,0.,3.]:
		board_quad(st,src,x-.75,x+.75,2.30,2.8856,2.25)
		# Real interior weatherboard lower partitions/backs, set behind doorway
		# and separate from original upper dark windows pushed into bay.
		board_quad(st,src,x-.75,x+.75,.0144,1.42,.85)
	st.set_material(mat);st.index();st.generate_tangents()
	return st.commit()

static func make_thresholds(mat:Material)->ArrayMesh:
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Three individual working-bay straw mats, not an exterior square paved
	# foundation; all remain under/in front of original door openings.
	for x in [-3.,0.,3.]:
		var q:Array=[Vector3(x-.74,.025,.86),Vector3(x+.74,.025,.86),Vector3(x+.74,.025,2.75),Vector3(x-.74,.025,2.75)]
		for i in [0,1,2,0,2,3]:
			st.set_normal(Vector3.UP);st.set_uv(Vector2(q[i].x,q[i].z)*.55);st.add_vertex(q[i])
	st.set_material(mat);st.index();st.generate_tangents()
	return st.commit()

static func stable(source:Mesh)->ArrayMesh:
	if stable_mesh!=null:return stable_mesh
	failure="";proof={};var result:=ArrayMesh.new();var board_info:Dictionary={};var board_mat:Material;var hay_mat:Material
	if source==null or source.get_surface_count()!=8:failure="actual stable donor surface count";return null
	for slot in source.get_surface_count():
		var a:Array=source.surface_get_arrays(slot);var mat:=source.surface_get_material(slot) as StandardMaterial3D
		if mat==null:failure="actual stable donor material missing";return null
		var tag:=mat.resource_name.to_lower()
		if tag=="boards":
			board_info=front_wall(a);board_mat=mat
			if board_info.is_empty():failure="exact two original flat front wall triangles unavailable";return null
			proof.front_removed=2
		elif tag.contains("tile_red"):
			if a[Mesh.ARRAY_INDEX].size()!=62*3:failure="exact source roof changed";return null
			proof.roof_vertices=roof(a)
		elif tag=="door_wood":proof.lower_door_vertices=doors(a,false)
		elif tag=="iron":proof.lower_iron_vertices=doors(a,true)
		elif tag=="window_dark":
			var pp:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var changed:=0
			for i in pp.size():
				if pp[i].z<2.24 or pp[i].z>2.27:continue
				var p:=pp[i];p.z-=.60;pp[i]=p;changed+=1
			a[Mesh.ARRAY_VERTEX]=pp;proof.recessed_window_vertices=changed
		elif tag=="hay":hay_mat=mat
		result.add_surface_from_arrays(source.surface_get_primitive_type(slot),a)
		result.surface_set_material(slot,mat)
	if board_info.is_empty() or board_mat==null or hay_mat==null or int(proof.get("roof_vertices",0))<4 or int(proof.get("lower_door_vertices",0))<12 or int(proof.get("lower_iron_vertices",0))<12 or int(proof.get("recessed_window_vertices",0))<12:
		failure="actual stable donor role component geometry not all proven";return null
	board_panels=make_boards(board_info,board_mat);threshold_mesh=make_thresholds(hay_mat);stable_mesh=result
	return result

static func gable_sign(holder:Node3D,team:int):
	for side in [-1.,1.]:
		var wrap:=Node3D.new();wrap.name="AuthenticMilitaryGableHeraldry";wrap.scale=Vector3(.60,.64,.90)
		# Original heraldry lies on local x=2.185; fit to source barn gable
		# x=±1.31 and keep crest below floating HP marker; two sides visible.
		wrap.position=Vector3(side*.014,.065,0.);wrap.rotation.y=0. if side>0 else PI
		holder.add_child(wrap);ORIGINAL_HERALDRY.heraldry(wrap,team)
