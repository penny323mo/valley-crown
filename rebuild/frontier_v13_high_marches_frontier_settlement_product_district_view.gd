extends "res://frontier_v13_high_marches_frontier_settlement_product_tactical_view.gd"
## Exact R032/R035 private tactical console extension; no title/shell/codec edits.
## Explicit additive real menu option, never automatic process/pan.
const SettlementLens=preload("res://frontier_v13_high_marches_frontier_settlement_product_district_lens.gd")
const SettlementFrame=preload("res://frontier_v13_high_marches_frontier_settlement_product_district_frame.gd")
var district_lens=SettlementLens.new()
func rebuild_map_view(profile:String,dev_map:String,restored:Dictionary={})->bool:
	district_lens=SettlementLens.new()
	return super.rebuild_map_view(profile,dev_map,restored)
func _lens_scope()->bool:
	return SaveScope.enabled() and _lab_scope() and SaveScope.controller(sim,bots) and console_active and not console_plan.is_empty() and lab_wide and not staff_overview and not title_active and not transition_pending
func open_match_menu():
	super.open_match_menu()
	if not _lens_scope() or not is_instance_valid(match_menu):return
	var panel:=match_menu.find_child("MatchMenuPanel",true,false) as Panel
	var back:=match_menu.find_child("RealmCloseMatchMenu",true,false) as Button
	if not is_instance_valid(panel) or not is_instance_valid(back):return
	# The old menu grid already uses two rows; add a distinct bottom row
	# without increasing ordinary field HUD footprint or hiding any controls.
	panel.offset_top=-222.;panel.offset_bottom=222.
	back.position=Vector2(454,350);back.size=Vector2(204,76)
	var b:=Button.new();b.name="DevelopedDistrictLens";b.text="回戰略" if district_lens.active(self) else "城區";locale.button(b)
	panel.add_child(b);FieldHUD.fit_button(b,Vector2(22,350),Vector2(204,76),"primary")
	# No camera reframe while placement/rally is armed. Safe fallback.
	var available:=district_lens.active(self) or not SettlementFrame.collect(self).is_empty()
	b.disabled=not available or not pending.is_empty() or rally_mode
	b.pressed.connect(_request_district_lens.bind(match_menu,b))
func _request_district_lens(origin:Control,b:Button):
	if not _lens_scope() or not is_instance_valid(origin) or not is_same(match_menu,origin) or not is_instance_valid(b) or b.disabled:return
	b.disabled=true
	_finish_district_lens.call_deferred(origin)
func _finish_district_lens(origin:Control):
	# Preserve real emitting Button through current press/release; avoid
	# deleting the menu inside the current input event.
	await get_tree().process_frame
	if not _lens_scope() or not is_instance_valid(origin) or not is_same(match_menu,origin) or not pending.is_empty() or rally_mode:return
	var returning:=district_lens.active(self)
	close_match_menu()
	var ok:bool=district_lens.apply(self)
	if ok:
		status="已回戰略" if returning else "已選城區"
		refresh(0.)
		return
	# A conservative no-fit/no-gain is NOT a world command failure.
	# Reopen the actual Battle menu with a readable result, instead of
	# replacing the worker's paid/construction/movement receipt or silently
	# closing the modal. Camera, selection, pending and checkpoint are untouched.
	refresh(0.)
	open_match_menu()
	if not is_instance_valid(match_menu):return
	var panel:=match_menu.find_child("MatchMenuPanel",true,false) as Panel
	if not is_instance_valid(panel):return
	var answer:=Label.new();answer.name="DistrictLensResult";locale.label(answer)
	answer.text=_district_result_caption(str(district_lens.receipt.get("reason","")))
	answer.add_theme_font_size_override("font_size",22)
	answer.add_theme_color_override("font_color",Color("#eddeb7"))
	answer.mouse_filter=Control.MOUSE_FILTER_IGNORE
	panel.add_child(answer);answer.position=Vector2(22,307);answer.size=Vector2(636,36)

func _district_result_caption(reason:String)->String:
	if reason=="current camera already preserves the complete district; no extra readable detail":
		return "目前視野已完整，保持原位。"
	if reason=="no lens preserves paid district, actors, materials and two exposed open shoulders" or reason=="developed current visible settlement geometry unavailable":
		return "資源及建築未能同時保留，保持原位。"
	return "未能調整城區視野，保持原位。"

## R044 optional visible own-role shortcuts. Exact R040e bounded district
## console only. Never issue an order, pan, reveal, or edit checkpoint.
var visible_role_buttons:Dictionary={}
var visible_role_snapshot:Dictionary={}
func make_ui():
	visible_role_buttons.clear()
	visible_role_snapshot.clear()
	super.make_ui()
	_mount_marches_role_controls()
func _mount_marches_role_controls():
	if not visible_role_buttons.is_empty() or not SaveScope.enabled() or not _lab_scope() or not console_active or not is_instance_valid(compact_action_grid):return
	if not SaveScope.enabled():return
	for row:Array in [["idle_worker","RoleIdleWorker","待命村民"],["worker","RoleVisibleWorker","可見村民"],["idle_military","RoleIdleMilitary","待命部隊"]]:
		var b:=Button.new();b.name=row[1];b.text=row[2]+"\n0";locale.button(b);b.focus_mode=Control.FOCUS_NONE
		b.disabled=true;b.visible=false
		compact_action_grid.add_child(b);compact_grid_tile(b);console_commands.append(b);remember_visual(b)
		b.pressed.connect(_request_visible_role.bind(row[0],b))
		visible_role_buttons[row[0]]=b
	console_signature.clear()
	queue_console()
func _role_scope()->bool:
	return SaveScope.enabled() and _lens_scope() and not orientation_suspended and not match_paused and sim.winner<0 and debrief==null and not match_menu_open() and not expanded_map_open() and pending.is_empty() and not rally_mode and construction_retreat_actor<0 and deck_category=="economy" and compact_action_grid.visible and not grand_controls.market_selected()
func _role_label(key:String)->String:
	return {"idle_worker":"待命村民","worker":"可見村民","idle_military":"待命部隊"}.get(key,"")
func _role_candidates()->Dictionary:
	var result:Dictionary={"idle_worker":[],"worker":[],"idle_military":[]}
	if not _role_scope() or not is_instance_valid(camera):return result
	var vp:Rect2=Console.safe_area(self)
	var sc:Vector2=get_viewport().get_stretch_transform().get_scale().abs()
	if _css_battle_scope():
		var measured:=regional_css_battle_metrics()
		if not measured.get("ok",false):return result
		sc=measured.scale
		if console_plan.get("scale",Vector2.ZERO)!=sc:return result
		vp=console_plan.safe
	if not vp.has_area() or minf(sc.x,sc.y)<=0.01:return result
	var blockers:Array[Rect2]=[]
	# Actual existing presentation controls only; no hypothetical map area.
	var pads:=Vector2(4.,4.)/sc
	for node:Control in [console_header,console_rail,console_context_frame,map_panel,r102_feedback,grand_controls.panel,grand_controls.economy_toggle,pause_ui.open_button if is_instance_valid(pause_ui) else null]:
		if is_instance_valid(node) and node.is_visible_in_tree() and node.get_global_rect().has_area():
			var r:Rect2=node.get_global_rect()
			blockers.append(Rect2(r.position-pads,r.size+pads*2.))
	var p:Dictionary=sim.players[seat]
	for id:int in p.worker_ids+p.troop_ids:
		var a:Dictionary=sim._actor(seat,id)
		if a.is_empty() or not units.has(id) or not visible_now(a.pos) or not sim._visible(seat,a.pos):continue
		var root:Node3D=units[id]
		if not is_instance_valid(root) or not root.is_visible_in_tree():continue
		var pos:Vector3=root.position+Vector3.UP*.52
		if camera.is_position_behind(pos):continue
		var pt:Vector2=camera.unproject_position(pos)
		if not vp.has_point(pt) or blockers.any(func(r):return r.has_point(pt)):continue
		if a.kind=="worker":
			result.worker.append(id)
			if a.mode=="idle" and a.cargo==0:result.idle_worker.append(id)
		elif a.mode=="idle":result.idle_military.append(id)
	for k:String in result:result[k].sort()
	return result
func refresh_deck():
	super.refresh_deck()
	if visible_role_buttons.is_empty():return
	var active:=_role_scope();var fresh:Dictionary=_role_candidates() if active else {}
	var layout_changed:=false
	for k:String in visible_role_buttons:
		var b:Button=visible_role_buttons[k]
		if not is_instance_valid(b):continue
		var ids:Array=fresh.get(k,[])
		var caption:=_role_label(k)+"\n%d"%ids.size()
		if b.visible!=active:layout_changed=true
		if b.text!=caption:layout_changed=true;b.text=caption
		b.visible=active;b.disabled=not active or ids.is_empty()
	visible_role_snapshot=fresh
	if layout_changed and console_active:
		console_signature.clear();present_console_page();queue_console()
func _request_visible_role(key:String,b:Button):
	if not _role_scope() or not is_instance_valid(b) or b.disabled or not b.is_visible_in_tree() or visible_role_buttons.get(key)!=b:return
	# Do not reparent or replace the emitting card inside its input event.
	_finish_visible_role.call_deferred(key,b,sim.get_instance_id(),seat,picked_units().duplicate(),selected_facility)
func _finish_visible_role(key:String,b:Button,match_id:int,owner:int,previous:Array,facility:int):
	if not _role_scope() or not is_instance_valid(b) or b.disabled or not b.is_visible_in_tree() or visible_role_buttons.get(key)!=b or sim.get_instance_id()!=match_id or seat!=owner or picked_units()!=previous or selected_facility!=facility:return
	var actual:Array=_role_candidates().get(key,[])
	if actual.is_empty():refresh_deck();return
	var chosen:Array=[]
	if key=="idle_military":chosen=actual.duplicate()
	else:
		var index:int=actual.find(previous[0]) if previous.size()==1 else -1
		chosen.append(actual[(index+1)%actual.size()])
	depot_abandon_confirm=false
	clear_resource_inspection()
	if placement_ui_active():placement_ui_feedback.clear()
	selected_facility=-1;selected=chosen[0];selected_group.clear()
	if chosen.size()>1:
		for id:int in chosen:selected_group.append(id)
		status="已選 %d 個單位。"%chosen.size()
	else:status="已選取 %s #%d"%[unit_name(sim.people[selected].kind),selected]
	compact_grid_after_selection()
	refresh(0.)


# Exact bounded command route only; inherited guarded/Outer/opening-ready
# and old slot dispatch remain unchanged. No pending or rally interception.
const BoundedFormation=preload("res://frontier_v13_high_marches_frontier_settlement_product_group_formation.gd")
func _scoped_military_formation(cell:Vector2i)->Variant:
	if not _lens_scope() or not SaveScope.enabled() or not pending.is_empty() or rally_mode or match_paused or selected_group.size()<2:return null
	var planned:=BoundedFormation.issue(sim,seat,picked_units(),cell,visible_now)
	if planned.is_empty():return null
	return not planned.ordered.is_empty()
