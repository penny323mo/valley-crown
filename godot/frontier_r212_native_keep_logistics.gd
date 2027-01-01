extends RefCounted
## Scoped authentic medieval courtyard logistics. Actual own keep occupied
## footprint only, no gameplay node, collider, target, resource or saved
## state. Complete actual source props independently admit or stay hidden.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Curtain=preload("res://frontier_realm_curtain_compound.gd")
const SOURCES={"sacks":{"path":"res://art/native-r102-civic/tevy-medieval-tavern-lod0-standard.glb","sha":"de6b1816a8d3fef08d70024cc4421477087337203a67b8be4fc842ff8730d17b"},"grindstone":{"path":"res://art/native-r121-forge/tevy-blacksmith-forge-lod0-standard.glb","sha":"0ee382e9f4f25b083440605708fd15ea5e203861858d9e046f1ac9389a5bb533"}}
const STAND_PARTS={"grindstone_dressed":{"role":"dressed","triangles":108},"grindstone_iron":{"role":"iron","triangles":32},"grindstone_wood":{"role":"wood","triangles":76}}
# Local gate shoulders and side yards in fixed authored keep frame.
# Not automatically legal: each current candidate passes exact bounds,
# visibility, native footprint and gate/actor/query checks below.
const ANCHORS=[Vector2(-2.62,1.95),Vector2(2.62,1.95),Vector2(-2.57,-.80),Vector2(2.57,-.80),Vector2(-2.31,-2.37),Vector2(2.31,-2.37),Vector2(-1.65,2.65),Vector2(1.65,2.65)]
var model_id:int=0
var last_frame:int=-1
var next_probe:int=0
var node:Node3D
var ready:Dictionary={}
var mounted:Dictionary={}
var holds:Dictionary={}
func reset()->void:
	if is_instance_valid(node):node.hide();node.queue_free()
	node=null;model_id=0;last_frame=-1;next_probe=0;ready.clear();mounted.clear();holds.clear()
func _active(v)->bool:
	return Scope.active_view(v) and v.r78_detailed_keep.current_visible_detail(v) and v.sim.players[v.seat].team==0 and v.sim.players[v.seat].hp>0. and v.keep_views.has(v.seat) and not v.sim.map.hex and v.camera.projection==Camera3D.PROJECTION_ORTHOGONAL
func _current(v,c:Vector2i)->bool:return v.visible_now(c) and v.sim._visible(v.seat,c)
func _corners(bounds:AABB)->Array[Vector3]:
	var out:Array[Vector3]=[]
	for i:int in range(8):out.append(bounds.get_endpoint(i))
	return out
func _material_ready(v,kind:String)->bool:
	if kind=="sacks":
		var t:Dictionary=v.r83_worker_detail.cloth_textures
		var d:Texture2D=t.get("diff");var n:Texture2D=t.get("normal")
		return d!=null and n!=null and d.get_size()==Vector2(2048.,2052.) and n.get_size()==Vector2(1024.,1026.)
	var t:Dictionary=v.r82_native_architecture.textures
	var d:Texture2D=t.get("timber_diff");var n:Texture2D=t.get("timber_normal");var a:Texture2D=t.get("timber_arm")
	return d!=null and n!=null and a!=null and d.get_size()==Vector2(2048.,2048.) and n.get_size()==Vector2(1024.,1024.) and a.get_size()==Vector2(1024.,1024.)
func _finish(v,kind:String,role:String,src:StandardMaterial3D)->StandardMaterial3D:
	if kind=="grindstone" and role!="wood":return src # exact original dressed wheel and iron; no fake masonry UV.
	var m:=src.duplicate() as StandardMaterial3D
	if m==null:return null
	m.uv1_triplanar=true;m.uv1_world_triplanar=true
	m.uv1_triplanar_sharpness=4.
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	m.metallic=0.;m.metallic_texture=null;m.normal_enabled=true
	if kind=="sacks":
		# Genuine same already verified cloth source as native workers; coarse
		# flax weave is coherent for sackcloth. Do not reinterpret old atlas AO.
		m.albedo_texture=v.r83_worker_detail.cloth_textures["diff"]
		m.normal_texture=v.r83_worker_detail.cloth_textures["normal"]
		m.ao_enabled=false;m.ao_texture=null;m.roughness_texture=null
		m.albedo_color=Color(.70,.57,.39);m.roughness=.95;m.normal_scale=.38
		m.uv1_scale=Vector3.ONE*5.0
	else:
		var t:Dictionary=v.r82_native_architecture.textures
		m.albedo_texture=t["timber_diff"];m.normal_texture=t["timber_normal"]
		m.ao_enabled=true;m.ao_texture=t["timber_arm"];m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
		m.roughness_texture=m.ao_texture;m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		m.albedo_color=Color(.86,.80,.70);m.roughness=.94;m.normal_scale=.32
		m.uv1_scale=Vector3.ONE*1.8
	return m
func _source_part(v,kind:String,m:MeshInstance3D,role:String,tri:int,pose:Transform3D)->Dictionary:
	if m==null or not m.mesh is ArrayMesh or m.mesh.get_surface_count()!=1:return {}
	var raw:=m.mesh as ArrayMesh
	if raw.surface_get_array_index_len(0)!=tri*3:return {}
	var src:=m.get_active_material(0) as StandardMaterial3D
	if src==null or src.resource_name!=role or src.albedo_texture==null or src.normal_texture==null:return {}
	if kind=="sacks" and (src.albedo_texture.get_size()!=Vector2(256.,256.) or src.normal_texture.get_size()!=Vector2(256.,256.)):return {}
	var finish:=_finish(v,kind,role,src)
	if finish==null:return {}
	return {"name":String(m.name),"role":role,"mesh":m.mesh,"pose":pose,"material":finish,"source_material":src,"triangles":tri}
func _load(v,kind:String)->bool:
	var pin:Dictionary=SOURCES[kind]
	if FileAccess.get_sha256(pin.path)!=pin.sha or not ResourceLoader.exists(pin.path,"PackedScene"):holds[kind]="exact licensed donor unavailable";return false
	var packed:=ResourceLoader.load(pin.path,"PackedScene") as PackedScene
	if packed==null:holds[kind]="exact licensed donor import missing";return false
	var root:=packed.instantiate() as Node3D
	if root==null:return false
	var parts:Array[Dictionary]=[]
	if kind=="sacks":
		var sack:=root.find_child("body_sack",true,false) as MeshInstance3D
		var row:=_source_part(v,kind,sack,"sack",392,Transform3D.IDENTITY)
		if not row.is_empty():parts.append(row)
	else:
		var stand:=root.find_child("grindstone",true,false) as Node3D
		if stand!=null:
			for part:String in STAND_PARTS:
				var m:=stand.get_node_or_null(NodePath(part)) as MeshInstance3D
				var p:Dictionary=STAND_PARTS[part]
				if m==null:continue
				var row:=_source_part(v,kind,m,p.role,p.triangles,m.transform)
				if not row.is_empty():parts.append(row)
	root.free()
	if parts.size()!=(1 if kind=="sacks" else 3):holds[kind]="actual named mesh/triangle/material partition mismatch";return false
	var bounds:=AABB();var first:bool=true
	for r:Dictionary in parts:
		for q:Vector3 in _corners(r.mesh.get_aabb()):
			var p:Vector3=r.pose*q
			if first:bounds=AABB(p,Vector3.ZERO);first=false
			else:bounds=bounds.expand(p)
	if minf(bounds.size.x,bounds.size.z)<=.001 or bounds.size.y<=.001:holds[kind]="actual donor bounds invalid";return false
	ready[kind]={"parts":parts,"bounds":bounds}
	return true
func _body_rect(mesh:MeshInstance3D)->Rect2:
	var bounds:AABB=mesh.mesh.get_aabb()
	var first:bool=true
	var r:=Rect2()
	for q:Vector3 in _corners(bounds):
		var p:Vector3=mesh.global_transform*q
		var xz:=Vector2(p.x,p.z)
		if first:r=Rect2(xz,Vector2.ZERO);first=false
		else:r=r.expand(xz)
	return r
func _current_geometry(v)->Array[Rect2]:
	var out:Array[Rect2]=[]
	# Actual live donor and actual optional curtain only. The original
	# query mesh remains untouched. Flat courtyard paving isn't obstacle.
	for n:Node in v.r78_detailed_keep.donor.find_children("*","MeshInstance3D",true,false):
		var m:=n as MeshInstance3D
		if m!=null and m.mesh!=null and m.is_visible_in_tree() and m.layers!=0 and m.mesh.get_aabb().size.y>.08:out.append(_body_rect(m))
	var holder:Node3D=v.keep_views[v.seat]
	var curtain:=holder.get_node_or_null(Curtain.NODE_NAME) as MeshInstance3D
	if curtain!=null and curtain.mesh!=null and curtain.is_visible_in_tree():out.append(_body_rect(curtain))
	# Any other real visible nonflat mesh in this native holder (not the
	# old invisible query or the same donor descendants) is protected.
	for n:Node in holder.find_children("*","MeshInstance3D",true,false):
		var m:=n as MeshInstance3D
		if m==null or m==curtain or m==v.r78_detailed_keep.original or v.r78_detailed_keep.donor.is_ancestor_of(m) or m.mesh==null or m.layers==0 or not m.is_visible_in_tree():continue
		if m.mesh.get_aabb().size.y>.08:out.append(_body_rect(m))
	return out
func _candidate_pose(v,kind:String,local:Vector2)->Transform3D:
	var data:Dictionary=ready[kind];var box:AABB=data.bounds
	var target_width:float=.92 if kind=="sacks" else .70
	var target_height:float=.55 if kind=="sacks" else .66
	var factor:float=minf(target_width/maxf(box.size.x,box.size.z),target_height/box.size.y)
	var holder:Node3D=v.keep_views[v.seat]
	var yaw:float=atan2(holder.global_transform.basis.z.x,holder.global_transform.basis.z.z)
	# Ground sacks oriented along the wall; stand rotated relative to same
	# true gate axis. One uniform scale preserves genuine source proportions.
	var rotation:=Basis(Vector3.UP,yaw+(PI*.5 if local.x>0. else -PI*.5))*Basis.from_scale(Vector3.ONE*factor)
	var at:Vector3=holder.to_global(Vector3(local.x,.012,local.y))
	var base:=Vector3(box.get_center().x,box.position.y,box.get_center().z)
	return Transform3D(rotation,at-rotation*base)
func _safe_pose(v,kind:String,pose:Transform3D)->Dictionary:
	if not _active(v) or v.product_landscape==null or not v.pending.is_empty() or v.rally_mode:return {}
	var fp:Array=v.sim.civic_keep_footprint(v.seat)
	if fp.size()!=81 or not fp.all(func(c):return _current(v,c)):return {}
	var box:AABB=ready[kind].bounds
	var lo:=Vector2(INF,INF);var hi:=Vector2(-INF,-INF)
	var minc:=Vector2i(2147483647,2147483647);var maxc:=Vector2i(-2147483647,-2147483647)
	var screen:Rect2=v.get_viewport().get_visible_rect().grow(-4.)
	# Physical and projected ground support of entire real oriented AABB,
	# not just center. No prop may visually cover an exterior query/actor.
	for q:Vector3 in _corners(box):
		var p:Vector3=pose*q
		if v.camera.is_position_behind(p):return {}
		var sp:Vector2=v.camera.unproject_position(p)
		if not screen.has_point(sp):return {}
		lo=lo.min(Vector2(p.x,p.z));hi=hi.max(Vector2(p.x,p.z))
		var projection:Vector3=v.ground_on_screen(sp)
		for world:Vector3 in [p,projection]:
			var c:Vector2i=v.cell_at(world)
			minc=minc.min(c);maxc=maxc.max(c)
	if maxc.x-minc.x>2 or maxc.y-minc.y>2:return {}
	var support:Array[Vector2i]=[]
	var map=v.sim.map
	var land=v.product_landscape
	if land.apron_cells.size()!=map.width*map.width:return {}
	for y:int in range(minc.y,maxc.y+1):
		for x:int in range(minc.x,maxc.x+1):
			var c:=Vector2i(x,y)
			if c not in fp or not _current(v,c) or map.static_solid[map.index(c)]==0 or map.artery_cells.has(c) or int(map.stock_cover.get(map.index(c),0))>0 or land.apron_cells[map.index(c)]!=0:return {}
			support.append(c)
	for a:Dictionary in v.sim.r435_exposed_people():
		var c:Vector2i=a.pos
		if not _current(v,c) or a.hp<=0.:continue
		if support.any(func(q):return map.distance(q-c)<=1):return {}
	var physical:=Rect2(lo,hi-lo)
	# Existing visible tower/curtain footprints must not intersect; actual
	# original gate axis center also stays empty even if visually open.
	var holder:Node3D=v.keep_views[v.seat]
	var local:Vector3=holder.to_local(Vector3(physical.get_center().x,holder.global_position.y,physical.get_center().y))
	if absf(local.x)<1.25 and local.z>0.:return {}
	for rect:Rect2 in _current_geometry(v):
		if physical.grow(.10).intersects(rect):return {}
	for other:String in mounted:
		if other!=kind and physical.grow(.14).intersects(mounted[other].rect):return {}
	return {"support":support,"rect":physical}
func _mount(v,kind:String,pose:Transform3D,check:Dictionary)->void:
	if not is_instance_valid(node):
		node=Node3D.new();node.name="R212ActualOwnKeepLogistics";v.world.add_child(node)
	var holder:=Node3D.new();holder.name="Logistics_"+kind
	holder.hide();node.add_child(holder);holder.global_transform=pose
	var data:Dictionary=ready[kind]
	for part:Dictionary in data.parts:
		var mesh:=MeshInstance3D.new();mesh.name=part.name;mesh.mesh=part.mesh
		mesh.set_surface_override_material(0,part.material);mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(mesh);mesh.transform=part.pose
	holder.show()
	mounted[kind]={"node":holder,"pose":pose,"rect":check.rect,"support":check.support}
func tick(v)->void:
	if not _active(v):
		if is_instance_valid(node):node.hide()
		return
	if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
	if not v.pending.is_empty() or v.rally_mode:
		if is_instance_valid(node):node.hide()
		return
	if is_instance_valid(node):node.show()
	# Revalidate real projected support and source binding on every native
	# refresh. No actor/order/keep state changes. Retire immediately if
	# current sight, camera, actor or placement context ceases to qualify.
	for kind:String in mounted.keys():
		var row:Dictionary=mounted[kind]
		var check:=_safe_pose(v,kind,row.pose)
		if check.is_empty():
			if is_instance_valid(row.node):row.node.hide();row.node.queue_free()
			mounted.erase(kind)
		else:row.support=check.support
	if v.sim.ticks<60 or v.sim.ticks<next_probe:return
	var frame:int=Engine.get_process_frames()
	if last_frame==frame:return
	last_frame=frame
	for kind:String in ["sacks","grindstone"]:
		if mounted.has(kind) or holds.has(kind):continue
		if not _material_ready(v,kind):continue
		if not ready.has(kind):
			_load(v,kind);return # only one exact licensed source stage per frame
		for local:Vector2 in ANCHORS:
			var pose:=_candidate_pose(v,kind,local)
			var check:=_safe_pose(v,kind,pose)
			if not check.is_empty():
				_mount(v,kind,pose,check);return
	next_probe=v.sim.ticks+12
func receipt(v)->Dictionary:
	var rows:Array=[]
	if _active(v):
		for kind:String in mounted:
			var row:Dictionary=mounted[kind]
			if not is_instance_valid(row.node) or not row.node.is_visible_in_tree() or _safe_pose(v,kind,row.pose).is_empty():continue
			var actual_parts:Array=[]
			for child:Node in row.node.get_children():
				if not child is MeshInstance3D:continue
				var m:MeshInstance3D=child
				for src:Dictionary in ready[kind].parts:
					if m.name!=src.name or m.mesh!=src.mesh or m.get_active_material(0)!=src.material:continue
					var mat:StandardMaterial3D=src.material
					actual_parts.append({"actual_source_node":src.name,"role":src.role,"authored_triangles":src.triangles,"actual_color_dimensions":[mat.albedo_texture.get_width(),mat.albedo_texture.get_height()],"actual_normal_dimensions":[mat.normal_texture.get_width(),mat.normal_texture.get_height()]})
			if actual_parts.size()!=ready[kind].parts.size():continue
			rows.append({"role":kind,"actual_source_sha256":SOURCES[kind].sha,"actual_parts":actual_parts,"actual_current_occupied_projected_cells":row.support.map(func(c):return [c.x,c.y]),"actual_world_bounds":[row.rect.position.x,row.rect.position.y,row.rect.size.x,row.rect.size.y]})
	return {"schema":"vc-r212-native-owned-keep-logistics-private/1","actual_current_props":rows,"actual_source_holds":holds.duplicate(true),"actual_current_keep_query_unchanged":_active(v),"actual_genuine_source_only":true,"max_props":2,"max_authored_triangles":608,"new_collision_resource_or_target":false,"actual_gpu_raster_verified":false,"phone_verified":false}
