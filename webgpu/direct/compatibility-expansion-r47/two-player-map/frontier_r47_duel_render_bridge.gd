extends "res://frontier_v21_crossroads_webgpu_bridge.gd"
## Distinct native current-only 2P core presentation, actual native view stays
## alive. No existing 4P/6P host/profile, terrain PBR or lease admission.
const DuelScope=preload("res://frontier_r47_duel_scope.gd")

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
func _construction_source_art_v2_enabled()->bool:return false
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

func mount_web(_pre_camera:bool=false)->bool:
	# No current released host implements the new profile. Require exact
	# model, geometry, protocol and separate art profile; 4P cannot mount it.
	if not OS.has_feature("web"):return false
	var ready:Variant=JavaScriptBridge.eval("(function(){var h=window.ValleyCrownRenderBridge;return h&&h.enabled===true&&h.two_authority_profile==='vc-r47-crossroads-duel-two/1'&&h.two_authority_geometry==='v15_civic_crossroads_2p_geometry_v1'&&h.two_authority_model==='v17_civic_crossroads_timber_model_2p_v1'&&h.art_profile==='r47-duel-current-core'?'ready':'absent';})()",true)
	return str(ready)=="ready" and super.mount_web(false)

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
	packet["lineage"]=47
	packet["two_authority"]={"profile":DuelScope.PROFILE,"count":2,"geometry":DuelScope.GEOMETRY_ID,"model":DuelScope.MODEL_ID,"coordinate_space":"square_xz","cell_basis_world_xz":[[g.CELL,0.0],[0.0,g.CELL]],"native_direct_scene":true,"host_native_draw_lease":false,"native_current_only_art":true,"renderer_art_scope":"core_fog_road_and_current_models_only","terrain_pbr_admitted":false,"save_mode":"fresh_only_codec_unqualified"}
	# Reuse the already separate native count-aware capture helpers on exact
	# V17/V15 identities. Do NOT call CurrentTerrain.snapshot: this private
	# preview doesn't mount the old product landscape atlas, and no 4P
	# art renderer is permitted to infer the missing 2P terrain PBR.
	packet["settlement_authority"]=TevySettlement.capture(g,2)
	packet["stock_art_current"]=CurrentStockArt.capture(g,packet.stocks,2)
	packet["nonwood_stock_art_current"]=NonwoodStockArt.capture(g,packet.stocks)
	return packet
