extends RefCounted
## Actual immutable blocked Highland plateau only. Never changes terrain/nav/fog.
const Pond=preload("res://frontier_recovery_pond_art.gd")
const Surface=preload("res://frontier_realm_highland_art.gdshader")
const CELL:=.85
const RIDGE_CAP:=3.65
const SAFE_CLEARANCE:=.93
const DONOR="res://art/landscape/photo-ore-cluster.glb"
const ROCK="res://art/landscape/photo-ore-cluster_boulder_01_diff_1k.jpg"
const EARTH="res://art/landscape/forest.jpg"
const ROCK_NORMAL="res://art/landscape/photo-ore-cluster_boulder_01_nor_gl_1k.jpg"
const ROCK_ARM="res://art/landscape/photo-ore-cluster_boulder_01_arm_1k.jpg"
static func edges(layout)->Dictionary:
	var out:Dictionary={}
	var corners:=Pond.corners(layout.hex)
	for c:Vector2i in layout.highland_cells:
		var center:Vector2=layout.world_position(c,CELL)
		var row:Array=[]
		for i:int in corners.size():
			var a:=center+corners[i];var b:=center+corners[(i+1)%corners.size()]
			var mid:Vector2=(a+b)*.5
			var outside:Vector2i=Pond.nearest(layout,mid+(mid-center).normalized()*.025)
			if not layout.highland_cells.has(outside):row.append([a,b])
		if not row.is_empty():out[c]=row
	return out
static func distance_to(p:Vector2,segments:Array)->float:
	var d:=4.5
	for e:Array in segments:
		var a:Vector2=e[0];var b:Vector2=e[1];var delta:=b-a
		var q:=a+delta*clampf((p-a).dot(delta)/delta.length_squared(),0.,1.)
		d=minf(d,p.distance_to(q))
	return d
# Deterministic non-periodic value noise, no simulation RNG or hidden data.
# Two independent low-frequency fields vary the rock mass and its scree toe.
static func lattice_value(c:Vector2i)->float:
	# Integer avalanche; signed products remain below int64 maximum.
	var h:=((c.x*0x9e3779b1)^(c.y*0x85ebca77))&0xffffffff
	h=((h^(h>>16))*0x7feb352d)&0xffffffff
	h=((h^(h>>15))*0x6d2b79f5)&0xffffffff
	h=(h^(h>>16))&0xffffffff
	return float(h&65535)/65535.
static func geology(p:Vector2)->float:
	var c:=Vector2i(p.floor());var f:=p-Vector2(c)
	var t:=Vector2(smoothstep(0.,1.,f.x),smoothstep(0.,1.,f.y))
	return lerpf(lerpf(lattice_value(c),lattice_value(c+Vector2i(1,0)),t.x),lerpf(lattice_value(c+Vector2i(0,1)),lattice_value(c+Vector2i.ONE),t.x),t.y)
static func height(p:Vector2,segments:Array)->float:
	var d:=distance_to(p,segments)
	# Broad bedrock mass, not a repeated rippling hill. Dominant coherent
	# raised interior interrupted by irregular, non-periodic fracture faces.
	var warp:=Vector2(geology(p*.23+Vector2(13.4,4.8)),geology(p*.25+Vector2(-8.1,18.7)))-Vector2(.5,.5)
	var mass:=geology(p*.38+warp*.83+Vector2(3.7,6.1))
	var fracture:=geology(p*.76+warp*.32+Vector2(17.8,-4.3))
	var shoulder:=smoothstep(.25,.69,mass*.73+fracture*.27)
	var relief:=.81+.18*shoulder
	# True photographed flat scree still marks every original blocked cell;
	# the larger mass only rises inside this immutable physical clearance.
	return minf(RIDGE_CAP,d*SAFE_CLEARANCE)*relief*smoothstep(.035,.48,d)
static func integrated_height(p:Vector2,segments:Array,rocks:Array)->float:
	var h:=height(p,segments)
	# Real donor toe slabs are embedded along low shoulder, not a huge
	# crater in the center of the high bedrock ridge. Local narrow seating
	# strictly depresses the primary safe clearance height.
	for r:Dictionary in rocks:
		var dist:float=p.distance_to(r.center)
		if dist>=r.radius*1.13:continue
		var seat_y:float=minf(h,r.base+r.height*.48)
		h=lerpf(seat_y,h,smoothstep(r.radius*.40,r.radius*1.13,dist))
	return h
static func point(p:Vector2,segments:Array,rocks:Array)->Array:
	var d:=distance_to(p,segments);var h:=integrated_height(p,segments,rocks)
	var dx:float=(integrated_height(p+Vector2(.035,0),segments,rocks)-integrated_height(p-Vector2(.035,0),segments,rocks))/.07
	var dz:float=(integrated_height(p+Vector2(0,.035),segments,rocks)-integrated_height(p-Vector2(0,.035),segments,rocks))/.07
	return [Vector3(p.x,h,p.y),Vector3(-dx,1.,-dz).normalized(),Color(smoothstep(.11,.42,d),smoothstep(.55,1.9,h),0.,1.),p*.80]
static func triangle(st:SurfaceTool,a:Array,b:Array,c:Array):
	for v:Array in [a,b,c]:
		st.set_normal(v[1]);st.set_color(v[2]);st.set_uv(v[3]);st.add_vertex(v[0])
static func find(parent:PackedInt32Array,i:int)->int:
	var q:=i
	while parent[q]!=q:q=parent[q]
	return q
static func donor_parts()->Array:
	var packed:=load(DONOR) as PackedScene
	if packed==null:return []
	var source:=packed.instantiate()
	var mesh:Mesh
	for n in source.find_children("*","MeshInstance3D",true,false):
		if n.mesh!=null:mesh=n.mesh;break
	source.free()
	if mesh==null or mesh.get_surface_count()!=1:return []
	var arrays:Array=mesh.surface_get_arrays(0)
	var verts:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX];var normals:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
	var uv:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	var parent:=PackedInt32Array();parent.resize(verts.size())
	var seen:Dictionary={}
	for i:int in verts.size():
		parent[i]=i
		var key:=Vector3i((verts[i]*100000.).round())
		if seen.has(key):parent[i]=find(parent,seen[key])
		else:seen[key]=i
	for j:int in range(0,ix.size(),3):
		var a:=find(parent,ix[j]);var b:=find(parent,ix[j+1]);var c:=find(parent,ix[j+2])
		if a!=b:parent[b]=a
		if a!=c:parent[c]=a
	var groups:Dictionary={}
	for j:int in range(0,ix.size(),3):
		var k:=find(parent,ix[j])
		if not groups.has(k):groups[k]=[]
		groups[k].append_array([ix[j],ix[j+1],ix[j+2]])
	var parts:Array=[]
	for ids:Array in groups.values():
		var lo:=Vector3(INF,INF,INF);var hi:=Vector3(-INF,-INF,-INF)
		for i:int in ids:lo=lo.min(verts[i]);hi=hi.max(verts[i])
		var center:=Vector3((lo.x+hi.x)*.5,lo.y,(lo.z+hi.z)*.5)
		var radius:=0.
		for i:int in ids:radius=maxf(radius,Vector2(verts[i].x-center.x,verts[i].z-center.z).length())
		parts.append({"ids":ids,"v":verts,"n":normals,"uv":uv,"center":center,"radius":radius,"height":hi.y-lo.y})
	parts.sort_custom(func(a,b):return a.radius>b.radius)
	if parts.size()!=3 or not parts.all(func(p):return p.ids.size()==2040 and p.radius>0. and p.height>0.):return []
	return parts
static func components(layout)->Array:
	var todo:Dictionary=layout.highland_cells.duplicate();var out:Array=[]
	var dirs:Array=layout.HEX_DIRS if layout.hex else layout.SQUARE_DIRS
	while not todo.is_empty():
		var first:Vector2i=todo.keys()[0];todo.erase(first)
		var q:Array[Vector2i]=[first];var i:=0
		while i<q.size():
			var at:=q[i];i+=1
			for d:Vector2i in dirs:
				if todo.has(at+d):todo.erase(at+d);q.append(at+d)
		out.append(q)
	return out
static func boulder(st:SurfaceTool,p:Dictionary,center:Vector2,d:float,segments:Array,variant:int)->Dictionary:
	var radius:=minf(.72,d*.34)
	var base_y:=height(center,segments)*.28
	var tall:=minf(radius*1.25,(d-radius-.06)*.88-base_y)
	if radius<.32 or tall<.22:return {}
	var scale:=Vector3(radius/p.radius,tall/p.height,radius/p.radius)
	var yaw:=.37+variant*1.89+center.x*.013+center.y*.027
	var basis:=Basis(Vector3.UP,yaw)*Basis.from_scale(scale)
	var normal_basis:=basis.inverse().transposed()
	var origin:=Vector3(center.x,maxf(.015,base_y-.04),center.y)
	for i:int in p.ids:
		var v:Vector3=origin+basis*(p.v[i]-p.center)
		st.set_normal((normal_basis*p.n[i]).normalized());st.set_color(Color(.8,.55,1.,1.));st.set_uv(p.uv[i]);st.add_vertex(v)
	return {"center":center,"radius":radius,"height":tall,"base":origin.y,"triangles":p.ids.size()/3}
static func place_boulders(st:SurfaceTool,layout,boundary:Dictionary,parts:Array)->Array:
	var receipts:Array=[]
	var sectors:=components(layout)
	if sectors.size()!=(6 if layout.hex else 4):return []
	# Select only eligible anchors in one canonical component, then
	# rotate exact authored placements across every rocky sector.
	var cells:Array=sectors[0];var segments:Array=[]
	for c:Vector2i in cells:
		if boundary.has(c):segments.append_array(boundary[c])
	var candidates:Array=[]
	for c:Vector2i in cells:
		var at:Vector2=layout.world_position(c,CELL);var d:=distance_to(at,segments)
		var radius:=minf(.72,d*.34)
		var tall:=minf(radius*1.25,(d-radius-.06)*.88-height(at,segments)*.28)
		# Toe shoulders only: no authentic rock crater at the ridge crest.
		if d>=.92 and d<=2.35 and radius>=.32 and tall>=.22:candidates.append({"p":at,"d":d,"cell":c})
	var anchors:Array=[]
	for i:int in 3:
		var best:=-INF;var picked:Dictionary={}
		for row:Dictionary in candidates:
			var spread:=5.
			for other:Dictionary in anchors:spread=minf(spread,row.p.distance_to(other.p))
			if spread<1.6:continue
			var shoulder:=1.-absf(float(row.d)-1.48)/1.4
			var score:float=shoulder if anchors.is_empty() else minf(spread,5.)*.72+shoulder*.45
			if score>best:best=score;picked=row
		if picked.is_empty():break
		anchors.append(picked)
	for turn:int in (6 if layout.hex else 4):
		var rotated_segments:Array=[]
		for c:Vector2i in cells:
			var q:Vector2i=layout.rotate(c,turn)
			if boundary.has(q):rotated_segments.append_array(boundary[q])
		for i:int in anchors.size():
			var c:Vector2i=layout.rotate(anchors[i].cell,turn)
			var at:Vector2=layout.world_position(c,CELL)
			var proof:=boulder(st,parts[i],at,anchors[i].d,rotated_segments,i)
			if proof.is_empty():return []
			receipts.append(proof)
	return receipts
static func ridge(st:SurfaceTool,layout,boundary:Dictionary,rocks:Array)->int:
	var count:=0
	var corners:=Pond.corners(layout.hex)
	for sector:Array in components(layout):
		var segments:Array=[]
		for c:Vector2i in sector:
			if boundary.has(c):segments.append_array(boundary[c])
		var cached:Dictionary={}
		var vertex:=func(p:Vector2)->Array:
			var key:=Vector2i((p*10000.).round())
			if not cached.has(key):cached[key]=point(Vector2(key)*.0001,segments,rocks)
			return cached[key]
		for c:Vector2i in sector:
			var center:Vector2=layout.world_position(c,CELL)
			var core:Array=vertex.call(center)
			for k:int in corners.size():
				var a:=center+corners[k]
				var b:=center+corners[(k+1)%corners.size()]
				var mid:=(a+b)*.5
				# Exact shared edge midpoint; no gaps at cell boundary.
				triangle(st,core,vertex.call(a),vertex.call(mid))
				triangle(st,core,vertex.call(mid),vertex.call(b))
				count+=2
	return count

static func build(layout,sight:Texture2D)->MeshInstance3D:
	if layout.landscape_profile!="highlands" or layout.highland_cells.is_empty() or sight==null:return null
	var rock:Texture2D=load(ROCK);var earth:Texture2D=load(EARTH)
	var normal:Texture2D=load(ROCK_NORMAL);var arm:Texture2D=load(ROCK_ARM)
	if rock==null or earth==null or normal==null or arm==null:return null
	var boundary:=edges(layout)
	var parts:=donor_parts()
	if parts.size()!=3:return null
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var receipts:=place_boulders(st,layout,boundary,parts)
	if receipts.is_empty():return null
	var ridge_triangles:=ridge(st,layout,boundary,receipts)
	st.generate_tangents();st.index();var mesh:=st.commit()
	if mesh==null:return null
	var mat:=ShaderMaterial.new();mat.shader=Surface
	mat.set_shader_parameter("hex_layout",layout.hex);mat.set_shader_parameter("cell_size",CELL);mat.set_shader_parameter("atlas_radius",float(layout.radius))
	mat.set_shader_parameter("sight_cells",sight);mat.set_shader_parameter("sight_soft",sight);mat.set_shader_parameter("rock_photo",rock);mat.set_shader_parameter("earth_photo",earth);mat.set_shader_parameter("rock_normal",normal);mat.set_shader_parameter("rock_arm",arm)
	var node:=MeshInstance3D.new();node.name="RealHighlandPlateaus";node.mesh=mesh;node.material_override=mat
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.set_meta("actual_donor_boulders",receipts);node.set_meta("ridge_triangles",ridge_triangles)
	return node
