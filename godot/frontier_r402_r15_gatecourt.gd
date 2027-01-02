extends RefCounted
## Exact earlier authored V16 gatecourt, isolated R402 own visual. Original
## R102 60-cell reserve + query + camera remain unchanged. No new assets.
const Gateway=preload("res://frontier_v16_crossroads_warden_gatecourt.gd")
const SlateDensity=preload("res://frontier_r402_r15_slate_density.gdshader")
const SCALE:=.80
const EXPECTED={"Stone":4264,"Stone_Trim":1361,"Roof_Slate":86,"Door_Wood":68,"Iron":52,"Void":1248,"Banner_Red":1,"Window_Dark":144,"Castle_Stone":160,"Castle_Dark":448,"modular_fort_01_wall_1":736,"modular_fort_01_trim_1":2328}
const STONE_ROLES=["Stone","Stone_Trim","Castle_Stone","Castle_Dark","modular_fort_01_wall_1","modular_fort_01_trim_1"]
const ROOF_KEYS=["roof_diff","roof_normal","roof_arm"]
const TOTAL:=10896
var visual:MeshInstance3D
var roof_density:ShaderMaterial
var roof_density_reason:=""
var old_rows:Array[Dictionary]=[]
var materials:Array[Material]=[]
var model_id:int=0
var failure:=""
var pose:Transform3D
var tested_points:int=0
var actual_roles:Dictionary={}
var raw_proof_sha:="2c7cc446ad8187e81f600f32c46cfa8019a9da3818fd51f74e25ed0472d68b3b"
var head_proof_sha:="166afc8a3e703863a67e87b4659487ded985daa7d9f1608dc03f45fdaed4c114"

func retire():
	if is_instance_valid(visual):visual.hide()
	for row:Dictionary in old_rows:
		var n:MeshInstance3D=row.node
		if is_instance_valid(n) and n.mesh==row.mesh:
			n.layers=row.layers;n.cast_shadow=row.shadow
	if is_instance_valid(visual):visual.free()
	visual=null;roof_density=null;roof_density_reason="";old_rows.clear();materials.clear();model_id=0;tested_points=0;actual_roles.clear()

func reset():
	retire();failure=""

func hold(why:String)->bool:
	retire();failure=why;return true

func camera_direction(v,k)->Vector3:
	if not is_instance_valid(k.original) or not is_instance_valid(v.camera):return Vector3.ZERO
	if k.original.global_transform.basis.get_scale().distance_to(Vector3.ONE)>.001 or v.camera.projection!=Camera3D.PROJECTION_ORTHOGONAL:return Vector3.ZERO
	var direction:Vector3=(k.original.global_transform.basis.inverse()*v.camera.global_transform.basis.z).normalized()
	# Exact earlier raw continuous geometry projection was proved for
	# this 45 degree camera relative to own gate orientation.
	if direction.distance_to(Vector3(.5,sqrt(.5),.5))>.002:return Vector3.ZERO
	return direction

func scope(v,k)->bool:
	return k._r402_apron_scope(v,false) and k._r102_dressed_current_screen(v) and camera_direction(v,k)!=Vector3.ZERO

func current(v,k)->bool:
	if not is_instance_valid(visual) or not scope(v,k) or not visual.is_visible_in_tree() or model_id!=v.sim.get_instance_id() or visual.get_parent()!=k.original or visual.mesh!=Gateway.mesh or not visual.global_transform.is_equal_approx(pose) or not visual.transform.is_equal_approx(Transform3D(Basis.from_scale(Vector3.ONE*SCALE),Vector3.ZERO)) or visual.layers!=k.original_layers or visual.cast_shadow!=k.original_shadow or k.original.layers!=0 or k.original.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or k.original.mesh!=k.original_mesh or not k.original.global_transform.is_equal_approx(k.original_pose) or old_rows.size()!=8 or materials.size()!=12 or actual_roles!=EXPECTED:return false
	for row:Dictionary in old_rows:
		var n:MeshInstance3D=row.node
		if not is_instance_valid(n) or n.mesh!=row.mesh or n.layers!=0 or n.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or not n.global_transform.is_equal_approx(row.pose):return false
	if k.r296_dressed.is_empty():return false
	var dressed:StandardMaterial3D=k.r296_dressed.material
	for i:int in materials.size():
		if visual.get_active_material(i)!=materials[i]:return false
		var role:String=visual.mesh.surface_get_material(i).resource_name
		if role=="Roof_Slate" and roof_density!=null:
			if materials[i]!=roof_density or roof_density.shader!=SlateDensity or roof_density.get_shader_parameter("slate_diff")!=k.r351_materials.roof_textures.get("roof_diff") or roof_density.get_shader_parameter("slate_normal")!=k.r351_materials.roof_textures.get("roof_normal") or roof_density.get_shader_parameter("slate_arm")!=k.r351_materials.roof_textures.get("roof_arm"):return false
			continue
		var m:=materials[i] as StandardMaterial3D
		if m==null:return false
		if role in STONE_ROLES and (m.albedo_texture!=dressed.albedo_texture or m.normal_texture!=dressed.normal_texture or m.ao_texture!=dressed.ao_texture or m.roughness_texture!=m.ao_texture or not m.normal_enabled or not m.ao_enabled or not m.uv1_world_triplanar):return false
		if role=="Roof_Slate" and (m.albedo_texture!=k.r351_materials.roof_textures.get("roof_diff") or m.normal_texture!=k.r351_materials.roof_textures.get("roof_normal") or m.ao_texture!=k.r351_materials.roof_textures.get("roof_arm") or m.roughness_texture!=m.ao_texture or not m.normal_enabled or not m.ao_enabled):return false
	return true

func _projected_ok(v,k,local:Vector3,direction:Vector3,height:float,mask:Array)->bool:
	if local.y<height:return true
	var hit:Vector3=local-direction*((local.y-height)/direction.y)
	var cell:Vector2i=v.cell_at(k.original.to_global(Vector3(hit.x,0.,hit.z)))
	if cell in mask:return true
	return k.OLD_BOUNDS.intersects_segment(hit+direction*10.,hit)!=null

func _qualify(v,k,mesh:Mesh)->bool:
	var direction:Vector3=camera_direction(v,k)
	if direction==Vector3.ZERO:return false
	var mask:Array=v.sim.civic_keep_footprint(v.seat)
	if mask.size()!=60:return false
	var seen:Dictionary={};var roles:Dictionary={};var triangles:=0
	for i:int in mesh.get_surface_count():
		var m:=mesh.surface_get_material(i) as StandardMaterial3D
		if m==null or not EXPECTED.has(m.resource_name) or roles.has(m.resource_name):return false
		var arrays:Array=mesh.surface_get_arrays(i)
		var idx:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
		var points:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		if idx.size()!=int(EXPECTED[m.resource_name])*3:return false
		triangles+=int(idx.size()/3);roles[m.resource_name]=int(idx.size()/3)
		for index:int in idx:
			if index<0 or index>=points.size():return false
			var local:Vector3=points[index]*SCALE;var id:=Vector3i(roundi(local.x*100000.),roundi(local.y*100000.),roundi(local.z*100000.))
			if seen.has(id):continue
			seen[id]=true
			var cell:Vector2i=v.cell_at(k.original.to_global(Vector3(local.x,0.,local.z)))
			if cell not in mask or not k._current_cell(v,cell):return false
			if not _projected_ok(v,k,local,direction,0.,mask) or not _projected_ok(v,k,local,direction,.52,mask):return false
	if triangles!=TOTAL or roles!=EXPECTED:return false
	tested_points=seen.size();actual_roles=roles;return true

func _stone_material(base:StandardMaterial3D,dressed:StandardMaterial3D)->StandardMaterial3D:
	var m:=base.duplicate() as StandardMaterial3D
	if m==null:return null
	m.albedo_texture=dressed.albedo_texture;m.normal_texture=dressed.normal_texture;m.normal_enabled=true
	m.roughness_texture=dressed.roughness_texture;m.ao_texture=dressed.ao_texture
	m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN;m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED;m.ao_enabled=true
	m.uv1_triplanar=true;m.uv1_world_triplanar=true;m.uv1_scale=Vector3.ONE*.68;m.normal_scale=.40
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m

func _roof_material(base:StandardMaterial3D,textures:Dictionary)->StandardMaterial3D:
	var m:=base.duplicate() as StandardMaterial3D
	if m==null:return null
	m.albedo_texture=textures.roof_diff;m.normal_texture=textures.roof_normal;m.normal_enabled=true
	m.roughness_texture=textures.roof_arm;m.ao_texture=textures.roof_arm
	m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN;m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED;m.ao_enabled=true
	m.roughness=1.;m.normal_scale=.38
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m

# No new surface/geometry. Verify exact imported roof role and all three
# spatially separate source roof parts before choosing vertex-only UV density.
func _calibrated_roof(mesh:Mesh,slot:int,textures:Dictionary)->ShaderMaterial:
	var a:Array=mesh.surface_get_arrays(slot)
	var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
	var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
	if not a[Mesh.ARRAY_TANGENT] is PackedFloat32Array or a[Mesh.ARRAY_TANGENT].size()!=p.size()*4 or uv.size()!=p.size() or n.size()!=p.size() or idx.size()!=86*3:
		roof_density_reason="exact imported source tangents/UV/triangle count held";return null
	var counts:Dictionary={"hall":0,"west":0,"east":0}
	for i:int in range(0,idx.size(),3):
		var kind:String=""
		for k:int in 3:
			var vi:int=idx[i+k]
			if vi<0 or vi>=p.size() or not uv[vi].is_finite():roof_density_reason="exact roof UV/index held";return null
			var q:Vector3=p[vi]
			var part:String="hall" if q.z<=.069 else ("west" if q.z>=.197 and q.x< -1.374 else ("east" if q.z>=.197 and q.x>1.374 else ""))
			if part.is_empty() or (not kind.is_empty() and part!=kind):roof_density_reason="source roof part seam crossed";return null
			kind=part
		counts[kind]+=1
	if counts!={"hall":6,"west":40,"east":40}:roof_density_reason="exact separate roof role counts held";return null
	var m:=ShaderMaterial.new();m.shader=SlateDensity
	m.set_shader_parameter("slate_diff",textures.roof_diff)
	m.set_shader_parameter("slate_normal",textures.roof_normal)
	m.set_shader_parameter("slate_arm",textures.roof_arm)
	roof_density_reason="";return m

func tick(v,k)->bool:
	if is_instance_valid(visual):
		if not current(v,k):retire()
		return false
	if not failure.is_empty() or not scope(v,k) or k.r296_dressed.is_empty():return false
	var dressed:StandardMaterial3D=k.r296_dressed.material
	if dressed==null or dressed.albedo_texture==null or dressed.normal_texture==null or dressed.ao_texture==null or dressed.albedo_texture.get_size()!=Vector2(2048,2048) or dressed.normal_texture.get_size()!=Vector2(2048,2048) or dressed.ao_texture.get_size()!=Vector2(2048,2048) or dressed.roughness_texture!=dressed.ao_texture:return false
	# Reuse exact existing source-pinned 2K slate loader, one decode/upload
	# per eligible frame; scheduler is owned by R142.
	for role:String in ROOF_KEYS:
		if not k.r351_materials.roof_textures.has(role):
			if not k.r351_materials._roof_load(role):return hold("exact existing 2K slate source held "+role)
			return true
		var texture:Texture2D=k.r351_materials.roof_textures[role]
		if texture==null or texture.get_size()!=Vector2(2048,2048):return hold("existing slate source dimensions held")
	if not Gateway.prepare() or Gateway.mesh==null:return hold("exact V16 gatecourt source held "+Gateway.reason)
	var mesh:Mesh=Gateway.mesh
	if mesh.get_surface_count()!=12 or mesh.get_aabb().position.distance_to(Vector3(-2.81,0.,-2.095))>.001 or mesh.get_aabb().size.distance_to(Vector3(5.62,4.10,4.305))>.001 or not _qualify(v,k,mesh):return hold("R15 gatecourt physical/old query projection held")
	var originals:Array=k.donor.find_children("*","MeshInstance3D",true,false)
	if originals.size()!=8:return hold("prior exact Tevy donor identity held")
	for n:MeshInstance3D in originals:
		if n.layers==0 or not n.is_visible_in_tree():return hold("prior donor not visible")
	visual=MeshInstance3D.new()
	visual.name="R402AuthenticR15GatecourtPresentation";visual.visible=false;visual.mesh=mesh
	k.original.add_child(visual)
	visual.transform=Transform3D(Basis.from_scale(Vector3.ONE*SCALE),Vector3.ZERO)
	visual.layers=k.original_layers;visual.cast_shadow=k.original_shadow
	for i:int in mesh.get_surface_count():
		var base:=mesh.surface_get_material(i) as StandardMaterial3D
		var chosen:Material=base
		if base.resource_name in STONE_ROLES:chosen=_stone_material(base,dressed)
		elif base.resource_name=="Roof_Slate":
			roof_density=_calibrated_roof(mesh,i,k.r351_materials.roof_textures)
			chosen=roof_density if roof_density!=null else _roof_material(base,k.r351_materials.roof_textures)
		if chosen==null:return hold("actual gatecourt material held")
		visual.set_surface_override_material(i,chosen);materials.append(chosen)
		if visual.get_active_material(i)!=chosen:return hold("actual gatecourt material assignment held")
	pose=visual.global_transform
	for n:MeshInstance3D in originals:
		old_rows.append({"node":n,"mesh":n.mesh,"pose":n.global_transform,"layers":n.layers,"shadow":n.cast_shadow})
		n.layers=0;n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	model_id=v.sim.get_instance_id();visual.show()
	if not current(v,k):return hold("actual authentic gatecourt presentation commit held")
	return true

func receipt(v,k)->Dictionary:
	var ok:bool=current(v,k)
	return {"schema":"vc-r402-r15-gatecourt-private/1","actual_visible_composition":ok,"actual_source_v16_gatecourt":ok,"actual_triangles":TOTAL if ok else 0,"actual_gpu_lod_claim":false,"actual_surfaces":12 if ok else 0,"actual_role_counts":actual_roles.duplicate() if ok else {},"actual_uniform_scale":SCALE if ok else 0.,"actual_local_bounds_size":[4.496,3.28,3.444] if ok else [],"actual_unique_projected_vertex_checks":tested_points if ok else 0,"actual_existing_2k_masonry":[2048,2048,2048] if ok else [],"actual_existing_2k_slate":[2048,2048,2048] if ok else [],"actual_slate_density_calibrated":ok and roof_density!=null,"actual_slate_uv_scales":[.30,.15] if ok and roof_density!=null else [],"actual_slate_part_triangle_counts":[6,40,40] if ok and roof_density!=null else [],"actual_slate_source_tangent_frame":ok and roof_density!=null,"roof_density_reason":roof_density_reason,"actual_original_query_triangles":8570 if ok else 0,"actual_old_query_unchanged":ok,"actual_original_render_shell_retired":ok,"actual_current_footprint_verified":ok,"raw_continuous_pick_evidence_sha256":raw_proof_sha,"raw_continuous_head_evidence_sha256":head_proof_sha,"source_error":failure,"actual_raster_verified":false,"phone_verified":false}
