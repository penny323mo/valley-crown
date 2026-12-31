extends RefCounted
## Independent recovered-V9 art candidate. Only existing CC0 textures and
## actual old photo grove geometry. No external assets or gameplay changes.
const HEIGHT:=1.22
const BEND:=.13
static var variants:Dictionary={}
static func p3(p:Vector3)->Vector3:return Vector3(p.x,p.y*HEIGHT,p.z)
static func n3(n:Vector3)->Vector3:return Vector3(n.x,n.y/HEIGHT,n.z).normalized()
static func at(indices:PackedInt32Array,i:int)->int:return indices[i] if not indices.is_empty() else i
static func vertex(st:SurfaceTool,p:Vector3,n:Vector3,uv:Vector2):
	st.set_normal(n);st.set_uv(uv);st.add_vertex(p)
static func face(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,ua:Vector2,ub:Vector2,uc:Vector2,reference:Vector3):
	var n:=((b-a).cross(c-a)).normalized()
	if n.dot(reference)<0.:n=-n
	vertex(st,a,n,ua);vertex(st,b,n,ub);vertex(st,c,n,uc)
static func derive(source:ArrayMesh)->Dictionary:
	if source==null or source.get_surface_count()!=2:return {}
	var key:=source.get_instance_id()
	if variants.has(key):return variants[key]
	var mesh:=ArrayMesh.new()
	var bark:Array=source.surface_get_arrays(0)
	var bvertices:PackedVector3Array=bark[Mesh.ARRAY_VERTEX]
	var bnormals:PackedVector3Array=bark[Mesh.ARRAY_NORMAL]
	if bvertices.size()!=bnormals.size():return {}
	for i:int in bvertices.size():
		bvertices[i]=p3(bvertices[i]);bnormals[i]=n3(bnormals[i])
	bark[Mesh.ARRAY_VERTEX]=bvertices;bark[Mesh.ARRAY_NORMAL]=bnormals
	# Existing generated trunk has tangent arrays in some builds. Retain
	# UVs and update its tangent direction with the same geometric stretch.
	var tangent:Variant=bark[Mesh.ARRAY_TANGENT]
	if tangent is PackedFloat32Array and tangent.size()==bvertices.size()*4:
		var t:PackedFloat32Array=tangent
		for i:int in bvertices.size():
			var d:=p3(Vector3(t[i*4],t[i*4+1],t[i*4+2]))
			d=(d-bnormals[i]*d.dot(bnormals[i])).normalized()
			t[i*4]=d.x;t[i*4+1]=d.y;t[i*4+2]=d.z
		bark[Mesh.ARRAY_TANGENT]=t
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,bark)
	mesh.surface_set_material(0,source.surface_get_material(0))
	var arrays:Array=source.surface_get_arrays(1)
	var pos:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var norm:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
	var uv:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV]
	var ix:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	var count:int=ix.size() if not ix.is_empty() else pos.size()
	if count==0 or count%6!=0 or uv.size()!=pos.size() or norm.size()!=pos.size():return {}
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_material(source.surface_get_material(1))
	var folds:=0
	# Flora.card emits two triangles [A,B,C,A,C,D] in that order;
	# validate actual source topology, never assume a foreign mesh layout.
	for start:int in range(0,count,6):
		var ids:Array[int]=[]
		for j:int in 6:ids.append(at(ix,start+j))
		if pos[ids[0]]!=pos[ids[3]] or pos[ids[2]]!=pos[ids[4]] or uv[ids[0]]!=uv[ids[3]] or uv[ids[2]]!=uv[ids[4]]:return {}
		var a:=p3(pos[ids[0]]);var b:=p3(pos[ids[1]]);var c:=p3(pos[ids[2]]);var d:=p3(pos[ids[5]])
		var n:=n3(norm[ids[0]])
		if absf(n.y)>=.65:
			# Actual old card diagonal AC, split it at its midpoint. Old
			# perimeter/UVs and every XZ coordinate stay inside exact
			# original triangles; only ridge Y and lighting normals evolve.
			var middle:Vector3=(a+c)*.5
			var width:float=Vector2((b-d).x,(b-d).z).length()
			middle.y+=minf(BEND,width*.16)
			var mu:Vector2=(uv[ids[0]]+uv[ids[2]])*.5
			face(st,a,b,middle,uv[ids[0]],uv[ids[1]],mu,n)
			face(st,b,c,middle,uv[ids[1]],uv[ids[2]],mu,n)
			face(st,a,middle,d,uv[ids[0]],mu,uv[ids[5]],n)
			face(st,middle,c,d,mu,uv[ids[2]],uv[ids[5]],n)
			folds+=1
		else:
			for j:int in ids:vertex(st,p3(pos[j]),n3(norm[j]),uv[j])
	if folds==0:return {}
	st.index();st.commit(mesh)
	if mesh.get_surface_count()!=2:return {}
	var old_box:=source.get_aabb();var new_box:=mesh.get_aabb()
	if not is_equal_approx(old_box.position.x,new_box.position.x) or not is_equal_approx(old_box.position.z,new_box.position.z) or not is_equal_approx(old_box.size.x,new_box.size.x) or not is_equal_approx(old_box.size.z,new_box.size.z):return {}
	if not is_equal_approx(old_box.position.y,new_box.position.y) or new_box.end.y<old_box.end.y*1.20 or new_box.end.y>old_box.end.y*1.22+BEND+.001:return {}
	var record:Dictionary={"mesh":mesh,"folds":folds,"old_needle_triangles":count/3,"added_triangles":folds*2,"old_height":old_box.end.y,"new_height":new_box.end.y}
	variants[key]=record
	return record
