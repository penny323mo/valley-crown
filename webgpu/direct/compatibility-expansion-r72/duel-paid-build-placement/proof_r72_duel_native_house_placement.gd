extends SceneTree
## One future run in isolated 2P native project only. No browser/export.
const Scene=preload("res://frontier_r62_duel_art_view.tscn")
const Scope=preload("res://frontier_r62_duel_art_scope.gd")
const Placement=preload("res://frontier_r72_duel_house_placement.gd")
const Bridge=preload("res://frontier_r62_duel_art_bridge.gd")
var failures:Array[String]=[]
var receipt:Dictionary={"schema":"vc-r72-duel-native-house-placement-proof/1","actual_native_only":true,"public":false,"renderer_qualified":false,"pass":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	receipt["failures"]=failures;receipt["pass"]=failures.is_empty()
	print("R72_DUEL_NATIVE_HOUSE_PLACEMENT_PROOF ",JSON.stringify(receipt));quit(0 if failures.is_empty() else 1)
func current(g,q:Vector2i)->bool:
	return g.sim.map.distance(q)<98 and g.visible_now(q) and g.sim._visible(0,q)
func verify_current(g,p:Dictionary)->bool:
	if not p.active or p.lineage!=62 or p.two_authority.profile!=Scope.PROFILE or p.terrain.width!=197 or p.terrain.radius!=98 or p.terrain.hex:return false
	var a:Dictionary=p.duel_terrain_art_current
	if not a.eligible or a.actual_map_width!=197 or a.actual_map_count!=2 or a.hex or a.coordinate_space!="square_xz" or a.cell_basis_world_xz!=[[.85,0.],[0.,.85]]:return false
	var fog:=Marshalls.base64_to_raw(p.terrain.current_b64)
	if fog.size()!=197*197:return false
	var origin:=Vector2i(a.origin[0],a.origin[1]);var size:=Vector2i(a.size[0],a.size[1])
	var design:=Marshalls.base64_to_raw(a.design_b64);var auth:=Marshalls.base64_to_raw(a.authority_b64)
	var road:=Marshalls.base64_to_raw(a.road_b64);var court:=Marshalls.base64_to_raw(a.court_b64)
	var n:int=size.x*size.y
	if n<1 or n>12500 or design.size()!=4*n or auth.size()!=4*n or road.size()!=36*n or court.size()!=36*n:return false
	var current_count:=0
	for y:int in size.y:
		for x:int in size.x:
			var q:=origin+Vector2i(x,y);var k:int=(y*size.x+x)*4
			if current(g,q):
				if auth[k]!=255 or fog[g.sim.map.index(q)]==0:return false
				if auth[k+1]!=0 and not g.sim.map.artery_cells.has(q):return false
				current_count+=1
				continue
			for ch:int in 4:
				if auth[k+ch]!=0 or design[k+ch]!=0:return false
			for sy:int in 3:
				for sx:int in 3:
					var j:int=((y*3+sy)*size.x*3+x*3+sx)*4
					for ch:int in 4:
						if road[j+ch]!=0 or court[j+ch]!=0:return false
	if current_count!=a.current_count:return false
	for key:String in ["actors","sites","stocks","keeps","flags"]:
		for row:Dictionary in p[key]:
			if not current(g,Vector2i(row.cell[0],row.cell[1])):return false
	for row:Dictionary in p.stock_art_current.rows+p.nonwood_stock_art_current.rows:
		var stock:Dictionary=g.sim.stock[row.id]
		if row.left!=stock.left or Vector2i(row.cell[0],row.cell[1])!=stock.pos:return false
		for xy:Array in row.cells:
			if not current(g,Vector2i(xy[0],xy[1])):return false
	return true
func old_fixture_candidate(g)->Dictionary:
	var entry:Vector2i=g.sim.players[0].entry
	var cells:Array=g.sim.map.area(entry,18)
	cells.sort_custom(func(a,b):return g.sim.map.distance(a-entry)<g.sim.map.distance(b-entry))
	for id:int in g.sim.players[0].worker_ids:
		var worker:Dictionary=g.sim.people[id]
		if worker.hp<=0. or worker.mode=="build":continue
		for q:Vector2i in cells:
			if g.sim.map.distance(q-entry)<g.sim.map.yard_radius+2:continue
			if g.sim.map.seats[0].yards.any(func(c):return g.sim.map.distance(q-c)<=g.sim.map.yard_radius):continue
			if g.sim.outposts.any(func(r):return g.sim.map.distance(q-r.pos)<=g.sim.map.yard_radius+2):continue
			if not g.sim.site_footprint("housing",q).all(func(c):return current(g,c) and g.sim._free(c) and not g.sim.map.artery_cells.has(c)):continue
			return {"id":id,"cell":q}
	return {}
func candidate(g)->Dictionary:
	# First independently record the previous *selection* (not command).
	# R67 alone did not preserve chosen id/cell, hence this reproduction
	# may identify a remaining fixture problem but not prove old history.
	var old:Dictionary=old_fixture_candidate(g)
	if not old.is_empty():
		var diagnosis:Dictionary=Placement.inspect(g,old.id,old.cell,true)
		receipt["legacy_candidate_reproduced"]={"id":old.id,"cell":[old.cell.x,old.cell.y],"inspection":diagnosis}
	else:receipt["legacy_candidate_reproduced"]={}
	var entry:Vector2i=g.sim.players[0].entry
	var cells:Array=g.sim.map.area(entry,18)
	cells.sort_custom(func(a,b):
		var da:int=g.sim.map.distance(a-entry);var db:int=g.sim.map.distance(b-entry)
		if da!=db:return da<db
		return a.x<b.x if a.x!=b.x else a.y<b.y)
	var local_denials:Dictionary={}
	var route_denials:Dictionary={}
	var full_checks:int=0
	var selected:Dictionary={}
	for id:int in g.sim.players[0].worker_ids:
		if not selected.is_empty() or full_checks>=12:break
		for q:Vector2i in cells:
			if full_checks>=12:break
			# A real off-yard build (not suggested-pad fallback); do not
			# impose the old erroneous near-flag/yard centre exclusion.
			if q in g.sim.map.seats[0].yards or g.sim.map.distance(q-entry)<g.sim.map.yard_radius+2:continue
			var local:Dictionary=Placement.inspect(g,id,q,false)
			if not local.ok:
				local_denials[local.reason]=int(local_denials.get(local.reason,0))+1;continue
			full_checks+=1
			var exact:Dictionary=Placement.inspect(g,id,q,true)
			if not exact.ok:
				route_denials[exact.reason]=int(route_denials.get(exact.reason,0))+1;continue
			selected={"id":id,"cell":q,"inspection":exact}
			break
	receipt["candidate_inspection"]={"local_denials":local_denials,"route_denials":route_denials,"full_read_only_checks":full_checks}
	return selected
func map_fair(g)->bool:
	var m=g.sim.map
	if m.player_count!=2 or m.width!=197 or m.radius!=98 or m.hex:return false
	var a:Dictionary=m.seats[0];var b:Dictionary=m.seats[1]
	if m.rotate(a.keep,2)!=b.keep or m.rotate(a.entry,2)!=b.entry or a.resources.size()!=b.resources.size() or a.yards.size()!=b.yards.size():return false
	var tally:Array=[[0,0,0],[0,0,0]]
	for i:int in a.resources.size():
		var x:Dictionary=a.resources[i];var y:Dictionary=b.resources[i]
		if x.kind!=y.kind or x.amount!=y.amount or m.rotate(x.cell,2)!=y.cell:return false
		tally[0][x.kind]+=x.amount;tally[1][y.kind]+=y.amount
	for i:int in a.yards.size():
		if m.rotate(a.yards[i],2)!=b.yards[i]:return false
	receipt["layout_resource_totals"]=tally
	return tally[0]==tally[1]
func run():
	var g=Scene.instantiate();root.add_child(g);await process_frame
	var b=Bridge.new(g,true)
	if not check(not b.snapshot().active and not g.start_lab(4,true),"no title data or wrong count"):finish();return
	g.title_new.pressed.emit()
	for i:int in 6:
		await process_frame
		if Scope.active_view(g):break
	g.set_process(false)
	if not check(Scope.active_view(g),"actual fresh 2P scene mounted"):finish();return
	if not check(not g.capture_realm_session().ok and not g.restore_lab_text("{}") and not is_instance_valid(g.pause_ui.save_button),"fresh-only fence"):finish();return
	if not check(map_fair(g),"197x197 two-seat mirrored spawn, yard and resource quantities"):finish();return
	var material:Dictionary=g.duel_product_materials.receipt(g)
	if not check(material.actual_ground_bound and material.ground_sizes==[2048,2048],"actual native ground bindings use original 2K diffuse sources"):receipt["native_materials"]=material;finish();return
	var p:Dictionary=b.snapshot(true)
	if not check(verify_current(g,p),"197x197 exact actual current CPU source and stock masks"):finish();return
	if not check(not p.duel_grounded_keeps.is_empty(),"actual visible native keep material/mesh and courtyard metadata"):finish();return
	receipt["opening"]={"actual_map_width":p.terrain.width,"current":p.duel_terrain_art_current.current_count,"road":p.duel_terrain_art_current.reserved_count,"stock_rows":p.stock_art_current.rows.size()+p.nonwood_stock_art_current.rows.size(),"keep_rows":p.duel_grounded_keeps.size(),"source_shader_sha":p.duel_terrain_art_current.source_shader_sha}
	var before_inspection_bank:Array=g.sim.bank(0)
	var before_inspection_sites:int=g.sim.sites.size()
	var before_inspection_blockers:Dictionary=g.sim.blockers.duplicate(true)
	var before_inspection_workers:Dictionary={}
	for id:int in g.sim.players[0].worker_ids:before_inspection_workers[id]=g.sim.people[id].duplicate(true)
	var plan:=candidate(g)
	var same:bool=g.sim.bank(0)==before_inspection_bank and g.sim.sites.size()==before_inspection_sites and g.sim.blockers==before_inspection_blockers
	for id:int in before_inspection_workers:same=same and g.sim.people[id]==before_inspection_workers[id]
	if not check(same,"read-only preflight made no paid or worker/blocker state change"):finish();return
	if not check(not plan.is_empty(),"exact fully admitted read-only off-yard house"):finish();return
	receipt["approved_plot"]={"id":plan.id,"cell":[plan.cell.x,plan.cell.y],"inspection":plan.inspection,"bank":g.sim.bank(0),"worker_mode":g.sim.people[plan.id].mode,"cargo":g.sim.people[plan.id].cargo}
	var bank:Array=g.sim.bank(0);var index:int=g.sim.sites.size()
	# One actual paid native model action, no retry or impersonated HUD test.
	var accepted:bool=g.sim.build_open(0,plan.id,"housing",plan.cell)
	if not accepted:
		receipt["native_denial_after_admitted_preview"]={"bank_after":g.sim.bank(0),"site_count_after":g.sim.sites.size(),"inspection_after":Placement.inspect(g,plan.id,plan.cell,true),"no_auto_retry":true}
	if not check(accepted,"one native paid open-ground house after full exact preflight"):finish();return
	if not check(g.sim.bank(0)==[bank[0],bank[1]-45,bank[2]] and g.sim.sites.size()==index+1,"single actual 45 wood debit"):finish();return
	g.refresh(0.0)
	var phase_ids:Dictionary={}
	for i:int in 350:
		if g.sim.sites[index].done:break
		var s:Dictionary=b.snapshot()
		if not check(verify_current(g,s),"current bounds preserved during construction"):finish();return
		for row:Dictionary in s.sites:
			if row.id!=index or not row.has("construction_art_pose"):continue
			var pose:Dictionary=row.construction_art_pose
			if pose.get("native_halted",true):continue
			if pose.native_footprint_cells==9 and pose.native_layer_triangles==[36,288,72] and pose.actual_owner==0 and pose.actual_kind=="housing":
				phase_ids[pose.construction_progress.phase]=true
		# Sample at bounded 10-tick cadence rather than hundreds of full crops.
		for tick:int in 10:
			g.advance_one()
			if g.sim.sites[index].done:break
		g.refresh(0.0)
		if i>=34:break
	if not check(g.sim.sites[index].done and not phase_ids.is_empty(),"actual completed house and observed paid construction source"):finish();return
	var completed:Dictionary=b.snapshot(true)
	check(verify_current(g,completed),"completed house and exact native current source")
	check(completed.settlement_authority.rows.any(func(r):return r.key=="site:"+str(index) and r.kind=="housing"),"completed actual native settlement source")
	var final_material:Dictionary=g.duel_product_materials.receipt(g)
	check(final_material.actual_ground_bound and final_material.paid_houses.any(func(r):return r.site==index and r.actual_footprint_cells==9 and r.native_geometry_triangles==1779 and r.actual_query_body_swapped and r.roles.size()==3 and r.roles.all(func(role):return role.diff_size==2048 and role.normal_size==1024 and role.arm_size==1024)),"actual completed paid house donor and material role bindings")
	receipt["native_materials"]=final_material
	receipt["paid_house"]={"wood_debit":45,"site":index,"native_stage_phases":phase_ids.keys(),"complete":g.sim.sites[index].done,"footprint":g.sim.site_footprint("housing",plan.cell).size(),"actual_direct_model_action":true,"hud_input_tested":false}
	b.dispose();g.queue_free();finish()
