extends "res://frontier_r46_parallel_render_bridge.gd"
## Exact current six-player semantic input protocol. The R46 raw transport,
## native simulation, contextual stock/attack/build/lifecycle remain intact.
## New host profile + new exported pack required; no old protocol alias.
const SEMANTIC="vc-r73-six-semantic-context/1"
const ContextStock=preload("res://frontier_satellite_field_art.gd")
const MAX_BOX_ACTORS:=32
const MAX_FRAME_AGE_MS:=750
const MAX_SEQUENCE_LAG:=4
const MAX_TICK_LAG:=4
const MAX_WORLD_DRIFT:=1.0
var semantic_frames:Array=[]
var semantic_session:=0

func mount_web(_pre_camera:bool=false)->bool:
	if not OS.has_feature("web"):return false
	var ready:Variant=JavaScriptBridge.eval("(function(){var h=window.ValleyCrownRenderBridge;return h&&h.six_semantic_input_profile==='vc-r73-six-semantic-context/1'?'ready':'absent';})()",true)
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
	p["six_semantic_input"]={"schema":SEMANTIC,"select_actor":true,"ground_move":true,"box_select":true,"attack_actor":true,"gather_stock":true}
	# Only current public projection already supplied by native. Keep 6
	# bounded source frames, NOT historical hidden positions/model state.
	semantic_frames.append({"session":p.session,"sequence":p.sequence,"tick":p.tick,"wall_ms":Time.get_ticks_msec(),"view":p.view.duplicate(true),"actors":p.actors.duplicate(true),"sites":p.sites.duplicate(true),"keeps":p.keeps.duplicate(true),"stocks":p.stocks.duplicate(true),"flags":p.flags.duplicate(true),"selected":p.hud.selected.duplicate(),"facility":p.hud.facility,"pending":p.hud.pending,"rally":p.hud.rally,"input":p.input_allowed,"exclusions":p.hud.world_input_exclusions.duplicate(true),"current":v().sight_now.duplicate(),"stock_masks":p.stock_art_current.rows.duplicate(true)+p.nonwood_stock_art_current.rows.duplicate(true)})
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
	elif kind=="box_select":common.append_array(["box_start","actor_ids","actor_rows"])
	elif kind=="attack_actor":common.append_array(["target_id","target_cell","target_world"])
	elif kind=="gather_stock":common.append_array(["target_id","target_cell","target_world","material","cell"])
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
	if kind in ["box_select","attack_actor","gather_stock"]:return _context_dispatch(g,old,q,previous,at,id)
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
		for other:Dictionary in g.sim.r435_exposed_people():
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
		for a:Dictionary in g.sim.r435_exposed_people():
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
		# Exact six formation slots may span beyond the legacy radius-three
		# dispatch. Check each synchronous native assigned goal, not a
		# broader tolerance or client-supplied approximation.
		var exact_formation:bool=g.has_method("r345_formation_current_at") and g.r345_formation_current_at(cell)
		for selected_id:int in previous:
			var a:Dictionary=g.sim._actor(g.seat,selected_id)
			if a.is_empty() or a.mode!="move":continue
			var actual_goal:bool=a.goal==cell if previous.size()==1 else g.sim.map.distance(a.goal-cell)<=3
			if exact_formation:
				var expected:Variant=g.r345_formation_expected_goal(selected_id,cell)
				actual_goal=expected is Vector2i and a.goal==expected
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
	reply["semantic_input"]={"schema":SEMANTIC,"type":kind,"source_sequence":int(q.sequence),"source_tick":int(q.tick),"actual_selected":actual,"actual_ordered":ordered,"cell":target_cell,"target_id":null,"material":null,"actual_orders":[]}
	return reply
func dispose():
	semantic_frames.clear();semantic_session=0
	super.dispose()

# R73: bounded semantic box and contextual IDs. Existing native methods,
# original target priority, source and current visible projection all apply.
# No viewport event injection, direct HP/bank mutations, or retry.
func _source_row(frame:Dictionary,key:String,id:int)->Dictionary:
	for row:Dictionary in frame[key]:
		if int(row.id)==id:return row
	return {}
func _xyz(a:Variant)->bool:return a is Array and a.size()==3 and a.all(func(x):return _number(x))
func _own_pose(g,old:Dictionary,id:int,source:Dictionary)->Dictionary:
	if source.is_empty() or source.seat!=g.seat or not g.units.has(id):return {}
	var a:Dictionary=g.sim._actor(g.seat,id)
	if a.is_empty() or not _current_cell(g,old,Vector2i(source.cell[0],source.cell[1])) or not _visible(g,a.pos):return {}
	var model:Node3D=g.units[id]
	if not is_instance_valid(model) or not model.is_visible_in_tree() or g.camera.is_position_behind(model.global_position+Vector3.UP*.52):return {}
	if g.sim.map.distance(a.pos-Vector2i(source.cell[0],source.cell[1]))>1 or model.global_position.distance_to(_vec(source.world))>MAX_WORLD_DRIFT:return {}
	var point:Vector2=g.camera.unproject_position(model.global_position+Vector3.UP*.52)
	if not _inside(g,point) or _blocked(_world_input_exclusions(),point):return {}
	return a
func _neighbors_now(g,at:Vector2,radius:float)->Array:
	var ids:Array=[]
	for a:Dictionary in g.sim.r435_exposed_people():
		if a.hp<=0. or not _visible(g,a.pos) or not g.units.has(a.id):continue
		var m:Node3D=g.units[a.id]
		if not is_instance_valid(m) or not m.is_visible_in_tree() or g.camera.is_position_behind(m.global_position+Vector3.UP*.52):continue
		if g.camera.unproject_position(m.global_position+Vector3.UP*.52).distance_to(at)<radius:ids.append(a.id)
	return ids
func _box_hits_old(g,old:Dictionary,rect:Rect2)->Array:
	var hits:Array=[]
	for row:Dictionary in old.actors:
		if row.seat==g.seat and rect.has_point(_project(old.view,_vec(row.world)+Vector3.UP*.52)):hits.append(row.id)
	hits.sort();return hits
func _box_hits_now(g,old:Dictionary,rect:Rect2)->Array:
	var hits:Array=[]
	# Mirror select_rectangle's exact projected logical center and own live
	# geometry. If an otherwise selected native actor is not source-current,
	# reject entire action before calling the original native method.
	for a:Dictionary in g.sim.r435_exposed_people():
		if a.seat!=g.seat or a.hp<=0. or not g.units.has(a.id):continue
		var m:Node3D=g.units[a.id]
		if not is_instance_valid(m) or not m.visible:continue
		var point3:Vector3=m.position+Vector3.UP*.52
		if g.camera.is_position_behind(point3) or not rect.has_point(g.camera.unproject_position(point3)):continue
		if _own_pose(g,old,a.id,_source_row(old,"actors",a.id)).is_empty():return [-1]
		hits.append(a.id)
	hits.sort();return hits
func _box_action(g,old:Dictionary,q:Dictionary,at:Vector2,id:int)->Dictionary:
	if not _xy(q.box_start) or not _arr_ids(q.actor_ids) or q.actor_ids.is_empty() or q.actor_ids.size()>MAX_BOX_ACTORS or not q.actor_rows is Array or q.actor_rows.size()!=q.actor_ids.size():return _reject("box_fields",id)
	var start:=Vector2(q.box_start[0],q.box_start[1]);var rect:=Rect2(start,at-start).abs()
	if rect.size.x<8. or rect.size.y<8. or start.distance_to(at)<12. or not _world_point(g,start) or _blocked(old.exclusions,start) or _blocked(_world_input_exclusions(),start):return _reject("box_extent",id)
	for r:Array in old.exclusions+_world_input_exclusions():
		if rect.intersects(Rect2(r[0],r[1],r[2],r[3]).grow(2.)):return _reject("box_ui_overlap",id)
	for p:Vector2 in [start,at]:
		var ground:=_ground(old.view,p)
		if not ground.is_finite() or not _current_cell(g,old,g.cell_at(ground)):return _reject("box_unknown_endpoint",id)
	var prior:Array=_box_hits_old(g,old,rect);var now:Array=_box_hits_now(g,old,rect)
	var wanted:Array=q.actor_ids.map(func(x):return int(x))
	if prior!=wanted or now!=prior:return _reject("box_members_changed",id)
	for i:int in q.actor_ids.size():
		var row:Variant=q.actor_rows[i]
		if not row is Dictionary or not _keys_exact(row,["id","cell","world"]) or not _integer(row.id) or int(row.id)!=int(q.actor_ids[i]) or not _native_cell(g,row.cell) or not _xyz(row.world):return _reject("box_actor_fields",id)
		var source:=_source_row(old,"actors",int(row.id))
		if source.is_empty() or not _same_numbers(row.cell,source.cell) or not _same_numbers(row.world,source.world):return _reject("box_source_pose",id)
	applying=true
	g.select_rectangle(rect)
	applying=false
	if _selected_actual(g)!=prior:return _reject("box_native_postcondition",id)
	return _context_reply(g,q,prior,[],null,null,null,[],id)

func _selected_for_context(g,old:Dictionary,selected:Array,workers:bool)->Array:
	if selected.is_empty() or selected.size()>MAX_BOX_ACTORS:return []
	for aid:int in selected:
		var a:=_own_pose(g,old,aid,_source_row(old,"actors",aid))
		if a.is_empty() or (a.kind=="worker")!=workers or a.cargo>0 or a.mode in ["build","depot_build","repair"]:return []
	return selected

func _target_fields(g,q:Dictionary)->bool:
	return _integer(q.target_id) and _native_cell(g,q.target_cell) and _xyz(q.target_world)
func _actor_attack(g,old:Dictionary,q:Dictionary,previous:Array,at:Vector2,id:int)->Dictionary:
	if not _target_fields(g,q) or _selected_for_context(g,old,previous,false).is_empty():return _reject("attack_fields_or_selection",id)
	var target_id:int=int(q.target_id);var source:=_source_row(old,"actors",target_id)
	if source.is_empty() or g.sim.allied(g.seat,int(source.seat)) or not _same_numbers(q.target_cell,source.cell) or not _same_numbers(q.target_world,source.world):return _reject("attack_source_target",id)
	var strict:=minf(6.,clampf(float(old.view.logical_rect[3])/float(old.view.orthographic_size)*.8,3.,8.))
	if _project(old.view,_vec(source.world)+Vector3.UP*.52).distance_to(at)>strict or _static_near(g,old,at):return _reject("attack_projection_or_static",id)
	var near:Array=[]
	for row:Dictionary in old.actors:
		if _project(old.view,_vec(row.world)+Vector3.UP*.52).distance_to(at)<22.:near.append(row.id)
	if near!=[target_id] or _neighbors_now(g,at,22.)!=[target_id]:return _reject("attack_target_ambiguous",id)
	var t:Dictionary=g.sim._target("unit",target_id)
	if t.is_empty() or t.data.hp<=0. or g.sim.allied(g.seat,t.owner) or t.owner!=source.seat or not _current_cell(g,old,Vector2i(source.cell[0],source.cell[1])) or not _visible(g,t.pos) or not g.units.has(target_id):return _reject("attack_target_not_current_enemy",id)
	var model:Node3D=g.units[target_id]
	if not is_instance_valid(model) or not model.is_visible_in_tree() or g.camera.is_position_behind(model.global_position+Vector3.UP*.52) or model.global_position.distance_to(_vec(source.world))>MAX_WORLD_DRIFT or g.sim.map.distance(t.pos-Vector2i(q.target_cell[0],q.target_cell[1]))>1 or g.camera.unproject_position(model.global_position+Vector3.UP*.52).distance_to(at)>strict:return _reject("attack_target_pose_changed",id)
	var ground:=_ground(old.view,at)
	if not ground.is_finite():return _reject("attack_ground",id)
	var cell:Vector2i=g.cell_at(ground)
	if not _current_cell(g,old,cell) or not _current_context_clear(g,ground,cell,at):return _reject("attack_context_changed",id)
	# Attack method only authentic military; already active same-target
	# orders aren't used as fake successful evidence of a new order.
	for aid:int in previous:
		var a:Dictionary=g.sim._actor(g.seat,aid)
		if a.mode=="attack" and a.attack.get("kind")=="unit" and a.attack.get("id")==target_id:return _reject("attack_already_ordered",id)
	applying=true
	var moved:bool=g.group_attack("unit",target_id)
	applying=false
	if not moved:return _reject("attack_native_refused",id)
	var ordered:Array=[];var observed:Array=[]
	for aid:int in previous:
		var a:Dictionary=g.sim._actor(g.seat,aid)
		if not a.is_empty() and a.mode=="attack" and a.attack=={"kind":"unit","id":target_id}:
			ordered.append(aid);observed.append({"actor_id":aid,"mode":"attack","target_id":target_id,"target_kind":"unit"})
	if ordered.is_empty():return _reject("attack_no_observed_order",id)
	g.status="部隊已出發迎敵。";g.compact_grid_after_order()
	return _context_reply(g,q,previous,ordered,q.target_cell,target_id,null,observed,id)

func _other_static_near(g,old:Dictionary,at:Vector2,target_id:int)->bool:
	for kind:String in ["sites","keeps","stocks","flags"]:
		for row:Dictionary in old[kind]:
			if kind=="stocks" and (row.id==target_id or row.left<=0):continue
			if kind=="keeps" and not row.alive:continue
			if _project(old.view,_vec(row.world)).distance_to(at)<=85.:return true
			if kind=="sites":
				for c:Array in row.footprint:
					if _project(old.view,g.where(Vector2i(c[0],c[1]))).distance_to(at)<=50.:return true
	return false
func _raw_stock(g,s:Dictionary)->bool:
	return not s.is_empty() and s.owner==g.seat and s.left>0 and s.kind in [0,1,2] and not s.has("farm_site") and not s.has("woodlot_site") and not ContextStock.is_field(g,s.id)
func _stock_gather(g,old:Dictionary,q:Dictionary,previous:Array,at:Vector2,id:int)->Dictionary:
	if not _target_fields(g,q) or not _integer(q.material) or int(q.material) not in [0,1,2] or not _native_cell(g,q.cell) or _selected_for_context(g,old,previous,true).is_empty():return _reject("gather_fields_or_selection",id)
	var target_id:int=int(q.target_id);var source:=_source_row(old,"stocks",target_id)
	if source.is_empty() or source.owner!=g.seat or source.left<=0 or source.kind!=q.material or not _same_numbers(q.target_cell,source.cell) or not _same_numbers(q.target_world,source.world) or target_id<0 or target_id>=g.sim.stock.size():return _reject("gather_source_target",id)
	var pile:Dictionary=g.sim.stock[target_id]
	if not _raw_stock(g,pile) or pile.id!=target_id or pile.kind!=q.material or pile.pos!=Vector2i(q.target_cell[0],q.target_cell[1]) or not _current_cell(g,old,pile.pos) or not _same_numbers(q.target_world,_vec3(g.where(pile.pos))):return _reject("gather_target_not_current_owned",id)
	var ground:=_ground(old.view,at)
	if not ground.is_finite():return _reject("gather_ground",id)
	var cell:Vector2i=g.cell_at(ground)
	if cell!=Vector2i(q.cell[0],q.cell[1]) or not _current_cell(g,old,cell) or _other_static_near(g,old,at,target_id):return _reject("gather_context_static",id)
	var mask:Dictionary={}
	for row:Dictionary in old.stock_masks:
		if row.id==target_id:mask=row;break
	if mask.is_empty() or mask.kind!=source.kind or mask.owner!=source.owner or mask.left!=source.left or mask.cell!=source.cell or not _same_numbers(mask.world,source.world) or [cell.x,cell.y] not in mask.cells:return _reject("gather_source_mask",id)
	var actual:Variant=g.sim.map.stock_mask.get(pile.pos,[])
	if not actual is Array or actual.size()!=mask.cells.size() or actual.is_empty() or cell not in actual:return _reject("gather_actual_mask",id)
	for c:Vector2i in actual:
		if [c.x,c.y] not in mask.cells or not _current_cell(g,old,c):return _reject("gather_mask_visibility",id)
	var ray:Vector3=-g.camera.global_transform.basis.z
	if g.facility_at(ground,ray)>=0 or g.stronghold_at(cell,ground,ray)>=0 or g.hostile_tower_at(ground,ray)>=0 or (g.sim.hall_combat_active() and g.hostile_hall_at(ground,ray)>=0) or ContextStock.pick(g,cell)>=0:return _reject("gather_native_context_competes",id)
	var strict:=clampf(float(old.view.logical_rect[3])/float(old.view.orthographic_size)*.8,3.,8.)+2.
	for row:Dictionary in old.actors:
		var d:float=_project(old.view,_vec(row.world)+Vector3.UP*.52).distance_to(at)
		if d<22. and (row.seat!=g.seat or d<=strict):return _reject("gather_source_actor_context",id)
	for aid:int in _neighbors_now(g,at,22.):
		var a:Dictionary=g.sim.people[aid];var m:Node3D=g.units[aid]
		if a.seat!=g.seat or g.camera.unproject_position(m.global_position+Vector3.UP*.52).distance_to(at)<=strict:return _reject("gather_current_actor_context",id)
	var dist:int=g.sim.map.distance(cell-pile.pos)
	if dist>=3:return _reject("gather_native_range",id)
	# Native nearest raw stock search (ties reject), never select a different
	# stock if rendering/source changed. Hidden competing identity not exposed.
	for row:Dictionary in old.stocks:
		if row.id!=target_id and row.owner==g.seat and row.left>0 and g.sim.map.distance(cell-Vector2i(row.cell[0],row.cell[1]))<=dist:return _reject("gather_source_nearest",id)
	for other:Dictionary in g.sim.stock:
		if other.id==target_id or other.owner!=g.seat or other.left<=0 or ContextStock.is_field(g,other.id):continue
		if ((other.source>=0 or other.has("farm_site") or other.has("woodlot_site")) and not g.visible_now(other.pos)):continue
		if g.sim.map.distance(cell-other.pos)<=dist:return _reject("gather_current_nearest",id)
	var ordered:Array=[];var observed:Array=[]
	applying=true
	for aid:int in previous:
		if g.player_gather(aid,target_id):
			var a:Dictionary=g.sim._actor(g.seat,aid,true)
			if not a.is_empty() and a.mode=="gather" and a.job==target_id:
				ordered.append(aid);observed.append({"actor_id":aid,"mode":"gather","target_id":target_id,"target_kind":"stock","material":int(q.material)})
	applying=false
	if ordered.is_empty():return _reject("gather_native_refused_or_no_observed_order",id)
	g.status="村民已出發採集%s。"%["糧食","木材","鐵礦"][int(q.material)];g.compact_grid_after_order()
	return _context_reply(g,q,previous,ordered,q.cell,target_id,int(q.material),observed,id)

func _context_dispatch(g,old:Dictionary,q:Dictionary,previous:Array,at:Vector2,id:int)->Dictionary:
	match q.type:
		"box_select":return _box_action(g,old,q,at,id)
		"attack_actor":return _actor_attack(g,old,q,previous,at,id)
		"gather_stock":return _stock_gather(g,old,q,previous,at,id)
	return _reject("unknown_context_type",id)

func _context_reply(g,q:Dictionary,selected:Array,ordered:Array,cell:Variant,target_id:Variant,material:Variant,observed:Array,id:int)->Dictionary:
	applying=true
	if scope() and not g.pocket_busy:g.refresh(0.0)
	applying=false
	var reply:=_reply(true,"semantic_native_"+String(q.type),id)
	var actual:Array=reply.snapshot.hud.selected if reply.snapshot.get("active",false) else []
	actual.sort()
	if actual!=selected:
		reply.accepted=false;reply.reason="semantic_selection_postcondition";return reply
	for order:Dictionary in observed:
		var a:Dictionary=g.sim._actor(g.seat,order.actor_id)
		if a.is_empty() or a.mode!=order.mode or (order.mode=="attack" and a.attack!={"kind":"unit","id":order.target_id}) or (order.mode=="gather" and a.job!=order.target_id):
			reply.accepted=false;reply.reason="semantic_context_order_postcondition";return reply
	reply["semantic_input"]={"schema":SEMANTIC,"type":q.type,"source_sequence":int(q.sequence),"source_tick":int(q.tick),"actual_selected":actual,"actual_ordered":ordered,"cell":cell,"target_id":target_id,"material":material,"actual_orders":observed}
	return reply
