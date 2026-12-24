extends RefCounted
## Own paid construction presentation only. No model, collision or picking data.
## Physical ground follows exact occupied cells; all small materials are inset.
const Precinct=preload("res://frontier_stronghold_precinct.gd")
const Surface=preload("res://frontier_realm_construction_soil.gdshader")
const CELL:=.85
const KINDS:=["housing","barracks","stable","market","siege_workshop"]
const EARTH:="res://art/civic/civic_earth.png"
const WOOD:="res://art/settlement/barracks_boards.jpg"
const STONE:="res://art/settlement/barracks_ashlar.jpg"
static var surface_materials:Dictionary={}
static func ready()->bool:
	return ResourceLoader.exists(EARTH) and ResourceLoader.exists(WOOD) and ResourceLoader.exists(STONE)

static func support_material(path:String,tint:Color)->StandardMaterial3D:
	if surface_materials.has(path):return surface_materials[path]
	var mat:=StandardMaterial3D.new()
	mat.albedo_color=tint
	mat.albedo_texture=load(path)
	mat.roughness=.96
	mat.metallic_specular=.04
	mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	surface_materials[path]=mat
	return mat

static func piece(st:SurfaceTool,parent:Node3D,at:Vector3,size:Vector3,yaw:float=0.):
	var box:=BoxMesh.new();box.size=size
	var tr:=Transform3D(Basis(Vector3.UP,yaw),parent.to_local(at))
	st.append_from(box,0,tr)

static func layer(parent:Node3D,st:SurfaceTool,label:String,material:Material)->MeshInstance3D:
	var m:=MeshInstance3D.new();m.name=label;m.mesh=st.commit()
	m.material_override=material;m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(m)
	return m

static func peripheral_cells(map,cells:Array,center:Vector2i)->Array:
	# Four deterministic extreme cells; no simulated or hidden data.
	var origin:Vector2=map.world_position(center,CELL)
	var used:Array=[]
	for direction:Vector2 in [Vector2(1,1),Vector2(-1,1),Vector2(-1,-1),Vector2(1,-1)]:
		var best:Vector2i=center;var score:float=-INF
		for c:Vector2i in cells:
			if c in used:continue
			var p:Vector2=map.world_position(c,CELL)-origin
			var s:float=p.dot(direction)
			if s>score:best=c;score=s
		if score>0:used.append(best)
	return used

static func mount(parent:MeshInstance3D,map,cells:Array,center:Vector2i)->Node3D:
	if not ready() or cells.size()<4:return null
	var node:=Node3D.new();node.name="PaidConstructionScene";parent.add_child(node)
	node.set_meta("ordinary_foundation_mesh",parent.mesh)
	node.set_meta("occupied_cells",cells.duplicate())
	var floor:=Precinct.cell_mesh(node,map,cells,CELL,.047,true,Color.WHITE)
	floor.name="WeatheredOccupiedEarth"
	var soil:=ShaderMaterial.new();soil.shader=Surface
	soil.set_shader_parameter("earth_albedo",load(EARTH));soil.set_shader_parameter("halted",false)
	floor.material_override=soil
	var timber:=SurfaceTool.new();timber.begin(Mesh.PRIMITIVE_TRIANGLES)
	var stone:=SurfaceTool.new();stone.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ext:=peripheral_cells(map,cells,center)
	for i in ext.size():
		var p:Vector2=map.world_position(ext[i],CELL)
		var at:=Vector3(p.x,0,p.y)
		# Compact A-frame timber stakes, all within a single physical center cell.
		# Top <.40m; no collisions, selectable bodies or worker contact changes.
		for x in [-.16,.16]:
			piece(timber,node,at+Vector3(x,.19,.06),Vector3(.072,.30,.078))
		piece(timber,node,at+Vector3(0,.235,.06),Vector3(.40,.065,.075))
		if i%2==0:
			# Two courses of rough planks stacked on crib blocks.
			for x in [-.11,0.,.11]:
				piece(timber,node,at+Vector3(x,.102,-.115),Vector3(.087,.072,.34))
				piece(timber,node,at+Vector3(x,.171,-.115),Vector3(.087,.05,.29))
		else:
			for col in [-.11,.11]:
				piece(stone,node,at+Vector3(col,.104,-.125),Vector3(.18,.12,.24))
			piece(stone,node,at+Vector3(0,.20,-.125),Vector3(.17,.09,.18))
	# At least two peripheral cells for every supported footprint.
	if ext.size()<2:node.free();return null
	layer(node,timber,"StakesAndCarpentry",support_material(WOOD,Color("#a99a80")))
	layer(node,stone,"DressedStoneStock",support_material(STONE,Color("#c5bba6")))
	var flag_surface:=SurfaceTool.new();flag_surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var f:Vector2=map.world_position(ext[0],CELL)
	var at:=Vector3(f.x,0,f.y)
	piece(flag_surface,node,at+Vector3(.07,.315,.06),Vector3(.19,.12,.028))
	var flag_material:=StandardMaterial3D.new();flag_material.albedo_color=Color("#be8b51");flag_material.roughness=.98
	layer(node,flag_surface,"PausedWorkNotice",flag_material).hide()
	node.hide()
	return node

static func present(parent:MeshInstance3D,node:Node3D,active:bool,halted:bool):
	if not is_instance_valid(node):return
	var original:Mesh=node.get_meta("ordinary_foundation_mesh")
	if active:
		if parent.mesh!=null:parent.mesh=null
		node.show()
		var floor:MeshInstance3D=node.get_node("WeatheredOccupiedEarth")
		var mat:ShaderMaterial=floor.material_override
		mat.set_shader_parameter("halted",halted)
		node.get_node("PausedWorkNotice").visible=halted
	else:
		node.hide()
		if parent.mesh!=original:parent.mesh=original
