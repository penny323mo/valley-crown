extends SceneTree
## Actual native scene + named title and pause button callbacks. Headless
## checks actual inherited 3D model nodes and fog, not a GPU screenshot.
const Scene=preload("res://frontier_v37_food_access_view.tscn")
const Scope=preload("res://frontier_v37_food_access_scope.gd")
const Slot=preload("res://frontier_v37_food_access_slot.gd")
const OldSlot=preload("res://frontier_v19_civic_crossroads_timber_product_slot.gd")
const OldView=preload("res://frontier_v19_civic_crossroads_timber_product_view_checkpoint.gd")
const View=preload("res://frontier_v37_food_access_view_checkpoint.gd")
var checks:=0
var failures:Array=[]
var receipt:Dictionary={}
func _initialize():call_deferred("run")
func check(test:bool,label:String)->bool:
	checks+=1
	if not test:failures.append(label);printerr("FAIL ",label)
	return test
func finish():
	receipt["checks"]=checks;receipt["failures"]=failures
	receipt["schema"]="vc-r37-native-private-6p-route/1";receipt["web_playable"]=false;receipt["active_4p_pck_changed"]=false
	print("R37_RESULT ",JSON.stringify(receipt));quit(0 if failures.is_empty() else 1)
func command(bridge,action:String,id:int)->Dictionary:
	var snapshot:Dictionary=bridge.snapshot()
	var token:String=""
	for row:Dictionary in snapshot.rows:
		if row.action==action:token=row.token
	return {"schema":snapshot.schema,"lease":snapshot.lease,"generation":snapshot.generation,"sequence":snapshot.sequence,"request_id":id,"type":"title_button","token":token}
func frame_wait(n:int):
	for i in n:await process_frame
func run():
	# This proof creates only an isolated XDG sandbox; never delete any slot.
	if not check(not FileAccess.file_exists(Slot.new().slot_path()),"fresh private slot sandbox"):finish();return
	var old:=OldSlot.new(6)
	if not check(old.slot_key()!=Slot.new().slot_key() and old.slot_path()!=Slot.new().slot_path() and old.slot_tmp()!=Slot.new().slot_tmp(),"distinct old six-player slot identity"):finish();return
	var f:=FileAccess.open(old.slot_path(),FileAccess.WRITE);f.store_string("old-slot-sentinel-r37");f.close()
	var old_hash:=FileAccess.get_sha256(old.slot_path())
	var v=Scene.instantiate();root.add_child(v)
	await frame_wait(3)
	var packet:Dictionary=v.route_bridge.snapshot()
	receipt["title"]=packet
	if not check(packet.state=="private_title" and packet.rows.size()==2 and packet.rows[0].count==6 and packet.rows[1].count==6,"actual two title buttons, six-player only"):finish();return
	check(packet.rows[0].enabled and not packet.rows[1].enabled,"new enabled and continue disabled on empty slot")
	var reject:Dictionary=v.route_bridge.dispatch(JSON.stringify(command(v.route_bridge,"continue",1)))
	check(not reject.accepted and reject.reason=="disabled","actual disabled continue rejected")
	check(not v.start_lab(4,true),"four-player blocked in separate scene")
	var request:=command(v.route_bridge,"new",2)
	var accepted:Dictionary=v.route_bridge.dispatch(JSON.stringify(request))
	receipt["entry_reply"]=accepted
	check(accepted.accepted and accepted.reason=="routed_current_native_title_button","named real button routed")
	check(not v.route_bridge.dispatch(JSON.stringify(request)).accepted,"old request replay rejected")
	for i in 120:
		await process_frame
		if not v.title_active:break
	receipt["start_diagnostic"]=v.last_start
	if not check(not v.title_active and Scope.controller(v.sim,v.bots) and v.sim.players.size()==6 and v.sim.people.size()==54,"real native six-player game/AI mounted "+str(v.last_start)+str(v.lab_status.text if is_instance_valid(v.lab_status) else "")):finish();return
	v.set_process(false)
	check(v.keep_views.size()==6 and v.camera is Camera3D and is_instance_valid(v.world),"actual inherited 3D keeps/camera/world")
	check(v.sight_now.size()==337*337 and v.sight_then.size()==337*337,"real native 337 by 337 fog maps")
	# Use actual view's ordinary advance_one dispatch, not a replacement game loop.
	var initial_tick:int=v.sim.ticks
	for i in 90:v.advance_one()
	v.refresh(0.0)
	var tick:int=v.sim.ticks
	check(tick==initial_tick+90,"actual view advancement")
	check(v.sim.players.all(func(p):return p.deposited[0]>0),"ordinary six-seat food deliveries after view advancement")
	check(v.bots.observed_orders.size()>0,"actual five AI order telemetry")
	receipt["opening"]={"tick":tick,"players":v.sim.players.size(),"people":v.sim.people.size(),"keeps":v.keep_views.size(),"map_width":v.sim.map.width,"ai_orders":v.bots.observed_orders.size(),"deposit":v.sim.players.map(func(p):return p.deposited.duplicate()),"camera":[v.focus.x,v.focus.z,v.camera.size],"fog_current_sha":v.sight_now.hex_encode().sha256_text(),"fog_explored_sha":v.sight_then.hex_encode().sha256_text()}
	v.pause_ui.open_button.pressed.emit()
	if not check(v.match_paused and v.pause_ui.save_button.is_visible_in_tree(),"actual pause and save control"):finish();return
	v.pause_ui.save_button.pressed.emit()
	check(v.pause_ui.pending_action=="save" and not FileAccess.file_exists(Slot.new().slot_path()),"manual confirmation before writing")
	v.pause_ui.confirmed_button.pressed.emit()
	for i in 120:
		await process_frame
		if not v.save_busy:break
	if not check(v.last_save.get("ok",false),"validated explicit user save "+str(v.last_save)):finish();return
	var raw:=Slot.new().read_slot()
	if not check(raw.ok and not raw.text.is_empty() and raw.text.sha256_text()==v.last_save.sha,"actual persisted compressed slot readback"):finish();return
	receipt["save"]={"sha":v.last_save.sha,"bytes":raw.text.to_utf8_buffer().size(),"stored_file_bytes":FileAccess.get_file_as_string(Slot.new().slot_path()).to_utf8_buffer().size()}
	check(not OldView.new().decode(raw.text).ok,"legacy view codec rejects private envelope")
	check(not Slot.new().write_slot("{}").ok and Slot.new().read_slot().text==raw.text,"invalid payload does not overwrite slot")
	var previous_model_id:int=v.sim.get_instance_id();var previous_bot_id:int=v.bots.get_instance_id()
	var memory:Dictionary=View.new()._live_memory(v)
	var native_at:int=v.sim.ticks
	v._request_private_title()
	check(v.pause_ui.pending_action=="title","explicit return confirmation")
	v.pause_ui.confirmed_button.pressed.emit()
	await frame_wait(3)
	check(v.title_active and not v.title_continue.disabled,"real returned title offers saved Continue")
	# New scene instance proves cold continuation, not reused live model.
	root.remove_child(v);v.queue_free();await frame_wait(2)
	v=Scene.instantiate();root.add_child(v);await frame_wait(3)
	var resume_request:=command(v.route_bridge,"continue",1)
	var resume_reply:Dictionary=v.route_bridge.dispatch(JSON.stringify(resume_request))
	receipt["continue_reply"]=resume_reply
	check(resume_reply.accepted,"actual named Continue routed")
	for i in 120:
		await process_frame
		if not v.title_active:break
	if not check(not v.title_active and v.last_load.get("ok",false) and v.match_paused,"cold title Continue mounted paused view "+str(v.last_load)):finish();return
	check(v.sim.get_instance_id()!=previous_model_id and v.bots.get_instance_id()!=previous_bot_id and v.sim.ticks==native_at,"fresh model and bot; exact tick")
	check(View.new()._live_memory(v)==memory,"restored historical and current memory and camera")
	check(v.sight_now.hex_encode().sha256_text()==receipt.opening.fog_current_sha and v.sight_then.hex_encode().sha256_text()==receipt.opening.fog_explored_sha,"restored exact current/explored fog")
	check(FileAccess.get_sha256(old.slot_path())==old_hash,"old isolated slot bytes unchanged")
	v.set_process(false)
	v.pause_ui.resume_button.pressed.emit()
	check(not v.match_paused,"actual Resume button")
	for i in 10:v.advance_one()
	v.refresh(0.0)
	check(v.sim.ticks==native_at+10,"actual restored view keeps advancing")
	receipt["resumed"]={"tick":v.sim.ticks,"players":v.sim.players.size(),"model_id":v.sim.get_instance_id(),"bot_id":v.bots.get_instance_id(),"old_slot_unchanged":FileAccess.get_sha256(old.slot_path())==old_hash}
	root.remove_child(v);v.queue_free();await frame_wait(2)
	finish()
