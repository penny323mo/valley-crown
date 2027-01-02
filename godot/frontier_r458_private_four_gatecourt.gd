extends RefCounted
## Exact private 4P own Warden. Licensed V16 gatecourt only inside the
## actual full-current 81-cell square and orthographic projected square.
## Old query mesh and model are always retained; no new asset downloads.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const R15=preload("res://frontier_r402_r15_gatecourt.gd")
const Gateway=preload("res://frontier_v16_crossroads_warden_gatecourt.gd")
const Architecture=preload("res://frontier_r82_native_architecture.gd")
const SCALE:=.80
const SOURCE_KEYS=["dressed_diff","r198_dressed_normal","r198_dressed_arm","roof_diff","barracks_original_roof_normal","barracks_original_roof_arm"]
var finish=R15.new()
var visual:MeshInstance3D
var rows:Array[Dictionary]=[]
var mats:Array[Material]=[]
var stone:StandardMaterial3D
var slate:Dictionary={}
var banner:StandardMaterial3D
var source_hull:Dictionary={}
var mesh_pose:Transform3D
var model_id:int=0
var failure:=""
var tested_vertices:int=0
var source_roles:Dictionary={}
var projection_margin:float=0.
var last_work_frame:int=-1

func reset():
	retire();failure="";last_work_frame=-1

func retire():
	if is_instance_valid(visual):visual.hide()
	for row:Dictionary in rows:
		var node:MeshInstance3D=row.node
		if is_instance_valid(node) and node.mesh==row.mesh:
			node.layers=row.layers;node.cast_shadow=row.shadow
	if is_instance_valid(visual):visual.free()
	visual=null;rows.clear();mats.clear();stone=null;slate.clear();banner=null
	model_id=0;tested_vertices=0;source_roles.clear();source_hull.clear();projection_margin=0.
	finish.roof_density_reason=""

func _hold(why:String)->bool:
	retire();failure=why;return true

func _direction(v,k)->Vector3:
	if not is_instance_valid(k.original) or not is_instance_valid(v.camera):return Vector3.ZERO
	if k.original.global_transform.basis.get_scale().distance_to(Vector3.ONE)>.001 or v.camera.projection!=Camera3D.PROJECTION_ORTHOGONAL:return Vector3.ZERO
	var direction:Vector3=(k.original.global_transform.basis.inverse()*v.camera.global_transform.basis.z).normalized()
	return direction if direction.distance_to(Vector3(.5,sqrt(.5),.5))<.002 else Vector3.ZERO

func _scope(v)->bool:
	if not OS.has_feature("web") or OS.get_cmdline_user_args()!=PackedStringArray(["--vc-four-startup-memory-probe"]) or not Scope.active_view(v) or v.get_tree().current_scene!=v:return false
	var router:Node=v.get_node_or_null("/root/R121NativeMatchRouter")
	if not is_instance_valid(router) or router.get_script()==null or router.get_script().resource_path!="res://frontier_r121_native_match_router.gd" or router.pending or router.current_count!=4 or router.r402_private_six_requested() or router.r272_private_six_requested() or not router._actual_match(v,router._mode_row(4)):return false
	var k=v.r78_detailed_keep
	if not k.current_expected_detail(v,k.AssetSHA,k.SOURCE_TRIANGLES) or v.sim.players[v.seat].team!=0 or v.r148_continue_enabled() or _direction(v,k)==Vector3.ZERO:return false
	if v.camera.is_position_behind(k.original.global_position) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(k.original.global_position)):return false
	var mask:Array=v.sim.civic_keep_footprint(v.seat)
	var exact:Array=v.sim.map.area(v.sim.players[v.seat].keep,4)
	return not v.sim.map.hex and v.sim.map.keep_radius==4 and exact.size()==81 and mask.size()==81 and exact.all(func(c):return c in mask and v.visible_now(c) and v.sim._visible(v.seat,c))

func _square_point(v,k,point:Vector3)->bool:
	var center:Vector3=v.where(v.sim.players[v.seat].keep)
	var world:Vector3=k.original.to_global(Vector3(point.x,0.,point.z))-center
	# Exact continuous union of the native 9x9 current square cells.
	# Interior margin, not rounded vertex cell membership.
	var bound:float=v.CELL*4.5
	var margin:float=bound-maxf(absf(world.x),absf(world.z))
	projection_margin=minf(projection_margin,margin)
	return margin>.0005

func _qualify(v,k,m:Mesh)->bool:
	if not _scope(v) or m.get_surface_count()!=12 or m.get_aabb().position.distance_to(Vector3(-2.81,0.,-2.095))>.001 or m.get_aabb().size.distance_to(Vector3(5.62,4.10,4.305))>.001:return false
	var direction:Vector3=_direction(v,k)
	if direction==Vector3.ZERO:return false
	if k.original.global_position.distance_to(v.where(v.sim.players[v.seat].keep))>.001:return false
	var actual:Dictionary={};var count:=0;var unique:Dictionary={};projection_margin=INF
	for slot:int in m.get_surface_count():
		var material:=m.surface_get_material(slot) as StandardMaterial3D
		if material==null or not R15.EXPECTED.has(material.resource_name) or actual.has(material.resource_name):return false
		var a:Array=m.surface_get_arrays(slot)
		var points:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var indices:PackedInt32Array=a[Mesh.ARRAY_INDEX]
		var triangles:int=int(indices.size()/3)
		if triangles!=int(R15.EXPECTED[material.resource_name]):return false
		actual[material.resource_name]=triangles;count+=triangles
		for index:int in indices:
			if index<0 or index>=points.size():return false
			var p:Vector3=points[index]*SCALE
			if not p.is_finite() or p.y<-.001:return false
			var key:=Vector3i(roundi(p.x*100000.),roundi(p.y*100000.),roundi(p.z*100000.))
			if unique.has(key):continue
			unique[key]=true
			# Ground and actor-head plane projected continuous triangle
			# containment. Any head-plane clip edge lies on a physical
			# triangle edge; all physical vertices are also contained.
			if not _square_point(v,k,p):return false
			for h:float in [0.,.52]:
				var projected:Vector3=p-direction*(maxf(0.,p.y-h)/direction.y)
				if not _square_point(v,k,projected):return false
	if count!=R15.TOTAL or actual!=R15.EXPECTED or unique.is_empty():return false
	tested_vertices=unique.size();source_roles=actual
	source_hull={"actual_complete_physical_and_projected_square":true,"actual_full_current_square_cells":81,"actual_ground_and_head_planes":[0.,.52],"actual_minimum_square_margin_m":projection_margin}
	return true

func _pin(key:String)->Dictionary:
	return Architecture.BARRACKS_AUX_PINS[key] if Architecture.BARRACKS_AUX_PINS.has(key) else Architecture.PINS[key]

func _exact_texture(owner,key:String)->bool:
	var tex:Texture2D=owner.textures.get(key)
	return tex!=null and tex.get_size()==Vector2(2048,2048) and tex.resource_name.contains(_pin(key).sha)

func current(v)->bool:
	var k=v.r78_detailed_keep
	if not is_instance_valid(visual) or not _scope(v) or model_id!=v.sim.get_instance_id() or visual.get_parent()!=k.original or visual.mesh!=Gateway.mesh or not visual.is_visible_in_tree() or not visual.global_transform.is_equal_approx(mesh_pose) or not visual.transform.is_equal_approx(Transform3D(Basis.from_scale(Vector3.ONE*SCALE),Vector3.ZERO)) or visual.layers!=k.original_layers or visual.cast_shadow!=k.original_shadow or k.original.mesh!=k.original_mesh or k.original.layers!=0 or k.original.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or rows.size()!=8 or mats.size()!=12:return false
	for row:Dictionary in rows:
		var n:MeshInstance3D=row.node
		if not is_instance_valid(n) or n.mesh!=row.mesh or n.layers!=0 or n.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or not n.global_transform.is_equal_approx(row.pose):return false
	var owner=v.r82_native_architecture
	for key:String in SOURCE_KEYS:
		if not _exact_texture(owner,key):return false
	for i:int in mats.size():
		if visual.get_active_material(i)!=mats[i]:return false
		var role:String=visual.mesh.surface_get_material(i).resource_name
		if role in R15.STONE_ROLES:
			var mat:=mats[i] as StandardMaterial3D
			if mat==null or mat.albedo_texture!=owner.textures.dressed_diff or mat.normal_texture!=owner.textures.r198_dressed_normal or mat.ao_texture!=owner.textures.r198_dressed_arm or mat.roughness_texture!=mat.ao_texture or not mat.normal_enabled or not mat.ao_enabled or not mat.uv1_world_triplanar:return false
		elif role=="Roof_Slate":
			var roof:=mats[i] as ShaderMaterial
			if roof==null or roof.shader!=R15.SlateDensity or roof.get_shader_parameter("slate_diff")!=owner.textures.roof_diff or roof.get_shader_parameter("slate_normal")!=owner.textures.barracks_original_roof_normal or roof.get_shader_parameter("slate_arm")!=owner.textures.barracks_original_roof_arm:return false
		elif role=="Banner_Red":
			if mats[i]!=banner or banner.albedo_texture!=null or banner.albedo_color!=v.TEAMS[v.sim.players[v.seat].team]:return false
	return true

func tick(v)->bool:
	if is_instance_valid(visual):
		if not current(v):retire()
		return false
	if not failure.is_empty() or not _scope(v) or v.sim.ticks<4 or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.pending.is_empty() or not v.touch.positions.is_empty():return false
	var k=v.r78_detailed_keep;var owner=v.r82_native_architecture
	var frame:int=Engine.get_process_frames()
	if frame%2!=0 or frame==last_work_frame or frame==owner.last_upload_frame or frame==v.r82_environment.forest_work_frame:return false
	# Existing castle/paid-building architecture owns all six shared 2K
	# textures. One source upload (or final art mount) per eligible frame.
	for key:String in SOURCE_KEYS:
		if owner.textures.has(key):
			if not _exact_texture(owner,key):return _hold("exact shared 2K source held "+key)
			continue
		owner.last_upload_frame=frame;last_work_frame=frame
		var ok:bool=owner._barracks_aux_source(v,key,"four_gatecourt") if key.begins_with("barracks_original_") else owner._texture(key)
		if not ok:return _hold("shared original source held "+key)
		return true
	owner.last_upload_frame=frame;last_work_frame=frame
	if not Gateway.prepare() or Gateway.mesh==null or not _qualify(v,k,Gateway.mesh):return _hold("authentic V16 81-cell continuous square fit held "+Gateway.reason)
	var old_nodes:Array=k.donor.find_children("*","MeshInstance3D",true,false)
	if old_nodes.size()!=8:return _hold("exact previous eight donor parts unavailable")
	for n:MeshInstance3D in old_nodes:
		if n.layers==0 or not n.is_visible_in_tree():return _hold("prior donor not rendered")
	stone=StandardMaterial3D.new();stone.albedo_texture=owner.textures.dressed_diff;stone.normal_texture=owner.textures.r198_dressed_normal;stone.ao_texture=owner.textures.r198_dressed_arm;stone.roughness_texture=stone.ao_texture
	slate={"roof_diff":owner.textures.roof_diff,"roof_normal":owner.textures.barracks_original_roof_normal,"roof_arm":owner.textures.barracks_original_roof_arm}
	visual=MeshInstance3D.new();visual.name="R458AuthenticFourGatecourt";visual.hide();visual.mesh=Gateway.mesh
	k.original.add_child(visual);visual.transform=Transform3D(Basis.from_scale(Vector3.ONE*SCALE),Vector3.ZERO);visual.layers=k.original_layers;visual.cast_shadow=k.original_shadow
	for i:int in visual.mesh.get_surface_count():
		var base:=visual.mesh.surface_get_material(i) as StandardMaterial3D
		var chosen:Material=base
		if base.resource_name in R15.STONE_ROLES:chosen=finish._stone_material(base,stone)
		elif base.resource_name=="Roof_Slate":chosen=finish._calibrated_roof(visual.mesh,i,slate)
		elif base.resource_name=="Banner_Red":
			if base.albedo_texture!=null:return _hold("exact untextured source team banner held")
			banner=base.duplicate() as StandardMaterial3D
			if banner==null:return _hold("team banner clone held")
			banner.albedo_color=v.TEAMS[v.sim.players[v.seat].team];chosen=banner
		if chosen==null:return _hold("authentic role material held "+base.resource_name)
		visual.set_surface_override_material(i,chosen);mats.append(chosen)
		if visual.get_active_material(i)!=chosen:return _hold("actual V16 material assignment held")
	mesh_pose=visual.global_transform
	for n:MeshInstance3D in old_nodes:
		rows.append({"node":n,"mesh":n.mesh,"pose":n.global_transform,"layers":n.layers,"shadow":n.cast_shadow})
		n.layers=0;n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	model_id=v.sim.get_instance_id();visual.show()
	if not current(v):return _hold("actual same square query or materials held")
	return true

func receipt(v)->Dictionary:
	var ok:bool=current(v)
	return {"schema":"vc-r458-private-four-authentic-gatecourt/1","actual_visible_composition":ok,"actual_source_v16_gatecourt":ok,"actual_triangles":R15.TOTAL if ok else 0,"actual_surfaces":12 if ok else 0,"actual_role_counts":source_roles.duplicate() if ok else {},"actual_uniform_scale":SCALE if ok else 0.,"actual_local_bounds_size":[4.496,3.28,3.444] if ok else [],"actual_unique_projected_vertex_checks":tested_vertices if ok else 0,"actual_square_projection":source_hull.duplicate() if ok else {},"actual_original_query_triangles":8570 if ok else 0,"actual_original_query_retained":ok,"actual_original_donor_8_render_layers_retired":ok,"actual_shared_original_2k_masonry":[2048,2048,2048] if ok else [],"actual_shared_original_2k_slate":[2048,2048,2048] if ok else [],"actual_slate_density_calibrated":ok,"actual_own_team_banner":ok,"actual_old_curtain_and_query_unchanged":ok,"native_geometry_or_economy_changed":false,"source_error":failure,"actual_raster_verified":false,"phone_verified":false}
