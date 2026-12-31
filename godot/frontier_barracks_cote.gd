extends RefCounted
## Open timber signal cote above the grain-hall asset. No collision or gameplay.
const Finish=preload("res://frontier_masonry_finish.gdshader")
const OAK=Color("#68513a")
const SLATE=Color("#40515c")
var mesh:SurfaceTool

func tri(a:Vector3,b:Vector3,c:Vector3,color:Color,kind:float):
	var n:Vector3=(c-a).cross(b-a).normalized()
	for v in [a,b,c]:
		mesh.set_normal(n);mesh.set_color(color);mesh.set_uv(Vector2(kind,0));mesh.add_vertex(v)

func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,color:Color,kind:float):
	tri(a,b,c,color,kind);tri(a,c,d,color,kind)

func timber(a:Vector3,b:Vector3,width:float,depth:float):
	var u:Vector3=(b-a).normalized()
	var side:=u.cross(Vector3.BACK).normalized()*width*0.5
	var face:=Vector3.BACK*depth*0.5
	quad(a-side-face,a+side-face,b+side-face,b-side-face,OAK.darkened(0.20),1.0)
	quad(a+side+face,a-side+face,b-side+face,b+side+face,OAK,1.0)
	quad(a+side-face,a+side+face,b+side+face,b+side-face,OAK.darkened(0.08),1.0)
	quad(a-side+face,a-side-face,b-side-face,b-side+face,OAK.lightened(0.10),1.0)

func mount(holder:Node3D,banner:Color):
	mesh=SurfaceTool.new();mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	const MID:float=-0.66
	const TOP:float=1.67
	for z in [-0.235,0.235]:
		var left:=MID-0.258
		var right:=MID+0.258
		timber(Vector3(left,0.95,z),Vector3(left,TOP,z),0.083,0.105)
		timber(Vector3(right,0.95,z),Vector3(right,TOP,z),0.083,0.105)
		timber(Vector3(left-0.045,TOP-0.068,z),Vector3(right+0.045,TOP-0.068,z),0.096,0.120)
		timber(Vector3(left,1.275,z),Vector3(left+0.190,1.581,z),0.067,0.078)
		timber(Vector3(right,1.275,z),Vector3(right-0.190,1.581,z),0.067,0.078)
	for cheek in 2:
		var sign_x:float=-1.0 if cheek==0 else 1.0
		for i in 5:
			var t0:=float(i)/5.0
			var t1:=float(i+1)/5.0
			var y0:=lerpf(TOP,2.11,t0)
			var y1:=lerpf(TOP,2.11,t1)
			var x0:=MID+sign_x*lerpf(0.398,0.015,t0)
			var x1:=MID+sign_x*lerpf(0.398,0.015,t1)
			var depth:=lerpf(0.336,0.272,t0)
			var d1:=lerpf(0.336,0.272,t1)
			var p0:=Vector3(x0,y0,-depth);var p1:=Vector3(x0,y0,depth)
			var p2:=Vector3(x1,y1,d1);var p3:=Vector3(x1,y1,-d1)
			var tone:=SLATE.lightened(0.10+0.028*sin(float(i)*2.0)) if cheek==0 else SLATE.darkened(0.12)
			if cheek==0:
				quad(p1,p0,p3,p2,tone,2.0)
				quad(p0,p1,p1-Vector3.UP*0.031,p0-Vector3.UP*0.031,tone.darkened(.31),2.0)
			else:
				quad(p0,p1,p2,p3,tone,2.0)
				quad(p1,p0,p0-Vector3.UP*0.031,p1-Vector3.UP*0.031,tone.darkened(.31),2.0)
	var p:=Vector3(MID-0.117,1.56,0.284)
	var q:=Vector3(MID+0.121,1.56,0.284)
	var r:=Vector3(MID+0.097,1.155,0.311)
	var s:=Vector3(MID-0.095,1.155,0.310)
	quad(p,q,r,s,banner,3.0)
	quad(q,p,s,r,banner,3.0)
	var cloth_tip:=Vector3(MID,1.212,0.314)
	tri(s,r,cloth_tip,banner.darkened(0.26),3.0)
	tri(r,s,cloth_tip,banner.darkened(0.26),3.0)
	var material:=ShaderMaterial.new()
	material.shader=Finish
	mesh.set_material(material);mesh.index()
	var view:=MeshInstance3D.new()
	view.name="BarracksSignalCote";view.mesh=mesh.commit()
	holder.add_child(view)
