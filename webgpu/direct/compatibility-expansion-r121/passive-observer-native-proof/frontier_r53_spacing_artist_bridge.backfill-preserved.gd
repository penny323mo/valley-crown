extends "res://frontier_r51_spacing_render_bridge.gd"
## R53 separate artist wire. No old native draw lease, legacy save or model writes.
## A new exact PCK and route proof are mandatory; never load this on R52 bytes.
const R53_WIRE="vc-r53-spacing-three-render/1"
const R53_HOST="ValleyCrownSpacingThreeBridge"
const R53_ART="vc-r53-current-spacing-art/1"
# Explicit no-renderer native-only host profile, never an art admission.
const NATIVE_READBACK_ONLY_PROFILE="vc-r120-native-only-passive-observer/1"
func _native_readback_only()->bool:return false
const R53Terrain=preload("res://frontier_r53_spacing_current_terrain.gd")
const R53Town=preload("res://frontier_v22_tevy_settlement_authority.gd")
const R53Wood=preload("res://frontier_v22_current_stock_art_authority.gd")
const R53Stock=preload("res://frontier_v23_nonwood_stock_art_authority.gd")

# Port the genuine exact old native paid source observer, but only on
# separately scoped R50 model. If actual source factory is not mounted the
# original mesh/material checks return {}, never invent a construction stage.
func _construction_source_art_v2_enabled()->bool:return scope()
func _construction_progress_art_v3_enabled()->bool:return scope()
func _construction_count_two_paid_v3_enabled(_g)->bool:return false
func _construction_count_six_paid_v3_enabled(_g)->bool:return false

func _construction_source_art_pose(g,id:int)->Dictionary:
	var count_two:bool=_construction_count_two_paid_v3_enabled(g)
	var count_six:bool=_construction_count_six_paid_v3_enabled(g)
	var square_four:bool=g.sim.players.size()==4 and not g.sim.map.hex and g.sim.map.radius==128 and g.sim.map.width==257
	if not _construction_source_art_v2_enabled() or not SpacingScope.active_view(g) or not square_four or count_two or count_six or g.sim.economy_profile!="grand_estates_realm" or not g._lab_scope() or g.staff_overview or id<0 or id>=g.sim.sites.size() or not g.facilities.has(id):return {}
	var s:Dictionary=g.sim.sites[id]
	if s.done or s.hp<=0.0 or s.get("legacy_pad",false) or s.kind not in ["housing","barracks","stable","market","storehouse"]:return {}
	var owner:int=s.owner
	if count_two or count_six:
		if owner!=0 or s.kind!="barracks":return {}
	elif owner<0 or owner>=4:return {}
	var team:int=g.sim.players[owner].team
	if count_two or count_six:
		if team!=0:return {}
	elif team!=(0 if owner<2 else 1):return {}
	var fp:Array=g.sim.site_footprint(s.kind,s.pos,false)
	var expected_cells:int=19 if count_six else (9 if s.kind=="housing" else (25 if s.kind=="storehouse" else 21))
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
		var triangles:Array=[(6 if count_six else 4)*expected_cells,288,72]
		var vertices:Array=[(18 if count_six else 12)*expected_cells,576,144]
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
	# Non-own actual source is a normal visible untextured BoxMesh. It is
	# validated terrain/site context only; v2 deliberately renders new source art.
	if not f.mesh is BoxMesh or f.mesh.get_surface_count()!=1 or f.get_child_count()!=0 or f.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_ON:return {}
	var box:BoxMesh=f.mesh as BoxMesh
	var sizes:Dictionary={"housing":Vector3(2.2,.19,1.8),"barracks":Vector3(3.08,.19,1.84),"stable":Vector3(3.68,.19,2.42),"market":Vector3(2.7,.19,2.0),"storehouse":Vector3(2.9,.19,2.9)}
	if not box.size.is_equal_approx(sizes[s.kind]) or box.get_faces().size()!=36:return {}
	var active:Material=f.get_active_material(0)
	if not active is StandardMaterial3D:return {}
	var sm:StandardMaterial3D=active as StandardMaterial3D
	if sm.albedo_texture!=null or not sm.albedo_color.is_equal_approx(Color("#927955")) or not is_equal_approx(sm.roughness,.93) or sm.metallic!=0.0 or not is_equal_approx(sm.metallic_specular,.5) or sm.normal_enabled or sm.ao_enabled or sm.uv1_triplanar or sm.uv1_world_triplanar or sm.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or sm.vertex_color_use_as_albedo or sm.cull_mode!=BaseMaterial3D.CULL_BACK:return {}
	var rgb:Color=sm.albedo_color
	row.merge({"form":"visible_native_box","native_halted":null,"native_mesh_class":"BoxMesh","native_layer_triangles":[12],"native_box_size":_vec3(box.size),"native_box_shadow":true,"native_box_texture":false,"native_box_srgb":[rgb.r,rgb.g,rgb.b,rgb.a],"native_box_roughness":sm.roughness,"native_box_metallic":sm.metallic,"native_box_metallic_specular":sm.metallic_specular})
	return row

func _backfill_current_construction_poses(g,packet:Dictionary)->void:
	# Old inherited snapshot already calls the virtual observer; check
	# every own/current site again only if it lacks a witness. Do not create
	# an invented fallback source or any old native draw admission.
	for row:Dictionary in packet.sites:
		if not row.done and not row.has("construction_art_pose"):
			var pose:=_construction_source_art_pose(g,row.id)
			if not pose.is_empty():row["construction_art_pose"]=pose

func snapshot(force_art:bool=false)->Dictionary:
	var packet:=super.snapshot(force_art)
	packet["schema"]=R53_WIRE
	if not bool(packet.get("active",false)):return packet
	var g=v()
	# R51 already filtered actor/site/stock/keep to model+view current
	# visibility. For R53 terrain, project the same intersection without
	# mutating either actual fog or the parent bridge's cached dictionary.
	var actual_current:PackedByteArray=g.sight_now.duplicate()
	var model_visible:Dictionary=g.sim._repair_visible_cells(g.seat)
	if _native_readback_only():
		# Equivalent intersection, but enumerate actual model-visible keys
		# instead of every map cell. Copy ONLY actual native view bytes.
		# Range check x/y first: map.index() accepts out-of-map coordinates
		# and without this check could alias an unrelated in-map row.
		var view_current:PackedByteArray=g.sight_now
		actual_current.fill(0)
		var radius:int=g.sim.map.radius
		for key:Variant in model_visible:
			if not key is Vector2i:continue
			var c:Vector2i=key
			if c.x< -radius or c.x>radius or c.y< -radius or c.y>radius:continue
			var i:int=g.sim.map.index(c)
			if i>=0 and i<view_current.size() and g.sim.map.decode(i)==c:actual_current[i]=view_current[i]
	else:
		for i:int in actual_current.size():
			if actual_current[i]>0 and not model_visible.has(g.sim.map.decode(i)):actual_current[i]=0
	packet["terrain"]=packet.terrain.duplicate(false)
	packet.terrain["current_b64"]=Marshalls.raw_to_base64(actual_current)
	# Refresh the actual native landscape even when no optional crop is sent.
	var terrain_ready:bool=g.r53_refresh_actual_landscape()
	if _native_readback_only():
		_backfill_current_construction_poses(g,packet)
		# Optional Three consumes these two payloads; native-only does not.
		# Never report a renderer-ready crop, or infer native ground absent.
		packet["terrain_art_current"]={"schema":R53Terrain.SCHEMA,"eligible":false,"reason":"explicit_native_only_observer_no_optional_renderer_crop"}
		packet["settlement_authority"]={"schema":"vc-r183-settlement-authority/1","eligible":false}
		packet["stock_art_current"]=R53Wood.capture(g,packet.stocks,4)
		packet["nonwood_stock_art_current"]=R53Stock.capture(g,packet.stocks)
		packet["r53_render_authority"]={"schema":R53_ART,"base_scope":SpacingScope.PROFILE,"model":SpacingScope.MODEL_ID,"geometry":SpacingScope.GEOMETRY_ID,"source_view_script":SpacingScope.VIEW_PATH,"actual_terrain_eligible":false,"native_canvas_required":true,"native_draw_lease":false,"native_simulation_mutation":false,"public":false,"native_readback_only":NATIVE_READBACK_ONLY_PROFILE,"actual_native_landscape_refreshed":terrain_ready}
		return packet
	var terrain:Dictionary=R53Terrain.snapshot(g,4,true) if terrain_ready else {"schema":R53Terrain.SCHEMA,"eligible":false,"reason":"exact RegionalTerrain/forecourt CPU source unavailable"}
	var settlement:Dictionary=R53Town.capture(g,4)
	var rows:Array=[]
	for row:Dictionary in settlement.get("rows",[]):
		if row.kind=="town_center":
			if packet.keeps.any(func(q):return q.id==row.id and q.cell==row.cell and q.world==row.pose.world):rows.append(row)
		else:
			for q:Dictionary in packet.sites:
				if q.id!=row.id or q.kind!=row.kind or q.owner<0 or q.team!=row.team or q.cell!=row.cell or q.world!=row.pose.world or not q.done or q.footprint.size()!=row.cells.size():continue
				var same_mask:=true
				for c:Array in row.cells:
					if c not in q.footprint:same_mask=false;break
				if same_mask:rows.append(row)
				break
	settlement["rows"]=rows
	_backfill_current_construction_poses(g,packet)
	packet["settlement_authority"]=settlement
	packet["stock_art_current"]=R53Wood.capture(g,packet.stocks,4)
	packet["nonwood_stock_art_current"]=R53Stock.capture(g,packet.stocks)
	packet["terrain_art_current"]=terrain
	packet["r53_render_authority"]={"schema":R53_ART,"base_scope":SpacingScope.PROFILE,"model":SpacingScope.MODEL_ID,"geometry":SpacingScope.GEOMETRY_ID,"source_view_script":SpacingScope.VIEW_PATH,"actual_terrain_eligible":bool(terrain.get("eligible",false)),"native_canvas_required":true,"native_draw_lease":false,"native_simulation_mutation":false,"public":false}
	return packet

func dispatch(raw:String)->Dictionary:
	# R53 callers are not permitted to issue old R51/R180 requests.
	# Delegate only the exact new envelope to the existing strict native
	# UI callback router; do not create a second command implementation.
	if disposed or busy or applying or raw.to_utf8_buffer().size()>MAX_REQUEST:
		return _r53_invalid("busy_or_bad_size")
	var q=JSON.parse_string(raw)
	if not q is Dictionary or q.get("schema")!=R53_WIRE:return _r53_invalid("bad_r53_schema")
	q["schema"]=SPACING_WIRE
	var result:=super.dispatch(JSON.stringify(q))
	result["schema"]=R53_WIRE
	return result

func _r53_invalid(reason:String)->Dictionary:
	return {"schema":R53_WIRE,"session":session(),"request_id":0,"accepted":false,"reason":reason,"snapshot":snapshot()}

func mount_web(_pre_camera:bool=false)->bool:
	if disposed or not OS.has_feature("web"):return false
	var ready:Variant=JavaScriptBridge.eval("(function(){try{var h=window.ValleyCrownSpacingThreeBridge;return h&&h.enabled===true&&h.protocol==='vc-r53-spacing-three-render/1'&&h.profile==='vc-r51-spacing-four/1'&&h.model==='vc-r50-timber-reserved-contacts/1'&&h.geometry==='v15_civic_crossroads_4p_geometry_v1'&&h.nativeCanvasRequired===true?'ready':'absent';}catch(e){return 'absent';}})()",true)
	if str(ready)!="ready":return false
	host=JavaScriptBridge.get_interface(R53_HOST)
	if host==null or str(host.protocol)!=R53_WIRE or host.enabled!=true:
		host=null;return false
	request_callback=JavaScriptBridge.create_callback(_on_request)
	host.attach(request_callback)
	v().get_tree().process_frame.connect(publish)
	return true

func publish():
	if host==null or disposed or busy or applying:return
	var now:=Time.get_ticks_msec()
	if now-last_publish_ms<500:return
	last_publish_ms=now
	_send({"schema":R53_WIRE,"type":"snapshot","snapshot":snapshot()})
