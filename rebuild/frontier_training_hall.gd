extends RefCounted
## Original Team barracks. One surface, no colliders, no imported art.
const FINISH=preload("res://frontier_masonry_finish.gdshader")
const STONE=Color("#7e7564")
const OAK=Color("#564132")
const SLATE=Color("#485d67")
const SLOT=Color("#2e261f")
var tool:SurfaceTool

func tri(a:Vector3,b:Vector3,c:Vector3,pigment:Color,kind:float=0.0):
	var normal:Vector3=(c-a).cross(b-a).normalized()
	for v in [a,b,c]:
		tool.set_normal(normal);tool.set_color(pigment)
		tool.set_uv(Vector2(kind,0.0));tool.add_vertex(v)

func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,pigment:Color,kind:float=0.0):
	tri(a,b,c,pigment,kind);tri(a,c,d,pigment,kind)

func solid(at:Vector3,size:Vector3,paint:Color,kind:float=0.0):
	var h:=size*0.5
	for face in [[Vector3.RIGHT,Vector3.UP,Vector3.BACK],[Vector3.LEFT,Vector3.UP,Vector3.FORWARD],[Vector3.UP,Vector3.BACK,Vector3.RIGHT],[Vector3.DOWN,Vector3.FORWARD,Vector3.RIGHT],[Vector3.BACK,Vector3.RIGHT,Vector3.UP],[Vector3.FORWARD,Vector3.LEFT,Vector3.UP]]:
		var n:Vector3=face[0];var u:Vector3=face[1]*h;var v:Vector3=face[2]*h
		var p:=at+n*h
		quad(p-u-v,p-u+v,p+u+v,p+u-v,paint.darkened(0.09 if absf(n.y)<0.5 else 0.0),kind)

func brace(a:Vector3,b:Vector3,width:float):
	var side:Vector3=(b-a).normalized().cross(Vector3.BACK)*width*0.5
	var thin:=Vector3.BACK*0.036
	quad(a-side+thin,a+side+thin,b+side+thin,b-side+thin,OAK,1.0)
	quad(a+side-thin,a-side-thin,b-side-thin,b+side-thin,OAK.darkened(0.17),1.0)

func hall():
	# Low long masonry volume. The forewall has a true central void, backed
	# by a dark interior plane; it is not a painted stripe on the facade.
	solid(Vector3(0,0.068,0.01),Vector3(2.16,0.135,1.06),STONE.darkened(0.20))
	solid(Vector3(0,0.477,-0.453),Vector3(2.05,0.82,0.17),STONE.darkened(0.09))
	solid(Vector3(-0.964,0.497,0.018),Vector3(0.17,0.86,0.90),STONE)
	solid(Vector3(0.964,0.497,0.018),Vector3(0.17,0.86,0.90),STONE)
	solid(Vector3(-0.705,0.463,0.355),Vector3(0.61,0.76,0.196),STONE)
	solid(Vector3(0.705,0.463,0.355),Vector3(0.61,0.76,0.196),STONE)
	solid(Vector3(0,0.875,0.355),Vector3(2.04,0.16,0.196),OAK,1.0)
	quad(Vector3(-0.46,0.14,-0.15),Vector3(0.46,0.14,-0.15),Vector3(0.46,0.85,-0.15),Vector3(-0.46,0.85,-0.15),SLOT,1.0)
	# Subdued alternating ashlar shoulders emphasize the window jambs in
	# wide bands, rather than many independent high-contrast tiny bricks.
	for x in [-0.51,0.51]:
		solid(Vector3(x,0.22,0.458),Vector3(0.12,0.36,0.08),STONE.lightened(0.08))
	for z in [-0.512,0.479]:
		solid(Vector3(0.0,0.865,z),Vector3(2.16,0.105,0.08),OAK.darkened(0.20),1.0)
	var a:=Vector3(-1.155,0.94,-0.573);var b:=Vector3(1.155,0.94,-0.573)
	var c:=Vector3(1.155,1.443,-0.048);var d:=Vector3(-1.155,1.443,-0.048)
	var e:=Vector3(-1.155,0.94,0.487);var f:=Vector3(1.155,0.94,0.487)
	quad(b,a,d,c,SLATE.darkened(0.22),2.0)
	quad(e,f,c,d,SLATE,2.0)
	tri(a,e,d,STONE);tri(f,b,c,STONE)
	solid(Vector3(0,1.435,-0.045),Vector3(2.30,0.047,0.071),SLATE.lightened(0.13),2.0)

func porch(banner:Color):
	# Keep both oak posts independently readable at low zoom; deep cover
	# stands out against a sunlit ashlar shoulder and earth apron.
	for x in [-0.426,0.426]:
		solid(Vector3(x,0.368,0.568),Vector3(0.113,0.736,0.121),OAK,1.0)
		solid(Vector3(x,0.067,0.561),Vector3(0.17,0.133,0.153),STONE.lightened(0.018))
		brace(Vector3(x,0.49,0.584),Vector3(x-signf(x)*0.17,0.712,0.584),0.053)
	solid(Vector3(0,0.737,0.575),Vector3(1.025,0.145,0.14),OAK,1.0)
	# A broad perpendicular gable gives the training entrance a distinct
	# silhouette above the porch. The rear terminates inside the main slope.
	var left:=Vector3(-0.55,0.836,0.653)
	var right:=Vector3(0.55,0.836,0.653)
	var peak:=Vector3(0,1.236,0.653)
	var left_join:=Vector3(-0.55,0.95,0.115)
	var right_join:=Vector3(0.55,0.95,0.115)
	var peak_join:=Vector3(0,1.235,0.115)
	tri(left,right,peak,OAK.lightened(0.06),1.0)
	quad(left_join,left,peak,peak_join,SLATE.lightened(0.11),2.0)
	quad(right,right_join,peak_join,peak,SLATE.darkened(0.05),2.0)
	var eave:=Vector3.UP*0.063
	quad(left,peak,peak-eave,left-eave,OAK.darkened(0.18),1.0)
	quad(peak,right,right-eave,peak-eave,OAK.darkened(0.18),1.0)
	quad(Vector3(-0.10,0.963,0.655),Vector3(0.10,0.963,0.655),
		Vector3(0.10,1.083,0.655),Vector3(-0.10,1.083,0.655),SLOT,1.0)
	var bright:=banner.lightened(0.12)
	var p:=Vector3(-0.113,0.77,0.654);var q:=Vector3(0.115,0.77,0.654)
	var r:=Vector3(0.103,0.55,0.655);var l:=Vector3(-0.102,0.55,0.655)
	quad(p,q,r,l,bright,3.0)
	tri(l,r,Vector3(0,0.47,0.655),bright.darkened(0.12),3.0)

func mount(holder:Node3D,banner:Color):
	tool=SurfaceTool.new();tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	hall()
	porch(banner)
	var mat:=ShaderMaterial.new()
	mat.shader=FINISH
	tool.set_material(mat);tool.index()
	var model:=MeshInstance3D.new();model.name="OriginalTrainingHall";model.mesh=tool.commit()
	holder.add_child(model)
