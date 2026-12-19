extends RefCounted
## Remodel of the licensed ranger hood, plus one original back-gear surface.
## Changes only the isolated cloth shell. Skin bindings, face, arms, bow
## vertices and animation clips remain the imported ones.
static var cut_cache:Dictionary={}
static var packs:Dictionary={}
static var finish:StandardMaterial3D
const QUIVER_BASE=Vector3(-0.155,-0.291,-0.199)
const QUIVER_MOUTH=Vector3(0.222,0.321,-0.268)

static func representative(groups:PackedInt32Array,i:int)->int:
	while groups[i]!=i:i=groups[i]
	return i

static func join(groups:PackedInt32Array,a:int,b:int):
	var x=representative(groups,a);var y=representative(groups,b)
	if x!=y:groups[maxi(x,y)]=mini(x,y)

static func reshape(source:ArrayMesh)->Dictionary:
	var key=source.get_instance_id()
	if cut_cache.has(key):return cut_cache[key]
	var shell=source.surface_get_arrays(0)
	var positions:PackedVector3Array=shell[Mesh.ARRAY_VERTEX]
	var faces:PackedInt32Array=shell[Mesh.ARRAY_INDEX]
	if positions.is_empty() or faces.is_empty():return {}
	var groups=PackedInt32Array()
	groups.resize(positions.size())
	for i in groups.size():groups[i]=i
	var seam:Dictionary={}
	for i in positions.size():
		var p=positions[i]
		var v=Vector3i(roundi(p.x*10000.0),roundi(p.y*10000.0),roundi(p.z*10000.0))
		if seam.has(v):join(groups,i,seam[v])
		else:seam[v]=i
	for i in range(0,faces.size(),3):
		join(groups,faces[i],faces[i+1]);join(groups,faces[i],faces[i+2])
	var bounds:Dictionary={}
	var counts:Dictionary={}
	for i in positions.size():
		var group=representative(groups,i)
		if bounds.has(group):bounds[group]=bounds[group].expand(positions[i])
		else:bounds[group]=AABB(positions[i],Vector3.ZERO)
		counts[group]=int(counts.get(group,0))+1
	var hood=-1
	for group in bounds:
		var box:AABB=bounds[group]
		if counts[group]>300 and box.position.y>1.50 and box.position.y<1.56 and box.end.y>1.84 and box.end.y<1.91 and box.position.z< -0.175 and box.size.x>0.26 and box.size.x<0.35:
			if hood>=0:return {}
			hood=group
	if hood<0:return {}
	var changed=0
	for i in positions.size():
		if representative(groups,i)!=hood:continue
		var p=positions[i]
		# Keep the front face aperture and neck seams. Pull the broad, soft
		# hood back at the crown into an angular, weather-cloth fall.
		var rear=smoothstep(0.005,0.17,-p.z)
		var crown=smoothstep(1.59,1.81,p.y)
		var crest=(1.0-smoothstep(0.017,0.153,absf(p.x)))
		p.z-=rear*(0.054+crest*0.092)*(0.34+crown*0.66)
		p.y-=rear*crown*(0.017+crest*0.021)
		p.x*=1.0-0.20*rear*crown
		if p.distance_squared_to(positions[i])>0.0000001:changed+=1
		positions[i]=p
	if changed<100:return {}
	shell[Mesh.ARRAY_VERTEX]=positions
	var output=ArrayMesh.new()
	for i in source.get_surface_count():
		output.add_surface_from_arrays(source.surface_get_primitive_type(i),shell if i==0 else source.surface_get_arrays(i))
		output.surface_set_material(i,source.surface_get_material(i))
	var result={"mesh":output,"changed":changed,"hood_vertices":counts[hood]}
	cut_cache[key]=result
	return result

static func tailor(rig:Node3D)->int:
	for instance in rig.find_children("*","MeshInstance3D",true,false):
		var body=instance as MeshInstance3D
		if body.skin==null or not body.mesh is ArrayMesh:continue
		var result=reshape(body.mesh)
		if result.is_empty():continue
		body.mesh=result.mesh
		return result.changed
	return 0

static func triangle(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,color:Color):
	for p in [a,b,c]:
		st.set_color(color);st.add_vertex(p)

static func quad(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,color:Color):
	triangle(st,a,b,c,color);triangle(st,a,c,d,color)

static func ring(at:Vector3,w:Vector3,t:Vector3,a:float,rx:float,ry:float)->Vector3:
	return at+w*cos(a)*rx+t*sin(a)*ry

static func tube(st:SurfaceTool,a:Vector3,b:Vector3,rx:float,ry:float,open_rim:float,color:Color,inside:Color,steps:int):
	var axis=(b-a).normalized()
	var across=axis.cross(Vector3.BACK).normalized()
	if across.length_squared()<0.5:across=axis.cross(Vector3.UP).normalized()
	var back=axis.cross(across).normalized()
	var bottom=a-axis*0.010
	for i in steps:
		var p=TAU*float(i)/steps;var q=TAU*float(i+1)/steps
		var r=ring(a,across,back,p,rx*0.78,ry*0.71);var s=ring(a,across,back,q,rx*0.78,ry*0.71)
		var t=ring(b,across,back,q,rx,ry);var u=ring(b,across,back,p,rx,ry)
		quad(st,r,s,t,u,color.lightened(0.035*(i%4)))
		triangle(st,bottom,s,r,inside)
		if open_rim>0.0:
			var inner_u=ring(b,across,back,p,rx-open_rim,ry-open_rim)
			var inner_t=ring(b,across,back,q,rx-open_rim,ry-open_rim)
			quad(st,u,t,inner_t,inner_u,color.lightened(0.30))
			quad(st,inner_u,inner_t,inner_t-axis*0.19,inner_u-axis*0.19,inside)
		else:triangle(st,b,u,t,color)

static func gear(tint:Color)->Mesh:
	if packs.has(tint):return packs[tint]
	var s=SurfaceTool.new();s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ink=Color("#584239")
	var leather=Color("#99714c")
	var cloth=Color("#7e6650").lerp(tint,0.31)
	var dark=Color("#392e29")
	var feather=Color("#d0bb91")
	# Narrow asymmetrical weather fall: two tapered, pleated cloth panels rather than bars.
	var hem=[Vector3(-0.227,-0.247,-0.129),Vector3(-0.13,-0.315,-0.188),Vector3(-0.066,-0.26,-0.171),Vector3(0.03,-0.219,-0.156)]
	var mid=[Vector3(-0.235,-0.015,-0.093),Vector3(-0.170,0.022,-0.174),Vector3(-0.084,0.026,-0.204),Vector3(0.055,0.045,-0.179)]
	var upper=[Vector3(-0.211,0.105,-0.042),Vector3(-0.138,0.145,-0.108),Vector3(-0.091,0.172,-0.137),Vector3(0.016,0.173,-0.129)]
	for i in 3:
		quad(s,hem[i],hem[i+1],mid[i+1],mid[i],cloth.darkened(0.08+0.05*(i%2)))
		quad(s,mid[i],mid[i+1],upper[i+1],upper[i],cloth.lightened(0.04*(i%2)))
	quad(s,upper[0],upper[1],Vector3(-0.148,0.103,0.068),Vector3(-0.211,0.053,0.044),cloth)
	# The quiver is actually hollow at the lip with a tapered oval leather shell.
	# Negative Z keeps it behind both hands, away from the bow draw plane.
	var base=QUIVER_BASE
	var mouth=QUIVER_MOUTH
	var axis=(mouth-base).normalized()
	tube(s,base,mouth,0.070,0.045,0.012,leather,dark,10)
	var high=mouth-axis*0.08
	tube(s,high-axis*0.016,high,0.072,0.046,0.0,ink,dark,10)
	var low=base+axis*0.095
	tube(s,low-axis*0.018,low,0.061,0.035,0.0,ink,dark,10)
	# Feather ends exit above the right shoulder as real geometry, each offset and angled.
	var side=axis.cross(Vector3.BACK).normalized()
	for i in 4:
		var start=mouth-axis*0.135+side*((i-1.5)*0.023)
		var stop=mouth+axis*(0.105+float((i*3)%4)*0.032)+side*((i-1.5)*0.036)
		tube(s,start,stop,0.007,0.007,0.0,Color("#bea17a"),dark,5)
		var length=0.088+float(i%2)*0.014
		quad(s,stop-side*0.012,stop+side*0.014,stop-axis*length+side*0.03,stop-axis*length-side*0.024,feather.darkened(0.12*(i%3)))
		var edge=axis.cross(side)
		quad(s,stop-edge*0.012,stop+edge*0.014,stop-axis*length+edge*0.023,stop-axis*length-edge*0.021,feather.darkened(0.15))
	# Cross-body harness tapers over the chest volume.
	quad(s,Vector3(-0.169,-0.164,0.155),Vector3(-0.119,-0.162,0.171),Vector3(0.126,0.184,0.084),Vector3(0.090,0.186,0.088),ink)
	s.generate_normals()
	if finish==null:
		finish=StandardMaterial3D.new()
		finish.vertex_color_use_as_albedo=true
		finish.vertex_color_is_srgb=true
		finish.cull_mode=BaseMaterial3D.CULL_DISABLED
		finish.roughness=0.93
		finish.metallic_specular=0.08
	s.set_material(finish)
	s.index()
	var baked=s.commit()
	packs[tint]=baked
	return baked
