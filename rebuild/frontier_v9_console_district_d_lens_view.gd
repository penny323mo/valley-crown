extends "res://frontier_v9_pocket_tactical_console_view.gd"
## Exact R032/R035 private tactical console extension; no title/shell/codec edits.
## Explicit additive real menu option, never automatic process/pan.
const SettlementLens=preload("res://frontier_v9_console_district_d_lens.gd")
const SettlementFrame=preload("res://frontier_v9_console_district_d_frame.gd")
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
	status=("已回戰略" if returning else "已選城區") if ok else "保留原地"
	refresh(0.)
