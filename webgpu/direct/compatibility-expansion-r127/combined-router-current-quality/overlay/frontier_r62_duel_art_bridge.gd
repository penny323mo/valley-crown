extends "res://frontier_v21_crossroads_webgpu_bridge.gd"
## Distinct native current-only 2P core presentation, actual native view stays
## alive. No existing 4P/6P host/profile, terrain PBR or lease admission.
const DuelScope=preload("res://frontier_r62_duel_art_scope.gd")

func scope()->bool:
	return not disposed and DuelScope.active_view(v())
func input_allowed()->bool:
	return scope() and not v().save_busy and super.input_allowed()
func lifecycle_state()->String:
	if scope() and v().save_busy:return "saving"
	return super.lifecycle_state()
func _native_draw_opted()->bool:return false
func _pre_camera_host()->bool:return false
func _art_delta_enabled()->bool:return true # existing exact core fog cache only
func _grand_slot_enabled()->bool:return true
func _current_ridge_opted(_g)->bool:return false
func _construction_source_art_v2_enabled()->bool:return scope()
func _construction_progress_art_v3_enabled()->bool:return scope()
func _set_terrain_art(_packet:Dictionary,_g,_force_art:bool,_requested_count:int=4):
	# Fail closed even if an attached host later changes its advertised art
	# profile. This native preview has no product-landscape PBR source atlas.
	return
func _presentation_slot_row(g,b:Button,c:Callable,box:Rect2)->Dictionary:
	# Same actual compact deck action tokens as qualified R46 native view,
	# never synthesize command buttons or production actions.
	if not _grand_slot_enabled() or not c.is_valid() or not is_same(c.get_object(),g) or not b.is_visible_in_tree() or b.disabled:return {}
	if not g.pending.is_empty() or g.rally_mode or g.construction_retreat_actor>=0:return {}
	var method:=String(c.get_method())
	var args:Array=c.get_bound_arguments()
	if method!="compact_grid_manual" or args.size()!=1 or not args[0] is bool or not g.compact_grid_retract_enabled():return {}
	var action:=""
	if bool(args[0]) and b.name=="CompactGridReopen" and is_same(b,g.compact_grid_reopen) and not g.compact_grid_want_open:action="deck_open"
	elif not bool(args[0]) and b.name=="CompactGridClose" and is_same(b,g.compact_grid_close) and g.compact_grid_want_open:action="deck_close"
	if action.is_empty():return {}
	var picked:Array=g.picked_units().duplicate();picked.sort()
	var context:Array=[session(),action,method,args,picked,int(g.selected_facility),String(g.pending),String(g.deck_category),bool(g.compact_grid_want_open),b.text,[box.position.x,box.position.y,box.size.x,box.size.y]]
	return {"token":"button:"+str(b.get_instance_id())+":presentation:"+JSON.stringify(context).sha256_text(),"button":b,"action":action,"method":"presentation_control","rect":box}

func mount_web(_pre_camera:bool=false)->bool:return false # future isolated host not admitted
const DuelTerrain=preload("res://frontier_r62_duel_current_terrain.gd")
func snapshot(force_art:bool=false)->Dictionary:
	var packet:=super.snapshot(force_art)
	if not bool(packet.get("active",false)):return packet
	var g=v()
	for key:String in ["actors","sites","keeps","stocks","flags"]:
		var rows:Array=[]
		for row:Dictionary in packet[key]:
			var cell:=Vector2i(row.cell[0],row.cell[1])
			if not _visible(g,cell):continue
			# Entire visible footprint or no site row. Native view is still
			# present; do not disclose unseen projected occupied cells.
			if key=="sites" and not row.footprint.all(func(q):return _visible(g,Vector2i(q[0],q[1]))):continue
			rows.append(row)
		packet[key]=rows
	var ids:Array=packet.actors.map(func(row):return row.id)
	var old_selected:Array=packet.hud.selected
	packet.hud.selected=old_selected.filter(func(id):return id in ids)
	var old_facility:int=packet.hud.facility
	if not packet.sites.any(func(row):return row.id==packet.hud.facility):packet.hud.facility=-1
	if packet.hud.selected!=old_selected or packet.hud.facility!=old_facility:packet.hud.commands=[]
	packet["lineage"]=62
	packet["two_authority"]={"profile":DuelScope.PROFILE,"count":2,"geometry":DuelScope.GEOMETRY_ID,"model":DuelScope.MODEL_ID,"coordinate_space":"square_xz","cell_basis_world_xz":[[g.CELL,0.0],[0.0,g.CELL]],"native_direct_scene":true,"host_native_draw_lease":false,"native_current_only_art":true,"renderer_art_scope":"private_exact_native_duel_art_source","terrain_pbr_admitted":false,"save_mode":"fresh_only_codec_unqualified"}
	# Reuse the already separate native count-aware capture helpers on exact
	# V17/V15 identities. Do NOT call CurrentTerrain.snapshot: this private
	# preview doesn't mount the old product landscape atlas, and no 4P
	# art renderer is permitted to infer the missing 2P terrain PBR.
	packet["settlement_authority"]=TevySettlement.capture(g,2)
	packet["stock_art_current"]=CurrentStockArt.capture(g,packet.stocks,2)
	packet["nonwood_stock_art_current"]=NonwoodStockArt.capture(g,packet.stocks)
	# Same actual current intersection as model-authoritative visible rows.
	var actual_current:PackedByteArray=g.sight_now.duplicate()
	var model_visible:Dictionary=g.sim._repair_visible_cells(g.seat)
	for i:int in actual_current.size():
		if actual_current[i]>0 and not model_visible.has(g.sim.map.decode(i)):actual_current[i]=0
	packet["terrain"]=packet.terrain.duplicate(false)
	packet.terrain["current_b64"]=Marshalls.raw_to_base64(actual_current)
	var terrain_ready:bool=g.r62_refresh_actual_landscape()
	packet["duel_terrain_art_current"]=DuelTerrain.snapshot(g,2,true) if terrain_ready else {"schema":DuelTerrain.SCHEMA,"eligible":false,"reason":"actual 197-square producer unavailable"}
	packet["two_authority"]["native_cpu_terrain_ready"]=packet.duel_terrain_art_current.eligible
	packet["two_authority"]["terrain_pbr_admitted"]=false # native bytes are not Three visual admission
	packet["duel_paid_art_scope"]="own_current_paid_house_only"
	packet["duel_grounded_keeps"]=_grounded_keep_rows(g,packet.keeps)
	return packet

func _construction_source_art_pose(g,id:int)->Dictionary:
	var square_two:bool=g.sim.players.size()==2 and not g.sim.map.hex and g.sim.map.radius==98 and g.sim.map.width==197
	if not _construction_source_art_v2_enabled() or not DuelScope.active_view(g) or not square_two or g.sim.economy_profile!="grand_estates_realm" or not g._lab_scope() or g.staff_overview or id<0 or id>=g.sim.sites.size() or not g.facilities.has(id):return {}
	var s:Dictionary=g.sim.sites[id]
	if s.done or s.hp<=0.0 or s.get("legacy_pad",false) or s.kind!="housing":return {}
	var owner:int=s.owner
	if owner!=0:return {}
	var team:int=g.sim.players[owner].team
	if team!=0:return {}
	var fp:Array=g.sim.site_footprint(s.kind,s.pos,false)
	var expected_cells:int=9
	if fp.size()!=expected_cells or not fp.all(func(c):return _visible(g,c) and g.sim.blockers.has(c)):return {}
	var f:MeshInstance3D=g.facilities[id].get("foundation") as MeshInstance3D
	if not is_instance_valid(f) or not f.is_visible_in_tree() or f.global_transform.basis!=Basis.IDENTITY or f.global_position.distance_to(g.where(s.pos)+Vector3.UP*0.095)>0.00002:return {}
	var row:Dictionary={"schema":"vc-current-native-site-construction-presentation/2","actual_kind":s.kind,"actual_owner":owner,"actual_team":team,"site_id":id,"legacy_pad":false,"source_factory_git_blob":"e33037c8eeeb2a118b55edbd38b82c8418884d0d","origin":_vec3(f.global_position),"basis":[_vec3(f.global_transform.basis.x),_vec3(f.global_transform.basis.y),_vec3(f.global_transform.basis.z)],"native_footprint_cells":fp.size()}
	if _construction_progress_art_v3_enabled():
		var progress:Dictionary=_construction_progress_art(g,s)
		if progress.is_empty():return {}
		row["construction_progress"]=progress
	if owner==g.seat:
		var n:Node3D=g.facilities[id].get("construction") as Node3D
		if f.mesh!=null or not is_instance_valid(n) or n.get_parent()!=f or n.name!="PaidConstructionScene" or not n.is_visible_in_tree() or n.global_transform.basis!=Basis.IDENTITY or n.global_position.distance_to(f.global_position)>0.00002 or n.get_child_count()!=4:return {}
		var floor:MeshInstance3D=n.get_node_or_null("WeatheredOccupiedEarth") as MeshInstance3D
		var notice:MeshInstance3D=n.get_node_or_null("PausedWorkNotice") as MeshInstance3D
		if not is_instance_valid(floor) or not floor.material_override is ShaderMaterial or not is_instance_valid(notice):return {}
		var halted_value:Variant=(floor.material_override as ShaderMaterial).get_shader_parameter("halted")
		if typeof(halted_value)!=TYPE_BOOL or notice.is_visible_in_tree()!=bool(halted_value):return {}
		row.merge({"form":"own_native_stage","native_halted":halted_value,"native_mesh_class":"null","native_layer_triangles":[]})
		if halted_value:
			row["status"]="HOLD_NATIVE_HALTED_NOTICE_UNQUALIFIED"
			return row
		var names:Array=["WeatheredOccupiedEarth","StakesAndCarpentry","DressedStoneStock"]
		var triangles:Array=[4*expected_cells,288,72]
		var vertices:Array=[12*expected_cells,576,144]
		for i:int in names.size():
			var child:MeshInstance3D=n.get_node_or_null(names[i]) as MeshInstance3D
			if not is_instance_valid(child) or not child.is_visible_in_tree() or not child.mesh is ArrayMesh or child.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or child.get_child_count()!=0 or child.global_transform.basis!=Basis.IDENTITY or child.global_position.distance_to(f.global_position)>0.00002:return {}
			var mesh:ArrayMesh=child.mesh as ArrayMesh
			if mesh.get_surface_count()!=1 or mesh.surface_get_primitive_type(0)!=Mesh.PRIMITIVE_TRIANGLES or mesh.surface_get_array_len(0)!=vertices[i]:return {}
			var il:int=mesh.surface_get_array_index_len(0)
			if (il if il>0 else vertices[i])!=3*triangles[i]:return {}
			var mat:Material=child.get_active_material(0)
			if i==0:
				if not mat is ShaderMaterial:return {}
				var sh:ShaderMaterial=mat as ShaderMaterial
				if sh.shader==null or sh.shader.resource_path!="res://frontier_realm_construction_soil.gdshader" or sh.shader.code.sha256_text()!="fb969da48d633b18d818f06f377b114d363ca98c2d6a3a72c2bfebfa498632eb" or sh.get_shader_parameter("halted")!=false:return {}
				var tex:Texture2D=sh.get_shader_parameter("earth_albedo") as Texture2D
				if tex==null or tex.resource_path!="res://art/civic/civic_earth.png":return {}
			else:
				if not mat is StandardMaterial3D:return {}
				var m:StandardMaterial3D=mat as StandardMaterial3D
				var texture_path:String="res://art/settlement/barracks_boards.jpg" if i==1 else "res://art/settlement/barracks_ashlar.jpg"
				var tint:Color=Color("#a99a80") if i==1 else Color("#c5bba6")
				if m.albedo_texture==null or m.albedo_texture.resource_path!=texture_path or not m.albedo_color.is_equal_approx(tint) or not is_equal_approx(m.roughness,0.96) or not is_equal_approx(m.metallic_specular,0.04) or m.metallic!=0.0 or m.normal_enabled or m.ao_enabled or m.uv1_triplanar or m.uv1_world_triplanar or m.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or m.vertex_color_use_as_albedo or m.cull_mode!=BaseMaterial3D.CULL_BACK:return {}
		row["native_layer_triangles"]=triangles
		return row
	return {}

# No substitute model: require native licensed root + precise actual world
# transform and full current footprint. Metadata measures existing model
# path, materials and landscape grounding, not a new asset qualification.
func _grounded_keep_rows(g,keeps:Array)->Array:
	var rows:Array=[]
	if not scope() or not is_instance_valid(g.product_landscape):return rows
	for keep:Dictionary in keeps:
		if not keep.alive or not g.keep_views.has(keep.id):continue
		var cells:Array=g.sim.civic_keep_footprint(keep.id)
		if cells.is_empty() or not cells.all(func(c):return _visible(g,c)):continue
		var real:MeshInstance3D=g.keep_views[keep.id].get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
		if not is_instance_valid(real) or not real.is_visible_in_tree() or real.mesh==null:continue
		if not g.product_landscape.courtyard_ready(keep.id):continue
		var meshes:Array=real.find_children("*","MeshInstance3D",true,false)
		meshes.push_front(real)
		var actual:int=0
		var texture_paths:Dictionary={}
		for node:MeshInstance3D in meshes:
			if not node.is_visible_in_tree() or node.mesh==null:continue
			actual+=1
			for i:int in node.mesh.get_surface_count():
				var mat:Material=node.get_active_material(i)
				if mat is StandardMaterial3D and mat.albedo_texture!=null and not mat.albedo_texture.resource_path.is_empty():texture_paths[mat.albedo_texture.resource_path]=true
		if actual<1:continue
		rows.append({"schema":"vc-r62-duel-grounded-keep/1","id":keep.id,"team":keep.team,"mesh_resource_path":real.mesh.resource_path,"native_factory_path":"res://frontier_recovery_real_keep.gd","surface_count":real.mesh.get_surface_count(),"origin":_vec3(real.global_position),"basis":[_vec3(real.global_transform.basis.x),_vec3(real.global_transform.basis.y),_vec3(real.global_transform.basis.z)],"visible_mesh_count":actual,"native_texture_paths":texture_paths.keys(),"native_full_current_footprint":cells.size(),"actual_courtyard_ready":true})
	return rows
