extends RefCounted
## Original terrain dressing for the known northern crossing. Geometry only:
## the existing route grid still decides traversability and wading speed.
const WET := [Color("#56554c"), Color("#676359"), Color("#6f6b5f"), Color("#534d46")]
const BANK := [Color("#656250"), Color("#7e725a"), Color("#837661")]
static var cached: ArrayMesh

func make(at: Vector3) -> MeshInstance3D:
	if cached == null:cached = make_mesh()
	var ford := MeshInstance3D.new()
	ford.name = "NorthernGravelFord"
	ford.position = at
	ford.mesh = cached
	# These low, wet rocks receive the terrain light but should not cast a
	# second highly visible silhouette onto the flowing water.
	ford.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return ford

func triangle(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, color: Color) -> void:
	var n := (c-a).cross(b-a).normalized()
	for v in [a,b,c]:
		st.set_normal(n)
		st.set_color(color)
		st.add_vertex(v)

func cobble(st: SurfaceTool, rng: RandomNumberGenerator, p: Vector3, scale_at: Vector3, color: Color) -> void:
	var base := PackedVector3Array()
	var lip := PackedVector3Array()
	var yaw := rng.randf_range(0,TAU)
	for i in 6:
		var angle := yaw + (float(i) + rng.randf_range(-0.14,0.14))*TAU/6.0
		var r := rng.randf_range(0.85,1.14)
		var q := Vector3(cos(angle)*scale_at.x*r,0,sin(angle)*scale_at.z*r)
		base.append(p+q)
		lip.append(p+q*rng.randf_range(0.65,0.79)+Vector3.UP*scale_at.y*rng.randf_range(0.82,0.98))
	for i in 6:
		var j: int = (i+1)%6
		var side: Color = color.darkened(rng.randf_range(0.05,0.23))
		triangle(st,base[i],base[j],lip[j],side)
		triangle(st,base[i],lip[j],lip[i],side)
		triangle(st,p+Vector3.UP*scale_at.y,lip[i],lip[j],color.lightened(rng.randf_range(0.01,0.07)))

func make_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rng := RandomNumberGenerator.new()
	rng.seed = 451144
	# Interlocking central stones, not evenly spaced stepping pads. Keep the
	# denser seam inside the legal channel and soften its connection to each bank.
	for i in 27:
		var x: float = -1.22+float(i%9)*0.30+rng.randf_range(-0.09,0.09)
		var z: float = (floorf(float(i)/9.0)-1.0)*0.22+x*0.06+rng.randf_range(-0.07,0.07)
		cobble(st,rng,Vector3(x,0.018,z),Vector3(rng.randf_range(0.12,0.23),rng.randf_range(0.045,0.12),rng.randf_range(0.09,0.17)),WET[rng.randi_range(0,WET.size()-1)])
	for signum in [-1.0,1.0]:
		for i in 9:
			var z: float = rng.randf_range(-0.39,0.39)
			var x: float = signum*rng.randf_range(0.95,1.64)
			var width: float = rng.randf_range(0.055,0.135)
			cobble(st,rng,Vector3(x,0.014,z),Vector3(width,rng.randf_range(0.045,0.095),width*0.80),BANK[rng.randi_range(0,BANK.size()-1)])
	var material := StandardMaterial3D.new()
	material.vertex_color_use_as_albedo = true
	material.vertex_color_is_srgb = true
	material.roughness = 0.97
	material.metallic_specular = 0.04
	st.set_material(material)
	st.index()
	return st.commit()
