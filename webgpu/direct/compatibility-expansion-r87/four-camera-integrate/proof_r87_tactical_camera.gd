extends SceneTree
## Actual native view, injected headless InputEvents, not physical phone
## or real browser raster. No bank/actor/fog/model mutations from fixture.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const CameraFrame=preload("res://frontier_r86_tactical_camera.gd")
var v
var fail:Array[String]=[]
var ev:Dictionary={"schema":"vc-r87-native-tactical-camera/1","scope":"actual native perspective/HUD and native injected input event route; no browser/raster/physical phone","browser":false,"actual_raster":false,"physical_phone":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:fail.append(label);printerr("FAIL ",label)
	return ok
func finish():
	ev["failures"]=fail;ev["pass"]=fail.is_empty()
	print("R87_NATIVE_TACTICAL_CAMERA_PROOF "+JSON.stringify(ev))
	if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
	quit(0 if fail.is_empty() else 1)
func touch_event(id:int,p:Vector2,down:bool):
	var e:=InputEventScreenTouch.new();e.index=id;e.position=p;e.pressed=down;e.device=0
	v._unhandled_input(e)
func drag_event(id:int,p:Vector2):
	var e:=InputEventScreenDrag.new();e.index=id;e.position=p;e.device=0
	v._unhandled_input(e)
func tap(p:Vector2):
	touch_event(0,p,true);touch_event(0,p,false)
func own_projection()->Array:
	var out:Array=[]
	for id:int in v.sim.players[0].worker_ids+v.sim.players[0].troop_ids:
		var a:Dictionary=v.sim._actor(0,id)
		if a.is_empty() or not v.units.has(id) or not v.units[id].is_visible_in_tree():continue
		var point:Vector2=v.camera.unproject_position(v.units[id].position+Vector3.UP*.52)
		out.append({"id":id,"point":point})
	return out
func free_rect(r:Rect2,data:Dictionary)->bool:return CameraFrame._fit(r,data)
func map_coverage()->bool:
	v.update_map_marks()
	var vp:Rect2=v.get_viewport().get_visible_rect()
	var pts=[vp.position,Vector2(vp.end.x,vp.position.y),vp.end,Vector2(vp.position.x,vp.end.y)]
	if v.map_panel.visible_box.size()!=4:return false
	for i:int in 4:
		var w:Vector3=v.ground_on_screen(pts[i])
		if not Vector2(w.x,w.z).is_equal_approx(v.map_panel.visible_box[i]):return false
	return v.map_panel.focus.is_equal_approx(Vector2(v.focus.x,v.focus.z))
func run():
	root.size=Vector2i(960,540)
	v=Scene.instantiate();root.add_child(v);await process_frame
	if not check(v.start_lab(4,true),"actual exact 4P fresh start"):finish();return
	v.set_process(false)
	if not check(Scope.active_view(v),"actual authoritative native route"):finish();return
	var cam:Camera3D=v.camera
	var r:Dictionary=v.r86_tactical_camera_receipt
	ev["actual_tactical_camera"]=r
	ev["viewport"]=[v.get_viewport().get_visible_rect().size.x,v.get_viewport().get_visible_rect().size.y]
	ev["gesture_pixel_scale"]=v.gesture_pixel_scale()
	ev["actual_hud"]=v.r70_native_hud_receipt()
	ev["actual_native_keep"]=v.r78_detailed_keep_receipt()
	if not check(r.get("applied",false) and float(r.get("new_size",31.))<31. and r.get("basis_unchanged",false),"fresh tactical camera actually applies closer same basis"):finish();return
	var old:Array=r.old_castle_body;var now:Array=r.new_castle_body
	var ratio:float=float(now[2])/float(old[2])
	ev["actual_projected_castle_width_ratio"]=ratio
	check(ratio>=1.15 and absf(ratio-31./cam.size)<.01,"original same castle projection genuinely grows, not world scaling")
	var expected:Vector3=v.default_match_camera_offset(0)
	var offset:Vector3=cam.position-v.focus
	check(offset.is_equal_approx(expected) and absf(offset.y-Vector2(offset.x,offset.z).length())<.001,"existing 45 degree elevation and native heading unchanged")
	check(ev.actual_hud.actual_mounted and not ev.actual_hud.actual_geometry_hold and ev.actual_hud.actual_native_command_identity_retained,"actual HUD layout and original controls safe")
	var data:Dictionary=CameraFrame._rows(v)
	if not check(not data.is_empty() and free_rect(data.castle.grow(6.),data),"actual current castle/label fully clears HUD"):finish();return
	var p0:Vector3=v.where(v.sim.players[0].entry)
	var p1:Vector3=p0+Vector3(1.7,0,-2.55)
	var e0:float=v.ground_on_screen(cam.unproject_position(p0)).distance_to(p0)
	var e1:float=v.ground_on_screen(cam.unproject_position(p1)).distance_to(p1)
	ev["native_projection_roundtrip_error"]=[e0,e1]
	check(e0<.001 and e1<.001,"actual native ground inverse projection exact after zoom")
	check(map_coverage(),"actual minimap viewport bounds follow current camera")
	# Existing native screen box gesture, using actual current own projection,
	# with enough logical displacement for the headless configured scale.
	var own:=own_projection()
	var box:Rect2
	var predicted:Array=[]
	var found:=false
	var need:float=maxf(35.,13./maxf(.01,v.gesture_pixel_scale()))
	for a:Dictionary in own:
		for wh:Vector2 in [Vector2(need,need*.7),Vector2(need*1.25,need*.75),Vector2(need*.8,need)]:
			var q:=Rect2(Vector2(a.point)-wh*.5,wh)
			if not free_rect(q,data):continue
			var ids:Array=own.filter(func(z):return q.has_point(z.point)).map(func(z):return z.id)
			if ids.is_empty():continue
			ids.sort();box=q;predicted=ids;found=true;break
		if found:break
	if not check(found,"actual HUD-clear native box drag target exists"):finish();return
	var snapshot_bank:Array=v.sim.bank(0)
	var model_tick:int=v.sim.ticks
	touch_event(0,box.position,true);drag_event(0,box.end);touch_event(0,box.end,false)
	ev["actual_box"]={"expected":predicted,"selected":v.picked_units(),"rect":[box.position.x,box.position.y,box.size.x,box.size.y]}
	check(v.picked_units()==predicted and not v.selection_box.visible and v.touch.positions.is_empty(),"actual one-finger native box selects exact projected own actors")
	check(v.sim.bank(0)==snapshot_bank and v.sim.ticks==model_tick,"selection does not mutate bank or advance model")
	# Actual direct touch of an own actor, then actual native ground command.
	# Candidate only avoids known target roles and uses real native reach.
	var actor_id:=-1
	for a:Dictionary in own:
		if not free_rect(Rect2(a.point-Vector2(9,9),Vector2(18,18)),data):continue
		if own.any(func(z):return z.id!=a.id and Vector2(z.point).distance_to(a.point)<18.):continue
		tap(a.point)
		if v.picked_units()==[a.id]:actor_id=a.id;break
	if not check(actor_id>=0,"actual one-finger native actor selection after new camera"):finish();return
	var actor:Dictionary=v.sim.people[actor_id]
	var goal:Vector2i=Vector2i(9999,9999)
	var aim:Vector2=Vector2.ZERO
	data=CameraFrame._rows(v)
	var ray:Vector3=-cam.global_transform.basis.z
	for cell:Vector2i in v.sim.map.area(actor.pos,8):
		if v.sim.map.distance(cell-actor.pos)<4 or not v.sim._free(cell) or not v.visible_now(cell):continue
		if v.sim.stock.any(func(s):return s.left>0 and v.sim.map.distance(s.pos-cell)<5):continue
		if v.sim.players.any(func(p):return v.sim.map.distance(p.keep-cell)<7):continue
		if v.sim.outposts.any(func(f):return v.sim.map.distance(f.pos-cell)<5):continue
		var pos:Vector3=v.where(cell)
		var screen:Vector2=cam.unproject_position(pos)
		if not free_rect(Rect2(screen-Vector2(12,12),Vector2(24,24)),data):continue
		if own.any(func(a):return Vector2(a.point).distance_to(screen)<36.):continue
		if v.facility_at(pos,ray)>=0 or v.stronghold_at(cell,pos,ray)>=0 or v.sim._search(actor.pos,[cell]).is_empty():continue
		goal=cell;aim=screen;break
	if not check(goal!=Vector2i(9999,9999),"actual native projected clear reachable ground target"):finish();return
	tap(aim)
	ev["actual_ground_order"]={"id":actor_id,"goal":[goal.x,goal.y],"actual_goal":[actor.goal.x,actor.goal.y],"mode":actor.mode}
	check(actor.mode=="move" and actor.goal==goal,"actual native direct ground order reaches same world cell")
	# Move then release injected two-finger pinch; same native gestures.
	var before_zoom:float=cam.size;var before_focus:Vector3=v.focus
	var before_pick:Array=v.picked_units().duplicate()
	var a0:Vector2=data.safe.get_center()-Vector2(42,0);var a1:Vector2=data.safe.get_center()+Vector2(42,0)
	touch_event(0,a0,true);touch_event(1,a1,true)
	drag_event(0,a0+Vector2(18,8))
	var zoom_out:float=cam.size
	drag_event(0,a0-Vector2(12,-6))
	var zoom_in:float=cam.size
	touch_event(1,a1,false);touch_event(0,a0-Vector2(12,-6),false)
	ev["actual_pinch"]={"initial":before_zoom,"out":zoom_out,"in":zoom_in,"pan_m":before_focus.distance_to(v.focus),"same_pick":before_pick==v.picked_units()}
	check(zoom_out>before_zoom and zoom_in<zoom_out and before_focus.distance_to(v.focus)>.01 and before_pick==v.picked_units(),"actual native two-finger zoom out/in and pan without selection change")
	check(map_coverage(),"actual minimap coverage after pinch and pan")
	var actual_map=v.map_panel
	var map_point:Vector2=actual_map.screen_at(Vector2(p0.x,p0.z))
	check(actual_map.world_at(map_point).distance_to(Vector2(p0.x,p0.z))<.001,"unchanged native minimap map/world coordinate inverse")
	v.map_expand_button.pressed.emit()
	check(v.expanded_map_open(),"actual existing expanded minimap opens")
	v.close_expanded_map()
	check(not v.expanded_map_open() and v.map_panel==actual_map,"existing map closes with same native map identity")
	# Explicit native Home from a broad view only; use actual wheel events
	# to broaden instead of mutating camera properties directly.
	var n:=0
	while cam.size<34. and n<12:
		var wheel:=InputEventMouseButton.new();wheel.button_index=MOUSE_BUTTON_WHEEL_DOWN;wheel.pressed=true;wheel.device=0;wheel.position=data.safe.get_center();v._unhandled_input(wheel);n+=1
	var broad:float=cam.size;var broad_basis:Basis=cam.global_transform.basis
	v.r70_battle_hud.home.pressed.emit()
	ev["actual_home"]={"broad_size":broad,"new_size":cam.size,"proof":v.r86_tactical_camera_receipt}
	check(broad>=31. and cam.size<broad and cam.global_transform.basis.is_equal_approx(broad_basis),"explicit actual Home returns closer tactical view after broad zoom")
	check(map_coverage(),"actual minimap coverage after Home")
	finish()
