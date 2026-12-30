extends RefCounted
## Exact R51 native presentation only: genuine original source normals and
## two authored CC0 tree species, five overlapping crowns in existing current complete wood masks.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Field=preload("res://frontier_satellite_field_art.gd")
const ROOT="res://art/native-r82-environment/"
# R85 quality gate: the first actual R83 native browser raster showed
# visibly sparse/speckled Tevy canopy. Retain the prior authentic native
# photo-grove geometry until a distinct matched real pixel pass qualifies
# authored replacement. Keep genuine normal maps and fog unchanged.
const NATIVE_AUTHORED_FOREST_ADMITTED=false
const NATIVE_AUTHORED_FOREST_PILOT_ENABLED=true
const FOREST_QUALITY_HOLD="r107_official_2k_mapped_lush_woodland_private_pending_real_raster"
const FOREST_PROFILE="vc-r107-native-official-2k-lush-woodland/1"
const FOREST_ROOT="res://art/native-r96-forest/"
const MAX_FOREST_GROVES=2
const MIN_PROJECTED_HEIGHT=38.0
const LEAF_CUTOFF=.36 # Authored alpha unchanged; threshold-only coverage adjustment.
const GROUND_SHAS=["092bda6edb18c5c6dca9c77e6a90fe3539934a875c5f29e80734f236141aa3d5","4771296b0bede9ca9403de4d00097dc6f29516bd75da5a3774213cad4bdb51db","e7601c459af25c83cb813ef71f360ab641a4db5c18aef99c504bb8e97407f09d"]
const NORMALS={"r82_leaf_normal":{"file":"leafy_grass_nor_gl_2k.jpg.bin","bytes":6047262,"sha":"df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45"},"r82_track_normal":{"file":"grass_path_2_nor_gl_2k.jpg.bin","bytes":2506245,"sha":"e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e"}}
const TREES={"spruce":{"path":FOREST_ROOT+"tevy-norway-spruce-lod1-standard.glb","triangles":14282,"surfaces":3,"sha":"2db9348a0eedf550fe8ed60bda8eeb54f40a048a13cff61ae682fed63fb2fbcd","leaf_role":"spruce_needles_lod1","leaf_mips":"spruce-leaf-rgba8-full-mips.bin","mip_sha":"c36d432be380836a5e84e6e557a28d5a6e95021fbc31f1b8642a4a195880a2b1","mip_bytes":3823568,"pixels":2048,"mip_count":11,"prior_pixels":1024,"raw_bytes":22369620,"raw_sha":"d3a8500e97aea0759fd5308581ee2d80627d33f020375695bcd73ad78ef35c08","width":2048,"height":2048},"beech":{"path":FOREST_ROOT+"tevy-european-beech-lod2-standard.glb","triangles":5708,"surfaces":3,"sha":"3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f","leaf_role":"beech_leaves_lod2","leaf_mips":"beech-leaf-rgba8-full-mips.bin","mip_sha":"e3fbf3b5880c1029de3518ad7d412f3a8ee096f7b1f1d3f0462eebcb936278d4","mip_bytes":1747971,"pixels":2048,"mip_count":11,"prior_pixels":512,"raw_bytes":22369620,"raw_sha":"293363f686fec3b36a948723cd9dbede098cfd79f3582c1fbfc15bd58e6cec66","width":2048,"height":2048}}
const BARKS={"spruce":{"file":"spruce-bark-high-source-mips.bin","mip_sha":"6fa312dea908b5765ad1326e065f50cd7b88ed84ac46eb57aee2262a4852d687","mip_bytes":1893179,"raw_bytes":5592412,"raw_sha":"986b90be7acb61ab4fa5a3490943cc2b1557f6083388a5be0ffbd24791937e41","width":512,"height":2048,"mip_count":11,"old_width":128,"old_height":512,"roles":["spruce_branch_lod1","spruce_bark_lod1"]},"beech":{"file":"beech-bark-high-source-mips.bin","mip_sha":"f2ac7d7c8bf88037e5fc9d4a83cba48cba9a13abb52a854d7b3e00b5af9e90f6","mip_bytes":2695592,"raw_bytes":11184812,"raw_sha":"54d6ffabadfff82bc6bb0dc4834b07f9ac5931b2ddc5ab2e305bd75eee6e799a","width":1024,"height":2048,"mip_count":11,"old_width":128,"old_height":256,"roles":["beech_bark_lod2"]}}
const GROVE_TRIANGLES=37114
const GROVE_SURFACES=6
const GROVE_SPECIES=["beech","beech","beech","beech","spruce"]
var normals:Dictionary={}
var species:Dictionary={}
var leaf_textures:Dictionary={}
var bark_textures:Dictionary={}
var bark_materials:Dictionary={}
var beech_shade:StandardMaterial3D
var variants:Dictionary={}
var installed:Dictionary={}
var attempted:Dictionary={}
var source_attempted:=false
var material:ShaderMaterial
var ground_error:=""
var forest_error:=""
var model_id:int=0
var checked_tick:int=-1

func reset():
	normals.clear();species.clear();leaf_textures.clear();bark_textures.clear();bark_materials.clear();variants.clear();installed.clear();attempted.clear();beech_shade=null
	material=null;source_attempted=false;ground_error="";forest_error="";model_id=0;checked_tick=-1

func _normal(role:String)->Texture2D:
	var source:Dictionary=NORMALS[role]
	var path:String=ROOT+source.file;var bytes:=FileAccess.get_file_as_bytes(path)
	if bytes.size()!=source.bytes or FileAccess.get_sha256(path)!=source.sha:return null
	var im:=Image.new()
	if im.load_jpg_from_buffer(bytes)!=OK or im.get_width()!=2048 or im.get_height()!=2048:return null
	if im.generate_mipmaps(true)!=OK:return null
	return ImageTexture.create_from_image(im)

func bind_ground(v)->bool:
	reset()
	if not Scope.scene(v) or not Scope.model(v.sim) or v.staff_overview or v.seat!=0:return false
	var land:=v.world.find_child("ContinuousLandscape",true,false) as MeshInstance3D
	if land==null or not land.material_override is ShaderMaterial:return false
	var m:=land.material_override as ShaderMaterial
	if m.shader==null or m.shader.code.sha256_text()!=GROUND_SHAS[0] or m.get_shader_parameter("water") or m.get_shader_parameter("decor") or m.get_shader_parameter("sight_cells")!=v.sight_texture:
		ground_error="exact actual land/sight binding unavailable";return false
	if m.get_shader_parameter("meadow_photo")!=v.r70_native_hd.textures.get("meadow_diff") or m.get_shader_parameter("track_photo")!=v.r70_native_hd.textures.get("earth_diff"):
		ground_error="R70 actual original two 2K diffuse maps missing";return false
	for role:String in NORMALS:
		var tex:=_normal(role)
		if tex==null:ground_error="exact normal bytes missing "+role;normals.clear();return false
		normals[role]=tex
	for role:String in normals:m.set_shader_parameter(role,normals[role])
	for role:String in normals:
		if m.get_shader_parameter(role)!=normals[role]:ground_error="actual normal binding mismatch";return false
	m.set_shader_parameter("r82_native_detail",true);m.set_shader_parameter("r98_natural_landscape",true);material=m;model_id=v.sim.get_instance_id()
	return true

func _walk(node:Node,parent:Transform3D,rows:Array)->bool:
	if node is CollisionObject3D or node is Camera3D or node is Light3D or node is AnimationPlayer:return false
	var t:Transform3D=parent*(node.transform if node is Node3D else Transform3D.IDENTITY)
	if node is MeshInstance3D:
		if node.mesh==null or node.mesh.get_surface_count()<1:return false
		for slot:int in node.mesh.get_surface_count():
			var mat:=node.get_active_material(slot) as StandardMaterial3D
			if mat==null:return false
			var a:Array=node.mesh.surface_get_arrays(slot)
			if a[Mesh.ARRAY_INDEX]==null or a[Mesh.ARRAY_INDEX].size()%3!=0:return false
			rows.append({"mesh":node.mesh,"slot":slot,"transform":t,"material":mat,"triangles":int(a[Mesh.ARRAY_INDEX].size()/3)})
	for child:Node in node.get_children():
		if not _walk(child,t,rows):return false
	return true

func _corners(b:AABB)->Array[Vector3]:
	var out:Array[Vector3]=[]
	for x:float in [b.position.x,b.end.x]:
		for y:float in [b.position.y,b.end.y]:
			for z:float in [b.position.z,b.end.z]:out.append(Vector3(x,y,z))
	return out

# Lossless compressed transport of exact decoded official authored mips.
# No generated opacity, resize, UV or source geometry change.
func _r107_source_texture(pin:Dictionary,path:String)->Texture2D:
	var compressed:=FileAccess.get_file_as_bytes(path)
	if compressed.size()!=pin.mip_bytes or FileAccess.get_sha256(path)!=pin.mip_sha:return null
	var raw:=compressed.decompress(int(pin.raw_bytes),FileAccess.COMPRESSION_ZSTD)
	if raw.size()!=pin.raw_bytes:return null
	var ctx:=HashingContext.new()
	if ctx.start(HashingContext.HASH_SHA256)!=OK or ctx.update(raw)!=OK or ctx.finish().hex_encode()!=pin.raw_sha:return null
	var im:=Image.create_from_data(int(pin.width),int(pin.height),true,Image.FORMAT_RGBA8,raw)
	if im==null or not im.has_mipmaps() or im.get_mipmap_count()!=pin.mip_count:return null
	var tex:=ImageTexture.create_from_image(im)
	if tex==null or tex.get_width()!=pin.width or tex.get_height()!=pin.height:return null
	return tex

func _r107_qualified_bark(role:String,original:StandardMaterial3D)->StandardMaterial3D:
	# Exact known opaque texture band, shared same mapped high-res color.
	# Original normal/PBR properties and donor geometry/UV stay original.
	var pin:Dictionary=BARKS[role]
	if original.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or original.resource_name not in pin.roles or original.albedo_texture==null or original.albedo_texture.get_width()!=pin.old_width or original.albedo_texture.get_height()!=pin.old_height:return null
	if bark_materials.has(original):return bark_materials[original]
	if not bark_textures.has(role):
		var tex:=_r107_source_texture(pin,FOREST_ROOT+pin.file)
		if tex==null:return null
		bark_textures[role]=tex
	var bark:=original.duplicate() as StandardMaterial3D
	if bark==null:return null
	bark.albedo_texture=bark_textures[role]
	bark.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	bark_materials[original]=bark
	return bark

func _qualified_leaf(role:String,original:StandardMaterial3D)->StandardMaterial3D:
	# Exact converted authored leaf material; no generated opaque card or
	# new silhouette. Source visible top-mip RGBA preserved, transparent RGB
	# border fill and alpha-weighted lower mips preserve authentic coverage.
	var pin:Dictionary=TREES[role]
	if original.resource_name!=pin.leaf_role or original.transparency!=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR or original.albedo_texture==null or original.albedo_texture.get_width()!=pin.prior_pixels or original.albedo_texture.get_height()!=pin.prior_pixels:return null
	if original.cull_mode!=BaseMaterial3D.CULL_DISABLED:return null
	# Genuine authored 2048² source, exact original alpha at ALL mips.
	var tex:=_r107_source_texture(pin,FOREST_ROOT+pin.leaf_mips)
	if tex==null:return null
	var leaf:=original.duplicate() as StandardMaterial3D
	if leaf==null:return null
	leaf.albedo_texture=tex
	leaf.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	leaf.alpha_scissor_threshold=LEAF_CUTOFF
	leaf.cull_mode=BaseMaterial3D.CULL_DISABLED
	leaf.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	# R100 raster shows black/jagged foliage even with qualified source.
	# Retain original diffuse spatial detail and exact all-mip alpha; the
	# R101 color-grade removes excessive darkening, not invented opacity.
	# Authored vertex arrays untouched. Avoid double multiplying their
	# strong grayscale AO over already-dark photographed leaf color.
	leaf.vertex_color_use_as_albedo=false
	leaf.albedo_color=Color.WHITE
	leaf.metallic=0.;leaf.metallic_specular=.04;leaf.roughness=.94
	leaf.normal_scale=.18
	leaf.emission_enabled=true
	leaf.emission_operator=BaseMaterial3D.EMISSION_OP_MULTIPLY
	leaf.emission_texture=tex;leaf.emission=Color(.88,.96,.83)
	leaf.emission_energy_multiplier=.36
	if role=="beech":
		beech_shade=leaf.duplicate() as StandardMaterial3D
		if beech_shade==null:return null
		beech_shade.albedo_color=Color(.83,.95,.87)
		beech_shade.emission=Color(.76,.88,.73)
		beech_shade.emission_energy_multiplier=.30
	leaf_textures[role]=tex
	return leaf

func _load_species()->bool:
	if source_attempted:return species.size()==2 and beech_shade!=null and bark_textures.size()==2
	source_attempted=true
	for role:String in TREES:
		var s:Dictionary=TREES[role]
		var path:String=s.path
		if not ResourceLoader.exists(path,"PackedScene"):forest_error="authentic tree import unavailable "+role;return false
		var pack:=ResourceLoader.load(path,"PackedScene") as PackedScene
		if pack==null:return false
		var tree:=pack.instantiate()
		var rows:Array=[]
		var ok:=_walk(tree,Transform3D.IDENTITY,rows)
		tree.free()
		if not ok or rows.size()!=s.surfaces:forest_error="actual imported tree surface count mismatch "+role;return false
		var total:=0;var first:=true;var b:=AABB();var alpha_count:=0
		for row:Dictionary in rows:
			total+=int(row.triangles)
			if row.material.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR:
				var leaf:=_qualified_leaf(role,row.material)
				if leaf==null:forest_error="actual authentic alpha mip material unavailable "+role;return false
				row.material=leaf
				alpha_count+=1
			else:
				var bark:=_r107_qualified_bark(role,row.material)
				if bark==null:forest_error="actual exact bark material/atlas unavailable "+role;return false
				row.material=bark
			for corner:Vector3 in _corners(row.mesh.get_aabb()):
				var q:Vector3=row.transform*corner
				if first:b=AABB(q,Vector3.ZERO);first=false
				else:b=b.expand(q)
		if total!=s.triangles or alpha_count!=1 or b.size.y<10. or minf(b.size.x,b.size.z)<3.:
			forest_error="actual authored tree source invalid "+role;return false
		species[role]={"rows":rows,"bounds":b}
	return beech_shade!=null and bark_textures.size()==2

func _grove(key:int,max_height:float)->ArrayMesh:
	# Four real 3D broad crowns plus a mature central spruce. Pine's
	# extremely sparse high needle crown is omitted in this near recipe.
	# Five overlapping real trees, 37,114 triangles and six material
	# groups (vs R100 31,440 and nine). No extra texture/hidden stock.
	# Preserve original stock height envelope and full native mask.
	var height:float=floorf(minf(max_height,3.35)*10.)/10.
	if height<1.5:return null
	var id:String="%d:%.1f"%[key,height]
	if variants.has(id):return variants[id]
	var groups:Dictionary={}
	var roots:Array[Vector2]=[Vector2(-.54,-.50),Vector2(.50,-.51),Vector2(.51,.52),Vector2(-.49,.53),Vector2(.00,-.06)]
	var heights:Array[float]=[.92,.80,.86,.73,1.0]
	var widths:Array[float]=[1.06,1.13,1.06,1.15,.99]
	for k:int in range(GROVE_SPECIES.size()):
		var data:Dictionary=species[GROVE_SPECIES[k]]
		var b:AABB=data.bounds
		var scale_by:float=height*heights[k]/b.size.y
		var center:=Vector3(b.get_center().x,b.position.y,b.get_center().z)
		var xy:Vector2=roots[k].rotated(float(key)*.61)
		var rotation:=Basis(Vector3.UP,float(key)*1.17+float(k)*2.39996)*Basis.from_scale(Vector3(widths[k]*scale_by,scale_by,widths[k]*scale_by))
		var placement:=Transform3D(rotation,Vector3(xy.x,0.,xy.y)-rotation*center)
		for row:Dictionary in data.rows:
			var mat:StandardMaterial3D=row.material
			if GROVE_SPECIES[k]=="beech" and k in [1,3] and mat.albedo_texture==leaf_textures.get("beech"):mat=beech_shade
			if not groups.has(mat):
				var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(mat)
				groups[mat]=st
			var tool:SurfaceTool=groups[mat]
			tool.append_from(row.mesh,int(row.slot),placement*row.transform)
	var result:=ArrayMesh.new()
	for mat:StandardMaterial3D in groups:
		var tool:SurfaceTool=groups[mat]
		tool.index();tool.commit(result)
	var tris:=0
	for j:int in range(result.get_surface_count()):
		var a:Array=result.surface_get_arrays(j)
		tris+=int(a[Mesh.ARRAY_INDEX].size()/3)
	if tris!=GROVE_TRIANGLES or result.get_surface_count()!=GROVE_SURFACES:return null
	if variants.size()>=4:variants.erase(variants.keys()[0])
	variants[id]=result
	return result

func _current(v,c:Vector2i)->bool:return v.visible_now(c) and v.sim._visible(v.seat,c)

func _within_stock(v,pile:Dictionary,m:Mesh)->bool:
	# Exact square 4P native cell rectangle; conservatively include all
	# touched cells of the actual mesh AABB, not just tree roots or vertices.
	if v.sim.map.hex or not v.sim.map.stock_mask.has(pile.pos):return false
	var mask:Array=v.sim.map.stock_mask[pile.pos]
	if mask.is_empty() or not mask.all(func(c):return _current(v,c)):return false
	var b:AABB=m.get_aabb();var p:Vector3=v.where(pile.pos)
	var lo:Vector2i=v.cell_at(p+b.position-Vector3(.001,0.,.001));var hi:Vector2i=v.cell_at(p+b.end+Vector3(.001,0.,.001))
	for x:int in range(lo.x,hi.x+1):
		for y:int in range(lo.y,hi.y+1):
			if Vector2i(x,y) not in mask:return false
	return true

func _in_camera(v,pile:Dictionary)->bool:
	var center:Vector3=v.where(pile.pos)+Vector3.UP
	return not v.camera.is_position_behind(center) and v.get_viewport().get_visible_rect().grow(64.).has_point(v.camera.unproject_position(center))

func _canopy_resolvable(v,pile:Dictionary,m:Mesh)->bool:
	var center:Vector3=v.where(pile.pos)
	var max_y:float=m.get_aabb().end.y
	var a:Vector2=v.camera.unproject_position(center)
	var b:Vector2=v.camera.unproject_position(center+Vector3.UP*max_y)
	# Retain the proven dense native photo representation at far zoom
	# where leaf coverage cannot be sensibly resolved.
	return a.distance_to(b)>=MIN_PROJECTED_HEIGHT

func refresh(v):
	if not Scope.active_view(v) or v.sim.get_instance_id()!=model_id or checked_tick==v.sim.ticks:return
	checked_tick=v.sim.ticks
	if not NATIVE_AUTHORED_FOREST_ADMITTED and not NATIVE_AUTHORED_FOREST_PILOT_ENABLED:
		# Defensive same-session restore; new scene naturally retains the
		# original native parent-managed full-current photo fallback.
		for id:int in installed.keys():
			var row:Dictionary=installed[id]
			if is_instance_valid(row.piece):
				row.piece.set_meta("belt_photo_mesh",row.prior_photo)
				if row.piece.mesh==row.mesh:row.piece.mesh=row.prior_photo
		installed.clear()
		return
	# Retire off-camera or no-longer-current presentations to their exact
	# old native photo metadata; native fog fallback already restored by
	# parent refresh. Cache healthy authored meshes, not hidden world state.
	for id:int in installed.keys():
		var row:Dictionary=installed[id];var pile:Dictionary=v.sim.stock[id]
		if is_instance_valid(row.piece) and pile.left>0 and pile.owner==v.seat and _in_camera(v,pile) and _within_stock(v,pile,row.mesh) and _canopy_resolvable(v,pile,row.mesh):continue
		if is_instance_valid(row.piece):
			row.piece.set_meta("belt_photo_mesh",row.prior_photo)
			if row.piece.mesh==row.mesh:row.piece.mesh=row.prior_photo
		installed.erase(id);attempted.erase(id)
	# Existing own and naturally explored current stock only. Never reveal
	# hidden/depleted identities or touch stock quantities/collision/path.
	if installed.size()>=MAX_FOREST_GROVES:return
	var current_ids:Array=[]
	for id:int in v.resource_views:
		var p:Dictionary=v.sim.stock[id]
		if p.owner==v.seat and p.kind==1 and p.left>0 and _in_camera(v,p) and v.sim.map.stock_mask.has(p.pos) and v.sim.map.stock_mask[p.pos].all(func(c):return _current(v,c)):current_ids.append(id)
	var center:Vector2=v.get_viewport().get_visible_rect().get_center()
	current_ids.sort_custom(func(a,b):return v.camera.unproject_position(v.where(v.sim.stock[a].pos)).distance_squared_to(center)<v.camera.unproject_position(v.where(v.sim.stock[b].pos)).distance_squared_to(center))
	for id:int in current_ids:
		if installed.size()>=MAX_FOREST_GROVES:break
		if attempted.has(id):continue
		var pile:Dictionary=v.sim.stock[id]
		if pile.owner!=v.seat:continue
		if pile.kind!=1 or pile.source>=0 or pile.left<=0 or pile.owner<0 or id not in v.sim.players[pile.owner].stocks or Field.is_field(v,id):continue
		if not _in_camera(v,pile) or not v.sim.map.stock_mask.has(pile.pos) or not v.sim.map.stock_mask[pile.pos].all(func(c):return _current(v,c)):continue
		var pieces:Array=v.resource_views[id]
		if pieces.size()!=1 or not pieces[0] is MeshInstance3D:continue
		var mi:MeshInstance3D=pieces[0]
		if not mi.is_visible_in_tree() or not mi.has_meta("belt_photo_mesh") or not mi.has_meta("belt_original_mesh") or mi.mesh!=mi.get_meta("belt_photo_mesh") or mi.global_position.distance_to(v.where(pile.pos))>.001 or not mi.global_transform.basis.is_equal_approx(Basis.IDENTITY):continue
		var old:Mesh=mi.mesh
		if not _canopy_resolvable(v,pile,old):continue
		attempted[id]=true
		if not _load_species():return
		var key:int=posmod(hash(pile.pos),4)
		var grove:=_grove(key,old.get_aabb().end.y)
		if grove==null or not _within_stock(v,pile,grove):continue
		if not _canopy_resolvable(v,pile,grove):attempted.erase(id);continue
		# Existing refresh automatically returns to original per-fragment
		# fog mesh if entire current mask is no longer visible.
		mi.set_meta("belt_photo_mesh",grove);mi.mesh=grove
		mi.material_override=null;mi.scale=Vector3.ONE
		installed[id]={"mesh":grove,"piece":mi,"prior_photo":old}
		# At most one new installed mesh per actual native tick; bounded work.
		break

func _actual_prior_photo_groves(v)->Array:
	var result:Array=[]
	if not Scope.active_view(v):return result
	for id:int in v.resource_views:
		if installed.has(id):continue
		var pile:Dictionary=v.sim.stock[id]
		if pile.kind!=1 or pile.source>=0 or pile.left<=0 or pile.owner<0 or id not in v.sim.players[pile.owner].stocks or Field.is_field(v,id):continue
		if not _in_camera(v,pile) or not v.sim.map.stock_mask.has(pile.pos) or not v.sim.map.stock_mask[pile.pos].all(func(c):return _current(v,c)):continue
		for piece:Node in v.resource_views[id]:
			if not piece is MeshInstance3D or not piece.is_visible_in_tree() or not piece.has_meta("belt_photo_mesh") or not piece.has_meta("belt_original_mesh"):continue
			if piece.mesh!=piece.get_meta("belt_photo_mesh") or piece.material_override!=null:continue
			result.append({"id":id,"actual_existing_native_photo_mesh":true})
	return result

# Read actual current mesh texture identities, not supposed resources.
func _r107_actual_surface_texture_groups(mesh:Mesh)->Dictionary:
	var leaf_groups:Dictionary={"beech":0,"spruce":0}
	var bark_groups:Dictionary={"beech":0,"spruce":0}
	for slot:int in mesh.get_surface_count():
		var m:=mesh.surface_get_material(slot) as StandardMaterial3D
		if m==null:continue
		for role:String in TREES:
			var t:Texture2D=leaf_textures.get(role)
			var q:Texture2D=bark_textures.get(role)
			var pin:Dictionary=BARKS[role]
			if t!=null and m.albedo_texture==t and t.get_width()==2048 and t.get_height()==2048 and m.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR and absf(m.alpha_scissor_threshold-LEAF_CUTOFF)<.0001:leaf_groups[role]+=1
			if q!=null and m.albedo_texture==q and q.get_width()==pin.width and q.get_height()==pin.height and m.resource_name in pin.roles and m.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED:bark_groups[role]+=1
	return {"leaf_groups":leaf_groups,"bark_groups":bark_groups,"actual_all_bound":leaf_groups=={"beech":2,"spruce":1} and bark_groups=={"beech":1,"spruce":2}}

func receipt(v)->Dictionary:
	var active:bool=Scope.active_view(v) and v.sim.get_instance_id()==model_id
	var current_ground:bool=active and material!=null and material.shader!=null and material.shader.code.sha256_text() in GROUND_SHAS and material.get_shader_parameter("r82_native_detail")==true and material.get_shader_parameter("sight_cells")==v.sight_texture
	if current_ground:
		for role:String in NORMALS:
			if material.get_shader_parameter(role)!=normals.get(role) or not normals.get(role) is Texture2D or normals[role].get_width()!=2048 or normals[role].get_height()!=2048:current_ground=false
	var rows:Array=[]
	if active:
		for id:int in installed:
			var r:Dictionary=installed[id];var pile:Dictionary=v.sim.stock[id]
			if is_instance_valid(r.piece) and r.piece.is_visible_in_tree() and r.piece.mesh==r.mesh and pile.left>0 and pile.owner==v.seat and _in_camera(v,pile) and _canopy_resolvable(v,pile,r.mesh) and _within_stock(v,pile,r.mesh):
				rows.append({"id":id,"triangles":GROVE_TRIANGLES,"surface_count":GROVE_SURFACES,"trees":GROVE_SPECIES.size(),"species":GROVE_SPECIES,"source_color_grade_alpha_preserved":true,"actual_2k_surface_texture_groups":_r107_actual_surface_texture_groups(r.mesh)})
	return {"schema":"vc-r82-native-environment/1","actual_normal_maps_bound":current_ground,"ground_material_profile":"vc-r95-original-photo-relief-2k/1" if current_ground else "","ground_composition_profile":"vc-r98-coherent-native-landscape/1" if current_ground and material.get_shader_parameter("r98_natural_landscape")==true else "","ground_boundary_profile":"vc-r101-continuous-broad-legal-decor/1" if current_ground and material.get_shader_parameter("r98_natural_landscape")==true else "","normal_source_pixels":[2048,2048] if current_ground else [],"normal_source_sha256":[NORMALS.r82_leaf_normal.sha,NORMALS.r82_track_normal.sha] if current_ground else [],"actual_current_groves":rows,"actual_active_grove_count":rows.size(),"native_authored_forest_admitted":NATIVE_AUTHORED_FOREST_ADMITTED,"native_authored_forest_pilot_enabled":NATIVE_AUTHORED_FOREST_PILOT_ENABLED,"authored_forest_profile":FOREST_PROFILE,"actual_leaf_source_dimensions":{"spruce":2048,"beech":2048} if not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_all_bound) else {}, "actual_leaf_mip_textures_bound":leaf_textures.size()==2 and beech_shade!=null and not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_all_bound),"actual_bark_source_dimensions":{"spruce":[512,2048],"beech":[1024,2048]} if not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_all_bound) else {},"actual_hd_bark_mip_textures_bound":bark_textures.size()==2 and not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_all_bound),"leaf_alpha_cutoff":LEAF_CUTOFF if not rows.is_empty() else null,"forest_quality_hold":FOREST_QUALITY_HOLD if not NATIVE_AUTHORED_FOREST_ADMITTED else "", "actual_prior_native_photo_groves":_actual_prior_photo_groves(v) if active else [],"max_current_installed_groves":MAX_FOREST_GROVES,"ground_error":ground_error,"forest_error":forest_error,"actual_raster_verified":false,"phone_verified":false}
