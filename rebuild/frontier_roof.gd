extends RefCounted
const Finish = preload("res://frontier_roof.gdshader")
static var materials: Dictionary = {}

# Single roof surface per building; a shallow ripple gives imperfect eaves without rows of boxes.
var st := SurfaceTool.new()
func _init():
	st.begin(Mesh.PRIMITIVE_TRIANGLES)

func tile_field(x_lo: float, x_hi: float, ridge: Vector3, direction: float, depth: float, drop: float, phase: float = 0.0):
	var segments := maxi(6, int((x_hi-x_lo)/0.14))
	for i in segments:
		var a := float(i)/segments; var b := float(i+1)/segments
		var xa := lerpf(x_lo,x_hi,a); var xb := lerpf(x_lo,x_hi,b)
		var jitter_a := sin(a*17.7+phase)*0.012 + sin(a*71.3+phase)*0.006
		var jitter_b := sin(b*17.7+phase)*0.012 + sin(b*71.3+phase)*0.006
		var pa := ridge+Vector3(xa,0,0); var pb := ridge+Vector3(xb,0,0)
		var ea := pa+Vector3(0,-drop+jitter_a,direction*(depth+jitter_a))
		var eb := pb+Vector3(0,-drop+jitter_b,direction*(depth+jitter_b))
		var va := Vector2(xa+0.7,0); var vb := Vector2(xb+0.7,0)
		var wa := va+Vector2(0,pa.distance_to(ea)); var wb := vb+Vector2(0,pb.distance_to(eb))
		sheet(pa,pb,ea,eb,va,vb,wa,wb,direction)
		# Thin timber underside at the eave; same batch so no second render state.
		sheet(ea,eb,ea-Vector3(0,0.036,0),eb-Vector3(0,0.036,0),wa,wb,wa+Vector2(0,0.036),wb+Vector2(0,0.036),direction)

func sheet(a: Vector3, b: Vector3, c: Vector3, d: Vector3, ua: Vector2, ub: Vector2, uc: Vector2, ud: Vector2, direction: float):
	var n: Vector3 = (b-a).cross(c-a).normalized() * -direction
	for j in ([0,1,2,1,3,2] if direction > 0 else [0,2,1,1,2,3]):
		st.set_uv([ua,ub,uc,ud][j])
		st.set_normal(n)
		st.add_vertex([a,b,c,d][j])

func attach(holder: Node3D, clay: bool):
	if not materials.has(clay):
		var m := ShaderMaterial.new()
		m.shader=Finish
		m.set_shader_parameter("base_color", Color("#6d5d50") if clay else Color("#514b49"))
		m.set_shader_parameter("timber",1.0 if clay else 0.0)
		materials[clay] = m
	st.set_material(materials[clay])
	st.index()
	var model := MeshInstance3D.new()
	model.name="WeatheredRoof"
	model.mesh=st.commit()
	holder.add_child(model)
