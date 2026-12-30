extends SceneTree
## Detached R49 qualification harness, for one later native run only.
## No storage, export, menu restore, direct state fabrication, or retries.
const Scene=preload("res://frontier_r46_parallel_fronts_view.tscn")
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const ModelCodec=preload("res://frontier_r47_parallel_match_checkpoint_candidate.gd")
const SessionCodec=preload("res://frontier_r47_parallel_session_checkpoint_candidate.gd")
const ViewCodec=preload("res://frontier_r47_parallel_view_checkpoint_candidate.gd")
const Slot=preload("res://frontier_r47_parallel_slot_candidate.gd")
const Resume=preload("res://frontier_r47_parallel_resume_candidate.gd")
const Pinned=preload("res://frontier_r47_parallel_save_source_pins.gd")
const MAX_TICKS:=360
var checks:=0
var failures:Array=[]
var receipt:Dictionary={"scope":"R49 exact R46 native six-player midgame and R47 pure memory codec; no slot IO, restore UI or web", "pass":false,"neutral_center":"not qualified: no neutral attack/capture order issued"}
func _initialize():call_deferred("run")
func ck(v:bool,label:String)->bool:
	checks+=1
	if not v:failures.append(label);printerr("FAIL ",label)
	return v
func done():
	receipt["checks"]=checks;receipt["failures"]=failures;receipt["pass"]=failures.is_empty()
	print("R49_PARALLEL_SAVE_MIDGAME_PROOF ",JSON.stringify(receipt))
	quit(0 if failures.is_empty() else 1)
func ai_wire(bot)->Dictionary:
	var sc:=SessionCodec.new()
	sc.codec.error="";sc.codec.nodes=0
	var packed:Variant=sc.codec._pack(sc._snapshot(bot,SessionCodec.ParallelKind))
	return {"ok":sc.codec.error.is_empty(),"text":JSON.stringify(packed)}
func cargo_rows(g)->Array:
	var result:Array=[]
	var ids:Array=g.people.keys()
	ids.sort()
	for id:Variant in ids:
		var a:Dictionary=g.people[id]
		if a.seat==0 and a.hp>0. and a.cargo>0:
			result.append([a.id,a.job,a.material,a.cargo,a.phase,a.pos.x,a.pos.y])
	return result
func left_rows(g)->Array:
	var result:Array=[]
	for id:int in g.players[0].stocks:
		result.append([id,g.stock[id].kind,g.stock[id].left])
	return result
func next_fog(g,explored:PackedByteArray)->Dictionary:
	# Derive the exact model-authorized next sight on decoded detached state.
	# No mutation of g, scene, decoded memory, or storage.
	var current:=PackedByteArray()
	current.resize(g.map.width*g.map.width)
	var out:=explored.duplicate()
	for point:Vector2i in g._repair_visible_cells(0):
		if g.map.distance(point)>=g.map.radius:continue
		var idx:int=g.map.index(point)
		current[idx]=255;out[idx]=128
	return {"current":current,"explored":out}
func run():
	receipt["source_bundle_sha256"]=Pinned.SOURCE_BUNDLE_SHA256
	var v=Scene.instantiate()
	root.add_child(v)
	await process_frame
	if not ck(v.title_new.is_visible_in_tree() and not v.title_new.disabled,"actual fresh title route"):done();return
	v.title_new.pressed.emit()
	for i:int in 6:
		await process_frame
		if Scope.active_view(v):break
	v.set_process(false)
	if not ck(Scope.active_view(v) and not v.match_paused and Scope.controller(v.sim,v.bots),"exact R46 live native model and enabled AI"):done();return
	var g=v.sim
	var start:int=g.ticks
	var p:Dictionary=g.players[0]
	var stock_start:=left_rows(g)
	var depot_start:Array=p.deposited.duplicate()
	var fog_at_start:PackedByteArray=v.sight_then.duplicate()
	# Prior R45 exact native geometry witness selected this location using
	# legal empty visible pad-free terrain. Recheck this run, then issue once.
	var target:=Vector2i(25,-111)
	var builder:int=p.worker_ids[0]
	var occupied:Dictionary={}
	for a:Dictionary in g.people.values():
		if a.hp>0.:occupied[a.pos]=true
	var mask:Array=g.site_footprint("housing",target)
	var valid:bool=target not in g.map.seats[0].yards and g.map.distance(target-p.entry)>=20 and not mask.is_empty() and mask.all(func(q):return g.home_survey[0].has(q) and g._visible(0,q) and g._free(q) and not occupied.has(q) and not g.live_flag_stock_at(q) and not g.map.artery_cells.has(q))
	if not ck(valid,"same known legal free open-ground candidate now checked"):done();return
	var before:Array=g.bank(0).duplicate()
	var previous_sites:int=g.sites.size()
	var accepted:bool=g.build_open(0,builder,"housing",target)
	var after:Array=g.bank(0).duplicate()
	receipt["house"]={"cell":[target.x,target.y],"builder":builder,"opening_tick":start,"paid_bank_before":before,"paid_bank_after":after,"site":previous_sites}
	if not ck(accepted and after[1]==before[1]-45 and after[0]==before[0] and after[2]==before[2] and g.sites.size()==previous_sites+1 and mask.all(func(q):return g.blockers.has(q)),"single paid 45-wood house and native reserved mask"):done();return
	# Real simulation and AI updates every tick. Exact sight refresh each tick;
	# full native visual observation every fifth tick and at capture, not a
	# fabricated explored mask. Observe a deposit and later active cargo.
	var queued:=false
	var complete_tick:=-1
	var queued_tick:=-1
	for i:int in MAX_TICKS:
		var tick:int=g.ticks
		v.advance_one()
		if g.ticks!=tick+1:
			ck(false,"native model did not advance exactly once at "+str(tick));done();return
		if i%5==0:v.refresh(0.)
		else:v.refresh_sight()
		if g.winner>=0:break
		if complete_tick<0 and g.sites[previous_sites].done:
			complete_tick=g.ticks
		var deposited:bool=p.deposited[0]>depot_start[0] or p.deposited[1]>depot_start[1] or p.deposited[2]>depot_start[2]
		var cargo:=cargo_rows(g)
		if complete_tick>=0 and deposited and not cargo.is_empty():
			var queue_before:Array=g.bank(0).duplicate()
			queued=g.hire_worker(0)
			var queue_after:Array=g.bank(0).duplicate()
			queued_tick=g.ticks
			receipt["worker_queue"]={"before":queue_before,"after":queue_after,"ready_tick":p.worker_ready,"accepted":queued}
			if not ck(queued and p.worker_ready>g.ticks and queue_before[0]-queue_after[0]==35 and queue_before[1]-queue_after[1]==15 and queue_before[2]==queue_after[2],"actual active paid worker queue"):done();return
			break
	ck(g.ticks>start and g.ticks-start<=MAX_TICKS,"bounded natural simulation updates")
	receipt.house["completed_tick"]=complete_tick
	receipt["progress"]={"elapsed_ticks":g.ticks-start,"stock_start":stock_start,"stock_now":left_rows(g),"deposited_start":depot_start,"deposited_now":p.deposited.duplicate(),"cargo":cargo_rows(g),"queue_tick":queued_tick,"bank":g.bank(0).duplicate(),"neutral_center_owner":g.outposts[0].owner}
	if not ck(complete_tick>=0 and g.sites[previous_sites].owner==0 and g.sites[previous_sites].kind=="housing" and g.sites[previous_sites].done and g.housing_count(0,true)>=1,"real completed housing"):done();return
	if not ck(p.deposited!=depot_start and left_rows(g)!=stock_start and not cargo_rows(g).is_empty() and queued,"real home stock decline, deposit, active cargo, and paid queue within bounded progression"):done();return
	# Change camera by real native camera method, no save-state assignment.
	v.pan(Vector3(3.,0.,-2.))
	v.refresh(0.)
	v.set_match_paused(true)
	v.refresh(0.)
	if not ck(v.match_paused and Scope.active_view(v),"paused canonical midgame render boundary"):done();return
	receipt["exploration"]={"start_cells":fog_at_start.count(128),"capture_cells":v.sight_then.count(128),"current_cells":v.sight_now.count(255)}
	var current:PackedByteArray=v.sight_now.duplicate()
	var explored:PackedByteArray=v.sight_then.duplicate()
	var live_memory:=ViewCodec.new()._live_memory(v)
	var baseline:=ModelCodec.new()._encode_model_wire(g)
	var ai_baseline:=ai_wire(v.bots)
	if not ck(baseline.ok and ai_baseline.ok,"live full typed model and AI wire baseline"):done();return
	var captured:=ViewCodec.new().capture(v)
	receipt["capture_error"]=captured.get("error","")
	if not ck(captured.ok,"paused actual midgame in-memory capture"):done();return
	var slot:=Slot.new()
	if not ck(not Slot.STORAGE_QUALIFIED,"storage activation gate remains closed"):done();return
	var compressed:=slot.encode_verified(captured.text)
	if not ck(compressed.ok,"midgame compressed memory transport"):done();return
	var r:=Resume.decode_transport(Resume.CANDIDATE_PRESET,6,compressed.text)
	receipt["decode_error"]=r.get("error","")
	if not ck(r.ok and r.candidate_only and r.model!=g and r.bot!=v.bots and Scope.controller(r.model,r.bot),"detached exact decoded controller and model"):done();return
	var restored:=ModelCodec.new()._encode_model_wire(r.model)
	var restored_ai:=ai_wire(r.bot)
	if not ck(restored.ok and restored.text==baseline.text and restored_ai.ok and restored_ai.text==ai_baseline.text,"exact midgame full model and AI wire reencode"):done();return
	ck(r.memory==live_memory and r.current==current and r.explored==explored and r.memory.focus==[v.focus.x,v.focus.z] and r.memory.zoom==v.camera.size,"exact captured fog and complete camera/view memory")
	ck(r.model.players[0].worker_ready==p.worker_ready and r.model.players[0].deposited==p.deposited and r.model.bank(0)==g.bank(0) and cargo_rows(r.model)==cargo_rows(g) and left_rows(r.model)==left_rows(g) and r.model.sites[previous_sites].done,"explicit paid queue, bank, deposit, active cargo, stock and house restored")
	ck(r.transport_view_sha256==captured.text.sha256_text(),"transport captured wire hash")
	receipt["capture_tick"]=g.ticks
	receipt["capture_sha256"]=captured.text.sha256_text()
	receipt["view_bytes"]=captured.text.to_utf8_buffer().size()
	receipt["transport_bytes"]=compressed.text.to_utf8_buffer().size()
	# Resume neither scene nor candidate in UI. Take the same exact simulation
	# + AI boundary on both; update only original live scene view for comparison.
	g.advance_ticks();v.bots.update()
	r.model.advance_ticks();r.bot.update()
	v.refresh(0.)
	var next_a:=ModelCodec.new()._encode_model_wire(g)
	var next_b:=ModelCodec.new()._encode_model_wire(r.model)
	var next_ai_a:=ai_wire(v.bots)
	var next_ai_b:=ai_wire(r.bot)
	ck(g.ticks==receipt.capture_tick+1 and r.model.ticks==g.ticks and next_a.ok and next_b.ok and next_a.text==next_b.text,"exact deterministic next native model tick")
	ck(next_ai_a.ok and next_ai_b.ok and next_ai_a.text==next_ai_b.text,"exact deterministic next AI wire")
	var fog:=next_fog(r.model,r.explored)
	ck(fog.current==v.sight_now and fog.explored==v.sight_then and r.memory.focus==[v.focus.x,v.focus.z] and r.memory.zoom==v.camera.size,"same next current and explored fog plus unchanged camera")
	receipt["next_tick"]=g.ticks
	root.remove_child(v);v.queue_free()
	await process_frame
	done()
