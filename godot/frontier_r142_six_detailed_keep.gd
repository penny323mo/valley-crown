extends "res://frontier_r78_native_detailed_keep.gd"
## Exact same actual authored donor and old native query volume. Six hex
## needs a conservative whole-old-volume projected cell test, not the
## prior square-only dense sample. Keep original if any cell is uncertain.
const ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Occupancy=preload("res://frontier_team_role_occupancy.gd")
const Cobble=preload("res://frontier_r106_native_cobblestone.gd")
const Architecture=preload("res://frontier_r82_native_architecture.gd")
const R296Court=preload("res://frontier_r296_six_forecourt.gdshader")
const R306Caps=preload("res://frontier_r306_six_fort_caps.gd")
const R351Materials=preload("res://frontier_r351_six_keep_materials.gd")
const R15Gatecourt=preload("res://frontier_r402_r15_gatecourt.gd")
var r15_gatecourt=R15Gatecourt.new()
var r351_materials=R351Materials.new()
var r306_caps=R306Caps.new()
const R296_PATH_NORMAL={"path":"res://art/native-r82-environment/grass_path_2_nor_gl_2k.jpg.bin","bytes":2506245,"sha":"e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e"}
var r296_view
var r296_frame:int=-1
var r296_cobble=Cobble.new()
var r296_path_normal:Texture2D
var r296_paving:MeshInstance3D
var r296_prev:ShaderMaterial
var r296_material:ShaderMaterial
var r296_mesh:Mesh
var r296_pose:Transform3D
var r296_error:=""
var r347_edge_stage:bool=false
var r347_edge_attempted:bool=false
var r347_edge_reason:="not_attempted"
var r296_ashlar=Architecture.new()
var r296_dressed:Dictionary={}
var r296_dressed_error:=""
var r102_core_owned:=false

func reset():
	r15_gatecourt.reset()
	_r102_restore_core()
	r351_materials.reset()
	r306_caps.reset()
	_r296_restore_court();_r296_restore_dressed()
	r296_ashlar.reset();r296_dressed_error=""
	r296_view=null;r296_frame=-1;r296_cobble.reset();r296_path_normal=null;r296_error=""
	r347_edge_attempted=false;r347_edge_reason="not_attempted"
	super.reset()

# The 389 native title routes are separate identities, not default337 or
# R218. Only the already authenticated own keep's original query volume
# may admit the exact replacement. The live footprint check below remains
# authoritative, including during restored sessions.
func _native_large_keep_scope(v)->bool:
	if OS.has_feature("web") or not ParallelScope.active_view(v) or not v.sim.large_identity() or v.get_tree().current_scene!=v or v.sim.players[v.seat].team!=0:return false
	var router:Node=v.get_node_or_null("/root/R121NativeMatchRouter")
	if router==null:return false
	if v.r_native_large_save_mode():return true
	return router.large_private_native_admitted() and router._exact_view(v,router.LARGE_NATIVE_ROW) and ((router.pending and router.r272_pending_count==router.LARGE_MODE and router.current_count==4 and router.actual_source_view_id!=0) or (not router.pending and router.large_native_mode==router.LARGE_MODE and router.current_count==6))

func bind(v)->bool:
	var large:bool=v.sim.large_identity()
	if large:
		if not _native_large_keep_scope(v):return false
		var ground:Dictionary=v.r142_ground.receipt(v)
		if not ground.get("native_large_original_scan_cartway",false) or FileAccess.get_sha256(Asset)!=AssetSHA:return false
	r296_view=v
	var ok:bool=super.bind(v)
	r296_view=null
	# Initial native ground is already bound at R46 start, so the truly
	# original earth diffuse and normal are immediately available.
	# Do not make first-frame terrain blend wait on stone/cap jobs.
	if ok and not large:_r347_early_court(v)
	return ok

# The already-admitted private R402 game may paint only its actual
# occupied own apron. No other six Web route, data, or admission changes.
# Require the exact earlier ground art proof plus real held/active view.
func _r402_apron_scope(v,held:bool)->bool:
	if not OS.has_feature("web") or not ParallelScope.active_view(v) or v.get_tree().current_scene!=v or v.seat!=0 or v.staff_overview or v.sim.open_identity!=ParallelScope.Model.PARALLEL_MODEL_ID or v.sim.map.mirror_layout_id!=ParallelScope.Geometry.CANDIDATE_ID or v.sim.r218_identity() or not v.r402_web_route_gate_valid(held):return false
	var ground:Dictionary=v.r142_ground.receipt(v)
	if not ground.get("private_r402_original_scan_cartway",false) or not ground.get("actual_same_native_mesh_and_transform",false) or not ground.get("r372_original_fog_textures_preserved",false):return false
	if held:
		var router:Node=v.get_node_or_null("/root/R121NativeMatchRouter")
		if not is_instance_valid(router) or not router.pending or router.current_count!=4 or router.r272_pending_count!=6 or router.r402_fresh_model_proof(v).is_empty():return false
	return true

# Only improve the actual apron, not the donor geometry, walls, trims,
# other six material lanes or query. One later full-PBR upload step at a
# time; the early existing-authored feathered path requires no upload.
func _r402_apron_tick(v)->bool:
	if not _r102_dressed_current_screen(v):
		_r296_restore_court()
		return false
	if not r347_edge_attempted and _r347_early_court(v):return true
	if not r347_edge_stage or not is_instance_valid(r296_paving) or not r296_error.is_empty():return false
	# Keep the already-qualified woodland lane ahead of supplemental 2K
	# cobble uploads and leave at least one real process frame between jobs.
	if not v.r293_woodland.r293_ready or not v.r293_woodland.r338_beech.ready:return false
	var frame:int=Engine.get_process_frames()
	if frame-r296_frame<2 or v.sim.ticks<40 or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.touch.positions.is_empty() or not v.pending.is_empty():return false
	if v.r293_woodland.forest_work_frame==frame or v.r316_worker.r316_last_frame==frame or v.r359_spear.r359_last_frame==frame or v.r366_horse.r366_last_frame==frame or v.r159_six_archer.frame==frame:return false
	if v.r350_six_ore!=null and v.r350_six_ore.last_frame==frame:return false
	return _r296_court_tick(v,frame)

# R402 admits one more exact authored keep material after the completed
# apron and woodland stages, never a different route or replacement mesh.
# Reuse the existing verified 6702-triangle dressed role and source maps.
func _r402_dressed_tick(v)->bool:
	if not _r102_dressed_current_screen(v):
		r15_gatecourt.retire()
		_r296_restore_dressed()
		return false
	if r347_edge_reason!="full_original_cobble_bound" or not is_instance_valid(r296_paving) or r296_paving.material_override!=r296_material:return false
	if not v.r293_woodland.r293_ready or not v.r293_woodland.r338_beech.ready:return false
	var frame:int=Engine.get_process_frames()
	if frame-r296_frame<2 or v.sim.ticks<40 or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.touch.positions.is_empty() or not v.pending.is_empty():return false
	if v.r293_woodland.forest_work_frame==frame or v.r316_worker.r316_last_frame==frame or v.r359_spear.r359_last_frame==frame or v.r366_horse.r366_last_frame==frame or v.r159_six_archer.frame==frame or v.r356_last_frame==frame:return false
	if v.r350_six_ore!=null and v.r350_six_ore.last_frame==frame:return false
	if actual_roles!={"dark_l1":1260,"dressed_l1":6702,"iron_l1":84,"lead_l1":94,"stone_l1":7232,"wood_l1":228}:return false
	if r15_gatecourt.current(v,self):return false
	if _r296_dressed_tick(v,frame):return true
	if r15_gatecourt.tick(v,self):r296_frame=frame;return true
	return false

func _r296_scope(v)->bool:
	return ParallelScope.active_view(v) and v.sim.r218_identity() and _r263_requested()

func _r296_curtain_inside(v,m:MeshInstance3D)->bool:
	var mask:Array=v.sim.civic_keep_footprint(v.seat)
	if mask.size()!=60 or not mask.all(func(c):return _current_cell(v,c)):return false
	var origin:Vector3=v.where(v.sim.players[v.seat].keep)
	var outer:Array=[]
	var shape:=Occupancy.vertices(v.sim.map)
	for c:Vector2i in v.sim.map.area(v.sim.players[v.seat].keep,8):
		if c in mask and _current_cell(v,c):continue
		var q:Vector3=v.where(c)-origin
		var poly:Array[Vector2]=[]
		for corner:Vector2 in shape:poly.append(Vector2(q.x,q.z)+corner)
		var box:=Rect2(poly[0],Vector2.ZERO)
		for point:Vector2 in poly:box=box.expand(point)
		outer.append([poly,box])
	for slot:int in m.mesh.get_surface_count():
		var a:Array=m.mesh.surface_get_arrays(slot)
		var points:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX]
		if ids.is_empty() or ids.size()%3!=0:return false
		for j:int in range(0,ids.size(),3):
			var tri:Array[Vector2]=[]
			for k:int in 3:
				var world:Vector3=m.to_global(points[ids[j+k]])
				var cell:Vector2i=v.cell_at(world)
				if cell not in mask or not _current_cell(v,cell):return false
				var loc:Vector3=world-origin;tri.append(Vector2(loc.x,loc.z))
			var rect:=Rect2(tri[0],Vector2.ZERO).expand(tri[1]).expand(tri[2]).grow(.0001)
			for row:Array in outer:
				if rect.intersects(row[1],true) and Occupancy.convex_overlap(tri,row[0]):return false
	return true
func _current_own_keep(v)->bool:
	if not ParallelScope.active_view(v) or v.seat!=0 or v.staff_overview or not v.sim.map.hex or v.sim.players[v.seat].hp<=0.:return false
	var cells:Array=v.sim.civic_keep_footprint(v.seat)
	if cells.size()!=60 or not cells.all(func(c):return _current_cell(v,c)):return false
	if not v.keep_views.has(v.seat):return false
	var holder:Node3D=v.keep_views[v.seat]
	var old:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
	if not is_instance_valid(old) or not _actual_old_mesh(old.mesh) or old.mesh.get_aabb().position.distance_to(OLD_BOUNDS.position)>.0001 or old.mesh.get_aabb().size.distance_to(OLD_BOUNDS.size)>.0001:return false
	# World AABB encloses all transformed corners of exact old query-local
	# box; donor must fit this old box as well, via inherited actual fit.
	var bounds:AABB=old.global_transform*OLD_BOUNDS
	var lo:=Vector2(bounds.position.x,bounds.position.z)
	var hi:=Vector2(bounds.end.x,bounds.end.z)
	var home:Vector2i=v.sim.players[v.seat].keep
	var world_center:Vector3=v.where(home)
	# Axial Voronoi cells have circumradius cell/sqrt(3). Any cell touching
	# the enclosing rectangle has its center within this radius; conservative
	# circle overlap over-admits cells to the CHECK, never to the model.
	var radius:float=v.CELL/sqrt(3.)+.002
	var origin:=Vector2(world_center.x,world_center.z)
	var farthest:float=maxf(maxf(lo.distance_to(origin),hi.distance_to(origin)),maxf(Vector2(lo.x,hi.y).distance_to(origin),Vector2(hi.x,lo.y).distance_to(origin)))
	var reach:int=ceili(farthest/(.5*v.CELL))+3
	if reach>15:return false
	for cell:Vector2i in v.sim.map.area(home,reach):
		var w:Vector3=v.where(cell)
		var p:=Vector2(w.x,w.z)
		var nearest:=Vector2(clampf(p.x,lo.x,hi.x),clampf(p.y,lo.y,hi.y))
		if p.distance_to(nearest)<=radius and (cell not in cells or not _current_cell(v,cell)):return false
	return true
func _bind_curtain(holder:Node3D,diffuse:Texture2D,normal:Texture2D,arm:Texture2D)->void:
	curtain_reason="unmodified six native curtain"
	if r296_view==null or not _r296_scope(r296_view):return
	var m:=holder.get_node_or_null(Curtain.NODE_NAME) as MeshInstance3D
	if m==null or m.mesh!=Curtain.merged or m.mesh.get_surface_count()!=2 or Curtain.triangle_count(m.mesh)!=2534 or not m.is_visible_in_tree():return
	if not _r296_curtain_inside(r296_view,m):
		curtain_reason="actual strict native six curtain footprint held";return
	# Reuse exact original R78 role partition and matching existing physical
	# stone materials; no square geometry, no new renderer or tower added.
	super._bind_curtain(holder,diffuse,normal,arm)
func current_visible_detail(v)->bool:
	return ParallelScope.active_view(v) and v.sim.get_instance_id()==model_id and is_instance_valid(original) and is_instance_valid(donor) and donor.is_visible_in_tree() and original.is_visible_in_tree() and original.mesh==original_mesh and original.global_transform.is_equal_approx(original_pose) and original.layers==0 and original.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and _current_own_keep(v)


# Six private lane can reuse R263's actual source identity/material roles,
# but not the four-player architecture scheduler or round shoulder geometry.
func _r263_masonry(v)->Array[Dictionary]:
	if curtain_rows.size()==2:return super._r263_masonry(v)
	# A rejected old curtain fit must not block the admitted central keep.
	if not current_visible_detail(v) or actual_stone.size()!=1:return []
	var d:Texture2D=v.r70_native_hd.textures.get("fort_wall_diff")
	var n:Texture2D=v.r70_native_hd.textures.get("fort_wall_normal")
	var a:Texture2D=v.r70_native_hd.textures.get("fort_wall_arm")
	var row:Dictionary=actual_stone[0];var mesh:MeshInstance3D=row.mesh;var mat:StandardMaterial3D=row.mat
	if d==null or n==null or a==null or d.get_size()!=Vector2(2048,2048) or n.get_size()!=Vector2(1024,1024) or a.get_size()!=Vector2(1024,1024):return []
	if not is_instance_valid(mesh) or not mesh.is_visible_in_tree() or mesh.layers==0 or not mesh.mesh is ArrayMesh or mesh.mesh.get_surface_count()!=1 or mesh.mesh.surface_get_material(0).resource_name!="stone_l1" or (mesh.mesh as ArrayMesh).surface_get_array_index_len(0)!=7232*3:return []
	if mesh.get_active_material(0)!=mat or mat.albedo_texture!=d or mat.normal_texture!=n or mat.roughness_texture!=a or mat.ao_texture!=a or not mat.normal_enabled or not mat.ao_enabled or not mat.uv1_triplanar or not mat.uv1_world_triplanar:return []
	return [{"mesh":mesh,"slot":0,"mat":mat,"row":row,"role":"stone_l1","material_key":"mat","triangles":7232}]

func _r263_current(v)->bool:
	if r263_rows.size()==3:return super._r263_current(v)
	if not r263_committed or not current_visible_detail(v) or r263_rows.size()!=1 or r263_textures.size()!=2:return false
	var r:Dictionary=r263_rows[0];var m:MeshInstance3D=r.mesh;var mat:StandardMaterial3D=r.replacement
	return is_instance_valid(m) and m.is_visible_in_tree() and m.get_active_material(r.slot)==mat and m.mesh==r.original_mesh and m.global_transform.is_equal_approx(r.original_pose) and m.layers==r.original_layers and m.cast_shadow==r.original_shadow and mat.albedo_texture==v.r70_native_hd.textures.get("fort_wall_diff") and mat.normal_texture==r263_textures.normal and mat.roughness_texture==r263_textures.arm and mat.ao_texture==mat.roughness_texture

# Exact default native R102 admits the authentic central materials and
# existing occupied paving only, never the wider R218 cap/trim lanes.
func _r102_default_dressed(v)->bool:
	return not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and ParallelScope.active_view(v) and v.get_tree().current_scene==v and v.sim.open_identity==ParallelScope.Model.PARALLEL_MODEL_ID and not v.sim.r218_identity()

func _r102_dressed_current_screen(v)->bool:
	return current_visible_detail(v) and is_instance_valid(v.camera) and is_instance_valid(donor) and not v.camera.is_position_behind(donor.global_position) and v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(donor.global_position))

# Restore only this default native lane's exact core override; its
# original source row and two authenticated texture objects remain.
func _r102_restore_core():
	if not r102_core_owned:return
	for row:Dictionary in r263_rows:
		var n:MeshInstance3D=row.mesh
		if is_instance_valid(n) and n.mesh==row.original_mesh and n.get_active_material(row.slot)==row.replacement:
			n.set_surface_override_material(row.slot,row.prior_override)
		if row.row.get(row.material_key)==row.replacement:row.row[row.material_key]=row.mat
	r263_rows.clear();r263_committed=false;r102_core_owned=false

# The default native court can only reuse its real current ground
# source pair. No supplemental normal decode or guessed home/entry pose.
func _r102_court_stage(v,frame:int)->bool:
	if not r296_error.is_empty():return false
	if r296_paving==null:
		var paving:=v.keep_views[v.seat].get_node_or_null("OccupiedPaving") as MeshInstance3D
		if not is_instance_valid(paving) or not paving.is_visible_in_tree():return false
		var old:=paving.material_override as ShaderMaterial
		var home:Vector2=v.sim.map.world_position(v.sim.players[v.seat].keep,v.CELL)
		if old==null or old.shader!=Forecourt.PLAZA:return false
		var declared_home:Variant=old.get_shader_parameter("home_world")
		if typeof(declared_home)!=TYPE_VECTOR2 or not home.is_equal_approx(declared_home):return false
		var earth:Texture2D=v.r70_native_hd.textures.get("earth_diff")
		var normal:Texture2D=v.r142_ground.normals.get("r82_track_normal")
		var ground:Dictionary=v.r142_ground.receipt(v)
		if not ground.get("actual_bound",false) or not ground.get("r289_actual_photo_parity",false) or earth==null or normal==null or earth.get_size()!=Vector2(2048,2048) or normal.get_size()!=Vector2(2048,2048) or not earth.resource_name.contains(HD.PINS.earth_diff.sha):return false
		r296_path_normal=normal
	return _r296_court_tick(v,frame)

func r263_tick(v)->bool:
	# R402 may mount the zero-upload early apron during the genuine held
	# opening. Do not retire it or start supplemental work until the
	# unchanged existing router has released that same model/input.
	if not _r402_apron_scope(v,false):r15_gatecourt.retire()
	if _r402_apron_scope(v,true):return false
	if _r402_apron_scope(v,false):
		if _r402_apron_tick(v):return true
		return _r402_dressed_tick(v)
	if _native_large_keep_scope(v):
		# Only central stone at first, using the existing authenticated
		# 2K diffuse/normal/ARM pipeline. No extra trim/roof/court or caps.
		if not _r102_dressed_current_screen(v):
			_r102_restore_core()
			return false
		var frame:int=Engine.get_process_frames()
		if frame==r296_frame or v.sim.ticks<40 or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.touch.positions.is_empty() or not v.pending.is_empty():return false
		if v.r293_woodland.forest_work_frame==frame or v.r316_worker.r316_last_frame==frame or v.r359_spear.r359_last_frame==frame or v.r366_horse.r366_last_frame==frame or v.r159_six_archer.frame==frame:return false
		if v.r350_six_ore!=null and v.r350_six_ore.last_frame==frame:return false
		if r102_core_owned:
			if not _r263_current(v):
				_r102_restore_core();r263_failed="native large current core material changed"
		elif _r263_native_core_stage(v,frame):
			r102_core_owned=r263_committed
			return true
		return false
	if _r102_default_dressed(v):
		if not _r102_dressed_current_screen(v):
			r351_materials._restore_roof()
			_r296_restore_court()
			_r102_restore_core()
			_r296_restore_dressed()
			return false
		var frame:int=Engine.get_process_frames()
		if frame==r296_frame or v.sim.ticks<40 or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.touch.positions.is_empty() or not v.pending.is_empty():return false
		# Preserve all current six source-stage owners. Normal refresh is
		# before the other six stages; reciprocal marks already guard them.
		if v.r293_woodland.forest_work_frame==frame or v.r316_worker.r316_last_frame==frame or v.r359_spear.r359_last_frame==frame or v.r366_horse.r366_last_frame==frame or v.r159_six_archer.frame==frame:return false
		if v.r350_six_ore!=null and v.r350_six_ore.last_frame==frame:return false
		if _r296_dressed_tick(v,frame):return true
		if r102_core_owned:
			if not _r263_current(v):
				_r102_restore_core();r263_failed="native R102 current core material changed"
		elif _r263_native_core_stage(v,frame):
			r102_core_owned=r263_committed
			return true
		if _r102_court_stage(v,frame):return true
		if r351_materials.tick_default_roof(v,self,frame):r296_frame=frame;return true
		return false
	_r102_restore_core()
	if not _r296_scope(v):r351_materials.restore();r306_caps.hide();_r296_restore_court();_r296_restore_dressed();return false
	if not current_visible_detail(v):r351_materials.restore();r306_caps.hide();_r296_restore_court();_r296_restore_dressed();return false
	if not r347_edge_attempted:_r347_early_court(v)
	var frame:int=Engine.get_process_frames()
	if frame==r296_frame or v.sim.ticks<40:return false
	if not r263_committed and r263_failed.is_empty():return _r263_native_core_stage(v,frame)
	if _r296_dressed_tick(v,frame):return true
	# Exact cap uses the already bound authentic dressed ashlar and its
	# own native query/fog/deck/ray guards. Unrelated optional 2K paving
	# texture jobs must not delay that visible structural art.
	# One cap job still exclusively owns this lane's process frame.
	if r306_caps.tick(v,self):r296_frame=frame;return true
	if _r296_court_tick(v,frame):return true
	# Existing keep art, paid construction, and native query remain authoritative.
	if r351_materials.tick(v,self,frame):r296_frame=frame;return true
	return false

# Shared exact prior central-core role/material stage; unchanged R218
# admission remains at its caller. One actual source action per frame.
func _r263_native_core_stage(v,frame:int)->bool:
	if not r263_committed and r263_failed.is_empty():
		var rows:=_r263_masonry(v)
		if rows.size()!=1 and rows.size()!=3:return false
		r296_frame=frame
		for role:String in ["normal","arm"]:
			if not r263_textures.has(role):
				if not _r263_load(role):
					r263_failed="exact original six masonry source unavailable "+role;r263_textures.clear()
				return true
		var staged:Array[Dictionary]=[]
		for r:Dictionary in rows:
			var replacement:=r.mat.duplicate() as StandardMaterial3D
			if replacement==null:r263_failed="actual original six masonry clone held";r263_textures.clear();return true
			replacement.normal_texture=r263_textures.normal
			replacement.roughness_texture=r263_textures.arm;replacement.ao_texture=r263_textures.arm
			r["replacement"]=replacement;r["prior_override"]=r.mesh.get_surface_override_material(r.slot)
			r["original_mesh"]=r.mesh.mesh;r["original_pose"]=r.mesh.global_transform
			r["original_shadow"]=r.mesh.cast_shadow;r["original_layers"]=r.mesh.layers
			staged.append(r)
		for r:Dictionary in staged:r.mesh.set_surface_override_material(r.slot,r.replacement)
		for r:Dictionary in staged:
			if r.mesh.get_active_material(r.slot)!=r.replacement or r.mesh.mesh!=r.original_mesh or not r.mesh.global_transform.is_equal_approx(r.original_pose) or r.mesh.cast_shadow!=r.original_shadow or r.mesh.layers!=r.original_layers:
				for prior:Dictionary in staged:prior.mesh.set_surface_override_material(prior.slot,prior.prior_override)
				r263_failed="actual six original masonry assignment held";r263_textures.clear();return true
		for r:Dictionary in staged:
			var row:Dictionary=r.row;row[r.material_key]=r.replacement
		r263_rows=staged;r263_committed=true
		return true
	return false

# The inherited V15 six route does not mount the optional compound in its
# normal profile. Its actually visible Tevy donor dressed_l1 carries the
# bright former 256px facade/apron masonry. Bind the exact existing R198
# original CC0 ashlar trio to this real, independent 6,702-triangle role,
# regardless of whether a separate old curtain exists.
func _r296_restore_dressed():
	if not r296_dressed.is_empty():
		var m:MeshInstance3D=r296_dressed.mesh
		if is_instance_valid(m) and m.get_active_material(0)==r296_dressed.material:m.set_surface_override_material(0,r296_dressed.prior)
	r296_dressed.clear()

func _r296_dressed_tick(v,frame:int)->bool:
	if not r296_dressed_error.is_empty():return false
	if not r296_dressed.is_empty():
		var existing:MeshInstance3D=r296_dressed.mesh
		if not is_instance_valid(existing) or existing.mesh!=r296_dressed.original_mesh or existing.get_active_material(0)!=r296_dressed.material or not existing.global_transform.is_equal_approx(r296_dressed.pose):
			_r296_restore_dressed();r296_dressed_error="actual six dressed binding changed"
		return false
	if not current_visible_detail(v):return false
	var rows:Array=[]
	for node in donor.find_children("*","MeshInstance3D",true,false):
		if node.mesh==null or node.mesh.get_surface_count()!=1:continue
		var src:=node.mesh.surface_get_material(0) as StandardMaterial3D
		if src==null or src.resource_name!="dressed_l1":continue
		if node.get_active_material(0)!=src or src.albedo_texture==null or src.normal_texture==null or src.albedo_texture.get_size()!=Vector2(256,256) or src.normal_texture.get_size()!=Vector2(256,256) or src.uv1_triplanar or not src.uv1_scale.is_equal_approx(Vector3.ONE) or r296_ashlar._triangles(node.mesh,0)!=6702:return false
		var repeat:float=r296_ashlar._r93_uv_repeats(node,0)
		if repeat<4.0 or repeat>4.8:return false
		rows.append({"mesh":node,"src":src,"repeat":repeat})
	if rows.size()!=1:return false
	r296_frame=frame
	var keys:Array[String]=["dressed_diff","r198_dressed_normal","r198_dressed_arm"]
	for key:String in keys:
		if not r296_ashlar.textures.has(key):
			if not r296_ashlar._texture(key):r296_dressed_error="exact original six dressed ashlar source held "+key
			return true
	var row:Dictionary=rows[0];var node:MeshInstance3D=row.mesh
	var mat:=row.src.duplicate() as StandardMaterial3D
	if mat==null:r296_dressed_error="actual six dressed ashlar material clone held";return true
	mat.albedo_texture=r296_ashlar.textures.dressed_diff
	mat.normal_texture=r296_ashlar.textures.r198_dressed_normal;mat.normal_enabled=true
	mat.roughness_texture=r296_ashlar.textures.r198_dressed_arm;mat.ao_texture=mat.roughness_texture
	mat.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN;mat.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	mat.ao_enabled=true;mat.metallic=0.;mat.metallic_texture=null;mat.roughness=1.
	# Actual measured source density 4–4.8 repeats/m becomes .8–.96
	# repeats/m, consistent with existing core .8 physical tile sampling.
	mat.uv1_scale=Vector3(.20,.20,1.);mat.normal_scale=.40
	mat.albedo_color*=Color(.91,.93,.91)
	mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var prior:Material=node.get_surface_override_material(0)
	var mesh:Mesh=node.mesh;var pose:Transform3D=node.global_transform;var layers:int=node.layers;var shadow:int=node.cast_shadow
	node.set_surface_override_material(0,mat)
	if node.get_active_material(0)!=mat or node.mesh!=mesh or not node.global_transform.is_equal_approx(pose) or node.layers!=layers or node.cast_shadow!=shadow:
		node.set_surface_override_material(0,prior);r296_dressed_error="actual six dressed ashlar assigning held";return true
	r296_dressed={"mesh":node,"material":mat,"prior":prior,"original_mesh":mesh,"pose":pose,"layers":layers,"shadow":shadow,"native_repeat":row.repeat}
	return true

func _r296_restore_court():
	if is_instance_valid(r296_paving) and r296_paving.material_override==r296_material and r296_prev!=null:
		r296_prev.set_shader_parameter("ruined",r296_material.get_shader_parameter("ruined"))
		r296_paving.material_override=r296_prev
	r296_paving=null;r296_prev=null;r296_material=null;r296_mesh=null
	r347_edge_stage=false
	# If a previous actually-bound court loses native visibility, permit a
	# fresh admission on genuine re-entry; not an identical failed source retry.
	if r347_edge_reason=="early_authentic_path_bound" or r347_edge_reason=="full_original_cobble_bound":r347_edge_attempted=false;r347_edge_reason="not_attempted"

func _r347_early_court(v)->bool:
	if r347_edge_attempted or r296_paving!=null:return false
	if not (_r296_scope(v) or _r402_apron_scope(v,true) or _r402_apron_scope(v,false)) or not current_visible_detail(v):return false
	r347_edge_attempted=true
	var paving:=v.keep_views[v.seat].get_node_or_null("OccupiedPaving") as MeshInstance3D
	if not is_instance_valid(paving) or not paving.is_visible_in_tree() or paving.mesh==null or paving.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or Curtain.triangle_count(paving.mesh)!=366:
		r347_edge_reason="actual existing 61-cell native apron held";return false
	var prior:=paving.material_override as ShaderMaterial
	if prior==null or prior.shader!=Forecourt.PLAZA or prior.get_shader_parameter("axial_hex")!=true or prior.get_shader_parameter("ash_team")!=false:
		r347_edge_reason="exact original native court material held";return false
	var entry:Vector2=v.sim.map.world_position(v.sim.players[v.seat].entry-v.sim.players[v.seat].keep,v.CELL).normalized()
	var home:Vector2=v.sim.map.world_position(v.sim.players[v.seat].keep,v.CELL)
	if not entry.is_equal_approx(prior.get_shader_parameter("entry_dir")) or not home.is_equal_approx(prior.get_shader_parameter("home_world")):
		r347_edge_reason="actual native home/entry pose held";return false
	var originals:Dictionary={"pavers":Forecourt.COURT_DIFF,"pavers_normal":Forecourt.COURT_NORMAL,"pavers_arm":Forecourt.COURT_ARM}
	for key:String in originals:
		var tex:Texture2D=prior.get_shader_parameter(key)
		if tex==null or tex.resource_path!=originals[key] or tex.get_size()!=Vector2(512,512):
			r347_edge_reason="exact original unchanged temporary cobble held";return false
	# Borrow existing exact authenticated current terrain textures only.
	# No FileAccess, _normal(), exact_texture() or new ImageTexture here.
	# If unavailable, retain untouched old court and let existing later
	# R296 scheduler qualify full original art once; no invented source.
	var earth:Texture2D=v.r70_native_hd.textures.get("earth_diff")
	var normal:Texture2D=v.r142_ground.normals.get("r82_track_normal")
	var ground:Dictionary=v.r142_ground.receipt(v)
	if not ground.get("actual_bound",false) or not ground.get("r289_actual_photo_parity",false) or earth==null or normal==null or earth.get_size()!=Vector2(2048,2048) or normal.get_size()!=Vector2(2048,2048) or not earth.resource_name.contains(HD.PINS.earth_diff.sha):
		r347_edge_reason="existing authenticated native 2K path pair unavailable";return false
	var actual_mesh:Mesh=paving.mesh;var actual_pose:Transform3D=paving.global_transform
	var mat:=ShaderMaterial.new();mat.shader=R296Court
	for key:String in ["home_world","entry_dir","ruined","pavers","pavers_normal","pavers_arm"]:mat.set_shader_parameter(key,prior.get_shader_parameter(key))
	mat.set_shader_parameter("earth",earth);mat.set_shader_parameter("earth_normal",normal)
	if mat.get_shader_parameter("earth")!=earth or mat.get_shader_parameter("earth_normal")!=normal or mat.get_shader_parameter("pavers")!=prior.get_shader_parameter("pavers") or mat.get_shader_parameter("pavers_normal")!=prior.get_shader_parameter("pavers_normal") or mat.get_shader_parameter("pavers_arm")!=prior.get_shader_parameter("pavers_arm"):
		r347_edge_reason="actual early native shader input check held";return false
	paving.material_override=mat
	if paving.material_override!=mat or paving.mesh!=actual_mesh or not paving.global_transform.is_equal_approx(actual_pose):
		paving.material_override=prior;r347_edge_reason="actual early native shader assignment held";return false
	r296_paving=paving;r296_prev=prior;r296_material=mat;r296_mesh=actual_mesh;r296_pose=actual_pose;r296_path_normal=normal
	r347_edge_stage=true;r347_edge_reason="early_authentic_path_bound"
	return true

func _r347_complete_cobble(v,frame:int)->bool:
	# Later normal scheduler owns one original texture decode/upload per
	# process frame. Keep identical feather shader and geometry throughout.
	r296_frame=frame
	for role:String in ["diff","normal","arm"]:
		if not r296_cobble.textures.has(role):
			if not r296_cobble._load(role):
				r296_error="exact original 2K six paving unavailable "+role
			return true
	var params:Dictionary={"pavers":"diff","pavers_normal":"normal","pavers_arm":"arm"}
	var previous:Dictionary={}
	for key:String in params:
		var t:Texture2D=r296_cobble.textures[params[key]]
		if t==null or t.get_size()!=Vector2(2048,2048):r296_error="actual original staged 2K cobble held";return true
		previous[key]=r296_material.get_shader_parameter(key)
	for key:String in params:r296_material.set_shader_parameter(key,r296_cobble.textures[params[key]])
	var valid:bool=is_instance_valid(r296_paving) and r296_paving.mesh==r296_mesh and r296_paving.global_transform.is_equal_approx(r296_pose) and r296_paving.material_override==r296_material
	for key:String in params:valid=valid and r296_material.get_shader_parameter(key)==r296_cobble.textures[params[key]]
	if not valid:
		for key:String in previous:r296_material.set_shader_parameter(key,previous[key])
		r296_error="actual original staged cobble assignment held";return true
	r347_edge_stage=false;r347_edge_reason="full_original_cobble_bound"
	return true

func _r296_court_tick(v,frame:int)->bool:
	if not r296_error.is_empty():return false
	var holder:Node3D=v.keep_views[v.seat]
	var paving:=holder.get_node_or_null("OccupiedPaving") as MeshInstance3D
	if r296_paving!=null:
		if paving!=r296_paving or paving.mesh!=r296_mesh or not paving.global_transform.is_equal_approx(r296_pose) or paving.material_override!=r296_material:
			_r296_restore_court();return false
		if r347_edge_stage:return _r347_complete_cobble(v,frame)
		return false
	if paving==null or not paving.is_visible_in_tree() or paving.mesh==null or paving.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:return false
	var prior:=paving.material_override as ShaderMaterial
	if prior==null or prior.shader!=Forecourt.PLAZA:return false
	var old:Dictionary={"pavers":Forecourt.COURT_DIFF,"pavers_normal":Forecourt.COURT_NORMAL,"pavers_arm":Forecourt.COURT_ARM}
	for role:String in old:
		var tex:Texture2D=prior.get_shader_parameter(role)
		if tex==null or tex.resource_path!=old[role] or tex.get_size()!=Vector2(512,512):return false
	if prior.get_shader_parameter("axial_hex")!=true or prior.get_shader_parameter("ash_team")!=false:return false
	# This is the existing native 61-cell mesh (6 triangles per tile).
	# Outer alpha fades into the real continuous ground, no added plane.
	if Curtain.triangle_count(paving.mesh)!=366:return false
	var entry:Vector2=v.sim.map.world_position(v.sim.players[v.seat].entry-v.sim.players[v.seat].keep,v.CELL).normalized()
	if not entry.is_equal_approx(prior.get_shader_parameter("entry_dir")):return false
	r296_frame=frame
	for role:String in ["diff","normal","arm"]:
		if not r296_cobble.textures.has(role):
			if not r296_cobble._load(role):r296_error="exact original 2K six paving unavailable "+role
			return true
	var earth:Texture2D=v.r70_native_hd.exact_texture("earth_diff")
	if earth==null or earth.get_size()!=Vector2(2048,2048):
		r296_error="exact original 2K path unavailable";return true
	if r296_path_normal==null:
		# Reuse actual R142 ground original cache whenever it is admitted.
		var existing:Texture2D=v.r142_ground.normals.get("r82_track_normal")
		if existing!=null and existing.get_size()==Vector2(2048,2048):r296_path_normal=existing
		else:
			r296_path_normal=v.r142_ground._normal(R296_PATH_NORMAL)
			if r296_path_normal==null:r296_error="exact original 2K path normal unavailable"
		return true
	var mat:=ShaderMaterial.new();mat.shader=R296Court
	for key:String in ["home_world","entry_dir","ruined"]:mat.set_shader_parameter(key,prior.get_shader_parameter(key))
	mat.set_shader_parameter("pavers",r296_cobble.textures.diff)
	mat.set_shader_parameter("pavers_normal",r296_cobble.textures.normal)
	mat.set_shader_parameter("pavers_arm",r296_cobble.textures.arm)
	mat.set_shader_parameter("earth",earth);mat.set_shader_parameter("earth_normal",r296_path_normal)
	if mat.get_shader_parameter("pavers")!=r296_cobble.textures.diff or mat.get_shader_parameter("pavers_normal")!=r296_cobble.textures.normal or mat.get_shader_parameter("pavers_arm")!=r296_cobble.textures.arm:return false
	r296_paving=paving;r296_prev=prior;r296_material=mat;r296_mesh=paving.mesh;r296_pose=paving.global_transform
	paving.material_override=mat
	if paving.material_override!=mat:_r296_restore_court();r296_error="actual existing paving assignment held"
	else:r347_edge_reason="full_original_cobble_bound"
	return true

func receipt(v)->Dictionary:
	var result:=super.receipt(v)
	var ready:bool=current_visible_detail(v) and is_instance_valid(r296_paving) and r296_paving.is_visible_in_tree() and r296_paving.mesh==r296_mesh and r296_paving.global_transform.is_equal_approx(r296_pose) and r296_paving.material_override==r296_material and r296_material.get_shader_parameter("pavers")==r296_cobble.textures.get("diff") and r296_material.get_shader_parameter("pavers_normal")==r296_cobble.textures.get("normal") and r296_material.get_shader_parameter("pavers_arm")==r296_cobble.textures.get("arm") and r296_material.get_shader_parameter("earth_normal")==r296_path_normal
	var dressed_ok:bool=false
	if current_visible_detail(v) and not r296_dressed.is_empty():
		var node:MeshInstance3D=r296_dressed.mesh;var m:StandardMaterial3D=r296_dressed.material
		dressed_ok=is_instance_valid(node) and node.is_visible_in_tree() and node.mesh==r296_dressed.original_mesh and node.global_transform.is_equal_approx(r296_dressed.pose) and node.layers==r296_dressed.layers and node.cast_shadow==r296_dressed.shadow and node.get_active_material(0)==m and m.albedo_texture==r296_ashlar.textures.get("dressed_diff") and m.normal_texture==r296_ashlar.textures.get("r198_dressed_normal") and m.roughness_texture==r296_ashlar.textures.get("r198_dressed_arm") and m.ao_texture==m.roughness_texture
	result["r296_native_six_masonry_forecourt"]={"actual_dressed_donor_6702_triangles":6702 if dressed_ok else 0,"actual_dressed_original_2k_diffuse_normal_arm":[2048,2048,2048] if dressed_ok else [],"actual_dressed_world_repeats":[r296_dressed.native_repeat,r296_dressed.native_repeat*.20] if dressed_ok else [],"actual_dressed_source_mesh_unchanged":dressed_ok,"dressed_error":r296_dressed_error,"actual_same_curtain_material_slots":curtain_rows.size() if _r263_current(v) and curtain_rows.size()==2 else 0,"actual_original_masonry_2k_slots":r263_rows.size() if _r263_current(v) else 0,"actual_existing_court_bound":ready,"actual_same_paving_mesh_pose":ready,"actual_cobble_diffuse_normal_arm_pixels":[2048,2048,2048] if ready else [],"actual_path_diffuse_normal_pixels":[2048,2048] if ready else [],"actual_existing_terrain_blend":ready,"new_ground_or_query_geometry":false,"actual_raster_verified":false,"reason":r296_error}
	var edge:bool=current_visible_detail(v) and is_instance_valid(r296_paving) and r296_paving.is_visible_in_tree() and r296_paving.mesh==r296_mesh and r296_paving.global_transform.is_equal_approx(r296_pose) and r296_paving.material_override==r296_material and r296_material.shader==R296Court and r296_material.get_shader_parameter("earth")==v.r70_native_hd.textures.get("earth_diff") and r296_material.get_shader_parameter("earth_normal")==r296_path_normal
	var early:bool=edge and r347_edge_stage and r296_prev!=null and r296_material.get_shader_parameter("pavers")==r296_prev.get_shader_parameter("pavers") and r296_material.get_shader_parameter("pavers_normal")==r296_prev.get_shader_parameter("pavers_normal") and r296_material.get_shader_parameter("pavers_arm")==r296_prev.get_shader_parameter("pavers_arm")
	result["r347_native_six_natural_apron"]={"private_r402_current_apron":edge and _r402_apron_scope(v,false),"private_r402_full_cobble":ready and _r402_apron_scope(v,false),"actual_edge_shader_bound":edge,"actual_same_native_mesh_pose":edge,"actual_original_2k_path_pair":[2048,2048] if edge else [],"actual_early_unchanged_cobble":[512,512,512] if early else [],"actual_full_original_cobble":[2048,2048,2048] if ready else [],"edge_fade_world_m":[1.86,2.67] if edge else [],"max_variation_world_m":.105 if edge else 0.,"new_early_texture_uploads":0,"reason":r347_edge_reason,"full_cobble_error":r296_error,"actual_raster_verified":false,"geometry_query_fog_changed":false}
	result["r402_private_keep_dressed"]={"exact_released_scope":_r402_apron_scope(v,false),"actual_visible_6702_triangle_role":dressed_ok and _r402_apron_scope(v,false),"actual_original_2k_maps":[2048,2048,2048] if dressed_ok and _r402_apron_scope(v,false) else [],"actual_original_mesh_query_retained":dressed_ok and _r402_apron_scope(v,false),"source_error":r296_dressed_error,"actual_raster_verified":false}
	result["r402_r15_gatecourt_composition"]=r15_gatecourt.receipt(v,self)
	if result.r402_r15_gatecourt_composition.actual_visible_composition:
		result["actual_visible_detail"]=false
		result["source_triangles"]=0
		result["actual_mesh_roles"]={}
		result["native_2k_structural_slots"]=[]
		result["actual_original_fallback_retained"]=true
	result["r306_six_authentic_coping_gate"]=r306_caps.receipt(v,self)
	result["r351_native_six_keep_wood_iron"]=r351_materials.receipt(v,self)
	return result
