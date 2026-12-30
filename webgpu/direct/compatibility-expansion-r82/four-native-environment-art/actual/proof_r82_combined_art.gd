extends SceneTree
## Exact actual R82 art/authority fixture only. No render, browser, fake paid site.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Precinct=preload("res://frontier_stronghold_precinct.gd")
const Field=preload("res://frontier_satellite_field_art.gd")
var failures:Array[String]=[]
var evidence:Dictionary={"scope":"actual native current material/mesh binding and ordinary paid barracks fixed ticks; no fixture treasury, no browser or GPU or screenshot"}
var v
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	evidence.merge({"schema":"vc-r82-native-combined-art-proof/1","pass":failures.is_empty(),"failures":failures,"browser":false,"actual_raster":false,"phone":false,"public":false})
	print("R82_NATIVE_COMBINED_ART_PROOF "+JSON.stringify(evidence))
	if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
	quit(0 if failures.is_empty() else 1)
func _current(c:Vector2i)->bool:return v.visible_now(c) and v.sim._visible(v.seat,c)
func _geom()->Dictionary:
	return {"stock_masks":v.sim.map.stock_mask.duplicate(true),"keep_footprint":v.sim.civic_keep_footprint(v.seat).duplicate(true),"keep_nodes":v.keep_views.size()}
func _native_query(original:MeshInstance3D)->Dictionary:
	var center:Vector2i=v.sim.players[v.seat].keep
	var ground:Vector3=v.where(center)
	var ray:Vector3=-v.camera.global_transform.basis.z
	return {"seat":v.stronghold_at(center,ground,ray),"precinct":Precinct.ray_hit(v.keep_views[v.seat],ground,ray),"old_mesh":original.mesh.get_instance_id(),"transform":str(original.global_transform),"layers":original.layers}
func _refresh_no_model_mutation()->bool:
	var before:Dictionary={"stock":v.sim.stock.duplicate(true),"people":v.sim.people.duplicate(true),"bank":v.sim.bank(v.seat).duplicate(true),"sites":v.sim.sites.duplicate(true),"tick":v.sim.ticks}
	v.refresh(0.)
	return before=={"stock":v.sim.stock,"people":v.sim.people,"bank":v.sim.bank(v.seat),"sites":v.sim.sites,"tick":v.sim.ticks}
func _roles_good(rows:Array)->bool:
	if rows.size()!=3:return false
	var seen:Dictionary={}
	for row:Dictionary in rows:
		if row.diffuse_pixels!=2048 or row.normal_pixels!=1024 or row.arm_pixels!=1024:return false
		var key:String=str(row.role)+":"+str(row.triangles)
		seen[key]=true
		if row.role=="dressed_l1" and (row.old_diffuse_pixels!=256 or row.diffuse_sha256!="63cc2220ed9e72c8dda620474c10fc26657552c5309c77c114b5ac725edfb902"):return false
		if row.role=="wood_l1" and (row.old_diffuse_pixels!=128 or row.diffuse_sha256!="90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413"):return false
	return seen.has("dressed_l1:6702") and seen.has("wood_l1:48") and seen.has("wood_l1:180")
func _candidate_hall()->Dictionary:
	var g=v.sim
	var entry:Vector2i=g.players[v.seat].entry
	var candidates:Array=g.map.area(entry,22)
	candidates.sort_custom(func(a,b):return g.map.distance(a-entry)<g.map.distance(b-entry))
	var checks:=0
	for site:Vector2i in candidates:
		if g.map.distance(site-entry)<8:continue
		var point:Vector2=v.camera.unproject_position(v.where(site))
		if v.camera.is_position_behind(v.where(site)) or not v.get_viewport().get_visible_rect().grow(-12.).has_point(point):continue
		var footprint:Array=g.site_footprint("barracks",site)
		if not footprint.all(func(c):return _current(c) and g._free(c) and not g.map.artery_cells.has(c)):continue
		if g.people.values().any(func(a):return a.hp>0. and a.pos in footprint):continue
		for id:int in g.players[v.seat].worker_ids:
			var a:Dictionary=g.people[id]
			if a.hp<=0. or a.mode=="build" or a.cargo>0:continue
			checks+=1
			if g.preview_open_barracks(v.seat,id,site):return {"site":site,"worker":id,"checks":checks}
			if checks>=24:return {}
	return {}
func _visible_wood_target()->Dictionary:
	for id:int in v.resource_views:
		var p:Dictionary=v.sim.stock[id]
		if p.kind!=1 or p.source>=0 or p.left<=0 or p.owner<0 or id not in v.sim.players[p.owner].stocks or Field.is_field(v,id):continue
		if not v.sim.map.stock_mask.has(p.pos) or not v.sim.map.stock_mask[p.pos].all(func(c):return _current(c)):continue
		var pieces:Array=v.resource_views[id]
		if pieces.size()!=1 or not pieces[0] is MeshInstance3D:continue
		var mi:MeshInstance3D=pieces[0]
		if mi.is_visible_in_tree() and mi.has_meta("belt_photo_mesh"):return {"id":id,"pos":p.pos}
	return {}
func run():
	v=Scene.instantiate();root.add_child(v);await process_frame
	if not check(v.start_lab(4,true),"exact actual R51 4P starts"):finish();return
	v.set_process(false)
	if not check(Scope.active_view(v),"actual live native scope"):finish();return
	var geo:=_geom()
	var original:MeshInstance3D=v.keep_views[v.seat].get_node("LicensedCompleteCastle")
	var q0:=_native_query(original)
	check(_refresh_no_model_mutation(),"actual visual refresh preserves native model")
	var k:Dictionary=v.r78_detailed_keep_receipt()
	check(k.actual_visible_detail and k.source_triangles==15600 and k.old_query_triangles==8570 and k.original_visible_query_body_retained,"actual detailed keep binding and original query")
	check(k.native_2k_structural_slots.size()==1 and k.native_2k_structural_slots[0].diffuse_pixels==2048 and k.native_2k_structural_slots[0].normal_pixels==1024 and k.native_2k_structural_slots[0].arm_pixels==1024,"actual structural stone source maps")
	# Gradual real native material decode/assignment after actual tick26,
	# not fabricated completion or a manually incremented frame counter.
	v.sim.advance_ticks(26)
	var architecture:Dictionary={}
	for frame:int in range(10):
		await process_frame
		check(_refresh_no_model_mutation(),"castle art refresh preserves model")
		architecture=v.r82_native_architecture.receipt(v)
		if _roles_good(architecture.current_onscreen_castle_roles):break
	evidence["castle_architecture"]=architecture
	check(_roles_good(architecture.get("current_onscreen_castle_roles",[])),"actual castle dressed ashlar and both authored wood slots bound")
	var q1:=_native_query(original)
	check(q0.seat==0 and q1.seat==q0.seat and q1.precinct==q0.precinct and q1.old_mesh==q0.old_mesh and q1.transform==q0.transform and q1.layers==0,"actual original native query and transform preserved")
	check(_geom()==geo,"native keep and stock geometry unchanged")
	evidence["keep"]=v.r78_detailed_keep_receipt();evidence["keep_query_before"]=q0;evidence["keep_query_after"]=q1
	var env:Dictionary=v.r82_native_environment_receipt()
	check(env.actual_normal_maps_bound and env.normal_source_pixels==[1024,1024] and v.r70_native_hd_receipt().native_ground_actual_bound,"actual genuine native grass/track normal and original 2K diffuse bindings")
	# Exact native R53 terrain shader swap, copied parameter identity.
	var contact:bool=v.r53_refresh_actual_landscape()
	var after_contact:Dictionary=v.r82_native_environment_receipt()
	evidence["actual_r53_forecourt_mounted"]=contact
	check(contact and after_contact.actual_normal_maps_bound and v.r70_native_hd_receipt().native_ground_actual_bound,"R53 actual native forecourt retains real texture/sight bindings")
	if env.actual_active_grove_count==0:
		var target:=_visible_wood_target()
		if not target.is_empty():
			# Actual native camera pan to an already-current exact stock,
			# never change visibility or create/reposition resource.
			var focus:Vector3=v.focus
			v.pan(v.where(target.pos)-v.focus)
			v.sim.advance_ticks(1)
			check(_refresh_no_model_mutation(),"forest art refresh preserves actual model")
			env=v.r82_native_environment_receipt()
			v.pan(focus-v.focus)
	evidence["environment"]=env
	check(env.actual_active_grove_count>0 and env.actual_active_grove_count<=6,"actual current native tree grove geometry")
	for row:Dictionary in env.actual_current_groves:
		check(row.triangles==6404 and row.surface_count==5 and row.trees==3,"actual authored tree count and geometry")
	check(_geom()==geo,"forest art preserves exact stock and keep masks")
	# Existing ordinary opening treasury, no injected funds; one exact
	# read-only candidate and ordinary native build_open, no command retry.
	var hall:=_candidate_hall()
	if hall.is_empty() or v.sim.bank(v.seat)[1]<70:
		evidence["hall"]={"status":"not_reached_no_current_legal_plot_or_wood"}
		check(false,"actual paid hall legal affordable candidate")
		finish();return
	var site_count:int=v.sim.sites.size();var bank:Array=v.sim.bank(v.seat)
	var paid:bool=v.sim.build_open(v.seat,hall.worker,"barracks",hall.site)
	if not check(paid and v.sim.sites.size()==site_count+1 and v.sim.bank(v.seat)==[bank[0],bank[1]-70,bank[2]],"one actual native paid barracks exact 70 wood debit"):
		evidence["hall"]={"status":"native_build_refused_or_charge_mismatch"};finish();return
	var started:int=v.sim.ticks
	var site_cells:Array=v.sim.site_footprint("barracks",hall.site).duplicate()
	for tick:int in range(400):
		if v.sim.sites[site_count].done:break
		v.sim.advance_ticks(1)
	if not check(v.sim.sites[site_count].done,"ordinary paid native construction completed via fixed ticks"):
		evidence["hall"]={"status":"paid_but_not_completed","ticks":v.sim.ticks-started};finish();return
	for frame:int in range(11):
		await process_frame
		check(_refresh_no_model_mutation(),"paid hall art refresh preserves actual model")
		architecture=v.r82_native_architecture.receipt(v)
		if architecture.current_onscreen_paid_halls.any(func(row):return row.site==site_count):break
	var rows:Array=architecture.current_onscreen_paid_halls.filter(func(row):return row.site==site_count)
	var material_rows:Array=rows[0].material_slots if rows.size()==1 else []
	check(material_rows.size()==2 and material_rows.any(func(row):return row.role=="Tile_Red" and row.diffuse_pixels==2048 and row.normal_pixels==1024 and row.arm_pixels==1024 and row.triangles==62) and material_rows.any(func(row):return row.role=="Door_Wood" and row.diffuse_pixels==2048 and row.normal_pixels==1024 and row.arm_pixels==1024 and row.triangles==202),"actual paid completed hall roof/door source maps")
	check(v.sim.site_footprint("barracks",hall.site)==site_cells and _geom()==geo,"paid hall art preserves actual physical site mask and existing stock/keep")
	evidence["hall"]={"status":"actual_paid_completed","site":site_count,"construction_ticks":v.sim.ticks-started,"paid_wood":70,"actual_footprint_cells":site_cells.size(),"rows":rows,"architecture_errors":architecture.current_onscreen_errors}
	finish()
