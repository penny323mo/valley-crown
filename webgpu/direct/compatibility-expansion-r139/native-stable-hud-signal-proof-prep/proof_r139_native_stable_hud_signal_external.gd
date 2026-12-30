extends SceneTree
## External opening-only actual native HUD/button signal proof, not a
## browser/physical input/raster proof. No actor, resource, model grants.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const SOURCE_PINS={"frontier_r51_spacing_view.gd":"663daf6e22e0b6215daa7bb2133f16a8b39bc307ac7e65fde1827d31ec235996","frontier_r70_native_battle_hud_layout.gd":"22d4bd1a09d4fab73521bf6500c2028cfe5bb56ab4da47f991735ff74cc7a643","frontier_r126_native_field_skin.gd":"67d0d57062c5eefafcbc2a9f3fbd379373323d288ca3e8481f337e410f7129d4","frontier_r66_command_art_hud.gd":"37feff1c5adb022531bd393c6ad6b6972f73dcbfbff6f8e2913d090852284f60","frontier_team_minimap.gd":"84e0fb0acc37185e2a6e26a9091cad1edd5c45a3065b8253f37936641e9dac2d","frontier_team_view.gd":"72f46b3461ddb7e62b1d1c7f2f02922a141df0bc7d991bd8bb2edfecb867e15f","frontier_team_selection.gd":"7caa05c0730a3cf952991dfbbdf9f90b3072ddf47768cb5fdaaa37d4906785c1","frontier_r90_native_compact_aim.gd":"060a75ef672cbaf8433ad7c11d08fd1ba10779a83fb71ec3c64ab42617aa3f45","ui/folios/command-folio-atlas.png":"4b5e57d0584af538dbd26ca7be43ce36c767a9ff7bde8694244b3f79949f785e","frontier_r123_native_command_trace.gd":"8ffbf1b61e6401a953dc00a0b2bf0f4a8dc0d2a41d0510285b9ea62b9cffae60"}
var v
var errors:Array[String]=[]
var result:Dictionary={"schema":"vc-r139-native-stable-hud-signal-proof/1","pass":false,"actual_native_signal_only":true,"actual_physical_input":false,"actual_browser":false,"actual_raster":false,"physical_phone":false,"fixture_grants":false,"public":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:errors.append(label);printerr("FAIL ",label)
	return ok
func finish():
	result["pass"]=errors.is_empty();result["failures"]=errors
	print("R139_NATIVE_STABLE_HUD_SIGNAL_PROOF ",JSON.stringify(result))
	if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
	quit(0 if errors.is_empty() else 1)
func state()->Dictionary:
	return {"model":str(v.sim.get_instance_id()),"tick":v.sim.ticks,"people":v.sim.people.duplicate(true),"stock":v.sim.stock.duplicate(true),"sites":v.sim.sites.duplicate(true),"bank":v.sim.bank(v.seat),"stock_mask":v.sim.map.stock_mask.duplicate(true),"native_current":v.sight_now.duplicate(),"native_explored":v.sight_then.duplicate(),"camera_transform":v.camera.global_transform,"camera_size":v.camera.size,"focus":v.focus}
func rect(b:Control)->Array:
	var x:Rect2=b.get_global_rect()
	return [x.position.x,x.position.y,x.size.x,x.size.y]
func safe_button(b:Button,h)->bool:
	if not is_instance_valid(b) or not b.is_visible_in_tree() or b.disabled or b.pressed.get_connections().size()!=1:return false
	var actual:Rect2=b.get_global_rect()
	var safe:Rect2=h.root.get_meta("r70_hud_safe_rect",Rect2())
	var scale:float=h.cached_css_scale
	return safe.encloses(actual) and v.r97_art_control_clip(b)==actual and minf(actual.size.x,actual.size.y)*scale>=44. and b.mouse_filter==Control.MOUSE_FILTER_STOP
func settle(h):
	# Native presentation only. Wait for existing Container size/layout and
	# local visible-worker eligibility; no simulation tick is advanced.
	for i:int in 3:
		v.refresh(0.);h.reflow(v)
		await process_frame
func run():
	for n:String in SOURCE_PINS:
		if not check(FileAccess.get_sha256("res://"+n)==SOURCE_PINS[n],"exact R139 source "+n):finish();return
	# Native isolated logical viewport reference, not physical device size.
	root.size=Vector2i(960,540)
	await process_frame
	v=Scene.instantiate();root.add_child(v);await process_frame
	if not check(v.start_lab(4,true),"actual fresh native four-seat opening"):finish();return
	v.set_process(false);v.refresh_sight()
	if not check(Scope.active_view(v) and v.r70_battle_hud!=null and v.r70_battle_hud.active(v),"actual mounted R70 HUD"):finish();return
	var h=v.r70_battle_hud
	await settle(h)
	await create_timer(.24).timeout
	await settle(h)
	var vp:Rect2=v.get_viewport().get_visible_rect()
	var geo:Dictionary=v.r70_native_hud_receipt()
	var theme:Dictionary=h.r126_field_skin_receipt()
	result["actual_viewport"]=[vp.size.x,vp.size.y]
	result["actual_css_measured"]=h.cached_css_measured
	result["opening_geometry"]=geo;result["opening_theme"]=theme
	if not check(vp.size==Vector2(960,540),"actual native reference viewport 960x540"):finish();return
	if not check(theme.actual_mounted and theme.actual_map_skin and theme.actual_map_original and theme.actual_commands_original and theme.actual_map_square and not geo.actual_geometry_hold,"actual new themed native map and command identity/geometry"):finish();return
	var trace:Dictionary=v.r123_command_trace.receipt(v)
	result["actual_initial_trace"]=trace
	if not check(trace.actual_trace_profile=="vc-r137-root-passive-all-pointer/1" and trace.actual_root_input_registered and trace.actual_observer_can_process and trace.actual_ordinary_build_button_count==2 and trace.actual_registered_command_actions.size()==2 and trace.actual_root_events==0 and trace.actual_scope_skipped_raw==0 and trace.serial==0 and trace.rows.is_empty() and not trace.actual_layout_hold,"actual idle native root observer registered, no physical events"):finish();return
	var worker:Button=h.worker_button
	if not check(safe_button(worker,h) and not h.worker_selection_receipt().actual_current_eligible_ids.is_empty(),"actual native current eligible worker button rect/clip"):finish();return
	var original:=state()
	worker.pressed.emit()
	var selected:Dictionary=h.worker_selection_receipt().actual_last_native_selection
	result["worker_signal_receipt"]=selected
	if not check(selected.get("actual_pressed",false) and selected.actual_own_visible_at_press and selected.actual_actor_unchanged and selected.actual_bank_unchanged and selected.actual_selected_after==[selected.actor] and state()==original,"actual native one worker signal selected no model mutation"):finish();return
	await settle(h)
	if is_instance_valid(v.compact_action_grid) and not v.compact_action_grid.is_visible_in_tree():
		var opener:Button=v.compact_grid_reopen
		if not check(safe_button(opener,h) and opener.icon!=null,"actual collapsed icon command opener"):finish();return
		result["command_opener_rect"]=rect(opener)
		opener.pressed.emit()
		result["explicit_native_open_signal"]=true
		await settle(h)
	else:result["explicit_native_open_signal"]=false
	if not check(is_instance_valid(v.compact_action_grid) and v.compact_action_grid.is_visible_in_tree() and v.ordinary_build_buttons.size()==2 and state()==original,"actual opened existing command deck unchanged native world"):finish();return
	var b:Button=v.ordinary_build_buttons[0]
	if not check(safe_button(b,h) and b.get_parent()==v.compact_action_grid and not v.r70_native_hud_receipt().actual_geometry_hold,"actual safe visible barracks button in genuine build deck"):finish();return
	var before_rect:=rect(b)
	var instance:=str(b.get_instance_id())
	var columns:int=v.compact_action_grid.columns
	var actual_layout_samples:Array=[]
	for i:int in 3:
		# Existing ordinary native layout/refresh only; no simulated pointer
		# or forced button state. Confirm candidate planning commits once.
		v.refresh(0.);h.reflow(v)
		await process_frame
		var commit:Dictionary=h.root.get_meta("r137_command_grid_commit",{})
		actual_layout_samples.append({"grid":commit.duplicate(true),"actual_rect":rect(b),"actual_instance":str(b.get_instance_id()),"actual_grid_columns":v.compact_action_grid.columns})
		if not check(commit.get("schema","")=="vc-r137-native-single-grid-commit/1" and commit.actual_visible and commit.trial_grid_writes==0 and commit.actual_writes_this_reflow==0 and commit.final_columns==columns and v.compact_action_grid.columns==columns and before_rect==rect(b) and instance==str(b.get_instance_id()) and safe_button(b,h),"actual settled single-commit grid preserves same button/columns/rect"):finish();return
	result["actual_layout_samples"]=actual_layout_samples
	result["actual_barracks_instance"]=instance
	result["actual_barracks_rect"]=before_rect
	if not check(state()==original,"ordinary reflow leaves exact model/native fog/camera unchanged"):finish();return
	if not check(v.pending.is_empty(),"native placement not already armed"):finish();return
	# Exactly one genuine existing Button.pressed signal, no direct command()
	# call and no build/payment invocation. Native callback must arm only.
	b.pressed.emit()
	result["actual_pending_after_signal"]=v.pending
	result["actual_status_after_signal"]=v.status
	result["actual_placement_feedback"]=v.placement_ui_feedback.duplicate()
	if not check(v.pending=="barracks" and v.placement_ui_feedback.get("state","")=="armed" and v.placement_ui_feedback.get("kind","")=="barracks" and state()==original,"one real existing native command signal arms barracks, no payment/world change"):finish();return
	var after_trace:Dictionary=v.r123_command_trace.receipt(v)
	result["actual_after_native_signal_trace"]=after_trace
	var rows:Array=after_trace.rows
	if not check(after_trace.actual_root_events==0 and after_trace.actual_scope_skipped_raw==0 and not after_trace.actual_layout_hold and rows.size()==2 and rows[0].phase=="actual_command_enter" and rows[0].action=="barracks" and rows[0].button.instance==instance and rows[0].button.pressed_connections==1 and rows[1].phase=="actual_command_return" and rows[1].action=="barracks" and rows[1].armed and rows[1].same_native_tick and rows[1].actual_bank_unchanged and rows[1].actual_site_count_unchanged,"actual original local GUI signal recorded, no physical raw/button-down/up claim"):finish();return
	result["actual_model_unchanged"]=true
	result["actual_barracks_armed"]=true
	finish()
