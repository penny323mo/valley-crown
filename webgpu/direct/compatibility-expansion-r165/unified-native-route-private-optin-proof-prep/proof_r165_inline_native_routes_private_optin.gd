extends SceneTree
## Actual production-native callbacks only; no synthetic event, fake model,
## paid tests, direct treasury changes, save restore, raster or physical input.
const Router=preload("res://frontier_r121_native_match_router.gd")
const Title=preload("res://frontier_r122_cinematic_direct_title.gd")
const Four=preload("res://frontier_r51_spacing_scope.gd")
const Duel=preload("res://frontier_r62_duel_art_scope.gd")
const Six=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Slot=preload("res://frontier_r118_four_manual_slot.gd")
const BOUND=180
const CONTINUE_ARG="--r148-native-continue-private"
var actual_user_args:Array=[]
var actual_private_continue_arg:=false
var failures:Array[String]=[]
var rows:Array=[]
var layout_rows:Array=[]
func _initialize():call_deferred("run")
func check(ok:bool,reason:String)->bool:
	if not ok:failures.append(reason);printerr("FAIL ",reason)
	return ok
func finish():
	var passed:bool=failures.is_empty() and rows.size()==3 and rows.all(func(x):return x.get("returned",false))
	print("R165_ACTUAL "+JSON.stringify({"schema":"vc-r165-actual-inline-native-routes-private-optin/1","pass":passed,"actual_user_args":actual_user_args,"actual_private_continue_arg":actual_private_continue_arg,"actual_save_restore_exercised":false,"actual_native_callbacks":true,"physical_touch":false,"synthetic_events":false,"actual_paid_tests":false,"actual_browser":false,"actual_raster":false,"public":false,"layout_rows":layout_rows,"routes":rows,"failures":failures}))
	quit(0 if passed else 1)
func clip(v,b:Button)->Rect2:
	if not is_instance_valid(b) or b.disabled or not b.is_visible_in_tree() or b.pressed.get_connections().size()!=1:return Rect2()
	var r:Rect2=v.get_viewport().get_visible_rect().intersection(b.get_global_rect())
	var p:Node=b.get_parent()
	while is_instance_valid(p):
		if p is Control and p.clip_contents:r=r.intersection(p.get_global_rect())
		p=p.get_parent()
	return r
func button_live(v,b:Button)->bool:
	var r:=clip(v,b)
	return r.size.x>=44. and r.size.y>=44.
func title_layout(router:Node)->bool:
	var v:Node=current_scene
	var prev:Array=[]
	for frame:int in range(25):
		if is_instance_valid(v) and current_scene==v and router._current_hub(v) and not router.pending and router.current_count==4 and is_instance_valid(v.title_new):
			var t=v.title_new.get_parent()
			if t.get_script()==Title and not t.layout_waiting:
				var rec:Dictionary=t.r158_mode_receipt()
				var geometry:Array=[]
				var live:bool=button_live(v,v.title_new) and button_live(v,t.records_button) and rec.actual_router_attached and rec.actual_router_admitted_modes.size()==3 and rec.actual_default_four and not rec.actual_layout_hold
				for n:int in [2,4,6]:
					var b:Button=t.find_child("R158NativeMode"+str(n),true,false) as Button
					var r:=clip(v,b)
					if not button_live(v,b):live=false
					if geometry.any(func(old):return old.intersects(r)):live=false
					geometry.append(r)
				if live and geometry==prev:
					layout_rows.append({"frame":frame,"actual_receipt":rec,"actual_default_four":true,"actual_controls_live":true})
					return true
				prev=geometry if live else []
		await process_frame
	layout_rows.append({"actual_controls_live":false,"current_count":router.current_count,"router_pending":router.pending})
	return false
func exact_open(v,count:int,router:Node)->bool:
	if not is_instance_valid(v) or v.title_active or v.transition_pending:return false
	if count==4:
		return Four.active_view(v) and router.current_count==4 and not router.pending
	return router.current_count==count and not router.pending and router._actual_match(v,Router.MODES[count]) and (Duel.active_view(v) if count==2 else Six.active_view(v))
func run():
	actual_user_args=Array(OS.get_cmdline_user_args())
	actual_private_continue_arg=actual_user_args==[CONTINUE_ARG]
	# Distinct fixture precondition: the route is private; this test requires
	# the expressly enabled Continue capability, not the default-off build.
	if not check(actual_private_continue_arg,"exact explicit private Continue user argument"):finish();return
	root.size=Vector2i(1168,540)
	var router:Node=root.get_node_or_null("R121NativeMatchRouter")
	if not check(is_instance_valid(router) and router.get_script()==Router and Router.NATIVE_ADMITTED=={2:true,4:true,6:true} and Router.WEB_ADMITTED=={4:true} and router.admitted_rows().map(func(x):return x.count)==[2,4,6],"exact private native route admission"):finish();return
	var before:Dictionary=Slot.new().list_ids()
	if not check(before.ok and before.ids.is_empty(),"fresh isolated manual slot namespace"):finish();return
	if not check(change_scene_to_file(Router.HUB)==OK,"actual root native hub scene"):finish();return
	await scene_changed
	var prior_model_id:int=0
	for count:int in [4,2,6]:
		if not check(await title_layout(router),"actual stable native inline mode geometry "+str(count)):finish();return
		var hub:Node=current_scene
		var title=hub.title_new.get_parent()
		var mode:Button=title.find_child("R158NativeMode"+str(count),true,false) as Button
		var ref:WeakRef=weakref(hub)
		var row:Dictionary={"count":count,"actual_title_view_id":str(hub.get_instance_id())}
		rows.append(row)
		if not check(button_live(hub,mode),"actual visible mode bound button"):finish();return
		title.r158_modes._choose(count) # exact connected production callback
		var selected:Dictionary=title.r158_mode_receipt()
		if not check(selected.actual_selected_count==count and mode.button_pressed and button_live(hub,hub.title_new),"actual selected route and primary action current"):finish();return
		row["native_title_selection"]=selected
		title.r158_start_selected() # actual connected primary native callback, not event emission
		for frame:int in BOUND:
			await process_frame
			if exact_open(current_scene,count,router):break
		var v:Node=current_scene
		if not check(exact_open(v,count,router),"actual authoritative mode opened "+str(count)):finish();return
		if not check((v==hub if count==4 else ref.get_ref()==null),"correct root scene ownership and old hub removal"):finish();return
		var g=v.sim
		var expected:Dictionary=Router.MODES[count]
		if not check(g.get_script().resource_path==expected.model and g.open_identity==expected.identity and g.players.size()==count and g.map.width==expected.width and g.map.hex==expected.hex and g.map.mirror_layout_id==expected.geometry and v.keep_views.size()==count and v.sight_now.size()==expected.width*expected.width and v.sight_then.size()==v.sight_now.size() and g.get_instance_id()!=prior_model_id and v.bots.human_seat==0 and is_same(v.bots.match_state,g),"actual current distinct authoritative model "+str(count)):finish();return
		prior_model_id=g.get_instance_id()
		var bots:Array=[]
		for i:int in range(1,count):
			if not check(v.bots._selected(i),"actual bot seat "+str(i)):finish();return
			bots.append(i)
		row["actual_open"]={"scene":v.scene_file_path,"view":v.get_script().resource_path,"model":g.open_identity,"model_instance":str(g.get_instance_id()),"geometry":g.map.mirror_layout_id,"width":g.map.width,"hex":g.map.hex,"seats":g.players.size(),"bots":bots,"fog_cells":v.sight_now.size(),"tick":g.ticks}
		if count==4:
			row["actual_current_private_continue_gate"]={"enabled":v.r148_continue_enabled(),"continue_busy":v.r148_continue_busy,"save_busy":v.save_busy,"explicit_flag_present":actual_private_continue_arg}
			if not check(v.r148_continue_enabled() and not v.r148_continue_busy and not v.save_busy,"current 4P explicitly opted-in Continue gate preserved; no restore"):finish();return
		else:
			if not check(not is_instance_valid(v.pause_ui.save_button) and not v.capture_realm_session().ok and not v.restore_lab_text("{}"),"fresh only alternate native route save fence"):finish();return
		v.toggle_match_pause()
		if not check(v.match_paused,"actual native pause"):finish();return
		if count==4:v._request_spacing_title()
		elif count==2:v._request_duel_title()
		else:v._request_parallel_title()
		if not check(v.pause_ui.pending_action=="title" and v.pause_ui.confirmation.is_visible_in_tree() and button_live(v,v.pause_ui.confirmed_button),"actual native return confirmation"):finish();return
		var old_world:WeakRef=weakref(v.world)
		var old_view:WeakRef=weakref(v)
		var epoch:int=router.r122_route_epoch
		v.pause_ui.cancel_confirmation()
		if count==4:v._confirm_spacing_title("title")
		elif count==2:v._confirm_duel_title("title")
		else:v._confirm_parallel_title("title")
		for frame:int in BOUND:
			await process_frame
			if router._current_hub(current_scene) and not router.pending and old_world.get_ref()==null:break
		if not check(router._current_hub(current_scene) and router.current_count==4 and not router.pending and current_scene.world==null and old_world.get_ref()==null and (old_view.get_ref()==current_scene and router.r122_route_epoch==epoch if count==4 else old_view.get_ref()==null and router.r122_route_epoch==epoch+1),"actual returned shared title and removed previous world"):finish();return
		if not check(Slot.new().list_ids()==before,"no new/stale 4P slot from opening-only route"):finish();return
		row["actual_isolated_namespace_unchanged"]=true
		row["returned"]=true;row["return_epoch"]=router.r122_route_epoch
	if not check(await title_layout(router),"actual final fresh title default four"):finish();return
	finish()
