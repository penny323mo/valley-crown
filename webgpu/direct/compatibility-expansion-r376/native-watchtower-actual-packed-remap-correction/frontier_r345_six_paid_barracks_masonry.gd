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
const Lookout=preload("res://frontier_realm_lookout.gd")
const BODY_COUNTS={"Stone":592,"Stone_Trim":408}
const BANDS=["stone","dressed"]
const TRIANGLES=3252
# R366: same licensed Tithe Barn pitched roof & doors. Authenticate the
# already loaded R360 keep original photo objects, not a second upload.
const FINISH_PINS={
	"slate":["5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4","4ff2618aa5f2eac52f728b8b4f7e715d87c410719effc66eb6f528378ef9f49e","2696f42f9d3d021ce32fa7999bbb0b1e33dab673a5df2a334214526d1d456193"],
	"timber":["90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413","499b784619a59b140155120a51e3b9ac24a88d8cc15fa186706b521f39f61a56","73732e3f545e7a3f1daf25b741a1262ce7d69f9326a87addb87b7f578bbb1bf2"]}
# Source GLB triangles, density from original UV/world areas at .145 × 1.10.
const FINISH_ROLES={"Tile_Red":{"band":"slate","triangles":62,"base_density":3.48505,"target_density":.55},"Door_Wood":{"band":"timber","triangles":202,"base_density":4.46950,"target_density":1.59}}
var arch=Architecture.new()
var portal=Portal.new()
var model_id:int=0
var last_frame:int=-1
var next_probe:int=0
var bound:Dictionary={}
var held:Dictionary={}
var reason:="not_attempted"
var finish_bound:Dictionary={}
var finish_held:Dictionary={}
var finish_reason:="not_attempted"
var finish_next_probe:int=0

func _scope(v)->bool:
	return Scope.active_view(v) and v.sim.r218_identity() and "--r126-native-quality-private" in OS.get_cmdline_user_args()

func _restore(id:int)->void:
	for row:Dictionary in bound[id]:
		var n:MeshInstance3D=row.mesh
		if is_instance_valid(n) and n.mesh==row.original_mesh and n.get_active_material(row.slot)==row.material:
			n.set_surface_override_material(row.slot,row.old_override)
	bound.erase(id)

func reset()->void:
	for id:int in finish_bound.keys():_finish_restore(id)
	finish_held.clear();finish_reason="not_attempted";finish_next_probe=0
	_r375_tower_reset()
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

# No source decode, upload, model replacement or duplicate render mesh.
func _finish_maps(v)->Dictionary:
	var owner=v.r142_keep.r351_materials
	if owner==null:return {}
	var roof:Dictionary=owner.roof_textures
	var wood:Dictionary=owner.textures
	var maps:Dictionary={"slate":[roof.get("roof_diff"),roof.get("roof_normal"),roof.get("roof_arm")],"timber":[wood.get("wood_color"),wood.get("wood_normal"),wood.get("wood_arm")]}
	for band:String in maps:
		for i:int in 3:
			if not _map_matches(maps[band][i],FINISH_PINS[band][i]):return {}
	return maps

func _finish_restore(id:int)->void:
	for row:Dictionary in finish_bound[id]:
		var n:MeshInstance3D=row.mesh
		if is_instance_valid(n) and n.mesh==row.original_mesh and n.get_active_material(row.slot)==row.material:
			n.set_surface_override_material(row.slot,row.old_override)
	finish_bound.erase(id)

func _finish_candidate(v,h:Node3D)->Array:
	var n:=h.get_node_or_null("AuthenticStoneDrillHall") as MeshInstance3D
	var key:String=Compact.SRC+"barracks.glb"+"Tithe_Barn"
	if n==null or n.get_parent()!=h or not n.is_visible_in_tree() or n.layers==0 or n.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY or n.mesh==null or n.mesh!=Compact.original.get(key) or n.mesh.get_surface_count()!=6:return []
	var sc:Vector3=n.global_transform.basis.get_scale()
	# Both exact compact factory fits are legitimate: hierarchical 1.10
	# and its explicitly allowed fallback .145m when the footprint holds.
	var hierarchy:float=float(h.get_meta("compact_architecture_hierarchy_scale",1.))
	if not (is_equal_approx(hierarchy,1.) or is_equal_approx(hierarchy,1.10)) or not sc.is_equal_approx(Vector3.ONE*.145*hierarchy):return []
	var rows:Array=[]
	var seen:Dictionary={}
	for slot:int in n.mesh.get_surface_count():
		var src:=n.mesh.surface_get_material(slot) as StandardMaterial3D
		if src==null or not FINISH_ROLES.has(src.resource_name):continue
		var role:String=src.resource_name
		var pin:Dictionary=FINISH_ROLES[role]
		var old:=n.get_active_material(slot) as StandardMaterial3D
		if seen.has(role) or old==null or old.resource_name!=role or old.uv1_triplanar or not arch._old_exact(src,old,"roof" if role=="Tile_Red" else "timber") or arch._triangles(n.mesh,slot)!=pin.triangles:return []
		var roof_frequency:float=float(h.get_meta("compact_architecture_roof_frequency",0.))
		if role=="Tile_Red" and not is_equal_approx(roof_frequency,.30):return []
		var expected_scale:Vector3=Vector3(.30,.30,1.) if role=="Tile_Red" else Vector3.ONE
		if not old.uv1_scale.is_equal_approx(expected_scale):return []
		var density:float=arch._r93_uv_repeats(n,slot)
		if not is_finite(density) or absf(density-float(pin.base_density)*1.10/hierarchy)>.04:return []
		var row:=_snapshot(n,slot,role,pin.band,pin.triangles,false)
		row["original_density"]=density;row["target_density"]=pin.target_density
		rows.append(row);seen[role]=true
	return rows if seen.size()==2 else []

func _finish_make(row:Dictionary,maps:Dictionary)->StandardMaterial3D:
	var old:StandardMaterial3D=row.old
	var m:=old.duplicate() as StandardMaterial3D
	if m==null:return null
	var t:Array=maps[row.band]
	m.albedo_texture=t[0];m.normal_texture=t[1];m.roughness_texture=t[2];m.ao_texture=t[2]
	m.normal_enabled=true;m.ao_enabled=true
	m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN;m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	m.metallic=0.;m.metallic_texture=null;m.roughness=1.
	var frequency:float=float(row.target_density)/float(row.original_density)
	m.uv1_scale=Vector3(frequency,frequency,1.)
	m.normal_scale=.48 if row.band=="slate" else .35
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m

func _finish_same(row:Dictionary,maps:Dictionary)->bool:
	var n:MeshInstance3D=row.mesh
	var m:StandardMaterial3D=row.material
	if not is_instance_valid(n) or n.mesh!=row.original_mesh or not n.transform.is_equal_approx(row.local_pose) or not n.global_transform.is_equal_approx(row.world_pose) or n.layers!=row.layers or n.cast_shadow!=row.shadow or n.get_active_material(row.slot)!=m:return false
	var t:Array=maps[row.band]
	var frequency:float=float(row.target_density)/float(row.original_density)
	return m.albedo_texture==t[0] and m.normal_texture==t[1] and m.roughness_texture==t[2] and m.ao_texture==t[2] and m.normal_enabled and m.ao_enabled and not m.uv1_triplanar and m.uv1_scale.is_equal_approx(Vector3(frequency,frequency,1.)) and m.albedo_color==row.old.albedo_color and m.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN and m.ao_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_RED

func _finish_tick(v,frame:int)->void:
	if v.sim.ticks<finish_next_probe:return
	finish_next_probe=v.sim.ticks+10
	var maps:Dictionary=_finish_maps(v)
	if maps.is_empty():
		finish_reason="waiting for both authenticated original 2K slate and timber trios"
		return
	finish_reason=""
	for id:int in finish_bound.keys():
		var h:Node3D=_holder(v,id,false)
		if h==null:
			# Site may be temporarily hidden by fog; retain exact material
			# until still-present owned model is again eligible.
			if not v.facilities.has(id) or not is_instance_valid(finish_bound[id][0].mesh):
				_finish_restore(id)
			continue
		if not finish_bound[id].all(func(row):return _finish_same(row,maps)):
			_finish_restore(id);finish_held[id]="native roof or door changed; restored previous material"
	# Independent from masonry: one current completed own paid hall maximum
	# this frame, with original compact source identity and exact footprint.
	for id:int in v.facilities:
		if finish_bound.has(id) or finish_held.has(id):continue
		var h:Node3D=_holder(v,id)
		if h==null:continue
		last_frame=frame
		var rows:Array=_finish_candidate(v,h)
		if rows.is_empty():
			finish_held[id]="exact original roof/door role, UV density or prior 512 donor held"
			return
		for row:Dictionary in rows:
			row["material"]=_finish_make(row,maps)
			if row.material==null:finish_held[id]="original 2K preparation held";return
		for row:Dictionary in rows:row.mesh.set_surface_override_material(row.slot,row.material)
		if not rows.all(func(row):return _finish_same(row,maps)):
			for row:Dictionary in rows:row.mesh.set_surface_override_material(row.slot,row.old_override)
			finish_held[id]="atomic original 2K roof/door assignment held"
			return
		finish_bound[id]=rows
		return

func _finish_receipt(v)->Dictionary:
	var actual:Array=[]
	var errors:Array=[]
	var maps:Dictionary=_finish_maps(v) if _scope(v) and model_id==v.sim.get_instance_id() else {}
	if not maps.is_empty():
		for id:int in finish_bound:
			if _holder(v,id)==null:continue
			var rows:Array=finish_bound[id]
			if rows.size()!=2 or not rows.all(func(row):return _finish_same(row,maps) and row.mesh.is_visible_in_tree()):continue
			var roles:Array=[]
			for row:Dictionary in rows:
				roles.append({"role":row.role,"triangles":row.triangles,"prior_color_normal_pixels":[512,512],"current_original_color_normal_arm_pixels":[2048,2048,2048],"actual_source_sha256":FINISH_PINS[row.band],"source_uv_repeats_per_world_metre":row.original_density,"target_repeats_per_world_metre":row.target_density,"same_mesh_pose_layers_shadow":true})
			actual.append({"site":id,"roles":roles,"triangles":264})
	if _scope(v):
		for id:int in finish_held:
			if _holder(v,id)!=null:errors.append({"site":id,"reason":finish_held[id]})
	return {"schema":"vc-r366-six-paid-barracks-original-roof-door/1","actual_current_bound_halls":actual,"current_held_sites":errors,"reason":finish_reason,"new_texture_uploads":0,"collision_gameplay_authority_changed":false,"full_hall_2k_claim":false,"actual_raster_verified":false,"phone_verified":false}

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
	_finish_tick(v,frame)
	if last_frame!=frame:_r375_tower_tick(v,frame,maps)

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
	return {"schema":"vc-r345-six-native-paid-barracks-original-masonry/1","actual_scope":ready,"current_bound_halls":actual,"current_held_sites":errors,"r366_original_roof_door":_finish_receipt(v),"r375_native_watchtower_roles":_r375_tower_receipt(v),"source_sha256":_shas() if not actual.is_empty() else {},"reason":reason,"new_texture_upload_count":0,"geometry_query_authority_changed":false,"actual_raster_verified":false,"phone_verified":false}

# R375 distinct native six own paid lookout role material upgrade. The
# existing licensed source, exact ten retained mesh surfaces and segment
# hit geometry remain untouched. Reuse authenticated live keep originals.
const R375_LOOKOUT_PINS={
	"res://art/settlement/realm-lookout.glb":"7a7d769a37b253cdcb9639bbaf894e9ec8cc9075c50f468c98e65781307a0e46",
	"res://art/settlement/realm-lookout.glb.import":"12ede61c1d9774e531f78861d8884539eb4a7df64320735fc2085f52027169bd",
	"res://.godot/imported/realm-lookout.glb-284a4075250fe657a8323d6d3c63cd57.scn":"add1ad134eed46672ac68601f87fd6fed75a51233b2bfc53fac5856877f8298c"}
const R375_LOOKOUT_PARTITION={"Masonry":44,"Timber":954,"Boards":290,"Planks_Floor":44,"Roof_Team":16,"Team_Blue":32,"Gold":180,"Iron":144,"Fire":68,"Coal":132}
# Authored UV/world area of exact GLB at native .296 uniform fit. Keep UVs;
# adjust sampling repeat only so whole original 2K wood/stone stays readable.
const R375_LOOKOUT_ROLES={
	"Masonry":["stone",1.285956,.68,"masonry",false],
	"Timber":["timber",3.585453,1.59,"oak",true],
	"Boards":["timber",2.396509,1.59,"boards",true],
	"Planks_Floor":["timber",2.400099,1.59,"boards",true],
	"Roof_Team":["slate",1.948777,.55,"teamroof",true]}
const R375_LOOKOUT_MAP_ROOT="res://art/settlement/realm-lookout_"
var r375_tower_rows:Dictionary={}
var r375_tower_holds:Dictionary={}
var r375_tower_auth:int=0
var r375_tower_reason:="not_attempted"
var r375_tower_next_probe:int=0

func _r375_tower_restore(id:int):
	for r:Dictionary in r375_tower_rows[id]:
		var n:MeshInstance3D=r.mesh
		if is_instance_valid(n) and n.mesh==r.original_mesh and n.get_active_material(r.slot)==r.material:n.set_surface_override_material(r.slot,r.old_override)
	r375_tower_rows.erase(id)

func _r375_tower_reset():
	for id:int in r375_tower_rows.keys():_r375_tower_restore(id)
	r375_tower_holds.clear();r375_tower_auth=0;r375_tower_reason="not_attempted";r375_tower_next_probe=0

func _r375_tower_source()->bool:
	if r375_tower_auth!=0:return r375_tower_auth==1
	var required:Array=[Lookout.FILE] if not OS.has_feature("web") else [Lookout.FILE+".import","res://.godot/imported/realm-lookout.glb-284a4075250fe657a8323d6d3c63cd57.scn"]
	for key:String in required:
		if not FileAccess.file_exists(key) or FileAccess.get_sha256(key)!=R375_LOOKOUT_PINS[key]:r375_tower_auth=-1;return false
	r375_tower_auth=1;return true

func _r375_tower_holder(v,id:int,onscreen:bool=true)->MeshInstance3D:
	if id<0 or id>=v.sim.sites.size() or not v.facilities.has(id):return null
	var site:Dictionary=v.sim.sites[id]
	if not v.sim.watchtower_enabled() or site.kind!="watchtower" or site.owner!=v.seat or v.sim.players[site.owner].team!=0 or not site.done or site.hp<=0. or site.get("ruined",false) or site.get("legacy_pad",false):return null
	var footprint:Array=v.sim.site_footprint(site.kind,site.pos,false)
	if footprint.is_empty() or not footprint.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c)):return null
	var h:Node3D=v.facilities[id].model
	if not is_instance_valid(h) or h.get_parent()!=v.world or not h.is_visible_in_tree() or not h.global_position.is_equal_approx(v.where(site.pos)):return null
	var n:=Lookout.mesh_node(h)
	if not is_instance_valid(n) or n.get_parent()!=h or not n.is_visible_in_tree() or n.layers==0 or n.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY or n.mesh==null or n.mesh!=Lookout.retained or n.mesh.get_surface_count()!=10 or not n.global_transform.basis.get_scale().is_equal_approx(Vector3.ONE*Lookout.SCALE) or not is_equal_approx(n.position.y,-Lookout.BASE_Y*Lookout.SCALE):return null
	if onscreen and (v.camera.is_position_behind(h.global_position) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(h.global_position))):return null
	return n

func _r375_tower_texture_is(t:Texture2D,path:String)->bool:
	if t==null or t.get_size()!=Vector2(512,512):return false
	var actual:String=Lookout.texture_source(t)
	return actual==path or (actual.begins_with("res://.godot/imported/"+path.get_file()+"-") and actual.ends_with(".ctex"))

func _r375_tower_candidate(n:MeshInstance3D)->Array:
	if not _r375_tower_source() or Lookout.material_names.size()!=10 or Lookout.surface_faces.size()!=10:return []
	var rows:Array=[];var seen:Dictionary={};var total:int=0
	for i:int in n.mesh.get_surface_count():
		var src:=n.mesh.surface_get_material(i) as StandardMaterial3D
		var old:=n.get_active_material(i) as StandardMaterial3D
		if src==null or old==null or old!=Lookout.finish_cache.get("0:"+str(i)) or n.get_surface_override_material(i)!=old:return []
		var role:String=src.resource_name
		if role!=Lookout.material_names[i] or old.resource_name!=role or not R375_LOOKOUT_PARTITION.has(role) or seen.has(role):return []
		var triangles:int=int(R375_LOOKOUT_PARTITION[role])
		if arch._triangles(n.mesh,i)!=triangles or Lookout.surface_faces[i].faces.size()!=triangles*3:return []
		seen[role]=true;total+=triangles
		if not R375_LOOKOUT_ROLES.has(role):continue
		var pin:Array=R375_LOOKOUT_ROLES[role]
		if old.uv1_triplanar or not old.uv1_scale.is_equal_approx(Vector3.ONE) or not old.uv1_offset.is_equal_approx(Vector3.ZERO):return []
		var color_path:String=R375_LOOKOUT_MAP_ROOT+pin[3]+".jpg"
		var normal_path:String=R375_LOOKOUT_MAP_ROOT+pin[3]+"_normal.jpg"
		if not _r375_tower_texture_is(src.albedo_texture,color_path):return []
		if bool(pin[4]):
			if not src.normal_enabled or not _r375_tower_texture_is(src.normal_texture,normal_path):return []
		elif src.normal_texture!=null or src.normal_enabled:return []
		if role=="Roof_Team":
			if not _r375_tower_texture_is(old.albedo_texture,Lookout.SLATE) or not _r375_tower_texture_is(old.normal_texture,Lookout.SLATE_NORMAL) or not old.normal_enabled:return []
		else:
			if old.albedo_texture!=src.albedo_texture or old.normal_texture!=src.normal_texture or old.normal_enabled!=src.normal_enabled:return []
		var density:float=arch._r93_uv_repeats(n,i)
		if not is_finite(density) or absf(density-float(pin[1]))>.045:return []
		var row:=_snapshot(n,i,role,String(pin[0]),triangles,false)
		row["original_density"]=density;row["target_density"]=float(pin[2]);row["old_normal_pixels"]=512 if old.normal_enabled and old.normal_texture!=null else 0
		rows.append(row)
	return rows if rows.size()==5 and seen.size()==10 and total==1904 else []

func _r375_tower_same(row:Dictionary,maps:Dictionary)->bool:
	if not _finish_same(row,maps):return false
	# Preserve old authored faction/wood-floor tint and untextured geometry;
	# only the admitted five original role materials take this override.
	var mat:StandardMaterial3D=row.material
	return mat.albedo_color==row.old.albedo_color and mat.cull_mode==row.old.cull_mode and mat.transparency==row.old.transparency

func _r375_tower_tick(v,frame:int,stone_maps:Dictionary):
	if v.sim.ticks<r375_tower_next_probe:return
	r375_tower_next_probe=v.sim.ticks+10
	var maps:Dictionary=_finish_maps(v)
	if maps.is_empty() or not stone_maps.has("stone"):
		r375_tower_reason="waiting for original current 2K slate, timber and fort masonry textures";return
	maps["stone"]=stone_maps.stone
	r375_tower_reason=""
	for id:int in r375_tower_rows.keys():
		var visible_body:=_r375_tower_holder(v,id,false)
		if visible_body==null:
			# Restore the owned old role if any live visibility/ownership gate
			# ceases. No new hidden-state material or visibility change.
			_r375_tower_restore(id);continue
		if not r375_tower_rows[id].all(func(r):return r.mesh==visible_body and _r375_tower_same(r,maps)):
			_r375_tower_restore(id);r375_tower_holds[id]="exact watchtower assignment changed"
	if r375_tower_rows.size()>=2:return
	for id:int in v.facilities:
		if r375_tower_rows.has(id) or r375_tower_holds.has(id):continue
		var n:=_r375_tower_holder(v,id)
		if n==null:continue
		last_frame=frame
		var rows:Array=_r375_tower_candidate(n)
		if rows.is_empty():r375_tower_holds[id]="original 10 licensed lookout roles, old maps or physical UV gate held";return
		for row:Dictionary in rows:
			row["material"]=_finish_make(row,maps)
			if row.material==null:r375_tower_holds[id]="original watchtower 2K material preparation held";return
		for row:Dictionary in rows:row.mesh.set_surface_override_material(row.slot,row.material)
		if not rows.all(func(r):return _r375_tower_same(r,maps)):
			for row:Dictionary in rows:row.mesh.set_surface_override_material(row.slot,row.old_override)
			r375_tower_holds[id]="atomic native watchtower material assignment held";return
		r375_tower_rows[id]=rows
		return

func _r375_tower_receipt(v)->Dictionary:
	var actual:Array=[];var errors:Array=[]
	if _scope(v) and model_id==v.sim.get_instance_id():
		var maps:Dictionary=_finish_maps(v)
		var wall:Dictionary=_maps(v)
		if not maps.is_empty() and wall.has("stone"):
			maps["stone"]=wall.stone
			for id:int in r375_tower_rows:
				var n:=_r375_tower_holder(v,id)
				var rows:Array=r375_tower_rows[id]
				if n==null or rows.size()!=5 or not rows.all(func(r):return r.mesh==n and _r375_tower_same(r,maps)):continue
				var roles:Array=[]
				for r:Dictionary in rows:
					roles.append({"role":r.role,"triangles":r.triangles,"old_color_pixels":512,"old_normal_pixels":r.old_normal_pixels,"actual_color_normal_arm_pixels":[2048,2048,2048],"actual_original_map_sha256":_shas().stone if r.band=="stone" else FINISH_PINS[r.band],"source_uv_repeats_per_metre":r.original_density,"target_repeats_per_metre":r.target_density,"same_native_mesh_pose_layers_shadow":true})
				actual.append({"site":id,"actual_roles":roles,"targeted_triangles":1348,"retained_original_total_triangles":1904,"unchanged_other_triangles":556})
		for id:int in r375_tower_holds:
			if _r375_tower_holder(v,id)!=null:errors.append({"site":id,"reason":r375_tower_holds[id]})
	return {"schema":"vc-r375-six-own-native-watchtower-2k/1","actual_current_watchtowers":actual,"current_held_sites":errors,"source_authorized":r375_tower_auth==1,"reason":r375_tower_reason,"new_texture_uploads":0,"native_gameplay_query_geometry_changed":false,"whole_tower_2k_claim":false,"actual_raster_verified":false,"phone_verified":false}
