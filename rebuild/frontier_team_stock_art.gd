extends RefCounted
## Original clustered stock meshes; appearance only, shared one-surface assets.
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
		paint.roughness=0.93
		paint.metallic_specular=0.12
	var node:=MeshInstance3D.new()
	node.name="BerryBrake" if kind==0 else "IronOutcrop"
	node.mesh=cache[key]
	node.material_override=paint
	node.position=at
	node.scale=Vector3(1.16,1.0,1.16)
	return node

func tri(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,color:Color):
	st.set_color(color.lerp(color.srgb_to_linear(),.40))
	st.add_vertex(a);st.add_vertex(b);st.add_vertex(c)

func wedge(st:SurfaceTool,at:Vector3,r:Vector3,rotation:float,clay:Color,jitter:float,cuts:int=7,vein:=false):
	# Three irregular rings and a low crown reproduce broad faces. Clockwise
	# winding points outward even with a mirrored aspect; no alpha or textures.
	var bottom:=PackedVector3Array()
	var middle:=PackedVector3Array()
	var upper:=PackedVector3Array()
	for i in cuts:
		var a:=rotation+TAU*float(i)/cuts
		var sway:=1.0+jitter*sin(a*3.0+rotation*11.0)
		var h:=sin(a*2.0-rotation*4.5)
		bottom.append(at+Vector3(cos(a)*r.x*.73,0,sin(a)*r.z*.73))
		middle.append(at+Vector3(cos(a)*r.x*sway,r.y*(.38+.055*h),sin(a)*r.z*sway))
		upper.append(at+Vector3(cos(a)*r.x*(.55+.13*h)-.12*r.x,r.y*(.84-.11*h),sin(a)*r.z*.58))
	var cap:=at+Vector3(-r.x*.22,r.y,r.z*.16)
	for i in cuts:
		var k:=(i+1)%cuts
		var tone:=clay.lightened(.035*float(i%3)).darkened(.045*float(i%2))
		tri(st,bottom[i],bottom[k],middle[i],tone.darkened(.19))
		tri(st,bottom[k],middle[k],middle[i],tone.darkened(.19))
		if vein and i in [0,1,2]:
			# Rust seam is baked into surface subdivisions, not a floating decal.
			var v0:=middle[i].lerp(upper[i],.55)
			var v1:=middle[k].lerp(upper[k],.47)
			var w0:=middle[i].lerp(upper[i],.68)
			var w1:=middle[k].lerp(upper[k],.60)
			var oxide:=Color("#956746").lerp(tone,.25)
			for band in [[middle[i],middle[k],v1,v0,tone],[v0,v1,w1,w0,oxide],[w0,w1,upper[k],upper[i],tone.lightened(.10)]]:
				tri(st,band[0],band[1],band[3],band[4])
				tri(st,band[1],band[2],band[3],band[4])
		else:
			tri(st,middle[i],middle[k],upper[i],tone)
			tri(st,middle[k],upper[k],upper[i],tone)
		if vein and i in [1,2]:
			var f0:=upper[i].lerp(cap,.50)
			var f1:=upper[k].lerp(cap,.55)
			var e0:=upper[i].lerp(cap,.72)
			var e1:=upper[k].lerp(cap,.74)
			var rust:=Color("#8f6249")
			tri(st,upper[i],upper[k],f0,tone)
			tri(st,upper[k],f1,f0,tone)
			tri(st,f0,f1,e0,rust)
			tri(st,f1,e1,e0,rust)
			tri(st,e0,e1,cap,tone.lightened(.07))
		else:
			tri(st,upper[i],upper[k],cap,tone.lightened(.075))

func berries(st:SurfaceTool,variant:int):
	# Three touching hedge volumes interleave low leaves and a taller crown.
	# Scarlet fruit occupies small clusters, not a dotted ground marker.
	var angle:=float(variant)*.32
	for i in 4:
		var axes:Vector3=[Vector3(.35,.48,.32),Vector3(.29,.38,.29),Vector3(.32,.38,.24),Vector3(.19,.28,.22)][i]
		var p:Vector3=[Vector3(-.20,0,-.12),Vector3(.18,0,.08),Vector3(-.15,0,.27),Vector3(.23,0,-.21)][i]
		p=p.rotated(Vector3.UP,angle)
		var leaf:Color=[Color("#355a2c"),Color("#526937"),Color("#4b6338"),Color("#687344")][i]
		wedge(st,p,axes,angle+float(i)*.63,leaf,.15)
		for j in 3:
			var pitch:=angle+TAU*float(j)/3.0+float(i)*1.13
			var axis:=Vector3(cos(pitch),0,sin(pitch))
			var spine:=p+Vector3.UP*axes.y*.73+axis*axes.x*.52
			var tip:=spine+axis*.18+Vector3.UP*.06
			var cross:=Vector3(-axis.z,0,axis.x)*.072
			var crest:=spine.lerp(tip,.48)+Vector3.UP*.055
			tri(st,spine,crest,spine+cross,leaf.lightened(.15))
			tri(st,crest,tip,spine+cross,leaf.lightened(.11))
			tri(st,spine,spine-cross,crest,leaf.darkened(.07))
			tri(st,crest,spine-cross,tip,leaf.darkened(.10))
		for f in 2:
			var turn:=angle+float(i)*1.73+float(f)*.34
			var fruit:=p+Vector3(cos(turn)*axes.x*.55,axes.y*(.72+.14*f),sin(turn)*axes.z*.59)
			wedge(st,fruit,Vector3(.071,.078,.065),turn,Color("#b63a36") if f==0 else Color("#ce5240"),.05,5)

func ore(st:SurfaceTool,variant:int):
	# Low dark iron-stained slate with a tilted ridge, smaller tail, and
	# one ochre-bearing seam discernible at the field camera angle.
	var angle:=float(variant)*.36+.16
	var a:=Vector3(-.18,0,-.11).rotated(Vector3.UP,angle)
	var b:=Vector3(.30,0,.12).rotated(Vector3.UP,angle)
	var c:=Vector3(-.29,0,.25).rotated(Vector3.UP,angle)
	wedge(st,a,Vector3(.39,.53,.30),angle,Color("#665c54"),.14,7,true)
	wedge(st,b,Vector3(.29,.33,.23),angle+1.2,Color("#7c6e5e"),.13,6,true)
	wedge(st,c,Vector3(.20,.22,.16),angle+.4,Color("#73685a"),.11,5)
