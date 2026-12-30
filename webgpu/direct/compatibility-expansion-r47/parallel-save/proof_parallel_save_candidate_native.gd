extends SceneTree
## Planned focused in-memory native proof only, not yet executed.
## No slot IO or Web, no actual new title or Continue UI.
const Scene=preload("res://frontier_r46_parallel_fronts_view.tscn")
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const ModelCodec=preload("res://frontier_r47_parallel_match_checkpoint_candidate.gd")
const SessionCodec=preload("res://frontier_r47_parallel_session_checkpoint_candidate.gd")
const ViewCodec=preload("res://frontier_r47_parallel_view_checkpoint_candidate.gd")
const Slot=preload("res://frontier_r47_parallel_slot_candidate.gd")
const Resume=preload("res://frontier_r47_parallel_resume_candidate.gd")
const Pinned=preload("res://frontier_r47_parallel_save_source_pins.gd")
const OldModel=preload("res://frontier_v36_civic_crossroads_food_access_match_checkpoint.gd")
const OldSession=preload("res://frontier_v36_civic_crossroads_food_access_session.gd")
const OldView=preload("res://frontier_v37_food_access_view_checkpoint.gd")
var checks:=0
var failures:Array=[]
var receipt:Dictionary={"scope":"R47 in-memory parallel candidate native capture+decode, no slot IO, no UI restore or export","pass":false}
func _initialize():call_deferred("run")
func ck(v:bool,label:String)->bool:
	checks+=1
	if not v:failures.append(label);printerr("FAIL ",label)
	return v
func done():
	receipt["checks"]=checks;receipt["failures"]=failures;receipt["pass"]=failures.is_empty()
	print("R47_PARALLEL_SAVE_CANDIDATE_PROOF ",JSON.stringify(receipt))
	quit(0 if failures.is_empty() else 1)
func run():
	var v=Scene.instantiate()
	root.add_child(v)
	await process_frame
	if not ck(v.title_new.is_visible_in_tree() and not v.title_new.disabled,"fresh-only title callback"):done();return
	v.title_new.pressed.emit()
	for i:int in 6:
		await process_frame
		if Scope.active_view(v):break
	v.set_process(false)
	if not ck(Scope.active_view(v),"actual exact R46 model and controller"):done();return
	# A real ordinary stable game boundary, not a fabricated AI receipt.
	v.advance_one();v.refresh(0.)
	v.set_match_paused(true)
	v.refresh(0.)
	if not ck(v.match_paused and Scope.controller(v.sim,v.bots) and v.sim.ticks>=1,"paused canonical capture boundary"):done();return
	var slot:=Slot.new()
	ck(slot.slot_key()==Scope.FUTURE_SLOT_KEY and slot.slot_path()==Scope.FUTURE_SLOT_PATH and slot.slot_tmp()==Scope.FUTURE_SLOT_TMP and not Slot.STORAGE_QUALIFIED,"reserved key/path only")
	ck(not slot.read_slot().ok and not slot.read_verified().ok and not slot.write_slot("{}").ok,"candidate storage always denied")
	ck(not is_instance_valid(v.pause_ui.save_button) and not v.capture_realm_session().ok,"existing R46 route still fresh-only")
	var current:PackedByteArray=v.sight_now.duplicate();var explored:PackedByteArray=v.sight_then.duplicate()
	var captured:=ViewCodec.new().capture(v)
	receipt["capture_error"]=captured.get("error","")
	if not ck(captured.ok,"actual native exact new view capture"):done();return
	# One positive transport/resume decode (also invokes the same strict
	# ViewCodec.decode), avoiding an extra complete native reconstruction.
	var compressed:=slot.encode_verified(captured.text)
	if not ck(compressed.ok,"candidate memory-only compressed transport"):done();return
	var r:=Resume.decode_transport(Resume.CANDIDATE_PRESET,6,compressed.text)
	receipt["decode_error"]=r.get("error","")
	if not ck(r.ok and r.get("candidate_only",false) and r.get("transport_view_sha256","")==captured.text.sha256_text() and Scope.controller(r.get("model"),r.get("bot")),"decode detached exact candidate authoritative model"):done();return
	ck(r.model.ticks==v.sim.ticks and r.model!=v.sim and r.bot!=v.bots and r.current==current and r.explored==explored and r.memory.focus==[v.focus.x,v.focus.z] and r.memory.zoom==v.camera.size,"exact tick, independent objects, fog and camera")
	var a:=ModelCodec.new()._encode_model_wire(v.sim)
	var b:=ModelCodec.new()._encode_model_wire(r.model)
	if not ck(a.ok and b.ok and a.text==b.text,"exact native model reencode"):done();return
	var sc:=SessionCodec.new()
	sc.codec.error="";sc.codec.nodes=0
	var source_ai:Variant=sc.codec._pack(sc._snapshot(v.bots,SessionCodec.ParallelKind))
	var source_error:String=sc.codec.error
	sc.codec.error="";sc.codec.nodes=0
	var decode_ai:Variant=sc.codec._pack(sc._snapshot(r.bot,SessionCodec.ParallelKind))
	ck(source_error.is_empty() and sc.codec.error.is_empty() and JSON.stringify(source_ai)==JSON.stringify(decode_ai),"exact AI typed state reencode")
	var view_env:Dictionary=JSON.parse_string(captured.text)
	var view_body:Dictionary=JSON.parse_string(view_env.body)
	ck(not OldModel.new()._typed_scope(v.sim) and not OldModel.new().restore_model(a.text).ok and not OldSession.new().restore_session(view_body.session).ok and not OldView.new().decode(captured.text).ok,"old model/session/view codecs reject new envelopes")
	ck(not Resume.decode_view(Scope.PRESET,6,captured.text).ok and not Resume.decode_view(Resume.CANDIDATE_PRESET,4,captured.text).ok,"old preset and other count denied")
	var broken:Dictionary=JSON.parse_string(a.text)
	broken.manifest="wrong"
	ck(not ModelCodec.new().restore_model(JSON.stringify(broken)).ok,"wrong manifest rejected")
	# Detach a legitimate old header with the same body: old identity still
	# fails even when its checksum is recomputed, no model application.
	var old_header:Dictionary=JSON.parse_string(captured.text)
	old_header.format=OldView.GUARDED_VIEW_FORMAT
	old_header.build=OldView.GUARDED_VIEW_BUILD
	ck(not ViewCodec.new().decode(JSON.stringify(old_header)).ok,"legacy view relabel rejected")
	ck(not slot.decode_verified(captured.text).ok,"raw/legacy transport rejection")
	# Same one native simulation update and exact model state/AI thereafter.
	# We deliberately do not install either candidate into a title or scene.
	v.sim.advance_ticks();v.bots.update()
	r.model.advance_ticks();r.bot.update()
	var next_a:=ModelCodec.new()._encode_model_wire(v.sim)
	var next_b:=ModelCodec.new()._encode_model_wire(r.model)
	ck(next_a.ok and next_b.ok and next_a.text==next_b.text,"one same native step deterministic model")
	receipt["tick"]=r.model.ticks
	receipt["source_bundle_sha256"]=Pinned.SOURCE_BUNDLE_SHA256
	receipt["captured_sha256"]=captured.text.sha256_text()
	receipt["view_bytes"]=captured.text.to_utf8_buffer().size()
	receipt["transport_bytes"]=compressed.text.to_utf8_buffer().size()
	root.remove_child(v);v.queue_free()
	await process_frame
	done()
