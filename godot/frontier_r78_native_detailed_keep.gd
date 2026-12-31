extends RefCounted
## Actual 4P own Warden presentation replacement. No simulation or query change.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const RealKeep=preload("res://frontier_recovery_real_keep.gd")
const Precinct=preload("res://frontier_stronghold_precinct.gd")
const HD=preload("res://frontier_r70_native_four_hd.gd")
const Curtain=preload("res://frontier_realm_curtain_compound.gd")
const Forecourt=preload("res://frontier_realm_stone_forecourt.gd")
const CURTAIN_COLOURS=[Color(.78,.81,.80),Color(.91,.92,.88)]
const Asset="res://art/native-r76-title/tevy-castle-keep-lod1-standard.glb"
const AssetSHA="111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42"
const OLD_BOUNDS=AABB(Vector3(-1.858,0.,-1.448368515),Vector3(3.716,3.261199911,3.195568526))
const OLD_TRIANGLES=8570
const OLD_SURFACES=23
const SOURCE_MIN=Vector3(-16.20000076,-0.05103232,-12.0993824)
const SOURCE_SIZE=Vector3(32.4000015,27.8517941,24.39950878)
const SOURCE_TRIANGLES=15600
const MATERIALS=["dark_l1","dressed_l1","iron_l1","lead_l1","stone_l1","wood_l1"]
var original:MeshInstance3D
var donor:Node3D
var original_layers:int=0
var original_shadow:int=0
var original_mesh:Mesh
var original_pose:Transform3D
var actual_stone:Array[Dictionary]=[]
var actual_roles:Dictionary={}
var curtain_rows:Array[Dictionary]=[]
var curtain_reason:=""
var native_bounds:AABB
var fit_scale:float=0.
var model_id:int=0
var attempted:=false
var reason:=""
# R263 private original masonry detail. Two exact old 1K derivative
# auxiliaries remain fallback; no new diffuse, geometry or visibility data.
const R263_FLAG="--r263-original-fort-masonry-private"
const R263_SOURCE_ROOT="res://art/native-r70-hd/"
const R263_MAPS:Dictionary={"normal":{"file":"modular_fort_01_wall_nor_gl_2k.jpg.bin","bytes":4606374,"sha":"86fbbf2cbac7dd3975860ed6a7805d6fcaddaa214de5336821e36f67b36bec0f"},"arm":{"file":"modular_fort_01_wall_arm_2k.jpg.bin","bytes":3485850,"sha":"41b149fc7f1668a4e98d2bcd508c4fff445b64dc6a2681a7e61b5bb6fd9239de"}}
var r263_textures:Dictionary={}
var r263_rows:Array[Dictionary]=[]
var r263_failed:=""
var r263_committed:=false
# Optional distinct genuine authored round shoulder bastions, no merged
# geometry or model/query additions. Only after original 2K masonry commit.
const R278_FLAG="--r278-native-fort-round-shoulders-private"
const R278_SOURCE="res://art/fort/fort.gltf"
const R278_SOURCE_SHA="5ceb58cd2ca03b48a00645dd38bcfdf5d8db8050e7b4d86324a6379d956f098e"
const R278_DIMENSIONS=Vector3(1.26,1.72,1.26)
var r278_holder:Node3D
var r278_parts:Array[MeshInstance3D]=[]
var r278_source_mesh:Mesh
var r278_error:=""
var r278_last_actor_tick:int=-1
var r278_last_camera:=Transform3D.IDENTITY
var r278_safe:=false
const R286_FLAG="--r286-round-shoulder-coping-private"
var r286_crown_mesh:ArrayMesh

func reset():
	r286_crown_mesh=null
	if is_instance_valid(r278_holder):r278_holder.hide();r278_holder.queue_free()
	r278_holder=null;r278_parts.clear();r278_source_mesh=null;r278_error="";r278_last_actor_tick=-1;r278_last_camera=Transform3D.IDENTITY;r278_safe=false
	for row:Dictionary in curtain_rows:
		if is_instance_valid(row.mesh) and row.mesh.get_active_material(row.slot)==row.material:
			row.mesh.set_surface_override_material(row.slot,row.prior)
	curtain_rows.clear();curtain_reason=""
	if is_instance_valid(original) and is_instance_valid(donor):
		original.layers=original_layers
		original.cast_shadow=original_shadow
		donor.free()
	original=null;donor=null;original_mesh=null;actual_stone.clear();actual_roles.clear()
	fit_scale=0.;model_id=0;attempted=false;reason=""
	r263_rows.clear();r263_textures.clear();r263_committed=false;r263_failed=""

func _fail(tree:Node,why:String)->bool:
	if is_instance_valid(tree):tree.free()
	reason=why
	return false

func _corners(b:AABB)->Array[Vector3]:
	var out:Array[Vector3]=[]
	for x:float in [b.position.x,b.end.x]:
		for y:float in [b.position.y,b.end.y]:
			for z:float in [b.position.z,b.end.z]:out.append(Vector3(x,y,z))
	return out

func _inspect(tree:Node3D)->Dictionary:
	var meshes:Array=[]
	if tree is MeshInstance3D:meshes.append(tree)
	meshes.append_array(tree.find_children("*","MeshInstance3D",true,false))
	if meshes.size()!=8:return {}
	var roles:Dictionary={}
	var triangles:=0
	var bounds:=AABB();var first:=true
	var stone:Array=[]
	for node:Node in tree.find_children("*","Node",true,false):
		if node is CollisionObject3D or node is AnimationPlayer or node is Camera3D or node is Light3D:return {}
	for m:MeshInstance3D in meshes:
		if m.mesh==null or m.mesh.get_surface_count()!=1:return {}
		var src:=m.get_active_material(0) as StandardMaterial3D
		if src==null or src.resource_name not in MATERIALS:return {}
		var a:Array=m.mesh.surface_get_arrays(0)
		if a[Mesh.ARRAY_INDEX]==null or a[Mesh.ARRAY_INDEX].size()%3!=0:return {}
		var count:int=int(a[Mesh.ARRAY_INDEX].size()/3)
		triangles+=count;roles[src.resource_name]=int(roles.get(src.resource_name,0))+count
		# Actual donor hierarchy global transform, including authored node pivots.
		var transform:Transform3D=tree.global_transform.affine_inverse()*m.global_transform
		for p:Vector3 in _corners(m.mesh.get_aabb()):
			var at:Vector3=transform*p
			if first:bounds=AABB(at,Vector3.ZERO);first=false
			else:bounds=bounds.expand(at)
		if src.resource_name=="stone_l1":stone.append({"mesh":m,"slot":0,"original":src})
	if triangles!=SOURCE_TRIANGLES or roles.size()!=MATERIALS.size() or roles.get("stone_l1")!=7232 or stone.size()!=1:return {}
	if bounds.position.distance_to(SOURCE_MIN)>.025 or bounds.size.distance_to(SOURCE_SIZE)>.035:return {}
	return {"bounds":bounds,"roles":roles,"stone":stone,"meshes":meshes}

func _current_cell(v,c:Vector2i)->bool:
	return v.visible_now(c) and v.sim._visible(v.seat,c)

func _current_own_keep(v)->bool:
	if not Scope.active_view(v):return false
	var cells:Array=v.sim.civic_keep_footprint(v.seat)
	return not cells.is_empty() and cells.all(func(c):return _current_cell(v,c))

func _actual_old_mesh(m:Mesh)->bool:
	if m==null or m!=RealKeep.meshes.get("0:compound") or m.get_surface_count()!=OLD_SURFACES:return false
	var count:=0
	for i:int in range(m.get_surface_count()):
		var a:Array=m.surface_get_arrays(i)
		if a[Mesh.ARRAY_INDEX]==null or a[Mesh.ARRAY_INDEX].size()%3!=0:return false
		count+=int(a[Mesh.ARRAY_INDEX].size()/3)
	# The active R51 base owns original static compound geometry, not a
	# sibling civic_player_view's unmounted gateway mesh.
	return count==OLD_TRIANGLES and m.surface_get_material(0).resource_name=="Stone"

# Only the actual current own Warden curtain gets an instance-local
# material override. Keep its exact five-module mesh, geometry, query,
# visibility, no-shadow policy, trim partition and original fallback.
func _bind_curtain(holder:Node3D,diffuse:Texture2D,normal:Texture2D,arm:Texture2D)->void:
	curtain_reason="actual current curtain unavailable"
	var m:=holder.get_node_or_null(Curtain.NODE_NAME) as MeshInstance3D
	if not is_instance_valid(m) or m.mesh==null or m.mesh!=Curtain.merged or m.mesh.get_surface_count()!=2 or Curtain.triangle_count(m.mesh)!=2534 or not m.is_visible_in_tree():return
	if m.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:return
	if diffuse.get_width()!=2048 or normal.get_width()!=1024 or arm.get_width()!=1024:return
	var staged:Array[Dictionary]=[]
	for i in range(2):
		var src:=m.get_active_material(i) as StandardMaterial3D
		if src==null or src!=m.mesh.surface_get_material(i) or src.albedo_texture==null or src.normal_texture==null or src.ao_texture==null:return
		if src.albedo_texture.resource_path!=Forecourt.WALL_DIFF or src.normal_texture.resource_path!=Forecourt.WALL_NORMAL or src.ao_texture.resource_path!=Forecourt.WALL_ARM or src.roughness_texture!=src.ao_texture:return
		if not src.uv1_triplanar or not src.uv1_world_triplanar:return
		if not src.albedo_color.is_equal_approx(Color(1.01,.995,.94) if i==0 else Color(1.15,1.11,1.03)):return
		var clone:=src.duplicate() as StandardMaterial3D
		if clone==null:return
		clone.albedo_texture=diffuse;clone.normal_texture=normal
		clone.ao_texture=arm;clone.roughness_texture=arm
		clone.albedo_color=CURTAIN_COLOURS[i]
		clone.uv1_scale=Vector3.ONE*.68
		clone.normal_scale=.27 if i==0 else .18
		clone.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		staged.append({"mesh":m,"slot":i,"material":clone,"prior":m.get_surface_override_material(i)})
	for row:Dictionary in staged:m.set_surface_override_material(row.slot,row.material)
	for row:Dictionary in staged:
		if m.get_active_material(row.slot)!=row.material:
			for prior:Dictionary in staged:m.set_surface_override_material(prior.slot,prior.prior)
			return
	curtain_rows=staged;curtain_reason=""

func _r263_requested()->bool:
	return "--r126-native-quality-private" in OS.get_cmdline_user_args() and R263_FLAG in OS.get_cmdline_user_args()

# The exact default four-player controller already uses this native keep
# and the same legal current footprint in desktop and Web builds. The
# original two-map material upgrade must not require legacy CLI flags.
# Do NOT change _r263_requested(): that private flag gate is independently
# consumed by six-player lanes and the optional shoulder geometry.
func _r263_default_four_material(v)->bool:
	return Scope.active_view(v) and current_expected_detail(v,AssetSHA,SOURCE_TRIANGLES)

func _r263_masonry(v)->Array[Dictionary]:
	if not current_visible_detail(v) or actual_stone.size()!=1 or curtain_rows.size()!=2:return []
	if v.camera==null or v.camera.is_position_behind(donor.global_position) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(donor.global_position)):return []
	var diffuse:Texture2D=v.r70_native_hd.textures.get("fort_wall_diff")
	var normal:Texture2D=v.r70_native_hd.textures.get("fort_wall_normal")
	var arm:Texture2D=v.r70_native_hd.textures.get("fort_wall_arm")
	if diffuse==null or normal==null or arm==null or diffuse.get_size()!=Vector2(2048,2048) or normal.get_size()!=Vector2(1024,1024) or arm.get_size()!=Vector2(1024,1024):return []
	var rows:Array[Dictionary]=[]
	var castle:Dictionary=actual_stone[0]
	var sm:MeshInstance3D=castle.mesh
	var st:StandardMaterial3D=castle.mat
	if not is_instance_valid(sm) or not sm.is_visible_in_tree() or sm.layers==0 or not sm.mesh is ArrayMesh or sm.mesh.get_surface_count()!=1 or sm.mesh.surface_get_material(0).resource_name!="stone_l1" or (sm.mesh as ArrayMesh).surface_get_array_index_len(0)!=7232*3:return []
	rows.append({"mesh":sm,"slot":0,"mat":st,"row":castle,"role":"stone_l1","material_key":"mat","triangles":7232})
	for r:Dictionary in curtain_rows:
		var cm:MeshInstance3D=r.mesh
		var slot:int=r.slot
		if not is_instance_valid(cm) or not cm.is_visible_in_tree() or cm.layers==0 or cm.mesh!=Curtain.merged or cm.mesh.get_surface_count()!=2 or Curtain.triangle_count(cm.mesh)!=2534 or cm.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or slot not in [0,1]:return []
		var count:int=int((cm.mesh as ArrayMesh).surface_get_array_index_len(slot)/3)
		if count<=0:return []
		rows.append({"mesh":cm,"slot":slot,"mat":r.material,"row":r,"role":"curtain_wall" if slot==0 else "curtain_cap","material_key":"material","triangles":count})
	if rows[1].slot==rows[2].slot or int(rows[1].triangles)+int(rows[2].triangles)!=2534:return []
	for r:Dictionary in rows:
		var orig:StandardMaterial3D=r.mat
		if not is_instance_valid(orig) or r.mesh.get_active_material(r.slot)!=orig or orig.albedo_texture!=diffuse or orig.normal_texture!=normal or orig.roughness_texture!=arm or orig.ao_texture!=arm or not orig.normal_enabled or not orig.ao_enabled or not orig.uv1_triplanar or not orig.uv1_world_triplanar or orig.roughness_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_GREEN or orig.ao_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_RED:return []
	return rows

func _r263_load(role:String)->bool:
	var pin:Dictionary=R263_MAPS[role]
	var path:String=R263_SOURCE_ROOT+pin.file
	var bytes:=FileAccess.get_file_as_bytes(path)
	if bytes.size()!=pin.bytes or FileAccess.get_sha256(path)!=pin.sha:return false
	var image:=Image.new()
	if image.load_jpg_from_buffer(bytes)!=OK or image.get_width()!=2048 or image.get_height()!=2048:return false
	if image.generate_mipmaps(role=="normal")!=OK:return false
	var texture:=ImageTexture.create_from_image(image)
	if texture==null or texture.get_size()!=Vector2(2048,2048):return false
	texture.resource_name="R263 original CC0 masonry "+role+" "+str(pin.sha)
	r263_textures[role]=texture
	return true

# Called only in existing R82 architecture work loop, after normal castle
# stages finish. Shared upload frame budget prevents a second R82 decode
# the same frame. Returns true only when an operation actually ran.
# The existing query body and logical footprint remain authoritative.
# Refuse an authored tower if its current projected ground point would
# resolve to anything other than the real own keep; refuse actor occlusion
# not already covered by the original authoritative keep query volume.
func _r278_current_safe(v)->bool:
	if not current_visible_detail(v) or v.camera==null or r278_parts.size()!=2:return false
	var footprint:Array=v.sim.civic_keep_footprint(v.seat)
	var ray:Vector3=-v.camera.global_transform.basis.z
	var base:Node3D=v.keep_views[v.seat]
	for part:MeshInstance3D in r278_parts:
		if not is_instance_valid(part) or part.mesh!=r278_source_mesh or part.layers!=original_layers or part.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:return false
		for local:Vector3 in _corners(part.mesh.get_aabb()):
			var world:Vector3=part.to_global(local)
			var cell:Vector2i=v.cell_at(world)
			if cell not in footprint or not _current_cell(v,cell) or v.camera.is_position_behind(world):return false
			var ground:Vector3=v.ground_on_screen(v.camera.unproject_position(world))
			if v.stronghold_at(v.cell_at(ground),ground,ray)!=v.seat:return false
		# Small current-only near keep set; no hidden enemy visibility read.
		for a:Dictionary in v.sim.people.values():
			if v.sim.map.distance(a.pos-v.sim.players[v.seat].keep)>10 or not _current_cell(v,a.pos) or a.hp<=0. or not v.units.has(a.id):continue
			var u:Node3D=v.units[a.id]
			if not is_instance_valid(u) or not u.is_visible_in_tree():continue
			var at:Vector3=u.global_position+Vector3.UP*.52
			if part.mesh.get_aabb().intersects_segment(part.to_local(at),part.to_local(at-ray*10.))!=null and not Precinct.occludes_anchor(base,at,ray):return false
	return true

# R286: physically dressed stone coping on each original merlon, and individual
# bevelled deck paving surrounding the retained authentic central stair turret.
# All dimensions in the proven donor's own local units; no outer envelope change.
func _r286_ring_point(radius:float,angle:float,y:float)->Vector3:
	return Vector3(cos(angle)*radius,y,sin(angle)*radius)

func _r286_quad(tool:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,outward:Vector3):
	var n:Vector3=(c-a).cross(b-a).normalized()
	var points:Array[Vector3]=[a,b,c,a,c,d]
	if n.dot(outward)<0.:
		n=-n
		points=[a,c,b,a,d,c]
	for p:Vector3 in points:
		tool.set_normal(n)
		# Geometry UV is finite and coherent in donor units; actual shared stone
		# material uses exactly the same world triplanar field on every surface.
		tool.set_uv(Vector2(p.x,p.z)*.08 if absf(n.y)>.7 else Vector2(atan2(p.z,p.x)*3.,p.y)*.08)
		tool.add_vertex(p)

func _r286_wedge(tool:SurfaceTool,inner:float,outer:float,angle:float,half:float,y0:float,y1:float,bevel:float):
	# Four perimeter points; two side courses and a chamfered inset top.
	var top_half:float=half-bevel/outer
	var bottom:Array[Vector3]=[_r286_ring_point(inner,angle-half,y0),_r286_ring_point(outer,angle-half,y0),_r286_ring_point(outer,angle+half,y0),_r286_ring_point(inner,angle+half,y0)]
	var shoulder:Array[Vector3]=[_r286_ring_point(inner,angle-half,y1-bevel),_r286_ring_point(outer,angle-half,y1-bevel),_r286_ring_point(outer,angle+half,y1-bevel),_r286_ring_point(inner,angle+half,y1-bevel)]
	var top:Array[Vector3]=[_r286_ring_point(inner+bevel,angle-top_half,y1),_r286_ring_point(outer-bevel,angle-top_half,y1),_r286_ring_point(outer-bevel,angle+top_half,y1),_r286_ring_point(inner+bevel,angle+top_half,y1)]
	var centroid:Vector3=_r286_ring_point((inner+outer)*.5,angle,y0)
	for i:int in range(4):
		var j:int=(i+1)%4
		var out:=Vector3((bottom[i].x+bottom[j].x)*.5-centroid.x,0.,(bottom[i].z+bottom[j].z)*.5-centroid.z)
		_r286_quad(tool,bottom[i],bottom[j],shoulder[j],shoulder[i],out)
		_r286_quad(tool,shoulder[i],shoulder[j],top[j],top[i],out+Vector3.UP)
	_r286_quad(tool,top[0],top[1],top[2],top[3],Vector3.UP)
	_r286_quad(tool,bottom[0],bottom[1],bottom[2],bottom[3],Vector3.DOWN)

func _r286_build_crown(mesh:Mesh,stone:StandardMaterial3D)->ArrayMesh:
	if stone==null or stone.albedo_texture==null or stone.normal_texture==null or stone.ao_texture==null:return null
	var tool:=SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_material(stone)
	# Original crown repeats every 45 degrees. At 13.045 source units the
	# authentic merlon tops sit radially around 4.74-5.18; low crenel openings
	# stay open. Copings overhang their underlying masonry by <.18 source units.
	for i:int in range(8):
		_r286_wedge(tool,4.58,5.34,TAU*i/8.,deg_to_rad(10.5),12.98,13.36,.11)
	# Ring of individual radial paving blocks, above the original level 11.49
	# slab, clear of the retained central stair (<1.65 radius) and parapet (>4.7).
	for i:int in range(16):
		_r286_wedge(tool,1.72,4.42,TAU*i/16.,deg_to_rad(10.65),11.485,11.71,.06)
	tool.index()
	var result:=tool.commit()
	if result==null or result.get_surface_count()!=1 or Curtain.triangle_count(result)!=480:return null
	var old:=mesh.get_aabb()
	for p:Vector3 in _corners(result.get_aabb()):
		if not old.has_point(p):return null
	return result

func _r286_crown_readback(v)->Dictionary:
	var count:=0
	if r278_safe and is_instance_valid(r278_holder) and r278_holder.is_visible_in_tree() and _r278_current_safe(v):
		for part:MeshInstance3D in r278_parts:
			var crown:=part.get_node_or_null("R286DressedStoneCrown") as MeshInstance3D
			if crown==null or not crown.is_visible_in_tree() or crown.mesh!=r286_crown_mesh or crown.transform!=Transform3D.IDENTITY or crown.layers!=original_layers:continue
			var m:=crown.get_active_material(0) as StandardMaterial3D
			if m!=null and m.albedo_texture==v.r70_native_hd.textures.get("fort_wall_diff") and m.normal_texture==r263_textures.normal and m.ao_texture==r263_textures.arm and m.roughness_texture==m.ao_texture and Curtain.triangle_count(crown.mesh)==480:count+=1
	return {"schema":"vc-r286-dressed-stone-crown-private/1","actual_current_crown_count":count,"actual_new_geometry_triangles":count*480,"actual_original_donor_preserved":count==2,"actual_raster_verified":false}

func _r278_tick(v)->bool:
	if not R278_FLAG in OS.get_cmdline_user_args() or not _r263_requested():return false
	if not current_visible_detail(v):
		if is_instance_valid(r278_holder):r278_holder.hide()
		r278_safe=false
		return false
	if is_instance_valid(r278_holder):
		if r278_last_actor_tick!=v.sim.ticks or not r278_last_camera.is_equal_approx(v.camera.global_transform):
			r278_last_actor_tick=v.sim.ticks;r278_last_camera=v.camera.global_transform
			r278_safe=_r278_current_safe(v);r278_holder.visible=r278_safe
		return false
	if not _r263_current(v) or not r278_error.is_empty():return false
	var frame:int=Engine.get_process_frames()
	if v.r82_native_architecture.last_upload_frame==frame:return false
	var packed:=ResourceLoader.load(R278_SOURCE,"PackedScene") as PackedScene
	if packed==null:r278_error="authentic Poly Haven tower unavailable";return false
	var source:=packed.instantiate()
	var mesh_node:=source.find_child("tower_round",true,false) as MeshInstance3D
	if mesh_node==null or not mesh_node.mesh is ArrayMesh:source.free();r278_error="authentic tower partition unavailable";return false
	var mesh:Mesh=mesh_node.mesh
	if mesh.get_surface_count()!=2 or Curtain.triangle_count(mesh)!=4772:
		source.free();r278_error="authentic tower triangle count mismatch";return false
	var bounds:AABB=mesh.get_aabb()
	if absf(bounds.size.x-15.83845)>.03 or absf(bounds.size.y-13.49815)>.03 or absf(bounds.size.z-15.83845)>.03:
		source.free();r278_error="authentic tower dimensions mismatch";return false
	var mats:Array[StandardMaterial3D]=[]
	for slot:int in range(2):
		var role:String=Curtain.material_role(mesh.surface_get_material(slot))
		var expected:String=["wall","trim"][slot]
		var prior:StandardMaterial3D=mesh.surface_get_material(slot) as StandardMaterial3D
		if role!=expected or prior==null or prior.albedo_texture==null or prior.normal_texture==null or (mesh as ArrayMesh).surface_get_array_index_len(slot)!=[792,3980][slot]*3:
			source.free();r278_error="authentic tower wall/trim source mismatch";return false
		var m:=prior.duplicate() as StandardMaterial3D
		if m==null:source.free();r278_error="tower material clone unavailable";return false
		m.albedo_texture=v.r70_native_hd.textures.get("fort_wall_diff");m.normal_enabled=true;m.normal_texture=r263_textures.normal
		m.roughness_texture=r263_textures.arm;m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		m.ao_enabled=true;m.ao_texture=r263_textures.arm;m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
		m.metallic=0.;m.metallic_texture=null;m.roughness=.95;m.normal_scale=.20 if slot==0 else .15
		m.uv1_triplanar=true;m.uv1_world_triplanar=true;m.uv1_scale=Vector3.ONE*.8
		m.albedo_color=Color(.91,.93,.87) if slot==0 else Color(1.08,1.05,.95)
		m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		mats.append(m)
	source.free()
	# Distinct private crown build; original R278 remains exact if absent or
	# if the crown mesh cannot be proven wholly inside the native donor AABB.
	if R286_FLAG in OS.get_cmdline_user_args():
		var stone:=mats[0].duplicate() as StandardMaterial3D
		stone.albedo_color=Color(.91,.93,.87)
		stone.uv1_scale=Vector3.ONE*.8
		stone.normal_scale=.20
		r286_crown_mesh=_r286_build_crown(mesh,stone)
		if r286_crown_mesh!=null:
			mats[0].albedo_color=stone.albedo_color
			mats[1].albedo_color=stone.albedo_color
			mats[1].normal_scale=stone.normal_scale
			mats[1].uv1_scale=stone.uv1_scale
	r278_source_mesh=mesh;r278_holder=Node3D.new();r278_holder.name="R278AuthenticRoundShoulders"
	r278_holder.hide();v.keep_views[v.seat].add_child(r278_holder)
	for side:float in [-1.,1.]:
		var part:=MeshInstance3D.new();part.mesh=mesh;part.name="AuthenticRoundShoulder"+str(r278_parts.size())
		part.transform=Curtain.fit(mesh,R278_DIMENSIONS,Vector3(side*1.83,.035,.60),0.)
		part.layers=original_layers;part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for slot:int in range(2):part.set_surface_override_material(slot,mats[slot])
		r278_holder.add_child(part);r278_parts.append(part)
		if r286_crown_mesh!=null:
			var crown:=MeshInstance3D.new()
			crown.name="R286DressedStoneCrown";crown.mesh=r286_crown_mesh
			crown.layers=original_layers;crown.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			part.add_child(crown)
	r278_last_actor_tick=v.sim.ticks;r278_last_camera=v.camera.global_transform
	r278_safe=_r278_current_safe(v);r278_holder.visible=r278_safe
	v.r82_native_architecture.last_upload_frame=frame
	return true

func _r278_receipt(v)->Dictionary:
	var rows:Array=[]
	if r278_safe and is_instance_valid(r278_holder) and r278_holder.is_visible_in_tree() and _r278_current_safe(v):
		for part:MeshInstance3D in r278_parts:
			var bound:bool=true
			for slot:int in range(2):
				var m:=part.get_active_material(slot) as StandardMaterial3D
				if m==null or m.albedo_texture!=v.r70_native_hd.textures.get("fort_wall_diff") or m.normal_texture!=r263_textures.normal or m.ao_texture!=r263_textures.arm or m.roughness_texture!=m.ao_texture:bound=false
			if bound:rows.append({"actual_mesh_triangles":4772,"actual_original_source_sha256":R278_SOURCE_SHA,"actual_current_shared_mesh":part.mesh==r278_source_mesh,"actual_mesh_role_pixels":[2048,2048,2048],"actual_native_query_unchanged":true})
	return {"schema":"vc-r278-authentic-round-shoulders-private/1","actual_current_rows":rows,"actual_current_count":rows.size(),"actual_total_source_triangles":rows.size()*4772,"error":r278_error,"actual_raster_verified":false}

func r263_tick(v)->bool:
	if _r278_tick(v):return true
	# Already settled, failed or not due: no expensive live keep/footprint
	# qualification. Preserve the separate optional geometry tick above.
	if r263_committed or not r263_failed.is_empty() or v.sim.ticks<40:return false
	if not (_r263_requested() or _r263_default_four_material(v)):return false
	var rows:=_r263_masonry(v)
	if rows.size()!=3:return false
	var frame:int=Engine.get_process_frames()
	if v.r82_native_architecture.last_upload_frame==frame:return false
	for role:String in ["normal","arm"]:
		if not r263_textures.has(role):
			v.r82_native_architecture.last_upload_frame=frame
			if not _r263_load(role):
				r263_failed="exact original 2K source unavailable: "+role
				r263_textures.clear()
			return true
	var staged:Array[Dictionary]=[]
	for r:Dictionary in rows:
		var replacement:=r.mat.duplicate() as StandardMaterial3D
		if replacement==null:
			r263_failed="masonry material clone unavailable"
			r263_textures.clear()
			return true
		replacement.normal_texture=r263_textures.normal
		replacement.roughness_texture=r263_textures.arm
		replacement.ao_texture=r263_textures.arm
		r["replacement"]=replacement
		r["prior_override"]=r.mesh.get_surface_override_material(r.slot)
		r["original_mesh"]=r.mesh.mesh
		r["original_pose"]=r.mesh.global_transform
		r["original_shadow"]=r.mesh.cast_shadow
		r["original_layers"]=r.mesh.layers
		staged.append(r)
	for r:Dictionary in staged:r.mesh.set_surface_override_material(r.slot,r.replacement)
	for r:Dictionary in staged:
		if r.mesh.get_active_material(r.slot)!=r.replacement or r.mesh.mesh!=r.original_mesh or not r.mesh.global_transform.is_equal_approx(r.original_pose) or r.mesh.cast_shadow!=r.original_shadow or r.mesh.layers!=r.original_layers:
			for prior:Dictionary in staged:prior.mesh.set_surface_override_material(prior.slot,prior.prior_override)
			r263_failed="actual current masonry assignment held"
			r263_textures.clear()
			return true
	for r:Dictionary in staged:
		var native_row:Dictionary=r.row
		native_row[r.material_key]=r.replacement
	r263_rows=staged
	r263_committed=true
	return true

func _r263_current(v)->bool:
	if not r263_committed or not current_visible_detail(v) or r263_rows.size()!=3 or r263_textures.size()!=2:return false
	var diffuse:Texture2D=v.r70_native_hd.textures.get("fort_wall_diff")
	for r:Dictionary in r263_rows:
		var n:MeshInstance3D=r.mesh
		var m:StandardMaterial3D=r.replacement
		if not is_instance_valid(n) or not n.is_visible_in_tree() or n.get_active_material(r.slot)!=m or n.mesh!=r.original_mesh or not n.global_transform.is_equal_approx(r.original_pose) or n.cast_shadow!=r.original_shadow or n.layers!=r.original_layers or m.albedo_texture!=diffuse or m.normal_texture!=r263_textures.normal or m.roughness_texture!=r263_textures.arm or m.ao_texture!=m.roughness_texture:return false
	return true

func _r263_expected_aux(v,role:String)->Texture2D:
	if r263_committed:return r263_textures.get(role)
	return v.r70_native_hd.textures.get("fort_wall_"+role)

func _r263_receipt(v)->Dictionary:
	var ready:bool=_r263_current(v)
	var rows:Array=[]
	if ready:
		for r:Dictionary in r263_rows:rows.append({"role":r.role,"triangles":r.triangles,"diffuse_pixels":2048,"normal_pixels":2048,"arm_pixels":2048,"same_original_mesh_pose_layers_shadows":true})
	return {"schema":"vc-r263-native-original-fort-masonry-private/1","actual_requested":_r263_requested() or _r263_default_four_material(v),"actual_private_flags_requested":_r263_requested(),"actual_default_four_material_admitted":_r263_default_four_material(v),"actual_current_bound":ready,"actual_roles":rows,"actual_source_aux_sha256":[R263_MAPS.normal.sha,R263_MAPS.arm.sha] if ready else [],"prior_derived_aux_pixels":1024,"actual_existing_diffuse_reused":ready,"error":r263_failed,"actual_raster":false,"phone_verified":false}

func _curtain_receipt(v,current:bool)->Array:
	var out:Array=[]
	if not current:return out
	for row:Dictionary in curtain_rows:
		var n:MeshInstance3D=row.mesh;var m:StandardMaterial3D=row.material
		if not is_instance_valid(n) or not n.is_visible_in_tree() or n.layers==0 or n.mesh!=Curtain.merged or n.get_active_material(row.slot)!=m or n.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:return []
		if m.albedo_texture!=v.r70_native_hd.textures.get("fort_wall_diff") or m.normal_texture!=_r263_expected_aux(v,"normal") or m.ao_texture!=_r263_expected_aux(v,"arm") or m.roughness_texture!=m.ao_texture:return []
		if not m.albedo_color.is_equal_approx(CURTAIN_COLOURS[row.slot]) or not m.uv1_triplanar or not m.uv1_world_triplanar:return []
		out.append({"slot":row.slot,"role":"wall" if row.slot==0 else "cap","diffuse_pixels":m.albedo_texture.get_width(),"normal_pixels":m.normal_texture.get_width(),"arm_pixels":m.ao_texture.get_width(),"tint":[m.albedo_color.r,m.albedo_color.g,m.albedo_color.b],"world_uv_scale":m.uv1_scale.x,"normal_scale":m.normal_scale,"mesh_triangles":2534})
	return out

func bind(v)->bool:
	if not _current_own_keep(v):return false
	if attempted:return is_instance_valid(donor)
	var p:Dictionary=v.sim.players[v.seat]
	if p.team!=0 or p.hp<=0. or not v.keep_views.has(v.seat):return false
	var holder:Node3D=v.keep_views[v.seat]
	var old:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
	if not is_instance_valid(old) or not _actual_old_mesh(old.mesh) or not old.is_visible_in_tree():return false
	attempted=true
	if old.mesh.get_aabb().position.distance_to(OLD_BOUNDS.position)>.0001 or old.mesh.get_aabb().size.distance_to(OLD_BOUNDS.size)>.0001:return _fail(null,"prior native query bounds mismatch")
	if old.layers==0 or old.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:return _fail(null,"prior query presentation not active")
	if not ResourceLoader.exists(Asset,"PackedScene"):return _fail(null,"exact converted asset not imported")
	var pack:=ResourceLoader.load(Asset,"PackedScene") as PackedScene
	if pack==null:return _fail(null,"exact converted asset not imported")
	var tree:=pack.instantiate() as Node3D
	if tree==null:return _fail(null,"exact donor tree unavailable")
	tree.name="R78DetailedWardenPresentation"
	# Temporarily attach hidden so Godot resolves actual node transforms; no
	# other native holder/geometry/collision changes before successful commit.
	tree.visible=false;old.add_child(tree)
	tree.transform=Transform3D.IDENTITY
	var info:=_inspect(tree)
	if info.is_empty():return _fail(tree,"actual donor triangles/material/bounds mismatch")
	var b:AABB=info.bounds
	var padding:=.985
	var factor:=padding*minf(OLD_BOUNDS.size.x/b.size.x,minf(OLD_BOUNDS.size.y/b.size.y,OLD_BOUNDS.size.z/b.size.z))
	if factor<=0. or not is_finite(factor):return _fail(tree,"uniform scale invalid")
	var center:=Vector3(b.get_center().x,b.position.y,b.get_center().z)
	var anchor:=Vector3(OLD_BOUNDS.get_center().x,OLD_BOUNDS.position.y,OLD_BOUNDS.get_center().z)
	tree.transform=Transform3D(Basis.from_scale(Vector3.ONE*factor),anchor-center*factor)
	var fitted:=AABB();var first:=true
	for point:Vector3 in _corners(b):
		var local:Vector3=tree.transform*point
		if first:fitted=AABB(local,Vector3.ZERO);first=false
		else:fitted=fitted.expand(local)
	if not OLD_BOUNDS.grow(.0002).encloses(fitted):return _fail(tree,"new art exceeds old native query volume")
	var footprint:Array=v.sim.civic_keep_footprint(v.seat)
	# 4P square mask: a dense sample at <=.20 logical world units verifies
	# the complete projected bounding rectangle, not just the four corners.
	for ix:int in range(ceili(fitted.size.x/.20)+1):
		for iz:int in range(ceili(fitted.size.z/.20)+1):
			var local:=Vector3(minf(fitted.position.x+ix*.20,fitted.end.x),fitted.position.y,minf(fitted.position.z+iz*.20,fitted.end.z))
			var world:Vector3=old.to_global(local)
			var cell:Vector2i=v.cell_at(world)
			if cell not in footprint or not _current_cell(v,cell):return _fail(tree,"authored art outside current occupied native footprint")
	# Preserve authentic dressed trim, dark apertures, portcullis wood/iron
	# and lead roof. Only separately authored structural stone_l1 gets the
	# already verified Poly Haven source maps; keep original fallback intact.
	var hd=v.r70_native_hd
	var diffuse:Texture2D=hd.exact_texture("fort_wall_diff")
	var normal:Texture2D=hd.exact_texture("fort_wall_normal")
	var arm:Texture2D=hd.exact_texture("fort_wall_arm")
	if diffuse==null or normal==null or arm==null:return _fail(tree,"native verified stone texture unavailable")
	var stone:Array[Dictionary]=[]
	for row:Dictionary in info.stone:
		var original_mat:StandardMaterial3D=row.original
		if original_mat.resource_name!="stone_l1" or original_mat.albedo_texture==null or original_mat.normal_texture==null:return _fail(tree,"actual Tevy stone surface role mismatch")
		var mat:=original_mat.duplicate() as StandardMaterial3D
		if mat==null:return _fail(tree,"stone clone unavailable")
		mat.albedo_texture=diffuse;mat.normal_texture=normal;mat.normal_enabled=true
		mat.roughness_texture=arm;mat.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		mat.ao_enabled=true;mat.ao_texture=arm;mat.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
		mat.metallic=0.;mat.metallic_texture=null;mat.roughness=.95;mat.normal_scale=.27
		mat.uv1_triplanar=true;mat.uv1_world_triplanar=true;mat.uv1_scale=Vector3.ONE*.8
		mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		row.mesh.set_surface_override_material(0,mat)
		if row.mesh.get_active_material(0)!=mat:return _fail(tree,"actual stone binding failed")
		stone.append({"mesh":row.mesh,"mat":mat})
	# Original geometry remains in tree, visible logical state unchanged:
	# the existing Precinct.ray_hit / stronghold_at visibility path still uses only it.
	# Rendering and shadows are relinquished ONLY after replacement succeeds.
	original=old;donor=tree;original_mesh=old.mesh;original_pose=old.global_transform
	original_layers=old.layers;original_shadow=old.cast_shadow
	for m:MeshInstance3D in info.meshes:
		m.layers=original_layers;m.cast_shadow=original_shadow
	old.layers=0;old.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tree.visible=true;actual_stone=stone;actual_roles=info.roles;native_bounds=fitted;fit_scale=factor
	model_id=v.sim.get_instance_id();reason=""
	_bind_curtain(holder,diffuse,normal,arm)
	return true

# Same actual native live predicate as the full readback. No cached
# camera, model, cell visibility or retained query geometry state.
func current_visible_detail(v)->bool:
	return Scope.active_view(v) and v.sim.get_instance_id()==model_id and is_instance_valid(original) and is_instance_valid(donor) and donor.is_visible_in_tree() and original.is_visible_in_tree() and original.mesh==original_mesh and original.global_transform.is_equal_approx(original_pose) and original.layers==0 and original.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and _current_own_keep(v) and v.sim.players[v.seat].hp>0.
func current_expected_detail(v,source_sha:String,triangles:int)->bool:
	return source_sha==AssetSHA and triangles==SOURCE_TRIANGLES and current_visible_detail(v)
func receipt(v)->Dictionary:
	var current:bool=current_visible_detail(v)
	var stone_rows:Array=[]
	if current:
		for row:Dictionary in actual_stone:
			var m:StandardMaterial3D=row.mat
			if is_instance_valid(row.mesh) and row.mesh.is_visible_in_tree() and row.mesh.get_active_material(0)==m and m.albedo_texture==v.r70_native_hd.textures.get("fort_wall_diff") and m.normal_texture==_r263_expected_aux(v,"normal") and m.ao_texture==_r263_expected_aux(v,"arm") and m.roughness_texture==m.ao_texture:
				stone_rows.append({"role":"stone_l1","diffuse_pixels":m.albedo_texture.get_width(),"normal_pixels":m.normal_texture.get_width(),"arm_pixels":m.ao_texture.get_width(),"diffuse_sha256":HD.PINS.fort_wall_diff.sha})
	return {"schema":"vc-r78-native-detailed-keep-bindings/1","actual_visible_detail":current,"own_seat":v.seat if current else null,"asset_path":Asset if current else null,"source_asset_sha256":AssetSHA if current else null,"source_triangles":SOURCE_TRIANGLES if current else 0,"old_query_triangles":OLD_TRIANGLES if current else 0,"actual_mesh_roles":actual_roles if current else {},"uniform_fit_scale":fit_scale if current else null,"actual_native_local_bounds":[native_bounds.position.x,native_bounds.position.y,native_bounds.position.z,native_bounds.size.x,native_bounds.size.y,native_bounds.size.z] if current else [],"original_visible_query_body_retained":current,"native_2k_structural_slots":stone_rows,"binding_error":reason,"actual_curtain_masonry":_curtain_receipt(v,current),"curtain_binding_error":curtain_reason,"r263_original_fort_masonry":_r263_receipt(v),"r278_authentic_round_shoulders":_r278_receipt(v),"r286_dressed_stone_crown":_r286_crown_readback(v),"actual_raster_verified":false,"phone_verified":false}
