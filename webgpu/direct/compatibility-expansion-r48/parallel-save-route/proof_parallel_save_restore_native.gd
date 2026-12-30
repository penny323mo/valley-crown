extends SceneTree
## Future, one bounded actual native proof after R47 codec qualifies.
## Does not access browser/native storage, activate new route or alter PCK.
const Scene=preload("res://frontier_r46_parallel_fronts_view.tscn")
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const View=preload("res://frontier_r47_parallel_view_checkpoint_candidate.gd")
const Slot=preload("res://frontier_r47_parallel_slot_candidate.gd")
const Mount=preload("res://frontier_r48_parallel_restore_mount.gd")
var checks:=0
var failures:Array=[]
var receipt:Dictionary={"scope":"R48 native exact title-only rebind, no storage/browser/route activation","pass":false}
func _initialize():call_deferred("run")
func ck(v:bool,label:String)->bool:
	checks+=1
	if not v:failures.append(label);printerr("FAIL ",label)
	return v
func done():
	receipt["checks"]=checks;receipt["failures"]=failures;receipt["pass"]=failures.is_empty()
	print("R48_PARALLEL_RESTORE_MOUNT_PROOF ",JSON.stringify(receipt));quit(0 if failures.is_empty() else 1)
func run():
	var v=Scene.instantiate()
	root.add_child(v);await process_frame
	if not ck(Mount.title_scope(v) and v.title_new.is_visible_in_tree(),"native title-only scope"):done();return
	var original_title_id:int=v.title_new.get_instance_id()
	ck(not Mount.restore_from_transport(v,"{}") and Mount.title_scope(v) and v.title_new.get_instance_id()==original_title_id,"corrupt payload leaves existing title untouched")
	v.title_new.pressed.emit()
	for i:int in 6:
		await process_frame
		if Scope.active_view(v):break
	v.set_process(false)
	if not ck(Scope.active_view(v),"actual stable native match"):done();return
	v.advance_one();v.refresh(0.)
	v.set_match_paused(true);v.refresh(0.)
	if not ck(v.match_paused and Scope.controller(v.sim,v.bots) and v.sim.ticks>=1,"paused actual authoritative boundary"):done();return
	var raw:=View.new().capture(v)
	if not ck(raw.ok,"exact candidate native capture"):done();return
	var encoded:=Slot.new().encode_verified(raw.text)
	if not ck(encoded.ok,"exact compressed transport"):done();return
	var model_id:int=v.sim.get_instance_id()
	var bot_id:int=v.bots.get_instance_id()
	var current:PackedByteArray=v.sight_now.duplicate()
	var explored:PackedByteArray=v.sight_then.duplicate()
	var tick:int=v.sim.ticks
	var focus:Vector3=v.focus
	var zoom:float=v.camera.size
	ck(not Mount.restore_from_transport(v,encoded.text) and v.sim.get_instance_id()==model_id and v.bots.get_instance_id()==bot_id,"active match never replaced")
	# Explicit isolated test return to title, not a production route/write.
	v._show_lab_menu();await process_frame
	if not ck(Mount.title_scope(v),"return to unchanged exact title"):done();return
	if not ck(Mount.restore_from_transport(v,encoded.text),"actual native scene reconstruction and canonical recapture"):done();return
	v.set_process(false)
	ck(Scope.active_view(v) and v.match_paused and Scope.controller(v.sim,v.bots),"restored exact controller paused")
	ck(v.sim.get_instance_id()!=model_id and v.bots.get_instance_id()!=bot_id and v.sim.ticks==tick,"fresh detached model and exact tick")
	ck(v.sight_now==current and v.sight_then==explored and v.focus.is_equal_approx(focus) and is_equal_approx(v.camera.size,zoom),"actual exact fog and camera")
	ck(not is_instance_valid(v.pause_ui.save_button) and not v.capture_realm_session().ok and not Slot.new().read_slot().ok,"existing route storage still fenced")
	receipt["tick"]=tick;receipt["captured_sha256"]=raw.text.sha256_text();receipt["stored_sha256"]=encoded.text.sha256_text()
	root.remove_child(v);v.queue_free();await process_frame;done()
