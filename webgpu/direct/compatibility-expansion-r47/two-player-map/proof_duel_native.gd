extends SceneTree
## Planned one actual isolated native scene/bridge proof. Not executed in
## the source-development cycle; no web host, export, or phone evidence.
const Scene=preload("res://frontier_r47_duel_view.tscn")
const Scope=preload("res://frontier_r47_duel_scope.gd")
const Bridge=preload("res://frontier_r47_duel_render_bridge.gd")
const OldBridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
const OldScope=preload("res://frontier_v37_food_access_scope.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Entry=preload("res://frontier_r47_duel_private.gd")
var failures:Array=[]
var checks:=0
var receipt:Dictionary={"scope":"R47 isolated explicit existing V17/V15 duel native scene, authoritative bridge projection and actual controls; no browser/export","pass":false}
func _initialize():call_deferred("run")
func check(value:bool,label:String)->bool:
	checks+=1
	if not value:
		failures.append(label);printerr("FAIL ",label)
	return value
func finish():
	receipt["checks"]=checks
	receipt["failures"]=failures
	receipt["pass"]=failures.is_empty()
	print("R47_DUEL_ROUTE_PROOF ",JSON.stringify(receipt))
	quit(0 if failures.is_empty() else 1)
func command(b,s,t:String,attrs:Dictionary,id:int)->Dictionary:
	var req={"schema":"vc-crossroads-render/1","session":s.session,"request_id":id,"type":t}
	req.merge(attrs)
	return b.dispatch(JSON.stringify(req))
func lifecycle_token(s:Dictionary,action:String)->String:
	for row:Dictionary in s.hud.lifecycle_commands:
		if row.action==action:return row.token
	return ""
func run():
	var g=Scene.instantiate()
	root.add_child(g)
	await process_frame
	var b=Bridge.new(g,true)
	var old=OldBridge.new(g,true)
	check(not b.snapshot().active and not old.snapshot().active,"no live prestart data")
	check(not g.start_lab(4,true) and not Entry.start("crossroads_timber_food_access_6p_private_v1",2,2).ok and not Entry.start(Scope.PRESET,6,2).ok,"six-player preset and four-player route rejected")
	check(g.title_new.is_visible_in_tree() and not g.title_new.disabled,"native New visible")
	# Follow exact native title pressed callback, not direct simulation
	# setup, and no synthetic renderer actor or map readback.
	g.title_new.pressed.emit()
	for i:int in 6:
		await process_frame
		if Scope.active_view(g):break
	g.set_process(false)
	if not check(Scope.active_view(g),"native New callback mounted explicit duel scene"):
		receipt["mount"]=g.last_start;finish();return
	check(not OldScope.model(g.sim) and Versions.map_scope(g.sim) and not old.snapshot().active,"exact same qualified V17 model, old six scope and 4P/product bridge deny new scene")
	check(not is_instance_valid(g.pause_ui.save_button) and not g.capture_realm_session().ok and not g.restore_lab_text("{}") and not Entry.resume(Scope.PRESET,2,"{}").ok,"storage remains fail-closed")
	var p:Dictionary=b.snapshot(true)
	if not check(p.get("active",false),"new exact native bridge admitted"):finish();return
	check(p.lineage==47 and p.two_authority.profile==Scope.PROFILE and p.two_authority.model==Scope.MODEL_ID and p.two_authority.geometry==Scope.GEOMETRY_ID,"exact distinct wire identities")
	check(p.terrain.width==197 and p.terrain.radius==98 and not p.terrain.hex and p.two_authority.save_mode=="fresh_only_codec_unqualified" and not p.two_authority.terrain_pbr_admitted and not p.has("terrain_art_current"),"exact geometry and storage mode")
	var current:=Marshalls.base64_to_raw(p.terrain.current_b64)
	var explored:=Marshalls.base64_to_raw(p.terrain.explored_b64)
	var known:=Marshalls.base64_to_raw(p.terrain.known_terrain_b64)
	if not check(current==g.sight_now and explored==g.sight_then and known.size()==197*197,"exact native fog arrays"):finish();return
	var bad:=0
	for i:int in known.size():
		var cell:Vector2i=g.sim.map.decode(i)
		if g.sim.map.distance(cell)>=g.sim.map.radius:
			if known[i]!=255:bad+=1
		elif explored[i]==0:
			if known[i]!=0:bad+=1
		elif g.sim.map.highland_cells.has(cell) and known[i]!=3:bad+=1
	for key:String in ["actors","sites","keeps","stocks","flags"]:
		for row:Dictionary in p[key]:
			var cell:=Vector2i(row.cell[0],row.cell[1])
			if not g.visible_now(cell) or not g.sim._visible(0,cell):bad+=1
	check(p.settlement_authority.eligible and not p.settlement_authority.rows.is_empty(),"actual qualified visible settlements")
	for row:Dictionary in p.settlement_authority.rows+p.stock_art_current.rows+p.nonwood_stock_art_current.rows:
		for xy:Array in row.cells:
			var cell:=Vector2i(xy[0],xy[1])
			if not g.visible_now(cell) or not g.sim._visible(0,cell):bad+=1
	var road:=Marshalls.base64_to_raw(p.settlement_authority.road_current_b64)
	if not check(road.size()==197*197,"actual current road array"):finish();return
	for i:int in road.size():
		if road[i]==0:continue
		var cell:Vector2i=g.sim.map.decode(i)
		if road[i]!=1 or not g.visible_now(cell) or not g.sim._visible(0,cell) or not g.sim.map.artery_cells.has(cell):bad+=1
	check(bad==0,"no unseen or fictional entity, support or terrain")
	receipt["opening"]={"model":p.two_authority.model,"geometry":p.two_authority.geometry,"session":p.session,"tick":p.tick,"actors":p.actors.size(),"keeps":p.keeps.size(),"stocks":p.stocks.size(),"settlements":p.settlement_authority.rows.size(),"wood_rows":p.stock_art_current.rows.size(),"food_ore_rows":p.nonwood_stock_art_current.rows.size(),"map_hidden_violations":bad,"camera_size":g.camera.size,"wire_bytes":JSON.stringify(p).to_utf8_buffer().size()}
	var before:float=g.camera.size
	# One real bounded camera command and native lifecycle route, no
	# gameplay model mutation by bridge or repeated action.
	var q:=command(b,p,"camera",{"pan":[0,0],"zoom":.9},1)
	if not check(q.accepted and is_equal_approx(g.camera.size,before*.9),"native camera command committed"):finish();return
	check(not command(b,q.snapshot,"camera",{"pan":[0,0],"zoom":.9},1).accepted,"same-request replay denied")
	var s:=b.snapshot()
	var pause:=lifecycle_token(s,"pause")
	if not check(not pause.is_empty(),"real visible pause token"):finish();return
	var paused:=command(b,s,"lifecycle",{"token":pause},2)
	if not check(paused.accepted and g.match_paused and not paused.snapshot.input_allowed and lifecycle_token(paused.snapshot,"request_save").is_empty(),"native pause, no save command"):finish();return
	var resume:=lifecycle_token(paused.snapshot,"resume")
	if not check(not resume.is_empty(),"real visible resume token"):finish();return
	var resumed:=command(b,paused.snapshot,"lifecycle",{"token":resume},3)
	if not check(resumed.accepted and not g.match_paused,"native resume"):finish();return
	var tick:int=g.sim.ticks
	g.advance_one();g.refresh(0.0)
	# One independent real native paid housing case, not a browser input
	# claim. Use a native previously qualified suggested pad exactly once.
	var bank_before:Array=g.sim.bank(0)
	var worker:int=g.sim.players[0].worker_ids[0]
	var plot:Vector2i=g.sim.map.seats[0].yards[0]
	var paid:bool=g.sim.build_open(0,worker,"housing",plot)
	var bank_after:Array=g.sim.bank(0)
	check(paid and bank_before[1]-bank_after[1]==45 and bank_before[0]==bank_after[0] and bank_before[2]==bank_after[2],"ordinary real native paid 45-wood housing accepted once")
	if paid:
		var site:Dictionary=g.sim.sites.back()
		check(site.owner==0 and site.kind=="housing" and g.sim.site_footprint("housing",plot).size()==9,"actual native site exact 9-cell housing")
		receipt["paid_native_housing"]={"worker":worker,"site":g.sim.sites.size()-1,"plot":[plot.x,plot.y],"before":bank_before,"after":bank_after}
	check(b.snapshot().tick==tick+1,"actual authoritative tick advance")
	receipt["camera_after"]=g.camera.size
	receipt["end_tick"]=g.sim.ticks
	receipt["mount"]=g.last_start
	b.dispose();old.dispose()
	root.remove_child(g);g.queue_free()
	await process_frame
	finish()
