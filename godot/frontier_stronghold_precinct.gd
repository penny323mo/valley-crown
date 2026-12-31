extends RefCounted
## Presentation only: exact optional R3 public cells, not extra blockers.
const RealKeep=preload("res://frontier_recovery_real_keep.gd")
const StoneForecourt=preload("res://frontier_realm_stone_forecourt.gd")
const PlazaShader=preload("res://frontier_stronghold_plaza.gdshader")
const FLOOR=Color("#b5ac92")
const ROAD=Color("#e5b957")
const RUIN=Color("#817765")
static func ready()->bool:
	for path in RealKeep.FILES:
		if not ResourceLoader.exists(path):return false
	if RealKeep.ENSEMBLE_ENABLED and StoneForecourt.ENABLED and not ResourceLoader.exists(RealKeep.COMPOUND_LAYOUT if RealKeep.COMPOUND_LAYOUT_ENABLED else RealKeep.ENSEMBLE):return false
	return StoneForecourt.ready()

static func mount(parent:Node3D,tint:Color,weathered:bool=false,town_court:bool=false,town_budget_mode:String="off",facade:bool=false)->bool:
	return RealKeep.attach(parent,tint,3.60,weathered,StoneForecourt.ENABLED and weathered,town_court,town_budget_mode,facade)

static func cell_mesh(parent:Node3D,map,cells:Array,cell_size:float,height:float,fill:bool,shade:Color)->MeshInstance3D:
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var radius:=cell_size/sqrt(3.0) if map.hex else cell_size/sqrt(2.0)
	var sides:=6 if map.hex else 4
	var phase:=PI/6.0 if map.hex else PI/4.0
	for cell:Vector2i in cells:
		var at:Vector2=map.world_position(cell,cell_size)
		var center:=Vector3(at.x,height,at.y)
		for i in sides:
			var a:=phase+TAU*float(i)/sides;var b:=phase+TAU*float(i+1)/sides
			var u:=Vector3(cos(a),0,sin(a));var v:=Vector3(cos(b),0,sin(b))
			# Filled tiles describe entire true mask; narrow outlines only for
			# temporary visible road reservation, not a new terrain object.
			var r:=radius*.997
			var points:=[center,center+u*r,center+v*r] if fill else [center+u*r,center+v*r,center+v*(r-.048),center+u*r,center+v*(r-.048),center+u*(r-.048)]
			for world:Vector3 in points:
				st.set_normal(Vector3.UP);st.set_uv(Vector2(world.x,world.z)*.6)
				st.add_vertex(parent.to_local(world))
	var mesh:=MeshInstance3D.new()
	if not cells.is_empty():mesh.mesh=st.commit()
	mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat:=StandardMaterial3D.new();mat.albedo_color=shade
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED;mat.roughness=.96;mat.metallic_specular=.03
	if fill:
		# Existing project CC0 Poly Haven modular-fort source, no new texture.
		mat.albedo_texture=load("res://art/fort/textures/modular_fort_01_plaster_diff_1k.jpg")
		mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	else:mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	mesh.material_override=mat;parent.add_child(mesh)
	return mesh

static func pave(parent:Node3D,map,keep:Vector2i,cell_size:float,entry:Vector2i=Vector2i.ZERO,team:int=0,realm_scope:bool=false,town_court:bool=false)->MeshInstance3D:
	var paving:=cell_mesh(parent,map,map.area(keep,map.keep_radius),cell_size,.031,true,FLOOR)
	paving.name="OccupiedPaving"
	var material:=ShaderMaterial.new();material.shader=PlazaShader
	material.set_shader_parameter("masonry",load("res://art/fort/textures/modular_fort_01_plaster_diff_1k.jpg"))
	material.set_shader_parameter("home_world",map.world_position(keep,cell_size))
	material.set_shader_parameter("cell_size",cell_size)
	material.set_shader_parameter("axial_hex",map.hex)
	paving.material_override=material
	if StoneForecourt.ENABLED and realm_scope:
		var entry_world:Vector2=map.world_position(entry-keep,cell_size)
		var candidate:ShaderMaterial=StoneForecourt.court_material(map.world_position(keep,cell_size),entry_world,cell_size,map.hex,team)
		if candidate==null:
			paving.free();return null
		paving.material_override=candidate
	# Terrain shader owns natural paving in this gated composition. Retain
	# existing holder/node and set_alive() callback, but remove square draw.
	if town_court:
		paving.visible=false
		paving.set_meta("town_court_ground_replaced",true)
	return paving

static func set_alive(holder:Node3D,alive:bool):
	var paving:=holder.get_node("OccupiedPaving") as MeshInstance3D
	var material:=paving.material_override as ShaderMaterial
	material.set_shader_parameter("ruined",not alive)

static func road_cells(map,sight:PackedByteArray)->Array:
	var exact:Array=[]
	for c:Vector2i in map.artery_cells:
		if sight[map.index(c)]>0:exact.append(c)
	return exact

static func blocks_public_plot(map,sight:PackedByteArray,footprint:Array)->bool:
	# Only report a road when the entire proposed physical mask is visible.
	for c:Vector2i in footprint:
		if map.distance(c)>=map.radius or sight[map.index(c)]==0:return false
	return footprint.any(func(c):return map.artery_cells.has(c))

static func ray_hit(holder:Node3D,ground:Vector3,ray:Vector3)->bool:
	# Use actual mesh bounds, not the expired fixed-radius2 projection.
	# Camera orthographic; ray segment starts above the mesh.
	var m:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
	if m==null or not m.visible:return false
	var from:=m.to_local(ground-ray*8.0);var to:=m.to_local(ground)
	return m.mesh.get_aabb().intersects_segment(from,to)!=null

static func occludes_anchor(holder:Node3D,anchor:Vector3,ray:Vector3)->bool:
	var m:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
	if m==null or not m.visible or not holder.visible:return false
	return m.mesh.get_aabb().intersects_segment(m.to_local(anchor),m.to_local(anchor-ray*10.0))!=null
