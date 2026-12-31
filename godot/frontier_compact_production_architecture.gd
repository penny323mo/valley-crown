extends RefCounted
## R132 visual-only fitted authentic production geometry. Never changes paid site or path.
const Stone=preload("res://frontier_realm_stone_forecourt.gd")
const Occupancy=preload("res://frontier_team_role_occupancy.gd")
const Cote=preload("res://frontier_barracks_cote.gd")
const Refinement=preload("res://frontier_compact_production_refinement.gd")
const Finish=preload("res://frontier_realm_role_finish.gdshader")
const SRC="res://art/settlement/"
const CASTLE="res://art/strongholds/"
const FORT="res://art/fort/fort.gltf"
const NODE_NAME="CompactAuthenticProductionArchitecture"
const CELL:=.85
# Align visual district hierarchy to its already-paid physical area.
const HIERARCHY_SCALE={"barracks":1.10,"stable":1.0}
static var original:Dictionary={}
static var finishes:Dictionary={}
static var cote_finishes:Dictionary={}
static var proof_cache:Dictionary={}
static var fitted_stable:ArrayMesh
static var gate_mesh:Mesh
static var pier_mesh:Mesh
static var failure:=""

static func raw_mesh(path:String,tag:String)->Mesh:
	var key:=path+tag
	if original.has(key):return original[key]
	var pack:=load(path) as PackedScene
	if pack==null:failure="missing licensed asset "+path;return null
	var root:=pack.instantiate()
	var wanted:MeshInstance3D
	for child in root.find_children("*","MeshInstance3D",true,false):
		if str(child.name)==tag:wanted=child as MeshInstance3D;break
	if wanted==null and root is MeshInstance3D and str(root.name)==tag:wanted=root as MeshInstance3D
	if wanted==null or wanted.mesh==null:
		root.free();failure="missing exact source mesh "+tag;return null
	var result:=wanted.mesh
	root.free();original[key]=result
	return result

static func tri_count(m:Mesh)->int:
	var count:=0
	for i in m.get_surface_count():
		var a:Array=m.surface_get_arrays(i)
		count+=int(a[Mesh.ARRAY_INDEX].size()/3) if a[Mesh.ARRAY_INDEX]!=null and not a[Mesh.ARRAY_INDEX].is_empty() else int(a[Mesh.ARRAY_VERTEX].size()/3)
	return count

static func stable_roof(source:Mesh)->ArrayMesh:
	if fitted_stable!=null:return fitted_stable
	if source==null or source.get_surface_count()!=8:return null
	var result:=ArrayMesh.new();var changed:=0;var roof_count:=0
	for slot in source.get_surface_count():
		var a:Array=source.surface_get_arrays(slot)
		var mat:=source.surface_get_material(slot) as StandardMaterial3D
		if mat==null:return null
		if mat.resource_name.to_lower().contains("tile_red"):
			roof_count+=1
			var points:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
			var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
			var indexes:PackedInt32Array=a[Mesh.ARRAY_INDEX]
			if indexes.size()!=62*3 or normals.size()!=points.size():failure="exact stable source roof primitive not retained";return null
			var box:=AABB(points[0],Vector3.ZERO)
			for p:Vector3 in points:box=box.expand(p)
			if absf(box.position.z+2.95)>.03 or absf(box.end.z-2.95)>.03:failure="stable local roof orientation mismatch";return null
			# Source ridge cap |z|<=0.15 and rear unchanged. Real front roof
			# eaves extended just .26m in game at .30 donor scale. Complete
			# original topology/UVs; transform normal/tangent by Jacobian.
			var tangent:PackedFloat32Array=a[Mesh.ARRAY_TANGENT] if a[Mesh.ARRAY_TANGENT]!=null else PackedFloat32Array()
			var stretch:=.26/.30
			for i in points.size():
				var old:=points[i]
				if old.z<=.15:continue
				var t:=clampf((old.z-.15)/2.80,0.,1.)
				var f:=t*t*(3.-2.*t)
				var jac:=1.+stretch*(6.*t*(1.-t)/2.80)
				old.z+=stretch*f;points[i]=old
				var n:=normals[i];n.z/=jac;normals[i]=n.normalized()
				if tangent.size()==points.size()*4:
					var q:=i*4
					var axis:=Vector3(tangent[q],tangent[q+1],tangent[q+2]*jac)
					axis=(axis-normals[i]*axis.dot(normals[i])).normalized()
					tangent[q]=axis.x;tangent[q+1]=axis.y;tangent[q+2]=axis.z
				changed+=1
			a[Mesh.ARRAY_VERTEX]=points;a[Mesh.ARRAY_NORMAL]=normals
			if tangent.size()==points.size()*4:a[Mesh.ARRAY_TANGENT]=tangent
		result.add_surface_from_arrays(source.surface_get_primitive_type(slot),a)
		result.surface_set_material(slot,mat)
	if roof_count!=1 or changed<4 or tri_count(result)!=tri_count(source):failure="stable roof geometry not exact";return null
	fitted_stable=result
	return result

static func material(src:StandardMaterial3D,kind:String,team:int,gate:bool=false,refined:bool=false,roof_detail:bool=false,facade:bool=false)->StandardMaterial3D:
	if src==null:return null
	var tag:=src.resource_name.to_lower()
	var roof_active:bool=roof_detail and not gate and tag.contains("tile_red")
	var facade_active:bool=facade and (gate or (kind=="barracks" and tag.contains("stone")))
	var cache:Array=[src.get_instance_id(),kind,team,gate,refined,roof_active,facade_active]
	if finishes.has(cache):return finishes[cache]
	var m:=src.duplicate() as StandardMaterial3D
	if gate or (kind=="barracks" and tag.contains("stone")):
		if not Stone.stone_wall(m):return null
		m.normal_scale=.14;m.uv1_scale=Vector3.ONE*.43;m.metallic_specular=.065
		m.albedo_color=Color(1.06,1.03,.97) if team==0 else Color(1.09,.95,.83)
		if tag.contains("trim"):m.albedo_color*=Color(1.09,1.08,1.05)
	elif tag.contains("tile_red"):
		if kind=="barracks":
			m.albedo_texture=load(CASTLE+"castle-keep-lod_slate.jpg") as Texture2D
			m.normal_texture=load(CASTLE+"castle-keep-lod_slate_normal.jpg") as Texture2D
			if m.albedo_texture==null or m.normal_texture==null:return null
			m.normal_enabled=true;m.normal_scale=.28
			m.albedo_color=Color(.91,.94,.96) if team==0 else Color(.90,.82,.72)
		else:
			# Source stable tile retains baked shaded pattern, muted earthen roof
			# to separate from Warden's darker slate without orange toy paint.
			if refined:
				m.albedo_texture=load(SRC+"r132b-stable-roof-diff-128.png") as Texture2D
				m.normal_texture=load(SRC+"r132b-stable-roof-nor-128.png") as Texture2D
				if m.albedo_texture==null or m.normal_texture==null:return null
				m.albedo_color=Color.WHITE;m.normal_enabled=true;m.normal_scale=.14
			else:
				m.albedo_color*=Color(.69,.59,.52) if team==0 else Color(.76,.62,.49)
				m.normal_scale=.25
		m.roughness=.92;m.metallic_specular=.07
	elif tag.contains("boards") or tag.contains("timber") or tag.contains("door_wood"):
		m.roughness=.94;m.metallic_specular=.08
		m.albedo_color*=Color(.91,.89,.83) if team==0 else Color(.95,.83,.70)
		if m.normal_enabled:m.normal_scale=.26
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	if roof_active:
		# Original real UVs repeat 11.75x across the Tithe Barn and 6x
		# across the Stable. Compressed game-scale buildings would render
		# 47/36 tiny approximate shingles across a 3m roof. Scale only
		# material sampling (not the source UV array) for ~14/18 shingles.
		var frequency:float=.30 if kind=="barracks" else .50
		m.uv1_scale=Vector3(frequency,frequency,1.)
		m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		# Same existing authored linear OpenGL normal textures, no color
		# conversion or new texture; modestly clearer real roof seams.
		m.normal_scale=.42 if kind=="barracks" else .32
	if facade_active and not Stone.facade_detail(m):return null
	finishes[cache]=m
	return m

static func materialize(mesh:Mesh,name:String,kind:String,team:int,gate:bool=false,refined:bool=false,roof_detail:bool=false,facade:bool=false)->MeshInstance3D:
	var m:=MeshInstance3D.new();m.name=name;m.mesh=mesh
	for i in mesh.get_surface_count():
		var original_mat:=mesh.surface_get_material(i) as StandardMaterial3D
		var finish:=material(original_mat,kind,team,gate,refined,roof_detail,facade)
		if finish==null:m.free();failure="actual imported material unavailable "+name;return null
		m.set_surface_override_material(i,finish)
	return m

static func normalized(mesh:Mesh,scale_factor:float,offset:Vector3)->Transform3D:
	var box:=mesh.get_aabb()
	var anchor:=Vector3(box.get_center().x,box.position.y,box.get_center().z)
	var basis:=Basis.from_scale(Vector3.ONE*scale_factor)
	return Transform3D(basis,offset-basis*anchor)

static func fitted_gate(mesh:Mesh)->Transform3D:
	var b:=mesh.get_aabb()
	var anchor:=Vector3(b.get_center().x,b.position.y,b.get_center().z)
	var basis:=Basis(Vector3.UP,PI/2.)*Basis.from_scale(Vector3(.25,.96,.98)/b.size)
	return Transform3D(basis,Vector3(0.,.01,.755)-basis*anchor)

static func cote_finish()->ShaderMaterial:
	if cote_finishes.has("role"):return cote_finishes.role
	var m:=ShaderMaterial.new();m.shader=Finish
	var paths={"stone_base":Stone.WALL_DIFF,"stone_normal":Stone.WALL_NORMAL,"stone_arm":Stone.WALL_ARM,"wood_base":SRC+"stable_boards.jpg","wood_normal":SRC+"stable_boards_normal.jpg","roof_base":CASTLE+"castle-keep-lod_slate.jpg","roof_normal":CASTLE+"castle-keep-lod_slate_normal.jpg"}
	for key:String in paths:
		var tex:=load(paths[key]) as Texture2D
		if tex==null:return null
		m.set_shader_parameter(key,tex)
	m.set_shader_parameter("physical_model_scale",.48)
	cote_finishes.role=m
	return m

static func heading(map,home:Dictionary,front_camera:bool=false)->int:
	var d:Vector2=map.world_position(home.entry-home.keep,CELL)
	var count:=6 if map.hex else 4
	if front_camera:
		# Same home-facing camera heading as TeamView; choose nearest legal
		# rotation, clockwise tie on square map to expose working facade.
		var toward:=Vector3(d.x,0.,d.y).rotated(Vector3.UP,PI/4.)
		return posmod(floori(atan2(toward.x,toward.z)/TAU*count+.500001),count)
	return posmod(roundi(atan2(d.x,d.y)/TAU*count),count)

static func local_occupied(map,point:Vector2,mask:Array)->bool:
	var y:float=point.y/CELL/(sqrt(3.)*.5) if map.hex else point.y/CELL
	var x:float=point.x/CELL-.5*y if map.hex else point.x/CELL
	var center:=Vector2i(roundi(x),roundi(y));var best:=center;var best_dist:=INF
	for c:Vector2i in map.area(center,1):
		var pos:Vector2=map.world_position(c,CELL);var dist:=pos.distance_squared_to(point)
		if dist<best_dist:best=c;best_dist=dist
	return best in mask

static func strict_footprint(holder:Node3D,map,paid_cells:Array,site:Vector2i,kind:String,turn:int,refined:bool=false)->bool:
	var relative:Array=[]
	for p:Vector2i in paid_cells:relative.append(p-site)
	relative.sort_custom(func(a,b):return a.x<b.x if a.x!=b.x else a.y<b.y)
	var key:Array=[kind,map.hex,turn,str(relative),refined,holder.scale]
	if proof_cache.has(key):return bool(proof_cache[key])
	# Exact projected triangle vs every nearby unoccupied cell polygon;
	# broad AABB rejection only speeds the same separating-axis proof.
	var outside:Array=[];var tile:=Occupancy.vertices(map)
	for c:Vector2i in map.area(Vector2i.ZERO,5):
		if c in relative:continue
		var pt:Vector2=map.world_position(c,CELL);var poly:Array[Vector2]=[]
		for corner in tile:poly.append(corner+pt)
		var rect:=Rect2(poly[0],Vector2.ZERO)
		for corner in poly:rect=rect.expand(corner)
		outside.append([poly,rect])
	var origin:Vector3=holder.global_position
	for child in holder.find_children("*","MeshInstance3D",true,false):
		var mesh:=child as MeshInstance3D
		if mesh.mesh==null:continue
		var faces:=mesh.mesh.get_faces()
		for i in range(0,faces.size(),3):
			var tri:Array[Vector2]=[]
			for j in 3:
				var p:Vector3=mesh.to_global(faces[i+j])-origin
				var q:=Vector2(p.x,p.z)
				if not local_occupied(map,q,relative):failure="actual "+kind+" source vertex outside paid footprint";proof_cache[key]=false;return false
				tri.append(q)
			var rect:=Rect2(tri[0],Vector2.ZERO).expand(tri[1]).expand(tri[2]).grow(.0001)
			for row in outside:
				if rect.intersects(row[1],true) and Occupancy.convex_overlap(tri,row[0]):failure="actual "+kind+" projected triangle enters unpaid cell";proof_cache[key]=false;return false
	proof_cache[key]=true
	return true

static func attach(parent:Node3D,at:Vector3,g,site:Dictionary,refined:bool=false,hierarchy:bool=false,roof_detail:bool=false,facade:bool=false)->Node3D:
	failure=""
	var kind:String=site.kind
	if kind not in ["barracks","stable"]:return null
	var source:=raw_mesh(SRC+kind+".glb","Tithe_Barn" if kind=="barracks" else "Stable")
	if source==null:return null
	var body_mesh:Mesh=source if kind=="barracks" else (Refinement.stable(source) if refined else stable_roof(source))
	if body_mesh==null:
		if refined:failure=Refinement.failure
		return null
	var team:int=g.players[site.owner].team
	var holder:=Node3D.new();holder.name=NODE_NAME;holder.position=at;holder.hide();parent.add_child(holder)
	var turn:=heading(g.map,g.players[site.owner],refined and kind=="stable");holder.rotation.y=TAU*float(turn)/(6. if g.map.hex else 4.)
	var mesh:=materialize(body_mesh,"AuthenticStoneDrillHall" if kind=="barracks" else "AuthenticShelteredStable",kind,team,false,refined,roof_detail,facade)
	if mesh==null:holder.free();return null
	holder.add_child(mesh)
	# Stable source original AABB determines normalization; roof morph must
	# not recentre full building or relocate original stable post/door geometry.
	mesh.transform=normalized(source,.145 if kind=="barracks" else .30,Vector3.ZERO if kind=="barracks" else Vector3(0.,0.,-.10))
	if refined and kind=="stable":
		var boards:=materialize(Refinement.board_panels,"AuthenticThreeStallFrontPanels",kind,team)
		var straw:=materialize(Refinement.threshold_mesh,"AuthenticThreeStallStrawThresholds",kind,team)
		if boards==null or straw==null:holder.free();failure="refined stall panels unavailable";return null
		# Local vertices in same donor coordinates; own source materials.
		mesh.add_child(boards);mesh.add_child(straw)
	if kind=="barracks":
		if gate_mesh==null:gate_mesh=raw_mesh(FORT,"wall_thin_gate_01")
		if gate_mesh==null:holder.free();return null
		var gate:=materialize(gate_mesh,"AuthenticStoneGuardPortal",kind,team,true,false,false,facade)
		if gate==null:holder.free();return null
		holder.add_child(gate);gate.transform=fitted_gate(gate_mesh)
		if refined:
			if pier_mesh==null:pier_mesh=raw_mesh("res://art/fort/fort_curtain_bastion.gltf","modular_fort_01_wall_thick_end_01")
			if pier_mesh==null:holder.free();return null
			for side:float in [-1.,1.]:
				var pier:=materialize(pier_mesh,"AuthenticGuardPortalPierLeft" if side<0. else "AuthenticGuardPortalPierRight",kind,team,true,false,false,facade)
				if pier==null:holder.free();return null
				holder.add_child(pier)
				var b:=pier_mesh.get_aabb();var anchor:=Vector3(b.get_center().x,b.position.y,b.get_center().z)
				var basis:=Basis.from_scale(Vector3(.32,.80,.26)/b.size)
				pier.transform=Transform3D(basis,Vector3(side*.655,.01,.74)-basis*anchor)
			Refinement.gable_sign(holder,team)
		var cote:=Node3D.new();cote.name="FittedSignalCote";cote.scale=Vector3.ONE*.48;cote.position.y=.76
		if refined:cote.position.x=-.52
		holder.add_child(cote)
		Cote.new().mount(cote,Color("#4b899e") if team==0 else Color("#ac6848"))
		var original_cote:=cote.find_child("BarracksSignalCote",true,false) as MeshInstance3D
		var m:=cote_finish()
		if original_cote==null or m==null:holder.free();failure="fitted original cote missing";return null
		original_cote.set_surface_override_material(0,m)
	# Only the whole authentic visual compound is uniformly fit: source
	# architecture/door/stall orientation and relative details untouched.
	# The authoritative paid cells and routes are read, never edited.
	if hierarchy and kind=="barracks":
		holder.scale=Vector3.ONE*float(HIERARCHY_SCALE[kind])
	var cells:Array=g.site_footprint(kind,site.pos,site.get("legacy_pad",false))
	if not strict_footprint(holder,g.map,cells,site.pos,kind,turn,refined):holder.free();return null
	holder.set_meta("compact_architecture_paid_footprint",true)
	holder.set_meta("compact_architecture_turn",turn)
	holder.set_meta("compact_architecture_role",kind)
	holder.set_meta("compact_architecture_refined",refined)
	if hierarchy and kind=="barracks":holder.set_meta("compact_architecture_hierarchy_scale",float(HIERARCHY_SCALE[kind]))
	if roof_detail:holder.set_meta("compact_architecture_roof_frequency",.30 if kind=="barracks" else .50)
	if facade and kind=="barracks":holder.set_meta("compact_architecture_coherent_facade",true)
	holder.show()
	return holder
