extends RefCounted
## Optional exact native-only authenticated original Tevy LOD0 central
## trunk. No new leaf art, bark texture, synthetic geometry, query or shadow.
const SOURCE="res://art/native-r96-forest/r349-authored-beech-lod0-trunk.glb"
const SOURCE_SHA="9f886b4ebfdf459dee511a7dedd1955f9500782aa60b2f066202a258364c1e15"
const ORIGINAL_SHA="f0dc876f2eaebc9ee71777e3f459f9e0d4e5b70996e402db4b435d99d09fc526"
const SOURCE_BYTES:=80744
const FLAG="--r349-original-beech-trunk-private"
const TRIANGLES:=1996
const VERTICES:=1288
const SOURCE_COLORS_SHA="1abcb1e6fded8a15bfc52b201c25722adfe2af51050d8abf0a5d177d2473a385"
const SOURCE_BOUNDS=AABB(Vector3(-.093752861,-1.,-.119510487),Vector3(.187505722,2.,.239020974))
var attempted:bool=false
var ready:bool=false
var reason:=""
var mesh:Mesh
var source_transform:Transform3D
var source_hull:=PackedVector2Array()

func requested()->bool:
	return FLAG in OS.get_cmdline_user_args()

func reset()->void:
	attempted=false;ready=false;reason="";mesh=null;source_transform=Transform3D.IDENTITY;source_hull.clear()

func prepare(owner)->bool:
	if attempted:return ready
	attempted=true
	# Web requires actual new import/packed scene pins and qualifying
	# export first. Do not skip this gate, guess a remap or read a fake
	# original raw GLB on the private browser.
	if OS.has_feature("web"):
		reason="new exact imported LOD0 trunk Web packed pins not qualified";return false
	if not requested() or not owner.r338_beech.ready or not owner._r299_source_authenticated():
		reason="exact authenticated existing beech source not available";return false
	if not FileAccess.file_exists(SOURCE) or FileAccess.get_sha256(SOURCE)!=SOURCE_SHA:
		reason="exact native authored trunk derivative unavailable";return false
	var pack:=load(SOURCE) as PackedScene
	if pack==null:
		reason="actual native imported trunk unavailable";return false
	var root:=pack.instantiate() as Node3D
	if root==null:
		reason="actual original trunk scene unavailable";return false
	var nodes:Array=[]
	if root is MeshInstance3D:nodes.append(root)
	nodes.append_array(root.find_children("*","MeshInstance3D",true,false))
	if nodes.size()!=1:
		root.free();reason="actual exact one imported trunk node held";return false
	var n:=nodes[0] as MeshInstance3D
	if n==null or (n!=root and n.get_parent()!=root) or n.name!="R349AuthoredBeechTrunk" or n.mesh==null or not n.mesh is ArrayMesh or n.mesh.get_surface_count()!=1:
		root.free();reason="actual authored imported trunk identity held";return false
	var expected:=Transform3D(Basis.from_scale(Vector3.ONE*8.85),Vector3(.0467134118,8.65,-.0133804083))
	var actual:Transform3D=n.transform if n==root else root.transform*n.transform
	var a:Array=n.mesh.surface_get_arrays(0)
	if a.size()!=Mesh.ARRAY_MAX or not a[Mesh.ARRAY_VERTEX] is PackedVector3Array or not a[Mesh.ARRAY_NORMAL] is PackedVector3Array or not a[Mesh.ARRAY_TEX_UV] is PackedVector2Array or not a[Mesh.ARRAY_TANGENT] is PackedFloat32Array or not a[Mesh.ARRAY_COLOR] is PackedColorArray or not a[Mesh.ARRAY_INDEX] is PackedInt32Array:
		root.free();reason="actual native source arrays or required importer tangents held";return false
	var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	var colors:PackedColorArray=a[Mesh.ARRAY_COLOR]
	var mat:=n.mesh.surface_get_material(0) as StandardMaterial3D
	var bounds:AABB=n.mesh.get_aabb()
	if not actual.is_equal_approx(expected) or mat==null or mat.resource_name!="beech_bark" or mat.albedo_texture!=null or p.size()!=VERTICES or ids.size()!=TRIANGLES*3 or a[Mesh.ARRAY_NORMAL].size()!=VERTICES or a[Mesh.ARRAY_TEX_UV].size()!=VERTICES or a[Mesh.ARRAY_TANGENT].size()!=VERTICES*4 or colors.size()!=VERTICES or bounds.position.distance_to(SOURCE_BOUNDS.position)>.0001 or bounds.size.distance_to(SOURCE_BOUNDS.size)>.0001:
		root.free();reason="actual source node transform, vertex or role closure held";return false
	var rgba:=PackedByteArray();rgba.resize(VERTICES*4)
	for i:int in colors.size():
		for j:int in 4:rgba[i*4+j]=clampi(roundi(colors[i][j]*255.),0,255)
	if not owner._r113_hash_matches(rgba,SOURCE_COLORS_SHA):
		root.free();reason="actual authentic trunk authored color array held";return false
	var points:=PackedVector2Array()
	for v:Vector3 in p:
		var transformed:Vector3=actual*v
		points.append(Vector2(transformed.x,transformed.z))
	source_hull=Geometry2D.convex_hull(points)
	if source_hull.size()>1 and source_hull[0].is_equal_approx(source_hull[-1]):source_hull.remove_at(source_hull.size()-1)
	if source_hull.size()<3 or source_hull.size()>128:
		root.free();source_hull.clear();reason="actual original trunk hull held";return false
	mesh=n.mesh;source_transform=actual
	root.free();ready=true;reason=""
	return true

func fit(owner,v,p:Dictionary,placement:Transform3D,old_mesh:Mesh)->bool:
	if not ready or mesh==null or source_hull.is_empty():return false
	var box:AABB=(placement*source_transform)*mesh.get_aabb()
	return box.position.y>=-.001 and box.end.y<=old_mesh.get_aabb().end.y+.001 and owner._r293_fit(v,p,placement,source_hull)

func current(owner,n:MeshInstance3D,slot:int)->Dictionary:
	if not ready or not is_instance_valid(n) or not n.is_visible_in_tree() or n.mesh!=mesh or slot!=0:return {}
	var m:=n.get_active_material(slot) as StandardMaterial3D
	if m==null or m.albedo_texture!=owner.bark_textures.get("beech") or m.normal_texture!=owner.r208_bark_normals.get("beech") or m.albedo_texture.get_size()!=Vector2(1024,2048) or m.normal_texture.get_size()!=Vector2(512,1024) or not m.normal_enabled or not owner.r338_beech.live_rows.has(m) or n.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:return {}
	return {"triangles":TRIANGLES,"actual_source_role":"beech_bark","actual_albedo_bound":true,"actual_map_pixels":[1024,2048],"actual_normal_pixels":[512,1024],"actual_alpha_scissor":false,"r349_actual_original_lod0_trunk":true,"r349_actual_original_vertices":VERTICES,"r349_actual_original_source_sha256":ORIGINAL_SHA,"r349_actual_exact_derivative_sha256":SOURCE_SHA,"r349_actual_same_authenticated_bark_pbr":true}
