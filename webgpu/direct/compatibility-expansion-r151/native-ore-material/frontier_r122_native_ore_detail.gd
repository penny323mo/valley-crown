extends RefCounted
## Exact native 4P home-ore presentation. Original stock, geometry, fog,
## quantity and original inspection geometry authority remain unchanged.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Photo=preload("res://frontier_realm_photo_ore.gd")
const ROOT="res://art/native-r122-ore/"
const DONOR_SHA="26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74"
const MAX_ACTIVE=2
# Genuine Poly Haven weathered rock, not an iron ore specimen scan.
# Mineral-reading cool charcoal finish, preserve the exact photo streaks.
const R151_MATERIAL_PROFILE="vc-r151-native-weathered-mineral-rock-private/1"
const R151_ROCK_TINT=Color(.73,.90,1.16)
const R151_NORMAL_STRENGTH=1.0
const R151_ROCK_SPECULAR=.38
const R151_AO_DIRECT_AFFECT=.35
const QUERY_META="r122_original_ore_inspection_pose"
const PINS={"diff":{"file":"boulder_01_diff_2k.jpg.bin","sha":"90bbaa17c1fe0254d2b0b6e5148264fa834953a72724d566f14af029eebe3ca3","bytes":3672483,"size":2048},"normal":{"file":"boulder_01_nor_gl_1k.jpg.bin","sha":"0810cf6e89d89bb6eb065b4d2e2855288f5dcbd2c15c6e40ab90d462021b50aa","bytes":1183552,"size":1024},"arm":{"file":"boulder_01_arm_1k.jpg.bin","sha":"c57187c5746b6be913fa53846cb44ff78743e7ca5000f131c9627b99563c2b87","bytes":659386,"size":1024}}
var textures:Dictionary={}
var bound:Dictionary={}
var source_material:StandardMaterial3D
var verified_mesh:Mesh
var model_id:int=0
var last_frame:int=-1
var error:String=""
func _restore(id:int)->void:
	var row:Dictionary=bound[id]
	var n:MeshInstance3D=row.node
	if is_instance_valid(n) and n.mesh==row.mesh and n.has_meta(QUERY_META) and n.get_meta(QUERY_META,null)==row.old_pose:
		if n.material_override==source_material:n.material_override=row.old_material
		if n.transform==row.new_pose:n.transform=row.old_pose
		n.remove_meta(QUERY_META)
	bound.erase(id)
func reset()->void:
	for id:int in bound.keys():_restore(id)
	bound.clear();textures.clear();source_material=null;verified_mesh=null;last_frame=-1;model_id=0;error=""
func _read(role:String)->bool:
	var pin:Dictionary=PINS[role]
	var path:String=ROOT+pin.file
	var raw:=FileAccess.get_file_as_bytes(path)
	if raw.size()!=pin.bytes or FileAccess.get_sha256(path)!=pin.sha:return false
	var im:=Image.new()
	if im.load_jpg_from_buffer(raw)!=OK or im.get_size()!=Vector2i(pin.size,pin.size) or im.generate_mipmaps(role=="normal")!=OK:return false
	var tex:=ImageTexture.create_from_image(im)
	if tex==null or tex.get_width()!=pin.size or tex.get_height()!=pin.size:return false
	tex.resource_name="R122 same photogrammetry source "+role+" "+str(pin.sha)
	textures[role]=tex
	return true
func _current(v,c:Vector2i)->bool:
	return v.visible_now(c) and v.sim._visible(v.seat,c)
func _original_pose(mesh:Mesh,id:int)->Transform3D:
	var b:=mesh.get_aabb()
	var sc:=Vector3(1.48,.78,1.39)/b.size
	var basis:=Basis(Vector3.UP,.17+(id%3)*.37)*Basis.from_scale(sc)
	var center:=Vector3(b.get_center().x,b.position.y,b.get_center().z)
	return Transform3D(basis,-(basis*center))
func _eligible(v,id:int)->Dictionary:
	# No hidden stock or material read. Only this seat's original home ore.
	if id<0 or id>=v.sim.stock.size() or id not in v.sim.players[v.seat].stocks or not v.resource_views.has(id):return {}
	var s:Dictionary=v.sim.stock[id]
	if not _current(v,s.pos):return {}
	if s.id!=id or s.owner!=v.seat or s.kind!=2 or s.left<=0 or s.source>=0 or s.has("farm_site") or s.has("woodlot_site"):return {}
	var mask:Array=v.sim.map.stock_mask.get(s.pos,[])
	if mask.size()!=9 or not mask.has(s.pos):return {}
	for y:int in range(-1,2):
		for x:int in range(-1,2):
			var c:Vector2i=s.pos+Vector2i(x,y)
			if not mask.has(c) or not _current(v,c) or not v.sim.map.stock_cover.has(v.sim.map.index(c)):return {}
	var holders:Array=v.resource_views[id]
	if holders.size()!=1:return {}
	var h:=holders[0] as Node3D
	if h==null or not h.is_visible_in_tree() or h.get_parent()!=v.world or not h.position.is_equal_approx(v.where(s.pos)) or not h.has_meta("realm_stock_photo") or not h.has_meta("realm_stock_original"):return {}
	var n:=h.get_meta("realm_stock_photo") as MeshInstance3D
	var old:=h.get_meta("realm_stock_original") as MeshInstance3D
	if n==null or old==null or n.get_parent()!=h or old.get_parent()!=h or not n.is_visible_in_tree() or old.is_visible_in_tree() or not n.has_meta("realm_photo_ore") or n.name!="PhotogrammetryIronOutcrop" or n.mesh==null or n.mesh!=Photo.mesh or n.mesh.get_surface_count()!=1:return {}
	var source:=n.mesh.surface_get_material(0) as StandardMaterial3D
	if source==null or source.resource_name!="boulder_01" or source.albedo_texture==null or source.albedo_texture.get_size()!=Vector2(512,512) or source.normal_texture==null or source.normal_texture.get_size()!=Vector2(512,512) or source.roughness_texture==null or source.roughness_texture.get_size()!=Vector2(512,512):return {}
	if n.mesh!=verified_mesh:
		# Mesh is shared/immutable; check the actual source geometry once
		# per model, not copy all indexed arrays every render frame.
		var a:Array=n.mesh.surface_get_arrays(0)
		if a[Mesh.ARRAY_VERTEX].size()!=2520 or a[Mesh.ARRAY_INDEX].size()!=6120 or a[Mesh.ARRAY_TEX_UV].size()!=2520:return {}
		var b:=n.mesh.get_aabb()
		if not b.position.is_equal_approx(Vector3(-.5581485,0.,-.526)) or not b.size.is_equal_approx(Vector3(1.116297,.5447273,1.052)):return {}
		verified_mesh=n.mesh
	var original:=_original_pose(n.mesh,id)
	if bound.has(id):
		var previous:Dictionary=bound[id]
		if n!=previous.node or n.mesh!=previous.mesh or n.material_override!=source_material or not n.transform.is_equal_approx(previous.new_pose) or not n.has_meta(QUERY_META) or n.get_meta(QUERY_META,null)!=previous.old_pose:return {}
	elif n.material_override!=Photo.finish or not n.transform.is_equal_approx(original) or n.has_meta(QUERY_META):return {}
	var center:Vector3=h.global_position
	var screen:Vector2=v.camera.unproject_position(center+Vector3.UP*.4)
	if v.camera.is_position_behind(center) or not v.get_viewport().get_visible_rect().has_point(screen):return {}
	return {"id":id,"node":n,"holder":h,"fallback":old,"mask":mask.duplicate(),"center":center,"original":original,"rank":screen.distance_to(v.get_viewport().get_visible_rect().get_center())}
func _fit(rec:Dictionary,pose:Transform3D)->bool:
	# Exact whole 3x3 square stock mask above: every point in this
	# conservative transformed AABB lies inside the existing mask.
	var n:MeshInstance3D=rec.node
	var a:=n.mesh.get_aabb()
	var parent_pose:Transform3D=rec.holder.global_transform
	for i:int in range(8):
		var pos:Vector3=parent_pose*pose*a.get_endpoint(i)
		if absf(pos.x-rec.center.x)>1.215 or absf(pos.z-rec.center.z)>1.215 or pos.y<rec.center.y-.0002:return false
	return true
func _pose(rec:Dictionary)->Transform3D:
	var old:Transform3D=rec.original
	var n:MeshInstance3D=rec.node
	var b:=n.mesh.get_aabb()
	var center:=Vector3(b.get_center().x,b.position.y,b.get_center().z)
	for scale:Vector3 in [Vector3(1.18,1.40,1.18),Vector3(1.10,1.30,1.10)]:
		var basis:Basis=old.basis*Basis.from_scale(scale)
		var next:=Transform3D(basis,old.origin+old.basis*center-basis*center)
		if _fit(rec,next):return next
	return old
func _material()->StandardMaterial3D:
	if source_material!=null:return source_material
	var m:=Photo.finish.duplicate() as StandardMaterial3D
	if m==null:return null
	# Exact same original photogrammetry UV, less exaggerated blue tint.
	# This is actual stone photography with rusty mineral streaks, not
	# proof that it is a scanned specimen of hematite.
	m.albedo_texture=textures.diff;m.normal_texture=textures.normal
	m.roughness_texture=textures.arm;m.ao_texture=textures.arm
	m.normal_enabled=true;m.normal_scale=R151_NORMAL_STRENGTH;m.ao_enabled=true
	# Source normal is matched to the original scan and UV, not synthetic
	# displacement. Authored AO crevices affect a modest fraction of the
	# existing key light as well as ambient, without adding a shadow caster.
	m.ao_light_affect=R151_AO_DIRECT_AFFECT
	m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	m.metallic=0.;m.metallic_texture=null;m.roughness=1.
	m.metallic_specular=R151_ROCK_SPECULAR;m.albedo_color=R151_ROCK_TINT
	m.shading_mode=BaseMaterial3D.SHADING_MODE_PER_PIXEL
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	source_material=m
	return m
func tick(v)->void:
	if not Scope.active_view(v):return
	if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
	if v.sim.ticks<26 or not error.is_empty():return
	for id:int in bound.keys():
		if _eligible(v,id).is_empty():_restore(id)
	var candidates:Array=[]
	for id:int in v.sim.players[v.seat].stocks:
		var rec:=_eligible(v,id)
		if not rec.is_empty():candidates.append(rec)
	candidates.sort_custom(func(a,b):return a.id<b.id if is_equal_approx(a.rank,b.rank) else a.rank<b.rank)
	var picked:Array=candidates.slice(0,MAX_ACTIVE)
	var wanted:Array=picked.map(func(a):return a.id)
	for id:int in bound.keys():
		if id not in wanted:_restore(id)
	if picked.is_empty():return
	var frame:int=Engine.get_process_frames()
	if frame==last_frame:return
	for role:String in ["diff","normal","arm"]:
		if not textures.has(role):
			last_frame=frame
			if not _read(role):error="exact same donor map held: "+role;textures.clear()
			return
	var m:=_material()
	if m==null:error="exact ore material held";return
	for rec:Dictionary in picked:
		var id:int=rec.id
		if bound.has(id):continue
		var n:MeshInstance3D=rec.node
		var old_pose:Transform3D=n.transform
		var new_pose:=_pose(rec)
		if not _fit(rec,new_pose):continue
		last_frame=frame
		bound[id]={"node":n,"mesh":n.mesh,"old_pose":old_pose,"new_pose":new_pose,"old_material":n.material_override}
		# Query helper reads this exact previous local pose, preserving the
		# old screen-space body fallback. Normal cell gathering unaffected.
		n.set_meta(QUERY_META,old_pose)
		n.transform=new_pose;n.material_override=m
		if n.material_override!=m or n.transform!=new_pose or n.mesh!=bound[id].mesh:
			_restore(id);error="actual ore visual replacement held"
		return

func _r123_project(v,n:MeshInstance3D,pose:Transform3D)->Dictionary:
	var box:=n.mesh.get_aabb()
	var rect:=Rect2()
	for i:int in range(8):
		var p:Vector3=pose*box.get_endpoint(i)
		if v.camera.is_position_behind(p):return {"actual":false,"rect":[]}
		var screen:Vector2=v.camera.unproject_position(p)
		if not screen.is_finite():return {"actual":false,"rect":[]}
		rect=Rect2(screen,Vector2.ZERO) if i==0 else rect.expand(screen)
	return {"actual":rect.size.x>0. and rect.size.y>0.,"rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"native_rect":rect}

func _r123_crop_witness(v,rec:Dictionary,old:Dictionary)->Dictionary:
	var n:MeshInstance3D=rec.node
	var visual:=_r123_project(v,n,n.global_transform)
	var original:=_r123_project(v,n,rec.holder.global_transform*old.old_pose)
	var viewport:Rect2=v.get_viewport().get_visible_rect()
	var hud:Dictionary=v.r70_native_hud_receipt()
	var overlaps:Array=[]
	var inside:bool=visual.actual and viewport.encloses(visual.native_rect)
	if visual.actual and hud.get("actual_mounted",false):
		for key:String in hud.get("actual_controls",{}):
			var row:Dictionary=hud.actual_controls[key]
			if not row.get("visible",false):continue
			var rr:Array=row.get("rect",[])
			if rr.size()!=4:continue
			var r:=Rect2(rr[0],rr[1],rr[2],rr[3])
			if visual.native_rect.intersects(r):overlaps.append(key)
	return {"projection_space":"native_logical_viewport_not_raster","actual_projected_visual_rect":visual.rect,"actual_projected_original_query_rect":original.rect,"actual_viewport_rect":[viewport.position.x,viewport.position.y,viewport.size.x,viewport.size.y],"actual_projected_visual_in_viewport":inside,"actual_native_hud_observed":hud.get("actual_mounted",false),"actual_projected_hud_overlaps":overlaps,"actual_projected_visual_hud_clear":inside and hud.get("actual_mounted",false) and overlaps.is_empty()}

func receipt(v)->Dictionary:
	var rows:Array=[]
	if Scope.active_view(v) and model_id==v.sim.get_instance_id():
		for id:int in bound:
			var rec:=_eligible(v,id)
			if rec.is_empty():continue
			var n:MeshInstance3D=rec.node
			var old:Dictionary=bound[id]
			if n.material_override!=source_material or n.mesh!=old.mesh or not n.has_meta(QUERY_META) or n.get_meta(QUERY_META,null)!=old.old_pose or not _fit(rec,n.transform):continue
			if source_material.albedo_texture!=textures.diff or source_material.normal_texture!=textures.normal or source_material.ao_texture!=textures.arm or source_material.roughness_texture!=textures.arm:continue
			var mask:Array=[]
			for c:Vector2i in rec.mask:mask.append([c.x,c.y])
			var scale_before:Vector3=old.old_pose.basis.get_scale()
			var scale_after:Vector3=n.transform.basis.get_scale()
			rows.append({"id":id,"kind":2,"owner":v.seat,"left":v.sim.stock[id].left,"actual_native_current_mask":mask,"source_glb_sha256":DONOR_SHA,"same_actual_mesh":true,"actual_triangles":2040,"original_query_pose_retained":true,"original_fallback_retained":is_instance_valid(rec.fallback),"actual_visual_scale_ratio":[scale_after.x/scale_before.x,scale_after.y/scale_before.y,scale_after.z/scale_before.z],"actual_diffuse_pixels":source_material.albedo_texture.get_width(),"actual_normal_pixels":source_material.normal_texture.get_width(),"actual_arm_pixels":source_material.ao_texture.get_width(),"actual_r151_material_properties":{"profile":R151_MATERIAL_PROFILE,"actually_bound":source_material.albedo_color.is_equal_approx(R151_ROCK_TINT) and is_equal_approx(source_material.normal_scale,R151_NORMAL_STRENGTH) and is_equal_approx(source_material.metallic_specular,R151_ROCK_SPECULAR) and is_equal_approx(source_material.ao_light_affect,R151_AO_DIRECT_AFFECT) and source_material.shading_mode==BaseMaterial3D.SHADING_MODE_PER_PIXEL and is_zero_approx(source_material.metallic),"actual_tint":[source_material.albedo_color.r,source_material.albedo_color.g,source_material.albedo_color.b],"actual_normal_strength":source_material.normal_scale,"actual_ao_direct_affect":source_material.ao_light_affect,"actual_specular":source_material.metallic_specular,"actual_metallic":source_material.metallic,"actual_shading_mode":int(source_material.shading_mode),"actual_source_roughness_multiplier":source_material.roughness,"actual_raster_verified":false},"source_pins":PINS.duplicate(true),"actual_crop_witness":_r123_crop_witness(v,rec,old)})
	return {"schema":"vc-r122-native-ore-detail/1","actual_current_ore_rows":rows,"shared_map_count":textures.size(),"error":error,"bound_max":MAX_ACTIVE,"actual_raster_verified":false,"public_quality_admitted":false}
