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


func _arc_point(theta:float,r:float,z:float)->Vector3:
	return Vector3(cos(theta)*r,0.83+sin(theta)*r,z)

func _arch(s:SurfaceTool,stone:Color):
	# Real open relief, nine individually bevel-spaced voussoirs and a
	# light keystone. The slot underneath is not a painted doorway.
	var z_front:=-0.57
	var z_back:=-0.84
	for i in 9:
		var a:=PI*float(i)/9.0+0.013
		var b:=PI*float(i+1)/9.0-0.013
		var top:=0.796 if i==4 else 0.774
		var shade:=stone.lightened(0.21 if i==4 else 0.035*float((i*7)%3))
		var f0:=_arc_point(a,0.551,z_front)
		var f1:=_arc_point(b,0.551,z_front)
		var f2:=_arc_point(b,top,z_front)
		var f3:=_arc_point(a,top,z_front)
		var drop:=Vector3(0,0,z_back-z_front)
		_quad(s,f0,f1,f2,f3,Vector3.BACK,shade)
		_quad(s,f0+drop,f3+drop,f2+drop,f1+drop,Vector3.FORWARD,shade.darkened(0.16))
		var mid:=(a+b)*0.5
		var nave:=Vector3(cos(mid),sin(mid),0)
		_quad(s,f2,f2+drop,f3+drop,f3,nave,shade.lightened(0.09))
		_quad(s,f0,f0+drop,f1+drop,f1,-nave,shade.darkened(0.24))
		_quad(s,f1,f1+drop,f2+drop,f2,Vector3(-sin(b),cos(b),0),shade.darkened(0.20))
		_quad(s,f0,f3,f3+drop,f0+drop,Vector3(sin(a),-cos(a),0),shade.darkened(0.14))

func _ellipse(theta:float,rx:float,rz:float,y:float)->Vector3:
	return Vector3(cos(theta)*rx,y,sin(theta)*rz)

func _crown_court(s:SurfaceTool,dark:Color,ash:Color,pale:Color,wood:Color):
	var slate:=Color("#625c4d")
	var trim:=Color("#9b8868")
	# Broad, dark paved oval reads as a plaza distinct from the light dirt
	# roads. Radial slab seams are kept a few wide vanes, not tiny bricks.
	for i in 12:
		var t0:=TAU*float(i)/12.0
		var t1:=TAU*float(i+1)/12.0
		var a:=t0+0.019
		var b:=t1-0.019
		var p:=_ellipse(t0,1.21,1.46,0.025)
		var q:=_ellipse(t1,1.21,1.46,0.025)
		var r:=_ellipse(t1,1.19,1.42,0.115)
		var u:=_ellipse(t0,1.19,1.42,0.115)
		var angle:=(t0+t1)*0.5
		_quad(s,p,q,r,u,Vector3(cos(angle),0,sin(angle)),dark)
		_tri(s,Vector3(0,0.113,0),u,r,Vector3.UP,dark.lightened(0.08))
		var f0:=_ellipse(a,1.15,1.38,0.13)
		var f1:=_ellipse(b,1.15,1.38,0.13)
		var f2:=_ellipse(b,1.02,1.23,0.13)
		var f3:=_ellipse(a,1.02,1.23,0.13)
		_quad(s,f0,f1,f2,f3,Vector3.UP,trim.darkened(0.047*float(i%3)))
		_quad(s,f3,f2,_ellipse(b,0.44,0.56,0.135),_ellipse(a,0.44,0.56,0.135),Vector3.UP,slate.lightened(0.05*float(i%3)))
		_tri(s,Vector3(0,0.136,0),_ellipse(a,0.44,0.56,0.135),_ellipse(b,0.44,0.56,0.135),Vector3.UP,
			ash.darkened(0.12 if i%2==0 else 0.19))
	# Broken shoulders retain the two wide ground-level approach gaps.
	for v in [Vector3(-0.49,0,1.45),Vector3(0.48,0,1.49),Vector3(-0.51,0,-1.42),Vector3(0.49,0,-1.48)]:
		_masonry(s,v,0.63,0.37,0.17,ash,0.21*v.x)
		_masonry(s,v+Vector3(0,0.171,-0.013),0.47,0.28,0.18,ash.darkened(0.08),0.43*v.x)
	# Paired battered piers set behind the neutral stage; hold no new collision.
	for side:float in [-1.0,1.0]:
		var plinth:=Vector3(side*0.635,0.12,-0.705)
		_masonry(s,plinth,0.43,0.41,0.17,dark)
		for row in 3:
			var shift:=0.027*float(row%2)*side
			_masonry(s,plinth+Vector3(shift,0.172+float(row)*0.179,0),0.345,0.34,0.171,ash.darkened(0.075*float(row%2)),0.025*side)
		_masonry(s,plinth+Vector3(0,0.699,0),0.45,0.40,0.082,pale)
	_arch(s,ash)
	_masonry(s,Vector3(0,0.13,0.035),0.32,0.28,0.23,dark)
	_masonry(s,Vector3(0,0.36,0.035),0.098,0.11,2.79,wood,0.0,0.017)
	_masonry(s,Vector3(0,2.97,0.035),1.40,0.076,0.081,wood,0.0,0.012)

func _stone(central:bool)->ArrayMesh:
	if stone_meshes.has(central):return stone_meshes[central]
	var s:=_surface()
	var dark:=Color("#514d40")
	var ash:=Color("#817660")
	var pale:=Color("#988876")
	var wood:=Color("#5d4930")
	if central:
		_crown_court(s,dark,ash,pale,wood)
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


func _cloth_point(t:float,y:float)->Vector3:
	var fold:=cos(t*TAU*2.0)*0.070
	var width:=lerpf(1.28,1.15,y)
	return Vector3((t-0.5)*width,2.964-y*0.942,0.105+y*0.345+fold)

func _crown_banner(s:SurfaceTool):
	var heavy:=Color("#988370")
	var seam:=Color("#d9cdb3")
	var high:=Color("#eadfc7")
	# Broad raised four-panel canvas, angled to remain legible in a view
	# from overhead and carrying a true split tail rather than a square.
	for i in 6:
		var a:=float(i)/6.0
		var b:=float(i+1)/6.0
		var color:=heavy.lightened(0.12*float((i+2)%3))
		if i in [2,3]:color=high
		for row in 3:
			var t0:=float(row)/3.0
			var t1:=float(row+1)/3.0
			var face:=color.lightened(0.066*float((row+i)%2))
			_quad(s,_cloth_point(a,t0),_cloth_point(b,t0),_cloth_point(b,t1),_cloth_point(a,t1),Vector3.BACK,face)
		if i in [0,1,4,5]:
			var tip:=_cloth_point((a+b)*0.5,1.0)+Vector3(-0.071 if i<2 else 0.071,-0.189,0.042)
			_tri(s,_cloth_point(a,1.0),_cloth_point(b,1.0),tip,Vector3.BACK,seam.darkened(0.09*float(i%2)))

func _banner(central:bool)->ArrayMesh:
	if banner_meshes.has(central):return banner_meshes[central]
	var s:=_surface()
	if central:
		_crown_banner(s)
		s.index()
		banner_meshes[true]=s.commit()
		return banner_meshes[true]
	var top:=2.29
	var w:=0.60
	var h:=0.62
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
