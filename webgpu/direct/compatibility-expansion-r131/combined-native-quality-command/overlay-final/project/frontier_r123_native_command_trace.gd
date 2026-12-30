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
func mount(v):
	owner_ref=weakref(v)
	name="R123NativeCommandTrace"
	v.add_child(self)
	set_process_input(true)
func owner_view():
	return owner_ref.get_ref() if owner_ref!=null else null
func active(v)->bool:
	return is_instance_valid(v) and Scope.active_view(v) and not v.match_paused and not v.orientation_suspended and not v.match_menu_open()
func sync(v):
	if not active(v):return
	var id:=str(v.sim.get_instance_id())
	if id!=model_id:
		model_id=id;buttons.clear();rows.clear();tracked.clear();serial=0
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
	while rows.size()>64:rows.pop_front()
func _event(e:InputEvent)->Dictionary:
	if e is InputEventScreenTouch:return {"event":"screen_touch","index":e.index,"pressed":e.pressed,"canceled":e.canceled,"device":e.device,"position":[e.position.x,e.position.y]}
	if e is InputEventMouseButton and e.button_index==MOUSE_BUTTON_LEFT:return {"event":"mouse_left","index":0,"pressed":e.pressed,"device":e.device,"position":[e.position.x,e.position.y]}
	return {}
func _input(e:InputEvent):
	var v=owner_view()
	if not active(v):return
	var event:=_event(e)
	if event.is_empty():return
	sync(v)
	var pos:=Vector2(event.position[0],event.position[1])
	var hits:Array=[]
	for action:String in buttons:
		var b:=_button(v,action)
		if is_instance_valid(b) and b.is_visible_in_tree() and v.r97_art_control_clip(b).has_point(pos):hits.append({"action":action,"button":_button_state(v,b)})
	var key:String=event.event+":"+str(event.index)+":"+str(event.device)
	if event.pressed:
		if hits.is_empty():return
		tracked[key]=true
	elif not tracked.has(key) and hits.is_empty():return
	if not event.pressed:tracked.erase(key)
	var hover:Control=v.get_viewport().gui_get_hovered_control()
	_write(v,"raw_native_input",{"event":event,"actual_command_hit_rects":hits,"hovered_name":String(hover.name) if is_instance_valid(hover) else "","hovered_path":str(hover.get_path()) if is_instance_valid(hover) and hover.is_inside_tree() else ""})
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
	return {"schema":"vc-r123-native-command-routing-trace/1","observation_only":true,"model_instance":model_id,"serial":serial,"rows":rows.duplicate(true),"native_command_dispatch_unchanged":true,"synthetic_input":false}
