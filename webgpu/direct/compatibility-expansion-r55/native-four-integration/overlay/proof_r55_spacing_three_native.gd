extends SceneTree
## Future R53 integrated native art and corrected model route, unexecuted.
## Only runs on the separately disposable R55 exact overlay; no browser.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Bridge=preload("res://frontier_r53_spacing_artist_bridge.gd")
const Terrain=preload("res://frontier_r53_spacing_current_terrain.gd")
const WIRE="vc-r53-spacing-three-render/1"
const Entry=preload("res://frontier_r51_spacing_entry.gd")
const OldBridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
const OldScope=preload("res://frontier_v19_civic_crossroads_timber_product_save_scope.gd")
const OldCodec=preload("res://frontier_v17_civic_crossroads_timber_match_checkpoint.gd")
const OldVersions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
var failures:Array[String]=[]
var receipt:Dictionary={"scope":"R55 actual integrated R53 artist route with R50 authority, real current art and paid native callbacks; no browser/export","pass":false}
var serial:=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	receipt["failures"]=failures;receipt["pass"]=failures.is_empty()
	print("R55_SPACING_THREE_NATIVE_PROOF ",JSON.stringify(receipt))
	quit(0 if failures.is_empty() else 1)
func _request(b,t:String,attrs:Dictionary)->Dictionary:
	var p:Dictionary=b.snapshot()
	serial+=1
	var q:Dictionary={"schema":WIRE,"session":p.session,"sequence":p.sequence,"request_id":serial,"type":t}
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
func _hash(bytes:PackedByteArray)->String:
	var h:=HashingContext.new()
	h.start(HashingContext.HASH_SHA256);h.update(bytes)
	return h.finish().hex_encode()
func _row(rows:Array,id:int)->Dictionary:
	for r:Dictionary in rows:
		if r.id==id:return r
	return {}
func _art_validate(g,p:Dictionary,label:String,paid:bool)->bool:
	# Read actual source/channel arrays; no synthetic fog or fake native ACK.
	var before_bank:Array=g.sim.bank(0).duplicate()
	var before_tick:int=g.sim.ticks
	var mask:PackedByteArray=g.sight_now.duplicate()
	var explored:PackedByteArray=g.sight_then.duplicate()
	var auth:Dictionary=p.get("r53_render_authority",{})
	var art:Dictionary=p.get("terrain_art_current",{})
	if not check(p.active and p.schema==WIRE and p.lineage==51 and auth.get("schema")=="vc-r53-current-spacing-art/1" and auth.get("model")==Scope.MODEL_ID and auth.get("geometry")==Scope.GEOMETRY_ID and auth.get("native_canvas_required")==true and auth.get("native_draw_lease")==false and auth.get("native_simulation_mutation")==false and auth.get("public")==false and not p.has("native_draw_budget") and not p.has("native_viewport_recovery") and not p.has("own_logistics_current"),label+" precise new wire and no old lease/logistics"):return false
	if not check(auth.get("actual_terrain_eligible")==true and art.get("eligible")==true and art.get("schema")==Terrain.SCHEMA and art.get("source_shader_sha")==Terrain.SOURCE_SHA and is_instance_valid(g.product_landscape) and g.product_landscape.layout==g.sim.map and g.product_landscape.has_signature and g.product_landscape.apron_initialized,label+" actual RegionalTerrain and forecourt CPU source admitted"):return false
	var sx:int=art.size[0];var sy:int=art.size[1];var ox:int=art.origin[0];var oy:int=art.origin[1]
	if not check(sx>0 and sy>0 and sx<=112 and sy<=112 and sx*sy*80<=1000000 and ox>=-128 and oy>=-128 and ox+sx<=129 and oy+sy<=129,label+" bounded exact native camera crop"):return false
	var design:=Marshalls.base64_to_raw(art.design_b64)
	var authority:=Marshalls.base64_to_raw(art.authority_b64)
	var road:=Marshalls.base64_to_raw(art.road_b64)
	var court:=Marshalls.base64_to_raw(art.court_b64)
	if not check(design.size()==sx*sy*4 and authority.size()==sx*sy*4 and road.size()==sx*sy*36 and court.size()==sx*sy*36,label+" exact crop dimensions and eight source channels"):return false
	var cpu:Dictionary=Terrain._cpu_sources(g,257)
	if not check(cpu.size()==8,label+" true CPU backing and source texture bindings"):return false
	var visible:=0
	var reserved:=0
	var paid_count:=0
	var gate_count:=0
	var errors:=0
	var native_shader:ShaderMaterial=g.product_landscape.material
	if not check(native_shader.shader.code.sha256_text()==Terrain.SOURCE_SHA,label+" exact actual shader hash"):return false
	var design_cpu:PackedByteArray=cpu.civic_atlas
	var legal_cpu:PackedByteArray=cpu.civic_legal
	var road_cpu:PackedByteArray=cpu.mature_road_atlas
	var wheel_cpu:PackedByteArray=cpu.projected_wheel_atlas
	var paid_authority:PackedByteArray=cpu.paid_court_authority
	var paid_cpu:PackedByteArray=cpu.paid_court_atlas
	var gate_authority:PackedByteArray=cpu.timber_gate_authority
	var gate_cpu:PackedByteArray=cpu.timber_gate_mask
	for y:int in sy:
		for x:int in sx:
			var cell:=Vector2i(ox+x,oy+y)
			var is_current:bool=g.visible_now(cell) and g.sim._visible(0,cell)
			var ci:int=g.sim.map.index(cell)
			var co:int=(y*sx+x)*4
			var is_reserved:bool=is_current and legal_cpu[ci]>=191 and g.sim.map.artery_cells.has(cell)
			var is_paid:bool=is_current and paid_authority[ci*2]>=128
			var is_gate:bool=is_current and gate_authority[ci]>=128
			if is_current:visible+=1
			if is_reserved:reserved+=1
			if is_paid:paid_count+=1
			if is_gate:gate_count+=1
			for i:int in 4:
				var expect_auth:int=255 if [is_current,is_reserved,is_paid,is_gate][i] else 0
				if authority[co+i]!=expect_auth or design[co+i]!=(design_cpu[ci*4+i] if is_current else 0):errors+=1
			for dy:int in 3:
				for dx:int in 3:
					var jj:int=((oy+y+128)*3+dy)*771+(ox+x+128)*3+dx
					var out:int=((y*3+dy)*sx*3+x*3+dx)*4
					for k:int in 3:
						if road[out+k]!=(road_cpu[jj*4+k] if is_reserved else 0):errors+=1
					if road[out+3]!=(wheel_cpu[jj] if is_reserved else 0):errors+=1
					for k:int in 2:
						if court[out+k]!=(paid_cpu[jj*4+k] if is_paid else 0):errors+=1
					var gate_pair:Array=[0,0]
					if is_gate:
						for j:int in 2:
							for k:int in 2:
								var gi:int=(((oy+y+128)*6+dy*2+j)*1542+(ox+x+128)*6+dx*2+k)*2
								gate_pair[0]+=gate_cpu[gi];gate_pair[1]+=gate_cpu[gi+1]
					for k:int in 2:
						if court[out+2+k]!=roundi(float(gate_pair[k])/4.0):errors+=1
	var row_errors:=0
	var keeps:=0
	var types:Dictionary={0:0,1:0,2:0}
	var settlements:Dictionary=p.get("settlement_authority",{})
	for row:Dictionary in settlements.get("rows",[]):
		var target_cells:Array=[]
		var source:Dictionary={}
		if row.kind=="town_center":
			source=_row(p.keeps,row.id)
			target_cells=g.sim.civic_keep_footprint(row.id)
			keeps+=1
		else:
			source=_row(p.sites,row.id)
			var site:Dictionary=g.sim.sites[row.id]
			target_cells=g.sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
		if source.is_empty() or row.cell!=source.cell or row.pose.world!=source.world or not row.complete or row.cells.size()!=target_cells.size():row_errors+=1
		for c:Vector2i in target_cells:
			if not g.visible_now(c) or not g.sim._visible(0,c) or _cell(c) not in row.cells:row_errors+=1
	for packet_name:String in ["stock_art_current","nonwood_stock_art_current"]:
		for row:Dictionary in p.get(packet_name,{}).get("rows",[]):
			var source:=_row(p.stocks,row.id)
			var stock:Dictionary=g.sim.stock[row.id]
			var target_cells:Array=g.sim.map.stock_mask.get(stock.pos,[])
			if source.is_empty() or row.kind!=source.kind or row.left!=stock.left or row.left<=0 or row.owner!=stock.owner or row.cell!=_cell(stock.pos) or row.world!=source.world or row.cells.size()!=target_cells.size() or row.kind not in [0,1,2]:row_errors+=1
			else:types[row.kind]+=1
			for c:Vector2i in target_cells:
				if not g.visible_now(c) or not g.sim._visible(0,c) or _cell(c) not in row.cells:row_errors+=1
	var counts_ok:bool=art.current_count==visible and art.reserved_count==reserved and art.paid_count==paid_count and art.gate_count==gate_count and visible>0 and reserved>0 and gate_count>0 and (not paid or paid_count>0)
	var road_current:=Marshalls.base64_to_raw(settlements.get("road_current_b64",""))
	if road_current.size()!=257*257:row_errors+=1
	else:
		for i:int in road_current.size():
			var c:Vector2i=g.sim.map.decode(i)
			var real:bool=g.visible_now(c) and g.sim._visible(0,c) and g.sim.map.artery_cells.has(c)
			if road_current[i]!=(1 if real else 0):row_errors+=1
	receipt[label+"_art"]={"tick":g.sim.ticks,"size":[sx,sy],"origin":[ox,oy],"current":visible,"reserved":reserved,"paid":paid_count,"gate":gate_count,"terrain_errors":errors,"entity_errors":row_errors,"keep_rows":keeps,"stock_rows":types,"channel_sha256":{"design":_hash(design),"authority":_hash(authority),"road":_hash(road),"court":_hash(court)},"actual_source_shader":Terrain.SOURCE_SHA}
	return check(counts_ok and errors==0 and row_errors==0 and keeps>0 and types[0]>0 and types[1]>0 and types[2]>0 and settlements.get("eligible")==true and g.sim.ticks==before_tick and g.sim.bank(0)==before_bank and g.sight_now==mask and g.sight_then==explored,label+" exact current source, no hidden art, current complete settlements/stocks, model unchanged")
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
	if not check(p.active and p.schema==WIRE and p.lineage==51 and p.spacing_authority.model==Scope.MODEL_ID and p.spacing_authority.geometry==Scope.GEOMETRY_ID and p.spacing_authority.native_canvas_required,"new distinct current wire"):finish();return
	var current:=Marshalls.base64_to_raw(p.terrain.current_b64)
	var expected_current:PackedByteArray=g.sight_now.duplicate()
	var model_current:Dictionary=g.sim._repair_visible_cells(g.seat)
	for i:int in expected_current.size():
		if expected_current[i]>0 and not model_current.has(g.sim.map.decode(i)):expected_current[i]=0
	var known:=Marshalls.base64_to_raw(p.terrain.known_terrain_b64)
	var explored:=Marshalls.base64_to_raw(p.terrain.explored_b64)
	if not check(current==expected_current and explored==g.sight_then and known.size()==257*257 and p.terrain.width==257 and not p.terrain.hex,"exact actual native fog and square terrain"):finish();return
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
	if not check(invalid==0,"current-only actual actor/site/stock/keep/flag data and explored terrain"):finish();return
	if not _art_validate(g,p,"opening",false):finish();return
	receipt["opening"]={"tick":p.tick,"actors":p.actors.size(),"stocks":p.stocks.size(),"keeps":p.keeps.size(),"map_violations":invalid,"camera":g.camera.size,"wire_bytes":JSON.stringify(p).to_utf8_buffer().size()}
	check(not b.dispatch(JSON.stringify({"schema":"vc-crossroads-render/1","type":"snapshot"})).accepted,"legacy wire rejected by new bridge")
	check(not b.dispatch(JSON.stringify({"schema":Scope.WIRE,"type":"snapshot"})).accepted,"old R51 native-only wire rejected by artist bridge")
	var first:=b.snapshot()
	var bad:Dictionary={"schema":WIRE,"type":"world_tap_px","session":first.session,"sequence":first.sequence-1,"request_id":1,"at":[100,100]}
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
	g.refresh(0.0)
	var stage:Dictionary=b.snapshot(true)
	if not _art_validate(g,stage,"paid_start",true):finish();return
	var stage_row:Dictionary=_row(stage.sites,sites)
	var pose:Dictionary=stage_row.get("construction_art_pose",{})
	if not check(not pose.is_empty() and pose.get("schema")=="vc-current-native-site-construction-presentation/2" and pose.get("form")=="own_native_stage" and pose.get("actual_kind")=="barracks" and pose.get("actual_owner")==0 and pose.get("site_id")==sites and pose.get("native_footprint_cells")==21 and pose.get("native_halted")==false and pose.get("native_layer_triangles")==[84,288,72] and pose.get("construction_progress",{}).get("basis")=="actual_paid_work_milestone","actual paid construction stage mesh/material/progress witness"):finish();return
	receipt["construction_stage"]=pose
	var collisions:=0
	var cargo_witness:Dictionary={}
	for i:int in 350:
		g.advance_one();collisions+=_overlaps(g.sim)
		if cargo_witness.is_empty() and i%8==0:
			var carrier:=-1
			for id:int in g.sim.players[0].worker_ids:
				var actor:Dictionary=g.sim.people[id]
				if actor.cargo>0 and g.sim._visible(0,actor.pos):carrier=id;break
			if carrier>=0:
				g.refresh(0.0)
				var cargo_packet:Dictionary=b.snapshot()
				var carried:=_row(cargo_packet.actors,carrier)
				var actual:Dictionary=g.sim.people[carrier]
				if not carried.is_empty() and carried.get("has_cargo")==true and carried.get("cargo_amount")==actual.cargo and carried.get("cargo_material")==actual.material and carried.cell==_cell(actual.pos):
					cargo_witness={"id":carrier,"tick":g.sim.ticks,"cargo":actual.cargo,"material":actual.material,"cell":carried.cell}
		if g.sim.sites[sites].done:break
	g.refresh(0.0)
	if not check(g.sim.sites[sites].done,"actual native timed construction complete"):finish();return
	if not check(not cargo_witness.is_empty(),"actual living own worker positive cargo exported on correct native cell"):finish();return
	receipt["cargo"]=cargo_witness
	var completed_packet:Dictionary=b.snapshot(true)
	if not _art_validate(g,completed_packet,"paid_complete",true):finish();return
	if not check(completed_packet.settlement_authority.rows.any(func(r):return r.kind=="barracks" and r.id==sites and r.complete),"actual paid completed native barracks source admitted"):finish();return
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
