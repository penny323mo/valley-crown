extends RefCounted
const Finish = preload("res://frontier_roof.gdshader")
static var materials: Dictionary = {}
const FASCIA_DEPTH := 0.065

# One opaque surface: broad slate/clay planes and solid, capped verge boards.
# Keep the roof footprint; use a shared linear eave instead of tiny jittered cuts.
var st := SurfaceTool.new()
func _init():
	st.begin(Mesh.PRIMITIVE_TRIANGLES)

func tile_field(x_lo: float, x_hi: float, ridge: Vector3, direction: float, depth: float, drop: float, phase: float = 0.0):
	var a := ridge + Vector3(x_lo,0,0)
	var b := ridge + Vector3(x_hi,0,0)
	var c := a + Vector3(0,-drop,direction * depth)
	var d := b + Vector3(0,-drop,direction * depth)
	var down := Vector3.DOWN * FASCIA_DEPTH
	var run := a.distance_to(c)
	var ua := Vector2(x_lo + 0.7,0)
	var ub := Vector2(x_hi + 0.7,0)
	var uc := ua + Vector2(0,run)
	var ud := ub + Vector2(0,run)
	# Keep variation between buildings in shade rather than silhouette geometry.
	var phase_tint := 0.50 + sin(phase) * 0.34
	face(a,b,c,d,ua,ub,uc,ud,Vector3.UP,0.0,phase_tint)
	face(c,d,c+down,d+down,ua,ub,ua+Vector2(0,FASCIA_DEPTH),ub+Vector2(0,FASCIA_DEPTH),Vector3(0,0,direction),1.0,phase_tint)
	var end_a := Vector2(0.70 + run,0)
	var end_b := Vector2(0.70,0)
	face(a,c,a+down,c+down,end_b,end_a,end_b+Vector2(0,FASCIA_DEPTH),end_a+Vector2(0,FASCIA_DEPTH),Vector3.LEFT,1.0,phase_tint)
	face(b,d,b+down,d+down,end_b,end_a,end_b+Vector2(0,FASCIA_DEPTH),end_a+Vector2(0,FASCIA_DEPTH),Vector3.RIGHT,1.0,phase_tint)

func face(a: Vector3, b: Vector3, c: Vector3, d: Vector3, ua: Vector2, ub: Vector2, uc: Vector2, ud: Vector2, outside: Vector3, fascia: float, phase_tint: float):
	var n := (c-a).cross(b-a).normalized()
	var clockwise := n.dot(outside) > 0.0
	for j in ([0,1,2,1,3,2] if clockwise else [0,2,1,1,2,3]):
		st.set_uv([ua,ub,uc,ud][j])
		st.set_normal(n if clockwise else -n)
		st.set_color(Color(fascia,phase_tint,0.0))
		st.add_vertex([a,b,c,d][j])

func attach(holder: Node3D, clay: bool):
	if not materials.has(clay):
		var m := ShaderMaterial.new()
		m.shader=Finish
		m.set_shader_parameter("base_color", Color("#6d5d50") if clay else Color("#514b49"))
		m.set_shader_parameter("clay",1.0 if clay else 0.0)
		materials[clay] = m
	st.set_material(materials[clay])
	st.index()
	var model := MeshInstance3D.new()
	model.name="WeatheredRoof"
	model.mesh=st.commit()
	holder.add_child(model)
