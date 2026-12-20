extends RefCounted
## Presentation-only authored flag landmarks for the team battlefield.
## Caller owns world position, fog visibility, actual target position and flag ownership.
var stone_meshes:Dictionary={}
var banner_meshes:Dictionary={}
var stone_material:StandardMaterial3D
var banners:Dictionary={}

func create(central:bool, outward:Vector2=Vector2(0,-1))->Node3D:
	var root:=Node3D.new()
	root.name="CrownCourt" if central else "RoadsideMoot"
	if not outward.is_zero_approx():
		root.rotation.y=atan2(outward.x,outward.y)
	var stage:=MeshInstance3D.new()
	stage.name="MasonryAndTimber"
	stage.mesh=_stone(central)
	if stone_material==null:
		stone_material=StandardMaterial3D.new()
		stone_material.vertex_color_use_as_albedo=true
		stone_material.vertex_color_is_srgb=true
		stone_material.roughness=0.97
	stage.material_override=stone_material
	root.add_child(stage)
	var banner:=MeshInstance3D.new()
	banner.name="Pennant"
	banner.mesh=_banner(central)
	banner.material_override=_banner_material(Color("#b8a380"))
	banner.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(banner)
	return root

func set_color(root:Node3D,tint:Color):
	var banner:=root.get_node("Pennant") as MeshInstance3D
	banner.material_override=_banner_material(tint)

func _banner_material(tint:Color)->StandardMaterial3D:
	if not banners.has(tint):
		var mat:=StandardMaterial3D.new()
		mat.albedo_color=tint
		mat.vertex_color_use_as_albedo=true
		mat.vertex_color_is_srgb=true
		mat.cull_mode=BaseMaterial3D.CULL_DISABLED
		mat.roughness=1.0
		banners[tint]=mat
	return banners[tint]

func _surface()->SurfaceTool:
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	return st

func _tri(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,n:Vector3,col:Color):
	var points:=[a,b,c] if (c-a).cross(b-a).dot(n)>0.0 else [a,c,b]
	for p in points:
		st.set_color(col)
		st.set_normal(n)
		st.add_vertex(p)

func _quad(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,n:Vector3,col:Color):
	_tri(st,a,b,c,n,col)
	_tri(st,a,c,d,n,col)

func _masonry(st:SurfaceTool,p:Vector3,w:float,d:float,h:float,c:Color,yaw:=0.0,bevel:=0.055):
	# Chamfered corners and battered side courses read clearly with local shadows.
	var cut:=minf(bevel,minf(w,d)*0.24)
	var ring:=[Vector2(-w/2+cut,-d/2),Vector2(w/2-cut,-d/2),
		Vector2(w/2,-d/2+cut),Vector2(w/2,d/2-cut),Vector2(w/2-cut,d/2),
		Vector2(-w/2+cut,d/2),Vector2(-w/2,d/2-cut),Vector2(-w/2,-d/2+cut)]
	var lower:Array[Vector3]=[]
	var upper:Array[Vector3]=[]
	for pt in ring:
		var r:Vector2=pt.rotated(yaw)
		lower.append(p+Vector3(r.x,0,r.y))
		upper.append(p+Vector3(r.x*0.94,h,r.y*0.94))
	for i in 8:
		var j:=(i+1)%8
		var mid:=(lower[i]+lower[j])*0.5-p
		var n:=Vector3(mid.x,0,mid.z).normalized()
		_quad(st,lower[i],lower[j],upper[j],upper[i],n,c.darkened(0.06))
		_tri(st,p+Vector3.UP*h,upper[i],upper[j],Vector3.UP,c.lightened(0.09))

func _stone(central:bool)->ArrayMesh:
	if stone_meshes.has(central):return stone_meshes[central]
	var s:=_surface()
	var dark:=Color("#514d40")
	var ash:=Color("#817660")
	var pale:=Color("#988876")
	var wood:=Color("#5d4930")
	if central:
		# Low paved court with broken knee walls and gate openings, plus twin
		# surviving piers. No large building or new collision at the capture site.
		for z in range(-2,3):
			for x in range(-2,3):
				if x*x+z*z>8:continue
				var ripple:=sin(float(x*17+z*13))*0.04
				_masonry(s,Vector3(x*0.49,0.02,z*0.46),0.47,0.44,0.12+ripple,ash.lightened(ripple))
		for i in 12:
			if i in [0,1,5,6,7,11]:continue
			var a:=i*TAU/12.0
			var v:=Vector3(cos(a),0,sin(a))*1.65
			_masonry(s,v,0.55,0.34,0.55 if i in [3,9] else 0.32,dark,a)
			if i in [3,9]:_masonry(s,v+Vector3.UP*0.55,0.46,0.28,0.14,pale,a)
		for side:float in [-1.0,1.0]:
			var v:=Vector3(side*0.63,0.15,-0.57)
			_masonry(s,v,0.48,0.45,0.16,dark)
			for course in 4:
				_masonry(s,v+Vector3.UP*(0.17+course*0.26),0.37,0.34,0.245,ash.lightened(float(course%2)*0.06),float(course%2)*0.065)
			_masonry(s,v+Vector3.UP*1.21,0.47,0.45,0.15,pale)
		_masonry(s,Vector3(0,1.5,-0.57),1.69,0.22,0.12,wood)
		_masonry(s,Vector3(0,0.13,0.04),0.42,0.42,0.24,dark)
		_masonry(s,Vector3(0,0.37,0.04),0.13,0.13,2.78,wood,0.0,0.022)
		_masonry(s,Vector3(0.39,2.97,0.04),0.91,0.075,0.08,wood,0.0,0.014)
	else:
		# Outlying sites have small standing boundary stones and a wooden
		# fingerpost; silhouette is intentionally subordinate to the court.
		_masonry(s,Vector3(0.00,0.02,0.00),0.96,0.79,0.16,dark,0.08)
		_masonry(s,Vector3(0.00,0.17,0.00),0.65,0.55,0.16,ash,0.08)
		_masonry(s,Vector3(-0.71,0.01,0.26),0.24,0.24,0.67,pale,-0.12)
		_masonry(s,Vector3(0.62,0.01,0.33),0.27,0.29,0.42,ash,0.19)
		_masonry(s,Vector3(0,0.33,0.00),0.11,0.11,2.12,wood,0.0,0.022)
		_masonry(s,Vector3(-0.22,0.93,0.07),0.68,0.13,0.18,wood,0.11,0.028)
		_masonry(s,Vector3(0.33,2.30,0.00),0.76,0.065,0.067,wood,0.0,0.012)
	s.index()
	stone_meshes[central]=s.commit()
	return stone_meshes[central]

func _banner(central:bool)->ArrayMesh:
	if banner_meshes.has(central):return banner_meshes[central]
	var s:=_surface()
	var top:=2.96 if central else 2.29
	var w:=0.77 if central else 0.60
	var h:=0.97 if central else 0.62
	var x:=0.045
	var z:=0.105
	var shadow:=Color("#a19b89")
	var light:=Color("#e6dec8")
	var border:=Color("#b8b19c")
	var tl:=Vector3(x,top,z)
	var t2:=Vector3(x+w*0.55,top,z+0.063)
	var tr:=Vector3(x+w,top,z)
	var bl:=tl-Vector3.UP*(h*0.78)
	var b2:=t2-Vector3.UP*(h*0.71)
	var br:=tr-Vector3.UP*(h*0.78)
	_quad(s,tl,t2,b2,bl,Vector3.FORWARD,light)
	_quad(s,t2,tr,br,b2,Vector3.FORWARD,shadow)
	_tri(s,bl,b2,bl+Vector3(w*0.19,-h*0.18,0.0),Vector3.FORWARD,border)
	_tri(s,b2,br,br-Vector3(w*0.19,h*0.18,0.0),Vector3.FORWARD,shadow)
	s.index()
	banner_meshes[central]=s.commit()
	return banner_meshes[central]
