extends SceneTree
## Future one native test: actual source opening + ordinary native point
## selection and InputEventScreenTouch pair. Fixture events are synthetic
## native input, NOT physical browser/phone; no direct model commands.
const Duel=preload("res://frontier_r62_duel_art_view.tscn")
var failures:Array[String]=[]
var evidence:Dictionary={"schema":"vc-r235-native-current-blank-move-aim-proof/1","actual_browser":false,"actual_physical_touch":false,"actual_raster":false,"actual_fixture_grants":false,"actual_fixture_actor_positions":false,"actual_fixture_fog":false}
func _initialize():call_deferred("run")
func check(ok:bool,why:String)->bool:
	if not ok:failures.append(why)
	return ok
func finish():
	evidence["pass"]=failures.is_empty();evidence["failures"]=failures
	print("R235_NATIVE_CURRENT_BLANK_MOVE_AIM "+JSON.stringify(evidence))
	quit(0 if failures.is_empty() else 1)
func tap(v,p:Vector2):
	for pressed:bool in [true,false]:
		var e:=InputEventScreenTouch.new();e.index=0;e.position=p;e.pressed=pressed
		v._unhandled_input(e)
func run():
	root.size=Vector2i(1168,540);await process_frame
	var v:Node=Duel.instantiate();root.add_child(v);current_scene=v
	await process_frame
	if not check(v.start_lab(2,true),"actual native default 197 duel"):finish();return
	# Natural current worker and real selection point, no direct actor edit.
	var target:Dictionary={}
	for frame:int in range(35):
		await process_frame
		for id:int in v.sim.players[v.seat].worker_ids:
			if not v.r84_own_worker(id):continue
			var a:Dictionary=v.sim._actor(v.seat,id,true)
			if a.is_empty() or a.cargo>0 or a.mode=="build":continue
			var j:Vector2=v.camera.unproject_position(v.units[id].position+Vector3.UP*.52)
			if v.preview_worker_tap_direct_id(j)!=id or not v.preview_worker_tap_clear_ground(j):continue
			target={"id":id,"point":j};break
		if not target.is_empty():break
	if not check(not target.is_empty(),"actual native current own direct selectable worker"):finish();return
	tap(v,target.point)
	if not check(v.picked_units()==[target.id],"actual normal native selection event accepted"):finish();return
	var row:Dictionary={}
	for frame:int in range(90):
		await process_frame
		row=v.r235_aim.snapshot(v)
		if not row.candidate.is_empty():break
	evidence["actual_aim"]=row
	if not check(not row.is_empty() and not row.candidate.is_empty(),"actual current visible free projected native target"):finish();return
	var p:Vector2=Vector2(row.candidate.point[0],row.candidate.point[1])
	tap(v,p)
	var observed:Dictionary=v.r235_aim.snapshot(v)
	evidence["actual_event_observation"]=observed
	var accepted:Array=observed.events.filter(func(x):return x.get("actual_native_order_accepted",false))
	if not check(accepted.size()==1 and accepted[0].actual_cell==row.candidate.cell and accepted[0].after.id==target.id and accepted[0].after.mode=="move","actual original native move command accepted"):finish();return
	var cell:Vector2i=Vector2i(row.candidate.cell[0],row.candidate.cell[1])
	for frame:int in range(240):
		await process_frame
		if v.sim.people[target.id].pos==cell:break
	evidence["actual_native_final_cell"]=[v.sim.people[target.id].pos.x,v.sim.people[target.id].pos.y]
	check(v.sim.people[target.id].pos==cell,"actual natural native movement arrival")
	finish()
