extends RefCounted
## Read-only current native fallback aim and actual touch witness. No command,
## native actor/selection mutation, broader hit radius or renderer lease.
var poses:Dictionary={}
var signature:Array=[]
var trace:Array[Dictionary]=[]
var seq:int=0
var last_ms:int=-100000
var model_id:int=0
func reset():
	poses.clear();signature.clear();trace.clear();model_id=0
	if OS.has_feature("web"):JavaScriptBridge.eval("window.ValleyCrownR90FourNativeAim=null",true)
func own_worker(g,id:int)->bool:
	if id<0 or not g.exact_open_pad_fallback_active():return false
	var a:Dictionary=g.sim._actor(g.seat,id,true)
	return not a.is_empty() and g.units.has(id) and is_instance_valid(g.units[id]) and g.units[id].visible and g.visible_now(a.pos) and g.sim._visible(g.seat,a.pos)
func native_surface(g)->bool:
	return g.exact_open_pad_fallback_active() and not g.get_viewport().disable_3d and g.spacing_render_bridge!=null and g.spacing_render_bridge.transition_state=="native"
func tick(g):
	if not g.exact_open_pad_fallback_active():return
	var now:int=Time.get_ticks_msec()
	var sig:Array=[g.sim.get_instance_id(),g.camera.global_transform,g.camera.size,g.get_viewport().get_visible_rect(),g.get_viewport().get_stretch_transform()]
	if signature!=sig:poses.clear();signature=sig
	if model_id!=g.sim.get_instance_id():trace.clear();model_id=g.sim.get_instance_id()
	var present:Dictionary={}
	for id:int in g.sim.players[g.seat].worker_ids:
		if not own_worker(g,id):continue
		var at3:Vector3=g.units[id].position+Vector3.UP*.52
		if g.camera.is_position_behind(at3):continue
		var at:Vector2=g.camera.unproject_position(at3)
		var old:Dictionary=poses.get(id,{})
		var since:int=now
		if not old.is_empty() and at.distance_to(old.anchor)<=.5:since=old.since
		present[id]={"anchor":old.anchor if since!=now and not old.is_empty() else at,"at":at,"since":since,"tick":g.sim.ticks,"ms":now}
	poses=present
	if not OS.has_feature("web") or now-last_ms<100:return
	last_ms=now;seq+=1
	var ready:bool=native_surface(g) and g.preview_first_worker_tap_active()
	var vp:Rect2=g.get_viewport().get_visible_rect()
	var rows:Array=[]
	if ready:
		# Existing bridge native UI exclusion implementation, not invented rects.
		var exclusions:Array=g.spacing_render_bridge._world_input_exclusions()
		for id:int in g.sim.players[g.seat].worker_ids:
			if not own_worker(g,id):continue
			var a:Dictionary=g.sim._actor(g.seat,id,true)
			var p:Dictionary=poses.get(id,{})
			if p.is_empty() or p.tick!=g.sim.ticks or a.cargo!=0 or a.mode=="build":continue
			var at:Vector2=p.at
			if not vp.has_point(at) or exclusions.any(func(x):return Rect2(x[0],x[1],x[2],x[3]).has_point(at)):continue
			if g.preview_worker_tap_direct_id(at)!=id or not g.preview_worker_tap_clear_ground(at):continue
			rows.append({"id":id,"point":[at.x,at.y],"cargo":a.cargo,"mode":a.mode,"stable_ms":maxi(0,int(p.ms)-int(p.since)),"actual_native_direct_id":id,"actual_tick":g.sim.ticks})
	var r:Dictionary={"schema":"vc-r90-four-native-light-current-aim/1","private":true,"public":false,"observation_only":true,"sequence":seq,"model_instance":g.sim.get_instance_id(),"model_instance_string":str(g.sim.get_instance_id()),"actual_native_session":int(g.spacing_render_bridge.epoch) if is_instance_valid(g.spacing_render_bridge) else 0,"actual_native_process_frame":Engine.get_process_frames(),"publication_order":"post_native_base_refresh_before_optional_art","tick":g.sim.ticks,"viewport":[vp.size.x,vp.size.y],"active":true,"ready":ready,"picked":g.picked_units(),"workers":rows,"native_ms":now}
	JavaScriptBridge.eval("{const p=Object.assign("+JSON.stringify(r)+",{published_browser_ms:performance.now()});window.ValleyCrownR90FourNativeAim=p;window.dispatchEvent(new CustomEvent('valley-crown-r90-four-native-aim',{detail:p}));}",true)
func before_touch(g,event:InputEvent)->Dictionary:
	if not event is InputEventScreenTouch or event.device==InputEvent.DEVICE_ID_EMULATION or not native_surface(g):return {}
	var p:Vector2=event.position
	var active:bool=g.preview_first_worker_tap_active()
	var clear:bool=active and g.preview_worker_tap_clear_ground(p)
	var closest:int=g.preview_worker_tap_direct_id(p) if clear else -1
	var candidate:int=closest if own_worker(g,closest) else -1
	var prior:int=int(g.preview_worker_tap.get("worker",-1))
	var point:Dictionary={}
	if candidate>=0:
		var at:Vector2=g.camera.unproject_position(g.units[candidate].position+Vector3.UP*.52)
		point={"actor":candidate,"point":[at.x,at.y],"offset_px":at.distance_to(p)}
	return {"index":event.index,"down":event.pressed,"canceled":event.canceled,"screen":[p.x,p.y],"model":g.sim.get_instance_id(),"model_instance_string":str(g.sim.get_instance_id()),"actual_native_session":int(g.spacing_render_bridge.epoch),"native_tick_before":g.sim.ticks,"native_ms":Time.get_ticks_msec(),"aim_sequence":seq,"first_pick_eligible":active,"clear_ground":clear,"own_direct_candidate":point,"owned_intent_before":prior if own_worker(g,prior) else -1,"picked_before":g.picked_units().duplicate()}
func after_touch(g,row:Dictionary):
	if row.is_empty():return
	var copy:Dictionary=row.duplicate(true)
	if g.exact_open_pad_fallback_active() and g.sim.get_instance_id()==row.model:
		var captured:int=int(g.preview_worker_tap.get("worker",-1))
		copy.merge({"native_tick_after":g.sim.ticks,"owned_intent_after":captured if own_worker(g,captured) else -1,"picked_after":g.picked_units().duplicate(),"pending_after":g.pending,"r245_exact_current_release":g.r245_direct_pick_resolution.duplicate(true)},true)
	else:copy["scope_lost_after"]=true
	trace.append(copy)
	if trace.size()>16:trace.pop_front()
func receipt()->Array:return trace.duplicate(true)
