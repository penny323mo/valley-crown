extends SceneTree
## Future one integrated real native scene + callback proof, unexecuted.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Bridge=preload("res://frontier_r51_spacing_render_bridge.gd")
const Entry=preload("res://frontier_r51_spacing_entry.gd")
const OldBridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
const OldScope=preload("res://frontier_v19_civic_crossroads_timber_product_save_scope.gd")
const OldCodec=preload("res://frontier_v17_civic_crossroads_timber_match_checkpoint.gd")
const OldVersions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
var failures:Array[String]=[]
var receipt:Dictionary={"scope":"R51 actual independent R50 model in native scene, current projection and real paid UI callbacks; no browser/export","pass":false}
var serial:=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	receipt["failures"]=failures;receipt["pass"]=failures.is_empty()
	print("R51_SPACING_ROUTE_PROOF ",JSON.stringify(receipt))
	quit(0 if failures.is_empty() else 1)
func _request(b,t:String,attrs:Dictionary)->Dictionary:
	var p:Dictionary=b.snapshot()
	serial+=1
	var q:Dictionary={"schema":Scope.WIRE,"session":p.session,"sequence":p.sequence,"request_id":serial,"type":t}
	q.merge(attrs)
	return b.dispatch(JSON.stringify(q))
func _token(p:Dictionary,action:String,lifecycle:bool=false)->String:
	var rows:Array=p.hud.lifecycle_commands if lifecycle else p.hud.commands
	for row:Dictionary in rows:
		if row.action==action:return row.token
	return ""
func _press(b,action:String)->bool:
	var token:=_token(b.snapshot(),action)
	if token.is_empty():return false
	return bool(_request(b,"command",{"token":token}).accepted)
func _open_action(b,action:String)->bool:
	# Existing visible real deck open/category callbacks; no synthetic button.
	if not _token(b.snapshot(),action).is_empty():return true
	if not _token(b.snapshot(),"deck_open").is_empty():_press(b,"deck_open")
	if not _token(b.snapshot(),action).is_empty():return true
	if action=="barracks" and not _token(b.snapshot(),"build").is_empty():_press(b,"build")
	if action=="spear" and not _token(b.snapshot(),"train").is_empty():_press(b,"train")
	return not _token(b.snapshot(),action).is_empty()
func _tap(b,at:Vector2)->Dictionary:return _request(b,"world_tap_px",{"at":[at.x,at.y]})
func _cell(p:Vector2i)->Array:return [p.x,p.y]
func _overlaps(m)->int:
	var count:=0
	for seat:int in m.players.size():
		var occupied:Dictionary={}
		for id:int in m.players[seat].worker_ids+m.players[seat].troop_ids:
			var a:Dictionary=m.people[id]
			if a.hp<=0.0:continue
			if occupied.has(a.pos):count+=1
			occupied[a.pos]=true
	return count
func _pick_worker(g,b)->Dictionary:
	for id:int in g.sim.players[0].worker_ids:
		var a:Dictionary=g.sim.people[id]
		if a.hp<=0.0 or a.cargo!=0 or not g.units.has(id):continue
		var p:Vector2=g.camera.unproject_position(g.units[id].position+Vector3.UP*.52)
		if b._world_point(g,p) and g.preview_worker_tap_clear_ground(p) and g.preview_worker_tap_direct_id(p)==id:return {"id":id,"point":p}
	return {}
func _candidate_site(g,b,worker:int)->Dictionary:
	# Planning only: exact native read-only preview, at most 24 expensive
	# checks, no paid command retries. Off-pad so native does not snap.
	var entry:Vector2i=g.sim.players[0].entry
	var cells:Array=g.sim.map.area(entry,22)
	cells.sort_custom(func(a,b):return g.sim.map.distance(a-entry)<g.sim.map.distance(b-entry))
	var checked:=0
	for c:Vector2i in cells:
		if g.sim.map.distance(c-entry)<9 or g.sim.map.seats[0].yards.any(func(q):return g.sim.map.distance(c-q)<=g.sim.map.yard_radius):continue
		var point:Vector2=g.camera.unproject_position(g.where(c))
		if not b._world_point(g,point) or g.cell_at(g.ground_on_screen(point))!=c:continue
		var footprint:Array=g.sim.site_footprint("barracks",c)
		if not footprint.all(func(p):return g.visible_now(p) and g.sim._visible(0,p) and g.sim._free(p) and not g.sim.map.artery_cells.has(p)):continue
		checked+=1
		if g.sim.preview_open_barracks(0,worker,c):return {"cell":c,"point":point,"checks":checked}
		if checked>=24:break
	return {}
func run():
	var g=Scene.instantiate()
	root.add_child(g);await process_frame
	var b=Bridge.new(g,true)
	var old=OldBridge.new(g,true)
	check(not b.snapshot().active and not old.snapshot().active,"no live prestart data")
	check(not g.start_lab(6,true) and not Entry.start("crossroads_timber_frontier",4,1).ok,"old preset and wrong count rejected")
	check(g.title_new.is_visible_in_tree() and not g.title_new.disabled,"actual native start button visible")
	g.title_new.pressed.emit()
	for i:int in 6:
		await process_frame
		if Scope.active_view(g):break
	g.set_process(false)
	if not check(Scope.active_view(g),"exact R50 model + new actual native scene/controller mounted"):
		receipt["mount"]=g.last_start;finish();return
	check(not OldScope.model(g.sim) and not OldCodec.new()._typed_scope(g.sim) and not OldVersions.map_scope(g.sim) and not old.snapshot().active,"old R32 model codec renderer all reject explicit new route")
	check(not Entry.resume(Scope.PRESET,4,"{}").ok and not g.restore_lab_text("{}") and not g.capture_realm_session().ok and not is_instance_valid(g.pause_ui.save_button),"no legacy save or continue")
	for seat:int in range(1,4):check(g.bots._selected(seat),"real native controller active on AI seat")
	var p:Dictionary=b.snapshot(true)
	if not check(p.active and p.schema==Scope.WIRE and p.lineage==51 and p.spacing_authority.model==Scope.MODEL_ID and p.spacing_authority.geometry==Scope.GEOMETRY_ID and p.spacing_authority.native_canvas_required,"new distinct current wire"):finish();return
	var current:=Marshalls.base64_to_raw(p.terrain.current_b64)
	var known:=Marshalls.base64_to_raw(p.terrain.known_terrain_b64)
	var explored:=Marshalls.base64_to_raw(p.terrain.explored_b64)
	if not check(current==g.sight_now and explored==g.sight_then and known.size()==257*257 and p.terrain.width==257 and not p.terrain.hex,"exact actual native fog and square terrain"):finish();return
	var invalid:=0
	for i:int in known.size():
		var c:Vector2i=g.sim.map.decode(i)
		if g.sim.map.distance(c)>=128:
			if known[i]!=255:invalid+=1
		elif explored[i]==0:
			if known[i]!=0:invalid+=1
		elif known[i] not in [1,2,3]:invalid+=1
	for key:String in ["actors","sites","stocks","keeps","flags"]:
		for row:Dictionary in p[key]:
			var c:=Vector2i(row.cell[0],row.cell[1])
			if not g.visible_now(c) or not g.sim._visible(0,c):invalid+=1
			if key=="actors":
				if g.sim.people[row.id].pos!=c or row.cell_world!=[g.where(c).x,0.0,g.where(c).z]:invalid+=1
			if key=="sites":
				for xy:Array in row.footprint:
					var q:=Vector2i(xy[0],xy[1])
					if not g.visible_now(q) or not g.sim._visible(0,q):invalid+=1
	check(invalid==0,"current-only actual actor/site/stock/keep/flag data and explored terrain")
	receipt["opening"]={"tick":p.tick,"actors":p.actors.size(),"stocks":p.stocks.size(),"keeps":p.keeps.size(),"map_violations":invalid,"camera":g.camera.size,"wire_bytes":JSON.stringify(p).to_utf8_buffer().size()}
	check(not b.dispatch(JSON.stringify({"schema":"vc-crossroads-render/1","type":"snapshot"})).accepted,"legacy wire rejected by new bridge")
	var first:=b.snapshot()
	var bad:Dictionary={"schema":Scope.WIRE,"type":"world_tap_px","session":first.session,"sequence":first.sequence-1,"request_id":1,"at":[100,100]}
	check(not b.dispatch(JSON.stringify(bad)).accepted,"stale native snapshot rejected")
	var worker:=_pick_worker(g,b)
	if not check(not worker.is_empty(),"one exact visible native worker target"):finish();return
	var selected:=_tap(b,worker.point)
	if not check(selected.accepted and g.picked_units()==[worker.id],"actual native worker selected by routed raw touch"):finish();return
	if not check(_open_action(b,"barracks") and _press(b,"barracks") and g.pending=="barracks","actual visible barracks command armed"):finish();return
	var before_zoom:float=g.camera.size
	var zoom:Dictionary=_request(b,"camera",{"pan":[0,0],"zoom":1.3})
	if not check(zoom.accepted and is_equal_approx(g.camera.size,before_zoom*1.3),"actual native wider placement camera"):finish();return
	var plot:=_candidate_site(g,b,worker.id)
	if not check(not plot.is_empty(),"one read-only native legal visible off-pad build plot"):finish();return
	var bank:Array=g.sim.bank(0)
	var sites:int=g.sim.sites.size()
	var build:=_tap(b,plot.point)
	var after:Array=g.sim.bank(0)
	if not check(build.accepted and g.sim.sites.size()==sites+1 and after==[bank[0],bank[1]-70,bank[2]] and g.sim.sites[sites].kind=="barracks" and g.sim.sites[sites].builder==worker.id and g.sim.sites[sites].pos==plot.cell,"single actual native paid barracks 70 wood"):finish();return
	var collisions:=0
	for i:int in 350:
		g.advance_one();collisions+=_overlaps(g.sim)
		if g.sim.sites[sites].done:break
	g.refresh(0.0)
	if not check(g.sim.sites[sites].done,"actual native timed construction complete"):finish();return
	var facility_point:Vector2=g.camera.unproject_position(g.where(g.sim.sites[sites].pos))
	if not check(b._world_point(g,facility_point) and g.facility_at(g.ground_on_screen(facility_point),-g.camera.global_transform.basis.z)==sites,"exact visible completed facility hit"):finish();return
	var facility:=_tap(b,facility_point)
	if not check(facility.accepted and g.selected_facility==sites,"actual native facility selected"):finish();return
	if not check(_open_action(b,"spear"),"actual enabled paid military slot visible"):finish();return
	var before_train:Array=g.sim.bank(0)
	var troops:Array=g.sim.players[0].troop_ids.duplicate()
	if not check(_press(b,"spear") and g.sim.bank(0)==[before_train[0]-30,before_train[1]-20,before_train[2]],"single actual spear paid 30F20W"):finish();return
	var spawned:=-1
	for i:int in 140:
		g.advance_one();collisions+=_overlaps(g.sim)
		for id:int in g.sim.players[0].troop_ids:
			if id not in troops and g.sim.people[id].kind=="spear":spawned=id;break
		if spawned>=0:break
	g.refresh(0.0)
	check(spawned>=0 and collisions==0,"actual paid native birth; no owned overlaps during route")
	var latest:=b.snapshot()
	check(latest.sites.any(func(s):return s.id==sites and s.done) and latest.actors.any(func(a):return a.id==spawned and a.kind=="spear"),"current actual completed site and paid actor exported")
	receipt["paid"]={"builder":worker.id,"site":sites,"plot":_cell(plot.cell),"before":bank,"after":after,"train_before":before_train,"spawned":spawned,"owned_overlap_ticks":collisions,"end_tick":g.sim.ticks}
	if spawned>=0 and g.units.has(spawned):
		var unit:Dictionary=g.sim.people[spawned]
		var unit_point:Vector2=g.camera.unproject_position(g.units[spawned].position+Vector3.UP*.52)
		if check(b._world_point(g,unit_point) and g.preview_worker_tap_direct_id(unit_point)==spawned,"exact paid actor tap target"):
			check(_tap(b,unit_point).accepted and g.picked_units()==[spawned],"actual paid native troop selected")
			var start:Vector2i=unit.pos
			var chosen:Dictionary={}
			for c:Vector2i in g.sim.map.area(start,5):
				if g.sim.map.distance(c-start)<3 or not g.sim._free(c) or not g.sim._visible(0,c):continue
				if g.sim.people.values().any(func(a):return a.hp>0.0 and a.seat==0 and a.pos==c):continue
				var at:Vector2=g.camera.unproject_position(g.where(c))
				if not b._world_point(g,at) or g.preview_worker_tap_direct_id(at)>=0 or not g.preview_worker_tap_clear_ground(at):continue
				if g.cell_at(g.ground_on_screen(at))!=c:continue
				if g.sim._search(unit.pos,[c]).is_empty():continue
				chosen={"cell":c,"point":at};break
			if check(not chosen.is_empty(),"actual visible empty movement goal"):
				check(_tap(b,chosen.point).accepted and unit.mode=="move" and unit.goal==chosen.cell,"real native ground move admitted")
				for i:int in 100:
					g.advance_one();collisions+=_overlaps(g.sim)
					if unit.pos==chosen.cell:break
				g.refresh(0.0)
				check(unit.pos==chosen.cell and unit.pos!=start and collisions==0,"actual native movement arrived without owned overlap")
				receipt["move"]={"from":_cell(start),"goal":_cell(chosen.cell),"actual":_cell(unit.pos),"owned_overlap_ticks":collisions}
	else:check(false,"paid actor not available for native movement")
	latest=b.snapshot()
	var pause:=_token(latest,"pause",true)
	if check(not pause.is_empty(),"actual pause button"):
		var paused:=_request(b,"lifecycle",{"token":pause})
		check(paused.accepted and g.match_paused and _token(paused.snapshot,"request_save",true).is_empty(),"actual pause, no save route")
		var resume:=_token(paused.snapshot,"resume",true)
		if check(not resume.is_empty(),"actual resume button"):check(_request(b,"lifecycle",{"token":resume}).accepted and not g.match_paused,"actual native resume")
	receipt["mount"]=g.last_start
	b.dispose();old.dispose()
	root.remove_child(g);g.queue_free();await process_frame
	finish()
