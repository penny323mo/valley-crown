extends "res://frontier_r46_parallel_render_bridge.gd"
## Exact current six-player semantic input protocol. The R46 raw transport,
## native simulation, contextual stock/attack/build/lifecycle remain intact.
## New host profile + new exported pack required; no old protocol alias.
const SEMANTIC="vc-r71-six-semantic-input/1"
const MAX_FRAME_AGE_MS:=750
const MAX_SEQUENCE_LAG:=4
const MAX_TICK_LAG:=4
const MAX_WORLD_DRIFT:=1.0
var semantic_frames:Array=[]
var semantic_session:=0

func mount_web(_pre_camera:bool=false)->bool:
	if not OS.has_feature("web"):return false
	var ready:Variant=JavaScriptBridge.eval("(function(){var h=window.ValleyCrownRenderBridge;return h&&h.six_semantic_input_profile==='vc-r71-six-semantic-input/1'?'ready':'absent';})()",true)
	return str(ready)=="ready" and super.mount_web(false)
func _enabled()->bool:
	return scope() and (qa_native or (host!=null and str(host.six_semantic_input_profile)==SEMANTIC))
func _camera_key(view:Dictionary)->Array:
	return [view.logical_rect,view.position,view.basis,view.orthographic_size,view.keep_aspect,view.near,view.far]
func snapshot(force_art:bool=false)->Dictionary:
	var p:=super.snapshot(force_art)
	if not p.get("active",false) or not _enabled():
		semantic_frames.clear();semantic_session=0;return p
	if p.session!=semantic_session:semantic_frames.clear();semantic_session=p.session
	p["six_semantic_input"]={"schema":SEMANTIC,"select_actor":true,"ground_move":true}
	# Only current public projection already supplied by native. Keep 6
	# bounded source frames, NOT historical hidden positions/model state.
	semantic_frames.append({"session":p.session,"sequence":p.sequence,"tick":p.tick,"wall_ms":Time.get_ticks_msec(),"view":p.view.duplicate(true),"actors":p.actors.duplicate(true),"sites":p.sites.duplicate(true),"keeps":p.keeps.duplicate(true),"stocks":p.stocks.duplicate(true),"flags":p.flags.duplicate(true),"selected":p.hud.selected.duplicate(),"facility":p.hud.facility,"pending":p.hud.pending,"rally":p.hud.rally,"input":p.input_allowed,"exclusions":p.hud.world_input_exclusions.duplicate(true),"current":v().sight_now.duplicate()})
	while semantic_frames.size()>6:semantic_frames.pop_front()
	return p
func _same_numbers(a:Variant,b:Variant)->bool:
	if a is Array and b is Array:
		if a.size()!=b.size():return false
		for i:int in a.size():
			if not _same_numbers(a[i],b[i]):return false
		return true
	return _number(a) and _number(b) and absf(float(a)-float(b))<=0.00002
func _keys_exact(d:Dictionary,k:Array)->bool:return d.size()==k.size() and k.all(func(x):return d.has(x))
func _arr_ids(value:Variant)->bool:
	if not value is Array or value.size()>96:return false
	var prior:=0
	for id:Variant in value:
		if not _integer(id) or int(id)<=prior:return false
		prior=int(id)
	return true
func _selected_actual(g)->Array:
	var ids:Array=g.picked_units().duplicate();ids.sort()
	return ids
func _vec(a:Array)->Vector3:return Vector3(float(a[0]),float(a[1]),float(a[2]))
func _span(view:Dictionary)->Vector2:
	var r:Array=view.logical_rect
	var hh:float=float(view.orthographic_size) if int(view.keep_aspect)==1 else float(view.orthographic_size)/(float(r[2])/float(r[3]))
	return Vector2(hh*float(r[2])/float(r[3]),hh)
func _project(view:Dictionary,p:Vector3)->Vector2:
	# Exact native packet orthographic basis and logical viewport (same
	# projection used by Three), not a second raw viewport event.
	var r:Array=view.logical_rect;var s:=_span(view);var d:=p-_vec(view.position)
	return Vector2(float(r[0])+float(r[2])*(.5+_vec(view.basis[0]).dot(d)/s.x),float(r[1])+float(r[3])*(.5-_vec(view.basis[1]).dot(d)/s.y))
func _ground(view:Dictionary,p:Vector2)->Vector3:
	var r:Array=view.logical_rect;var s:=_span(view)
	var a:float=((p.x-float(r[0]))/float(r[2])-.5)*s.x
	var b:float=(.5-(p.y-float(r[1]))/float(r[3]))*s.y
	var o:=_vec(view.position)+a*_vec(view.basis[0])+b*_vec(view.basis[1]);var axis:=_vec(view.basis[2])
	if absf(axis.y)<0.000001:return Vector3.INF
	var t:float=o.y/axis.y
	if not is_finite(t) or t<float(view.near) or t>float(view.far):return Vector3.INF
	return o-t*axis
func _blocked(exclusions:Array,at:Vector2)->bool:
	for r:Array in exclusions:
		if Rect2(r[0],r[1],r[2],r[3]).grow(2).has_point(at):return true
	return false
func _native_cell(g,raw:Variant)->bool:
	return _xy(raw) and _integer(raw[0]) and _integer(raw[1]) and g.sim.map.distance(Vector2i(int(raw[0]),int(raw[1])))<g.sim.map.radius
func _current_cell(g,s:Dictionary,c:Vector2i)->bool:
	if g.sim.map.distance(c)>=g.sim.map.radius:return false
	var i:int=g.sim.map.index(c)
	return i>=0 and i<s.current.size() and s.current[i]>0 and _visible(g,c)
func _static_near(g,s:Dictionary,at:Vector2)->bool:
	# Conservative native source exclusion; don't turn a competing roof,
	# keep, stock or flag intent into a semantic move or selection.
	for kind:String in ["sites","keeps","stocks","flags"]:
		for row:Dictionary in s[kind]:
			if kind=="keeps" and not row.alive:continue
			if kind=="stocks" and row.left<=0:continue
			if _project(s.view,_vec(row.world)).distance_to(at)<=85.:return true
			if kind=="sites":
				for c:Array in row.footprint:
					if _project(s.view,g.where(Vector2i(c[0],c[1]))).distance_to(at)<=50.:return true
	return false
func _current_context_clear(g,ground:Vector3,cell:Vector2i,at:Vector2)->bool:
	# Existing native hit/footprint helpers remain authoritative. No direct
	# move bypasses an existing contextual building/keep/attack/claim.
	var ray:Vector3=-g.camera.global_transform.basis.z
	if g.facility_at(ground,ray)>=0 or g.stronghold_at(cell,ground,ray)>=0 or g.hostile_tower_at(ground,ray)>=0:return false
	if g.sim.hall_combat_active() and g.hostile_hall_at(ground,ray)>=0:return false
	for pile:Dictionary in g.sim.stock:
		if _visible(g,pile.pos) and pile.left>0 and g.sim.map.distance(cell-pile.pos)<3:return false
	for flag:Dictionary in g.sim.outposts:
		if _visible(g,flag.pos) and g.sim.map.distance(cell-flag.pos)<=2:return false
	return true
func _scope_clear(g)->bool:
	return input_allowed() and g.pending.is_empty() and not g.rally_mode and g.construction_retreat_actor<0 and g.selected_facility<0 and g.selected_resource<0
func _reject(reason:String,id:int)->Dictionary:return _reply(false,"semantic_"+reason,id)
func dispatch(raw:String)->Dictionary:
	# Ordinary exact R46 contextual paths continue using inherited protocol
	# and request ID fence. Unknown/old semantic envelopes are not aliases.
	if raw.length()>MAX_REQUEST:return super.dispatch(raw)
	var q:Variant=JSON.parse_string(raw)
	if not q is Dictionary or q.get("schema")!=SEMANTIC:return super.dispatch(raw)
	if disposed or busy or applying or not _enabled() or not _integer(q.get("request_id")) or not _integer(q.get("session")):return _reject("not_live",0)
	var id:int=int(q.request_id)
	if int(q.session)!=session() or id<=last_request_id:return _reject("stale_session_or_request",id)
	last_request_id=id
	var g=v()
	if not _scope_clear(g):return _reject("context_not_clear",id)
	var common:Array=["schema","type","session","request_id","sequence","tick","at","camera","selected"]
	var kind:Variant=q.get("type")
	if kind=="select_actor":common.append_array(["actor_id","actor_cell","actor_world"])
	elif kind=="ground_move":common.append("cell")
	else:return _reject("unknown_type",id)
	if not _keys_exact(q,common) or not _integer(q.sequence) or not _integer(q.tick) or not _xy(q.at) or not _arr_ids(q.selected):return _reject("schema",id)
	var old:Dictionary={}
	for frame:Dictionary in semantic_frames:
		if frame.session==q.session and frame.sequence==q.sequence and frame.tick==q.tick:old=frame;break
	var age:int=Time.get_ticks_msec()-int(old.get("wall_ms",-10000))
	if old.is_empty() or seq-int(q.sequence)>MAX_SEQUENCE_LAG or g.sim.ticks-int(q.tick)>MAX_TICK_LAG or g.sim.ticks<int(q.tick) or age<0 or age>MAX_FRAME_AGE_MS:return _reject("source_expired",id)
	if not old.input or not old.pending.is_empty() or old.rally or old.facility>=0:return _reject("source_context",id)
	if not _same_numbers(q.camera,_camera_key(old.view)) or not _same_numbers(q.camera,_camera_key(_projection(g))):return _reject("camera_changed",id)
	var previous:Array=old.selected.duplicate();previous.sort()
	if not _same_numbers(q.selected,previous) or not _same_numbers(q.selected,_selected_actual(g)):return _reject("selection_changed",id)
	var at:=Vector2(q.at[0],q.at[1])
	if not _world_point(g,at) or _blocked(old.exclusions,at) or _blocked(_world_input_exclusions(),at):return _reject("ui_exclusion",id)
	var ground:=_ground(old.view,at)
	if not ground.is_finite():return _reject("projection",id)
	var cell:Vector2i=g.cell_at(ground)
	if not _current_cell(g,old,cell) or not _current_context_clear(g,ground,cell,at) or _static_near(g,old,at):return _reject("current_ground_or_context",id)
	var selected_ids:Array=[]
	var ordered:Array=[]
	var target_cell:Variant=null
	if kind=="select_actor":
		if not _integer(q.actor_id) or not _native_cell(g,q.actor_cell) or not q.actor_world is Array or q.actor_world.size()!=3 or not q.actor_world.all(func(x):return _number(x)):return _reject("actor_fields",id)
		var actor_id:int=int(q.actor_id);var source:Dictionary={}
		var nearby:=0
		for row:Dictionary in old.actors:
			var distance:float=_project(old.view,_vec(row.world)+Vector3.UP*.52).distance_to(at)
			if distance<22.:nearby+=1
			if row.id==actor_id:source=row
		if source.is_empty() or source.seat!=g.seat or nearby!=1 or not _same_numbers(q.actor_cell,source.cell) or not _same_numbers(q.actor_world,source.world):return _reject("source_actor",id)
		var threshold:float=14. if previous.is_empty() else clampf(float(old.view.logical_rect[3])/float(old.view.orthographic_size)*.8,3.,8.)
		if _project(old.view,_vec(source.world)+Vector3.UP*.52).distance_to(at)>threshold:return _reject("actor_projection",id)
		var a:Dictionary=g.sim._actor(g.seat,actor_id)
		if a.is_empty() or not g.units.has(actor_id) or not _visible(g,a.pos):return _reject("actor_not_current_owned",id)
		var model:Node3D=g.units[actor_id]
		if not is_instance_valid(model) or not model.is_visible_in_tree() or g.camera.is_position_behind(model.global_position+Vector3.UP*.52) or not _inside(g,_project(old.view,model.global_position+Vector3.UP*.52)):return _reject("actor_offscreen",id)
		var prior_cell:=Vector2i(q.actor_cell[0],q.actor_cell[1])
		if g.sim.map.distance(a.pos-prior_cell)>1 or model.global_position.distance_to(_vec(source.world))>MAX_WORLD_DRIFT:return _reject("actor_pose_changed",id)
		for other:Dictionary in g.sim.people.values():
			if other.id==actor_id or other.hp<=0. or not _visible(g,other.pos) or not g.units.has(other.id):continue
			var rival:Node3D=g.units[other.id]
			if is_instance_valid(rival) and rival.is_visible_in_tree() and _project(old.view,rival.global_position+Vector3.UP*.52).distance_to(at)<22.:return _reject("actor_now_ambiguous",id)
		# Same actual native direct-pick side effects, no model mutation.
		applying=true
		g.depot_abandon_confirm=false
		g.clear_resource_inspection()
		if g.placement_ui_active():g.placement_ui_feedback.clear()
		g.selected_facility=-1;g.selected=actor_id;g.selected_group.clear()
		g.status="已選取 %s #%d"%[g.unit_name(a.kind),actor_id]
		g.compact_grid_after_selection()
		selected_ids=[actor_id]
	else:
		if not _native_cell(g,q.cell) or cell!=Vector2i(q.cell[0],q.cell[1]) or previous.is_empty() or not g.sim._free(cell):return _reject("ground_not_exact_free",id)
		# A current competing actor within the original native hit zone may
		# not be converted into an explicit movement command.
		for row:Dictionary in old.actors:
			if _project(old.view,_vec(row.world)+Vector3.UP*.52).distance_to(at)<22.:return _reject("ground_actor_context",id)
		for a:Dictionary in g.sim.people.values():
			if a.hp<=0. or not _visible(g,a.pos) or not g.units.has(a.id):continue
			var model:Node3D=g.units[a.id]
			if is_instance_valid(model) and model.is_visible_in_tree() and _project(old.view,model.global_position+Vector3.UP*.52).distance_to(at)<22.:return _reject("ground_current_actor_context",id)
		var before:Dictionary={}
		for selected_id:int in previous:
			var a:Dictionary=g.sim._actor(g.seat,selected_id)
			if a.is_empty() or not _visible(g,a.pos) or not g.units.has(selected_id) or a.cargo>0 or a.mode=="build":return _reject("ground_actor_unavailable",id)
			before[selected_id]=[a.mode,a.goal,a.path.duplicate(),a.cursor,a.pace]
		applying=true
		var moved:bool=g.group_move(cell)
		if not moved:applying=false;return _reject("ground_native_order_refused",id)
		for selected_id:int in previous:
			var a:Dictionary=g.sim._actor(g.seat,selected_id)
			if a.is_empty() or a.mode!="move":continue
			var actual_goal:bool=a.goal==cell if previous.size()==1 else g.sim.map.distance(a.goal-cell)<=3
			var changed:bool=[a.mode,a.goal,a.path,a.cursor,a.pace]!=before[selected_id]
			# Single native accepted move is exact success; group command may
			# partially accept, count only explicitly changed matching orders.
			if actual_goal and (previous.size()==1 or changed):ordered.append(selected_id)
		if ordered.is_empty():applying=false;return _reject("ground_no_observed_native_order",id)
		g.depot_abandon_confirm=false;g.clear_resource_inspection()
		if g.placement_ui_active():g.placement_ui_feedback.clear()
		g.status="已落移動指令。";g.show_order_feedback("move",cell);g.compact_grid_after_order()
		selected_ids=previous;target_cell=q.cell
	if scope() and not g.pocket_busy:g.refresh(0.0)
	applying=false
	var reply:=_reply(true,"semantic_native_"+String(kind),id)
	var actual:Array=reply.snapshot.hud.selected if reply.snapshot.get("active",false) else []
	actual.sort()
	if actual!=selected_ids:
		reply.accepted=false;reply.reason="semantic_selection_postcondition";return reply
	reply["semantic_input"]={"schema":SEMANTIC,"type":kind,"source_sequence":int(q.sequence),"source_tick":int(q.tick),"actual_selected":actual,"actual_ordered":ordered,"cell":target_cell}
	return reply
func dispose():
	semantic_frames.clear();semantic_session=0
	super.dispose()
