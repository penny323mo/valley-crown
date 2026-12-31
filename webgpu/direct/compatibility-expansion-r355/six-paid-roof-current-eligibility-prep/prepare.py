from pathlib import Path
import hashlib,json,difflib
W=Path(__file__).resolve().parent.parent; D=Path(__file__).resolve().parent
base=W/'vc-r346-integrated-private-source/project/frontier_r341_six_house_thatch.gd'
actual=W/'vc-r346-six-live-house-roof-browser-proof/receipt.json'
S=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert S(actual)=='33064b8d280e546d39ccbee43e18d7a23504ac94842c7d1c580fa775ea4375cf'
r=json.loads(actual.read_text()); assert r['actual_gameplay_house_completed_pass'] and not r['actual_roof_binding_bracket_qualified']
snapshots={}
for name in ('actual_native_house_builder_work_finished','actual_later_art_before','actual_later_art_after'):
 q=r['receipts'][name]; x=q['n']['r301_native_hud']['r341_native_house_thatch']; assert x['actual_scope'] and not x['actual_current_errors'] and not x['actual_current_own_visible_roofs'] and x['source_error']==''
 snapshots[name]={'native_tick':q['n']['tick'],'roof_receipt':x}
s=base.read_text(); assert s.count('func receipt(v)->Dictionary:')==1
helper='''# R355 bounded current-observation, not an eligibility exception. No
# texture loads, no archive hash repeated, no candidate/cache mutation;
# hidden/non-owned sites are never inspected. The unchanged R341/R82
# binder remains the sole authority for actual roof art admission.
func _r355_site_current(v,id:int)->Dictionary:
	if id<0 or id>=v.sim.sites.size():return {}
	var site:Dictionary=v.sim.sites[id]
	if site.owner!=v.seat or site.kind!="housing" or not v.visible_now(site.pos) or not v.sim._visible(v.seat,site.pos):return {}
	var row:Dictionary={"site":id,"actual_done":site.done,"actual_hp":site.hp,"actual_ruined":site.get("ruined",false),"actual_owner":site.owner,"actual_team":v.sim.players[site.owner].team,"actual_center_current_visible":true,"actual_native_r95_visuals":v.r95_realm_visuals(),"actual_native_stronghold_dev":v.stronghold_dev}
	if not site.done or site.hp<=0. or site.get("ruined",false):
		row["first_gate"]="incomplete_dead_or_ruined";return row
	var cells:Array=v.sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
	var current_count:int=0
	for cell in cells:
		if v.visible_now(cell) and v.sim._visible(v.seat,cell):current_count+=1
	row["actual_footprint_count"]=cells.size();row["actual_current_visible_footprint_count"]=current_count
	if cells.is_empty() or current_count!=cells.size():
		row["first_gate"]="incomplete_current_footprint_visibility";return row
	# Only examine model identity after the full existing fog gate.
	if not v.facilities.has(id):
		row["first_gate"]="no_mounted_facility";return row
	var h:Node3D=v.facilities[id].get("model") as Node3D
	if not is_instance_valid(h):
		row["first_gate"]="no_valid_facility_model";return row
	row["actual_model_name"]=String(h.name);row["actual_model_scene"]=h.scene_file_path;row["actual_model_is_direct_world_child"]=h.get_parent()==v.world;row["actual_model_visible"]=h.is_visible_in_tree()
	if h.get_parent()!=v.world or not h.is_visible_in_tree():
		row["first_gate"]="wrong_parent_or_hidden_model";return row
	if v.sim.players[site.owner].team!=0:
		row["first_gate"]="not_warden_team";return row
	var body:=h.get_node_or_null("StrongholdHouseBody") as Node3D
	if body==null:
		row["first_gate"]="missing_authored_house_body";return row
	var bs:Vector3=body.global_transform.basis.get_scale()
	row["actual_body_scene"]=body.scene_file_path;row["expected_body_scene"]=Architecture.R109_HOUSE_SOURCE
	row["actual_body_visible"]=body.is_visible_in_tree();row["actual_body_scale"]=[bs.x,bs.y,bs.z];row["expected_body_scale"]=[.2688,.2688,.2688]
	row["actual_cached_original_source_state"]=arch.r109_house_source_state
	if body.scene_file_path!=Architecture.R109_HOUSE_SOURCE:
		row["first_gate"]="wrong_authored_house_scene";return row
	if not body.is_visible_in_tree() or not bs.is_equal_approx(Vector3.ONE*.2688):
		row["first_gate"]="hidden_body_or_world_fit_mismatch";return row
	if arch.r109_house_source_state!=1:
		row["first_gate"]="original_source_failed_authentication" if arch.r109_house_source_state<0 else "original_source_authentication_not_yet_observed";return row
	if v.camera.is_position_behind(h.global_position) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(h.global_position)):
		row["first_gate"]="facility_not_onscreen";return row
	var p:Dictionary=Architecture.R109_HOUSE_ROLES[ROLE_KEY]
	var n:=body.get_node_or_null(NodePath(p.node)) as MeshInstance3D
	if n==null:
		row["first_gate"]="missing_expected_roof_node";return row
	row["actual_roof_node_path"]=String(body.get_path_to(n));row["actual_roof_visible"]=n.is_visible_in_tree();row["actual_roof_layers"]=n.layers;row["actual_roof_shadow_setting"]=int(n.cast_shadow)
	if not n.is_visible_in_tree() or n.layers==0 or n.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY or n.mesh==null:
		row["first_gate"]="roof_not_current_renderable_mesh";return row
	row["actual_mesh_class"]=n.mesh.get_class();row["actual_mesh_source"]=n.mesh.resource_path;row["expected_mesh_source"]=p.mesh_path;row["actual_surface_count"]=n.mesh.get_surface_count()
	if n.mesh.resource_path!=p.mesh_path or n.mesh.get_surface_count()!=1:
		row["first_gate"]="roof_mesh_identity_or_surface_mismatch";return row
	# Exact scoped known 284-triangle original, never enumerate arbitrary
	# fallback primitive arrays. Observe the current active slot itself.
	row["actual_source_triangles"]=arch._triangles(n.mesh,0)
	if row["actual_source_triangles"]!=p.triangles:
		row["first_gate"]="roof_triangle_mismatch";return row
	var material:Material=n.get_active_material(0)
	row["actual_active_material_class"]=material.get_class() if material!=null else ""
	row["actual_active_material_source"]=material.resource_path if material!=null else ""
	row["actual_active_material_role"]=material.resource_name if material!=null else ""
	row["expected_material_source"]=p.material_path
	var old:=material as StandardMaterial3D
	if old==null:
		row["first_gate"]="active_material_not_standard";return row
	var tex:Texture2D=old.albedo_texture;var normal:Texture2D=old.normal_texture;var arm:Texture2D=old.roughness_texture
	row["actual_albedo_source"]=tex.resource_path if tex!=null else "";row["actual_albedo_pixels"]=[tex.get_width(),tex.get_height()] if tex!=null else []
	row["actual_normal_source"]=normal.resource_path if normal!=null else "";row["actual_normal_pixels"]=[normal.get_width(),normal.get_height()] if normal!=null else []
	row["actual_roughness_source"]=arm.resource_path if arm!=null else "";row["actual_roughness_pixels"]=[arm.get_width(),arm.get_height()] if arm!=null else []
	row["actual_uv1_triplanar"]=old.uv1_triplanar;row["actual_uv1_scale"]=[old.uv1_scale.x,old.uv1_scale.y,old.uv1_scale.z];row["actual_normal_enabled"]=old.normal_enabled
	row["actual_original_body_mesh_membership"]=not h.has_meta("town_body_meshes") or n in h.get_meta("town_body_meshes")
	if arch.bound.has(id):
		row["first_gate"]="binding_exists_current_receipt_still_required";return row
	if old.resource_path!=p.material_path or old.resource_name!=p.role or tex==null or tex.resource_path!=p.albedo_path or tex.get_size()!=Vector2(128,128) or arm==null or arm.resource_path!=p.old_arm_path or arm.get_size()!=Vector2(32,32) or old.uv1_triplanar or not old.uv1_scale.is_equal_approx(Vector3.ONE) or old.normal_enabled or normal!=null:
		row["first_gate"]="original_active_material_mismatch";return row
	if not row["actual_original_body_mesh_membership"]:
		row["first_gate"]="original_body_mesh_membership_mismatch";return row
	var repeats:float=arch._r93_uv_repeats(n,0);row["actual_native_uv_repeats"]=repeats
	if not is_finite(repeats) or absf(repeats-float(p.repeat))>.07 or repeats<=0.:
		row["first_gate"]="original_uv_repeat_mismatch";return row
	var proposed:float=float(p.target)/repeats
	row["actual_proposed_existing_uv_scale"]=proposed
	if not is_finite(proposed) or proposed<.9 or proposed>1.2:
		row["first_gate"]="original_uv_scale_out_of_scope";return row
	row["first_gate"]="existing_identity_qualified_not_actual_binding"
	return row

func _r355_current_diagnostic(v)->Dictionary:
	if not _scope(v):return {}
	var frame:int=Engine.get_process_frames()
	var rows:Array=[];var scanned:int=0
	if v.selected_facility>=0:
		var selected_row:Dictionary=_r355_site_current(v,v.selected_facility)
		if not selected_row.is_empty():rows.append(selected_row)
	# Bounded native current model scan, no ID-array allocation, no new
	# visibility and no sim writes. Actual selected facility has priority.
	for id:int in v.facilities:
		if rows.size()>=2 or scanned>=64:break
		scanned+=1
		if id==v.selected_facility:continue
		var row:Dictionary=_r355_site_current(v,id)
		if not row.is_empty():rows.append(row)
	var texture_rows:Dictionary={}
	for key:String in MAP_KEYS:
		texture_rows[key]={"actual_loaded":arch.textures.has(key),"actual_failed":arch.failed.get(key,"")}
	return {"schema":"vc-r355-current-visible-owned-house-eligibility-diagnostic/1","actual_observation_only":true,"actual_max_rows":2,"actual_facility_scan_cap":64,"actual_facilities_scanned":scanned,"actual_scan_cap_reached":scanned>=64,"actual_rows":rows,"actual_ready_now":_ready_now(v),"actual_match_paused":v.match_paused,"actual_orientation_suspended":v.orientation_suspended,"actual_debrief_open":v.debrief!=null,"actual_menu_open":v.match_menu_open(),"actual_expanded_map_open":v.expanded_map_open(),"actual_pending_empty":v.pending.is_empty(),"actual_touch_empty":v.touch.positions.is_empty(),"actual_tick":v.sim.ticks,"actual_frame":frame,"actual_last_roof_work_frame":last_frame,"actual_next_probe_tick":next_probe,"actual_arch_model_matches":arch.model_id==v.sim.get_instance_id(),"actual_frame_conflict_keep":v.r142_keep.r296_frame==frame,"actual_frame_conflict_woodland":v.r293_woodland.forest_work_frame==frame,"actual_frame_conflict_worker":v.r316_worker.r316_last_frame==frame,"actual_cached_map_entries":texture_rows,"actual_raster_verified":false,"phone_verified":false,"actual_game_authority_changed":false}

'''
new=s.replace('func receipt(v)->Dictionary:',helper+'func receipt(v)->Dictionary:')
needle='"source_error":reason,"geometry_query_authority_changed":false'
assert new.count(needle)==1
new=new.replace(needle,'"source_error":reason,"r355_current_eligibility_diagnostic":_r355_current_diagnostic(v),"geometry_query_authority_changed":false')
assert new[:s.index('func receipt(v)->Dictionary:')]==s[:s.index('func receipt(v)->Dictionary:')]
assert new.endswith(s[s.index('func receipt(v)->Dictionary:'):].replace(needle,'"source_error":reason,"r355_current_eligibility_diagnostic":_r355_current_diagnostic(v),"geometry_query_authority_changed":false'))
p=D/'frontier_r341_six_house_thatch.gd';p.write_text(new)
patch=D/'frontier_r341_six_house_thatch.gd.patch';patch.write_text(''.join(difflib.unified_diff(s.splitlines(True),new.splitlines(True),fromfile='a/frontier_r341_six_house_thatch.gd',tofile='b/frontier_r341_six_house_thatch.gd')))
receipt={'schema':'vc-r355-source-only-native-current-paid-house-roof-diagnostic/1','actual_r346_browser_receipt_sha256':S(actual),'actual_completed_site':r['actual_completed_site_event_time'],'actual_three_current_native_roof_observations':snapshots,'actual_prior_roof_art_hold':r['actual_roof_art_hold'],'cause_unproven':'Original current full footprint, holder/scene signature, physical fit, original source authentication, active material identity, or readiness/frame gate may reject. Existing actual receipt has empty roof rows/errors; no exact rejected gate disclosed. Do not guess.','actual_source_exact_packed_authored_house_scene_sha256':'fc8f0ca643739df53fa870f1ea8c6e630d7a688bf9dc7bfade6603472bb5813e','actual_source_changed_single_existing_path':'frontier_r341_six_house_thatch.gd','source_before_sha256':S(base),'source_after_sha256':S(p),'patch_sha256':S(patch),'strict_existing_binder_unchanged':True,'actual_same_scope_and_material_acceptance_unchanged':True,'diagnostic_max_two_center_visible_owned_house_rows':True,'diagnostic_max_native_facility_scan_count':64,'materials_and_mesh_only_after_original_full_footprint_fog_gate':True,'actual_archive_hash_not_repeated':True,'actual_diagnostic_read_only_not_binding_claim':True,'new_uid':False,'new_binary':False,'actual_engine_or_import':False,'actual_runtime':False,'actual_raster':False,'phone_verified':False}
(D/'source-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,sort_keys=True,indent=2)+'\n');print(S(D/'source-receipt.json'))
