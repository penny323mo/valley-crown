extends Node
## Current exact four-seat native command GUI observation. Never sends,
## consumes, replays or repairs input; no new command/pressed connection.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
var owner_ref:WeakRef
var model_id:String=""
var buttons:Dictionary={}
var rows:Array=[]
var tracked:Dictionary={}
var serial:int=0
var layout_press:Dictionary={}
var scope_skipped_raw:int=0
var raw_root_events:int=0
func mount(v):
	owner_ref=weakref(v)
	name="R123NativeCommandTrace"
	v.add_child(self)
	set_process_input(false)
func owner_view():
	return owner_ref.get_ref() if owner_ref!=null else null
func active(v)->bool:
	return is_instance_valid(v) and Scope.active_view(v) and not v.match_paused and not v.orientation_suspended and not v.match_menu_open()
func sync(v):
	if not active(v):return
	var id:=str(v.sim.get_instance_id())
	if id!=model_id:
		model_id=id;buttons.clear();rows.clear();tracked.clear();serial=0;layout_press.clear();scope_skipped_raw=0;raw_root_events=0
	if v.ordinary_build_buttons.size()!=2:return
	for i:int in 2:
		var action:String="barracks" if i==0 else "stable"
		var button:Button=v.ordinary_build_buttons[i]
		if not is_instance_valid(button) or not button.is_inside_tree():continue
		if buttons.has(action) and is_same(buttons[action].get_ref(),button):continue
		buttons[action]=weakref(button)
		# Observe actual native GUI and BaseButton state, while original pressed
		# connection remains exactly untouched.
		button.gui_input.connect(_gui_event.bind(action,button))
		button.button_down.connect(_button_phase.bind("button_down",action,button))
		button.button_up.connect(_button_phase.bind("button_up",action,button))
func _button(v,action:String)->Button:
	if not buttons.has(action):return null
	var b=buttons[action].get_ref()
	return b if is_instance_valid(b) else null
func _rect(r:Rect2)->Array:return [r.position.x,r.position.y,r.size.x,r.size.y]
func _button_state(v,b:Button)->Dictionary:
	if not is_instance_valid(b):return {}
	return {"instance":str(b.get_instance_id()),"parent":str(b.get_parent().name) if is_instance_valid(b.get_parent()) else "", "visible":b.is_visible_in_tree(),"disabled":b.disabled,"mouse_filter":int(b.mouse_filter),"action_mode":int(b.action_mode),"pressed_connections":b.pressed.get_connections().size(),"actual_rect":_rect(b.get_global_rect()),"actual_clip":_rect(v.r97_art_control_clip(b))}
func _snapshot(v)->Dictionary:
	return {"tick":v.sim.ticks,"model_instance":str(v.sim.get_instance_id()),"pending":str(v.pending),"selected":v.picked_units().duplicate(),"status":str(v.status),"deck_category":str(v.deck_category),"deck_want_open":v.compact_grid_want_open,"actual_target_reparented":is_instance_valid(v.compact_grid_target_button),"bank":v.sim.bank(v.seat),"site_count":v.sim.sites.size()}
func _write(v,phase:String,extra:Dictionary):
	if not active(v):return
	serial+=1
	var r:=_snapshot(v);r.merge(extra,true);r["phase"]=phase;r["serial"]=serial;r["native_ms"]=Time.get_ticks_msec()
	rows.append(r)
	while rows.size()>32:rows.pop_front()
func _event(e:InputEvent)->Dictionary:
	if e is InputEventScreenTouch:return {"event":"screen_touch","index":e.index,"pressed":e.pressed,"canceled":e.canceled,"device":e.device,"position":[e.position.x,e.position.y]}
	if e is InputEventMouseButton and e.button_index==MOUSE_BUTTON_LEFT:return {"event":"mouse_left","index":0,"pressed":e.pressed,"device":e.device,"position":[e.position.x,e.position.y]}
	return {}
func _control_state(c:Control)->Dictionary:
	if not is_instance_valid(c):return {}
	var layer:Variant=null
	var node:Node=c
	while is_instance_valid(node):
		if node is CanvasLayer:layer=(node as CanvasLayer).layer;break
		node=node.get_parent()
	return {"instance":str(c.get_instance_id()),"name":String(c.name),"path":str(c.get_path()) if c.is_inside_tree() else "","rect":_rect(c.get_global_rect()),"mouse_filter":int(c.mouse_filter),"clip_contents":c.clip_contents,"visible":c.is_visible_in_tree(),"z_index":c.z_index,"actual_ancestor_canvas_layer":layer}
func _ancestors(b:Button)->Array:
	var out:Array=[]
	var node:Node=b
	while is_instance_valid(node) and out.size()<12:
		if node is Control:out.append(_control_state(node))
		node=node.get_parent()
	return out
func _relevant_controls(v,pos:Vector2)->Array:
	var out:Array=[]
	# Current exact native control candidates, not an invented hit-test order.
	# Includes sibling overlapping blockers even when their clip misses a tile.
	for node:Node in v.find_children("*","Control",true,false):
		var c:=node as Control
		if out.size()>=24:break
		if c.is_visible_in_tree() and c.mouse_filter!=Control.MOUSE_FILTER_IGNORE and c.get_global_rect().has_point(pos):
			out.append(_control_state(c))
	return out
# This is a presentation-only hold, not a command latch. It cannot
# synthesize or restore a GUI press. Release/cancel, new context/selection,
# hidden/disabled/moved control, timeout/rotation all end the hold.
func layout_held(v)->bool:
	if layout_press.is_empty():return false
	if not active(v) or Time.get_ticks_msec()-int(layout_press.ms)>8000 or str(v.sim.get_instance_id())!=layout_press.model or v.picked_units()!=layout_press.selected or str(v.pending)!=layout_press.pending or str(v.deck_category)!=layout_press.category or not v.compact_grid_want_open:
		layout_press.clear();return false
	var b:=_button(v,layout_press.action)
	if not is_instance_valid(b) or str(b.get_instance_id())!=layout_press.button or not b.is_visible_in_tree() or b.disabled or str(b.get_parent().get_instance_id())!=layout_press.parent or not v.r97_art_control_clip(b).has_point(layout_press.point):
		layout_press.clear();return false
	return true
func raw_root_input(v,e:InputEvent):
	var event:=_event(e)
	if event.is_empty():return
	if not active(v):
		if is_instance_valid(v) and v.sim!=null and str(v.sim.get_instance_id())==model_id:
			scope_skipped_raw+=1;layout_press.clear()
		return
	sync(v)
	raw_root_events+=1
	var pos:=Vector2(event.position[0],event.position[1])
	var hits:Array=[]
	var current:Array=[]
	for action:String in buttons:
		var b:=_button(v,action)
		if not is_instance_valid(b):continue
		var row:Dictionary={"action":action,"button":_button_state(v,b),"actual_input_connections":b.gui_input.get_connections().size(),"actual_button_down_connections":b.button_down.get_connections().size(),"actual_button_up_connections":b.button_up.get_connections().size(),"actual_button_is_pressed":b.is_pressed(),"ancestor_chain":_ancestors(b)}
		current.append(row)
		if b.is_visible_in_tree() and v.r97_art_control_clip(b).has_point(pos):hits.append(row)
	var key:String=event.event+":"+str(event.index)+":"+str(event.device)
	if event.pressed and event.event=="screen_touch" and not layout_press.is_empty():
		for seen_key:String in layout_press.events:
			if seen_key.begins_with("screen_touch:") and seen_key!=key:layout_press.clear();break
	if event.pressed and hits.size()==1 and not event.get("canceled",false):
		var row:Dictionary=hits[0]
		var b:=_button(v,row.action)
		if is_instance_valid(b) and not b.disabled and b.mouse_filter==Control.MOUSE_FILTER_STOP and v.pending.is_empty() and v.compact_grid_want_open:
			if not layout_held(v):
				layout_press={"model":model_id,"action":row.action,"button":str(b.get_instance_id()),"parent":str(b.get_parent().get_instance_id()),"selected":v.picked_units().duplicate(),"pending":str(v.pending),"category":str(v.deck_category),"point":pos,"ms":Time.get_ticks_msec(),"events":{}}
			if layout_press.get("button","")==str(b.get_instance_id()):layout_press.events[key]=true
	elif not event.pressed or event.get("canceled",false):
		if not layout_press.is_empty() and layout_press.events.has(key):
			layout_press.events.erase(key)
			if layout_press.events.is_empty():layout_press.clear()
	var hover:Control=v.get_viewport().gui_get_hovered_control()
	# Do not filter events outside expected command rectangles; those were
	# exactly the missing evidence at R131. The root actual input is passive.
	_write(v,"raw_native_input",{"event":event,"actual_command_hit_rects":hits,"actual_current_command_controls":current,"actual_root_input_observed":true,"actual_layout_hold_before_gui":layout_held(v),"actual_root_can_process":v.can_process(),"actual_root_process_input":v.is_processing_input(),"actual_command_button_count":v.ordinary_build_buttons.size(),"actual_unordered_controls_at_point":_relevant_controls(v,pos),"hovered_before_gui_dispatch":_control_state(hover)})
func _gui_event(e:InputEvent,action:String,b:Button):
	var v=owner_view()
	if not active(v):return
	var event:=_event(e)
	if event.is_empty():return
	_write(v,"actual_button_gui_input",{"event":event,"action":action,"button":_button_state(v,b)})
func _button_phase(phase:String,action:String,b:Button):
	var v=owner_view()
	if active(v):_write(v,phase,{"action":action,"button":_button_state(v,b)})
func before_command(v,action:String)->Dictionary:
	if not active(v) or action not in ["barracks","stable"]:return {}
	sync(v)
	var before:=_snapshot(v)
	_write(v,"actual_command_enter",{"action":action,"button":_button_state(v,_button(v,action))})
	return before
func after_command(v,action:String,before:Dictionary):
	if before.is_empty() or not active(v):return
	_write(v,"actual_command_return",{"action":action,"before":before,"after":_snapshot(v),"armed":str(v.pending)==action,"same_native_tick":before.tick==v.sim.ticks,"actual_bank_unchanged":before.bank==v.sim.bank(v.seat),"actual_site_count_unchanged":before.site_count==v.sim.sites.size()})
func world_unhandled(v,e:InputEvent):
	if not active(v):return
	var event:=_event(e)
	if event.is_empty():return
	var at:=Vector2(event.position[0],event.position[1])
	var hits:Array=[]
	for action:String in buttons:
		var b:=_button(v,action)
		if is_instance_valid(b) and b.is_visible_in_tree() and v.r97_art_control_clip(b).has_point(at):hits.append(action)
	if not hits.is_empty():_write(v,"world_unhandled_over_command",{"event":event,"actions":hits})
func receipt(v)->Dictionary:
	if active(v):sync(v)
	return {"schema":"vc-r123-native-command-routing-trace/1","actual_trace_profile":"vc-r137-root-passive-all-pointer/1","actual_root_events":raw_root_events,"actual_scope_skipped_raw":scope_skipped_raw,"actual_layout_hold":layout_held(v),"actual_root_input_registered":v.is_processing_input() if is_instance_valid(v) else false,"actual_observer_can_process":can_process(),"actual_registered_command_actions":buttons.keys(),"actual_ordinary_build_button_count":v.ordinary_build_buttons.size() if is_instance_valid(v) else 0,"observation_only":true,"model_instance":model_id,"serial":serial,"rows":rows.duplicate(true),"native_command_dispatch_unchanged":true,"synthetic_input":false}
