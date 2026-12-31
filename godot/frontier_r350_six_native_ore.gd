extends RefCounted
## Exact R218 private and default native R102 six home iron visual: reused publisher-authenticated
## R122/R151 same-Boulder01 photo UVs. Genuine original 2048 diffuse and
## 1024 normal/ARM replace former 512 maps. This is NOT all-2K quality.
## No UV, mesh, position, size, collider, query, stock or gameplay writes.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Photo=preload("res://frontier_realm_photo_ore.gd")
const R122Source=preload("res://frontier_r122_native_ore_detail.gd")
const EXPECTED={2:{"cell":Vector2i(27,-107),"radius":2},3:{"cell":Vector2i(66,-127),"radius":1}}
var loader=R122Source.new()
var bound:Dictionary={}
var model_id:int=0
var last_frame:int=-1
var verified_mesh:Mesh
var reason:="not_attempted"

func _scope(v)->bool:
	if not Scope.active_view(v):return false
	# Default native R102 retains the same two exact owned stock cells,
	# physical masks and original donor poses as the private R218 lane.
	# All current-visible, original-material, ownership, pose and release
	# gates below remain mandatory. Do not open any other Web/legacy route.
	var args:=OS.get_cmdline_user_args()
	if not OS.has_feature("web") and args.is_empty() and v.sim.open_identity==Scope.Model.PARALLEL_MODEL_ID and not v.sim.r218_identity():
		return v.get_tree().current_scene==v
	return v.sim.r218_identity() and "--r126-native-quality-private" in args

func _current(v,c:Vector2i)->bool:
	return v.visible_now(c) and v.sim._visible(v.seat,c)

func _restore(id:int):
	var row:Dictionary=bound[id]
	var n:MeshInstance3D=row.node
	if is_instance_valid(n) and n.mesh==row.mesh and n.material_override==loader.source_material:
		n.material_override=row.old
	bound.erase(id)

func reset():
	for id:int in bound.keys():_restore(id)
	loader.reset();model_id=0;last_frame=-1;verified_mesh=null;reason="not_attempted"

func _original_pose(mesh:Mesh,id:int)->Transform3D:
	# Match the exact original Photo.make transform, without a 4P square
	# visual enlargement or metadata override of the inspection hitbox.
	var box:=mesh.get_aabb()
	var scale_by:=Vector3(1.48,.78,1.39)/box.size
	var basis:=Basis(Vector3.UP,.17+(id%3)*.37)*Basis.from_scale(scale_by)
	var center:=Vector3(box.get_center().x,box.position.y,box.get_center().z)
	return Transform3D(basis,-(basis*center))

func _candidate(v,id:int)->Dictionary:
	if not EXPECTED.has(id) or id<0 or id>=v.sim.stock.size() or id not in v.sim.players[v.seat].stocks or not v.resource_views.has(id):return {}
	var expected:Dictionary=EXPECTED[id]
	var stock:Dictionary=v.sim.stock[id]
	# Validate current sight before actual remaining/ownership values.
	if stock.pos!=expected.cell or not _current(v,stock.pos):return {}
	if stock.id!=id or stock.owner!=v.seat or stock.kind!=2 or stock.left<=0 or stock.source>=0 or stock.has("farm_site") or stock.has("woodlot_site"):return {}
	var mask:Array=v.sim.map.stock_mask.get(stock.pos,[])
	var authored:Array[Vector2i]=v.sim.map.area(stock.pos,int(expected.radius))
	if mask.size()!=(19 if expected.radius==2 else 7) or mask.size()!=authored.size() or not authored.all(func(c):return c in mask):return {}
	for c:Vector2i in mask:
		if not _current(v,c) or int(v.sim.map.stock_cover.get(v.sim.map.index(c),0))!=1:return {}
	var holders:Array=v.resource_views[id]
	if holders.size()!=1:return {}
	var h:=holders[0] as Node3D
	if h==null or h.get_parent()!=v.world or not h.is_visible_in_tree() or not h.position.is_equal_approx(v.where(stock.pos)) or not h.has_meta("realm_stock_photo") or not h.has_meta("realm_stock_original"):return {}
	var n:=h.get_meta("realm_stock_photo") as MeshInstance3D
	var old:=h.get_meta("realm_stock_original") as MeshInstance3D
	if n==null or old==null or n.get_parent()!=h or old.get_parent()!=h or not n.is_visible_in_tree() or old.is_visible_in_tree() or n.name!="PhotogrammetryIronOutcrop" or not n.has_meta("realm_photo_ore") or n.has_meta(R122Source.QUERY_META) or n.mesh==null or n.mesh!=Photo.mesh or n.mesh.get_surface_count()!=1 or n.layers==0 or n.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:return {}
	var source:=n.mesh.surface_get_material(0) as StandardMaterial3D
	if source==null or source.resource_name!="boulder_01" or source.albedo_texture==null or source.albedo_texture.get_size()!=Vector2(512,512) or source.normal_texture==null or source.normal_texture.get_size()!=Vector2(512,512) or source.roughness_texture==null or source.roughness_texture.get_size()!=Vector2(512,512) or source.uv1_triplanar or not source.uv1_scale.is_equal_approx(Vector3.ONE):return {}
	if n.mesh!=verified_mesh:
		var arrays:Array=n.mesh.surface_get_arrays(0)
		if arrays[Mesh.ARRAY_VERTEX].size()!=2520 or arrays[Mesh.ARRAY_INDEX].size()!=6120 or arrays[Mesh.ARRAY_TEX_UV].size()!=2520:return {}
		var box:=n.mesh.get_aabb()
		if not box.position.is_equal_approx(Vector3(-.5581485,0.,-.526)) or not box.size.is_equal_approx(Vector3(1.116297,.5447273,1.052)):return {}
		verified_mesh=n.mesh
	var original:=_original_pose(n.mesh,id)
	if not n.transform.is_equal_approx(original):return {}
	if bound.has(id):
		var row:Dictionary=bound[id]
		if n!=row.node or n.mesh!=row.mesh or n.transform!=row.local_pose or n.global_transform!=row.world_pose or n.layers!=row.layers or n.cast_shadow!=row.shadow or n.material_override!=loader.source_material:return {}
	elif n.material_override!=Photo.finish:return {}
	var center:=h.global_position
	if v.camera.is_position_behind(center):return {}
	var screen:Vector2=v.camera.unproject_position(center+Vector3.UP*.4)
	if not v.get_viewport().get_visible_rect().has_point(screen):return {}
	return {"id":id,"node":n,"holder":h,"fallback":old,"mask":mask.duplicate(),"cell":stock.pos,"rank":screen.distance_to(v.get_viewport().get_visible_rect().get_center())}

func _project(v,n:MeshInstance3D)->Dictionary:
	var rect:=Rect2()
	var box:=n.mesh.get_aabb()
	for i:int in range(8):
		var p:Vector3=n.global_transform*box.get_endpoint(i)
		if v.camera.is_position_behind(p):return {}
		var screen:Vector2=v.camera.unproject_position(p)
		if not screen.is_finite():return {}
		rect=Rect2(screen,Vector2.ZERO) if i==0 else rect.expand(screen)
	if not rect.has_area():return {}
	return {"rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"fully_inside_viewport":v.get_viewport().get_visible_rect().encloses(rect),"projection_space":"actual_native_logical_view_not_raster"}

func tick(v):
	if not _scope(v):
		if model_id!=0:reset()
		return
	if model_id!=v.sim.get_instance_id():
		reset();model_id=v.sim.get_instance_id()
	# Removal only restores this lane's original material, never a pose,
	# hidden resource render or other subsystem's override.
	for id:int in bound.keys():
		if _candidate(v,id).is_empty():_restore(id)
	if reason.begins_with("HOLD"):return
	if v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or v.sim.winner>=0 or not v.pending.is_empty() or not v.touch.positions.is_empty() or v.sim.ticks<40:return
	var frame:int=Engine.get_process_frames()
	if frame==last_frame or v.r142_keep.r296_frame==frame or v.r293_woodland.forest_work_frame==frame or v.r316_worker.r316_last_frame==frame or (v.r341_house_thatch!=null and v.r341_house_thatch.last_frame==frame) or (v.r345_barracks_masonry!=null and v.r345_barracks_masonry.last_frame==frame):return
	# The current default R102 invokes this optional ore stage deferred
	# after the native actor-art stages. Do not share an upload/binding
	# frame with either exact original role stage. Legacy R218 untouched.
	if not v.sim.r218_identity() and ((is_instance_valid(v.r359_spear) and v.r359_spear.r359_last_frame==frame) or (is_instance_valid(v.r366_horse) and v.r366_horse.r366_last_frame==frame) or (is_instance_valid(v.r159_six_archer) and v.r159_six_archer.frame==frame)):return
	var candidates:Array=[]
	for id:int in EXPECTED:
		if bound.has(id):continue
		var row:=_candidate(v,id)
		if not row.is_empty():candidates.append(row)
	if candidates.is_empty():return
	candidates.sort_custom(func(x,y):return x.id<y.id if is_equal_approx(x.rank,y.rank) else x.rank<y.rank)
	# Reuse exact existing pack paths and original pinned byte identities;
	# one decode/mipmap/upload or one material binding per free frame,
	# only after native input/readback and older visual work.
	for role:String in ["diff","normal","arm"]:
		if not loader.textures.has(role):
			last_frame=frame
			if not loader._read(role):
				loader.textures.clear();reason="HOLD original same-donor byte/image gate: "+role
			return
	var material:StandardMaterial3D=loader._material()
	if material==null:reason="HOLD original R151 material constructor";return
	var rec:Dictionary=candidates[0]
	var n:MeshInstance3D=rec.node
	var old:Material=n.material_override
	var local_pose:Transform3D=n.transform
	var world_pose:Transform3D=n.global_transform
	var layers:int=n.layers
	var shadow:int=n.cast_shadow
	var mesh:Mesh=n.mesh
	last_frame=frame
	n.material_override=material
	if n.mesh!=mesh or n.transform!=local_pose or n.global_transform!=world_pose or n.layers!=layers or n.cast_shadow!=shadow or n.material_override!=material:
		n.material_override=old;reason="HOLD material-only native binding postcondition";return
	bound[rec.id]={"node":n,"mesh":mesh,"old":old,"local_pose":local_pose,"world_pose":world_pose,"layers":layers,"shadow":shadow}
	reason=""

func receipt(v)->Dictionary:
	var rows:Array=[]
	if _scope(v) and model_id==v.sim.get_instance_id() and loader.source_material!=null:
		var m:StandardMaterial3D=loader.source_material
		if m.albedo_texture==loader.textures.get("diff") and m.normal_texture==loader.textures.get("normal") and m.ao_texture==loader.textures.get("arm") and m.roughness_texture==loader.textures.get("arm") and m.normal_enabled and m.ao_enabled and not m.uv1_triplanar and m.uv1_scale.is_equal_approx(Photo.finish.uv1_scale) and m.uv1_offset.is_equal_approx(Photo.finish.uv1_offset) and m.albedo_texture.get_size()==Vector2(2048,2048) and m.normal_texture.get_size()==Vector2(1024,1024) and m.ao_texture.get_size()==Vector2(1024,1024):
			for id:int in bound:
				var row:=_candidate(v,id)
				if row.is_empty():continue
				var projected:=_project(v,row.node)
				var cells:Array=[]
				for c:Vector2i in row.mask:cells.append([c.x,c.y])
				rows.append({"actual_own_stock":id,"actual_current_cell":[row.cell.x,row.cell.y],"actual_current_mask":cells,"actual_source_triangles":2040,"actual_original_512_maps":[512,512,512],"actual_original_source_pixels":[2048,1024,1024],"actual_source_pins":R122Source.PINS.duplicate(true),"actual_original_mesh_pose_shadow_layers":true,"actual_original_authored_uvs":true,"actual_native_projection":projected,"actual_original_query_pose_unchanged":not row.node.has_meta(R122Source.QUERY_META),"actual_retained_fog_fallback":is_instance_valid(row.fallback),"actual_native_material_profile":R122Source.R151_MATERIAL_PROFILE,"actual_no_resize":true})
	return {"schema":"vc-r350-six-native-original-ore/1","actual_scope":_scope(v),"actual_model_identity":v.sim.open_identity if _scope(v) else "","actual_current_own_ore":rows,"actual_loaded_maps":loader.textures.size(),"source_error":reason,"all_2k_claim":false,"geometry_query_authority_changed":false,"actual_raster_verified":false,"phone_verified":false}
