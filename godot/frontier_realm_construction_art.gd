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

# R356 exact private six paid housing render. Actual completed donor mesh
# components are reused as deliberate construction illustrations, not a
# second gameplay building; no separate staged donor asset was available.
const R356Occupancy=preload("res://frontier_team_role_occupancy.gd")
const R356Arch=preload("res://frontier_r82_native_architecture.gd")
const R356Civic=preload("res://frontier_r102_private_civic_precinct.gd")
const R356House=preload("res://frontier_realm_warden_house_art.gd")
const R356_SCALE:=.20
const R356_ROLES={
 "timber-frame-house/body_plank":{"phase":1,"triangles":[32],"keys":["timber-frame-house/body_plank#0"],"band":"wood"},
 "R94StaticWoodCombined":{"phase":2,"triangles":[92],"keys":["R94StaticWoodCombined#0"],"band":"wood"},
 "timber-frame-house/body_oak":{"phase":2,"triangles":[964],"keys":["timber-frame-house/body_oak#0"],"band":"wood"},
 "timber-frame-house/body_stone":{"phase":3,"triangles":[30,60],"keys":["timber-frame-house/body_stone#0","timber-frame-house/body_stone#1"],"band":"stone"},
 "timber-frame-house/body_dressed":{"phase":3,"triangles":[24],"keys":["timber-frame-house/body_dressed#0"],"band":"stone"},
 "timber-frame-house/body_daub":{"phase":4,"triangles":[520],"keys":["timber-frame-house/body_daub#0"],"band":"daub"}}
static var r356_cached_house:PackedScene
static var r356_cached_source_state:=0

static func r356_scope(v)->bool:
	return is_instance_valid(v) and v.get_script()!=null and v.get_script().resource_path=="res://frontier_r46_parallel_fronts_view.gd" and v._lab_scope() and v.sim!=null and v.sim.players.size()==6 and v.sim.r218_identity() and v.seat==0 and v.sim.players[0].team==0 and not v.title_active and not v.staff_overview and not v.transition_pending and v.enable_construction_stage_art and "--r126-native-quality-private" in OS.get_cmdline_user_args()

static func r356_current(v,id:int)->Dictionary:
	if not r356_scope(v) or id<0 or id>=v.sim.sites.size() or not v.facilities.has(id):return {}
	var s:Dictionary=v.sim.sites[id];var f:Dictionary=v.facilities[id]
	if s.owner!=v.seat or s.kind!="housing" or s.done or s.hp<=0. or s.get("legacy_pad",false) or not is_instance_valid(f.get("foundation")) or not is_instance_valid(f.get("construction")):return {}
	var holder:Node3D=f.construction
	if holder.name!="PaidConstructionScene" or holder.get_parent()!=f.foundation or not holder.is_visible_in_tree() or holder.get_meta("ordinary_foundation_mesh")==null or not v.visible_now(s.pos) or not v.sim._visible(v.seat,s.pos):return {}
	var cells:Array=v.sim.site_footprint("housing",s.pos)
	if cells.size()!=13 or holder.get_meta("occupied_cells",[])!=cells or not cells.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c) and v.sim.blockers.has(c)):return {}
	var spec:Dictionary=v.sim._building_spec("housing");var duration:float=float(spec.get("seconds",0.));var left:float=float(s.remaining)
	if not is_equal_approx(duration,12.) or spec.cost!=[0,45,0] or not is_finite(left) or left<=0. or left>duration+.00001:return {}
	var fraction:float=clampf((duration-left)/duration,0.,1.)
	var worker:Dictionary=v.sim._actor(v.seat,int(s.builder),true)
	var assigned:bool=not worker.is_empty() and worker.mode=="build" and worker.job==id
	var state:="unassigned"
	if assigned:state="delivery" if worker.cargo>0 else ("approaching" if worker.pos!=worker.goal else "working")
	var phase:int=0 if fraction<=.00001 else (1 if fraction<.12 else (2 if fraction<.55 else (3 if fraction<.82 else 4)))
	# A halted/resumed builder preserves actual paid work; no extra timer.
	return {"site":s,"holder":holder,"cells":cells,"remaining":left,"duration":duration,"fraction":fraction,"phase":phase,"builder_state":state,"builder":int(s.builder) if assigned else -1}

static func _r356_texture(t:Texture2D,pin:Dictionary)->bool:
	return t!=null and t.get_size()==Vector2(pin.size,pin.size) and t.resource_name.contains(pin.sha)

static func r356_existing_maps(v)->Dictionary:
	var k=v.r142_keep;var wood=k.r351_materials
	var out:Dictionary={"wood":[],"stone":[]}
	for name:String in ["wood_color","wood_normal","wood_arm"]:
		if not wood.pins.has(name) or not _r356_texture(wood.textures.get(name),wood.pins[name]):return {}
		out.wood.append(wood.textures[name])
	for name:String in ["dressed_diff","r198_dressed_normal","r198_dressed_arm"]:
		var pin:Dictionary=R356Arch.PINS[name] if R356Arch.PINS.has(name) else R356Arch.R198_CASTLE_MAP_PINS[name]
		if not _r356_texture(k.r296_ashlar.textures.get(name),pin):return {}
		out.stone.append(k.r296_ashlar.textures[name])
	return out

static func r356_daub_maps(civic)->Array:
	var out:Array=[]
	for key:String in ["daub_diff","daub_normal","daub_arm"]:
		if not _r356_texture(civic.new_assets.get(key),R356Civic.PINS[key]):return []
		out.append(civic.new_assets[key])
	return out

static func _r356_material(prior:StandardMaterial3D,maps:Array,band:String,repeat:float=0.)->StandardMaterial3D:
	if maps.size()!=3:return null
	var m:StandardMaterial3D=StandardMaterial3D.new()
	if prior!=null:m=prior.duplicate() as StandardMaterial3D
	if m==null:return null
	m.albedo_texture=maps[0];m.normal_texture=maps[1];m.normal_enabled=true;m.normal_scale=.26 if band=="wood" else .30
	m.roughness_texture=maps[2];m.ao_texture=maps[2];m.ao_enabled=true
	m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN;m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	m.metallic=0.;m.metallic_texture=null;m.roughness=1.;m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	if prior==null:
		m.uv1_triplanar=true;m.uv1_scale=Vector3.ONE*.75
	else:
		if repeat<=0. or prior.uv1_triplanar or not prior.uv1_scale.is_equal_approx(Vector3.ONE):return null
		var target:float=1. if band=="daub" else .5
		var uv:float=target/(repeat*.2688/R356_SCALE)
		m.uv1_scale=Vector3(uv,uv,1.)
	return m

static func _r356_relative_pose(n:Node3D,root:Node3D)->Transform3D:
	var pose:=n.transform
	var ancestor:Node=n.get_parent()
	while ancestor!=root:
		if not ancestor is Node3D:return Transform3D(Basis(Vector3.ZERO,Vector3.ZERO,Vector3.ZERO),Vector3.ZERO)
		pose=ancestor.transform*pose;ancestor=ancestor.get_parent()
	return pose

static func _r356_fit(v,site:Dictionary,cells:Array,mesh:MeshInstance3D)->bool:
	# Conservative actual immutable source bounds against native axial mask.
	# New presentation never overhangs an unowned/fogged neighboring tile.
	var b:AABB=mesh.mesh.get_aabb();var anchor:Vector3=v.where(site.pos)
	var points:=PackedVector2Array()
	for x:float in [b.position.x,b.end.x]:
		for y:float in [b.position.y,b.end.y]:
			for z:float in [b.position.z,b.end.z]:
				var p:Vector3=mesh.global_transform*Vector3(x,y,z)-anchor
				if not p.is_finite() or Vector2(p.x,p.z).length()>2.6 or p.y<-.002:return false
				points.append(Vector2(p.x,p.z))
	var hull:=Geometry2D.convex_hull(points)
	if hull.size()>1 and hull[0].is_equal_approx(hull[-1]):hull.remove_at(hull.size()-1)
	var polygon:Array[Vector2]=[];polygon.assign(hull)
	if polygon.size()<3:return false
	var tile:=R356Occupancy.vertices(v.sim.map)
	for c:Vector2i in v.sim.map.area(site.pos,5):
		if c in cells:continue
		var delta:Vector3=v.where(c)-anchor
		var poly:Array[Vector2]=[]
		for t:Vector2 in tile:poly.append(t+Vector2(delta.x,delta.z))
		if R356Occupancy.convex_overlap(polygon,poly):return false
	return true

static func _r356_boxes(stage:Node3D,anchor:Vector3,mat:Material,wood:bool,plinth:bool)->MeshInstance3D:
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	if plinth:
		# Two inset masonry courses with separate staggered block joints.
		for row:int in 2:
			var y:float=.06+float(row)*.115
			for sign:float in [-1.,1.]:
				for i:int in 5:
					piece(st,stage,anchor+Vector3(-.72+float(i)*.36+(0.045 if row==1 else 0.),y,sign*.58),Vector3(.33,.106,.16))
				for i:int in 3:
					piece(st,stage,anchor+Vector3(sign*.87,y,-.34+float(i)*.34),Vector3(.16,.106,.30))
	elif wood:
		# Actual paid material delivery marker, not a constructed wall.
		for row:int in 3:
			for i:int in 3:
				piece(st,stage,anchor+Vector3(-.47+.055*row,.06+.083*row,.13+.105*i),Vector3(.82,.070,.086),.035*float(row-1))
	else:
		for row:int in 2:
			for i:int in 3:
				piece(st,stage,anchor+Vector3(.36+.22*i,.06+.115*row,-.40+.04*row),Vector3(.20,.104,.22),.04*float(i-1))
	return layer(stage,st,"R356StoneCourse" if plinth else ("R356TimberStock" if wood else "R356StoneStock"),mat)

static func r356_mount(v,data:Dictionary,maps:Dictionary)->Dictionary:
	if maps.is_empty():return {}
	if r356_cached_source_state==0:
		r356_cached_source_state=1 if FileAccess.get_sha256(R356Arch.R109_HOUSE_SOURCE)==R356Arch.R109_HOUSE_SHA else -1
	if r356_cached_source_state!=1:return {}
	if r356_cached_house==null:r356_cached_house=load(R356Arch.R109_HOUSE_SOURCE) as PackedScene
	if r356_cached_house==null:return {}
	var donor:=r356_cached_house.instantiate() as Node3D
	if donor==null:return {}
	var stage:=Node3D.new();stage.name="R356PaidHouseProgress";stage.hide();data.holder.add_child(stage)
	var anchor:Vector3=v.where(data.site.pos)
	var source_pose:=Transform3D(Basis.from_scale(Vector3.ONE*R356_SCALE),stage.to_local(anchor)-R356House.RAW_CENTER*R356_SCALE+Vector3.UP*.001)
	var rows:Array=[];var good:=true
	for path:String in R356_ROLES:
		var info:Dictionary=R356_ROLES[path]
		var source:=donor.get_node_or_null(path) as MeshInstance3D
		if source==null or source.mesh==null or source.mesh.get_surface_count()!=info["keys"].size():good=false;break
		var node:=MeshInstance3D.new();node.name="R356_"+str(source.name);node.mesh=source.mesh
		node.transform=source_pose*_r356_relative_pose(source,donor)
		node.layers=data.holder.get_parent().layers;node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		stage.add_child(node);node.hide()
		var material_rows:Array=[]
		for slot:int in source.mesh.get_surface_count():
			var pin:Dictionary=R356Arch.R109_HOUSE_ROLES[info["keys"][slot]]
			var original:=source.get_active_material(slot) as StandardMaterial3D
			var arrays:Array=source.mesh.surface_get_arrays(slot)
			if source.mesh.resource_path!=pin.mesh_path or original==null or original.resource_path!=pin.material_path or int(arrays[Mesh.ARRAY_INDEX].size()/3)!=info.triangles[slot]:good=false;break
			# Daub is never visible before three authenticated existing PBR
			# maps are actually ready. No fallback to old low-res plaster.
			if info.band!="daub":
				var m:=_r356_material(original,maps[info.band],info.band,float(pin.repeat))
				if m==null:good=false;break
				node.set_surface_override_material(slot,m)
				material_rows.append({"slot":slot,"material":m,"prior":original,"repeat":pin.repeat})
			else:material_rows.append({"slot":slot,"material":null,"prior":original,"repeat":pin.repeat})
		if not good or not _r356_fit(v,data.site,data.cells,node):good=false;break
		rows.append({"node":node,"phase":int(info.phase),"band":info.band,"source":path,"pose":node.transform,"material_rows":material_rows,"triangles":info.triangles})
	donor.free()
	if not good or rows.size()!=R356_ROLES.size():
		stage.queue_free();return {}
	var woodmat:=_r356_material(null,maps.wood,"wood")
	var stonemat:=_r356_material(null,maps.stone,"stone")
	if woodmat==null or stonemat==null:stage.queue_free();return {}
	var supplies:Array=[_r356_boxes(stage,anchor,woodmat,true,false),_r356_boxes(stage,anchor,stonemat,false,false)]
	var plinth:=_r356_boxes(stage,anchor,stonemat,false,true)
	for mesh:MeshInstance3D in supplies+[plinth]:
		if not _r356_fit(v,data.site,data.cells,mesh):stage.queue_free();return {}
		mesh.layers=data.holder.get_parent().layers
	return {"root":stage,"parent":data.holder,"rows":rows,"supplies":supplies,"plinth":plinth,"daub_bound":false,"model":v.sim.get_instance_id(),"maps":maps,"cell":data.site.pos}

static func r356_present(row:Dictionary,data:Dictionary,daub:Array):
	var stage:Node3D=row.root
	if not is_instance_valid(stage) or stage.get_parent()!=data.holder:return
	var phase:int=int(data.phase)
	if phase>=4 and not row.daub_bound and daub.size()==3:
		for r:Dictionary in row.rows:
			if r.band!="daub":continue
			var m:=_r356_material(r.material_rows[0].prior,daub,"daub",float(r.material_rows[0].repeat))
			if m!=null:
				r.node.set_surface_override_material(0,m);r.material_rows[0].material=m;row.daub_bound=true;row.maps["daub"]=daub
	for mesh:MeshInstance3D in row.supplies:mesh.visible=phase==0
	row.plinth.visible=phase in [1,2]
	for r:Dictionary in row.rows:
		r.node.visible=phase>=r.phase and (r.band!="daub" or row.daub_bound)
	stage.show()

static func r356_actual_rows(v,all_rows:Dictionary)->Array:
	var result:Array=[]
	for id:int in all_rows:
		var row:Dictionary=all_rows[id]
		var d:=r356_current(v,id)
		if d.is_empty() or row.model!=v.sim.get_instance_id() or row.cell!=d.site.pos or row.parent!=d.holder or not is_instance_valid(row.root) or not row.root.is_visible_in_tree():continue
		var roles:Array=[];var valid:=true;var visible_phase:int=0
		for r:Dictionary in row.rows:
			var node:MeshInstance3D=r.node
			if not is_instance_valid(node) or node.transform!=r.pose:valid=false;break
			if not node.is_visible_in_tree():continue
			var bound:Array=[]
			for p:Dictionary in r.material_rows:
				var m:=node.get_active_material(p.slot) as StandardMaterial3D
				if m==null or m!=p.material or not row.maps.has(r.band) or m.albedo_texture!=row.maps[r.band][0] or m.normal_texture!=row.maps[r.band][1] or m.roughness_texture!=row.maps[r.band][2]:valid=false;break
				bound.append([m.albedo_texture.get_width(),m.normal_texture.get_width(),m.roughness_texture.get_width()])
			visible_phase=maxi(visible_phase,int(r.phase))
			roles.append({"source":r.source,"triangles":r.triangles,"actual_original_uv_mesh":node.mesh.resource_path,"actual_bound_map_widths":bound})
		if valid:
			result.append({"site":id,"cell":[d.site.pos.x,d.site.pos.y],"actual_current_phase":d.phase,"actual_visible_authored_geometry_phase":visible_phase,"actual_original_plaster_bound":row.daub_bound,"actual_native_remaining":d.remaining,"actual_native_total":d.duration,"actual_native_fraction":d.fraction,"actual_native_builder_state":d.builder_state,"actual_native_builder":d.builder,"actual_paid_footprint_cells":d.cells.size(),"actual_supply_stacks_visible":row.supplies.all(func(m):return m.is_visible_in_tree()),"actual_plinth_visible":row.plinth.is_visible_in_tree(),"actual_authored_visible_roles":roles,"actual_partial_donor_scale":R356_SCALE,"actual_own_visible_only":true})
	return result
