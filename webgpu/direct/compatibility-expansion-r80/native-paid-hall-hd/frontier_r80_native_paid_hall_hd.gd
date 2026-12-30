extends RefCounted
## Exact 4P native paid hall art. No mesh/physics/geometry/rule changes.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const FOLDER="res://art/native-r80-paid-halls/"
const OLD_SLATE="res://art/strongholds/castle-keep-lod_slate.jpg"
const OLD_SLATE_NORMAL="res://art/strongholds/castle-keep-lod_slate_normal.jpg"
const HOLDER="CompactAuthenticProductionArchitecture"
const PINS:Dictionary={"timber_diff":{"file":"medieval_wood_diff_2k.jpg.bin","sha":"90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413","bytes":3034644,"size":2048},"timber_normal":{"file":"medieval_wood_nor_gl_r66_1k.jpg.bin","sha":"2e030a3d124249ba6e5a9f7bd4b44c59dd612e33502597dbb5452cfb3e1d9d99","bytes":911787,"size":1024},"timber_arm":{"file":"medieval_wood_arm_r66_1k.jpg.bin","sha":"24c4fe3f0089cc554763e730ba74dd859708524d2fb5fdc7ed6b5b8f67c55095","bytes":569729,"size":1024},"roof_diff":{"file":"roof_slates_02_diff_2k.jpg.bin","sha":"5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4","bytes":1838933,"size":2048},"roof_normal":{"file":"roof_slates_02_nor_gl_r66_1k.jpg.bin","sha":"aa776f439d73918958eb7e33700fb8423232d56272edfe14508b97ceb3a23b5b","bytes":1021304,"size":1024},"roof_arm":{"file":"roof_slates_02_arm_r66_1k.jpg.bin","sha":"057f0be2136690ea9cc141829a56f144021f004337662bd877a636e1434d0568","bytes":681275,"size":1024}}
const ROLES:Array[String]=["diff","normal","arm"]
var textures:Dictionary={}
var material_cache:Dictionary={}
var bound:Dictionary={}
var failed:Dictionary={}
var errors:Dictionary={}
var model_id:int=0
var next_probe:int=0

func reset()->void:
	for rows:Array in bound.values():
		for row:Dictionary in rows:
			if is_instance_valid(row.mesh) and row.mesh.get_active_material(row.slot)==row.material:
				row.mesh.set_surface_override_material(row.slot,row.old_override)
	bound.clear();material_cache.clear();textures.clear();failed.clear();errors.clear()
	model_id=0;next_probe=0

func _texture(key:String)->bool:
	if textures.has(key):return true
	if failed.has(key):return false
	var pin:Dictionary=PINS[key]
	var path:String=FOLDER+pin.file
	var raw:=FileAccess.get_file_as_bytes(path)
	if raw.size()!=pin.bytes or FileAccess.get_sha256(path)!=pin.sha:
		failed[key]="source bytes mismatch";return false
	var image:=Image.new()
	if image.load_jpg_from_buffer(raw)!=OK or image.get_width()!=pin.size or image.get_height()!=pin.size:
		failed[key]="source decode/dimensions mismatch";return false
	if image.generate_mipmaps(key.ends_with("_normal"))!=OK:
		failed[key]="native mipmaps unavailable";return false
	var texture:=ImageTexture.create_from_image(image)
	if texture==null or texture.get_width()!=pin.size or texture.get_height()!=pin.size:
		failed[key]="native texture dimensions mismatch";return false
	texture.resource_name="R80 native paid hall "+key+" "+str(pin.sha)
	textures[key]=texture
	return true

func _band_ready(band:String)->bool:
	for role:String in ROLES:
		if not textures.has(band+"_"+role):return false
	return true

func _load_one(band:String)->bool:
	# At most one exact source decode/upload per refresh, never global
	# eager preload before actual completed currently visible building.
	for role:String in ROLES:
		var key:String=band+"_"+role
		if failed.has(key):return false
		if not textures.has(key):return _texture(key)
	return true

func _eligible(v,i:int,onscreen:bool=true)->Node3D:
	if i<0 or i>=v.sim.sites.size() or not v.facilities.has(i):return null
	var s:Dictionary=v.sim.sites[i]
	if s.kind not in ["barracks","stable"] or not s.done or s.hp<=0. or s.get("ruined",false):return null
	var cells:Array=v.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))
	if cells.is_empty() or not cells.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c)):return null
	var h:Node3D=v.facilities[i].model
	if not is_instance_valid(h) or h.get_parent()!=v.world or not h.is_visible_in_tree() or not h.get_meta("compact_architecture_paid_footprint",false) or h.get_meta("compact_architecture_role","")!=s.kind or not h.get_meta("compact_architecture_refined",false):return null
	if onscreen:
		if v.camera.is_position_behind(h.global_position):return null
		if not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(h.global_position)):return null
	return h

func _old_exact(src:StandardMaterial3D,old:StandardMaterial3D,band:String)->bool:
	if src==null or old==null or old.albedo_texture==null or old.normal_texture==null or not old.normal_enabled:return false
	if old.albedo_texture.get_width()!=512 or old.albedo_texture.get_height()!=512 or old.normal_texture.get_width()!=512 or old.normal_texture.get_height()!=512:return false
	if band=="roof":
		return old.albedo_texture.resource_path==OLD_SLATE and old.normal_texture.resource_path==OLD_SLATE_NORMAL
	# Authentic original donor UV/material identity, not a procedural
	# stand-in, replacement atlas or tiny trim texture.
	return src.albedo_texture!=null and src.normal_texture!=null and old.albedo_texture==src.albedo_texture and old.normal_texture==src.normal_texture

func _triangles(mesh:Mesh,slot:int)->int:
	var a:Array=mesh.surface_get_arrays(slot)
	var ix=a[Mesh.ARRAY_INDEX]
	return int(ix.size()/3) if ix!=null and not ix.is_empty() else int(a[Mesh.ARRAY_VERTEX].size()/3)

func _candidate(v,i:int,h:Node3D)->Array:
	var kind:String=v.sim.sites[i].kind
	var main:=h.get_node_or_null("AuthenticStoneDrillHall" if kind=="barracks" else "AuthenticShelteredStable") as MeshInstance3D
	if not is_instance_valid(main) or main.mesh==null or not main.is_visible_in_tree():return []
	if main.mesh.get_surface_count()!=(6 if kind=="barracks" else 8):return []
	var meshes:Array=[main]
	if kind=="stable":
		var boards:=main.get_node_or_null("AuthenticThreeStallFrontPanels") as MeshInstance3D
		if not is_instance_valid(boards) or boards.mesh==null or boards.mesh.get_surface_count()!=1:return []
		meshes.append(boards)
	var rows:Array=[]
	var counts:Dictionary={}
	for node:MeshInstance3D in meshes:
		if not node.is_visible_in_tree():return []
		for slot:int in node.mesh.get_surface_count():
			var src:=node.mesh.surface_get_material(slot) as StandardMaterial3D
			if src==null:return []
			var role:String=src.resource_name
			var band:String=""
			if kind=="barracks" and role=="Tile_Red":band="roof"
			elif kind=="barracks" and role=="Door_Wood":band="timber"
			elif kind=="stable" and role in ["Timber","Boards","Door_Wood"]:band="timber"
			if band.is_empty():continue
			var old:=node.get_active_material(slot) as StandardMaterial3D
			if not _old_exact(src,old,band):return []
			var tris:int=_triangles(node.mesh,slot)
			if tris<=0:return []
			var key:String=str(node.name)+":"+role
			if counts.has(key):return []
			counts[key]=true
			rows.append({"mesh":node,"slot":slot,"role":role,"band":band,"triangles":tris,"old":old,"old_override":node.get_surface_override_material(slot),"old_mesh":node.mesh,"old_transform":node.transform})
	var expected:Array=["AuthenticStoneDrillHall:Tile_Red","AuthenticStoneDrillHall:Door_Wood"] if kind=="barracks" else ["AuthenticShelteredStable:Timber","AuthenticShelteredStable:Boards","AuthenticShelteredStable:Door_Wood","AuthenticThreeStallFrontPanels:Boards"]
	if counts.size()!=expected.size() or not expected.all(func(k):return counts.has(k)):return []
	return rows

func _apply(i:int,rows:Array)->bool:
	for row:Dictionary in rows:
		var band:String=row.band
		if not _band_ready(band):return false
		var cache_key:String=str(row.old.get_instance_id())+":"+band
		if not material_cache.has(cache_key):
			var m:=row.old.duplicate() as StandardMaterial3D
			if m==null:return false
			m.albedo_texture=textures[band+"_diff"]
			m.normal_texture=textures[band+"_normal"]
			m.roughness_texture=textures[band+"_arm"]
			m.ao_texture=textures[band+"_arm"]
			m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
			m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
			m.ao_enabled=true
			m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			material_cache[cache_key]=m
		row["material"]=material_cache[cache_key]
	for row:Dictionary in rows:row.mesh.set_surface_override_material(row.slot,row.material)
	for row:Dictionary in rows:
		if row.mesh.get_active_material(row.slot)!=row.material or row.mesh.mesh!=row.old_mesh or row.mesh.transform!=row.old_transform:
			for previous:Dictionary in rows:previous.mesh.set_surface_override_material(previous.slot,previous.old_override)
			return false
	bound[i]=rows
	return true

func tick(v)->void:
	if not Scope.active_view(v) or v.staff_overview:return
	if model_id!=v.sim.get_instance_id():
		reset();model_id=v.sim.get_instance_id()
	if v.sim.ticks<next_probe:return
	# A single candidate per refresh. Old scene stays rendered until all
	# candidate-band assets match and native material assignment is atomic.
	for key in v.facilities.keys():
		var i:int=int(key)
		if bound.has(i) or errors.has(i):continue
		var h:=_eligible(v,i)
		if h==null:continue
		var rows:=_candidate(v,i,h)
		if rows.is_empty():errors[i]="exact native production body/slot/old material mismatch";continue
		for row:Dictionary in rows:
			var band:String=row.band
			if not _band_ready(band):
				if not _load_one(band):errors[i]="exact "+band+" resource unavailable"
				return
		if not _apply(i,rows):errors[i]="native material override mismatch"
		return
	next_probe=v.sim.ticks+13

func receipt(v)->Dictionary:
	var visible:Array=[]
	var visible_errors:Array=[]
	if Scope.active_view(v) and v.sim.get_instance_id()==model_id:
		for key in bound.keys():
			var i:int=int(key)
			if _eligible(v,i)==null:continue
			var rows:Array=[]
			for row:Dictionary in bound[i]:
				var node:MeshInstance3D=row.mesh
				var band:String=row.band
				var m:StandardMaterial3D=row.material
				if not is_instance_valid(node) or not node.is_visible_in_tree() or node.mesh!=row.old_mesh or node.transform!=row.old_transform or node.get_active_material(row.slot)!=m:continue
				if m.albedo_texture!=textures[band+"_diff"] or m.normal_texture!=textures[band+"_normal"] or m.roughness_texture!=textures[band+"_arm"] or m.ao_texture!=textures[band+"_arm"]:continue
				rows.append({"node":str(node.name),"slot":row.slot,"role":row.role,"triangles":row.triangles,"old_diffuse_pixels":512,"diffuse_pixels":2048,"normal_pixels":1024,"arm_pixels":1024,"diffuse_sha256":PINS[band+"_diff"].sha,"normal_sha256":PINS[band+"_normal"].sha,"arm_sha256":PINS[band+"_arm"].sha})
			if rows.size()==bound[i].size():visible.append({"site":i,"kind":v.sim.sites[i].kind,"owner":v.sim.sites[i].owner,"same_paid_source_mesh_and_transform":true,"material_slots":rows})
	if Scope.active_view(v) and v.sim.get_instance_id()==model_id:
		for key in errors:
			if _eligible(v,int(key))!=null:visible_errors.append({"site":int(key),"reason":errors[key]})
	return {"schema":"vc-r80-native-paid-hall-material/1","current_onscreen_paid_halls":visible,"current_onscreen_errors":visible_errors,"loaded_exact_maps":textures.keys(),"source_errors":failed.duplicate(),"actual_raster_verified":false,"phone_verified":false}
