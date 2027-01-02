extends "res://frontier_r458_private_four_gatecourt.gd"
## Exact existing default private two-player route only. Reuse R458's
## actual 81-cell continuous square fit and V16 source role helpers,
## independently gate R83's own prior donor and R67/R83 texture caches.
## No changes to four/six/native routes or query/gameplay.
const DuelScope=preload("res://frontier_r62_duel_art_scope.gd")
const R78=preload("res://frontier_r78_native_detailed_keep.gd")
const RoofSource=preload("res://frontier_r351_six_keep_materials.gd")
var prior_provenance:Dictionary={}

func retire():
	super.retire();prior_provenance.clear()

func _scope(v)->bool:
	if not OS.has_feature("web") or OS.get_cmdline_user_args()!=PackedStringArray(["--vc-four-startup-memory-probe"]) or not DuelScope.active_view(v) or v.get_tree().current_scene!=v:return false
	if not v.r293_duel_woodland._r455_web_duel(v) or v.r_native_duel_save_mode():return false
	var start:Dictionary=v.last_start
	if not start.get("entry",false) or not start.get("rebuild",false) or not start.get("bound_controller",false) or not start.get("view_scope",false) or not start.get("no_legacy_save_button",false):return false
	var k=v.duel_detailed_keep
	if not k._full(v) or not k._active() or not k.full_aux_complete or k.model_id!=v.sim.get_instance_id() or k.actual_roles!=k.EXPECTED or not is_instance_valid(k.original) or not is_instance_valid(k.donor) or k.donor.scene_file_path!=k.Asset:return false
	if k.old_triangles!=8570 or k.original.mesh!=k.original_mesh or k.original.mesh.get_surface_count()!=23 or k.old_bounds.position.distance_to(R78.OLD_BOUNDS.position)>.0001 or k.old_bounds.size.distance_to(R78.OLD_BOUNDS.size)>.0001 or not k.original.global_transform.is_equal_approx(k.original_pose) or k.original.layers!=0 or k.original.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or _direction(v,k)==Vector3.ZERO:return false
	if v.camera.is_position_behind(k.original.global_position) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(k.original.global_position)):return false
	var mask:Array=v.sim.civic_keep_footprint(v.seat)
	var exact:Array=v.sim.map.area(v.sim.players[v.seat].keep,4)
	return not v.sim.map.hex and v.sim.map.keep_radius==4 and exact.size()==81 and mask.size()==81 and exact.all(func(c):return c in mask and v.visible_now(c) and v.sim._visible(v.seat,c))

func _duel_sources(v)->Dictionary:
	var k=v.duel_detailed_keep
	var roof=v.duel_product_materials.duel_roof
	var result={"dressed_diff":k.dressed_textures.get("diff"),"dressed_normal":k.full_aux.get("dressed_normal"),"dressed_arm":k.full_aux.get("dressed_arm"),"roof_diff":roof.roof_textures.get("roof_diff"),"roof_normal":roof.roof_textures.get("roof_normal"),"roof_arm":roof.roof_textures.get("roof_arm")}
	var pins={"dressed_diff":k.DRESSED.diff,"dressed_normal":k.FULL_AUX.dressed_normal,"dressed_arm":k.FULL_AUX.dressed_arm,"roof_diff":RoofSource.ROOF_PINS.roof_diff,"roof_normal":RoofSource.ROOF_PINS.roof_normal,"roof_arm":RoofSource.ROOF_PINS.roof_arm}
	for key:String in result:
		var t:Texture2D=result[key]
		if t==null or t.get_size()!=Vector2(2048,2048) or not t.resource_name.contains(pins[key].sha):return {}
	return result

func current(v)->bool:
	if not is_instance_valid(visual) or not _scope(v):return false
	var k=v.duel_detailed_keep
	if model_id!=v.sim.get_instance_id() or visual.get_parent()!=k.original or visual.mesh!=Gateway.mesh or not visual.is_visible_in_tree() or not visual.global_transform.is_equal_approx(mesh_pose) or not visual.transform.is_equal_approx(Transform3D(Basis.from_scale(Vector3.ONE*SCALE),Vector3.ZERO)) or visual.layers!=k.original_layers or visual.cast_shadow!=k.original_shadow or rows.size()!=8 or mats.size()!=12 or prior_provenance.get("actual_visible_detail",false)!=true:return false
	for row:Dictionary in rows:
		var n:MeshInstance3D=row.node
		if not is_instance_valid(n) or n.mesh!=row.mesh or n.layers!=0 or n.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or not n.global_transform.is_equal_approx(row.pose):return false
	var source:Dictionary=_duel_sources(v)
	if source.size()!=6:return false
	for i:int in mats.size():
		if visual.get_active_material(i)!=mats[i]:return false
		var role:String=visual.mesh.surface_get_material(i).resource_name
		if role in R15.STONE_ROLES:
			var mat:=mats[i] as StandardMaterial3D
			if mat==null or mat.albedo_texture!=source.dressed_diff or mat.normal_texture!=source.dressed_normal or mat.ao_texture!=source.dressed_arm or mat.roughness_texture!=mat.ao_texture or not mat.normal_enabled or not mat.ao_enabled or not mat.uv1_world_triplanar:return false
		elif role=="Roof_Slate":
			var roof:=mats[i] as ShaderMaterial
			if roof==null or roof.shader!=R15.SlateDensity or roof.get_shader_parameter("slate_diff")!=source.roof_diff or roof.get_shader_parameter("slate_normal")!=source.roof_normal or roof.get_shader_parameter("slate_arm")!=source.roof_arm:return false
		elif role=="Banner_Red":
			if mats[i]!=banner or banner.albedo_texture!=null or banner.albedo_color!=v.TEAMS[v.sim.players[v.seat].team]:return false
	return true

# Do not invoke inherited four-specific scheduler on any Duel route.
func tick(_v)->bool:return false

func tick_duel(v,busy:bool)->bool:
	if is_instance_valid(visual):
		if not current(v):retire()
		return false
	if busy or not failure.is_empty() or not _scope(v) or v.sim.ticks<40 or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.pending.is_empty() or not v.touch.positions.is_empty():return false
	var frame:int=Engine.get_process_frames()
	if frame%2!=0 or frame==last_work_frame or frame==v.r293_duel_woodland.forest_work_frame:return false
	var k=v.duel_detailed_keep
	var roof=v.duel_product_materials.duel_roof
	# The already completed R83 masonry source is shared exactly; only
	# missing original slate maps use the existing R67/R351 cache.
	for key:String in ["roof_diff","roof_normal","roof_arm"]:
		if roof.roof_textures.has(key):
			var actual:Texture2D=roof.roof_textures[key]
			if actual==null or actual.get_size()!=Vector2(2048,2048) or not actual.resource_name.contains(RoofSource.ROOF_PINS[key].sha):return _hold("exact shared Duel slate source held "+key)
			continue
		last_work_frame=frame
		if not roof._roof_load(key):return _hold("exact original Duel slate source held "+key)
		return true
	last_work_frame=frame
	var source:Dictionary=_duel_sources(v)
	if source.size()!=6:return _hold("exact original Duel masonry/slate source caches held")
	if not Gateway.prepare() or Gateway.mesh==null or not _qualify(v,k,Gateway.mesh):return _hold("authentic V16 81-cell continuous Duel square fit held "+Gateway.reason)
	var old_nodes:Array=k.donor.find_children("*","MeshInstance3D",true,false)
	if old_nodes.size()!=8:return _hold("exact prior eight Duel donor parts unavailable")
	for n:MeshInstance3D in old_nodes:
		if n.layers==0 or not n.is_visible_in_tree():return _hold("prior Duel donor not rendered")
	prior_provenance=k.receipt(v)
	if prior_provenance.get("actual_visible_detail",false)!=true or prior_provenance.get("source_triangles",0)!=15600 or prior_provenance.get("old_query_triangles",0)!=8570 or prior_provenance.get("original_query_retained",false)!=true or prior_provenance.get("original_2k_aux_current",false)!=true:return _hold("exact current prior Duel art/source receipt held")
	stone=StandardMaterial3D.new();stone.albedo_texture=source.dressed_diff;stone.normal_texture=source.dressed_normal;stone.ao_texture=source.dressed_arm;stone.roughness_texture=stone.ao_texture
	slate={"roof_diff":source.roof_diff,"roof_normal":source.roof_normal,"roof_arm":source.roof_arm}
	visual=MeshInstance3D.new();visual.name="R459AuthenticDuelGatecourt";visual.hide();visual.mesh=Gateway.mesh
	k.original.add_child(visual);visual.transform=Transform3D(Basis.from_scale(Vector3.ONE*SCALE),Vector3.ZERO);visual.layers=k.original_layers;visual.cast_shadow=k.original_shadow
	for i:int in visual.mesh.get_surface_count():
		var base:=visual.mesh.surface_get_material(i) as StandardMaterial3D
		var chosen:Material=base
		if base.resource_name in R15.STONE_ROLES:chosen=finish._stone_material(base,stone)
		elif base.resource_name=="Roof_Slate":chosen=finish._calibrated_roof(visual.mesh,i,slate)
		elif base.resource_name=="Banner_Red":
			if base.albedo_texture!=null:return _hold("exact untextured Duel team banner held")
			banner=base.duplicate() as StandardMaterial3D
			if banner==null:return _hold("Duel team banner clone held")
			banner.albedo_color=v.TEAMS[v.sim.players[v.seat].team];chosen=banner
		if chosen==null:return _hold("authentic Duel role material held "+base.resource_name)
		visual.set_surface_override_material(i,chosen);mats.append(chosen)
		if visual.get_active_material(i)!=chosen:return _hold("actual Duel V16 material assignment held")
	mesh_pose=visual.global_transform
	for n:MeshInstance3D in old_nodes:
		rows.append({"node":n,"mesh":n.mesh,"pose":n.global_transform,"layers":n.layers,"shadow":n.cast_shadow})
		n.layers=0;n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	model_id=v.sim.get_instance_id();visual.show()
	if not current(v):return _hold("actual same Duel square query or materials held")
	return true

func receipt(v)->Dictionary:
	var ok:bool=current(v)
	return {"schema":"vc-r459-private-duel-authentic-gatecourt/1","actual_visible_composition":ok,"actual_source_v16_gatecourt":ok,"actual_triangles":R15.TOTAL if ok else 0,"actual_surfaces":12 if ok else 0,"actual_role_counts":source_roles.duplicate() if ok else {},"actual_uniform_scale":SCALE if ok else 0.,"actual_local_bounds_size":[4.496,3.28,3.444] if ok else [],"actual_unique_projected_vertex_checks":tested_vertices if ok else 0,"actual_square_projection":source_hull.duplicate() if ok else {},"actual_original_query_triangles":8570 if ok else 0,"actual_original_query_retained":ok,"actual_original_donor_8_render_layers_retired":ok,"actual_shared_original_2k_masonry":[2048,2048,2048] if ok else [],"actual_shared_original_2k_slate":[2048,2048,2048] if ok else [],"actual_slate_density_calibrated":ok,"actual_own_team_banner":ok,"actual_old_curtain_and_query_unchanged":ok,"retained_inactive_prior_duel_source_provenance":prior_provenance.duplicate(true) if ok else {},"native_geometry_or_economy_changed":false,"source_error":failure,"actual_raster_verified":false,"phone_verified":false}
