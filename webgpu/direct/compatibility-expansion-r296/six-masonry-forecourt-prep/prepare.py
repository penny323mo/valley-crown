from pathlib import Path
import hashlib,difflib,json
B=Path('vc-r287-integrated-private-source/project');O=Path('vc-r296-six-masonry-forecourt-prep')
p=B/'frontier_r142_six_detailed_keep.gd';s=p.read_text();t=s
def edit(a,b):
 global t
 assert t.count(a)==1,a
 t=t.replace(a,b)
edit('const ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")','''const ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Occupancy=preload("res://frontier_team_role_occupancy.gd")
const Cobble=preload("res://frontier_r106_native_cobblestone.gd")
const R296Court=preload("res://frontier_r296_six_forecourt.gdshader")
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

func reset():
	_r296_restore_court()
	r296_view=null;r296_frame=-1;r296_cobble.reset();r296_path_normal=null;r296_error=""
	super.reset()

func bind(v)->bool:
	r296_view=v
	var ok:bool=super.bind(v)
	r296_view=null
	return ok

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
	return true''')
edit('func _bind_curtain(_holder:Node3D,_diffuse:Texture2D,_normal:Texture2D,_arm:Texture2D)->void:\n\t# No claim inherited square curtain geometry fits the current six keep.\n\tcurtain_reason="unmodified six native curtain"','''func _bind_curtain(holder:Node3D,diffuse:Texture2D,normal:Texture2D,arm:Texture2D)->void:
	curtain_reason="unmodified six native curtain"
	if r296_view==null or not _r296_scope(r296_view):return
	var m:=holder.get_node_or_null(Curtain.NODE_NAME) as MeshInstance3D
	if m==null or m.mesh!=Curtain.merged or m.mesh.get_surface_count()!=2 or Curtain.triangle_count(m.mesh)!=2534 or not m.is_visible_in_tree():return
	if not _r296_curtain_inside(r296_view,m):
		curtain_reason="actual strict native six curtain footprint held";return
	# Reuse exact original R78 role partition and matching existing physical
	# stone materials; no square geometry, no new renderer or tower added.
	super._bind_curtain(holder,diffuse,normal,arm)''')
t+='''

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

func r263_tick(v)->bool:
	if not _r296_scope(v):_r296_restore_court();return false
	if not current_visible_detail(v):_r296_restore_court();return false
	var frame:int=Engine.get_process_frames()
	if frame==r296_frame or v.sim.ticks<40:return false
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
	return _r296_court_tick(v,frame)

func _r296_restore_court():
	if is_instance_valid(r296_paving) and r296_paving.material_override==r296_material and r296_prev!=null:
		r296_prev.set_shader_parameter("ruined",r296_material.get_shader_parameter("ruined"))
		r296_paving.material_override=r296_prev
	r296_paving=null;r296_prev=null;r296_material=null;r296_mesh=null

func _r296_court_tick(v,frame:int)->bool:
	if not r296_error.is_empty():return false
	var holder:Node3D=v.keep_views[v.seat]
	var paving:=holder.get_node_or_null("OccupiedPaving") as MeshInstance3D
	if r296_paving!=null:
		if paving!=r296_paving or paving.mesh!=r296_mesh or not paving.global_transform.is_equal_approx(r296_pose) or paving.material_override!=r296_material:_r296_restore_court()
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
	return true

func receipt(v)->Dictionary:
	var result:=super.receipt(v)
	var ready:bool=current_visible_detail(v) and is_instance_valid(r296_paving) and r296_paving.is_visible_in_tree() and r296_paving.mesh==r296_mesh and r296_paving.global_transform.is_equal_approx(r296_pose) and r296_paving.material_override==r296_material and r296_material.get_shader_parameter("pavers")==r296_cobble.textures.get("diff") and r296_material.get_shader_parameter("pavers_normal")==r296_cobble.textures.get("normal") and r296_material.get_shader_parameter("pavers_arm")==r296_cobble.textures.get("arm") and r296_material.get_shader_parameter("earth_normal")==r296_path_normal
	result["r296_native_six_masonry_forecourt"]={"actual_same_curtain_material_slots":curtain_rows.size() if _r263_current(v) and curtain_rows.size()==2 else 0,"actual_original_masonry_2k_slots":r263_rows.size() if _r263_current(v) else 0,"actual_existing_court_bound":ready,"actual_same_paving_mesh_pose":ready,"actual_cobble_diffuse_normal_arm_pixels":[2048,2048,2048] if ready else [],"actual_path_diffuse_normal_pixels":[2048,2048] if ready else [],"actual_existing_terrain_blend":ready,"new_ground_or_query_geometry":false,"actual_raster_verified":false,"reason":r296_error}
	return result
'''
v=B/'frontier_r46_parallel_fronts_view.gd';o=v.read_text();u=o
# Separate source hunk from R293 _process or reset/readback.
anchor='func focus_home():\n\tsuper.focus_home()'
assert u.count(anchor)==1
u=u.replace(anchor,'func refresh(delta:float):\n\tsuper.refresh(delta)\n\tr142_keep.r263_tick(self)\n\n'+anchor)
new=O/'project/frontier_r296_six_forecourt.gdshader';n=new.read_text()
changes=[(p,s,t),(v,o,u),(new,'',n)];manifest={};patch=""
for f,old,x in changes:
 if old:(O/'project'/f.name).write_text(x)
 patch+="".join(difflib.unified_diff(old.splitlines(True),x.splitlines(True),fromfile="a/"+f.name if old else "/dev/null",tofile="b/"+f.name))
 manifest[f.name]={"base_sha256":hashlib.sha256(old.encode()).hexdigest() if old else None,"candidate_sha256":hashlib.sha256(x.encode()).hexdigest()}
(O/'r296.patch').write_text(patch);(O/'manifest.json').write_text(json.dumps(manifest,indent=2))
print(manifest)
