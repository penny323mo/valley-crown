extends SceneTree
## Future isolated native real view+manual save proof. No actual user slot,
## no force-setting model, fog, resources, actors, or game state.
const Battle=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Slot=preload("res://frontier_r118_four_manual_slot.gd")
const Codec=preload("res://frontier_r118_four_view_checkpoint.gd")
const Restore=preload("res://frontier_r118_four_verified_mount.gd")
var r:Dictionary={"schema":"vc-r118-four-native-manual-save-proof/1","pass":false,"fixture_grants":false,"actual_web":false,"physical_touch":false,"continue_visible":false}
var failures:Array[String]=[]
func _initialize():call_deferred("run")
func check(ok:bool,why:String)->bool:
	if not ok:failures.append(why);printerr("FAIL ",why)
	return ok
func finish():
	r["pass"]=failures.is_empty();r["failures"]=failures
	print("R118_NATIVE_MANUAL_SAVE_PROOF ",JSON.stringify(r));quit(0 if failures.is_empty() else 1)
func steps(v,id:int,goal:Vector2i,limit:int)->bool:
	for i:int in limit:
		if v.sim.people[id].hp<=0.:return false
		if v.sim.people[id].pos==goal:return true
		v.advance_one();v.refresh(0.)
	return false
func fog(v)->Dictionary:
	return {"current":v.sight_now.count(255),"explored":v.sight_then.count(128),"current_sha":v.sight_now.hex_encode().sha256_text(),"explored_sha":v.sight_then.hex_encode().sha256_text()}
func tamper_current(text:String)->String:
	var e:Dictionary=JSON.parse_string(text)
	var b:Dictionary=JSON.parse_string(e.body)
	var bytes:PackedByteArray=b.current.hex_decode()
	for i:int in bytes.size():
		if bytes[i]==255:
			bytes[i]=0;break
	b.current=bytes.hex_encode();e.body=JSON.stringify(b);e.sha256=e.body.sha256_text()
	return JSON.stringify(e)
func run():
	# Require fresh isolated native storage before a single save.
	if not check(not OS.has_feature("web") and OS.has_environment("VC_R118_ISOLATED_NATIVE_PROOF"),"isolated native proof flag"):finish();return
	var slots:=Slot.new()
	var initial:Dictionary=slots.list_ids()
	if not check(initial.ok and initial.ids.is_empty(),"empty new namespace only"):finish();return
	var v=Battle.instantiate();root.add_child(v)
	await process_frame
	if not check(v.title_active and v.start_lab(4,true),"actual native fresh title->battle"):finish();return
	v.set_process(false)
	if not check(Scope.active_view(v) and v.sim.bank(0)==[115,110,24] and v.sim.winner<0,"actual ordinary 4P starts"):finish();return
	v.refresh(0.)
	var g=v.sim
	var scout:int=g.players[0].troop_ids[0]
	var origin:Vector2i=g.people[scout].pos
	r["opening_fog"]=fog(v)
	var possibilities:Array=[]
	for q:Vector2i in g.map.area(origin,20):
		if g.map.distance(q-origin)>=8 and g._visible(0,q) and g._free(q):possibilities.append(q)
	possibilities.sort_custom(func(a,b):return g.map.distance(a-origin)>g.map.distance(b-origin))
	var target_set:=false
	var target:=Vector2i.ZERO
	for q:Vector2i in possibilities.slice(0,16):
		if g.order_move(0,scout,q):target=q;target_set=true;break
	if not check(target_set and steps(v,scout,target,180),"actual native scout legal outbound movement"):finish();return
	r["outbound_fog"]=fog(v)
	if not check(g.order_move(0,scout,origin) and steps(v,scout,origin,180),"actual native scout return"):finish();return
	v.refresh(0.)
	r["returned_fog"]=fog(v)
	if not check(r.returned_fog.explored>r.returned_fog.current and r.returned_fog.explored>r.opening_fog.explored,"genuine historical fog from real scout movement"):finish();return
	v.set_match_paused(true)
	var model_id:int=g.get_instance_id()
	var saved_tick:int=g.ticks
	var memory:Dictionary=Codec.new()._live_memory(v)
	var current:PackedByteArray=v.sight_now.duplicate()
	var explored:PackedByteArray=v.sight_then.duplicate()
	if not check(Codec.new().stable(v) and is_instance_valid(v.pause_ui.manual_button) and not is_instance_valid(v.pause_ui.save_button),"actual new manual pause control (no legacy Save)"):finish();return
	# Drive actual native manual button callback, not a physical device claim.
	v.pause_ui.manual_button.pressed.emit()
	for i:int in 8:
		await process_frame
		if not v.save_busy:break
	if not check(v.r118_last_manual.get("ok",false),"actual first manual save "+str(v.r118_last_manual.get("error",""))):finish();return
	var first:String=v.r118_last_manual.id
	var first_read:Dictionary=Slot.new().read_verified(first)
	if not check(first_read.ok and first_read.tick==saved_tick and first_read.payload.current==current and first_read.payload.explored==explored and first_read.payload.memory==memory,"first actual local save readback exact native fog"):finish();return
	var corrupt:Dictionary=Codec.new().decode(tamper_current(first_read.text))
	if not check(not corrupt.ok and corrupt.error=="stale_view_sight","rehash forged current fog rejected by native recompute"):finish();return
	v.pause_ui.manual_button.pressed.emit()
	for i:int in 8:
		await process_frame
		if not v.save_busy:break
	if not check(v.r118_last_manual.get("ok",false),"actual second create-only manual save"):finish();return
	var second:String=v.r118_last_manual.id
	var again:Dictionary=Slot.new().read_verified(first)
	var second_read:Dictionary=Slot.new().read_verified(second)
	var listing:Dictionary=Slot.new().list_ids()
	if not check(first!=second and listing.ok and listing.ids.size()==2 and again.ok and second_read.ok and again.text==first_read.text and second_read.text==first_read.text,"two distinct actual slots, first unchanged"):finish();return
	r["saved"]={"tick":saved_tick,"count":listing.ids.size(),"digest":first_read.sha256,"fog":fog(v)}
	# Normal actual explicit return callback then title; no new save generated.
	v._request_spacing_title();v._confirm_spacing_title("title")
	for i:int in 8:
		await process_frame
		if v.title_active:break
	if not check(v.title_active and is_instance_valid(v.r118_title_records),"actual return and saved records control"):finish();return
	# Closed title still has no Continue in ordinary UI. Future integration
	# mount tested explicitly here only using verified chosen ID+digest.
	var wrong:Dictionary=Restore.new().mount_verified(v,first,"0".repeat(64))
	if not check(not wrong.ok and v.title_active,"wrong digest rejects before changing title"):finish();return
	var loaded:Dictionary=Restore.new().mount_verified(v,first,first_read.sha256)
	if not check(loaded.ok and v.match_paused and v.sim.get_instance_id()!=model_id and v.sim.ticks==saved_tick and v.sight_now==current and v.sight_then==explored and Codec.new()._live_memory(v)==memory,"actual native restored battlefield "+str(loaded.get("error",""))):finish();return
	v.set_process(false)
	r["restored_fog"]=fog(v)
	var capture:Dictionary=Codec.new().capture(v)
	if not check(capture.ok and capture.text==first_read.text,"reconstructed actual view canonical equality"):finish();return
	v.toggle_match_pause()
	var own:int=v.sim.players[0].troop_ids[0]
	if not check(v.sim.order_move(0,own,target),"actual resumed legal scout command"):finish();return
	for i:int in 12:v.advance_one();v.refresh(0.)
	check(v.sim.ticks==saved_tick+12,"actual resumed simulation progress")
	r["resumed_tick"]=v.sim.ticks
	finish()
