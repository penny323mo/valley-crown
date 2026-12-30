extends RefCounted
## Actual 4P own Warden presentation replacement. No simulation or query change.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const RealKeep=preload("res://frontier_recovery_real_keep.gd")
const Precinct=preload("res://frontier_stronghold_precinct.gd")
const HD=preload("res://frontier_r70_native_four_hd.gd")
const Curtain=preload("res://frontier_realm_curtain_compound.gd")
const Forecourt=preload("res://frontier_realm_stone_forecourt.gd")
const CURTAIN_COLOURS=[Color(.78,.81,.80),Color(.91,.92,.88)]
const Asset="res://art/native-r76-title/tevy-castle-keep-lod1-standard.glb"
const AssetSHA="111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42"
const OLD_BOUNDS=AABB(Vector3(-1.858,0.,-1.448368515),Vector3(3.716,3.261199911,3.195568526))
const OLD_TRIANGLES=8570
const OLD_SURFACES=23
const SOURCE_MIN=Vector3(-16.20000076,-0.05103232,-12.0993824)
const SOURCE_SIZE=Vector3(32.4000015,27.8517941,24.39950878)
const SOURCE_TRIANGLES=15600
const MATERIALS=["dark_l1","dressed_l1","iron_l1","lead_l1","stone_l1","wood_l1"]
var original:MeshInstance3D
var donor:Node3D
var original_layers:int=0
var original_shadow:int=0
var original_mesh:Mesh
var original_pose:Transform3D
var actual_stone:Array[Dictionary]=[]
var actual_roles:Dictionary={}
var curtain_rows:Array[Dictionary]=[]
var curtain_reason:=""
var native_bounds:AABB
var fit_scale:float=0.
var model_id:int=0
var attempted:=false
var reason:=""

func reset():
	for row:Dictionary in curtain_rows:
		if is_instance_valid(row.mesh) and row.mesh.get_active_material(row.slot)==row.material:
			row.mesh.set_surface_override_material(row.slot,row.prior)
	curtain_rows.clear();curtain_reason=""
	if is_instance_valid(original) and is_instance_valid(donor):
		original.layers=original_layers
		original.cast_shadow=original_shadow
		donor.free()
	original=null;donor=null;original_mesh=null;actual_stone.clear();actual_roles.clear()
	fit_scale=0.;model_id=0;attempted=false;reason=""

func _fail(tree:Node,why:String)->bool:
	if is_instance_valid(tree):tree.free()
	reason=why
	return false

func _corners(b:AABB)->Array[Vector3]:
	var out:Array[Vector3]=[]
	for x:float in [b.position.x,b.end.x]:
		for y:float in [b.position.y,b.end.y]:
			for z:float in [b.position.z,b.end.z]:out.append(Vector3(x,y,z))
	return out

func _inspect(tree:Node3D)->Dictionary:
	var meshes:Array=[]
	if tree is MeshInstance3D:meshes.append(tree)
	meshes.append_array(tree.find_children("*","MeshInstance3D",true,false))
	if meshes.size()!=8:return {}
	var roles:Dictionary={}
	var triangles:=0
	var bounds:=AABB();var first:=true
	var stone:Array=[]
	for node:Node in tree.find_children("*","Node",true,false):
		if node is CollisionObject3D or node is AnimationPlayer or node is Camera3D or node is Light3D:return {}
	for m:MeshInstance3D in meshes:
		if m.mesh==null or m.mesh.get_surface_count()!=1:return {}
		var src:=m.get_active_material(0) as StandardMaterial3D
		if src==null or src.resource_name not in MATERIALS:return {}
		var a:Array=m.mesh.surface_get_arrays(0)
		if a[Mesh.ARRAY_INDEX]==null or a[Mesh.ARRAY_INDEX].size()%3!=0:return {}
		var count:int=int(a[Mesh.ARRAY_INDEX].size()/3)
		triangles+=count;roles[src.resource_name]=int(roles.get(src.resource_name,0))+count
		# Actual donor hierarchy global transform, including authored node pivots.
		var transform:Transform3D=tree.global_transform.affine_inverse()*m.global_transform
		for p:Vector3 in _corners(m.mesh.get_aabb()):
			var at:Vector3=transform*p
			if first:bounds=AABB(at,Vector3.ZERO);first=false
			else:bounds=bounds.expand(at)
		if src.resource_name=="stone_l1":stone.append({"mesh":m,"slot":0,"original":src})
	if triangles!=SOURCE_TRIANGLES or roles.size()!=MATERIALS.size() or roles.get("stone_l1")!=7232 or stone.size()!=1:return {}
	if bounds.position.distance_to(SOURCE_MIN)>.025 or bounds.size.distance_to(SOURCE_SIZE)>.035:return {}
	return {"bounds":bounds,"roles":roles,"stone":stone,"meshes":meshes}

func _current_cell(v,c:Vector2i)->bool:
	return v.visible_now(c) and v.sim._visible(v.seat,c)

func _current_own_keep(v)->bool:
	if not Scope.active_view(v):return false
	var cells:Array=v.sim.civic_keep_footprint(v.seat)
	return not cells.is_empty() and cells.all(func(c):return _current_cell(v,c))

func _actual_old_mesh(m:Mesh)->bool:
	if m==null or m!=RealKeep.meshes.get("0:compound") or m.get_surface_count()!=OLD_SURFACES:return false
	var count:=0
	for i:int in range(m.get_surface_count()):
		var a:Array=m.surface_get_arrays(i)
		if a[Mesh.ARRAY_INDEX]==null or a[Mesh.ARRAY_INDEX].size()%3!=0:return false
		count+=int(a[Mesh.ARRAY_INDEX].size()/3)
	# The active R51 base owns original static compound geometry, not a
	# sibling civic_player_view's unmounted gateway mesh.
	return count==OLD_TRIANGLES and m.surface_get_material(0).resource_name=="Stone"

# Only the actual current own Warden curtain gets an instance-local
# material override. Keep its exact five-module mesh, geometry, query,
# visibility, no-shadow policy, trim partition and original fallback.
func _bind_curtain(holder:Node3D,diffuse:Texture2D,normal:Texture2D,arm:Texture2D)->void:
	curtain_reason="actual current curtain unavailable"
	var m:=holder.get_node_or_null(Curtain.NODE_NAME) as MeshInstance3D
	if not is_instance_valid(m) or m.mesh==null or m.mesh!=Curtain.merged or m.mesh.get_surface_count()!=2 or Curtain.triangle_count(m.mesh)!=2534 or not m.is_visible_in_tree():return
	if m.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:return
	if diffuse.get_width()!=2048 or normal.get_width()!=1024 or arm.get_width()!=1024:return
	var staged:Array[Dictionary]=[]
	for i in range(2):
		var src:=m.get_active_material(i) as StandardMaterial3D
		if src==null or src!=m.mesh.surface_get_material(i) or src.albedo_texture==null or src.normal_texture==null or src.ao_texture==null:return
		if src.albedo_texture.resource_path!=Forecourt.WALL_DIFF or src.normal_texture.resource_path!=Forecourt.WALL_NORMAL or src.ao_texture.resource_path!=Forecourt.WALL_ARM or src.roughness_texture!=src.ao_texture:return
		if not src.uv1_triplanar or not src.uv1_world_triplanar:return
		if not src.albedo_color.is_equal_approx(Color(1.01,.995,.94) if i==0 else Color(1.15,1.11,1.03)):return
		var clone:=src.duplicate() as StandardMaterial3D
		if clone==null:return
		clone.albedo_texture=diffuse;clone.normal_texture=normal
		clone.ao_texture=arm;clone.roughness_texture=arm
		clone.albedo_color=CURTAIN_COLOURS[i]
		clone.uv1_scale=Vector3.ONE*.68
		clone.normal_scale=.27 if i==0 else .18
		clone.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		staged.append({"mesh":m,"slot":i,"material":clone,"prior":m.get_surface_override_material(i)})
	for row:Dictionary in staged:m.set_surface_override_material(row.slot,row.material)
	for row:Dictionary in staged:
		if m.get_active_material(row.slot)!=row.material:
			for prior:Dictionary in staged:m.set_surface_override_material(prior.slot,prior.prior)
			return
	curtain_rows=staged;curtain_reason=""

func _curtain_receipt(v,current:bool)->Array:
	var out:Array=[]
	if not current:return out
	for row:Dictionary in curtain_rows:
		var n:MeshInstance3D=row.mesh;var m:StandardMaterial3D=row.material
		if not is_instance_valid(n) or not n.is_visible_in_tree() or n.layers==0 or n.mesh!=Curtain.merged or n.get_active_material(row.slot)!=m or n.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:return []
		if m.albedo_texture!=v.r70_native_hd.textures.get("fort_wall_diff") or m.normal_texture!=v.r70_native_hd.textures.get("fort_wall_normal") or m.ao_texture!=v.r70_native_hd.textures.get("fort_wall_arm") or m.roughness_texture!=m.ao_texture:return []
		if not m.albedo_color.is_equal_approx(CURTAIN_COLOURS[row.slot]) or not m.uv1_triplanar or not m.uv1_world_triplanar:return []
		out.append({"slot":row.slot,"role":"wall" if row.slot==0 else "cap","diffuse_pixels":m.albedo_texture.get_width(),"normal_pixels":m.normal_texture.get_width(),"arm_pixels":m.ao_texture.get_width(),"tint":[m.albedo_color.r,m.albedo_color.g,m.albedo_color.b],"world_uv_scale":m.uv1_scale.x,"normal_scale":m.normal_scale,"mesh_triangles":2534})
	return out

func bind(v)->bool:
	if not _current_own_keep(v):return false
	if attempted:return is_instance_valid(donor)
	var p:Dictionary=v.sim.players[v.seat]
	if p.team!=0 or p.hp<=0. or not v.keep_views.has(v.seat):return false
	var holder:Node3D=v.keep_views[v.seat]
	var old:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
	if not is_instance_valid(old) or not _actual_old_mesh(old.mesh) or not old.is_visible_in_tree():return false
	attempted=true
	if old.mesh.get_aabb().position.distance_to(OLD_BOUNDS.position)>.0001 or old.mesh.get_aabb().size.distance_to(OLD_BOUNDS.size)>.0001:return _fail(null,"prior native query bounds mismatch")
	if old.layers==0 or old.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:return _fail(null,"prior query presentation not active")
	if not ResourceLoader.exists(Asset,"PackedScene"):return _fail(null,"exact converted asset not imported")
	var pack:=ResourceLoader.load(Asset,"PackedScene") as PackedScene
	if pack==null:return _fail(null,"exact converted asset not imported")
	var tree:=pack.instantiate() as Node3D
	if tree==null:return _fail(null,"exact donor tree unavailable")
	tree.name="R78DetailedWardenPresentation"
	# Temporarily attach hidden so Godot resolves actual node transforms; no
	# other native holder/geometry/collision changes before successful commit.
	tree.visible=false;old.add_child(tree)
	tree.transform=Transform3D.IDENTITY
	var info:=_inspect(tree)
	if info.is_empty():return _fail(tree,"actual donor triangles/material/bounds mismatch")
	var b:AABB=info.bounds
	var padding:=.985
	var factor:=padding*minf(OLD_BOUNDS.size.x/b.size.x,minf(OLD_BOUNDS.size.y/b.size.y,OLD_BOUNDS.size.z/b.size.z))
	if factor<=0. or not is_finite(factor):return _fail(tree,"uniform scale invalid")
	var center:=Vector3(b.get_center().x,b.position.y,b.get_center().z)
	var anchor:=Vector3(OLD_BOUNDS.get_center().x,OLD_BOUNDS.position.y,OLD_BOUNDS.get_center().z)
	tree.transform=Transform3D(Basis.from_scale(Vector3.ONE*factor),anchor-center*factor)
	var fitted:=AABB();var first:=true
	for point:Vector3 in _corners(b):
		var local:Vector3=tree.transform*point
		if first:fitted=AABB(local,Vector3.ZERO);first=false
		else:fitted=fitted.expand(local)
	if not OLD_BOUNDS.grow(.0002).encloses(fitted):return _fail(tree,"new art exceeds old native query volume")
	var footprint:Array=v.sim.civic_keep_footprint(v.seat)
	# 4P square mask: a dense sample at <=.20 logical world units verifies
	# the complete projected bounding rectangle, not just the four corners.
	for ix:int in range(ceili(fitted.size.x/.20)+1):
		for iz:int in range(ceili(fitted.size.z/.20)+1):
			var local:=Vector3(minf(fitted.position.x+ix*.20,fitted.end.x),fitted.position.y,minf(fitted.position.z+iz*.20,fitted.end.z))
			var world:Vector3=old.to_global(local)
			var cell:Vector2i=v.cell_at(world)
			if cell not in footprint or not _current_cell(v,cell):return _fail(tree,"authored art outside current occupied native footprint")
	# Preserve authentic dressed trim, dark apertures, portcullis wood/iron
	# and lead roof. Only separately authored structural stone_l1 gets the
	# already verified Poly Haven source maps; keep original fallback intact.
	var hd=v.r70_native_hd
	var diffuse:Texture2D=hd.exact_texture("fort_wall_diff")
	var normal:Texture2D=hd.exact_texture("fort_wall_normal")
	var arm:Texture2D=hd.exact_texture("fort_wall_arm")
	if diffuse==null or normal==null or arm==null:return _fail(tree,"native verified stone texture unavailable")
	var stone:Array[Dictionary]=[]
	for row:Dictionary in info.stone:
		var original_mat:StandardMaterial3D=row.original
		if original_mat.resource_name!="stone_l1" or original_mat.albedo_texture==null or original_mat.normal_texture==null:return _fail(tree,"actual Tevy stone surface role mismatch")
		var mat:=original_mat.duplicate() as StandardMaterial3D
		if mat==null:return _fail(tree,"stone clone unavailable")
		mat.albedo_texture=diffuse;mat.normal_texture=normal;mat.normal_enabled=true
		mat.roughness_texture=arm;mat.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		mat.ao_enabled=true;mat.ao_texture=arm;mat.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
		mat.metallic=0.;mat.metallic_texture=null;mat.roughness=.95;mat.normal_scale=.27
		mat.uv1_triplanar=true;mat.uv1_world_triplanar=true;mat.uv1_scale=Vector3.ONE*.8
		mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		row.mesh.set_surface_override_material(0,mat)
		if row.mesh.get_active_material(0)!=mat:return _fail(tree,"actual stone binding failed")
		stone.append({"mesh":row.mesh,"mat":mat})
	# Original geometry remains in tree, visible logical state unchanged:
	# the existing Precinct.ray_hit / stronghold_at visibility path still uses only it.
	# Rendering and shadows are relinquished ONLY after replacement succeeds.
	original=old;donor=tree;original_mesh=old.mesh;original_pose=old.global_transform
	original_layers=old.layers;original_shadow=old.cast_shadow
	for m:MeshInstance3D in info.meshes:
		m.layers=original_layers;m.cast_shadow=original_shadow
	old.layers=0;old.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tree.visible=true;actual_stone=stone;actual_roles=info.roles;native_bounds=fitted;fit_scale=factor
	model_id=v.sim.get_instance_id();reason=""
	_bind_curtain(holder,diffuse,normal,arm)
	return true

# Same actual native live predicate as the full readback. No cached
# camera, model, cell visibility or retained query geometry state.
func current_visible_detail(v)->bool:
	return Scope.active_view(v) and v.sim.get_instance_id()==model_id and is_instance_valid(original) and is_instance_valid(donor) and donor.is_visible_in_tree() and original.is_visible_in_tree() and original.mesh==original_mesh and original.global_transform.is_equal_approx(original_pose) and original.layers==0 and original.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and _current_own_keep(v) and v.sim.players[v.seat].hp>0.
func current_expected_detail(v,source_sha:String,triangles:int)->bool:
	return source_sha==AssetSHA and triangles==SOURCE_TRIANGLES and current_visible_detail(v)
func receipt(v)->Dictionary:
	var current:bool=current_visible_detail(v)
	var stone_rows:Array=[]
	if current:
		for row:Dictionary in actual_stone:
			var m:StandardMaterial3D=row.mat
			if is_instance_valid(row.mesh) and row.mesh.is_visible_in_tree() and row.mesh.get_active_material(0)==m and m.albedo_texture==v.r70_native_hd.textures.get("fort_wall_diff") and m.normal_texture==v.r70_native_hd.textures.get("fort_wall_normal") and m.ao_texture==v.r70_native_hd.textures.get("fort_wall_arm") and m.roughness_texture==m.ao_texture:
				stone_rows.append({"role":"stone_l1","diffuse_pixels":m.albedo_texture.get_width(),"normal_pixels":m.normal_texture.get_width(),"arm_pixels":m.ao_texture.get_width(),"diffuse_sha256":HD.PINS.fort_wall_diff.sha})
	return {"schema":"vc-r78-native-detailed-keep-bindings/1","actual_visible_detail":current,"own_seat":v.seat if current else null,"asset_path":Asset if current else null,"source_asset_sha256":AssetSHA if current else null,"source_triangles":SOURCE_TRIANGLES if current else 0,"old_query_triangles":OLD_TRIANGLES if current else 0,"actual_mesh_roles":actual_roles if current else {},"uniform_fit_scale":fit_scale if current else null,"actual_native_local_bounds":[native_bounds.position.x,native_bounds.position.y,native_bounds.position.z,native_bounds.size.x,native_bounds.size.y,native_bounds.size.z] if current else [],"original_visible_query_body_retained":current,"native_2k_structural_slots":stone_rows,"binding_error":reason,"actual_curtain_masonry":_curtain_receipt(v,current),"curtain_binding_error":curtain_reason,"actual_raster_verified":false,"phone_verified":false}
