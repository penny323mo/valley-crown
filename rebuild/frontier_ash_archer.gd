extends RefCounted
## Remodel of the licensed ranger hood, plus one original back-gear surface.
## Changes only the isolated cloth shell. Skin bindings, face, arms, bow
## vertices and animation clips remain the imported ones.
const LodRestore=preload("res://frontier_archer_lod_restore.gd")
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

static func weathered_hood_position(p:Vector3)->Vector3:
	var rear:=smoothstep(.005,.17,-p.z)
	var crown:=smoothstep(1.59,1.81,p.y)
	var crest:=1.-smoothstep(.017,.153,absf(p.x))
	var fall:=1.-smoothstep(1.55,1.75,p.y)
	p.z-=rear*(.045+.082*crest*crown+.043*fall)
	p.y+=rear*(.026*crest*crown-.087*fall)
	p.x*=1.+rear*(.19*fall-.21*crown)
	return p

static func hood_jacobian(p:Vector3)->Basis:
	# Analytical local deformation approximated symmetrically; preserve
	# actual normal/normal-map tangent shading in new folds only.
	var e:=.0001
	return Basis((weathered_hood_position(p+Vector3.RIGHT*e)-weathered_hood_position(p-Vector3.RIGHT*e))/(2.*e),(weathered_hood_position(p+Vector3.UP*e)-weathered_hood_position(p-Vector3.UP*e))/(2.*e),(weathered_hood_position(p+Vector3.BACK*e)-weathered_hood_position(p-Vector3.BACK*e))/(2.*e))

static func reshape(source:ArrayMesh,weathered:bool=false,restore_lod:bool=false)->Dictionary:
	var key:Variant=[source.get_instance_id(),weathered,true] if restore_lod else ([source.get_instance_id(),true] if weathered else source.get_instance_id())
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
	var normals:=PackedVector3Array()
	var tangents:=PackedFloat32Array()
	if weathered:
		if shell[Mesh.ARRAY_NORMAL] is PackedVector3Array:normals=shell[Mesh.ARRAY_NORMAL]
		if shell[Mesh.ARRAY_TANGENT] is PackedFloat32Array:tangents=shell[Mesh.ARRAY_TANGENT]
		if normals.size()!=positions.size():return {}
	for i in positions.size():
		if representative(groups,i)!=hood:continue
		var p=positions[i]
		# Keep the front face aperture and neck seams. Pull the broad, soft
		# hood back at the crown into an angular, weather-cloth fall.
		var rear=smoothstep(0.005,0.17,-p.z)
		var crown=smoothstep(1.59,1.81,p.y)
		var crest=(1.0-smoothstep(0.017,0.153,absf(p.x)))
		if weathered:
			# Original textured/skinned hood only: pointed weather-cowl crown
			# and broader tapered rear neck fall. Face aperture, face and skin
			# remain exact. Keep overall crown within old bow/body envelope.
			p=weathered_hood_position(p)
		else:
			p.z-=rear*(0.054+crest*0.092)*(0.34+crown*0.66)
			p.y-=rear*crown*(0.017+crest*0.021)
			p.x*=1.0-0.20*rear*crown
		if p.distance_squared_to(positions[i])>0.0000001:
			changed+=1
			if weathered:
				var jac:=hood_jacobian(positions[i])
				if jac.determinant()<=.1:return {}
				if normals.size()==positions.size():normals[i]=(jac.inverse().transposed()*normals[i]).normalized()
				if tangents.size()==positions.size()*4:
					var t:=Vector3(tangents[4*i],tangents[4*i+1],tangents[4*i+2])
					t=(jac*t).normalized()
					tangents[4*i]=t.x;tangents[4*i+1]=t.y;tangents[4*i+2]=t.z
		positions[i]=p
	if changed<100:return {}
	shell[Mesh.ARRAY_VERTEX]=positions
	if weathered:
		shell[Mesh.ARRAY_NORMAL]=normals
		if not tangents.is_empty():shell[Mesh.ARRAY_TANGENT]=tangents
	var output=ArrayMesh.new()
	# Only the authored weathered derivative qualifies; unchanged source
	# topology means exact imported LOD indices remain valid on the hood.
	var lods:Array=LodRestore.exact(source) if weathered and restore_lod else []
	if weathered and restore_lod and lods.is_empty():push_warning("Archer LOD restoration kept closed: original fitted role geometry retained")
	for i in source.get_surface_count():
		if lods.is_empty():
			output.add_surface_from_arrays(source.surface_get_primitive_type(i),shell if i==0 else source.surface_get_arrays(i))
		else:
			output.add_surface_from_arrays(source.surface_get_primitive_type(i),shell if i==0 else source.surface_get_arrays(i),[],lods[i])
		output.surface_set_material(i,source.surface_get_material(i))
	# Do not attach a static position-only shadow mesh to animated skin.
	var result={"mesh":output,"changed":changed,"hood_vertices":counts[hood],"lod_restored":not lods.is_empty()}
	cut_cache[key]=result
	return result

static func tailor(rig:Node3D,weathered:bool=false,restore_lod:bool=false)->int:
	for instance in rig.find_children("*","MeshInstance3D",true,false):
		var body=instance as MeshInstance3D
		if body.skin==null or not body.mesh is ArrayMesh:continue
		var result=reshape(body.mesh,weathered,restore_lod)
		if result.is_empty():continue
		body.mesh=result.mesh
		if result.lod_restored:rig.set_meta("weathered_archer_lod_restored",true)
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

static func gear(tint:Color,tall_quiver:bool=false,weathered:bool=false)->Mesh:
	var key:Variant=[tint,true,true] if weathered else ([tint,true] if tall_quiver else tint)
	if packs.has(key):return packs[key]
	var s=SurfaceTool.new();s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ink=Color("#584239")
	var leather=Color("#99714c")
	var cloth=Color("#7e6650").lerp(tint,0.31)
	var dark=Color("#392e29")
	var feather=Color("#d0bb91")
	if weathered:
		ink=Color("#4f4439");leather=Color("#80654f");cloth=Color("#665f50").lerp(tint,.19);feather=Color("#c1bea6")
	# Narrow asymmetrical weather fall: two tapered, pleated cloth panels rather than bars.
	var hem=[Vector3(-0.227,-0.247,-0.129),Vector3(-0.13,-0.315,-0.188),Vector3(-0.066,-0.26,-0.171),Vector3(0.03,-0.219,-0.156)]
	var mid=[Vector3(-0.235,-0.015,-0.093),Vector3(-0.170,0.022,-0.174),Vector3(-0.084,0.026,-0.204),Vector3(0.055,0.045,-0.179)]
	var upper=[Vector3(-0.211,0.105,-0.042),Vector3(-0.138,0.145,-0.108),Vector3(-0.091,0.172,-0.137),Vector3(0.016,0.173,-0.129)]
	if not weathered:
		for i in 3:
			quad(s,hem[i],hem[i+1],mid[i+1],mid[i],cloth.darkened(0.08+0.05*(i%2)))
			quad(s,mid[i],mid[i+1],upper[i+1],upper[i],cloth.lightened(0.04*(i%2)))
		quad(s,upper[0],upper[1],Vector3(-0.148,0.103,0.068),Vector3(-0.211,0.053,0.044),cloth)
	else:
		quad(s,upper[0],upper[1],Vector3(-0.148,0.103,0.068),Vector3(-0.211,0.053,0.044),cloth)
	if weathered:
		# Broader articulated cloth fall from actual existing tapered panel,
		# folding over the rear shoulder (not around the mobile arm joints).
		var collar:Array=[Vector3(-.21,.13,-.04),Vector3(-.13,.19,-.11),Vector3(-.025,.19,-.145),Vector3(.10,.16,-.12),Vector3(.18,.11,-.08)]
		var fold:Array=[Vector3(-.25,-.06,-.14),Vector3(-.16,-.09,-.22),Vector3(-.04,-.07,-.23),Vector3(.10,-.03,-.21),Vector3(.20,-.015,-.13)]
		var edge:Array=[Vector3(-.23,-.235,-.19),Vector3(-.14,-.29,-.22),Vector3(-.03,-.255,-.22),Vector3(.09,-.20,-.20),Vector3(.16,-.14,-.16)]
		for i in 4:
			quad(s,collar[i],collar[i+1],fold[i+1],fold[i],cloth.lightened(.04*(i%2)))
			quad(s,fold[i],fold[i+1],edge[i+1],edge[i],cloth.darkened(.05+.05*(i%2)))
	# The quiver is actually hollow at the lip with a tapered oval leather shell.
	# Negative Z keeps it behind both hands, away from the bow draw plane.
	var base=QUIVER_BASE
	var mouth=QUIVER_MOUTH
	var axis=(mouth-base).normalized()
	# Real diagonal quiver only: lengthened .20 rest-m and widened narrow
	# case, original belt/shoulder cape/bow/skin/hand pose unchanged.
	if tall_quiver:mouth+=axis*.20
	if weathered:
		# Broader lateral diagonal case, still behind the bow draw plane, not
		# a taller body. Existing socket/bow animation remain unchanged.
		mouth+=Vector3(.095,.025,-.047)
		axis=(mouth-base).normalized()
	var wide:float=1.62 if weathered else (1.40 if tall_quiver else 1.0)
	tube(s,base,mouth,0.070*wide,0.045*wide,0.012,leather,dark,10)
	var high=mouth-axis*0.08
	tube(s,high-axis*0.016,high,0.072*wide,0.046*wide,0.0,ink,dark,10)
	var low=base+axis*0.095
	tube(s,low-axis*0.018,low,0.061*wide,0.035*wide,0.0,ink,dark,10)
	# Feather ends exit above the right shoulder as real geometry, each offset and angled.
	var side=axis.cross(Vector3.BACK).normalized()
	for i in 4:
		var start=mouth-axis*0.135+side*((i-1.5)*0.023)
		var stop=mouth+axis*(0.105+float((i*3)%4)*0.032)+side*((i-1.5)*0.036)
		tube(s,start,stop,0.007,0.007,0.0,Color("#bea17a"),dark,5)
		var length=(0.100 if weathered else 0.088)+float(i%2)*0.014
		var spread:=1.25 if weathered else 1.0
		quad(s,stop-side*0.012*spread,stop+side*0.014*spread,stop-axis*length+side*0.03*spread,stop-axis*length-side*0.024*spread,feather.darkened(0.12*(i%3)))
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
	packs[key]=baked
	return baked
