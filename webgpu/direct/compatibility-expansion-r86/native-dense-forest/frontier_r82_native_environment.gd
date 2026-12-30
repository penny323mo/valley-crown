extends RefCounted
## Exact R51 native presentation only: genuine original source normals and
## two authored CC0 tree species in existing current complete wood masks.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Field=preload("res://frontier_satellite_field_art.gd")
const ROOT="res://art/native-r82-environment/"
# R85 quality gate: the first actual R83 native browser raster showed
# visibly sparse/speckled Tevy canopy. Retain the prior authentic native
# photo-grove geometry until a distinct matched real pixel pass qualifies
# authored replacement. Keep genuine normal maps and fog unchanged.
const NATIVE_AUTHORED_FOREST_ADMITTED=false
const NATIVE_AUTHORED_FOREST_PILOT_ENABLED=false
const FOREST_QUALITY_HOLD="r86_pending_matched_actual_native_raster"
const FOREST_PROFILE="vc-r86-authored-spruce-beech-alpha-mips/1"
const FOREST_ROOT="res://art/native-r86-forest/"
const MAX_FOREST_GROVES=4
const MIN_PROJECTED_HEIGHT=24.0
const LEAF_CUTOFF=.32
const GROUND_SHAS=["bdefff19e0cd13a37c08684ec86989f4775ba687546687d00112ba44fe9086fd","052d9342ea6b5de3bf041a731263f9c9db0d3fcad02a21078dfa495d095ac563","f46867a2b765e0797defb9d6b32b86b5c29fa54d23f112a39b4b71c742f3de8b"]
const NORMALS={"r82_leaf_normal":{"file":"leafy_grass_nor_gl_derived_1k.png.bin","bytes":2628644,"sha":"c8591f9b01112d33c9227d62ec2a9d0cfccdb08bc7e24c204031d9456c14e957"},"r82_track_normal":{"file":"grass_path_2_nor_gl_derived_1k.png.bin","bytes":1996574,"sha":"a1225243fbb67d244bf36ab8493c7a961dfbe9f7461f5c3bdd8abf0685d86b12"}}
const TREES={"spruce":{"path":ROOT+"tevy-norway-spruce-lod2-standard.glb","triangles":2520,"meshes":2,"sha":"a1ebc556823c7d52eecd11db06a80ea74e4b06a1a358706d86f7f1308ad7d2d2","leaf_role":"spruce_needles_lod2","leaf_mips":"spruce-leaf-rgba8-full-mips.bin","mip_sha":"ede19d47bd7bbd153a7e08fb351509d396b2e8a4005b9e90596f6046b777bbfb"},"beech":{"path":FOREST_ROOT+"tevy-european-beech-lod2-standard.glb","triangles":5708,"meshes":3,"sha":"3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f","leaf_role":"beech_leaves_lod2","leaf_mips":"beech-leaf-rgba8-full-mips.bin","mip_sha":"fe6246475aa327aec2bded4ca3e663d93c4ea497455065eba4a4f17b2b4fec54"}}
const LEAF_MIP_BYTES=1398100
const GROVE_TRIANGLES=10748
var normals:Dictionary={}
var species:Dictionary={}
var leaf_textures:Dictionary={}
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
	normals.clear();species.clear();leaf_textures.clear();variants.clear();installed.clear();attempted.clear()
	material=null;source_attempted=false;ground_error="";forest_error="";model_id=0;checked_tick=-1

func _normal(role:String)->Texture2D:
	var source:Dictionary=NORMALS[role]
	var path:String=ROOT+source.file;var bytes:=FileAccess.get_file_as_bytes(path)
	if bytes.size()!=source.bytes or FileAccess.get_sha256(path)!=source.sha:return null
	var im:=Image.new()
	if im.load_png_from_buffer(bytes)!=OK or im.get_width()!=1024 or im.get_height()!=1024:return null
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
	m.set_shader_parameter("r82_native_detail",true);material=m;model_id=v.sim.get_instance_id()
	return true

func _walk(node:Node,parent:Transform3D,rows:Array)->bool:
	if node is CollisionObject3D or node is Camera3D or node is Light3D or node is AnimationPlayer:return false
	var t:Transform3D=parent*(node.transform if node is Node3D else Transform3D.IDENTITY)
	if node is MeshInstance3D:
		if node.mesh==null or node.mesh.get_surface_count()!=1:return false
		var mat:=node.get_active_material(0) as StandardMaterial3D
		if mat==null:return false
		var a:Array=node.mesh.surface_get_arrays(0)
		if a[Mesh.ARRAY_INDEX]==null or a[Mesh.ARRAY_INDEX].size()%3!=0:return false
		rows.append({"mesh":node.mesh,"transform":t,"material":mat,"triangles":int(a[Mesh.ARRAY_INDEX].size()/3)})
	for child:Node in node.get_children():
		if not _walk(child,t,rows):return false
	return true

func _corners(b:AABB)->Array[Vector3]:
	var out:Array[Vector3]=[]
	for x:float in [b.position.x,b.end.x]:
		for y:float in [b.position.y,b.end.y]:
			for z:float in [b.position.z,b.end.z]:out.append(Vector3(x,y,z))
	return out

func _qualified_leaf(role:String,original:StandardMaterial3D)->StandardMaterial3D:
	# Exact converted authored leaf material; no generated opaque card or
	# new silhouette. Source visible top-mip RGBA preserved, transparent RGB
	# border fill and alpha-weighted lower mips preserve authentic coverage.
	var pin:Dictionary=TREES[role]
	if original.resource_name!=pin.leaf_role or original.transparency!=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR or original.albedo_texture==null or original.albedo_texture.get_width()!=512 or original.albedo_texture.get_height()!=512:return null
	if original.cull_mode!=BaseMaterial3D.CULL_DISABLED:return null
	var path:String=FOREST_ROOT+pin.leaf_mips
	var raw:=FileAccess.get_file_as_bytes(path)
	if raw.size()!=LEAF_MIP_BYTES or FileAccess.get_sha256(path)!=pin.mip_sha:return null
	var im:=Image.create_from_data(512,512,true,Image.FORMAT_RGBA8,raw)
	if im==null or not im.has_mipmaps() or im.get_mipmap_count()!=9:return null
	var tex:=ImageTexture.create_from_image(im)
	if tex==null or tex.get_width()!=512 or tex.get_height()!=512:return null
	var leaf:=original.duplicate() as StandardMaterial3D
	if leaf==null:return null
	leaf.albedo_texture=tex
	leaf.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	leaf.alpha_scissor_threshold=LEAF_CUTOFF
	leaf.cull_mode=BaseMaterial3D.CULL_DISABLED
	leaf.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	# Deliberate small authentic-color fill, no fake opacity or hidden
	# silhouettes; tame low-resolution leaf normal/specular flicker.
	leaf.metallic=0.;leaf.metallic_specular=.05;leaf.roughness=.93
	leaf.normal_scale=.25
	leaf.emission_enabled=true
	leaf.emission_operator=BaseMaterial3D.EMISSION_OP_MULTIPLY
	leaf.emission_texture=tex;leaf.emission=Color(.38,.52,.31)
	leaf.emission_energy_multiplier=.12
	leaf_textures[role]=tex
	return leaf

func _load_species()->bool:
	if source_attempted:return species.size()==2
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
		if not ok or rows.size()!=s.meshes:forest_error="actual imported tree node count mismatch "+role;return false
		var total:=0;var first:=true;var b:=AABB();var alpha_count:=0
		for row:Dictionary in rows:
			total+=int(row.triangles)
			if row.material.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR:
				var leaf:=_qualified_leaf(role,row.material)
				if leaf==null:forest_error="actual authentic alpha mip material unavailable "+role;return false
				row.material=leaf
				alpha_count+=1
			for corner:Vector3 in _corners(row.mesh.get_aabb()):
				var q:Vector3=row.transform*corner
				if first:b=AABB(q,Vector3.ZERO);first=false
				else:b=b.expand(q)
		if total!=s.triangles or alpha_count!=1 or b.size.y<10. or minf(b.size.x,b.size.z)<3.:
			forest_error="actual authored tree source invalid "+role;return false
		species[role]={"rows":rows,"bounds":b}
	return true

func _grove(key:int,max_height:float)->ArrayMesh:
	# Two authentic Norway spruce, one broad European beech. 10748
	# genuine authored triangles per grove, max four current visible groups.
	# Preserve original stock envelope and the old fog-aware fallback.
	var height:float=floorf(minf(max_height,3.35)*10.)/10.
	if height<1.5:return null
	var id:String="%d:%.1f"%[key,height]
	if variants.has(id):return variants[id]
	var groups:Dictionary={}
	var roots:Array[Vector2]=[Vector2(-.55,-.42),Vector2(.55,-.40),Vector2(.00,.47)]
	var heights:Array[float]=[.94,1.0,.90]
	var names:Array[String]=["spruce","spruce","beech"]
	for k:int in range(3):
		var data:Dictionary=species[names[k]]
		var b:AABB=data.bounds
		var scale_by:float=height*heights[k]/b.size.y
		var center:=Vector3(b.get_center().x,b.position.y,b.get_center().z)
		var xy:Vector2=roots[k].rotated(float(key)*.61)
		var rotation:=Basis(Vector3.UP,float(key)*1.17+float(k)*2.39996)*Basis.from_scale(Vector3.ONE*scale_by)
		var placement:=Transform3D(rotation,Vector3(xy.x,0.,xy.y)-rotation*center)
		for row:Dictionary in data.rows:
			var mat:StandardMaterial3D=row.material
			if not groups.has(mat):
				var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(mat)
				groups[mat]=st
			var tool:SurfaceTool=groups[mat]
			tool.append_from(row.mesh,0,placement*row.transform)
	var result:=ArrayMesh.new()
	for mat:StandardMaterial3D in groups:
		var tool:SurfaceTool=groups[mat]
		tool.index();tool.commit(result)
	var tris:=0
	for j:int in range(result.get_surface_count()):
		var a:Array=result.surface_get_arrays(j)
		tris+=int(a[Mesh.ARRAY_INDEX].size()/3)
	if tris!=GROVE_TRIANGLES or result.get_surface_count()!=4:return null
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
		if is_instance_valid(row.piece) and pile.left>0 and _in_camera(v,pile) and _within_stock(v,pile,row.mesh) and _canopy_resolvable(v,pile,row.mesh):continue
		if is_instance_valid(row.piece):
			row.piece.set_meta("belt_photo_mesh",row.prior_photo)
			if row.piece.mesh==row.mesh:row.piece.mesh=row.prior_photo
		installed.erase(id);attempted.erase(id)
	# Existing own and naturally explored current stock only. Never reveal
	# hidden/depleted identities or touch stock quantities/collision/path.
	if installed.size()>=MAX_FOREST_GROVES:return
	for id:int in v.resource_views:
		if installed.size()>=MAX_FOREST_GROVES:break
		if attempted.has(id):continue
		var pile:Dictionary=v.sim.stock[id]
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

func receipt(v)->Dictionary:
	var active:bool=Scope.active_view(v) and v.sim.get_instance_id()==model_id
	var current_ground:bool=active and material!=null and material.shader!=null and material.shader.code.sha256_text() in GROUND_SHAS and material.get_shader_parameter("r82_native_detail")==true and material.get_shader_parameter("sight_cells")==v.sight_texture
	if current_ground:
		for role:String in NORMALS:
			if material.get_shader_parameter(role)!=normals.get(role):current_ground=false
	var rows:Array=[]
	if active:
		for id:int in installed:
			var r:Dictionary=installed[id];var pile:Dictionary=v.sim.stock[id]
			if is_instance_valid(r.piece) and r.piece.is_visible_in_tree() and r.piece.mesh==r.mesh and pile.left>0 and _within_stock(v,pile,r.mesh):
				rows.append({"id":id,"triangles":GROVE_TRIANGLES,"surface_count":4,"trees":3,"species":["spruce","spruce","beech"]})
	return {"schema":"vc-r82-native-environment/1","actual_normal_maps_bound":current_ground,"normal_source_pixels":[1024,1024] if current_ground else [],"normal_source_sha256":[NORMALS.r82_leaf_normal.sha,NORMALS.r82_track_normal.sha] if current_ground else [],"actual_current_groves":rows,"actual_active_grove_count":rows.size(),"native_authored_forest_admitted":NATIVE_AUTHORED_FOREST_ADMITTED,"native_authored_forest_pilot_enabled":NATIVE_AUTHORED_FOREST_PILOT_ENABLED,"authored_forest_profile":FOREST_PROFILE,"actual_leaf_mip_textures_bound":leaf_textures.size()==2 and not rows.is_empty(),"leaf_alpha_cutoff":LEAF_CUTOFF if not rows.is_empty() else null,"forest_quality_hold":FOREST_QUALITY_HOLD if not NATIVE_AUTHORED_FOREST_ADMITTED else "", "actual_prior_native_photo_groves":_actual_prior_photo_groves(v) if active else [],"max_current_installed_groves":MAX_FOREST_GROVES,"ground_error":ground_error,"forest_error":forest_error,"actual_raster_verified":false,"phone_verified":false}
