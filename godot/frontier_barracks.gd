extends RefCounted
## West guard hall: solid stone hall plus a roofed, open mustering porch.
## The asset is cosmetic. Its footprint fits inside the existing barracks radius.
const Roof = preload("res://frontier_roof.gd")
const Grounding = preload("res://frontier_grounding.gd")
static var guard_mesh: ArrayMesh
static var guard_roof: ArrayMesh
static var banners: Dictionary = {}
const STONE := [Color("#827567"), Color("#958574"), Color("#a6937a"), Color("#70645a")]
const SLATE := [Color("#493e3b"), Color("#584b46"), Color("#594741"), Color("#64564d")]
const OAK := Color("#4c3728")
const BARK := Color("#67503b")
const MORTAR := Color("#514b41")
const VOID := Color("#282522")
const IRON := Color("#454845")
var st: SurfaceTool

func part(p: Vector3, size: Vector3, color: Color, tilt: float = 0.0):
	# Two static batched meshes per instance (structure and cloth). No node per stone or tile.
	var basis := Basis(Vector3.RIGHT, tilt)
	var h := size * 0.5
	for face in [[Vector3.RIGHT, Vector3.UP, Vector3.BACK], [Vector3.LEFT, Vector3.UP, Vector3.FORWARD], [Vector3.UP, Vector3.BACK, Vector3.RIGHT], [Vector3.DOWN, Vector3.FORWARD, Vector3.RIGHT], [Vector3.BACK, Vector3.RIGHT, Vector3.UP], [Vector3.FORWARD, Vector3.LEFT, Vector3.UP]]:
		var n: Vector3 = face[0]; var a: Vector3 = face[1]; var b: Vector3 = face[2]
		var off := n * h; var u := a * h; var v := b * h
		for q in [off-u-v, off-u+v, off+u+v, off-u-v, off+u+v, off+u-v]:
			st.set_normal(basis * n)
			st.set_color(color)
			st.add_vertex(p + basis * q)

func finish() -> ArrayMesh:
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.roughness = 0.95
	mat.metallic_specular = 0.08
	st.set_material(mat)
	st.index()
	return st.commit()

func wall_courses(cx: float, lo: float, hi: float, z: float, rng: RandomNumberGenerator, first_course: int = 0):
	# Running bond, with the first and last blocks trimmed to their real edges.
	for row in range(first_course, 6):
		var x := lo
		var first := true
		while x < hi - 0.001:
			var end := minf(hi, x + (0.24 if first and row % 2 == 0 else rng.randf_range(0.31, 0.46)))
			var gap := minf(0.022, (end - x) * 0.25)
			part(Vector3(cx + (end + x)*0.5,0.113+0.168*row,z+rng.randf_range(0,0.013)),Vector3(end-x-gap,rng.randf_range(0.124,0.151),0.065),STONE[rng.randi_range(0,STONE.size()-1)])
			first = false
			x = end

func build_mesh() -> ArrayMesh:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3041
	st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	part(Vector3(0,0.06,-0.10),Vector3(2.46,0.12,1.56),MORTAR)
	part(Vector3(0,0.57,-0.26),Vector3(2.31,1.06,1.08),MORTAR)
	# Split the front load-bearing wall around a 21cm-deep shadow pocket.
	part(Vector3(-0.914,0.55,0.40),Vector3(0.48,1.02,0.34),MORTAR)
	part(Vector3(0.551,0.55,0.40),Vector3(1.21,1.02,0.34),MORTAR)
	part(Vector3(-0.37,0.96,0.40),Vector3(0.73,0.22,0.34),MORTAR)
	wall_courses(0,-1.15,-0.68,0.58,rng)
	wall_courses(0,-0.045,1.15,0.58,rng)
	wall_courses(0,-0.68,-0.045,0.58,rng,5)
	for side in [-1.0,1.0]:
		for row in 5:
			var z := -0.79
			while z < 0.57 - 0.001:
				var end := minf(z + rng.randf_range(0.24,0.44),0.57)
				part(Vector3(side*1.168,0.132+row*0.185,(z+end)*0.5),Vector3(0.055,0.158,maxf(0.01,end-z-0.018)),STONE[rng.randi_range(0,3)])
				z = end
	# Door aperture is read through the shadowed inner face, recessed between oak posts.
	part(Vector3(-0.37,0.49,0.308),Vector3(0.63,0.79,0.021),VOID)
	for x in [-0.71,-0.03]:
		part(Vector3(x,0.51,0.671),Vector3(0.12,0.91,0.12),OAK)
	part(Vector3(-0.37,0.94,0.675),Vector3(0.85,0.125,0.13),OAK)
	# The near and far gables stitch directly into the slate slopes.
	for row in 8:
		var h := (row + 0.5) * 0.068
		for x in [-1.151,1.151]:
			part(Vector3(x,1.064+h,-0.12),Vector3(0.038,0.072,maxf(0.07,1.42-h*2.57)),BARK if row % 3 == 0 else OAK)
	part(Vector3(0,1.65,-0.12),Vector3(2.62,0.071,0.102),SLATE[1])
	# Distinct silhouette: lean-to entrance canopy on the left, higher roof mass on right.
	for x in [-0.99,0.18]:
		part(Vector3(x,0.55,1.03),Vector3(0.091,1.08,0.101),OAK)
		part(Vector3(x,0.12,1.03),Vector3(0.153,0.23,0.157),STONE[1])
		part(Vector3(x,0.95,0.94),Vector3(0.067,0.057,0.35),OAK,0.78)
	part(Vector3(-0.405,1.04,1.032),Vector3(1.29,0.082,0.105),OAK)
	part(Vector3(-0.39,0.048,1.00),Vector3(1.16,0.095,0.40),STONE[0])
	# Sill, narrow slit windows, and training equipment show function even at match scale.
	for x in [0.44,0.95]:
		part(Vector3(x,0.71,0.628),Vector3(0.100,0.33,0.020),VOID)
		part(Vector3(x,0.52,0.671),Vector3(0.20,0.053,0.102),STONE[1])
	part(Vector3(0.77,0.37,0.79),Vector3(0.62,0.080,0.105),OAK)
	for i in 4:
		var x := 0.54+i*0.16
		part(Vector3(x,0.43,0.83),Vector3(0.038,0.79,0.038),BARK,0.10)
		part(Vector3(x,0.83,0.87),Vector3(0.055,0.13,0.036),IRON,0.10)
	part(Vector3(-0.38,1.25,1.19),Vector3(0.41,0.053,0.037),OAK)
	return finish()

func cloth(color: Color) -> ArrayMesh:
	if banners.has(color): return banners[color]
	st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var a := Vector3(-0.56,1.248,1.19); var b := Vector3(-0.21,1.248,1.19)
	var c := Vector3(-0.20,0.916,1.204); var d := Vector3(-0.52,0.89,1.185)
	var v := Vector3(-0.35,0.82,1.202)
	for tri in [[a,b,c],[a,c,d],[c,v,d]]:
		for seq in [tri,[tri[2],tri[1],tri[0]]]:
			for q in seq:
				st.set_normal(Vector3.BACK)
				st.set_color(color.darkened(0.16))
				st.add_vertex(q)
	part(Vector3(-0.375,1.085,1.211),Vector3(0.035,0.20,0.013),Color("#e0c899"))
	part(Vector3(-0.375,1.111,1.211),Vector3(0.143,0.024,0.014),Color("#e0c899"))
	var model := finish()
	banners[color] = model
	return model

func place(parent: Node3D, at: Vector3, color: Color) -> Node3D:
	if guard_mesh == null: guard_mesh = build_mesh()
	var hall := Node3D.new()
	hall.name = "WatchGuardHall"
	hall.position = at
	parent.add_child(hall)
	var built := MeshInstance3D.new()
	built.mesh = guard_mesh
	hall.add_child(built)
	var banner := MeshInstance3D.new()
	banner.mesh = cloth(color)
	hall.add_child(banner)
	if guard_roof == null:
		var roof := Roof.new()
		roof.tile_field(-1.30,1.30,Vector3(0,1.67,-0.12),-1.0,0.85,0.66,2.5)
		roof.tile_field(-1.30,1.30,Vector3(0,1.67,-0.12),1.0,0.85,0.66,3.1)
		roof.tile_field(-1.10,0.28,Vector3(0,1.26,0.59),1.0,0.60,0.164,1.6)
		roof.attach(hall,false)
		guard_roof=(hall.get_node("WeatheredRoof") as MeshInstance3D).mesh
	else:
		var roof_node := MeshInstance3D.new()
		roof_node.name="WeatheredRoof"
		roof_node.mesh=guard_roof
		hall.add_child(roof_node)
	Grounding.pad_at(hall,Vector2(2.46,1.56),"barracks")
	return hall
