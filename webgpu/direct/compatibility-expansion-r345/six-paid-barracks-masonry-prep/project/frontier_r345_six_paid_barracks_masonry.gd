extends RefCounted
## Exact native six R218 authored paid drill-hall body and portal.
## Borrow the already-authenticated original photographic 2K map objects
## from the native keep. No new textures, geometry, IO, cell or game rules.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Architecture=preload("res://frontier_r82_native_architecture.gd")
const Compact=preload("res://frontier_compact_production_architecture.gd")
const Portal=preload("res://frontier_r184_native_barracks_portal.gd")
const Keep=preload("res://frontier_r78_native_detailed_keep.gd")
const HD=preload("res://frontier_r70_native_four_hd.gd")
const BODY_COUNTS={"Stone":592,"Stone_Trim":408}
const BANDS=["stone","dressed"]
const TRIANGLES=3252
var arch=Architecture.new()
var portal=Portal.new()
var model_id:int=0
var last_frame:int=-1
var next_probe:int=0
var bound:Dictionary={}
var held:Dictionary={}
var reason:="not_attempted"

func _scope(v)->bool:
	return Scope.active_view(v) and v.sim.r218_identity() and "--r126-native-quality-private" in OS.get_cmdline_user_args()

func _restore(id:int)->void:
	for row:Dictionary in bound[id]:
		var n:MeshInstance3D=row.mesh
		if is_instance_valid(n) and n.mesh==row.original_mesh and n.get_active_material(row.slot)==row.material:
			n.set_surface_override_material(row.slot,row.old_override)
	bound.erase(id)

func reset()->void:
	for id:int in bound.keys():_restore(id)
	held.clear();reason="not_attempted";model_id=0;last_frame=-1;next_probe=0

func _map_matches(t:Texture2D,sha:String)->bool:
	return t!=null and t.get_size()==Vector2(2048,2048) and t.resource_name.contains(sha)

func _maps(v)->Dictionary:
	# R142/R263 and R296 perform the only original file authentication,
	# decode and upload. The six paid hall merely reuses those objects.
	var k=v.r142_keep
	if not k.r263_committed:return {}
	var maps:Dictionary={"stone":[v.r70_native_hd.textures.get("fort_wall_diff"),k.r263_textures.get("normal"),k.r263_textures.get("arm")],"dressed":[k.r296_ashlar.textures.get("dressed_diff"),k.r296_ashlar.textures.get("r198_dressed_normal"),k.r296_ashlar.textures.get("r198_dressed_arm")]}
	var shas:Dictionary=_shas()
	for band:String in BANDS:
		for role:int in 3:
			if not _map_matches(maps[band][role],shas[band][role]):return {}
	return maps

func _shas()->Dictionary:
	return {"stone":[HD.PINS.fort_wall_diff.sha,Keep.R263_MAPS.normal.sha,Keep.R263_MAPS.arm.sha],"dressed":[Architecture.PINS.dressed_diff.sha,Architecture.R198_CASTLE_MAP_PINS.r198_dressed_normal.sha,Architecture.R198_CASTLE_MAP_PINS.r198_dressed_arm.sha]}

func _holder(v,id:int,onscreen:bool=true)->Node3D:
	if id<0 or id>=v.sim.sites.size() or not v.facilities.has(id):return null
	var s:Dictionary=v.sim.sites[id]
	if s.kind!="barracks" or s.owner!=v.seat or v.sim.players[s.owner].team!=0 or s.get("legacy_pad",false):return null
	var h:Node3D=arch._eligible(v,id,onscreen)
	if h==null or h.name!=Compact.NODE_NAME or h==v.facilities[id].foundation or not h.global_position.is_equal_approx(v.where(s.pos)):return null
	return h

func _snapshot(n:MeshInstance3D,slot:int,role:String,band:String,triangles:int,is_portal:bool)->Dictionary:
	return {"mesh":n,"slot":slot,"role":role,"band":band,"triangles":triangles,"portal":is_portal,"old":n.get_active_material(slot),"old_override":n.get_surface_override_material(slot),"original_mesh":n.mesh,"local_pose":n.transform,"world_pose":n.global_transform,"layers":n.layers,"shadow":n.cast_shadow}

func _candidate(v,h:Node3D)->Array:
	var n:=h.get_node_or_null("AuthenticStoneDrillHall") as MeshInstance3D
	# Access only the already-used exact imported factory mesh cache.
	var source_key:String=Compact.SRC+"barracks.glb"+"Tithe_Barn"
	if n==null or not n.is_visible_in_tree() or n.get_parent()!=h or n.mesh==null or n.mesh!=Compact.original.get(source_key) or n.mesh.get_surface_count()!=6:return []
	var rows:Array=[]
	var seen:Dictionary={}
	for slot:int in n.mesh.get_surface_count():
		var src:=n.mesh.surface_get_material(slot) as StandardMaterial3D
		if src==null or not BODY_COUNTS.has(src.resource_name):continue
		var role:String=src.resource_name
		var band:String="stone" if role=="Stone" else "dressed"
		var old:=n.get_active_material(slot) as StandardMaterial3D
		if seen.has(role) or old==null or old.resource_name!=role or not arch._old_exact(src,old,band) or old.roughness_texture.get_size()!=Vector2(512,512) or arch._triangles(n.mesh,slot)!=BODY_COUNTS[role]:return []
		seen[role]=true
		rows.append(_snapshot(n,slot,role,band,BODY_COUNTS[role],false))
	if seen.size()!=2:return []
	# Same exact three borrowed portal model roles and source triangle
	# partitions as R184. Admission checks only, not its 4P scheduler.
	var entry:Array=portal._candidate(v,h)
	if entry.size()!=6:return []
	for r:Dictionary in entry:
		rows.append(_snapshot(r.node,r.slot,r.role,r.band,r.triangles,true))
	var total:int=0
	for r:Dictionary in rows:
		var node:MeshInstance3D=r.mesh
		if node.layers==0 or node.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:return []
		total+=int(r.triangles)
	return rows if rows.size()==8 and total==TRIANGLES else []

func _material(row:Dictionary,maps:Dictionary)->StandardMaterial3D:
	var old:StandardMaterial3D=row.old
	var m:=old.duplicate() as StandardMaterial3D
	if m==null:return null
	var t:Array=maps[row.band]
	m.albedo_texture=t[0];m.normal_texture=t[1];m.roughness_texture=t[2];m.ao_texture=t[2]
	m.normal_enabled=true;m.ao_enabled=true
	m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN;m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	m.metallic=0.;m.metallic_texture=null;m.roughness=1.
	# Match already-qualified R82 broad native world tile and 2m trim
	# plus R184 physically sampled portal. Keep original tint/UV array.
	m.uv1_scale=Vector3.ONE*(Portal.WALL_REPEAT if row.band=="stone" else Portal.DRESSED_REPEAT) if row.portal else (old.uv1_scale if row.band=="stone" else Vector3.ONE*.50)
	if row.portal:
		m.uv1_triplanar_sharpness=5.;m.ao_light_affect=.35;m.metallic_specular=.08
	m.normal_scale=(.48 if row.band=="stone" else .34) if row.portal else .40
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m

func _same(row:Dictionary,maps:Dictionary)->bool:
	var n:MeshInstance3D=row.mesh
	var m:StandardMaterial3D=row.material
	if not is_instance_valid(n) or n.mesh!=row.original_mesh or not n.transform.is_equal_approx(row.local_pose) or not n.global_transform.is_equal_approx(row.world_pose) or n.layers!=row.layers or n.cast_shadow!=row.shadow or n.get_active_material(row.slot)!=m:return false
	var t:Array=maps[row.band]
	return m.albedo_texture==t[0] and m.normal_texture==t[1] and m.roughness_texture==t[2] and m.ao_texture==t[2] and m.normal_enabled and m.ao_enabled and m.uv1_triplanar and m.uv1_world_triplanar and m.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN and m.ao_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_RED

func _assign(id:int,rows:Array,maps:Dictionary)->bool:
	for row:Dictionary in rows:
		row["material"]=_material(row,maps)
		if row.material==null:return false
	for row:Dictionary in rows:row.mesh.set_surface_override_material(row.slot,row.material)
	for row:Dictionary in rows:
		if not _same(row,maps):
			for prior:Dictionary in rows:prior.mesh.set_surface_override_material(prior.slot,prior.old_override)
			return false
	bound[id]=rows
	return true

func tick(v)->void:
	if not _scope(v):
		if model_id!=0:reset()
		return
	if model_id!=v.sim.get_instance_id():
		reset();model_id=v.sim.get_instance_id()
	if v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or v.sim.winner>=0 or not v.pending.is_empty() or not v.touch.positions.is_empty() or v.sim.ticks<40:return
	var frame:int=Engine.get_process_frames()
	if frame==last_frame or v.r142_keep.r296_frame==frame or v.r293_woodland.forest_work_frame==frame or v.r316_worker.r316_last_frame==frame or (v.r341_house_thatch!=null and v.r341_house_thatch.last_frame==frame):return
	if v.sim.ticks<next_probe:return
	var maps:Dictionary=_maps(v)
	if maps.is_empty():
		reason="waiting for already-authenticated six keep 2K masonry objects"
		next_probe=v.sim.ticks+10;return
	reason=""
	for id:int in bound.keys():
		var same:bool=true
		for row:Dictionary in bound[id]:
			if not _same(row,maps):same=false;break
		if not same:
			_restore(id)
			held[id]="previous original paid hall instance changed"
	# At most one finished current paid site, no texture allocation or
	# source scans in a native input value path. Already-bound sites stay.
	for id:int in v.facilities:
		if bound.has(id) or held.has(id):continue
		var h:Node3D=_holder(v,id)
		if h==null:continue
		var rows:Array=_candidate(v,h)
		last_frame=frame
		if rows.is_empty():
			held[id]="exact imported body/portal roles or prior 512 materials held"
			return
		if not _assign(id,rows,maps):held[id]="atomic authored native 2K assignment held"
		return
	next_probe=v.sim.ticks+10

func receipt(v)->Dictionary:
	var ready:bool=_scope(v) and model_id==v.sim.get_instance_id()
	var actual:Array=[]
	var errors:Array=[]
	if ready:
		var maps:Dictionary=_maps(v)
		if not maps.is_empty():
			for id:int in bound:
				if _holder(v,id)==null:continue
				var rows:Array=bound[id]
				if rows.size()!=8 or not rows.all(func(r):return _same(r,maps) and r.mesh.is_visible_in_tree()):continue
				var roles:Array=[]
				for r:Dictionary in rows:
					roles.append({"node":String(r.mesh.name),"slot":r.slot,"role":r.role,"triangles":r.triangles,"band":r.band,"previous_pixels":[512,512,512],"original_pixels":[2048,2048,2048],"same_mesh_pose_layers_shadow":true})
				actual.append({"site":id,"actual_native_current_paid_roles":roles,"source_triangles":TRIANGLES})
		for id:int in held:
			if _holder(v,id)!=null:errors.append({"site":id,"reason":held[id]})
	return {"schema":"vc-r345-six-native-paid-barracks-original-masonry/1","actual_scope":ready,"current_bound_halls":actual,"current_held_sites":errors,"source_sha256":_shas() if not actual.is_empty() else {},"reason":reason,"new_texture_upload_count":0,"geometry_query_authority_changed":false,"actual_raster_verified":false,"phone_verified":false}
