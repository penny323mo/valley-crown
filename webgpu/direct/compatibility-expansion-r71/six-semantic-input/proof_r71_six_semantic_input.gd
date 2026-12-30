extends SceneTree
## Future isolated real native six-player semantic callback proof, unexecuted.
## No browser/physical gesture claim, no storage, no HZ/phone performance.
const Scene=preload("res://frontier_r46_parallel_fronts_view.tscn")
const Bridge=preload("res://frontier_r71_six_semantic_render_bridge.gd")
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
var failures:Array[String]=[]
var serial:=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish(detail:Dictionary):
	detail.merge({"pass":failures.is_empty(),"failures":failures,"scope":"actual native 6P semantic actor and ground dispatcher fixture; not browser touch or game deployment","physical_touch":false,"browser":false,"public":false})
	print("R71_SIX_SEMANTIC_INPUT_PROOF ",JSON.stringify(detail));quit(0 if failures.is_empty() else 1)
func req(b,p:Dictionary,type:String,at:Vector2,fields:Dictionary)->Dictionary:
	serial+=1
	var ids:Array=p.hud.selected.duplicate();ids.sort()
	var q:Dictionary={"schema":Bridge.SEMANTIC,"type":type,"session":p.session,"request_id":serial,"sequence":p.sequence,"tick":p.tick,"at":[at.x,at.y],"camera":b._camera_key(p.view),"selected":ids}
	q.merge(fields,true)
	return q
func run():
	var view=Scene.instantiate();root.add_child(view);await process_frame
	if not check(view.start_lab(6,true),"actual new native six-player scene starts"):finish({});return
	view.set_process(false)
	if not check(Scope.active_view(view),"exact current native six scope"):finish({});return
	var b=Bridge.new(view,true)
	var p:Dictionary=b.snapshot()
	if not check(p.get("six_semantic_input",{}).get("schema")==Bridge.SEMANTIC,"new semantic capability from native source"):finish({});return
	var picked:Dictionary={}
	for a:Dictionary in p.actors:
		if a.seat!=0 or a.has_cargo:continue
		var at:Vector2=b._project(p.view,b._vec(a.world)+Vector3.UP*.52)
		var old:Dictionary=b.semantic_frames.back()
		var ground:Vector3=b._ground(p.view,at);var cell:Vector2i=view.cell_at(ground)
		if not b._world_point(view,at) or b._blocked(old.exclusions,at) or not b._current_cell(view,old,cell) or b._static_near(view,old,at) or not b._current_context_clear(view,ground,cell,at):continue
		if p.actors.filter(func(r):return b._project(p.view,b._vec(r.world)+Vector3.UP*.52).distance_to(at)<22.).size()!=1:continue
		picked={"actor":a,"at":at};break
	if not check(not picked.is_empty(),"actual isolated owned visible actor source"):finish({});return
	var actor:Dictionary=picked.actor;var at:Vector2=picked.at
	var fields:Dictionary={"actor_id":actor.id,"actor_cell":actor.cell,"actor_world":actor.world}
	var bad:Dictionary=req(b,p,"select_actor",at,fields);bad.actor_id=-1
	check(not b.dispatch(JSON.stringify(bad)).accepted and view.picked_units().is_empty(),"foreign/missing actor cannot select")
	p=b.snapshot()
	bad=req(b,p,"select_actor",at,fields);bad.tick=-1
	check(not b.dispatch(JSON.stringify(bad)).accepted and view.picked_units().is_empty(),"stale source cannot select")
	p=b.snapshot()
	bad=req(b,p,"select_actor",at,fields);bad.camera[0][2]+=100.
	check(not b.dispatch(JSON.stringify(bad)).accepted and view.picked_units().is_empty(),"changed camera cannot select")
	p=b.snapshot()
	var live:Dictionary=p.actors.filter(func(x):return x.id==actor.id)[0]
	actor=live;at=b._project(p.view,b._vec(actor.world)+Vector3.UP*.52)
	fields={"actor_id":actor.id,"actor_cell":actor.cell,"actor_world":actor.world}
	var bank:Array=view.sim.bank(0)
	var selected:Dictionary=b.dispatch(JSON.stringify(req(b,p,"select_actor",at,fields)))
	if not check(selected.accepted and selected.get("semantic_input",{}).get("actual_selected",[])==[actor.id] and view.picked_units()==[actor.id],"actual same-frame semantic selection "+selected.reason):finish({"select_reason":selected.reason});return
	check(view.sim.bank(0)==bank,"selection does not pay/change economy")
	p=selected.snapshot
	var target:Dictionary={}
	var old:Dictionary=b.semantic_frames.back()
	var start:Vector2i=view.sim.people[actor.id].pos
	for c:Vector2i in view.sim.map.area(start,12):
		if view.sim.map.distance(c-start)<4 or not view.sim._free(c) or not b._current_cell(view,old,c):continue
		var aim:Vector2=b._project(p.view,view.where(c));var ground:Vector3=b._ground(p.view,aim)
		if not b._world_point(view,aim) or b._blocked(old.exclusions,aim) or view.cell_at(ground)!=c or b._static_near(view,old,aim) or not b._current_context_clear(view,ground,c,aim):continue
		if p.actors.any(func(r):return b._project(p.view,b._vec(r.world)+Vector3.UP*.52).distance_to(aim)<22.):continue
		target={"cell":[c.x,c.y],"at":aim};break
	if not check(not target.is_empty(),"actual open current axial cell"):finish({"selected":actor.id});return
	var before:Dictionary=view.sim.people[actor.id].duplicate(true)
	bad=req(b,p,"ground_move",target.at,{"cell":[target.cell[0]+1,target.cell[1]]})
	check(not b.dispatch(JSON.stringify(bad)).accepted and view.sim.people[actor.id]==before,"mismatched ground axial cell rejected without order")
	p=b.snapshot()
	var motion:Dictionary=b.dispatch(JSON.stringify(req(b,p,"ground_move",target.at,{"cell":target.cell})))
	var marker:Dictionary=motion.get("semantic_input",{})
	check(motion.accepted and marker.get("actual_ordered",[])==[actor.id] and view.sim.people[actor.id].mode=="move" and view.sim.people[actor.id].goal==Vector2i(target.cell[0],target.cell[1]),"actual native ground order "+motion.reason)
	check(view.sim.bank(0)==bank,"ground order does not pay")
	finish({"selected":actor.id,"actual_selected":view.picked_units(),"ground":target.cell,"actual_ordered":marker.get("actual_ordered",[]),"selected_reply_source":selected.get("semantic_input",{}),"move_reply_source":marker})
