extends RefCounted
## Silhouette-first stock grove: blended broad leaf masses and narrow firs.
## Original geometry; one material/surface/mesh. Team map only.
const BARK_SHADE=Color("#3c3228")
const BARK_LIGHT=Color("#68523a")
const OLIVE_DARK=Color("#284438")
const OLIVE_LIGHT=Color("#6c8256")
const PINE_DARK=Color("#244839")
const PINE_LIGHT=Color("#5c795e")
var models:Array[ArrayMesh]=[]
var mesh_tool:SurfaceTool

func mount(parent:Node3D,p:Vector3,mat:ShaderMaterial,variant:int)->MeshInstance3D:
	if models.is_empty():
		for i in 4:models.append(build(i))
	var node:=MeshInstance3D.new()
	node.name="GatherableWoodGrove"
	node.mesh=models[posmod(variant,models.size())]
	node.material_override=mat
	# No shadows may spill onto unseen cells. Keep ground texture intact.
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.position=p
	node.scale=Vector3(1.23,1.12,1.23)
	parent.add_child(node)
	return node

func face(a:Vector3,b:Vector3,c:Vector3,colors:Array[Color],normals:Array[Vector3]):
	for k in 3:
		mesh_tool.set_color(colors[k])
		mesh_tool.set_normal(normals[k])
		mesh_tool.add_vertex([a,b,c][k])

func patch(a:Vector3,b:Vector3,c:Vector3,tint:Color):
	var normal:Vector3=(c-a).cross(b-a).normalized()
	face(a,b,c,[tint,tint,tint],[normal,normal,normal])

func shape(origin:Vector3,radii:Vector3,heights:Array[float],widths:Array[float],angle:float,low:Color,high:Color,seed:int,sides:int):
	var points:Array[PackedVector3Array]=[]
	var normals:Array[PackedVector3Array]=[]
	var pigments:Array[PackedColorArray]=[]
	var wave:Array[float]=[]
	for i in sides:wave.append(0.96+0.087*sin(float(seed)*1.11+float(i)*1.92))
	for j in heights.size():
		var ring:=PackedVector3Array()
		var ring_n:=PackedVector3Array()
		var ring_col:=PackedColorArray()
		for i in sides:
			var a:=angle+TAU*float(i)/sides
			var rad:=widths[j]*wave[i]*(1.0+.055*sin(float(i)*2.31+float(j)*1.47+float(seed)))
			var x:=cos(a)*rad
			var z:=sin(a)*rad
			var growth:=sin(a*2.0+seed+j*.92)*.094
			var y:=heights[j]+growth*minf(rad,.82)
			ring.append(origin+Vector3(x,y,z)*radii)
			ring_n.append(Vector3(cos(a)*rad,maxf(-.5,heights[j])*.95,sin(a)*rad).normalized())
			var m:=clampf(.34+.38*heights[j]+.18*sin(a+seed*.37)+.11*sin(a*3.0+j),.06,.96)
			ring_col.append(low.lerp(high,m))
		points.append(ring)
		normals.append(ring_n)
		pigments.append(ring_col)
	for j in heights.size()-1:
		for i in sides:
			var k:=(i+1)%sides
			var a:=points[j][i]
			var b:=points[j][k]
			var c:=points[j+1][k]
			var d:=points[j+1][i]
			face(a,b,c,[pigments[j][i],pigments[j][k],pigments[j+1][k]],[normals[j][i],normals[j][k],normals[j+1][k]])
			face(a,c,d,[pigments[j][i],pigments[j+1][k],pigments[j+1][i]],[normals[j][i],normals[j+1][k],normals[j+1][i]])

func trunk(p:Vector3,height:float,radius:float):
	for i in 6:
		var a:=Vector3(cos(i*TAU/6),0,sin(i*TAU/6))
		var b:=Vector3(cos((i+1)*TAU/6),0,sin((i+1)*TAU/6))
		var c:=p+b*radius*.35+Vector3.UP*height
		var d:=p+a*radius*.35+Vector3.UP*height
		var tint:=BARK_SHADE.lerp(BARK_LIGHT,0.32+0.35*maxf(0,a.z))
		patch(p+a*radius,p+b*radius,c,tint)
		patch(p+a*radius,c,d,tint)

func oak(p:Vector3,scale_:float,seed:int):
	trunk(p,1.05*scale_,.092)
	# Lobe positions and sizes overlap their center, creating a continuous,
	# irregular broadleaf crown without billboard-card outlines.
	var stages:=[Vector3(-.18,.91,.07),Vector3(.17,1.19,-.08),Vector3(-.045,1.43,-.025),Vector3(.035,1.04,.185)]
	for i in stages.size():
		var q:Vector3=stages[i]
		var scale_v:=Vector3(0.31+(i%2)*.03,.46,.302)
		shape(p+q*scale_,scale_v*scale_,[-.86,-.53,.0,.52,.87],[.04,.78,1.,.78,.03],.32*i,
			OLIVE_DARK,OLIVE_LIGHT.lightened(.018*float(seed%4)),seed*19+i,8)

func fir(p:Vector3,scale_:float,seed:int):
	trunk(p,1.40*scale_,.062)
	# Fir has irregular lifted branch whorls and an open lower trunk.
	for level in 4:
		var level_d:=float(level)
		var anchor:=p+Vector3(.033*level_d,.73+level_d*.29,-.019*level_d)*scale_
		var width:=.337-level_d*.054
		shape(anchor,Vector3(width,.41-level_d*.012,width*.89)*scale_,
			[-.43,-.18,.13,.55,1.0],[.21,1.0,.83,.52,.015],.53*level_d,
			PINE_DARK,PINE_LIGHT,seed+level*59,8)

func build(variant:int)->ArrayMesh:
	mesh_tool=SurfaceTool.new()
	mesh_tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var a:=float(variant)*.524
	var positions:=[Vector3(-.53,0,-.24),Vector3(-.04,0,-.56),Vector3(.52,0,-.08),Vector3(.35,0,.48),Vector3(-.29,0,.57)]
	var sizes:=[1.28,1.45,1.07,.88,.95]
	for i in positions.size():
		var p:Vector3=positions[i].rotated(Vector3.UP,a)
		if i in [1,3]:
			fir(p,sizes[i],variant*51+i)
		else:
			oak(p,sizes[i],variant*47+i)
	mesh_tool.index()
	return mesh_tool.commit()
