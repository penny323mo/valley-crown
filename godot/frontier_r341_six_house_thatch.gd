extends RefCounted
## Exact current completed own Warden housing materials, native six R102/R218.
## Existing R82 proved source admission, physical tile scale and override
## machinery; never replace the donor mesh or touch its authoritative query.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Architecture=preload("res://frontier_r82_native_architecture.gd")
const ROLE_KEY="timber-frame-house/body_thatch#0"
const MAP_KEYS:Array[String]=["thatch_diff","thatch_normal","thatch_arm"]
var arch=Architecture.new()
var last_frame:int=-1
var next_probe:int=0
var reason:=""
var error_by_site:Dictionary={}

func _scope(v)->bool:
	return Scope.active_view(v)

func _ready_now(v)->bool:
	return _scope(v) and not v.match_paused and not v.orientation_suspended and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and v.sim.winner<0 and v.pending.is_empty() and v.touch.positions.is_empty() and v.sim.ticks>=40

func _reset()->void:
	arch.reset();last_frame=-1;next_probe=0;reason="";error_by_site.clear()

func _candidate(v,id:int,h:Node3D)->Dictionary:
	# Reuse exact full paid-house source, full visibility, ownership and
	# authentic R109 .2688 world-fit admission. Only the original roof
	# slot is staged; non-roof slots need not be upgraded simultaneously.
	if v.sim.sites[id].kind!="housing":return {}
	var p:Dictionary=Architecture.R109_HOUSE_ROLES[ROLE_KEY]
	var body:=h.get_node_or_null("StrongholdHouseBody") as Node3D
	if body==null or body.scene_file_path!=Architecture.R109_HOUSE_SOURCE:return {}
	var n:=body.get_node_or_null(NodePath(p.node)) as MeshInstance3D
	if n==null or not n.is_visible_in_tree() or n.layers==0 or n.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY or n.mesh==null or n.mesh.resource_path!=p.mesh_path or n.mesh.get_surface_count()!=1 or arch._triangles(n.mesh,0)!=p.triangles:return {}
	var old:=n.get_active_material(0) as StandardMaterial3D
	if old==null or old.resource_path!=p.material_path or old.resource_name!=p.role or old.albedo_texture==null or old.albedo_texture.resource_path!=p.albedo_path or old.albedo_texture.get_size()!=Vector2(128,128) or old.roughness_texture==null or old.roughness_texture.resource_path!=p.old_arm_path or old.roughness_texture.get_size()!=Vector2(32,32) or old.uv1_triplanar or not old.uv1_scale.is_equal_approx(Vector3.ONE) or old.normal_enabled or old.normal_texture!=null:return {}
	if h.has_meta("town_body_meshes") and n not in h.get_meta("town_body_meshes"):return {}
	var repeat:float=arch._r93_uv_repeats(n,0)
	if absf(repeat-float(p.repeat))>.07:return {}
	var scale:float=float(p.target)/repeat
	if not is_finite(scale) or scale<.9 or scale>1.2:return {}
	return {"mesh":n,"slot":0,"role":p.role,"band":p.band,"triangles":p.triangles,"old":old,"old_size":p.old_size,"old_override":n.get_surface_override_material(0),"old_mesh":n.mesh,"old_transform":n.transform,"r109_house_uv_before":repeat,"r109_house_uv_scale":scale,"r109_house_target":p.target,"r109_house_source_node":p.node,"world_pose":n.global_transform,"layers":n.layers,"shadow":n.cast_shadow}

# Reuse the original source caches owned by the 6P keep and construction.
# No new texture files, no altered footprint, no replacement query shape.
const Civic=preload("res://frontier_r102_private_civic_precinct.gd")
const Timber=preload("res://frontier_r351_six_keep_materials.gd")
const BANDS=["thatch","daub","dressed","timber"]
func _exact(t:Texture2D,pin:Dictionary)->bool:
	return t!=null and t.get_size()==Vector2(pin.size,pin.size) and t.resource_name.contains(pin.sha)
func _pin(band:String,role:String)->Dictionary:
	if band=="daub":return Civic.PINS[band+"_"+role]
	if band=="dressed" and role!="diff":return Architecture.R198_CASTLE_MAP_PINS["r198_dressed_"+role]
	if band=="timber" and role!="diff":return Timber.FULL_WOOD_AUX["wood_"+role]
	return Architecture.PINS[band+"_"+role]

func _stage_map(v,band:String,role:String,frame:int)->bool:
	var key:String=band+"_"+role
	var pin:Dictionary=_pin(band,role)
	var tex:Texture2D
	if band=="daub":
		var owner=v.r356_daub
		if not owner.new_assets.has(key):
			if owner.last_frame==frame:return true
			owner.last_frame=frame
			if not owner._load_one(key):return false
		tex=owner.new_assets.get(key)
	elif band=="dressed":
		var owner=v.r142_keep.r296_ashlar
		var shared:String=key if role=="diff" else "r198_"+key
		if not owner.textures.has(shared) and not owner._texture(shared):return false
		tex=owner.textures.get(shared)
	elif band=="timber":
		var owner=v.r142_keep.r351_materials
		var shared:String="wood_color" if role=="diff" else "wood_"+role
		if owner.pins.is_empty() and not owner._initial_pins():return false
		if not owner.textures.has(shared):
			owner.last_frame=frame
			if not owner._load(shared):return false
		tex=owner.textures.get(shared)
	else:
		if not arch._texture(key):return false
		tex=arch.textures.get(key)
	if not _exact(tex,pin):return false
	arch.textures[key]=tex
	return true

func tick(v)->void:
	if not _scope(v):
		if arch.model_id!=0:_reset()
		return
	if arch.model_id!=v.sim.get_instance_id():
		_reset();arch.model_id=v.sim.get_instance_id()
	# Retire offscreen, invisible or unavailable paid art; do not alter its model.
	for id:int in arch.bound.keys():
		var holder:Node3D=arch._eligible(v,id,true)
		if holder!=null:continue
		for row:Dictionary in arch.bound[id]:
			if is_instance_valid(row.mesh) and row.mesh.mesh==row.old_mesh and row.mesh.get_active_material(row.slot)==row.material:
				row.mesh.set_surface_override_material(row.slot,row.old_override)
		arch.bound.erase(id)
	if not _ready_now(v) or v.sim.ticks<next_probe:return
	var frame:int=Engine.get_process_frames()
	if frame==last_frame:return
	if v.r142_keep.r296_frame==frame or v.r293_woodland.forest_work_frame==frame or v.r316_worker.r316_last_frame==frame or v.r356_last_frame==frame:return
	for id:int in v.facilities:
		if id<0 or id>=v.sim.sites.size() or v.sim.sites[id].kind!="housing" or arch.bound.has(id) or error_by_site.has(id):continue
		var h:Node3D=arch._eligible(v,id)
		if h==null:continue
		var rows:Array=arch._r109_house_candidate(h)
		if rows.size()!=8:
			error_by_site[id]="exact current original eight authored house surfaces held";continue
		last_frame=frame
		for band:String in BANDS:
			for role:String in ["diff","normal","arm"]:
				var key:String=band+"_"+role
				if arch.textures.has(key):continue
				if not _stage_map(v,band,role,frame):
					reason="exact original paid facade map held "+key
					error_by_site[id]=reason
				return
		for row:Dictionary in rows:
			row.world_pose=row.mesh.global_transform;row.layers=row.mesh.layers;row.shadow=row.mesh.cast_shadow
		if not arch._apply(id,rows):error_by_site[id]="exact complete house assignment held";return
		for row:Dictionary in rows:
			var n:MeshInstance3D=row.mesh
			if n.global_transform!=row.world_pose or n.layers!=row.layers or n.cast_shadow!=row.shadow:
				for rollback:Dictionary in rows:rollback.mesh.set_surface_override_material(rollback.slot,rollback.old_override)
				arch.bound.erase(id);error_by_site[id]="unchanged pose/layers/shadow guard";return
		return
	next_probe=v.sim.ticks+10

# R355 bounded current-observation, not an eligibility exception. No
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

func receipt(v)->Dictionary:
	var rows:Array=[]
	var current_errors:Array=[]
	var facades:Array=[]
	if _scope(v) and arch.model_id==v.sim.get_instance_id():
		for id in arch.bound:
			if arch._eligible(v,int(id))==null:continue
			var band_rows:Array=arch.bound[id]
			if band_rows.size()!=8:continue
			var r:Dictionary=band_rows[0];var n:MeshInstance3D=r.mesh
			if not is_instance_valid(n) or n.mesh!=r.old_mesh or n.transform!=r.old_transform or n.global_transform!=r.world_pose or n.layers!=r.layers or n.cast_shadow!=r.shadow or not n.is_visible_in_tree() or n.get_active_material(0)!=r.material:continue
			var m:StandardMaterial3D=r.material
			if not MAP_KEYS.all(func(k):return arch.textures.has(k)):continue
			if m.albedo_texture!=arch.textures.thatch_diff or m.normal_texture!=arch.textures.thatch_normal or m.roughness_texture!=arch.textures.thatch_arm or m.ao_texture!=arch.textures.thatch_arm or not m.normal_enabled or not m.ao_enabled or not is_equal_approx(m.normal_scale,.65) or not m.uv1_scale.is_equal_approx(Vector3(r.r109_house_uv_scale,r.r109_house_uv_scale,1.)):continue
			if m.albedo_texture.get_size()!=Vector2(2048,2048) or m.normal_texture.get_size()!=Vector2(2048,2048) or m.roughness_texture.get_size()!=Vector2(2048,2048):continue
			rows.append({"actual_site":id,"actual_role":r.role,"actual_source_triangles":r.triangles,"actual_previous_pixels":[128,0,32],"actual_original_2k_pixels":[2048,2048,2048],"actual_original_sha256":[Architecture.PINS.thatch_diff.sha,Architecture.PINS.thatch_normal.sha,Architecture.PINS.thatch_arm.sha],"actual_native_repeats_before":r.r109_house_uv_before,"actual_native_repeats_after":r.r109_house_uv_before*r.r109_house_uv_scale,"actual_physical_tile_m":.54,"actual_normal_scale":m.normal_scale,"actual_same_mesh_pose_layers_shadow":true})
		for id in arch.bound:
			if arch._eligible(v,int(id))==null:continue
			var actual:Array=[]
			for r:Dictionary in arch.bound[id]:
				var n:MeshInstance3D=r.mesh;var m:StandardMaterial3D=r.material
				if not is_instance_valid(n) or n.mesh!=r.old_mesh or n.global_transform!=r.world_pose or n.layers!=r.layers or n.cast_shadow!=r.shadow or n.get_active_material(r.slot)!=m:continue
				var pins:Array=[];var pixels:Array=[]
				for role:String in ["diff","normal","arm"]:
					var tex:Texture2D=m.albedo_texture if role=="diff" else m.normal_texture if role=="normal" else m.ao_texture
					var p:Dictionary=_pin(r.band,role)
					if not _exact(tex,p):break
					pins.append(p.sha);pixels.append(p.size)
				if pins.size()==3 and m.roughness_texture==m.ao_texture:
					actual.append({"role":r.role,"triangles":r.triangles,"band":r.band,"source_pixels":pixels,"sha256":pins,"original_geometry_pose_layers_shadows":true})
			if actual.size()==8:facades.append({"site":id,"rows":actual,"total_triangles":2006})
		for id in error_by_site:
			if arch._eligible(v,int(id))!=null:current_errors.append({"site":id,"reason":error_by_site[id]})
	return {"schema":"vc-r341-six-current-paid-house-roof/1","actual_scope":_scope(v),"actual_current_own_visible_roofs":rows,"actual_current_errors":current_errors,"actual_current_full_paid_houses":facades,"source_error":reason,"r355_current_eligibility_diagnostic":_r355_current_diagnostic(v),"geometry_query_authority_changed":false,"actual_raster_verified":false,"phone_verified":false}
