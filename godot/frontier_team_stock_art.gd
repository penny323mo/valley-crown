extends RefCounted
## Original Team stocks. Opaque authored one-surface meshes; only the art changes.
var cache:Dictionary={}
var paint:StandardMaterial3D

func make(kind:int, variant:int, at:Vector3) -> MeshInstance3D:
	var key:=kind*3+variant
	if not cache.has(key):
		var st:=SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		if kind==0:berries(st,variant)
		else:ore(st,variant)
		st.generate_normals()
		st.index()
		cache[key]=st.commit()
	if paint==null:
		paint=StandardMaterial3D.new()
		paint.vertex_color_use_as_albedo=true
		paint.roughness=.94
		paint.metallic_specular=.1
	var node:=MeshInstance3D.new()
	node.name="BerryBrake" if kind==0 else "IronOutcrop"
	node.mesh=cache[key]
	node.material_override=paint
	node.position=at
	node.scale=Vector3(1.16,1.0,1.16)
	return node

func tri(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,color:Color):
	st.set_color(color.lerp(color.srgb_to_linear(),.36))
	st.add_vertex(a);st.add_vertex(b);st.add_vertex(c)

func quad(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,color:Color):
	tri(st,a,b,d,color);tri(st,b,c,d,color)

func leaf_cluster(st:SurfaceTool,p:Vector3,rx:float,rz:float,h:float,twist:float,color:Color):
	# Curled alternating terminal lobes give a broad leaf outline rather than
	# a conical 'bush rock'. The low ring passes into the woody stem/root.
	var mid:=PackedVector3Array()
	var cap:=PackedVector3Array()
	var skirt:=PackedVector3Array()
	for j in 7:
		var a:=twist+TAU*float(j)/7
		var jitter:=1+.10*sin(float(j)*3.4+twist)
		var w:=Vector3(cos(a)*rx,0,sin(a)*rz)
		skirt.append(p+w*.59)
		mid.append(p+w*jitter+Vector3.UP*h*(.36+.08*sin(j*3.8)))
		cap.append(p+w*.66+Vector3.UP*h*(.78+.10*cos(j*2.7)))
	var crown:=p+Vector3(-rx*.1,h,rz*.17)
	for j in 7:
		var k:=(j+1)%7
		var tint:=color.lightened(.038*float(j%3)).darkened(.035*float((j+1)%2))
		quad(st,skirt[j],skirt[k],mid[k],mid[j],tint.darkened(.24))
		quad(st,mid[j],mid[k],cap[k],cap[j],tint)
		tri(st,cap[j],cap[k],crown,tint.lightened(.11))

func fruit(st:SurfaceTool,p:Vector3,r:float,color:Color):
	# Low, plump four-sided skin with a light shoulder and dark lobe underneath.
	var crest:=p+Vector3.UP*r*.77
	var keel:=p-Vector3.UP*r*.83
	var ring:=[p+Vector3(r,0,0),p+Vector3(0,0,r),p+Vector3(-r,0,0),p+Vector3(0,0,-r)]
	for j in 4:
		tri(st,ring[j],ring[(j+1)%4],crest,color.lightened(.12 if j==0 else .04))
		tri(st,ring[(j+1)%4],ring[j],keel,color.darkened(.16))

func berries(st:SurfaceTool,variant:int):
	var turn:=float(variant)*.37
	# Two spreading shrubs, three subordinate lobes with visible branch gaps,
	# and red grouped fruit hanging from outward canopy shoulders.
	var specs:=[
		[Vector3(-.43,0,-.16),.285,.29,.42,Color("#3d582a")],
		[Vector3(-.11,0,-.25),.307,.285,.59,Color("#506d36")],
		[Vector3(.27,0,.12),.319,.278,.50,Color("#436436")],
		[Vector3(.49,0,-.16),.239,.252,.366,Color("#65824a")],
		[Vector3(-.24,0,.32),.264,.254,.355,Color("#566b38")],
		[Vector3(.23,0,.38),.235,.203,.318,Color("#667f47")]]
	for i in specs.size():
		var q:Array=specs[i]
		var p:Vector3=q[0].rotated(Vector3.UP,turn)
		leaf_cluster(st,p,q[1],q[2],q[3],turn+.42*i,q[4])
		if i in [0,1,2,4,5]:
			var a:float=[.94,2.37,.85,.0,1.99,1.03][i]
			var front:=Vector3(cos(a),0,sin(a)).rotated(Vector3.UP,turn)
			var along:=Vector3(-front.z,0,front.x)
			var center:=p+front*float(q[1])*.72+Vector3.UP*float(q[3])*.77
			for j in 3:
				var f:=center + along*(float(j)-1.)*.077 + front*(.035 if j==1 else 0.) - Vector3.UP*(.03 if j==1 else .0)
				fruit(st,f,.071 if j==1 else .064,Color("#b43e30") if j==1 else Color("#cc5034"))

func shelf(st:SurfaceTool,p:Vector3,span:Vector2,h:float,angle:float,stone:Color,seam:bool):
	# Faulted rhomboid stratigraphy: faceted sloped crown, a grey iron
	# face over a wide ochre bedding line and narrower dark undercut.
	var outline:=[Vector2(-.87,-.78),Vector2(.44,-.92),Vector2(1.,-.42),Vector2(.83,.52),Vector2(.19,.94),Vector2(-.86,.58)]
	var rings:Array=[]
	for lay in 4:
		var layer:=PackedVector3Array()
		var level:float=[0.,.32,.44,1.][lay]
		var swelling:float=[.82,1.0,.96,.81][lay]
		for i in outline.size():
			var o:Vector2=outline[i]*span
			var x:=o.x*swelling + (level*.13*span.x)
			var z:=o.y*swelling - (level*.08*span.y)
			var y:float=h*(level+(maxf(.0,level-.30)*(.20*outline[i].x+.11*outline[i].y)))
			layer.append(p+Vector3(x,y,z).rotated(Vector3.UP,angle))
		rings.append(layer)
	var peak:=p+Vector3(-.08*span.x,h*1.02,.04*span.y).rotated(Vector3.UP,angle)
	for i in outline.size():
		var j:=(i+1)%outline.size()
		var hue:=stone.lightened(.04*float(i%3)).darkened(.07*float(i%2))
		for layer in 3:
			var tint:=hue.darkened(.17 if layer==0 else .045)
			if layer==1 and seam and i in [1,2,3,4]:
				tint=Color("#a87550").lerp(hue,.23)
			quad(st,rings[layer][i],rings[layer][j],rings[layer+1][j],rings[layer+1][i],tint)
		tri(st,rings[3][i],rings[3][j],peak,hue.lightened(.14))

func ore(st:SurfaceTool,variant:int):
	var angle:=.15+float(variant)*.36
	var low:=Vector3(-.08,0,-.10).rotated(Vector3.UP,angle)
	var ridge:=Vector3(-.21,.115,-.20).rotated(Vector3.UP,angle)
	var split:=Vector3(.40,0,.26).rotated(Vector3.UP,angle)
	shelf(st,low,Vector2(.648,.52),.345,angle,Color("#666866"),true)
	shelf(st,ridge,Vector2(.464,.355),.61,angle-.29,Color("#75817c"),true)
	shelf(st,split,Vector2(.325,.258),.294,angle+.54,Color("#888276"),true)
