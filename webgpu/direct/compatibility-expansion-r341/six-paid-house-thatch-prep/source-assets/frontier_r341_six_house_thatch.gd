extends RefCounted
## Exact current completed own Warden housing roof, native six R218 only.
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
	return Scope.active_view(v) and v.sim.r218_identity() and "--r126-native-quality-private" in OS.get_cmdline_user_args()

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

func tick(v)->void:
	if not _scope(v):
		if arch.model_id!=0:_reset()
		return
	if arch.model_id!=v.sim.get_instance_id():
		_reset();arch.model_id=v.sim.get_instance_id()
	if not _ready_now(v) or v.sim.ticks<next_probe:return
	var frame:int=Engine.get_process_frames()
	if frame==last_frame:return
	# Deferred after native input publication. Never co-schedule a
	# decode/upload with a known existing six visual operation.
	if v.r142_keep.r296_frame==frame or v.r293_woodland.forest_work_frame==frame or v.r316_worker.r316_last_frame==frame:return
	for id:int in v.facilities:
		if id<0 or id>=v.sim.sites.size() or v.sim.sites[id].kind!="housing" or arch.bound.has(id) or error_by_site.has(id):continue
		var h:Node3D=arch._eligible(v,id)
		if h==null:continue
		var row:Dictionary=_candidate(v,id,h)
		if row.is_empty():
			error_by_site[id]="exact current original roof/source identity held"
			continue
		last_frame=frame
		if not arch._band_ready("thatch"):
			if not arch._load_one("thatch"):
				reason="exact R110 original photographic source held"
				error_by_site[id]=reason
			return
		# Existing R82 _apply binds all 3 true 2K maps atomically to
		# the exact existing one roof. Its R109 branch retains authored
		# UVs with .54m tile repeat, normal scale .65 and ARM channels.
		if not arch._apply(id,[row]):
			error_by_site[id]="actual roof assignment held"
			return
		var n:MeshInstance3D=row.mesh
		if n.global_transform!=row.world_pose or n.layers!=row.layers or n.cast_shadow!=row.shadow:
			n.set_surface_override_material(0,row.old_override);arch.bound.erase(id)
			error_by_site[id]="actual original pose/layers/shadow held"
		return
	next_probe=v.sim.ticks+10

func receipt(v)->Dictionary:
	var rows:Array=[]
	var current_errors:Array=[]
	if _scope(v) and arch.model_id==v.sim.get_instance_id():
		for id in arch.bound:
			if arch._eligible(v,int(id))==null:continue
			var band_rows:Array=arch.bound[id]
			if band_rows.size()!=1:continue
			var r:Dictionary=band_rows[0];var n:MeshInstance3D=r.mesh
			if not is_instance_valid(n) or n.mesh!=r.old_mesh or n.transform!=r.old_transform or n.global_transform!=r.world_pose or n.layers!=r.layers or n.cast_shadow!=r.shadow or not n.is_visible_in_tree() or n.get_active_material(0)!=r.material:continue
			var m:StandardMaterial3D=r.material
			if not MAP_KEYS.all(func(k):return arch.textures.has(k)):continue
			if m.albedo_texture!=arch.textures.thatch_diff or m.normal_texture!=arch.textures.thatch_normal or m.roughness_texture!=arch.textures.thatch_arm or m.ao_texture!=arch.textures.thatch_arm or not m.normal_enabled or not m.ao_enabled or not is_equal_approx(m.normal_scale,.65) or not m.uv1_scale.is_equal_approx(Vector3(r.r109_house_uv_scale,r.r109_house_uv_scale,1.)):continue
			if m.albedo_texture.get_size()!=Vector2(2048,2048) or m.normal_texture.get_size()!=Vector2(2048,2048) or m.roughness_texture.get_size()!=Vector2(2048,2048):continue
			rows.append({"actual_site":id,"actual_role":r.role,"actual_source_triangles":r.triangles,"actual_previous_pixels":[128,0,32],"actual_original_2k_pixels":[2048,2048,2048],"actual_original_sha256":[Architecture.PINS.thatch_diff.sha,Architecture.PINS.thatch_normal.sha,Architecture.PINS.thatch_arm.sha],"actual_native_repeats_before":r.r109_house_uv_before,"actual_native_repeats_after":r.r109_house_uv_before*r.r109_house_uv_scale,"actual_physical_tile_m":.54,"actual_normal_scale":m.normal_scale,"actual_same_mesh_pose_layers_shadow":true})
		for id in error_by_site:
			if arch._eligible(v,int(id))!=null:current_errors.append({"site":id,"reason":error_by_site[id]})
	return {"schema":"vc-r341-six-current-paid-house-roof/1","actual_scope":_scope(v),"actual_current_own_visible_roofs":rows,"actual_current_errors":current_errors,"source_error":reason,"geometry_query_authority_changed":false,"actual_raster_verified":false,"phone_verified":false}
