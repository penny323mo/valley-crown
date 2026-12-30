extends "res://frontier_v21_crossroads_webgpu_bridge.gd"
## Separate native projection + genuine existing UI input. Deliberately
## not the old 4P or six-seat renderer protocol. Native canvas stays onscreen.
const SpacingScope=preload("res://frontier_r51_spacing_scope.gd")
const SPACING_WIRE="vc-r51-native-spacing-render/1"
const SPACING_HOST="ValleyCrownSpacingRenderBridge"

func scope()->bool:return not disposed and SpacingScope.active_view(v())
func _native_draw_opted()->bool:return false
func _pre_camera_host()->bool:return false
func _current_ridge_opted(_g)->bool:return false
func _art_delta_enabled()->bool:return true
func _grand_slot_enabled()->bool:return scope()

func _presentation_slot_row(g,b:Button,c:Callable,box:Rect2)->Dictionary:
	# This inherited fresh native view uses real compact deck controls, not
	# the old product console. Explicit existing callback and button checks.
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

func _lifecycle_buttons()->Dictionary:
	var rows:=super._lifecycle_buttons()
	for token:String in rows.keys():
		if rows[token].action in ["request_save","confirm_save","cancel_save","resume_external_renderer"]:rows.erase(token)
	return rows

func snapshot(force_art:bool=false)->Dictionary:
	var packet:=super.snapshot(force_art)
	packet["schema"]=SPACING_WIRE
	if not bool(packet.get("active",false)):return packet
	var g=v()
	# Enforce BOTH native human-view and model-visible current cells, even
	# for own/allied actors. Never expose hidden goal/path or traffic state.
	for key:String in ["actors","sites","keeps","stocks","flags"]:
		var rows:Array=[]
		for row:Dictionary in packet[key]:
			var cell:=Vector2i(row.cell[0],row.cell[1])
			if not _visible(g,cell):continue
			if key=="actors":
				if not g.sim.people.has(row.id) or g.sim.people[row.id].pos!=cell:continue
				# world is actual native rendered transform; distinguish exact
				# logical cell center instead of misrepresenting interpolation or
				# the inherited harmless home-entry cosmetic visual placement.
				row["cell_world"]=_vec3(g.where(cell))
			elif key=="sites":
				var actual:Dictionary=g.sim.sites[row.id]
				var footprint:Array=g.sim.site_footprint(actual.kind,actual.pos,actual.get("legacy_pad",false))
				if not footprint.all(func(c):return _visible(g,c)):continue
				row["footprint"]=footprint.map(func(c):return _cell(c))
			rows.append(row)
		packet[key]=rows
	var ids:Array=packet.actors.map(func(row):return row.id)
	packet.hud.selected=packet.hud.selected.filter(func(id):return id in ids)
	if not packet.sites.any(func(row):return row.id==packet.hud.facility):packet.hud.facility=-1
	# No old art authority, legacy lineage, renderer lease or recovery packet.
	for key:String in ["settlement_authority","stock_art_current","nonwood_stock_art_current","native_ridge_art_current","native_draw_budget","native_viewport_recovery","own_logistics_current","outpost_stock_presentation","ash_settlement_authority","terrain_art_current"]:
		packet.erase(key)
	packet["lineage"]=51
	packet["spacing_authority"]={"profile":SpacingScope.PROFILE,"model":SpacingScope.MODEL_ID,"native_model_identity":g.sim.open_identity,"geometry":SpacingScope.GEOMETRY_ID,"count":4,"coordinate_space":"square_xy","cell_basis_world_xz":[[g.CELL,0.0],[0.0,g.CELL]],"native_direct_scene":true,"native_canvas_required":true,"host_native_draw_lease":false,"save_mode":"fresh_only_codec_unqualified"}
	return packet

func _reply(ok:bool,reason:String,id:int=0)->Dictionary:
	return {"schema":SPACING_WIRE,"session":session(),"request_id":id,"accepted":ok,"reason":reason,"snapshot":snapshot()}

func dispatch(raw:String)->Dictionary:
	# Never accept an old renderer /1 request or bypass world exclusions.
	# Translate our own strict envelope only internally to the inherited
	# native UI callback router. No external legacy decoder accepts R51.
	if disposed or busy or applying or raw.to_utf8_buffer().size()>MAX_REQUEST:return _reply(false,"busy_or_bad_size")
	var q=JSON.parse_string(raw)
	if not q is Dictionary or q.get("schema")!=SPACING_WIRE:return _reply(false,"bad_spacing_schema")
	var t:String=String(q.get("type",""))
	if t=="snapshot":
		return _reply(q.size()==2,"snapshot" if q.size()==2 else "invalid_fields")
	var fields:Array=["schema","session","sequence","request_id","type"]
	match t:
		"world_tap_px":fields.append("at")
		"world_box_px":fields.append_array(["a","b"])
		"camera":fields.append_array(["pan","zoom"])
		"command","lifecycle":fields.append("token")
		_:return _reply(false,"unknown_spacing_action")
	if q.size()!=fields.size() or not fields.all(func(k):return q.has(k)):return _reply(false,"invalid_fields")
	var sid:=session()
	if sid<=0 or not _integer(q.session) or int(q.session)!=sid or not _integer(q.sequence) or int(q.sequence)!=seq or not _integer(q.request_id) or int(q.request_id)<=0:
		return _reply(false,"stale_spacing_snapshot")
	var inner:Dictionary=q.duplicate()
	inner.erase("sequence")
	inner["schema"]=PROTOCOL
	var result:=super.dispatch(JSON.stringify(inner))
	result["schema"]=SPACING_WIRE
	return result

func mount_web(_pre_camera:bool=false)->bool:
	if disposed or not OS.has_feature("web"):return false
	var ready:Variant=JavaScriptBridge.eval("(function(){try{var h=window.ValleyCrownSpacingRenderBridge;return h&&h.enabled===true&&h.protocol==='vc-r51-native-spacing-render/1'&&h.profile==='vc-r51-spacing-four/1'&&h.model==='vc-r50-timber-reserved-contacts/1'&&h.geometry==='v15_civic_crossroads_4p_geometry_v1'&&h.nativeCanvasRequired===true?'ready':'absent';}catch(e){return 'absent';}})()",true)
	if str(ready)!="ready":return false
	host=JavaScriptBridge.get_interface(SPACING_HOST)
	if host==null or str(host.protocol)!=SPACING_WIRE or host.enabled!=true:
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
	_send({"schema":SPACING_WIRE,"type":"snapshot","snapshot":snapshot()})
