extends Node3D
## Dedicated local research scene. No save, networking, or Realm/menu integration.
const MatchModel=preload("res://frontier_team_match.gd")
const R67InfantryMotion=preload("res://frontier_r67_committed_infantry_motion.gd")
const NativeRamWheels=preload("res://frontier_native_ram_wheels.gd")
const NativeInfantryDeath=preload("res://frontier_native_infantry_death.gd")
const NativeFeedbackCues=preload("res://frontier_native_feedback_cues.gd")
const MirrorLayout=preload("res://frontier_map_layout.gd")
const Valley=preload("res://frontier_realm_valley_layout.gd")
const MIRROR_UI_READY:=true # private gate; dedicated save slot and full raw verification pending
const MIRROR_SLOT_READY:=true # independent dedicated namespace; no default/public activation
const REALM_UNIFIED_DOCK_READY:=true # private integrated qualification; user-facing ordinary Realm HUD only
const RealmHomeFrame=preload("res://frontier_realm_home_frame.gd")
const CompactHallFeedback=preload("res://frontier_compact_hall_feedback.gd")
const CompactV2Layout=preload("res://frontier_realm_compact_v2_layout.gd")
const CompactV2Flow=preload("res://frontier_compact_v2_save_flow.gd")
const CompactV2Title=preload("res://frontier_compact_v2_title.gd")
const CompactV9Title=preload("res://frontier_compact_v9_title.gd")
const CompactV9AI=preload("res://frontier_realm_satellite_ai.gd")
const CompactV9Flow=preload("res://frontier_compact_v9_save_flow.gd")
const Scope9=preload("res://frontier_compact_v9_scope.gd")
const V9Session=preload("res://frontier_compact_satellite_session_checkpoint.gd")
var compact_v9_flow=CompactV9Flow.new()
var compact_v9_title:RefCounted
var compact_v9_new_requested:=false
func compact_v9_ui_enabled()->bool:return Scope9.enabled()
func compact_v9_slot_active()->bool:
	return compact_v9_ui_enabled() and realm_difficulty=="normal" and Scope9.controller(sim,bots)
func compact_v9_header_present(count:int)->bool:
	if not compact_v9_ui_enabled() or count not in [2,4,6]:return false
	var r:Dictionary=compact_v9_flow.slots[count].read_slot()
	return r.get("ok",false) and r.get("text","") is String and not r.text.is_empty()
# Menu presence is a non-authorizing hint only. Full strict decode occurs
# on the exact selected SHA in prepare_load, never when drawing a selector.
func compact_v9_continue_hint(count:int)->Dictionary:
	if not compact_v9_ui_enabled() or count not in [2,4,6]:return {}
	return compact_v9_flow.continue_hint(count)
func compact_v9_descriptor(count:int)->Dictionary:
	if not compact_v9_ui_enabled() or count not in [2,4,6]:return {}
	var r:Dictionary=compact_v9_flow.verified_descriptor(count)
	return {"sha":r.sha,"count":count} if r.get("ok",false) and not r.get("text","").is_empty() and r.get("count",0)==count and r.get("kind","")==V9Session.SatelliteKind else {}
func request_compact_v9_new(count:int):
	if not compact_v9_ui_enabled() or not title_active or transition_pending or count not in [2,4,6] or compact_v9_title==null:return
	compact_v9_title.close_selector();transition_pending=true
	finish_compact_v9_new.call_deferred(count)
func finish_compact_v9_new(count:int):
	if not compact_v9_ui_enabled() or not title_active or not transition_pending:return
	if not await release_title_world_for_transition("正在建立城區攻防..."):
		transition_pending=false;restore_title_after_failed_transition("未能開始，請再試。");return
	transition_pending=false;realm_difficulty="normal";compact_v9_new_requested=true
	var opened:=open_map(count,"grand_estates_realm","stronghold","belt","plain",0,MatchModel.VALLEY_COMPACT_HALL_COMBAT,SatelliteModel.SATELLITE_PROFILE,SatelliteGeometry.IDENTITIES[count])
	compact_v9_new_requested=false
	if opened:set_process(true)
	else:restore_title_after_failed_transition("未能開始，請再試。")
func request_compact_v9_continue(count:int,sha:String):
	if not compact_v9_ui_enabled() or not title_active or transition_pending or count not in [2,4,6] or compact_v9_title==null or sha.length()!=64 or not sha.is_valid_hex_number(false) or sha!=sha.to_lower():return
	compact_v9_title.close_selector();transition_pending=true
	finish_compact_v9_continue.call_deferred(count,sha)
func finish_compact_v9_continue(count:int,sha:String):
	if not compact_v9_ui_enabled() or not title_active or not transition_pending:return
	# Existing real title modal is mounted and two renderer frames are
	# actually drawn before the only expensive strict V9 decode. Releasing
	# the title world first also avoids holding both terrain worlds in Web.
	if not await release_title_world_for_transition("正在讀取城區攻防..."):
		transition_pending=false;restore_title_after_failed_transition("未能讀取，請再試。");return
	if not compact_v9_ui_enabled() or not title_active or not transition_pending:
		transition_pending=false;restore_title_after_failed_transition("未能讀取，請再試。");return
	var checked:Dictionary=compact_v9_flow.prepare_load(count,sha)
	if not checked.get("ok",false):
		transition_pending=false;restore_title_after_failed_transition("未能讀取城區攻防存檔。");return
	transition_pending=false
	# Storage may have changed while the title was released. Never apply a
	# decoded candidate unless the currently selected bytes still match.
	if compact_v9_flow.still_selected(count,sha) and _apply_realm_session(checked):
		if is_instance_valid(pause_ui):pause_ui.show_load_result()
		set_process(true)
	else:restore_title_after_failed_transition("未能讀取，請再試。")
func request_compact_v9_return():
	if not compact_v9_slot_active() or not match_paused or transition_pending or title_active or not is_instance_valid(pause_ui) or not is_instance_valid(pause_ui.save_button) or pause_ui.save_button.disabled:return
	transition_pending=true;finish_compact_v9_return.call_deferred()
func finish_compact_v9_return():
	if not compact_v9_slot_active() or not transition_pending or not match_paused:return
	_finish_private_compact_return()
const SatelliteModel=preload("res://frontier_compact_satellite_match.gd")
const SatelliteGeometry=preload("res://frontier_satellite_geometry_contract.gd")
const CompactV8Title=preload("res://frontier_compact_v8_title.gd")
const CompactV8AI=preload("res://frontier_realm_compact_fortified_sequential_ai.gd")
const CompactV8Flow=preload("res://frontier_compact_v8_save_flow.gd")
const Scope8=preload("res://frontier_compact_v8_scope.gd")
const V8Session=preload("res://frontier_compact_v7_sequential_siege_typed_path_session_checkpoint.gd")
var compact_v8_flow=CompactV8Flow.new()
var compact_v8_title:RefCounted
var compact_v8_new_requested:=false
func compact_v8_ui_enabled()->bool:return Scope8.enabled()
func compact_v8_slot_active()->bool:
	return compact_v8_ui_enabled() and realm_difficulty=="normal" and Scope8.controller(sim,bots)
func compact_v8_header_present(count:int)->bool:
	if not compact_v8_ui_enabled() or count not in [2,4,6]:return false
	var r:Dictionary=compact_v8_flow.slots[count].read_slot()
	return r.get("ok",false) and r.get("text","") is String and not r.text.is_empty()
# Menu presence is a non-authorizing hint only. Full strict decode occurs
# on the exact selected SHA in prepare_load, never when drawing a selector.
func compact_v8_continue_hint(count:int)->Dictionary:
	if not compact_v8_ui_enabled() or count not in [2,4,6]:return {}
	return compact_v8_flow.continue_hint(count)
func compact_v8_descriptor(count:int)->Dictionary:
	if not compact_v8_ui_enabled() or count not in [2,4,6]:return {}
	var r:Dictionary=compact_v8_flow.verified_descriptor(count)
	return {"sha":r.sha,"count":count} if r.get("ok",false) and not r.get("text","").is_empty() and r.get("count",0)==count and r.get("kind","")==V8Session.SequentialKind else {}
func request_compact_v8_new(count:int):
	if not compact_v8_ui_enabled() or not title_active or transition_pending or count not in [2,4,6] or compact_v8_title==null:return
	compact_v8_title.close_selector();transition_pending=true
	finish_compact_v8_new.call_deferred(count)
func finish_compact_v8_new(count:int):
	if not compact_v8_ui_enabled() or not title_active or not transition_pending:return
	if not await release_title_world_for_transition("正在建立城區攻防..."):
		transition_pending=false;restore_title_after_failed_transition("未能開始，請再試。");return
	transition_pending=false;realm_difficulty="normal";compact_v8_new_requested=true
	var opened:=open_map(count,"grand_estates_realm","stronghold","belt","plain",0,MatchModel.VALLEY_COMPACT_HALL_COMBAT,CompactV7Model.FORTIFIED_PROFILE,CompactV2Layout.identity_for(count))
	compact_v8_new_requested=false
	if opened:set_process(true)
	else:restore_title_after_failed_transition("未能開始，請再試。")
func request_compact_v8_continue(count:int,sha:String):
	if not compact_v8_ui_enabled() or not title_active or transition_pending or count not in [2,4,6] or compact_v8_title==null or sha.length()!=64 or not sha.is_valid_hex_number(false) or sha!=sha.to_lower():return
	compact_v8_title.close_selector();transition_pending=true
	finish_compact_v8_continue.call_deferred(count,sha)
func finish_compact_v8_continue(count:int,sha:String):
	if not compact_v8_ui_enabled() or not title_active or not transition_pending:return
	# Existing real title modal is mounted and two renderer frames are
	# actually drawn before the only expensive strict V8 decode. Releasing
	# the title world first also avoids holding both terrain worlds in Web.
	if not await release_title_world_for_transition("正在讀取城區攻防..."):
		transition_pending=false;restore_title_after_failed_transition("未能讀取，請再試。");return
	if not compact_v8_ui_enabled() or not title_active or not transition_pending:
		transition_pending=false;restore_title_after_failed_transition("未能讀取，請再試。");return
	var checked:Dictionary=compact_v8_flow.prepare_load(count,sha)
	if not checked.get("ok",false):
		transition_pending=false;restore_title_after_failed_transition("未能讀取城區攻防存檔。");return
	transition_pending=false
	# Storage may have changed while the title was released. Never apply a
	# decoded candidate unless the currently selected bytes still match.
	if compact_v8_flow.still_selected(count,sha) and _apply_realm_session(checked):
		if is_instance_valid(pause_ui):pause_ui.show_load_result()
		set_process(true)
	else:restore_title_after_failed_transition("未能讀取，請再試。")
func request_compact_v8_return():
	if not compact_v8_slot_active() or not match_paused or transition_pending or title_active or not is_instance_valid(pause_ui) or not is_instance_valid(pause_ui.save_button) or pause_ui.save_button.disabled:return
	transition_pending=true;finish_compact_v8_return.call_deferred()
func finish_compact_v8_return():
	if not compact_v8_slot_active() or not transition_pending or not match_paused:return
	_finish_private_compact_return()
const CompactV7Title=preload("res://frontier_compact_v7_title.gd")
const CompactV7AI=preload("res://frontier_realm_compact_fortified_ai.gd")
const CompactV7Model=preload("res://frontier_compact_fortified_match.gd")
const CompactV7Flow=preload("res://frontier_compact_v7_save_flow.gd")
const Scope7=preload("res://frontier_compact_v7_scope.gd")
const V7Session=preload("res://frontier_compact_v7_fortified_session_checkpoint.gd")
var compact_v7_flow=CompactV7Flow.new()
var compact_v7_title:RefCounted
var compact_v7_new_requested:=false
func compact_v7_ui_enabled()->bool:return Scope7.enabled()
func compact_v7_slot_active()->bool:
	return compact_v7_ui_enabled() and realm_difficulty=="normal" and Scope7.controller(sim,bots)
func compact_v7_header_present(count:int)->bool:
	if not compact_v7_ui_enabled() or count not in [2,4,6]:return false
	var r:Dictionary=compact_v7_flow.slots[count].read_slot()
	return r.get("ok",false) and r.get("text","") is String and not r.text.is_empty()
# Menu presence is a non-authorizing hint only. Full strict decode occurs
# on the exact selected SHA in prepare_load, never when drawing a selector.
func compact_v7_continue_hint(count:int)->Dictionary:
	if not compact_v7_ui_enabled() or count not in [2,4,6]:return {}
	return compact_v7_flow.continue_hint(count)
func compact_v7_descriptor(count:int)->Dictionary:
	if not compact_v7_ui_enabled() or count not in [2,4,6]:return {}
	var r:Dictionary=compact_v7_flow.verified_descriptor(count)
	return {"sha":r.sha,"count":count} if r.get("ok",false) and not r.get("text","").is_empty() and r.get("count",0)==count and r.get("kind","")==V7Session.V7Kind else {}
func request_compact_v7_new(count:int):
	if not compact_v7_ui_enabled() or not title_active or transition_pending or count not in [2,4,6] or compact_v7_title==null:return
	compact_v7_title.close_selector();transition_pending=true
	finish_compact_v7_new.call_deferred(count)
func finish_compact_v7_new(count:int):
	if not compact_v7_ui_enabled() or not title_active or not transition_pending:return
	if not await release_title_world_for_transition("正在建立城區攻防..."):
		transition_pending=false;restore_title_after_failed_transition("未能開始，請再試。");return
	transition_pending=false;realm_difficulty="normal";compact_v7_new_requested=true
	var opened:=open_map(count,"grand_estates_realm","stronghold","belt","plain",0,MatchModel.VALLEY_COMPACT_HALL_COMBAT,CompactV7Model.FORTIFIED_PROFILE,CompactV2Layout.identity_for(count))
	compact_v7_new_requested=false
	if opened:set_process(true)
	else:restore_title_after_failed_transition("未能開始，請再試。")
func request_compact_v7_continue(count:int,sha:String):
	if not compact_v7_ui_enabled() or not title_active or transition_pending or count not in [2,4,6] or compact_v7_title==null or sha.length()!=64 or not sha.is_valid_hex_number(false) or sha!=sha.to_lower():return
	compact_v7_title.close_selector();transition_pending=true
	finish_compact_v7_continue.call_deferred(count,sha)
func finish_compact_v7_continue(count:int,sha:String):
	if not compact_v7_ui_enabled() or not title_active or not transition_pending:return
	# Existing real title modal is mounted and two renderer frames are
	# actually drawn before the only expensive strict V6 decode. Releasing
	# the title world first also avoids holding both terrain worlds in Web.
	if not await release_title_world_for_transition("正在讀取城區攻防..."):
		transition_pending=false;restore_title_after_failed_transition("未能讀取，請再試。");return
	if not compact_v7_ui_enabled() or not title_active or not transition_pending:
		transition_pending=false;restore_title_after_failed_transition("未能讀取，請再試。");return
	var checked:Dictionary=compact_v7_flow.prepare_load(count,sha)
	if not checked.get("ok",false):
		transition_pending=false;restore_title_after_failed_transition("未能讀取城區攻防存檔。");return
	transition_pending=false
	# Storage may have changed while the title was released. Never apply a
	# decoded candidate unless the currently selected bytes still match.
	if compact_v7_flow.still_selected(count,sha) and _apply_realm_session(checked):
		if is_instance_valid(pause_ui):pause_ui.show_load_result()
		set_process(true)
	else:restore_title_after_failed_transition("未能讀取，請再試。")
func request_compact_v7_return():
	if not compact_v7_slot_active() or not match_paused or transition_pending or title_active or not is_instance_valid(pause_ui) or not is_instance_valid(pause_ui.save_button) or pause_ui.save_button.disabled:return
	transition_pending=true;finish_compact_v7_return.call_deferred()
func finish_compact_v7_return():
	if not compact_v7_slot_active() or not transition_pending or not match_paused:return
	_finish_private_compact_return()
const CompactV6Title=preload("res://frontier_compact_v6_title.gd")
const CompactV6AI=preload("res://frontier_realm_compact_doctrine_ai.gd")
const CompactV6Model=preload("res://frontier_compact_doctrine_match.gd")
const CompactV6Flow=preload("res://frontier_compact_v6_save_flow.gd")
const Scope6=preload("res://frontier_compact_v6_scope.gd")
const V6Session=preload("res://frontier_compact_v6_doctrine_session_checkpoint.gd")
const DoctrineControls=preload("res://frontier_grand_doctrine_controls.gd")
var compact_v6_flow=CompactV6Flow.new()
var compact_v6_title:RefCounted
var compact_v6_new_requested:=false
func compact_v6_ui_enabled()->bool:return Scope6.enabled()
func compact_v6_slot_active()->bool:
	return compact_v6_ui_enabled() and realm_difficulty=="normal" and Scope6.controller(sim,bots)
func fortified_field_hud_active()->bool:return V7FieldHUD.active(self) or ((compact_v8_slot_active() or compact_v9_slot_active()) and r109_command_folio())
func compact_doctrine_mechanics_active()->bool:return compact_v6_slot_active() or compact_v7_slot_active() or compact_v8_slot_active() or compact_v9_slot_active()
func compact_unified_mechanics_active()->bool:return compact_v5_slot_active() or compact_doctrine_mechanics_active()
func compact_v6_history_present()->bool:
	if not Scope6.product_enabled():return false
	for count:int in [2,4,6]:
		if not compact_v5_continue_hint(count).is_empty():return true
	return compact_v5_history_present()
func compact_v6_history_descriptor(ver:int,count:int)->Dictionary:
	if not Scope6.product_enabled():return {}
	return compact_v5_descriptor(count) if ver==5 else compact_history_descriptor(ver,count)
func request_compact_v6_history_continue(ver:int,count:int,sha:String):
	if not Scope6.product_enabled() or not title_active or transition_pending or compact_v6_title==null or ver not in [2,3,4,5] or count not in [2,4,6] or sha.length()!=64 or not sha.is_valid_hex_number(false) or sha!=sha.to_lower():return
	compact_v6_title.close_selector();transition_pending=true
	if ver==5:finish_compact_v5_continue.call_deferred(count,sha)
	elif ver==4:finish_compact_v4_continue.call_deferred(count,sha)
	elif ver==3:finish_compact_v3_continue.call_deferred(count,sha)
	else:finish_compact_v2_continue.call_deferred(count,sha)
func compact_v6_header_present(count:int)->bool:
	if not compact_v6_ui_enabled() or count not in [2,4,6]:return false
	var r:Dictionary=compact_v6_flow.slots[count].read_slot()
	return r.get("ok",false) and r.get("text","") is String and not r.text.is_empty()
# Menu presence is a non-authorizing hint only. Full strict decode occurs
# on the exact selected SHA in prepare_load, never when drawing a selector.
func compact_v6_continue_hint(count:int)->Dictionary:
	if not compact_v6_ui_enabled() or count not in [2,4,6]:return {}
	return compact_v6_flow.continue_hint(count)
func compact_v6_descriptor(count:int)->Dictionary:
	if not compact_v6_ui_enabled() or count not in [2,4,6]:return {}
	var r:Dictionary=compact_v6_flow.verified_descriptor(count)
	return {"sha":r.sha,"count":count} if r.get("ok",false) and not r.get("text","").is_empty() and r.get("count",0)==count and r.get("kind","")==V6Session.V6Kind else {}
func request_compact_v6_new(count:int):
	if not compact_v6_ui_enabled() or not title_active or transition_pending or count not in [2,4,6] or compact_v6_title==null:return
	compact_v6_title.close_selector();transition_pending=true
	finish_compact_v6_new.call_deferred(count)
func finish_compact_v6_new(count:int):
	if not compact_v6_ui_enabled() or not title_active or not transition_pending:return
	if not await release_title_world_for_transition("正在建立城區攻防..."):
		transition_pending=false;restore_title_after_failed_transition("未能開始，請再試。");return
	transition_pending=false;realm_difficulty="normal";compact_v6_new_requested=true
	var opened:=open_map(count,"grand_estates_realm","stronghold","belt","plain",0,MatchModel.VALLEY_COMPACT_HALL_COMBAT,CompactV6Model.DOCTRINE_PROFILE,CompactV2Layout.identity_for(count))
	compact_v6_new_requested=false
	if opened:set_process(true)
	else:restore_title_after_failed_transition("未能開始，請再試。")
func request_compact_v6_continue(count:int,sha:String):
	if not compact_v6_ui_enabled() or not title_active or transition_pending or count not in [2,4,6] or compact_v6_title==null or sha.length()!=64 or not sha.is_valid_hex_number(false) or sha!=sha.to_lower():return
	compact_v6_title.close_selector();transition_pending=true
	finish_compact_v6_continue.call_deferred(count,sha)
func finish_compact_v6_continue(count:int,sha:String):
	if not compact_v6_ui_enabled() or not title_active or not transition_pending:return
	# Existing real title modal is mounted and two renderer frames are
	# actually drawn before the only expensive strict V6 decode. Releasing
	# the title world first also avoids holding both terrain worlds in Web.
	if not await release_title_world_for_transition("正在讀取城區攻防..."):
		transition_pending=false;restore_title_after_failed_transition("未能讀取，請再試。");return
	if not compact_v6_ui_enabled() or not title_active or not transition_pending:
		transition_pending=false;restore_title_after_failed_transition("未能讀取，請再試。");return
	var checked:Dictionary=compact_v6_flow.prepare_load(count,sha)
	if not checked.get("ok",false):
		transition_pending=false;restore_title_after_failed_transition("未能讀取城區攻防存檔。");return
	transition_pending=false
	# Storage may have changed while the title was released. Never apply a
	# decoded candidate unless the currently selected bytes still match.
	if compact_v6_flow.still_selected(count,sha) and _apply_realm_session(checked):
		if is_instance_valid(pause_ui):pause_ui.show_load_result()
		set_process(true)
	else:restore_title_after_failed_transition("未能讀取，請再試。")
func request_compact_v6_return():
	if not compact_v6_slot_active() or not match_paused or transition_pending or title_active or not is_instance_valid(pause_ui) or not is_instance_valid(pause_ui.save_button) or pause_ui.save_button.disabled:return
	transition_pending=true;finish_compact_v6_return.call_deferred()
func finish_compact_v6_return():
	if not compact_v6_slot_active() or not transition_pending or not match_paused:return
	_finish_private_compact_return()
const CompactV5Title=preload("res://frontier_compact_v5_title.gd")
const CompactV5AI=preload("res://frontier_realm_compact_unified_ai.gd")
const CompactV5Model=preload("res://frontier_compact_storehouse_match.gd")
const CompactV5Flow=preload("res://frontier_compact_v5_save_flow.gd")
const Scope5=preload("res://frontier_compact_v5_scope.gd")
const StorehouseArt=preload("res://frontier_realm_storehouse_art.gd")
const V5Session=preload("res://frontier_compact_v5_unified_session_checkpoint.gd")
var compact_v5_flow=CompactV5Flow.new()
var compact_v5_title:RefCounted
var compact_v5_new_requested:=false
var storehouse_button:Button
func compact_v5_ui_enabled()->bool:return Scope5.enabled()
func compact_v5_slot_active()->bool:
	return compact_v5_ui_enabled() and realm_difficulty=="normal" and Scope5.controller(sim,bots)
func compact_fortification_context_active()->bool:return compact_v4_slot_active() or compact_unified_mechanics_active()
func compact_v5_header_present(count:int)->bool:
	if not compact_v5_ui_enabled() or count not in [2,4,6]:return false
	var r:Dictionary=compact_v5_flow.slots[count].read_slot()
	return r.get("ok",false) and r.get("text","") is String and not r.text.is_empty()
# Menu presence is a non-authorizing hint only. Full strict decode occurs
# on the exact selected SHA in prepare_load, never when drawing a selector.
func compact_v5_continue_hint(count:int)->Dictionary:
	if not compact_v5_ui_enabled() or count not in [2,4,6]:return {}
	return compact_v5_flow.continue_hint(count)
func compact_v5_descriptor(count:int)->Dictionary:
	if not compact_v5_ui_enabled() or count not in [2,4,6]:return {}
	var r:Dictionary=compact_v5_flow.verified_descriptor(count)
	return {"sha":r.sha,"count":count} if r.get("ok",false) and not r.get("text","").is_empty() and r.get("count",0)==count and r.get("kind","")==V5Session.UnifiedKind else {}
func compact_v5_history_present()->bool:
	if not Scope5.product_enabled():return false
	for count:int in [2,4,6]:
		for slot in [compact_v2_flow.slots[count],compact_v3_flow.slots[count],compact_v4_flow.slots[count]]:
			var r:Dictionary=slot.read_slot()
			if r.get("ok",false) and not r.get("text","").is_empty():return true
	return false
func compact_history_descriptor(ver:int,count:int)->Dictionary:
	if not Scope5.product_enabled():return {}
	return compact_v2_descriptor(count) if ver==2 else (compact_v3_descriptor(count) if ver==3 else (compact_v4_descriptor(count) if ver==4 else {}))
func request_compact_history_continue(ver:int,count:int,sha:String):
	if not Scope5.product_enabled() or not title_active or transition_pending or compact_v5_title==null or ver not in [2,3,4] or count not in [2,4,6] or sha.length()!=64 or not sha.is_valid_hex_number(false) or sha!=sha.to_lower():return
	compact_v5_title.close_selector();transition_pending=true
	if ver==2:finish_compact_v2_continue.call_deferred(count,sha)
	elif ver==3:finish_compact_v3_continue.call_deferred(count,sha)
	else:finish_compact_v4_continue.call_deferred(count,sha)
func request_compact_v5_new(count:int):
	if not compact_v5_ui_enabled() or not title_active or transition_pending or count not in [2,4,6] or compact_v5_title==null:return
	compact_v5_title.close_selector();transition_pending=true
	finish_compact_v5_new.call_deferred(count)
func finish_compact_v5_new(count:int):
	if not compact_v5_ui_enabled() or not title_active or not transition_pending:return
	if not await release_title_world_for_transition("正在建立城區攻防..."):
		transition_pending=false;restore_title_after_failed_transition("未能開始，請再試。");return
	transition_pending=false;realm_difficulty="normal";compact_v5_new_requested=true
	var opened:=open_map(count,"grand_estates_realm","stronghold","belt","plain",0,MatchModel.VALLEY_COMPACT_HALL_COMBAT,CompactV5Model.STOREHOUSE_PROFILE,CompactV2Layout.identity_for(count))
	compact_v5_new_requested=false
	if opened:set_process(true)
	else:restore_title_after_failed_transition("未能開始，請再試。")
func request_compact_v5_continue(count:int,sha:String):
	if not compact_v5_ui_enabled() or not title_active or transition_pending or count not in [2,4,6] or compact_v5_title==null or sha.length()!=64 or not sha.is_valid_hex_number(false) or sha!=sha.to_lower():return
	compact_v5_title.close_selector();transition_pending=true
	finish_compact_v5_continue.call_deferred(count,sha)
func finish_compact_v5_continue(count:int,sha:String):
	if not compact_v5_ui_enabled() or not title_active or not transition_pending:return
	# Existing real title modal is mounted and two renderer frames are
	# actually drawn before the only expensive strict V5 decode. Releasing
	# the title world first also avoids holding both terrain worlds in Web.
	if not await release_title_world_for_transition("正在讀取城區攻防..."):
		transition_pending=false;restore_title_after_failed_transition("未能讀取，請再試。");return
	if not compact_v5_ui_enabled() or not title_active or not transition_pending:
		transition_pending=false;restore_title_after_failed_transition("未能讀取，請再試。");return
	var checked:Dictionary=compact_v5_flow.prepare_load(count,sha)
	if not checked.get("ok",false):
		transition_pending=false;restore_title_after_failed_transition("未能讀取城區攻防存檔。");return
	transition_pending=false
	# Storage may have changed while the title was released. Never apply a
	# decoded candidate unless the currently selected bytes still match.
	if compact_v5_flow.still_selected(count,sha) and _apply_realm_session(checked):
		if is_instance_valid(pause_ui):pause_ui.show_load_result()
		set_process(true)
	else:restore_title_after_failed_transition("未能讀取，請再試。")
func request_compact_v5_return():
	if not compact_v5_slot_active() or not match_paused or transition_pending or title_active or not is_instance_valid(pause_ui) or not is_instance_valid(pause_ui.save_button) or pause_ui.save_button.disabled:return
	transition_pending=true;finish_compact_v5_return.call_deferred()
func finish_compact_v5_return():
	if not compact_v5_slot_active() or not transition_pending or not match_paused:return
	_finish_private_compact_return()
const CompactV4Title=preload("res://frontier_compact_v4_title.gd")
const CompactV4AI=preload("res://frontier_realm_compact_fortification_ai.gd")
const CompactV4Flow=preload("res://frontier_compact_v4_save_flow.gd")
var compact_v4_flow=CompactV4Flow.new()
var compact_v4_title:RefCounted
var compact_v4_new_requested:=false
# Explicit opt-in only. No-args R130 stays its exact V3 product.
const Scope4=preload("res://frontier_compact_v4_scope.gd")
func compact_v4_ui_enabled()->bool:return Scope4.enabled()
func compact_v4_product_entry_enabled()->bool:return compact_v4_ui_enabled()
func compact_v4_product_match_active()->bool:return compact_v4_slot_active()
func compact_v4_slot_active()->bool:
	return compact_v4_ui_enabled() and CompactV2Layout.valid_model(sim) and realm_difficulty=="normal" and bots!=null and bots.get_script()==CompactV4AI
# UI label presence only. Never authorize Continue or an overwrite.
# Exact header, compressed checksum and canonical transport are checked
# without a second full typed model/controller decode in save/resume.
func compact_v4_header_present(count:int)->bool:
	if not compact_v4_ui_enabled() or count not in [2,4,6]:return false
	var r:Dictionary=compact_v4_flow.slots[count].read_slot()
	return r.get("ok",false) and r.get("text","") is String and not r.text.is_empty()
func compact_v4_descriptor(count:int)->Dictionary:
	if not compact_v4_ui_enabled() or count not in [2,4,6]:return {}
	var found:Dictionary=compact_v4_flow.verified_descriptor(count)
	if not found.get("ok",false) or found.get("text","").is_empty() or found.get("kind","")!="compact_territorial_fortification" or found.get("count",0)!=count or not CompactV2Layout.valid_identity(found.get("identity",""),count):return {}
	return {"sha":found.sha,"count":count}
func request_compact_v4_new(count:int):
	if not Scope4.debug_enabled() or not title_active or transition_pending or count not in [2,4,6] or compact_v4_title==null:return
	compact_v4_title.close_selector()
	transition_pending=true
	finish_compact_v4_new.call_deferred(count)
func finish_compact_v4_new(count:int):
	if not compact_v4_ui_enabled() or not title_active or not transition_pending:return
	if not await release_title_world_for_transition("正在建立林場攻防..."):
		transition_pending=false
		restore_title_after_failed_transition("未能開始，請再試。")
		return
	transition_pending=false
	realm_difficulty="normal"
	compact_v4_new_requested=true
	var opened:=open_map(count,"grand_estates_realm","stronghold","belt","plain",0,MatchModel.VALLEY_COMPACT_HALL_COMBAT,"standard",CompactV2Layout.identity_for(count))
	compact_v4_new_requested=false
	if opened:set_process(true)
	else:restore_title_after_failed_transition("未能開始，請再試。")
func request_compact_v4_continue(count:int,expected_sha:String):
	if not compact_v4_ui_enabled() or not title_active or transition_pending or count not in [2,4,6] or compact_v4_title==null or expected_sha.length()!=64 or not expected_sha.is_valid_hex_number(false) or expected_sha!=expected_sha.to_lower():return
	compact_v4_title.close_selector()
	transition_pending=true
	finish_compact_v4_continue.call_deferred(count,expected_sha)
func finish_compact_v4_continue(count:int,expected_sha:String):
	if not compact_v4_ui_enabled() or not title_active or not transition_pending:return
	var checked:Dictionary=compact_v4_flow.prepare_load(count,expected_sha)
	if not checked.get("ok",false):
		transition_pending=false
		title_screen.show_menu("未能讀取城區攻防存檔。")
		return
	if not await release_title_world_for_transition("正在讀取城區攻防..."):
		transition_pending=false
		restore_title_after_failed_transition("未能讀取，請再試。")
		return
	transition_pending=false
	var current:Dictionary=compact_v4_flow.slots[count].read_slot()
	if current.get("ok",false) and current.get("text","").sha256_text()==expected_sha and CompactV2Layout.valid_model(checked.model) and checked.bot.get_script()==CompactV4AI and _apply_realm_session(checked):
		if is_instance_valid(pause_ui):pause_ui.show_load_result()
		set_process(true)
	else:restore_title_after_failed_transition("未能讀取，請再試。")
func request_compact_v4_return():
	if not compact_v4_slot_active() or not match_paused or transition_pending or title_active or not is_instance_valid(pause_ui) or not is_instance_valid(pause_ui.save_button) or pause_ui.save_button.disabled:return
	transition_pending=true
	finish_compact_v4_return.call_deferred()
func finish_compact_v4_return():
	if not compact_v4_slot_active() or not transition_pending or not match_paused:return
	_finish_private_compact_return()
const CompactV3Title=preload("res://frontier_compact_v3_title.gd")
const CompactV3AI=preload("res://frontier_realm_compact_recovery_ai.gd")
const CompactV3Flow=preload("res://frontier_compact_v3_save_flow.gd")
var compact_v3_flow=CompactV3Flow.new()
var compact_v3_title:RefCounted
var compact_v3_new_requested:=false
# Candidate-only product identity. Setting this source gate true is NOT
# publication, GitHub authorization, migration, or a new save/controller format.
const R130_COMPACT_PRODUCT_BUILD:="r130-compact-v3-r128-product-candidate"
const R130_COMPACT_PRODUCT_READY:=true
func compact_v3_debug_ui_enabled()->bool:return "--compact-v3-timber-ui" in OS.get_cmdline_user_args()
func compact_v3_product_entry_enabled()->bool:
	var args:=OS.get_cmdline_user_args()
	# Keep old explicit v2 and v3 research launch paths independent. The
	# ordinary no-debug product entry alone activates the qualified art/HUD.
	return R130_COMPACT_PRODUCT_READY and CompactV2Layout.STORAGE_READY and "--compact-v4-fortification-ui" not in args and not compact_v3_debug_ui_enabled() and "--compact-v2-ui" not in args and "--legacy-classic" not in args
func compact_v3_ui_enabled()->bool:
	return compact_v3_debug_ui_enabled() or compact_v3_product_entry_enabled()
func compact_v3_product_match_active()->bool:
	return compact_v3_product_entry_enabled() and compact_v3_slot_active()
func compact_v2_slot_active()->bool:
	return compact_v2_ui_enabled() and CompactV2Layout.valid_model(sim) and realm_difficulty=="normal" and bots!=null and bots.get_script()==RealmNormalAI
func compact_v3_slot_active()->bool:
	return compact_v3_ui_enabled() and CompactV2Layout.valid_model(sim) and realm_difficulty=="normal" and bots!=null and bots.get_script()==CompactV3AI
# UI label presence only. Never authorize Continue or an overwrite.
# Exact header, compressed checksum and canonical transport are checked
# without a second full typed model/controller decode in save/resume.
func compact_v3_header_present(count:int)->bool:
	if not compact_v3_ui_enabled() or count not in [2,4,6]:return false
	var r:Dictionary=compact_v3_flow.slots[count].read_slot()
	return r.get("ok",false) and r.get("text","") is String and not r.text.is_empty()
func compact_v3_descriptor(count:int)->Dictionary:
	if not compact_v3_ui_enabled() or count not in [2,4,6]:return {}
	var found:Dictionary=compact_v3_flow.verified_descriptor(count)
	if not found.get("ok",false) or found.get("text","").is_empty() or found.get("kind","")!="compact_sustainable_timber" or found.get("count",0)!=count or not CompactV2Layout.valid_identity(found.get("identity",""),count):return {}
	return {"sha":found.sha,"count":count}
func request_compact_v3_new(count:int):
	if not compact_v3_ui_enabled() or not title_active or transition_pending or count not in [2,4,6] or compact_v3_title==null:return
	compact_v3_title.close_selector()
	transition_pending=true
	finish_compact_v3_new.call_deferred(count)
func finish_compact_v3_new(count:int):
	if not compact_v3_ui_enabled() or not title_active or not transition_pending:return
	if not await release_title_world_for_transition("正在建立林場攻防..."):
		transition_pending=false
		restore_title_after_failed_transition("未能開始，請再試。")
		return
	transition_pending=false
	realm_difficulty="normal"
	compact_v3_new_requested=true
	var opened:=open_map(count,"grand_estates_realm","stronghold","belt","plain",0,MatchModel.VALLEY_COMPACT_HALL_COMBAT,"standard",CompactV2Layout.identity_for(count))
	compact_v3_new_requested=false
	if opened:set_process(true)
	else:restore_title_after_failed_transition("未能開始，請再試。")
func request_compact_v3_continue(count:int,expected_sha:String):
	if not compact_v3_ui_enabled() or not title_active or transition_pending or count not in [2,4,6] or expected_sha.length()!=64:return
	compact_v3_title.close_selector()
	transition_pending=true
	finish_compact_v3_continue.call_deferred(count,expected_sha)
func finish_compact_v3_continue(count:int,expected_sha:String):
	if not compact_v3_ui_enabled() or not title_active or not transition_pending:return
	var checked:Dictionary=compact_v3_flow.prepare_load(count,expected_sha)
	if not checked.get("ok",false):
		transition_pending=false
		title_screen.show_menu("未能讀取城區攻防存檔。")
		return
	if not await release_title_world_for_transition("正在讀取城區攻防..."):
		transition_pending=false
		restore_title_after_failed_transition("未能讀取，請再試。")
		return
	transition_pending=false
	var current:Dictionary=compact_v3_flow.slots[count].read_slot()
	if current.get("ok",false) and current.get("text","").sha256_text()==expected_sha and CompactV2Layout.valid_model(checked.model) and checked.bot.get_script()==CompactV3AI and _apply_realm_session(checked):
		if is_instance_valid(pause_ui):pause_ui.show_load_result()
		set_process(true)
	else:restore_title_after_failed_transition("未能讀取，請再試。")
func request_compact_v3_return():
	if not compact_v3_slot_active() or not match_paused or transition_pending or title_active or not is_instance_valid(pause_ui) or not is_instance_valid(pause_ui.save_button) or pause_ui.save_button.disabled:return
	transition_pending=true
	finish_compact_v3_return.call_deferred()
func finish_compact_v3_return():
	if not compact_v3_slot_active() or not transition_pending or not match_paused:return
	_finish_private_compact_return()
var compact_v2_flow=CompactV2Flow.new()
var compact_v2_title:RefCounted
func compact_v2_ui_enabled()->bool:return CompactV2Layout.STORAGE_READY and ("--compact-v2-ui" in OS.get_cmdline_user_args() or Scope5.product_enabled())
func mount_compact_v2_title():
	compact_v9_title=null;compact_v8_title=null;compact_v7_title=null;compact_v6_title=null;compact_v5_title=null;compact_v4_title=null;compact_v3_title=null;compact_v2_title=null
	if compact_v9_ui_enabled() and title_active and title_screen!=null:
		compact_v9_title=CompactV9Title.new();compact_v9_title.mount(self);return
	if compact_v8_ui_enabled() and title_active and title_screen!=null:
		compact_v8_title=CompactV8Title.new();compact_v8_title.mount(self);return
	if compact_v7_ui_enabled() and title_active and title_screen!=null:
		compact_v7_title=CompactV7Title.new();compact_v7_title.mount(self);return
	if compact_v6_ui_enabled() and title_active and title_screen!=null:
		compact_v6_title=CompactV6Title.new();compact_v6_title.mount(self);return
	if compact_v5_ui_enabled() and title_active and title_screen!=null:
		compact_v5_title=CompactV5Title.new();compact_v5_title.mount(self);return
	if Scope4.debug_enabled() and title_active and title_screen!=null:
		compact_v4_title=CompactV4Title.new()
		compact_v4_title.mount(self)
		return
	# Existing explicit research selectors retain their priority; only the
	# separately gated ordinary product path introduces the new choice.
	if compact_v3_ui_enabled() and title_active and title_screen!=null:
		compact_v3_title=CompactV3Title.new()
		compact_v3_title.mount(self)
		return
	if compact_v2_ui_enabled() and title_active and title_screen!=null:
		compact_v2_title=CompactV2Title.new()
		compact_v2_title.mount(self)
func compact_v2_descriptor(count:int)->Dictionary:
	if not compact_v2_ui_enabled() or count not in [2,4,6]:return {}
	var found:Dictionary=compact_v2_flow.verified_descriptor(count)
	if not found.get("ok",false) or found.get("text","").is_empty():return {}
	return {"sha":found.sha,"count":count}
func request_compact_v2_new(count:int):
	if not compact_v2_ui_enabled() or not title_active or transition_pending or count not in [2,4,6] or compact_v2_title==null:return
	compact_v2_title.close_selector()
	transition_pending=true
	finish_compact_v2_new.call_deferred(count)
func finish_compact_v2_new(count:int):
	if not compact_v2_ui_enabled() or not title_active or not transition_pending:return
	if not await release_title_world_for_transition("正在建立城區攻防..."):
		transition_pending=false
		restore_title_after_failed_transition("未能開始，請再試。")
		return
	transition_pending=false
	realm_difficulty="normal"
	if open_map(count,"grand_estates_realm","stronghold","belt","plain",0,MatchModel.VALLEY_COMPACT_HALL_COMBAT,"standard",CompactV2Layout.identity_for(count)):set_process(true)
	else:restore_title_after_failed_transition("未能開始，請再試。")
func request_compact_v2_continue(count:int,expected_sha:String):
	if not compact_v2_ui_enabled() or not title_active or transition_pending or count not in [2,4,6] or expected_sha.length()!=64:return
	compact_v2_title.close_selector()
	transition_pending=true
	finish_compact_v2_continue.call_deferred(count,expected_sha)
func finish_compact_v2_continue(count:int,expected_sha:String):
	if not compact_v2_ui_enabled() or not title_active or not transition_pending:return
	var checked:Dictionary=compact_v2_flow.prepare_load(count,expected_sha)
	if not checked.get("ok",false):
		transition_pending=false
		title_screen.show_menu("未能讀取城區攻防存檔。")
		return
	if not await release_title_world_for_transition("正在讀取城區攻防..."):
		transition_pending=false
		restore_title_after_failed_transition("未能讀取，請再試。")
		return
	transition_pending=false
	var current:Dictionary=compact_v2_flow.slots[count].read_slot()
	if current.get("ok",false) and current.get("text","").sha256_text()==expected_sha and CompactV2Layout.valid_model(checked.model) and _apply_realm_session(checked):
		if is_instance_valid(pause_ui):pause_ui.show_load_result()
		set_process(true)
	else:restore_title_after_failed_transition("未能讀取，請再試。")
func request_compact_v2_return():
	if not compact_v2_slot_active() or not match_paused or transition_pending or title_active or not is_instance_valid(pause_ui) or not is_instance_valid(pause_ui.save_button) or pause_ui.save_button.disabled:return
	# Explicit return never performs an implicit save.
	transition_pending=true
	finish_compact_v2_return.call_deferred()
func finish_compact_v2_return():
	if not compact_v2_slot_active() or not transition_pending or not match_paused:return
	_finish_private_compact_return()
func _finish_private_compact_return():
	set_process(false)
	if practice_guide!=null:practice_guide.dispose();practice_guide=null
	if sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
	if is_instance_valid(world):remove_child(world);world.free()
	for level in get_children():
		if level is CanvasLayer:remove_child(level);level.free()
	debrief=null;pause_ui=null;expanded_map=null;compact_hall_feedback=null
	sim=MatchModel.new();bots=null;match_paused=false;clock_remainder=0.;end_announced=false
	preview_worker_tap.clear();touch.reset();title_active=true;transition_pending=false
	title_screen=LaunchTitle.new();title_screen.mount(self);world=title_screen.world
	mount_compact_v2_title()
	announce_round("霧谷王旗","title")
const COMPACT_HALL_DAMAGE_FEEDBACK_READY:=true
const REALM_HOME_FRAME_READY:=true # isolated presentation qualification
const ConstructionRetreat=preload("res://frontier_construction_retreat_command.gd")
const CONSTRUCTION_RETREAT_UI_READY:=true # isolated qualification only
const DirtySight=preload("res://frontier_dirty_sight.gd")
const TeamAI=preload("res://frontier_team_ai.gd")
const Stronghold=preload("res://frontier_stronghold.gd")
const Settlement=preload("res://frontier_settlement.gd")
const Units=preload("res://frontier_units.gd")
const Locale=preload("res://frontier_locale.gd")
const Flora=preload("res://frontier_flora.gd")
const Woodland=preload("res://frontier_team_woodland.gd")
const BeltPhotoPine=preload("res://frontier_recovery_pine_grove.gd")
const V9WoodlandVolume=preload("res://frontier_v9_woodland_volume.gd")
const TacticalMap=preload("res://frontier_team_minimap.gd")
const ResourceInspection=preload("res://frontier_realm_resource_inspection.gd")
const PracticeGuide=preload("res://frontier_realm_practice_guide.gd")
const V7FieldHUD=preload("res://frontier_v7_field_command_hud.gd")
const V9WarCouncil=preload("res://frontier_v9_war_council.gd")
const V9PauseControl=preload("res://frontier_v9_realm_pause.gd")
const V9TimberHandoff=preload("res://frontier_v9_timber_handoff.gd")
const V9StationaryDefense=preload("res://frontier_v9_stationary_defense.gd")
const V9TacticalFormation=preload("res://frontier_v9_tactical_formation.gd")
const V9DoctrineControls=preload("res://frontier_grand_satellite_doctrine_controls.gd")
const V8WarCouncil=preload("res://frontier_v8_war_council.gd")
const V8DoctrineControls=preload("res://frontier_grand_sequential_doctrine_controls.gd")
const V8PauseControl=preload("res://frontier_v8_realm_pause.gd")
const V7WarCouncil=preload("res://frontier_v7_war_council.gd")
const V7TimberHandoff=preload("res://frontier_v7_timber_handoff.gd")
const V7StationaryDefense=preload("res://frontier_v7_stationary_defense.gd")
const V7TacticalFormation=preload("res://frontier_v7_tactical_formation.gd")
const V7DoctrineControls=preload("res://frontier_grand_fortified_doctrine_controls.gd")
const V7PauseControl=preload("res://frontier_v7_realm_pause.gd")
const V6WarCouncil=preload("res://frontier_v6_war_council.gd")
const V6TimberHandoff=preload("res://frontier_v6_timber_handoff.gd")
const V6StationaryDefense=preload("res://frontier_v6_stationary_defense.gd")
const V6TacticalFormation=preload("res://frontier_v6_tactical_formation.gd")
const PauseControl=preload("res://frontier_realm_pause.gd")
const ExpandedMap=preload("res://frontier_realm_expanded_map.gd")
const RealmMapPalette=preload("res://frontier_realm_tactical_palette.gd")
const Landmark=preload("res://frontier_team_landmark.gd")
const SelectionGesture=preload("res://frontier_team_selection.gd")
const StockArt=preload("res://frontier_team_stock_art.gd")
const SatelliteFieldArt=preload("res://frontier_satellite_field_art.gd")
const Lookout=preload("res://frontier_realm_lookout.gd")
const TowerFX=preload("res://frontier_battle_fx.gd")
const PhotoOre=preload("res://frontier_realm_photo_ore.gd")
const PhotoBerry=preload("res://frontier_realm_photo_berry.gd")
const Terrain=preload("res://frontier_team_terrain.gd")
const ExpansionHint=preload("res://frontier_team_expansion_hint.gd")
const ActorReadability=preload("res://frontier_unit_readability.gd")
const REALM_ACTOR_READABILITY_EXPERIMENT:=true
const REALM_LICENSED_FARMER_READY:=true
# Isolated opt-in presentation qualification; do not activate without raw/visual proof.
const REALM_ACTOR_LIFECYCLE_READY:=true
const DonorPolearm=preload("res://frontier_recovery_armoured_polearm.gd")
const RealmNormalAI=preload("res://frontier_realm_ai.gd")
const RealmRecoveryAI=preload("res://frontier_realm_emergency_forestry_ai.gd")
const RECOVERY_UI_SAVE_READY:=true
const RealmEasyAI=preload("res://frontier_realm_easy_ai.gd")
const RealmCharterEasyAI=preload("res://frontier_realm_charter_easy_ai.gd")
const RealmCharterNormalAI=preload("res://frontier_realm_charter_normal_conservative.gd")
const RealmLobby=preload("res://frontier_realm_lobby.gd")
const GrandControls=preload("res://frontier_grand_controls.gd")
const GrandFarmArt=preload("res://frontier_grand_farm_art.gd")
const MarketArt=preload("res://frontier_market.gd")
const CIVIC_LANDSCAPE_QUALIFIED=true
const CIVIC_SOFT_FOG_QUALIFIED=true
const STRONGHOLD_PRODUCT_PREVIEW=true
const POND_PREVIEW_QUALIFIED=true
const POND_PRODUCT_ROUTE=true
const PondArt=preload("res://frontier_recovery_pond_art.gd")
const HighlandArt=preload("res://frontier_realm_highland_art.gd")
const HIGHLANDS_UI_READY:=true # Qualification-only gate; no public mode until native and save proof.
const DEPOT_UI_SAVE_READY:=true # Independent optional R64 candidate only; no public claim.
const HALL_COMBAT_UI_SAVE_READY:=true # Isolated candidate: actual model, view and three slots qualified; raw lobby gate verification.
const HallArt=preload("res://frontier_production_hall_art.gd")
const RoleFinish=preload("res://frontier_realm_role_finish.gd")
const CompactArchitecture=preload("res://frontier_compact_production_architecture.gd")
# Independently qualified ordinary V5 art, also eligible in exact typed private V6.
const PRODUCT_PAID_HALL_HIERARCHY:=true
const PRODUCT_PAID_ROOF_FREQUENCY:=true
# Separate unqualified material gate; enable only for isolated actual validation.
const PRODUCT_COHERENT_MASONRY:=true
const SilhouetteArt=preload("res://frontier_realm_unit_silhouette_art.gd")
# Ordinary exact typed V5 only. Historic V1–V4 restores use original art;
# debug baseline opt-out is accepted solely with existing V5 private route.
func compact_v5_city_art_enabled()->bool:
	return not staff_overview and compact_v5_slot_active() and not "--compact-v5-art-baseline" in OS.get_cmdline_user_args()
func compact_unified_city_art_enabled()->bool:
	return compact_v5_city_art_enabled() or (not staff_overview and compact_doctrine_mechanics_active())
# Exact typed V5 product only; historical weathered role debug stays unchanged.
const PRODUCT_ARCHER_LOD_ENABLED:=true
func compact_weathered_role_active()->bool:
	return compact_unified_city_art_enabled() or (not staff_overview and "--compact-role-weathered" in OS.get_cmdline_user_args() and compact_v3_slot_active())
func compact_refined_architecture_active()->bool:
	return compact_unified_city_art_enabled()
const TownArt=preload("res://frontier_stronghold_town_art.gd")
# Candidate R95 presentation only. Ordinary standard Realm plain/woodlands;
# no Classic, Charter, highlands, ponds/river, patterns or recovery changes.
const R95_REALM_VISUALS_READY:=true
const R99_IRONWORK_HUD_READY:=true # private qualification only
const R102_CITY_FIELD_FOLIO_READY:=true # private visual/layout gate
const R109_COMMAND_FOLIO_READY:=true # private conditional layout
var warden_paid_house_art:RefCounted
const ConstructionArt=preload("res://frontier_realm_construction_art.gd")
# Isolated private R1 art trial; public source gate remains false pending exact combined qualification.
var enable_construction_stage_art:=true
const Precinct=preload("res://frontier_stronghold_precinct.gd")
const CurtainCompound=preload("res://frontier_realm_curtain_compound.gd")
const TownCourt=preload("res://frontier_realm_town_court.gd")
# Exact ordinary typed V5 only. Separate native A/B modes are fixed source variants.
const PRODUCT_TOWN_BUDGET_MODE="lod_batch"
func compact_town_court_enabled()->bool:
	return compact_unified_city_art_enabled() or (not staff_overview and "--compact-town-court" in OS.get_cmdline_user_args() and compact_v3_slot_active())
# Independently opt-in private art; no old title/menu/match activation.
func compact_curtain_art_enabled()->bool:
	return compact_unified_mechanics_active() or compact_v4_product_match_active() or compact_v3_product_match_active() or ("--compact-curtain-art" in OS.get_cmdline_user_args() and (compact_v2_ui_enabled() or compact_v3_debug_ui_enabled()))
const GrandWoodlotArt=preload("res://frontier_grand_woodlot_art.gd")
const CELL=0.85
# Preserve depression/zoom, rotate horizontal heading 45 degrees.
const CAMERA_OFFSET:=Vector3(26.1629509,49.0,26.1629509)
# Realm skirmish: 45-degree yaw AND elevation, retaining zoom and world scale.
const REALM_CAMERA_OFFSET:=Vector3(26.1629509,37.0,26.1629509)
const REALM_HOME_YAW_READY:=true # isolated authored Valley qualification
var match_camera_offset:=CAMERA_OFFSET
# In logical viewport pixels. Near a visible production model a direct
# touch still means the actor, but its forgiving halo must not mask the roof.
const DIRECT_ACTOR_RADIUS_MAX:=8.0
# R95 conditional open-ground contextual selection; initial taps keep forgiving halo.
const CONTEXT_TOUCH_DIRECT_FRIENDLY_READY:=true
const INK=Color("#181f1d")
const TEAMS=[Color("#71a8bb"),Color("#ca7266")]

var sim:MatchModel=MatchModel.new()
var grand_controls:RefCounted
var workshop_button:Button
var watchtower_button:Button
var tower_fx:Node3D
var woodlot_button:Button
var charter_tab_button:Button
var market_build_button:Button
var market_source_buttons:Array[Button]=[]
var economy_profile:="classic"
var stronghold_dev:=false
var road_reservation:MeshInstance3D
var road_key:Array=[]
var own_keep_markers:Dictionary={}
var bots:RefCounted
var enable_bots=true
var enable_art_portraits:=false
var enable_recovery_hud_skin:=false
const RecoveryHudSkin=preload("res://frontier_recovery_hud_skin.gd")
var portrait_textures:Dictionary={}
var focus=Vector3.ZERO
var touch=SelectionGesture.new()
var selected_group:Array[int]=[]
var selection_box:Panel
var selected=-1
var selected_facility:=-1
var production_marker:MeshInstance3D
var hall_selection_marker:MeshInstance3D
var hall_selection_key:=-1
var resource_inspection_marker:MeshInstance3D
var order_feedback_marker:MeshInstance3D
var order_feedback_cell:=Vector2i.ZERO
var order_feedback_remaining:=0.0
var order_feedback_kind:=""
var selected_resource:=-1
var resource_inspection_info:Dictionary={}
var rally_marker:MeshInstance3D
var rally_arm:Button
var rally_clear:Button
var ordinary_build_buttons:Array[Button]=[]
var training_buttons:Array[Button]=[]
var deck_build_tab:Button
var deck_train_tab:Button
var deck_economy_tab:Button
var deck_category:="build"
var deck_facility_seen:=-1
var deck_art_state:=""
var resource_values:Array[Label]=[]
var score_value:Label
var realm_hud_title:Label
const PremiumHUD=preload("res://frontier_realm_hud_premium.gd")
const IronworkHUD=preload("res://frontier_realm_ironwork_theme.gd")
const FieldFolio=preload("res://frontier_realm_field_folio.gd")
var r102_feedback:PanelContainer
var r102_command:PanelContainer
var r102_command_row:BoxContainer
var compact_action_grid:GridContainer
var compact_grid_heading:Label
var compact_grid_tabs:HBoxContainer
var compact_grid_target_row:HBoxContainer
var compact_grid_target_label:Label
var compact_grid_reopen:Button
var compact_grid_close:Button
var compact_grid_target_button:Button
var compact_grid_target_index:=-1
var compact_grid_want_open:=true
var r348_military_stop_button:Button
# R475 local mixed military role filter in the original command grid.
# Private fresh R402 only; never a simulation command or persistent state.
var r475_role_buttons:Dictionary={}
var r475_press_token:=0
var r475_press_active:=false
var r475_press_pending:=false
var r475_press_blocked:=false
var r475_press_role:=""
var r475_press_model:=0
var r475_press_epoch:=-1
var r475_press_ids:Array=[]
var r475_press_subset:Array=[]
var r475_press_geom:Array=[]
var r_guard_advance_button:Button
var r_guard_advance_selection:Array=[]
var r_guard_advance_model:=0
const REALM_COMPACT_COMMAND_HEADER:=true # Isolated product candidate; classic untouched.
var match_menu:Control
var match_nav:Array=[]
var match_menu_root:Control
const R66CommandArtHUD=preload("res://frontier_r66_command_art_hud.gd")
var command_prices:Dictionary={}
var price_symbols:Dictionary={}
var rally_mode:=false
var seat=0
var pending=""
# V9 explicit UI candidate only; never serialized or read by model/AI.
const PLACEMENT_UI_KINDS:=["barracks","stable","housing","farm","woodlot","siege_workshop","market","watchtower","storehouse"]
var placement_ui_feedback:Dictionary={}
func placement_ui_active()->bool:
	return Scope9.placement_enabled() and not staff_overview and compact_v9_slot_active()
## Default false: only explicitly scoped guarded modes can retry an exact blocked suggested yard.
func exact_open_pad_fallback_active()->bool:return false
func placement_ui_kind(kind:String)->bool:
	return kind in PLACEMENT_UI_KINDS
func placement_ui_arm(kind:String):
	placement_ui_feedback={"state":"armed","kind":kind,"short":"點空地｜未付款","detail":status}
func placement_ui_cancel(kind:String):
	placement_ui_feedback={"state":"cancel","kind":kind,"short":"已取消｜未付款","detail":status}
func placement_ui_attempt(kind:String,old_count:int):
	# The authoritative existing API sets a real site and clears pending on
	# actual paid acceptance. Never infer payment from bank delta or marker.
	if pending.is_empty() and sim.sites.size()==old_count+1:
		var last:Dictionary=sim.sites[old_count]
		if last.owner==seat and last.kind==kind and not last.done:
			placement_ui_feedback={"state":"paid","kind":kind,"short":"已付款｜"+facility_name(kind),"detail":status}
			return
	if sim.sites.size()!=old_count:
		placement_ui_feedback.clear()
		return
	# Keep denials deliberately generic; avoid hidden occupancy disclosure.
	# Existing source only identifies a public road or verified own actor.
	var short_text:="未付款｜選擇空地"
	if status.begins_with("保留通道"):short_text="未付款｜避開通道"
	elif status.begins_with("村民企咗喺地基內"):short_text="未付款｜村民移開"
	placement_ui_feedback={"state":"rejected","kind":kind,"short":short_text,"detail":status}
var construction_retreat_actor:int=-1 # ephemeral selection mode; never serialized
var clock_remainder=0.0
var status=""
var units={}
var facilities={}
var compact_hall_feedback
var enemy_tower_memory:Dictionary={}
var enemy_tower_marker_layer:Control
const TowerMemoryGlyph=preload("res://frontier_realm_tower_memory_glyph.gd")
const ViewCheckpoint=preload("res://frontier_realm_view_checkpoint.gd")
const SaveFlow=preload("res://frontier_realm_save_flow.gd")
var realm_save_flow:=SaveFlow.new()
var flags={}
var resource_views={}
var keep_views={}
var flag_pieces={}
var landmarks=Landmark.new()
var map_panel:Control
var practice_guide:RefCounted
var v6_war_council_button:Button
var pause_ui:Control
# Optional presentation-only opt-in; not part of the match or save.
var realm_high_quality:=false
var match_paused:=false
# Product entry viewport guard. Never part of model, AI or save state.
var orientation_suspended:=false
var browser_document:JavaScriptObject
var browser_visibility_callback:JavaScriptObject
var expanded_map:Control
var map_expand_button:Button
var map_pixels:=PackedInt32Array()
var realm_map_terrain:=PackedByteArray()
# Exact current minimap bytes, not a second fog/terrain authority. The
# reverse mapping belongs only to the actual live map pixel projection.
var map_bitmap_reverse_heads:=PackedInt32Array()
var map_bitmap_reverse_next:=PackedInt32Array()
var map_bitmap_cache:=PackedByteArray()
var map_bitmap_cache_revision:=-1
var map_bitmap_cache_realm:=false
var map_bitmap_last_delta_pixels:=0
var map_bitmap_last_full:=true
var map_bitmap_last_upload:=false
var seen_flags:Dictionary={}
var seen_stocks:Dictionary={}
var seen_sites:Dictionary={}
var seen_keeps:Dictionary={}
var staff_overview=false
var sight_now:=PackedByteArray()
var sight_then:=PackedByteArray()
var sight_sources:Array=[]
var dirty_sight:=DirtySight.new()
var sight_texture:ImageTexture
var terrain_art
var camera:Camera3D
var yard_nodes:Array[MeshInstance3D]=[]
var expansion_guide=ExpansionHint.new()
var expansion_marker:MeshInstance3D
var expansion_key:Array=[]
var expansion_show:=false
var status_label:Label
var hint_label:Label
var selection_summary:Label
var realm_card:HBoxContainer
var realm_card_icon:TextureRect
var realm_card_title:Label
var realm_card_health:ProgressBar
var realm_card_value:Label
var realm_card_hint:Label
var realm_card_active:=true
var native_muster_grid:GridContainer
var native_muster_cells:Dictionary={}
const NATIVE_MUSTER_ROLES=["worker","spear","bow","horse","armour","siege_crew"]
const NATIVE_MUSTER_PORTRAITS={"worker":"villager","spear":"spearman","bow":"archer","horse":"cavalry","armour":"armour","siege_crew":"siege_crew"}
var end_card:Panel
var end_title:Label
var end_detail:Label
var rematch_button:Button
var end_announced:=false
const Debrief=preload("res://frontier_realm_debrief.gd")
var debrief:RefCounted
var realm_lobby:=RealmLobby.new()
var realm_lobby_qualified:=true
var depot_button:Button
var depot_marker:MeshInstance3D
var depot_caption:Label3D
var depot_abandon_confirm:=false
var depot_status_prev:=""
var realm_difficulty:="practice"
var realm_masonry_art:=true
var realm_photo_stocks:=true
var repair_feedback:Dictionary={}
var world:Node3D
var transition_pending:=false
# Isolated lifecycle receipt; no save or gameplay state.
var title_stage_probe:Dictionary={}
const LaunchTitle=preload("res://frontier_realm_title.gd")
var boot_title:=false
var title_active:=false
var title_screen:RefCounted
const LegacyR3Reader=preload("res://frontier_realm_legacy_r3_reader.gd")
var settlement=Settlement.new()
var flora=Flora.new()
var woodland=Woodland.new()
var locale=Locale.new()
var material_cache={}

# Static public lattice adapter; exact existing shape variants only.
# All-seat ray matrix for original hex keys established zero added
# head obstructions for mapping [0,3,1,3]. No live stock/actor data.
static func belt_photo_variant(key:int,hex:bool)->int:
	var k:=posmod(key,4)
	return [0,3,1,3][k] if hex else k

func _exit_tree():
	if practice_guide!=null:practice_guide.dispose();practice_guide=null
	if browser_document!=null and browser_visibility_callback!=null:
		browser_document.removeEventListener("visibilitychange",browser_visibility_callback)
	browser_document=null;browser_visibility_callback=null

func _notification(what:int):
	if what==NOTIFICATION_APPLICATION_PAUSED or what==NOTIFICATION_APPLICATION_FOCUS_OUT:
		r_touch_raw_ids.clear()
		if DisplayServer.get_name()!="headless":
			pause_for_background()

func pause_for_background():
	if is_instance_valid(pause_ui) and not match_paused and sim.winner<0:
		set_match_paused(true,true)

func browser_visibility_changed(_args:Array):
	if browser_document!=null and bool(browser_document.hidden):pause_for_background()

func set_match_paused(paused:bool,background:bool=false):
	if not is_instance_valid(pause_ui) or sim.winner>=0 or match_paused==paused:return
	match_paused=paused
	# Stop the optional one-shot immediately rather than waiting for its next process frame.
	if paused and has_meta(NativeFeedbackCues.META):
		var native_cue=get_meta(NativeFeedbackCues.META)
		if is_instance_valid(native_cue):native_cue.stop()
	r_touch_raw_ids.clear()
	construction_retreat_actor=-1
	preview_worker_tap.clear();touch.reset()
	if is_instance_valid(selection_box):selection_box.hide()
	pause_ui.set_paused(paused,background)
	if expanded_map_open():pause_ui.open_button.hide()
	# The neutral memory glyph layer must not paint through/above the modal.
	if is_instance_valid(enemy_tower_marker_layer):enemy_tower_marker_layer.visible=not paused
	if paused and is_instance_valid(order_feedback_marker):order_feedback_marker.hide()

func toggle_realm_render_quality():
	if not match_paused or not is_instance_valid(pause_ui) or not is_instance_valid(pause_ui.quality_button) or sim.economy_profile not in ["grand_estates_realm","grand_estates_realm_charter"]:return
	realm_high_quality=not realm_high_quality
	get_viewport().scaling_3d_mode=Viewport.SCALING_3D_MODE_BILINEAR
	get_viewport().scaling_3d_scale=1.25 if realm_high_quality else 1.0
	pause_ui.show_quality(realm_high_quality)

func toggle_match_pause():
	if is_instance_valid(pause_ui) and is_instance_valid(pause_ui.save_button) and pause_ui.save_button.disabled:return
	set_match_paused(not match_paused)


func _ready():
	var count=6 if "--six" in OS.get_cmdline_user_args() else 4
	if boot_title:
		title_active=true
		set_process(false)
		title_screen=LaunchTitle.new();title_screen.mount(self)
		world=title_screen.world
		mount_compact_v2_title()
	else:open_map(count)
	if OS.has_feature("web"):
		browser_document=JavaScriptBridge.get_interface("document")
		if browser_document!=null:
			browser_visibility_callback=JavaScriptBridge.create_callback(browser_visibility_changed)
			browser_document.addEventListener("visibilitychange",browser_visibility_callback)

func open_title_lobby(difficulty:String):
	if not title_active or transition_pending or is_instance_valid(realm_lobby.layer):return
	title_screen.hide_menu()
	realm_lobby.show(self,difficulty)

func return_title_menu():
	if title_active and title_screen!=null:title_screen.show_menu()

func request_title_classic():
	if not title_active or transition_pending:return
	transition_pending=true
	title_screen.pending()
	finish_title_classic.call_deferred()

# Release the actual title-only renderer while retaining the actual title
# CanvasLayer and generic loading card. No simultaneous default/bootstrap
# map, no fabricated landscape. Called only from deferred title actions.
func release_title_world_for_transition(message:String)->bool:
	if not title_active or not transition_pending or title_screen==null:return false
	var menu_owner=title_screen
	menu_owner.menu.show()
	if not is_instance_valid(menu_owner.legacy_pending_overlay):menu_owner.pending(message)
	set_process(false)
	if not is_instance_valid(world):return false
	var old:=world
	var old_id:=old.get_instance_id()
	remove_child(old)
	world=null
	menu_owner.world=null;menu_owner.camera=null;menu_owner.hero=null
	# Title button signal is already deferred. Synchronous node teardown
	# prevents old/new meshes existing in the same allocation window.
	old.free()
	title_stage_probe={"old_id":old_id,"released_frame":Engine.get_process_frames(),"old_freed":not is_instance_id_valid(old_id)}
	# Let the renderer consume free requests and present the retained 2D
	# modal before allocating the new terrain/entities. Headless same
	# two process frames; native also waits for each actual draw.
	for i in 2:
		await get_tree().process_frame
		if DisplayServer.get_name()!="headless":await RenderingServer.frame_post_draw
	return title_active and transition_pending and title_screen==menu_owner and not is_instance_valid(world)

func restore_title_after_failed_transition(message:String):
	if not title_active or title_screen==null:return
	if not is_instance_valid(world):
		title_screen.create_world(self)
		world=title_screen.world
	title_screen.show_menu(message)
	set_process(false)

func finish_title_classic():
	if not title_active:return
	if not await release_title_world_for_transition("正在建立戰場..."):transition_pending=false;return
	transition_pending=false
	if open_map(4,"classic"):set_process(true)
	else:restore_title_after_failed_transition("未能開始，請再試。")

func request_title_load(variant:bool=false,combat:bool=false):
	if not title_active or transition_pending:return
	if not has_realm_saved_slot(variant,combat) or (combat and combat_title_payload().is_empty()):
		if combat and title_screen!=null:title_screen.show_menu("未能讀取，請再試。")
		return
	title_screen.pending()
	queue_realm_saved_slot(false,variant,combat)

# Optional saves share a dedicated, read-only title slot picker. No
# model/view activation or storage writes during metadata inspection.
func title_save_descriptor(kind:String)->Dictionary:
	var variant:=kind=="pattern"
	var combat:=kind=="combat"
	var highlands:=kind=="highlands"
	var depot:=kind=="depot"
	var recovery:=kind=="recovery"
	if kind not in ["original","pattern","combat","highlands","depot","recovery"] or (recovery and not RECOVERY_UI_SAVE_READY):return {}
	if (depot and not has_depot_saved_slot()) or (not depot and not has_realm_saved_slot(variant,combat,highlands,false,recovery)):return {}
	var read:Dictionary=realm_save_flow.selected_slot(variant,combat,highlands,depot,recovery).read_slot()
	if not read.ok or read.text.is_empty():return {}
	var decoded:Dictionary=ViewCheckpoint.new().decode(read.text)
	if not decoded.ok or (decoded.kind=="recovery")!=recovery:return {}
	var g=decoded.model
	if recovery and (g.economy_profile!="grand_estates_realm" or g.map.landscape_profile!="plain" or g.map.resource_pattern!=0 or g.settlement_profile!="classic" or g.forward_depot_enabled()):return {}
	if g.production_hall_combat_enabled()!=combat or g.forward_depot_enabled()!=depot or (g.map.landscape_profile=="highlands")!=highlands or (not combat and not depot and not highlands and (g.map.resource_pattern>0)!=variant):return {}
	var landscapes={"ponds":"村落水塘","plain":"開放平原","woodlands":"遠端林帶","river":"環河渡口","highlands":"岩脊高地"}
	return {"count":g.players.size(),"landscape":landscapes.get(g.map.landscape_profile,"地圖"),"pattern":g.map.resource_pattern,"mode":"長局恢復 AI" if recovery else ("練習" if decoded.kind.ends_with("easy") else "對局"),"sha":read.text.sha256_text()}

# Header probe only at startup; full typed decode on deliberate mirror page.
func has_mirror_saved_slot()->bool:
	return MIRROR_SLOT_READY and MIRROR_UI_READY and realm_save_flow.mirror_has_header()

func title_mirror_save_descriptor()->Dictionary:
	if not MIRROR_SLOT_READY or not MIRROR_UI_READY:return {}
	var found:Dictionary=realm_save_flow.mirror_verified()
	if not found.ok or found.text.is_empty():return {}
	var landscapes={"plain":"開放平原","woodlands":"遠端林帶"}
	if found.count not in [4,6] or found.identity!=(MirrorLayout.MIRROR_FOUR_LAYOUT if found.count==4 else MirrorLayout.MIRROR_SIX_LAYOUT) or not landscapes.has(found.landscape) or found.kind not in ["normal","easy"]:return {}
	return {"count":found.count,"landscape":landscapes[found.landscape],"mode":"練習" if found.kind=="easy" else "對局","identity":found.identity,"sha":found.sha}

func request_title_mirror_load(expected_sha:String):
	if not MIRROR_SLOT_READY or not MIRROR_UI_READY or not title_active or transition_pending or title_screen==null:return
	transition_pending=true
	title_screen.pending("正在讀取對稱存檔...")
	set_process(false)
	finish_title_mirror_load.call_deferred(expected_sha)

func finish_title_mirror_load(expected_sha:String):
	await get_tree().process_frame
	if DisplayServer.get_name()!="headless":await RenderingServer.frame_post_draw
	if not MIRROR_SLOT_READY or not MIRROR_UI_READY or not title_active or not transition_pending:return
	# Verify current exact selected bytes before releasing the title world.
	var descriptor:=title_mirror_save_descriptor()
	if descriptor.is_empty() or descriptor.sha!=expected_sha:
		transition_pending=false
		title_screen.show_menu("未能讀取，請再試。")
		return
	if not await release_title_world_for_transition("正在讀取對稱存檔..."):
		transition_pending=false
		restore_title_after_failed_transition("未能讀取，請再試。")
		return
	transition_pending=false
	if realm_save_flow.load_mirror(self,expected_sha):set_process(true)
	else:restore_title_after_failed_transition("未能讀取，請再試。")

func has_valley_saved_slot(count:int=0)->bool:
	if not Valley.PRODUCT_READY:return false
	for n in ([2,4,6] if count==0 else [count]):
		if realm_save_flow.valley_has_header(n):return true
	return false

func title_valley_save_descriptor(count:int)->Dictionary:
	if not Valley.PRODUCT_READY:return {}
	var found:Dictionary=realm_save_flow.valley_verified(count)
	if not found.get("ok",false) or found.text.is_empty() or not Valley.valid_identity(found.identity,count) or found.kind!="normal":return {}
	return {"count":count,"landscape":"開放平原","mode":"對局","identity":found.identity,"sha":found.sha}

func request_title_valley_load(count:int,expected_sha:String):
	if not Valley.PRODUCT_READY or not title_active or transition_pending or title_screen==null:return
	transition_pending=true
	title_screen.pending("正在讀取城區存檔...")
	set_process(false)
	finish_title_valley_load.call_deferred(count,expected_sha)

func finish_title_valley_load(count:int,expected_sha:String):
	await get_tree().process_frame
	if DisplayServer.get_name()!="headless":await RenderingServer.frame_post_draw
	if not Valley.PRODUCT_READY or not title_active or not transition_pending:return
	if realm_save_flow.FAST_VALLEY_LOAD_READY:
		# Decode exactly once BEFORE teardown, with the same full model,
		# AI, fog, canonical and count-specific validation as the old path.
		var raw:Dictionary=realm_save_flow._valley_load_bytes(count,expected_sha)
		var checked:Dictionary={}
		if not raw.is_empty():checked=ViewCheckpoint.new().decode(raw.text)
		if raw.is_empty() or not realm_save_flow._valley_load_payload(count,checked):
			transition_pending=false
			title_screen.show_menu("未能讀取，請再試。")
			return
		if not await release_title_world_for_transition("正在讀取城區存檔..."):
			transition_pending=false
			restore_title_after_failed_transition("未能讀取，請再試。")
			return
		transition_pending=false
		# Candidate remains private and unprocessed across the await.
		# Reread the exact physical slot after transition: no stale-byte
		# load, count confusion, or bypass of the final typed payload gate.
		var current:Dictionary=realm_save_flow._valley_load_bytes(count,expected_sha)
		if not current.is_empty() and current.text==raw.text and realm_save_flow._valley_load_payload(count,checked) and _apply_realm_session(checked):
			if is_instance_valid(pause_ui):pause_ui.show_load_result()
			set_process(true)
		else:restore_title_after_failed_transition("未能讀取，請再試。")
		return
	var descriptor:=title_valley_save_descriptor(count)
	if descriptor.is_empty() or descriptor.sha!=expected_sha:
		transition_pending=false
		title_screen.show_menu("未能讀取，請再試。")
		return
	if not await release_title_world_for_transition("正在讀取城區存檔..."):
		transition_pending=false
		restore_title_after_failed_transition("未能讀取，請再試。")
		return
	transition_pending=false
	if realm_save_flow.load_valley(self,count,expected_sha):set_process(true)
	else:restore_title_after_failed_transition("未能讀取，請再試。")

func request_title_drawer_load(kind:String,expected_sha:String):
	if not title_active or transition_pending or title_screen==null:return
	var descriptor:=title_save_descriptor(kind)
	if descriptor.is_empty() or descriptor.sha!=expected_sha:
		title_screen.show_menu("未能讀取，請再試。")
		return
	title_screen.pending("正在讀取存檔...")
	queue_realm_saved_slot(false,kind=="pattern",kind=="combat",kind=="highlands",kind=="depot",kind=="recovery")

func combat_title_payload()->String:
	if not HALL_COMBAT_UI_SAVE_READY:return ""
	var found:Dictionary=realm_save_flow.combat_slot.read_slot()
	if not found.ok or found.text.is_empty():return ""
	var parser:=JSON.new()
	if parser.parse(found.text)!=OK:return ""
	var envelope:Variant=parser.data
	return found.text if envelope is Dictionary and envelope.get("format","") in [ViewCheckpoint.HALL_FORMAT,ViewCheckpoint.HALL_PATTERN_FORMAT,ViewCheckpoint.HALL_CLUSTER_FORMAT] else ""

func has_valid_title_combat_save()->bool:
	# Unlike a mere non-empty slot, the new direct title action is shown
	# only after complete existing offline validation (no model activation
	# or storage writes). Click still rechecks actual current bytes.
	var payload:=combat_title_payload()
	if payload.is_empty():return false
	var decoded:Dictionary=ViewCheckpoint.new().decode(payload)
	return decoded.ok and decoded.model.production_hall_combat_enabled()

func has_valid_legacy_r3_save()->bool:
	return LegacyR3Reader.new().has_valid_r3()

func request_title_legacy_import():
	if not title_active or transition_pending or title_screen==null or not is_instance_valid(title_screen.legacy_import_button) or not title_screen.legacy_import_button.visible:return
	transition_pending=true
	title_screen.pending("正在載入舊版存檔...")
	set_process(false)
	finish_title_legacy_import.call_deferred()

func finish_title_legacy_import():
	# Give the loading text a genuine visible frame before synchronous
	# legacy validation/conversion. Do not change the strict import itself.
	await get_tree().process_frame
	if DisplayServer.get_name()!="headless":await RenderingServer.frame_post_draw
	if not title_active or not transition_pending:return
	# Validate exact old bytes before releasing the title renderer.
	# No slot write or automatic save, only fresh paused memory.
	var prepared:Dictionary=LegacyR3Reader.new().prepare_explicit_import()
	if prepared.get("ok",false):
		if not await release_title_world_for_transition("正在載入舊版存檔..."):transition_pending=false;return
	transition_pending=false
	if prepared.get("ok",false) and restore_realm_session(prepared.text):
		if is_instance_valid(pause_ui):
			pause_ui.mode_label.text="舊版已載入，尚未儲存"
		set_process(true)
	elif title_screen!=null:
		restore_title_after_failed_transition("未能載入舊版存檔。")

func start_realm_choice(count:int,landscape:String,difficulty:String,charter:bool=false,pattern:int=0,settlement_profile:String="classic",development:String="standard",layout_identity:String=MirrorLayout.LEGACY_LAYOUT):
	if layout_identity not in [MirrorLayout.LEGACY_LAYOUT,MirrorLayout.MIRROR_FOUR_LAYOUT,MirrorLayout.MIRROR_SIX_LAYOUT] and not Valley.valid_identity(layout_identity,count):return
	if Valley.is_identity(layout_identity) and (not Valley.PRODUCT_READY or landscape!="plain" or difficulty!="normal" or charter or pattern!=0 or settlement_profile!="classic" or development!="standard"):return
	if layout_identity!=MirrorLayout.LEGACY_LAYOUT and not Valley.is_identity(layout_identity) and (not MIRROR_UI_READY or not MirrorLayout.MIRROR_LAYOUT_READY or count!=(4 if layout_identity==MirrorLayout.MIRROR_FOUR_LAYOUT else 6) or landscape not in ["plain","woodlands"] or difficulty not in ["normal","practice"] or charter or pattern!=0 or settlement_profile!="classic" or development!="standard"):return
	if difficulty=="recovery" and (not RECOVERY_UI_SAVE_READY or count not in [2,4,6] or landscape!="plain" or charter or pattern!=0 or settlement_profile!="classic" or development!="standard"):return
	if development=="forward_depot" and (not DEPOT_UI_SAVE_READY or settlement_profile!="classic" or pattern!=0 or landscape=="highlands"):return
	if landscape=="highlands" and (not HIGHLANDS_UI_READY or pattern!=0 or settlement_profile!="classic"):return
	if difficulty not in ["practice","normal","recovery"] or (settlement_profile!="classic" and (not HALL_COMBAT_UI_SAVE_READY or settlement_profile!="production_halls_combat")):return
	var from_title:=title_active
	if from_title:
		if transition_pending:return
		transition_pending=true
		if not await release_title_world_for_transition("正在建立戰場..."):transition_pending=false;return
		transition_pending=false
	var prior_difficulty:=realm_difficulty
	realm_difficulty=difficulty
	var opened:=open_map(count,"grand_estates_realm_charter" if charter else "grand_estates_realm","stronghold","belt",landscape,pattern,settlement_profile,development,layout_identity)
	if not opened:realm_difficulty=prior_difficulty
	if from_title:
		if opened:set_process(true)
		else:restore_title_after_failed_transition("未能開始，請再試。")

func open_map(count:int,profile:String="classic",dev_map:String="",resources:String="classic",landscape:String="plain",pattern:int=0,settlement_profile:String="classic",development:String="standard",layout_identity:String=MirrorLayout.LEGACY_LAYOUT)->bool:
	if development==SatelliteModel.SATELLITE_PROFILE:
		if not compact_v9_new_requested or not compact_v9_ui_enabled() or not enable_bots or realm_difficulty!="normal" or count not in [2,4,6] or profile!="grand_estates_realm" or dev_map!="stronghold" or resources!="belt" or landscape!="plain" or pattern!=0 or settlement_profile!=MatchModel.VALLEY_COMPACT_HALL_COMBAT or layout_identity!=SatelliteGeometry.IDENTITIES[count] or not Precinct.ready() or not GrandControls.assets_ready() or not StorehouseArt.prepare() or not ResourceLoader.exists("res://ui/storehouse.svg"):return false
		var next:=SatelliteModel.new()
		if not next.setup(count,profile,"stronghold",resources,landscape,settlement_profile,pattern,development,layout_identity) or not Scope9.model(next):return false
		if sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
		sim=next
		return rebuild_map_view(profile,dev_map)
	if development==CompactV7Model.FORTIFIED_PROFILE:
		var v8_requested:=compact_v8_new_requested and compact_v8_ui_enabled() and not compact_v7_new_requested
		var v7_requested:=compact_v7_new_requested and compact_v7_ui_enabled() and not compact_v8_new_requested
		if (not v8_requested and not v7_requested) or not enable_bots or realm_difficulty!="normal" or count not in [2,4,6] or profile!="grand_estates_realm" or dev_map!="stronghold" or resources!="belt" or landscape!="plain" or pattern!=0 or settlement_profile!=MatchModel.VALLEY_COMPACT_HALL_COMBAT or layout_identity!=CompactV2Layout.identity_for(count) or not Precinct.ready() or not GrandControls.assets_ready() or not StorehouseArt.prepare() or not ResourceLoader.exists("res://ui/storehouse.svg"):return false
		var next:=CompactV7Model.new()
		if not next.setup(count,profile,"stronghold",resources,landscape,settlement_profile,pattern,development,layout_identity) or (not Scope8.model(next) if v8_requested else not Scope7.model(next)):return false
		if sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
		sim=next
		return rebuild_map_view(profile,dev_map)
	if development==CompactV6Model.DOCTRINE_PROFILE:
		if not compact_v6_new_requested or not compact_v6_ui_enabled() or not enable_bots or realm_difficulty!="normal" or count not in [2,4,6] or profile!="grand_estates_realm" or dev_map!="stronghold" or resources!="belt" or landscape!="plain" or pattern!=0 or settlement_profile!=MatchModel.VALLEY_COMPACT_HALL_COMBAT or layout_identity!=CompactV2Layout.identity_for(count) or not Precinct.ready() or not GrandControls.assets_ready() or not StorehouseArt.prepare() or not ResourceLoader.exists("res://ui/storehouse.svg"):return false
		var next:=CompactV6Model.new()
		if not next.setup(count,profile,"stronghold",resources,landscape,settlement_profile,pattern,development,layout_identity) or not Scope6.model(next):return false
		if sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
		sim=next
		return rebuild_map_view(profile,dev_map)
	if development==CompactV5Model.STOREHOUSE_PROFILE:
		if not compact_v5_new_requested or not compact_v5_ui_enabled() or not enable_bots or realm_difficulty!="normal" or count not in [2,4,6] or profile!="grand_estates_realm" or dev_map!="stronghold" or resources!="belt" or landscape!="plain" or pattern!=0 or settlement_profile!=MatchModel.VALLEY_COMPACT_HALL_COMBAT or layout_identity!=CompactV2Layout.identity_for(count) or not Precinct.ready() or not GrandControls.assets_ready() or not StorehouseArt.prepare() or not ResourceLoader.exists("res://ui/storehouse.svg"):return false
		var next:=CompactV5Model.new()
		if not next.setup(count,profile,"stronghold",resources,landscape,settlement_profile,pattern,development,layout_identity) or not Scope5.model(next):return false
		if sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
		sim=next
		return rebuild_map_view(profile,dev_map)
	if layout_identity not in [MirrorLayout.LEGACY_LAYOUT,MirrorLayout.MIRROR_FOUR_LAYOUT,MirrorLayout.MIRROR_SIX_LAYOUT] and not Valley.valid_identity(layout_identity,count):return false
	if Valley.is_identity(layout_identity) and (not Valley.PRODUCT_READY or realm_difficulty!="normal" or profile!="grand_estates_realm" or dev_map!="stronghold" or resources!="belt" or landscape!="plain" or pattern!=0 or settlement_profile not in ["classic",MatchModel.VALLEY_COMPACT_HALL_COMBAT] or development!="standard"):return false
	if layout_identity!=MirrorLayout.LEGACY_LAYOUT and not Valley.is_identity(layout_identity) and (not MIRROR_UI_READY or not MirrorLayout.MIRROR_LAYOUT_READY or realm_difficulty not in ["normal","practice"] or count!=(4 if layout_identity==MirrorLayout.MIRROR_FOUR_LAYOUT else 6) or profile!="grand_estates_realm" or dev_map!="stronghold" or resources!="belt" or landscape not in ["plain","woodlands"] or pattern!=0 or settlement_profile!="classic" or development!="standard"):return false
	if realm_difficulty=="recovery" and profile in ["grand_estates_realm","grand_estates_realm_charter"] and (not RECOVERY_UI_SAVE_READY or profile!="grand_estates_realm" or landscape!="plain" or pattern!=0 or settlement_profile!="classic" or development!="standard"):return false
	if development not in ["standard","forward_depot"] or (development=="forward_depot" and (landscape=="highlands" or settlement_profile!="classic" or pattern!=0 or dev_map!="stronghold" or resources!="belt" or profile not in ["grand_estates_realm","grand_estates_realm_charter"])):return false
	if landscape=="highlands" and (not HIGHLANDS_UI_READY or settlement_profile!="classic" or pattern!=0):return false
	if settlement_profile!="classic" and (settlement_profile not in ["production_halls","production_halls_combat",MatchModel.VALLEY_COMPACT_HALL_COMBAT] or dev_map!="stronghold" or profile not in ["grand_estates_realm","grand_estates_realm_charter"] or resources!="belt" or (settlement_profile=="production_halls" and pattern!=0)):return false
	if pattern<0 or pattern>4 or (pattern>0 and (profile not in ["grand_estates_realm","grand_estates_realm_charter"] or dev_map!="stronghold" or resources!="belt")):return false
	# Preserve explicit internal Stronghold mode, but forestry+Stronghold
	# remains rejected until a separate combined geometry and paid proof.
	if landscape not in ["plain","ponds","woodlands","river","highlands"] or (landscape=="ponds" and not POND_PREVIEW_QUALIFIED):return false
	if landscape in ["woodlands","river","highlands"] and profile not in ["grand_estates_realm","grand_estates_realm_charter"]:return false
	if dev_map not in ["","stronghold"]:return false
	if dev_map=="stronghold" and (not Precinct.ready() or profile=="grand_guilds_forestry"):return false
	if profile not in ["classic","grand","grand_guilds","grand_guilds_forestry","grand_estates","grand_estates_military","grand_estates_market","grand_estates_realm","grand_estates_realm_charter"]:return false
	if profile in ["grand_estates","grand_estates_military","grand_estates_market","grand_estates_realm","grand_estates_realm_charter"] and dev_map!="stronghold":return false
	if resources not in ["classic","belt"] or (resources=="belt" and (not STRONGHOLD_PRODUCT_PREVIEW or profile not in ["grand","grand_guilds","grand_estates","grand_estates_military","grand_estates_market","grand_estates_realm","grand_estates_realm_charter"])):return false
	if profile in ["grand_estates_military","grand_estates_market","grand_estates_realm","grand_estates_realm_charter"] and resources!="belt":return false
	if profile=="grand_guilds_forestry" and (not GrandControls.FORESTRY_QUALIFIED or not GrandControls.forestry_assets_ready()):return false
	if profile!="classic" and (not GrandControls.assets_ready() or (dev_map!="stronghold" and not GrandControls.QUALIFIED)):return false
	if sim.get_script()==CompactV5Model or sim.get_script()==CompactV6Model or sim.get_script()==CompactV7Model:
		if sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
		sim=MatchModel.new()
	if not (sim.setup(count,profile,"stronghold",resources,landscape,settlement_profile,pattern,development,layout_identity) if dev_map=="stronghold" else (sim.setup(count) if profile=="classic" else sim.setup(count,profile,"spacious",resources))):return false
	if realm_difficulty=="recovery" and profile!="grand_estates_realm":realm_difficulty="normal"
	return rebuild_map_view(profile,dev_map)


func has_realm_saved_slot(variant:bool=false,combat:bool=false,highlands:bool=false,depot:bool=false,recovery:bool=false)->bool:
	if recovery and (not RECOVERY_UI_SAVE_READY or variant or combat or highlands or depot):return false
	if depot and not DEPOT_UI_SAVE_READY:return false
	return realm_save_flow.has_saved(variant,combat,highlands,depot,recovery) if (not combat or HALL_COMBAT_UI_SAVE_READY) and (not highlands or HIGHLANDS_UI_READY) else false

func has_depot_saved_slot()->bool:return DEPOT_UI_SAVE_READY and realm_save_flow.has_saved(false,false,false,true)
func load_depot_saved_slot()->bool:
	# Independent explicit depot slot; no automatic write.
	return DEPOT_UI_SAVE_READY and realm_save_flow.load_saved(self,false,false,false,true)

func request_realm_save_slot():
	if sim.valley_compact_hall_combat_enabled() and not compact_v2_slot_active() and not compact_v3_slot_active() and not compact_v4_slot_active() and not compact_v5_slot_active() and not compact_v6_slot_active() and not compact_v7_slot_active() and not compact_v8_slot_active() and not compact_v9_slot_active():return # private exact typed slots only
	if not match_paused or not is_instance_valid(pause_ui) or not is_instance_valid(pause_ui.save_button) or pause_ui.save_button.disabled:return
	pause_ui.save_button.disabled=true
	pause_ui.resume_button.disabled=true
	if is_instance_valid(pause_ui.quality_button):pause_ui.quality_button.disabled=true
	pause_ui.mode_label.text="儲存中"
	finish_realm_save_slot.call_deferred()

func finish_realm_save_slot():
	if sim.valley_compact_hall_combat_enabled() and not compact_v2_slot_active() and not compact_v3_slot_active() and not compact_v4_slot_active() and not compact_v5_slot_active() and not compact_v6_slot_active() and not compact_v7_slot_active() and not compact_v8_slot_active() and not compact_v9_slot_active():return
	if not is_instance_valid(pause_ui):return
	if compact_v9_slot_active():
		# The real pause overlay label and disabled controls were set in
		# request_realm_save_slot. Draw them before blocking strict save.
		var pause_owner=pause_ui
		await get_tree().process_frame
		if DisplayServer.get_name()!="headless":await RenderingServer.frame_post_draw
		if not is_instance_valid(pause_owner) or not is_same(pause_owner,pause_ui):return
		var result:Dictionary={"ok":false}
		if Scope9.live_view(self) and is_instance_valid(pause_owner.save_button) and pause_owner.save_button.disabled:
			result=compact_v9_flow.explicit_save(self)
		pause_owner.show_save_result(result.get("ok",false),false)
	elif compact_v8_slot_active():
		# The real pause overlay label and disabled controls were set in
		# request_realm_save_slot. Draw them before blocking strict save.
		var pause_owner=pause_ui
		await get_tree().process_frame
		if DisplayServer.get_name()!="headless":await RenderingServer.frame_post_draw
		if not is_instance_valid(pause_owner) or not is_same(pause_owner,pause_ui):return
		var result:Dictionary={"ok":false}
		if Scope8.live_view(self) and is_instance_valid(pause_owner.save_button) and pause_owner.save_button.disabled:
			result=compact_v8_flow.explicit_save(self)
		pause_owner.show_save_result(result.get("ok",false),false)
	elif compact_v7_slot_active():
		# The real pause overlay label and disabled controls were set in
		# request_realm_save_slot. Draw them before blocking strict save.
		var pause_owner=pause_ui
		await get_tree().process_frame
		if DisplayServer.get_name()!="headless":await RenderingServer.frame_post_draw
		if not is_instance_valid(pause_owner) or not is_same(pause_owner,pause_ui):return
		var result:Dictionary={"ok":false}
		if Scope7.live_view(self) and is_instance_valid(pause_owner.save_button) and pause_owner.save_button.disabled:
			result=compact_v7_flow.explicit_save(self)
		pause_owner.show_save_result(result.get("ok",false),false)
	elif compact_v6_slot_active():
		# The real pause overlay label and disabled controls were set in
		# request_realm_save_slot. Draw them before blocking strict save.
		var pause_owner=pause_ui
		await get_tree().process_frame
		if DisplayServer.get_name()!="headless":await RenderingServer.frame_post_draw
		if not is_instance_valid(pause_owner) or not is_same(pause_owner,pause_ui):return
		var result:Dictionary={"ok":false}
		if Scope6.live_view(self) and is_instance_valid(pause_owner.save_button) and pause_owner.save_button.disabled:
			result=compact_v6_flow.explicit_save(self)
		pause_owner.show_save_result(result.get("ok",false),false)
	elif compact_v5_slot_active():
		# The real pause overlay label and disabled controls were set in
		# request_realm_save_slot. Draw them before blocking strict save.
		var pause_owner=pause_ui
		await get_tree().process_frame
		if DisplayServer.get_name()!="headless":await RenderingServer.frame_post_draw
		if not is_instance_valid(pause_owner) or not is_same(pause_owner,pause_ui):return
		var result:Dictionary={"ok":false}
		if Scope5.live_view(self) and is_instance_valid(pause_owner.save_button) and pause_owner.save_button.disabled:
			result=compact_v5_flow.explicit_save(self)
		pause_owner.show_save_result(result.get("ok",false),false)
	elif compact_v4_slot_active():
		var result:Dictionary=compact_v4_flow.explicit_save(self)
		pause_ui.show_save_result(result.get("ok",false),false)
	elif compact_v3_slot_active():
		var result:Dictionary=compact_v3_flow.explicit_save(self)
		# New compact pause namespace does not use has_slot for its
		# success/failure string. The explicit save already independently
		# verifies exact write and readback; avoid a redundant full decode.
		pause_ui.show_save_result(result.get("ok",false),false)
	elif compact_v2_slot_active():
		var result:Dictionary=compact_v2_flow.explicit_save(self)
		pause_ui.show_save_result(result.get("ok",false),not compact_v2_descriptor(sim.players.size()).is_empty())
	elif Valley.is_identity(sim.map.mirror_layout_id):
		if Valley.PRODUCT_READY:realm_save_flow.save_valley(self)
	elif sim.map.mirror_team_layout():
		if MIRROR_SLOT_READY and MIRROR_UI_READY:realm_save_flow.save_mirror(self)
	else:realm_save_flow.save(self)
	if is_instance_valid(pause_ui.save_button):pause_ui.save_button.disabled=false
	pause_ui.resume_button.disabled=false
	if is_instance_valid(pause_ui.quality_button):pause_ui.quality_button.disabled=false

func queue_realm_saved_slot(resume_process:bool,variant:bool=false,combat:bool=false,highlands:bool=false,depot:bool=false,recovery:bool=false):
	if recovery and (not RECOVERY_UI_SAVE_READY or variant or combat or highlands or depot):return
	if transition_pending or (combat and not HALL_COMBAT_UI_SAVE_READY) or (highlands and (not HIGHLANDS_UI_READY or variant or combat or depot)) or (depot and (not DEPOT_UI_SAVE_READY or variant or combat)):return
	transition_pending=true
	set_process(false)
	load_realm_saved_slot.call_deferred(resume_process,variant,combat,highlands,depot,recovery)

func load_realm_saved_slot(resume_process:bool=true,variant:bool=false,combat:bool=false,highlands:bool=false,depot:bool=false,recovery:bool=false):
	if recovery and (not RECOVERY_UI_SAVE_READY or variant or combat or highlands or depot):return
	if (highlands and (not HIGHLANDS_UI_READY or variant or combat or depot)) or (depot and (not DEPOT_UI_SAVE_READY or variant or combat)):return
	var from_title:=title_active
	if from_title and not await release_title_world_for_transition("正在讀取存檔..."):transition_pending=false;return
	transition_pending=false
	var loaded:=realm_save_flow.load_saved(self,variant,combat,highlands,depot,recovery)
	if from_title:
		if loaded:set_process(true)
		else:
			restore_title_after_failed_transition("未能讀取，請再試。")
	else:set_process(resume_process)

func capture_realm_session()->Dictionary:
	return _capture_realm_session_for_save(null)

func _capture_realm_session_for_save(tx)->Dictionary:
	if tx!=null and (not tx.open or not is_same(tx.live,sim) or not tx.valid_scope(sim) or not match_paused):return {"ok":false,"error":"transaction_scope"}
	if Valley.is_identity(sim.map.mirror_layout_id) and not Valley.PRODUCT_READY:return {"ok":false,"error":"valley_gate_closed"}
	if sim.map.mirror_team_layout() and not MIRROR_UI_READY:return {"ok":false,"error":"mirror_gate_closed"}
	if realm_difficulty=="recovery" and not RECOVERY_UI_SAVE_READY:return {"ok":false,"error":"recovery_gate_closed"}
	if title_active:return {"ok":false,"error":"title_no_match"}
	if sim.map.landscape_profile=="highlands" and not HIGHLANDS_UI_READY:return {"ok":false,"error":"highland_gate_closed"}
	if sim.production_halls_enabled() and not sim.production_hall_combat_enabled():return {"ok":false,"error":"unqualified_production_halls_checkpoint"}
	return ViewCheckpoint.new()._capture(self,tx)

func restore_realm_session(text:String)->bool:
	# Validate the complete private fresh model/bot/view envelope before
	# removing any live render nodes, handlers, camera, or existing model.
	if staff_overview or transition_pending or is_instance_valid(realm_lobby.layer):return false
	var r:Dictionary=ViewCheckpoint.new().decode(text)
	return _apply_realm_session(r)

# Only a fresh, internally decoded candidate reaches this private entry.
func _apply_realm_session(r:Dictionary)->bool:
	if staff_overview or transition_pending or is_instance_valid(realm_lobby.layer):return false
	# V8 and V7 reuse the same exact immutable model, but their controller and session identities never overlap.
	if r.get("ok",false) and (r.get("kind","")==V9Session.SatelliteKind or Scope9.model(r.get("model"))):
		if not compact_v9_ui_enabled() or r.get("kind","")!=V9Session.SatelliteKind or not Scope9.controller(r.model,r.bot) or not StorehouseArt.prepare() or not ResourceLoader.exists("res://ui/storehouse.svg"):return false
	elif r.get("ok",false) and r.get("kind","")==V8Session.SequentialKind:
		if not compact_v8_ui_enabled() or not Scope8.controller(r.model,r.bot) or not StorehouseArt.prepare() or not ResourceLoader.exists("res://ui/storehouse.svg"):return false
	elif r.get("ok",false) and (r.get("kind","")==V7Session.V7Kind or Scope7.model(r.get("model"))):
		if not compact_v7_ui_enabled() or r.get("kind","")!=V7Session.V7Kind or not Scope7.controller(r.model,r.bot) or not StorehouseArt.prepare() or not ResourceLoader.exists("res://ui/storehouse.svg"):return false
	if r.get("ok",false) and (r.get("kind","")==V6Session.V6Kind or Scope6.model(r.get("model"))):
		if not compact_v6_ui_enabled() or r.get("kind","")!=V6Session.V6Kind or not Scope6.controller(r.model,r.bot) or not StorehouseArt.prepare() or not ResourceLoader.exists("res://ui/storehouse.svg"):return false
	if r.get("ok",false) and (r.get("kind","")==V5Session.UnifiedKind or Scope5.model(r.get("model"))):
		if not compact_v5_ui_enabled() or r.get("kind","")!=V5Session.UnifiedKind or not Scope5.controller(r.model,r.bot) or not StorehouseArt.prepare() or not ResourceLoader.exists("res://ui/storehouse.svg"):return false
	if r.get("ok",false) and r.get("kind","")=="compact_territorial_fortification" and (not compact_v4_ui_enabled() or not CompactV2Layout.valid_model(r.model) or r.bot.get_script()!=CompactV4AI):return false
	if not r.ok or (r.kind=="recovery" and not RECOVERY_UI_SAVE_READY) or not Precinct.ready() or not GrandControls.assets_ready():return false
	if Valley.is_identity(r.model.map.mirror_layout_id) and not Valley.PRODUCT_READY:return false
	if r.model.map.mirror_team_layout() and not MIRROR_UI_READY:return false
	if r.model.map.landscape_profile=="highlands" and not HIGHLANDS_UI_READY:return false
	# Resolve real keep donor meshes before committing a new view. Both
	# teams share the exact mount path used during ordinary reconstruction.
	for tint:Color in TEAMS:
		var check:=Node3D.new()
		var ready:bool=Precinct.mount(check,tint,realm_masonry_art)
		check.free()
		if not ready:return false
	if practice_guide!=null:practice_guide.dispose();practice_guide=null
	if sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
	sim=r.model
	enable_bots=true
	realm_difficulty="recovery" if r.kind=="recovery" else ("practice" if r.kind.ends_with("easy") else "normal")
	return rebuild_map_view(sim.economy_profile,"stronghold",r)

# Explicit private diagnostic only. Release-template counters may be zero.
# No memory estimate is treated as an actual GPU/browser allocation sample.
func _vc_startup_memory_probe(phase:String)->void:
	if not OS.has_feature("web") or "--vc-four-startup-memory-probe" not in OS.get_cmdline_user_args() or get_script()==null or get_script().resource_path!="res://frontier_r51_spacing_view.gd":return
	print("VC_FOUR_STARTUP_MEMORY ",JSON.stringify({"phase":phase,"ms":Time.get_ticks_msec(),"frame":Engine.get_process_frames(),"godot_static_bytes":Performance.get_monitor(Performance.MEMORY_STATIC),"godot_object_count":Performance.get_monitor(Performance.OBJECT_COUNT),"godot_resource_count":Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT),"counters_may_be_unavailable_in_release":true}))

func rebuild_map_view(profile:String,dev_map:String,restored:Dictionary={})->bool:
	_vc_startup_memory_probe("rebuild_enter")
	placement_ui_feedback.clear()
	if title_active and not title_stage_probe.is_empty():
		title_stage_probe["build_frame"]=Engine.get_process_frames()
		title_stage_probe["old_still_freed"]=not is_instance_id_valid(title_stage_probe.old_id)
	get_viewport().scaling_3d_mode=Viewport.SCALING_3D_MODE_BILINEAR
	get_viewport().scaling_3d_scale=1.25 if realm_high_quality and profile in ["grand_estates_realm","grand_estates_realm_charter"] else 1.0
	close_match_menu()
	match_menu_root=null
	title_active=false
	title_screen=null
	debrief=null
	if practice_guide!=null:practice_guide.dispose();practice_guide=null
	pause_ui=null;match_paused=false
	repair_feedback.clear()
	stronghold_dev=dev_map=="stronghold"
	warden_paid_house_art=null
	# Game mode owns the presentation, not a manual QA toggle. All eight
	# actual same-project model-derived icons must exist; classic always
	# retains its exact old HUD and vector command buttons.
	enable_art_portraits=sim.grand_economy() and actual_portrait_assets_ready()
	enable_recovery_hud_skin=enable_art_portraits
	charter_tab_button=null
	realm_card=null;realm_card_icon=null;realm_card_title=null;realm_card_health=null;realm_card_value=null;realm_card_hint=null
	expanded_map=null;map_expand_button=null
	economy_profile=profile;grand_controls=null;woodlot_button=null;market_build_button=null;market_source_buttons.clear();workshop_button=null;watchtower_button=null;storehouse_button=null;depot_button=null;depot_marker=null;depot_caption=null;depot_abandon_confirm=false;depot_status_prev="";tower_fx=null
	if is_instance_valid(world):
		remove_child(world)
		world.queue_free()
	for level in get_children():
		if level is CanvasLayer:
			remove_child(level)
			level.queue_free()
	world=Node3D.new()
	add_child(world)
	if sim.watchtower_enabled():
		tower_fx=TowerFX.new();tower_fx.name="VisibleTowerCombat";world.add_child(tower_fx)
		if not sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.connect(on_tower_fired)
	units.clear()
	facilities.clear()
	enemy_tower_memory.clear()
	enemy_tower_marker_layer=null
	flags.clear()
	resource_views.clear()
	selected_resource=-1;resource_inspection_info.clear();resource_inspection_marker=null
	order_feedback_marker=null;order_feedback_remaining=0.;order_feedback_kind=""
	keep_views.clear()
	road_reservation=null;road_key.clear();own_keep_markers.clear()
	flag_pieces.clear()
	seen_flags.clear()
	seen_stocks.clear()
	seen_sites.clear()
	seen_keeps.clear()
	staff_overview=false
	sight_sources.clear()
	dirty_sight.reset(sim.map.width*sim.map.width)
	if not restored.is_empty():
		dirty_sight.explored=restored.explored.duplicate()
		dirty_sight.pixels=restored.explored.duplicate()
		seen_flags=restored.memory.flags.duplicate()
		seen_stocks=restored.memory.stocks.duplicate()
		seen_sites=restored.memory.sites.duplicate()
		seen_keeps=restored.memory.keeps.duplicate()
	sight_now=dirty_sight.now
	sight_then=dirty_sight.explored
	sight_texture=ImageTexture.create_from_image(Image.create_from_data(sim.map.width,sim.map.width,false,Image.FORMAT_R8,dirty_sight.pixels))
	preview_worker_tap.clear();touch.reset()
	selected_group.clear()
	yard_nodes.clear()
	command_prices.clear()
	expansion_key.clear()
	expansion_show=false
	pending=""
	construction_retreat_actor=-1
	depot_abandon_confirm=false
	rally_mode=false
	ordinary_build_buttons.clear()
	training_buttons.clear()
	resource_values.clear()
	deck_category="build"
	deck_economy_tab=null
	deck_facility_seen=-1
	deck_art_state=""
	selected=-1
	selected_facility=-1
	seat=0
	if restored.is_empty():sim.enable_home_food_handoff(seat)
	bots=null
	if not restored.is_empty():bots=restored.bot
	elif enable_bots:
		if profile=="grand_estates_realm":
			bots=CompactV9AI.new(sim,seat,1) if compact_v9_new_requested and compact_v9_ui_enabled() and Scope9.model(sim) and realm_difficulty=="normal" else CompactV8AI.new(sim,seat,1) if compact_v8_new_requested and compact_v8_ui_enabled() and Scope8.model(sim) and realm_difficulty=="normal" else CompactV7AI.new(sim,seat,1) if compact_v7_new_requested and compact_v7_ui_enabled() and Scope7.model(sim) and realm_difficulty=="normal" else CompactV6AI.new(sim,seat,1) if compact_v6_new_requested and compact_v6_ui_enabled() and Scope6.model(sim) and realm_difficulty=="normal" else CompactV5AI.new(sim,seat,1) if compact_v5_new_requested and compact_v5_ui_enabled() and Scope5.model(sim) and realm_difficulty=="normal" else CompactV4AI.new(sim,seat,1) if compact_v4_new_requested and compact_v4_ui_enabled() and CompactV2Layout.valid_model(sim) and realm_difficulty=="normal" else (CompactV3AI.new(sim,seat,1) if compact_v3_new_requested and compact_v3_ui_enabled() and CompactV2Layout.valid_model(sim) and realm_difficulty=="normal" else (RealmRecoveryAI.new(sim,seat,1) if realm_difficulty=="recovery" else (RealmEasyAI.new(sim,seat,1) if realm_difficulty=="practice" else RealmNormalAI.new(sim,seat,1))))
		elif profile=="grand_estates_realm_charter":
			# Actual organic paid adoption proved only in Practice; Normal uses
			# the existing Realm doctrine without an experimental planner.
			bots=RealmCharterEasyAI.new(sim,seat,1) if realm_difficulty=="practice" else RealmCharterNormalAI.new(sim,seat,1)
		else:bots=TeamAI.new(sim,seat,1)
	clock_remainder=0.0 if restored.is_empty() else restored.memory.remainder
	end_announced=false
	status="攻陷敵方所有主城勝利。點單位再點地面移動。" if sim.victory_profile=="conquest" else "點單位選取，再點地面移動；選村民可採集或建造。"
	var environment=WorldEnvironment.new()
	var env=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=INK
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("#bcb8a6")
	env.ambient_light_energy=0.64
	environment.environment=env
	world.add_child(environment)
	var sun=DirectionalLight3D.new()
	sun.rotation_degrees=Vector3(-55,-33,0)
	sun.light_energy=1.03
	sun.shadow_enabled=true
	world.add_child(sun)
	camera=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.size=31.0
	camera.far=360.0
	prepare_external_battle_camera_before_tree()
	world.add_child(camera)
	var initial:Vector2i=sim.players[seat].entry
	if REALM_HOME_YAW_READY:match_camera_offset=default_match_camera_offset(seat)
	focus=where(initial)
	if not restored.is_empty():
		focus=Vector3(restored.memory.focus[0],0.,restored.memory.focus[1])
		camera.size=restored.memory.zoom
	pan(Vector3.ZERO)
	_vc_startup_memory_probe("flora_before")
	flora.load_assets()
	_vc_startup_memory_probe("flora_after")
	var town_match:=compact_town_court_enabled() and realm_masonry_art and stronghold_dev and realm_difficulty=="normal" and (CompactV2Layout.valid_model(sim) or compact_unified_mechanics_active())
	var town_budget_mode:String=PRODUCT_TOWN_BUDGET_MODE if town_match and compact_unified_city_art_enabled() else "off"
	if town_match and not TownCourt.all_footprints(sim.map,CELL,town_budget_mode):
		if town_budget_mode!="off":
			push_warning("Town render budget kept closed; preserving existing town art: "+TownCourt.failure)
			town_budget_mode="off"
		if not TownCourt.all_footprints(sim.map,CELL,town_budget_mode):
			push_warning("Optional authentic town court kept closed: "+TownCourt.failure)
			town_match=false
	_vc_startup_memory_probe("terrain_before")
	draw_ground(town_match)
	_vc_startup_memory_probe("terrain_after")
	if town_match and not terrain_art.town_court_ground_enabled:town_match=false
	var curtain_match:=compact_curtain_art_enabled() and stronghold_dev and realm_difficulty=="normal" and (CompactV2Layout.valid_model(sim) or compact_unified_mechanics_active())
	# Fail closed for the whole match, not whichever seat happens to fail:
	# same authentic compound footprint on every team and restored map.
	if curtain_match and not CurtainCompound.all_footprints(sim.map,CELL):
		push_warning("Optional curtain art kept closed: "+CurtainCompound.failure)
		curtain_match=false
	_vc_startup_memory_probe("keeps_before")
	for player in sim.players:
		var base=Node3D.new()
		world.add_child(base)
		base.position=where(player.keep)
		base.scale=Vector3.ONE if stronghold_dev else Vector3.ONE*1.18
		base.rotation.y=atan2(float(player.entry.x-player.keep.x),float(player.entry.y-player.keep.y))
		if stronghold_dev:
			var entry_delta:Vector2=sim.map.world_position(player.entry-player.keep,CELL)
			base.rotation.y=atan2(entry_delta.x,entry_delta.y)
		if stronghold_dev:
			if not Precinct.mount(base,TEAMS[player.team],realm_masonry_art and sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"],town_match,town_budget_mode,PRODUCT_COHERENT_MASONRY and compact_unified_city_art_enabled()):return false
			if Precinct.pave(base,sim.map,player.keep,CELL,player.entry,player.team,realm_masonry_art and sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"],town_match)==null:return false
			if curtain_match and not (town_match and player.team==0):CurtainCompound.mount(base,player.team)
		else:Stronghold.new().attach_team_gatecourt(base,TEAMS[player.team])
		var label=Label3D.new()
		label.text="%s %d" % ["石衛" if player.team==0 else "灰原",player.seat+1]
		label.billboard=BaseMaterial3D.BILLBOARD_ENABLED
		label.font=locale.body
		label.font_size=40
		label.pixel_size=0.019
		label.position.y=4.0 if stronghold_dev else 3.25
		base.add_child(label)
		keep_views[player.seat]=base
		_vc_startup_memory_probe("keep_"+str(player.seat)+"_after")
	_vc_startup_memory_probe("stocks_before")
	var stock_art:=StockArt.new()
	var grove_material:ShaderMaterial=terrain_art._material(false,true)
	for pile in sim.stock:
		# Dynamic crops/timber have their paid site model, not an initial
		# resource pile. These are absent during an ordinary fresh launch.
		if pile.has("farm_site") or pile.has("woodlot_site"):continue
		var p=where(pile.pos)
		var first=world.get_child_count()
		if SatelliteFieldArt.is_field(self,pile.id):
			var field:=SatelliteFieldArt.mount(self,pile,stock_art,grove_material)
			if field==null:push_error("Satellite field presentation failed")
			resource_views[pile.id]=world.get_children().slice(first)
			continue
		if pile.source>=0:
			var marker:=Node3D.new()
			world.add_child(marker)
			marker.position=p
			if pile.kind==1:
				woodland.mount(marker,Vector3.ZERO,grove_material,hash(pile.pos))
				marker.scale=Vector3.ONE*0.40
			else:
				marker.add_child(stock_art.make(pile.kind,pile.id%3,Vector3.ZERO))
			marker.visible=false
		else:
			match int(pile.kind):
				0:
					mount_realm_stock(stock_art,pile,p,0)
				1:
					var grove:MeshInstance3D=woodland.mount(world,p,grove_material,hash(pile.pos))
					# Only the real starting six wood stocks on the explicit belt.
					# Keep the original per-fragment fog-aware model as fallback.
					if sim.map.resource_profile=="belt" and pile.owner>=0 and pile.id in sim.players[pile.owner].stocks:
						var grove_key:int=belt_photo_variant(hash(pile.pos),sim.map.hex)
						var photo:MeshInstance3D=null
						if compact_unified_mechanics_active() or compact_v4_product_match_active() or compact_v3_product_match_active() or ("--mature-groves" in OS.get_cmdline_user_args() and (Valley.valid_model(sim) or ((compact_v2_ui_enabled() or compact_v3_debug_ui_enabled()) and CompactV2Layout.valid_model(sim)))):
							for amount:float in [1.0,.90,.82]:
								var candidate=BeltPhotoPine.make_mature(grove_key,p,amount)
								if candidate==null:continue
								if BeltPhotoPine.fits_stock(self,pile.pos,candidate.mesh):
									photo=candidate
									grove.set_meta("mature_grove_amount",amount)
									break
								candidate.free()
						if photo==null:photo=BeltPhotoPine.make(grove_key,p)
						if photo!=null:
							grove.set_meta("belt_photo_mesh",photo.mesh)
							# Exact recovered V9 route only. The original full-mask fog
							# fallback and every stock/gameplay record stay unchanged.
							if Scope9.preview_enabled() and compact_v9_slot_active() and grove.has_meta("mature_grove_amount") and photo.mesh is ArrayMesh:
								var volume:Dictionary=V9WoodlandVolume.derive(photo.mesh)
								if not volume.is_empty() and BeltPhotoPine.fits_stock(self,pile.pos,volume.mesh):
									grove.set_meta("v9_original_photo_mesh",photo.mesh)
									grove.set_meta("v9_volume_record",volume)
									grove.set_meta("belt_photo_mesh",volume.mesh)
								else:push_warning("V9 woodland volume held; exact prior photo retained")
							grove.set_meta("belt_original_mesh",grove.mesh)
							grove.set_meta("belt_original_material",grove.material_override)
							grove.set_meta("belt_original_scale",grove.scale)
							photo.free()
				2:
					mount_realm_stock(stock_art,pile,p,2)
		resource_views[pile.id]=world.get_children().slice(first)
	_vc_startup_memory_probe("stocks_after")
	for i in sim.outposts.size():
		var p=where(sim.outposts[i].pos)
		var marker:=landmarks.create(i==0,Vector2(p.x,p.z).normalized())
		world.add_child(marker)
		marker.position=p
		flags[i]=marker
		flag_pieces[i]=[marker]
	if sim.forward_depot_enabled():
		depot_marker=draw_yard_hint(Vector3.ZERO,1.30);depot_marker.name="ForwardDepotMarker"
		depot_marker.material_override.albedo_color=Color("#e0c98e");depot_marker.hide()
		depot_caption=Label3D.new();depot_caption.name="ForwardDepotCaption";depot_caption.text="前線倉";depot_caption.font=locale.body;depot_caption.font_size=48
		depot_caption.pixel_size=.018;depot_caption.billboard=BaseMaterial3D.BILLBOARD_ENABLED;depot_caption.modulate=Color("#f7dfa0");depot_caption.no_depth_test=false;world.add_child(depot_caption);depot_caption.hide()
	for pad in sim.map.seats[seat].yards:
		yard_nodes.append(draw_yard_hint(where(pad)))
	expansion_marker=draw_yard_hint(where(expansion_guide.anchor(sim,seat)),1.40)
	expansion_marker.name="SuggestedFifthBarracks"
	expansion_marker.visible=false
	hall_selection_marker=null;hall_selection_key=-1
	production_marker=draw_yard_hint(Vector3.ZERO,1.95)
	production_marker.name="SelectedProductionFacility"
	production_marker.hide()
	if sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"]:
		resource_inspection_marker=draw_yard_hint(Vector3.ZERO,1.95)
		resource_inspection_marker.name="SelectedResourceNode"
		resource_inspection_marker.material_override.albedo_color=Color("#c3e0aa")
		resource_inspection_marker.hide()
		make_order_feedback_marker()
	rally_marker=draw_yard_hint(Vector3.ZERO,.64)
	rally_marker.name="CurrentRallyPoint"
	var rally_ink:StandardMaterial3D=rally_marker.material_override
	rally_ink.albedo_color=Color("#a9e1c7")
	rally_marker.hide()
	_vc_startup_memory_probe("ui_before")
	make_ui()
	_vc_startup_memory_probe("ui_after")
	if not restored.is_empty():
		for index:int in restored.memory.towers:update_enemy_tower_memory(index,true)
		if practice_guide!=null:
			var saved:Dictionary=restored.memory.guide
			practice_guide.selected_worker=saved.selected_worker
			practice_guide.direct_move=saved.direct_move
			practice_guide.direct_gather=saved.direct_gather
			practice_guide.own_drop=saved.own_drop
			practice_guide.tracked_gather=saved.tracked_gather.duplicate()
			practice_guide.actual_trade=saved.actual_trade
			if practice_guide.expanded!=saved.expanded:practice_guide.toggle_display()
	# Every terrain material, including the grove materials, is now present.
	# Opt-in changes only existing fog emission and never visibility authority.
	if r95_realm_visuals() and not terrain_art.set_cloud_shroud(true):
		push_error("R95 cloud asset unavailable; retaining prior atmosphere")
	_vc_startup_memory_probe("initial_refresh_before")
	refresh(0.0)
	_vc_startup_memory_probe("initial_refresh_after")
	if not restored.is_empty():set_match_paused(true)
	return true

func mount_realm_stock(stock_art:RefCounted,pile:Dictionary,at:Vector3,kind:int):
	var old=stock_art.make(kind,pile.id%3,at)
	if not realm_photo_stocks or sim.economy_profile not in ["grand_estates_realm","grand_estates_realm_charter"] or pile.owner<0 or pile.id not in sim.players[pile.owner].stocks:
		world.add_child(old);return
	var fresh:Node3D=PhotoBerry.make(pile.id%3,Vector3.ZERO) if kind==0 else PhotoOre.make(pile.id%3,Vector3.ZERO)
	if fresh==null:world.add_child(old);return
	var container:=Node3D.new();container.name="RealmStockSkin";container.position=at
	old.position=Vector3.ZERO
	container.add_child(old);container.add_child(fresh)
	fresh.visible=false
	container.set_meta("realm_stock_original",old)
	container.set_meta("realm_stock_photo",fresh)
	world.add_child(container)

func where(cell:Vector2i)->Vector3:
	var p:Vector2=sim.map.world_position(cell,CELL)
	return Vector3(p.x,0.0,p.y)

func cell_at(p:Vector3)->Vector2i:
	var y:float=p.z/CELL/(sqrt(3.0)*0.5) if sim.map.hex else p.z/CELL
	var x:float=p.x/CELL-0.5*y if sim.map.hex else p.x/CELL
	var center=Vector2i(roundi(x),roundi(y))
	var best=center
	var distance=INF
	for q in sim.map.area(center,1):
		var d=where(q).distance_squared_to(p)
		if d<distance:
			distance=d
			best=q
	return best

func color_mat(color:Color)->StandardMaterial3D:
	if not material_cache.has(color):
		var mat=StandardMaterial3D.new()
		mat.albedo_color=color
		mat.roughness=0.93
		material_cache[color]=mat
	return material_cache[color]

func mesh_at(p:Vector3,mesh:Mesh,tint:Color)->MeshInstance3D:
	var view=MeshInstance3D.new()
	view.mesh=mesh
	view.material_override=color_mat(tint)
	view.position=p
	world.add_child(view)
	return view

func box(p:Vector3,size:Vector3,tint:Color)->MeshInstance3D:
	var mesh=BoxMesh.new()
	mesh.size=size
	return mesh_at(p,mesh,tint)

func sphere(p:Vector3,size:Vector3,tint:Color)->MeshInstance3D:
	var mesh=SphereMesh.new()
	mesh.radial_segments=8
	mesh.rings=4
	var thing=mesh_at(p,mesh,tint)
	thing.scale=size
	return thing

## Optional suggested plots, not world blockers and not a filled footprint.
func draw_yard_hint(at:Vector3,edge:=1.67)->MeshInstance3D:
	var mesh:=SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	const WIDTH:=0.095
	const LEG:=0.59
	# Four thin brackets leave the floor, grass and workers readable underneath.
	for sx in [-1.0,1.0]:
		for sz in [-1.0,1.0]:
			var x:float=sx*edge
			var z:float=sz*edge
			yard_stroke(mesh,Vector2(x,z),Vector2(x-sx*LEG,z-sz*WIDTH))
			yard_stroke(mesh,Vector2(x,z-sz*WIDTH),Vector2(x-sx*WIDTH,z-sz*LEG))
	var marker=mesh_at(at+Vector3.UP*0.045,mesh.commit(),Color("#c9a565"))
	var ink:=StandardMaterial3D.new()
	ink.albedo_color=Color("#c9a565")
	ink.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	ink.cull_mode=BaseMaterial3D.CULL_DISABLED
	marker.material_override=ink
	marker.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return marker

func yard_stroke(mesh:SurfaceTool,a:Vector2,b:Vector2):
	var p:=Vector3(a.x,0,a.y)
	var q:=Vector3(b.x,0,a.y)
	var r:=Vector3(b.x,0,b.y)
	var s:=Vector3(a.x,0,b.y)
	for v in [p,q,r,p,r,s]:mesh.add_vertex(v)

const PRODUCT_PAID_WORKCOURT:=true
const PRODUCT_WORN_ROUTE_PROFILE:=true
func draw_ground(town_court:bool=false):
	terrain_art=Terrain.new()
	# Private road appearance only, isolated to explicitly selected compact v2/v3 maps.
	var mature_roads:bool=compact_unified_mechanics_active() or compact_v4_product_match_active() or compact_v3_product_match_active() or ("--mature-roads" in OS.get_cmdline_user_args() and (compact_v2_ui_enabled() or compact_v3_debug_ui_enabled()) and CompactV2Layout.valid_model(sim))
	world.add_child(terrain_art.build(sim.map,CELL,sight_texture,stronghold_dev or (CIVIC_LANDSCAPE_QUALIFIED and sim.map.profile_id=="spacious"),CIVIC_SOFT_FOG_QUALIFIED and sim.map.profile_id=="spacious",sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"],sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"],mature_roads,town_court,PRODUCT_PAID_WORKCOURT and compact_unified_city_art_enabled(),PRODUCT_WORN_ROUTE_PROFILE and compact_unified_city_art_enabled()))
	if sim.map.landscape_profile in ["ponds","river"]:
		var pond:=PondArt.build(sim.map,sight_texture)
		if pond!=null:
			pond.material_override.set_shader_parameter("realm_shallow",sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"])
			world.add_child(pond)

	if sim.map.landscape_profile=="highlands":
		var rock:=HighlandArt.build(sim.map,sight_texture)
		if rock!=null:world.add_child(rock)

func r95_realm_visuals()->bool:
	return R95_REALM_VISUALS_READY and stronghold_dev and sim.economy_profile=="grand_estates_realm" and realm_difficulty in ["normal","practice"] and sim.map.profile_id=="stronghold" and sim.map.resource_profile=="belt" and sim.map.landscape_profile in ["plain","woodlands"] and sim.map.resource_pattern==0 and (sim.settlement_profile=="classic" or sim.valley_compact_hall_combat_enabled()) and (sim.development_profile=="standard" or compact_unified_mechanics_active())

func premium_realm_hud()->bool:
	return sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"]

func r99_ironwork_hud()->bool:
	return R99_IRONWORK_HUD_READY and r95_realm_visuals() and (not Valley.is_identity(sim.map.mirror_layout_id) or (Valley.PRODUCT_READY and (Valley.valid_model(sim) or sim.valley_compact_hall_combat_enabled()) and realm_difficulty=="normal"))

func r102_city_field_folio()->bool:
	return R102_CITY_FIELD_FOLIO_READY and r99_ironwork_hud() and Valley.PRODUCT_READY and (Valley.valid_model(sim) or sim.valley_compact_hall_combat_enabled()) and realm_difficulty=="normal" and not staff_overview and get_viewport().get_visible_rect().size.x>=950.

func r109_command_folio()->bool:
	return R109_COMMAND_FOLIO_READY and r102_city_field_folio()

# Explicit native/Web research flag; old typed v1, other profiles and default
# compact v2/v3 retain their exact ordinary HUD and slot routes.
func compact_command_grid_enabled()->bool:
	return r109_command_folio() and (compact_unified_mechanics_active() or compact_v4_product_match_active() or compact_v3_product_match_active() or ("--compact-command-grid" in OS.get_cmdline_user_args() and (compact_v2_slot_active() or compact_v3_slot_active())))

func compact_grid_add(button:Button,ordinary_parent:Control):
	if not is_instance_valid(compact_action_grid):
		ordinary_parent.add_child(button)
		return
	compact_action_grid.add_child(button)
	compact_grid_tile(button)

# Presentation only. Never replace pressed connections, command identifiers,
# active/pending/disabled state, payment table or price-row child.
func compact_grid_tile(button:Button,grand:bool=false):
	if not is_instance_valid(compact_action_grid):return
	var portrait:=button.get_node_or_null("ArtPortrait") as TextureRect
	var pictured:bool=portrait!=null and portrait.visible and portrait.texture!=null
	var priced:=button.has_node("CommandPrice")
	var key:String="%s/%s/%s" % [str(portrait.texture.get_instance_id()) if pictured else "-",str(priced),str(grand)]
	if button.get_meta("compact_grid_style","")!=key:
		button.set_meta("compact_grid_style",key)
		var width:float=132. if grand else maxf(116.,button.custom_minimum_size.x)
		button.custom_minimum_size=Vector2(width,116.)
		button.add_theme_font_size_override("font_size",21 if fortified_field_hud_active() and grand else (19 if grand else 22))
		button.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		if pictured:
			portrait.set_anchors_preset(Control.PRESET_CENTER_TOP)
			portrait.offset_left=-27.;portrait.offset_right=27.;portrait.offset_top=2.;portrait.offset_bottom=53.
			portrait.mouse_filter=Control.MOUSE_FILTER_IGNORE
		for state:String in ["normal","hover","pressed","disabled"]:
			var skin:StyleBox=button.get_theme_stylebox(state).duplicate()
			skin.content_margin_left=3.;skin.content_margin_right=3.
			skin.content_margin_top=53. if pictured else 3.
			skin.content_margin_bottom=31. if priced else 2.
			button.add_theme_stylebox_override(state,skin)
		if priced:
			var row:=button.get_node("CommandPrice") as HBoxContainer
			row.offset_top=-31.;row.offset_bottom=-2.
	# Native existing fallback SVGs stay in their actual Button rather than
	# inventing art; genuine donor portraits are large and top-centered.

func compact_grid_retract_enabled()->bool:
	return is_instance_valid(compact_action_grid) and (compact_unified_mechanics_active() or compact_v4_product_match_active() or compact_v3_product_match_active() or "--compact-command-retract" in OS.get_cmdline_user_args())

func compact_grid_context(can_rally:bool,market_context:bool):
	if not is_instance_valid(compact_grid_heading):return
	var next:="交易" if market_context else ("訓練" if can_rally else ("建造" if deck_category=="build" else ("軍事" if deck_category=="train" else "資源")))
	if compact_grid_retract_enabled():
		next="城務指令"
		if selected_facility>=0 and selected_facility<sim.sites.size():
			var site:Dictionary=sim.sites[selected_facility]
			if site.owner==seat and site.hp>0. and visible_now(site.pos) and sim._visible(seat,site.pos):
				next=facility_name(site.kind)
				if can_rally:next+="  %d/4"%site.queue.size()
		elif status=="已選主城。":next="主城指令"
		else:
			var count:=0;var name:=""
			for id:int in picked_units():
				var a:Dictionary=sim._actor(seat,id)
				if a.is_empty() or not units.has(id) or not units[id].visible:continue
				count+=1;name=unit_name(a.kind)
			if count==1:next=name
			elif count>1:next="已選 %d 單位"%count
	if compact_grid_heading.text!=next:compact_grid_heading.text=next

# R348 native selected military context. Scope current real 2/4/6 scene,
# controller/model and view sight; do not create an action for worker/mixed
# groups, allied actors, facilities, hidden data, or unavailable gameplay.
# R102 is the normal native six-player title, not the private R218
# variant. Only this exact local view may opt into the same Stop authority;
# other model callers still receive the default R348 admission rules.
func _r348_native_r102_stop_view()->bool:
	return not OS.has_feature("web") and get_script()!=null and get_script().resource_path=="res://frontier_r46_parallel_fronts_view.gd" and has_method("_r334_exact_native_product_count") and int(call("_r334_exact_native_product_count"))==6 and sim!=null and sim.get("open_identity")=="v102_parallel_fronts_equal_neutral_model_v1"

# Only the already released exact R402 six private Web view gets the
# existing Stop capability. Native/R218 and other default callers retain
# their original scopes; no Guard March or other feature is admitted.
func _r452_private_r402_stop_view()->Node:
	if not OS.has_feature("web") or get_script()==null or get_script().resource_path!="res://frontier_r46_parallel_fronts_view.gd" or not has_method("_r334_exact_native_product_count") or int(call("_r334_exact_native_product_count"))!=6 or sim==null or sim.get("open_identity")!="v102_parallel_fronts_equal_neutral_model_v1" or not has_method("r402_web_route_gate_valid") or not bool(call("r402_web_route_gate_valid",false)):return null
	return self

func r348_military_command_context()->Dictionary:
	if not is_instance_valid(compact_action_grid) or not compact_grid_retract_enabled() or not has_method("_r334_exact_native_product_count") or int(call("_r334_exact_native_product_count"))==0:return {}
	if not is_processing_unhandled_input() or get_viewport().gui_disable_input or get_viewport().disable_3d or title_active or staff_overview or orientation_suspended or match_paused or transition_pending or debrief!=null or match_menu_open() or expanded_map_open() or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or selected_facility>=0 or selected_resource>=0:return {}
	var private_r402:Node=_r452_private_r402_stop_view()
	if OS.has_feature("web") and sim.players.size()==6 and private_r402==null and (not has_method("r272_web_route_gate_valid") or not bool(call("r272_web_route_gate_valid",false))):return {}
	if get_script().resource_path=="res://frontier_r51_spacing_view.gd" and bool(get("r252_loading")):return {}
	var offer:Dictionary=sim.r348_military_stop_offer(seat,picked_units(),_r348_native_r102_stop_view(),private_r402)
	if offer.is_empty():return {}
	for id:int in offer.ids:
		var actor:Dictionary=sim._actor(seat,id)
		if actor.is_empty() or not visible_now(actor.pos) or not units.has(id) or not is_instance_valid(units[id]) or not units[id].is_visible_in_tree():return {}
	return offer

func _r348_stop_icon()->ImageTexture:
	var image:=Image.new()
	image.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32"><rect x="5" y="5" width="22" height="22" rx="2" fill="none" stroke="#eeddb8" stroke-width="2"/><rect x="10" y="10" width="12" height="12" rx="1" fill="#eeddb8"/></svg>')
	return ImageTexture.create_from_image(image)

func _guard_advance_context()->Dictionary:
	if OS.has_feature("web") or sim.players.size() not in [4,6]:return {}
	return r348_military_command_context()

func _guard_advance_armed()->bool:
	var row:=_guard_advance_context()
	return not row.is_empty() and r_guard_advance_model==sim.get_instance_id() and r_guard_advance_selection==row.ids

func _guard_advance_refresh():
	var row:=_guard_advance_context()
	if row.is_empty():
		r_guard_advance_selection.clear()
		if is_instance_valid(r_guard_advance_button):r_guard_advance_button.hide();r_guard_advance_button.disabled=true
		return
	if not _guard_advance_armed():r_guard_advance_selection.clear()
	if not is_instance_valid(r_guard_advance_button) or r_guard_advance_button.get_parent()!=compact_action_grid:
		if is_instance_valid(r_guard_advance_button):r_guard_advance_button.hide();r_guard_advance_button.queue_free()
		r_guard_advance_button=order_button("警戒行軍","r_guard_advance")
		r_guard_advance_button.name="NativeGuardAdvance"
		compact_grid_add(r_guard_advance_button,compact_action_grid)
	r_guard_advance_button.text="取消行軍" if _guard_advance_armed() else "警戒行軍"
	r_guard_advance_button.tooltip_text="選可見空地；行軍途中攻擊射程內可見敵軍，之後繼續移動。不追入迷霧。"
	r_guard_advance_button.disabled=false;r_guard_advance_button.show()

func _guard_advance_toggle():
	if not is_instance_valid(r_guard_advance_button) or not r_guard_advance_button.is_visible_in_tree() or r_guard_advance_button.disabled or not touch.positions.is_empty():return
	var row:=_guard_advance_context()
	if row.is_empty():return
	if _guard_advance_armed():
		r_guard_advance_selection.clear();status="已取消警戒行軍目的地。"
	else:
		r_guard_advance_selection=row.ids.duplicate();r_guard_advance_model=sim.get_instance_id()
		status="警戒行軍｜點可見空地。"
	_guard_advance_refresh()

# This shares the exact existing released R402 pure military context.
# Each role is a subset of the player's CURRENT selection, not an order
# or a whole-map query. Unknown/unseen/dead actors fail closed.
func _r475_role_rows(row:Dictionary)->Dictionary:
	if _r452_private_r402_stop_view()==null or not _r454_private_production_context() or row.is_empty() or row.ids.size()<2 or row.ids.size()>64:return {}
	if not r_guard_advance_selection.is_empty():return {}
	var groups:Dictionary={}
	for id:int in row.ids:
		var actor:Dictionary=sim._actor(seat,id)
		if actor.is_empty() or actor.hp<=0. or id not in sim.players[seat].troop_ids or not visible_now(actor.pos) or not sim._visible(seat,actor.pos) or actor.kind not in ["spear","bow","horse","armour","siege_crew"]:return {}
		if not groups.has(actor.kind):groups[actor.kind]=[]
		groups[actor.kind].append(id)
	return groups if groups.size()>1 else {}

# R476 health belongs to each actual currently visible selected role.
# The existing R475 role rows are the sole source of identities; no
# other actors, historical HP, new controls, or simulation operations.
func _r476_role_health(groups:Dictionary)->Dictionary:
	var health:Dictionary={}
	for role:String in groups.keys():
		var hp:=0.
		var maximum:=0.
		for id:int in groups[role]:
			var actor:Dictionary=sim._actor(seat,id)
			if actor.is_empty() or actor.kind!=role or actor.hp<=0. or not visible_now(actor.pos) or not sim._visible(seat,actor.pos):return {}
			var limit:float=float(sim.unit_spec(role).get("hp",0.))
			if limit<=0.:return {}
			hp+=clampf(float(actor.hp),0.,limit);maximum+=limit
		health[role]={"count":groups[role].size(),"hp":ceili(hp),"max":ceili(maximum),"raw_hp":hp,"raw_max":maximum}
	return health

func _r476_mixed_role_card(full_hint:String):
	if _r452_private_r402_stop_view()==null or not is_instance_valid(realm_card) or not realm_card.is_visible_in_tree() or not is_instance_valid(realm_card_title) or not is_instance_valid(realm_card_hint) or not is_instance_valid(realm_card_icon):return
	var groups:=_r475_role_rows(r348_military_command_context())
	if groups.is_empty():return
	var health:=_r476_role_health(groups)
	if health.size()!=groups.size():return
	var abbreviated:Dictionary={"spear":"槍","bow":"弓","horse":"騎","armour":"甲","siege_crew":"攻城"}
	var parts:Array[String]=[]
	var detail:Array[String]=[]
	var count:=0;var total:=0.;var maximum:=0.
	for role:String in NATIVE_MUSTER_ROLES:
		if not health.has(role):continue
		var info:Dictionary=health[role]
		parts.append("%s%d %d/%d"%[abbreviated[role],info.count,info.hp,info.max])
		detail.append("%s ×%d 生命%d/%d"%[unit_name(role),info.count,info.hp,info.max])
		count+=info.count;total+=info.raw_hp;maximum+=info.raw_max
	# Existing two-line inspector, no extra row, layer, padding or input.
	# Don't attribute aggregate HP to the first role's portrait.
	var stack:Control=realm_card_icon.get_parent().get_parent() as Control
	if not is_instance_valid(stack):return
	stack.hide()
	var font:Font=realm_card_title.get_theme_font("font")
	var px:int=realm_card_title.get_theme_font_size("font_size")
	# Same existing 215 logical context minimum; also respect the actual
	# current card rectangle. Font metrics decide which truthful line fits.
	var width:float=maxf(0.,minf(215.,realm_card.size.x)-4.)
	var choices:Array[String]=[]
	if parts.size()==2:choices.append("·".join(parts))
	choices.append("%d名｜總生命%d/%d"%[count,ceili(total),ceili(maximum)])
	choices.append("總生命%d/%d"%[ceili(total),ceili(maximum)])
	choices.append("部隊%d名"%count)
	var line:String=choices[-1]
	if font!=null:
		for candidate:String in choices:
			if font.get_string_size(candidate,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x<=width:
				line=candidate;break
	realm_card_title.text=line
	realm_card_title.set_meta("r476_mixed_health_title",true)
	realm_card_title.tooltip_text="；".join(detail)
	# Keep the real existing order/status line untouched. Full per-role
	# detail remains available on the original R475 role action tiles.
	realm_card_hint.tooltip_text=full_hint+"｜"+"；".join(detail)

func _r475_role_refresh(row:Dictionary):
	# No new controls on native, other Web or modal routes.
	if r475_role_buttons.is_empty() and _r452_private_r402_stop_view()==null:return
	var groups:=_r475_role_rows(row)
	var health:=_r476_role_health(groups)
	for role:String in NATIVE_MUSTER_ROLES:
		if role=="worker":continue
		var b:Button=r475_role_buttons.get(role) as Button
		if not groups.has(role):
			if is_instance_valid(b):b.hide();b.disabled=true
			continue
		if not is_instance_valid(b) or b.get_parent()!=compact_action_grid:
			var tex:Texture2D=command_portrait(NATIVE_MUSTER_PORTRAITS[role])
			if tex==null and role=="armour":tex=load("res://ui/armour.png") as Texture2D
			if tex==null:continue
			b=Button.new();b.name="R475RoleFilter_"+role
			locale.button(b);hud_decorate(b)
			b.mouse_filter=Control.MOUSE_FILTER_STOP;b.focus_mode=Control.FOCUS_NONE
			if not set_portrait_tile(b,NATIVE_MUSTER_PORTRAITS[role]):
				b.icon=tex;b.expand_icon=true
			b.pressed.connect(_r475_role_pressed.bind(role,b.get_instance_id()))
			b.button_down.connect(_r475_role_down.bind(role,b.get_instance_id()))
			b.button_up.connect(_r475_role_up.bind(role,b.get_instance_id()))
			compact_grid_add(b,compact_action_grid)
			r475_role_buttons[role]=b
		var caption:String="選%s ×%d"%[unit_name(role),groups[role].size()]
		if health.has(role):caption+="\n生命%d/%d"%[health[role].hp,health[role].max]
		if b.text!=caption:b.text=caption
		b.tooltip_text="只選目前已選取且可見的%s；不改動任何部隊命令。"%unit_name(role)
		b.disabled=false;b.show()

func _r475_role_geometry(b:Button)->Array:
	return [b.get_global_rect(),get_viewport().get_visible_rect()]

func _r475_role_button_safe(role:String,instance:int)->bool:
	if _r452_private_r402_stop_view()==null or not _r454_private_production_context() or not is_instance_valid(compact_action_grid):return false
	var b:Button=r475_role_buttons.get(role) as Button
	if not is_instance_valid(b) or b.get_instance_id()!=instance or b.get_parent()!=compact_action_grid or not b.is_visible_in_tree() or b.disabled or not touch.positions.is_empty():return false
	var h=get("r301_battle_hud")
	if h==null or not h.active(self) or not h.cached_css_measured or not is_instance_valid(h.root) or h.root.get_meta("r70_hud_geometry_hold",true):return false
	var safe:Rect2=h.root.get_meta("r70_hud_safe_rect",Rect2())
	var rect:Rect2=b.get_global_rect()
	var clip:Rect2=rect.intersection(safe)
	var parent:Node=b.get_parent()
	while is_instance_valid(parent):
		if parent is Control and parent.clip_contents:clip=clip.intersection(parent.get_global_rect())
		parent=parent.get_parent()
	if clip!=rect or not safe.encloses(rect) or minf(clip.size.x,clip.size.y)*h.cached_css_scale<44.-.01:return false
	for item:Button in h._r301_buttons(self):
		if item!=b and item.is_visible_in_tree() and rect.intersects(item.get_global_rect()):return false
	var connections:Array=b.pressed.get_connections()
	return connections.size()==1 and connections[0].get("callable",Callable())==Callable(self,"_r475_role_pressed").bind(role,instance)

func _r475_role_down(role:String,instance:int):
	if not _r475_role_button_safe(role,instance):return
	var row:=r348_military_command_context()
	var roles:=_r475_role_rows(row)
	if not roles.has(role):return
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	if not is_instance_valid(router):return
	r475_press_token+=1;r475_press_active=true;r475_press_pending=false
	r475_press_blocked=r_touch_raw_ids.size()>1 or not touch.positions.is_empty()
	r475_press_role=role;r475_press_model=sim.get_instance_id();r475_press_epoch=router.r122_route_epoch
	r475_press_ids=row.ids.duplicate();r475_press_subset=roles[role].duplicate()
	r475_press_geom=_r475_role_geometry(r475_role_buttons[role])

func _r475_role_up(role:String,instance:int):
	if role==r475_press_role and is_instance_valid(r475_role_buttons.get(role)) and r475_role_buttons[role].get_instance_id()==instance:r475_press_active=false

func _r475_role_pressed(role:String,instance:int):
	if not r475_press_active or r475_press_pending or r475_press_blocked or role!=r475_press_role or not _r475_role_button_safe(role,instance) or r475_press_model!=sim.get_instance_id() or r_touch_raw_ids.size()>1 or r475_press_geom!=_r475_role_geometry(r475_role_buttons[role]):return
	r475_press_pending=true
	_r475_role_finish.call_deferred(r475_press_token,role,instance)

func _r475_role_finish(token:int,role:String,instance:int):
	if token!=r475_press_token or not r475_press_pending:return
	r475_press_pending=false
	if r475_press_active or r475_press_blocked or not _r475_role_button_safe(role,instance) or sim.get_instance_id()!=r475_press_model or not r_touch_raw_ids.is_empty() or not touch.positions.is_empty() or r475_press_geom!=_r475_role_geometry(r475_role_buttons[role]):return
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	if not is_instance_valid(router) or router.r122_route_epoch!=r475_press_epoch:return
	var row:=r348_military_command_context()
	var roles:=_r475_role_rows(row)
	if not roles.has(role) or row.ids!=r475_press_ids or roles[role]!=r475_press_subset:return
	var ids:Array=roles[role]
	# Same local-selection effects as existing army/box selection.
	# Only selected IDs and presentation change; no payment or actor write.
	depot_abandon_confirm=false
	clear_resource_inspection()
	if placement_ui_active():placement_ui_feedback.clear()
	selected_facility=-1
	selected_group.assign(ids)
	selected=ids[0]
	status="已選 %s ×%d"%[unit_name(role),ids.size()]
	compact_grid_after_selection()

func _r348_refresh_military_context():
	_guard_advance_refresh()
	var row:Dictionary=r348_military_command_context()
	# Exact released private R402 military-only strip. The inspector
	# already supplies role/selection identity; don't squeeze a duplicate
	# heading beside the measured close button. Restore on other contexts.
	if is_instance_valid(compact_grid_heading):
		var compact_military:bool=not row.is_empty() and _r452_private_r402_stop_view()!=null
		if compact_military:
			if compact_grid_heading.visible:compact_grid_heading.hide()
			compact_grid_heading.set_meta("r453_private_military_heading_hidden",true)
		elif compact_grid_heading.has_meta("r453_private_military_heading_hidden"):
			compact_grid_heading.remove_meta("r453_private_military_heading_hidden")
			compact_grid_heading.show()
	if row.is_empty():
		if is_instance_valid(r348_military_stop_button):r348_military_stop_button.hide();r348_military_stop_button.disabled=true
		_r475_role_refresh(row)
		return
	# Only pure military selection hides unrelated building/training/economy
	# category controls. Next ordinary refresh restores their original rules
	# for workers/buildings/other contexts. Paid progress stays available
	# through GrandControls, and native manual close/reopen remains intact.
	for b:Button in ordinary_build_buttons:b.hide()
	for b:Button in training_buttons:b.hide()
	for b in [deck_build_tab,deck_train_tab,deck_economy_tab,workshop_button,watchtower_button,storehouse_button,woodlot_button,depot_button,market_build_button,charter_tab_button,rally_arm,rally_clear]:
		if is_instance_valid(b):b.hide()
	for b:Button in market_source_buttons:b.hide()
	if is_instance_valid(compact_grid_heading):compact_grid_heading.text="部隊指令 %d 名"%row.ids.size()
	if not is_instance_valid(r348_military_stop_button) or r348_military_stop_button.get_parent()!=compact_action_grid:
		if is_instance_valid(r348_military_stop_button):r348_military_stop_button.hide();r348_military_stop_button.queue_free()
		r348_military_stop_button=order_button("停止","r348_military_stop")
		r348_military_stop_button.name="R348MilitaryStop"
		r348_military_stop_button.icon=_r348_stop_icon()
		r348_military_stop_button.expand_icon=true
		r348_military_stop_button.add_theme_constant_override("icon_max_width",27)
		compact_grid_add(r348_military_stop_button,compact_action_grid)
	r348_military_stop_button.text="停止 %d"%row.active.size() if not row.active.is_empty() else "已停止"
	r348_military_stop_button.tooltip_text="停止目前移動／攻擊；不撤銷付費訓練，不改變血量，並可再點地面或敵軍下令。"
	r348_military_stop_button.disabled=row.active.is_empty()
	r348_military_stop_button.show()
	_r475_role_refresh(row)

func _r348_issue_military_stop():
	if not is_instance_valid(r348_military_stop_button) or not r348_military_stop_button.is_inside_tree() or not r348_military_stop_button.is_visible_in_tree() or r348_military_stop_button.disabled or not touch.positions.is_empty():return
	var row:=r348_military_command_context()
	if row.is_empty() or row.active.is_empty():return
	var private_r402:Node=_r452_private_r402_stop_view()
	var stopped:Array[int]=sim.r348_stop_military(seat,row.ids,_r348_native_r102_stop_view(),private_r402)
	if stopped.is_empty():return
	status="已停止 %d 名部隊｜可重新下令。"%stopped.size()
	# Keep the selected soldiers and their command context, not another
	# picker, fake movement marker or automatic attack target.
	compact_grid_want_open=true
	_r348_refresh_military_context()

# These functions own only local presentation. They never reset touch,
# selection, pending/rally state, orders, camera, simulation or save data.
func compact_grid_after_order():
	# Keep the actual Stop control immediately reachable after a military
	# move/attack. Other ordinary actions retain inherited retract behavior.
	if compact_grid_retract_enabled():compact_grid_want_open=not r348_military_command_context().is_empty()

func compact_grid_after_selection():
	_native_foundation_inspect_clear()
	r_guard_advance_selection.clear()
	if compact_grid_retract_enabled():compact_grid_want_open=true

# Presentation-only deferred refresh after Container has laid out the actual
# native controls. Coalesced per current view, no new input or command path.
var r100_command_faces_pending:bool=false
func _r100_request_command_faces():
	if get_script().resource_path!="res://frontier_r51_spacing_view.gd" or r100_command_faces_pending:return
	r100_command_faces_pending=true
	call_deferred("_r100_refresh_command_faces")
func _r100_refresh_command_faces():
	r100_command_faces_pending=false
	if not is_inside_tree():return
	R66CommandArtHUD.refresh(self)

# Only an exact child may enter a personal-elimination spectator
# phase. The native team winner remains authoritative; legacy routes
# are never changed by this default-false presentation/input hook.
func _r455_team_spectator_active()->bool:return false

func compact_grid_manual(open:bool):
	if _r455_team_spectator_active():return
	if not compact_grid_retract_enabled() or title_active or match_paused or transition_pending or not pending.is_empty() or rally_mode or construction_retreat_actor>=0:return
	compact_grid_want_open=open
	compact_grid_present()
	_r102_reflow()
	_r100_request_command_faces()

func compact_grid_toggle_button(name:String,text:String,open:bool)->Button:
	var b:=Button.new();b.name=name;b.text=text;locale.button(b)
	b.custom_minimum_size=Vector2(118.,76.)
	b.add_theme_font_size_override("font_size",23)
	hud_decorate(b)
	b.pressed.connect(compact_grid_manual.bind(open))
	return b

# Find the actual existing cancel control for the currently armed order.
# Unsupported state keeps the full original tray: never strand cancellation.
func compact_grid_armed_button()->Button:
	if rally_mode:return rally_arm
	if pending=="barracks":return ordinary_build_buttons[0]
	if pending=="stable":return ordinary_build_buttons[1]
	if pending=="watchtower":return watchtower_button
	if pending=="storehouse":return storehouse_button
	if pending=="siege_workshop":return workshop_button
	if pending=="market":return market_build_button
	if pending=="woodlot":return woodlot_button
	if pending in ["forward_depot","forward_depot_assign"]:return depot_button
	var wanted:="construction_retreat" if construction_retreat_actor>=0 else ("grand_house" if pending=="housing" else ("grand_farm" if pending=="farm" else ""))
	if not wanted.is_empty() and grand_controls!=null:
		for i:int in grand_controls.actions.size():
			if grand_controls.actions[i]==wanted:return grand_controls.buttons[i]
	return null

func compact_grid_restore_target():
	if not is_instance_valid(compact_grid_target_button):return
	if compact_grid_target_button.get_parent()==compact_grid_target_row:
		compact_grid_target_button.reparent(compact_action_grid,false)
		compact_action_grid.move_child(compact_grid_target_button,clampi(compact_grid_target_index,0,compact_action_grid.get_child_count()-1))
	compact_grid_target_button=null;compact_grid_target_index=-1

func compact_grid_present():
	if not compact_grid_retract_enabled() or not is_instance_valid(compact_grid_tabs) or not is_instance_valid(compact_grid_target_row):return
	if _r455_team_spectator_active():
		compact_grid_restore_target()
		compact_grid_tabs.hide();compact_action_grid.hide();compact_grid_target_row.hide()
		if is_instance_valid(compact_grid_reopen):compact_grid_reopen.hide()
		if is_instance_valid(compact_grid_close):compact_grid_close.hide()
		return
	var targeting:bool=not pending.is_empty() or rally_mode or construction_retreat_actor>=0
	var candidate:Button=compact_grid_armed_button() if targeting else null
	# GrandControls.refresh and refresh_deck have already applied exact
	# enabled/visible requirements; local visible (not visibility in hidden
	# ancestor) is deliberate. Never invent a cancel for an invalid order.
	var can_retract:bool=is_instance_valid(candidate) and candidate.visible and not candidate.disabled
	if can_retract and candidate.get_parent() not in [compact_action_grid,compact_grid_target_row]:can_retract=false
	if not can_retract or candidate!=compact_grid_target_button:compact_grid_restore_target()
	if can_retract and candidate!=compact_grid_target_button:
		compact_grid_target_index=candidate.get_index()
		candidate.reparent(compact_grid_target_row,false)
		compact_grid_target_button=candidate
	var expanded:bool=not can_retract and (compact_grid_want_open or targeting)
	compact_grid_tabs.visible=expanded
	compact_action_grid.visible=expanded
	compact_grid_target_row.visible=can_retract
	compact_grid_reopen.visible=not expanded and not can_retract
	compact_grid_close.disabled=targeting
	if can_retract:
		compact_grid_target_label.text="集合點" if rally_mode else ("選擇空地" if construction_retreat_actor>=0 else "選擇地點")
		if placement_ui_active() and placement_ui_kind(pending) and not rally_mode and construction_retreat_actor<0:
			# Keep identical dimensions/cancel button; no extra intercepting UI.
			compact_grid_target_label.text="未付款" if placement_ui_feedback.get("state","")=="rejected" else "選擇空地"

# Measure the original visible button minimums. Prefer one full-width row,
# permitting 6+ actual controls when they fit; never shrink or omit actions.
func compact_grid_fit_columns(available:float):
	if not compact_grid_retract_enabled() or not compact_action_grid.visible:return
	var widths:Array[float]=[]
	for child:Node in compact_action_grid.get_children():
		if child is Button and child.visible:widths.append(child.get_combined_minimum_size().x)
	if widths.is_empty():return
	var gap:=float(compact_action_grid.get_theme_constant("h_separation"))
	var best:=1
	for cols:int in range(widths.size(),0,-1):
		var column:Array[float]=[];column.resize(cols);column.fill(0.)
		for i:int in widths.size():column[i%cols]=maxf(column[i%cols],widths[i])
		var total:=gap*float(cols-1)
		for width:float in column:total+=width
		if total<=available:best=cols;break
	if compact_action_grid.columns!=best:compact_action_grid.columns=best


func hud_tile(role:String="normal")->StyleBox:
	if fortified_field_hud_active():return V7FieldHUD.tile(role)
	if r102_city_field_folio():return FieldFolio.tile(role)
	return IronworkHUD.tile(role) if r99_ironwork_hud() else PremiumHUD.tile(role)

func hud_decorate(button:Button):
	if fortified_field_hud_active():V7FieldHUD.decorate(button)
	elif r102_city_field_folio():FieldFolio.decorate(button)
	elif r99_ironwork_hud():IronworkHUD.decorate(button)
	else:PremiumHUD.decorate(button)

func hud_panel_skin(fill:Color,edge:Color,role:String="side")->StyleBox:
	var original:StyleBox=panel_skin(fill,edge)
	if fortified_field_hud_active():return V7FieldHUD.adapted(role,original)
	if r102_city_field_folio():return FieldFolio.adapted(role,original)
	return IronworkHUD.adapted(role,original) if r99_ironwork_hud() else original

func panel_skin(fill:Color,edge:Color)->StyleBoxFlat:
	if enable_recovery_hud_skin:return RecoveryHudSkin.tile(fill,edge)
	var skin=StyleBoxFlat.new()
	skin.bg_color=fill
	skin.border_color=edge
	skin.set_border_width_all(1)
	skin.set_corner_radius_all(2)
	skin.content_margin_left=12.0
	skin.content_margin_right=12.0
	skin.content_margin_top=5.0
	skin.content_margin_bottom=5.0
	return skin

func actual_portrait_assets_ready()->bool:
	for kind in ["villager","house","farm","barracks","stable","spearman","archer","cavalry"]:
		if not ResourceLoader.exists("res://ui/portraits/%s.png"%kind):return false
	return true

func command_portrait(kind:String)->Texture2D:
	if kind.is_empty():return null
	if enable_art_portraits:
		# R93 original studio renders of exact licensed source geometry.
		# Selected role and button artwork only, never a new native command.
		# Private exact 4P route only; other views and original assets unchanged.
		if get_script()!=null and get_script().resource_path=="res://frontier_r51_spacing_view.gd" and sim!=null and sim.players.size()==4 and seat==0 and int(get("lab_count"))==4 and kind in ["villager","archer"]:
			var detail_path:="res://ui/portraits/r93/%s.png"%kind
			if ResourceLoader.exists(detail_path,"Texture2D"):
				var cache_key:="r93:"+kind
				if not portrait_textures.has(cache_key):portrait_textures[cache_key]=load(detail_path) as Texture2D
				var detail:=portrait_textures[cache_key] as Texture2D
				if detail!=null and detail.get_size()==Vector2(512.,512.):return detail
		# Source-rendered building action portraits, exact native four-player
		# branch only. Actual pre-existing button/price/selection remain.
		if get_script()!=null and get_script().resource_path=="res://frontier_r51_spacing_view.gd" and sim!=null and sim.players.size()==4 and seat==0 and int(get("lab_count"))==4 and kind in ["barracks","stable","house","farm","storehouse"]:
			var building_path:="res://ui/portraits/r104/%s.png"%kind
			if ResourceLoader.exists(building_path,"Texture2D"):
				var cache_key:="r104:"+kind
				if not portrait_textures.has(cache_key):portrait_textures[cache_key]=load(building_path) as Texture2D
				var detail:=portrait_textures[cache_key] as Texture2D
				if detail!=null and detail.get_size()==Vector2(512.,512.):return detail
		var portrait_path:="res://ui/portraits/%s.png"%kind
		if ResourceLoader.exists(portrait_path):
			if not portrait_textures.has(kind):portrait_textures[kind]=load(portrait_path)
			return portrait_textures[kind]
	var svg_path:="res://ui/%s.svg"%kind
	return load(svg_path) if ResourceLoader.exists(svg_path) else null

func set_portrait_tile(button:Button,kind:String,large:bool=false)->bool:
	var path:="res://ui/portraits/%s.png"%kind
	var tile:TextureRect=button.get_node_or_null("ArtPortrait")
	if not enable_art_portraits or kind.is_empty() or not ResourceLoader.exists(path):
		if tile!=null and tile.visible:
			tile.hide()
			for state in (["normal","hover","pressed","disabled"] if premium_realm_hud() else ["normal","hover","pressed"]):
				var reset:StyleBox=button.get_theme_stylebox(state).duplicate()
				reset.content_margin_left=12.;reset.content_margin_right=12.
				button.add_theme_stylebox_override(state,reset)
		return false
	var desired:=command_portrait(kind)
	if tile!=null and tile.visible and tile.texture==desired:
		return true
	if tile==null:
		tile=TextureRect.new();tile.name="ArtPortrait"
		tile.mouse_filter=Control.MOUSE_FILTER_IGNORE
		tile.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		tile.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		button.add_child(tile)
	var geom:=Vector2(50,50) if large and premium_realm_hud() else (Vector2(42,42) if large else Vector2(36,36))
	tile.position=Vector2(2,13) if large and premium_realm_hud() else (Vector2(2,16) if large else Vector2(1,0))
	tile.size=geom
	tile.texture=desired;tile.show()
	button.icon=null
	for state in (["normal","hover","pressed","disabled"] if premium_realm_hud() else ["normal","hover","pressed"]):
		var skin:StyleBox=button.get_theme_stylebox(state).duplicate()
		skin.content_margin_left=geom.x+3.
		skin.content_margin_right=3.
		button.add_theme_stylebox_override(state,skin)
	return true

func order_button(title:String,action:String,icon_path:String="")->Button:
	var button=Button.new()
	button.text=title
	locale.button(button)
	button.custom_minimum_size=Vector2(112,76)
	button.add_theme_font_size_override("font_size",23)
	button.add_theme_color_override("font_color",Color("#ebdebd"))
	button.add_theme_color_override("font_hover_color",Color("#fff4ce"))
	button.add_theme_stylebox_override("normal",panel_skin(Color("#342c25"),Color("#8b704b")))
	button.add_theme_stylebox_override("hover",panel_skin(Color("#4a4032"),Color("#dab97a")))
	button.add_theme_stylebox_override("pressed",panel_skin(Color("#485b55"),Color("#e6ca87")))
	if premium_realm_hud() and action not in ["rematch","debrief_title"]:hud_decorate(button)
	if not icon_path.is_empty():
		if not set_portrait_tile(button,icon_path.get_file().get_basename()):
			button.icon=command_portrait(icon_path.get_file().get_basename())
			button.add_theme_constant_override("icon_max_width",30)
			button.expand_icon=true
	if MatchModel.BUILD.has(action) or MatchModel.UNIT.has(action):
		if premium_realm_hud() and button.has_node("ArtPortrait"):
			var role:TextureRect=button.get_node("ArtPortrait")
			role.position=Vector2(2,0);role.size=Vector2(38,38) if r109_command_folio() else Vector2(42,42)
			button.add_theme_font_size_override("font_size",20)
			for state in ["normal","hover","pressed","disabled"]:
				var st:StyleBox=button.get_theme_stylebox(state).duplicate()
				st.content_margin_left=41. if r109_command_folio() else 45.;st.content_margin_right=3.
				button.add_theme_stylebox_override(state,st)
		bind_command_price(button,action)
	if action in ["two","four","six","grand_toggle","grand_forestry_toggle","rematch","debrief_title"]:
		button.pressed.connect(queue_ui_transition.bind(action))
	else:
		button.pressed.connect(command.bind(action))
	return button

# Label-only second row inside the existing command hit boxes. Cost is
# derived from the same command tables as payment, never used to gate input.
func bind_command_price(button:Button,action:String,explicit:Array=[]):
	var cost:Array=explicit if not explicit.is_empty() else (MatchModel.BUILD[action].cost if MatchModel.BUILD.has(action) else MatchModel.UNIT[action].cost)
	for state in (["normal","hover","pressed","disabled"] if premium_realm_hud() else ["normal","hover","pressed"]):
		var skin:StyleBox=button.get_theme_stylebox(state).duplicate()
		skin.content_margin_bottom=34. if premium_realm_hud() else 39.0
		button.add_theme_stylebox_override(state,skin)
	var row:=HBoxContainer.new()
	row.name="CommandPrice"
	row.mouse_filter=Control.MOUSE_FILTER_IGNORE
	row.alignment=BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation",2)
	button.add_child(row)
	row.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	row.offset_left=2.0
	row.offset_right=-2.0
	row.offset_top=-34. if premium_realm_hud() else -40.0
	row.offset_bottom=-3.0
	if cost.count(0)==0:button.custom_minimum_size.x=138.0
	elif r109_command_folio():button.custom_minimum_size.x=100.0
	var items:Array[Dictionary]=[]
	for k in cost.size():
		if cost[k]<=0:continue
		var group:=HBoxContainer.new()
		group.mouse_filter=Control.MOUSE_FILTER_IGNORE
		group.add_theme_constant_override("separation",0)
		row.add_child(group)
		var symbol:=TextureRect.new()
		symbol.custom_minimum_size=Vector2(16.0,18.0)
		symbol.mouse_filter=Control.MOUSE_FILTER_IGNORE
		symbol.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		symbol.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		symbol.texture=command_resource_symbol(k)
		if premium_realm_hud():symbol.modulate=[Color("#dfc47e"),Color("#d7b182"),Color("#a5c1cc")][k]
		group.add_child(symbol)
		var count:=Label.new()
		locale.label(count)
		count.mouse_filter=Control.MOUSE_FILTER_IGNORE
		count.text=str(cost[k])
		count.add_theme_font_size_override("font_size",20 if r109_command_folio() else 21)
		group.add_child(count)
		var deficit:=ColorRect.new()
		deficit.mouse_filter=Control.MOUSE_FILTER_IGNORE
		deficit.color=Color.WHITE
		count.add_child(deficit)
		deficit.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
		deficit.offset_top=-2.5
		deficit.offset_bottom=-1.0
		deficit.hide()
		items.append({"index":k,"cost":int(cost[k]),"node":group,"mark":deficit,"label":count})
	command_prices[action]={"row":row,"items":items}
	button.tooltip_text="  ".join(Array(items).map(func(item):return "%s %d" % [["糧食","木材","鐵礦"][item.index],item.cost]))

func command_resource_symbol(kind:int)->ImageTexture:
	# Only the current 4P native scene uses R97 originals; every historic route stays intact.
	if get_script().resource_path=="res://frontier_r51_spacing_view.gd":
		if kind<0 or kind>2:return null
		var art_key:=kind+97
		if price_symbols.has(art_key):return price_symbols[art_key]
		var paths:Array[String]=[
			'<path d="M15 59C23 39 32 23 48 9M31 60C37 38 47 24 60 16M8 52C16 35 20 20 20 9" fill="none" stroke="#bbb" stroke-width="3.5" stroke-linecap="round"/><path d="M20 27C9 24 7 15 10 10C20 13 24 19 20 27ZM23 38C13 36 11 28 12 24C22 26 26 31 23 38ZM31 26C28 16 32 7 40 4C43 13 38 22 31 26ZM38 30C44 19 53 17 61 19C60 29 48 33 38 30ZM30 43C29 34 34 28 43 27C46 36 39 42 30 43ZM30 52C40 44 49 44 55 48C50 56 41 58 30 52ZM22 47C9 47 6 41 6 35C16 34 24 40 22 47Z" fill="#fff"/><path d="M11 54L38 61M13 50L40 57" stroke="#888" stroke-width="3" stroke-linecap="round"/>',
			'<path d="M12 15L43 4Q55 3 58 14L56 26L25 40Z" fill="#aaa"/><path d="M16 23L46 13M18 31L53 19" stroke="#ddd" stroke-width="3"/><path d="M7 33L41 19Q55 19 57 31L55 45L20 60Z" fill="#999"/><path d="M17 39L48 28M23 53L52 40" stroke="#ddd" stroke-width="3"/><ellipse cx="16" cy="46" rx="12" ry="15" fill="#fff"/><ellipse cx="16" cy="46" rx="8" ry="10" fill="#999"/><ellipse cx="16" cy="46" rx="5" ry="6.5" fill="#eee"/><ellipse cx="16" cy="46" rx="2" ry="3" fill="#777"/><path d="M34 12Q43 7 48 9" stroke="#fff" stroke-width="2" fill="none"/>',
			'<path d="M3 40L13 17L33 6L49 15L61 34L56 52L34 60L13 53Z" fill="#aaa"/><path d="M13 17L31 25L33 6Z" fill="#eee"/><path d="M31 25L49 15L33 6Z" fill="#fff"/><path d="M31 25L42 44L61 34L49 15Z" fill="#ddd"/><path d="M3 40L13 17L31 25L20 43Z" fill="#bbb"/><path d="M20 43L42 44L31 25Z" fill="#fff"/><path d="M20 43L34 60L13 53L3 40Z" fill="#777"/><path d="M42 44L34 60L56 52L61 34Z" fill="#888"/><path d="M31 25L42 44L20 43Z" stroke="#777" stroke-width="1.5" fill="none"/>']
		var source:="<svg xmlns='http://www.w3.org/2000/svg' width='512' height='512' viewBox='0 0 64 64'>"+paths[kind]+"</svg>"
		var icon:=Image.new()
		if icon.load_svg_from_string(source)==OK:
			var tex:=ImageTexture.create_from_image(icon)
			price_symbols[art_key]=tex
			return tex
	if r99_ironwork_hud():return IronworkHUD.resource_symbol(kind)
	var key:int=kind+3 if premium_realm_hud() else kind
	if price_symbols.has(key):return price_symbols[key]
	var paths:=["M6 11V5M6 7C2 7 1 3 1 2C4 2 6 4 6 7M6 8C6 5 8 3 11 3C11 6 9 8 6 8",
		"M2 8L8 2L11 5L5 11Z M2 8L5 11M3 8L4 9",
		"M1 7L4 3H9L11 7L9 10H3Z M4 3L5 7H11"]
	var im:=Image.new()
	if im.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 12 12"><path d="%s" fill="none" stroke="#ffffff" stroke-width="1.25" stroke-linejoin="round" stroke-linecap="round"/></svg>'%[32 if premium_realm_hud() else 12,32 if premium_realm_hud() else 12,paths[kind]])!=OK:return null
	var tex:=ImageTexture.create_from_image(im)
	price_symbols[key]=tex
	return tex

func refresh_command_prices(bank:Array):
	for action in command_prices:
		var entry:Dictionary=command_prices[action]
		entry.row.visible=pending!=action
		for item in entry.items:
			var shortage:bool=bank[item.index]<item.cost
			var tone:=Color("#eda88d") if shortage else Color("#d4bf91")
			if item.mark.visible!=shortage:item.mark.visible=shortage
			if item.node.modulate!=tone:item.node.modulate=tone

func rally_icon(clear:bool)->ImageTexture:
	var image:=Image.new()
	var path:="M7 4v16 M7 5c4-4 6 3 12 0v8c-6 3-8-4-12 0 M5 20h5"
	if clear:path="M7 7l10 10 M17 7L7 17"
	image.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><path d="%s" fill="none" stroke="#eeddb8" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>'%path)
	return ImageTexture.create_from_image(image)

# No effect on game commands, sight or camera; the deck only selects which existing
# command surfaces are exposed. A pending placement is never silently cancelled.
func realm_forestry_ui()->bool:
	return sim.realm_forestry_enabled() and GrandControls.REALM_FORESTRY_UI_ENABLED

func set_deck_category(category:String):
	if not pending.is_empty() or rally_mode:return
	if category not in ["build","train"] and not (realm_forestry_ui() and category=="economy"):return
	construction_retreat_actor=-1
	deck_category=category
	refresh_deck()

# Actual typed native 4P/6P production selection must not advertise a
# unit that the selected hall's unchanged command authority rejects.
# Retain the original real tile, portrait, fee row and signal. This does
# not alter generic training, legacy routes, other Web or the model's rules.
# Exact current private six Web facility presentation only. The model's
# train(), payment, queue and authority remain precisely unchanged.
func _r454_private_production_context()->bool:
	return OS.has_feature("web") and get_script()!=null and get_script().resource_path=="res://frontier_r46_parallel_fronts_view.gd" and is_inside_tree() and get_tree().current_scene==self and sim!=null and sim.players.size()==6 and sim.open_identity=="v102_parallel_fronts_equal_neutral_model_v1" and seat==0 and has_method("r402_web_route_gate_valid") and bool(call("r402_web_route_gate_valid",false)) and not title_active and not transition_pending and not staff_overview and not match_paused and not orientation_suspended and debrief==null and not match_menu_open() and not expanded_map_open() and is_processing_unhandled_input() and not get_viewport().gui_disable_input and not get_viewport().disable_3d and sim._can_order(seat)

func native_selected_train_capacity()->Dictionary:
	# Exact production authority: training reserves population before
	# birth, including paid queues in every own hall, not just alive units.
	var native_product:bool=not OS.has_feature("web") and has_method("_r334_exact_native_product_count") and int(call("_r334_exact_native_product_count")) in [4,6] and sim!=null and sim.open_identity in ["v17_civic_crossroads_timber_model_4p_v1","v102_parallel_fronts_equal_neutral_model_v1"]
	if not native_product and not _r454_private_production_context():return {}
	if selected_facility<0 or selected_facility>=sim.sites.size():return {}
	var site:Dictionary=sim.sites[selected_facility]
	if site.owner!=seat or site.kind not in ["barracks","stable","siege_workshop"] or not site.done or site.hp<=0. or not sim._live_hall_site(site) or not visible_now(site.pos) or not sim._visible(seat,site.pos):return {}
	var alive:=0
	var queued:=0
	for id:int in sim.players[seat].troop_ids:
		if sim.people[id].hp>0.:alive+=1
	for other:Dictionary in sim.sites:
		if other.owner==seat:queued+=other.queue.size()
	var cap:int=sim.troop_cap(seat)
	var reason:=""
	if site.queue.size()>=4:reason="隊列已滿 4/4"
	elif alive+queued>=cap:reason="兵額已滿 %d/%d"%[alive+queued,cap]
	return {"kind":site.kind,"alive":alive,"queued":queued,"reserved":alive+queued,"cap":cap,"hall_queue":site.queue.size(),"reason":reason}

func _native_train_facility_context():
	var private_r402:bool=_r454_private_production_context()
	var exact:bool=private_r402 or (not OS.has_feature("web") and has_method("_r334_exact_native_product_count") and int(call("_r334_exact_native_product_count")) in [4,6] and sim!=null and sim.open_identity in ["v17_civic_crossroads_timber_model_4p_v1","v102_parallel_fronts_equal_neutral_model_v1"])
	var selected_kind:=""
	if exact and selected_facility>=0 and selected_facility<sim.sites.size():
		var site:Dictionary=sim.sites[selected_facility]
		if site.owner==seat and site.done and site.hp>0. and visible_now(site.pos) and (not private_r402 or (site.kind in ["barracks","stable","siege_workshop"] and sim._visible(seat,site.pos))):selected_kind=site.kind
	var capacity:=native_selected_train_capacity()
	for i:int in training_buttons.size():
		if i>=3:break
		var b:Button=training_buttons[i]
		var kind:String=["spear","bow","horse"][i]
		var required:String=MatchModel.UNIT[kind].facility
		var wrong:bool=not selected_kind.is_empty() and selected_kind!=required
		# In an actual selected production hall the incompatible role is
		# never executable. Hide only that tile from the current rail; the
		# original refresh reinstates visibility on a different context.
		if private_r402 and wrong and not capacity.is_empty():b.hide()
		var reason:String=("需"+facility_name(required)) if wrong else str(capacity.get("reason",""))
		var missing:Array[String]=[]
		if private_r402 and not wrong and not capacity.is_empty():
			var bank:Array=sim.bank(seat)
			var cost:Array=sim.unit_spec(kind).cost
			for k:int in 3:
				if bank[k]<cost[k]:missing.append("%s欠%d"%[["糧","木","鐵"][k],cost[k]-bank[k]])
			if reason.is_empty() and not missing.is_empty():reason="資源不足"
		if not reason.is_empty():
			if not b.has_meta("native_required_hall_previous"):
				b.set_meta("native_required_hall_previous",{"text":b.text,"tooltip":b.tooltip_text,"disabled":b.disabled})
			var before:Dictionary=b.get_meta("native_required_hall_previous")
			var label:String="%s\n%s"%[before.text,reason]
			var tip:String="%s｜%s"%[before.tooltip,reason]
			if not capacity.is_empty():tip+="｜現役%d、已付排隊%d、兵額%d/%d"%[capacity.alive,capacity.queued,capacity.reserved,capacity.cap]
			if not missing.is_empty():tip+="｜"+"、".join(missing)
			# Keep the private compact role label and genuine price row
			# at its existing width/height. Capacity/error state is visible
			# on the disabled tile plus the actual hall inspector.
			if private_r402 and not wrong and not capacity.is_empty():label=before.text
			if b.text!=label:b.text=label
			if b.tooltip_text!=tip:b.tooltip_text=tip
			b.disabled=true
		elif b.has_meta("native_required_hall_previous"):
			var before:Dictionary=b.get_meta("native_required_hall_previous")
			b.text=before.text;b.tooltip_text=before.tooltip;b.disabled=before.disabled
			b.remove_meta("native_required_hall_previous")

func refresh_deck():
	var can_rally:bool=sim.can_edit_rally(seat,selected_facility) and (not sim.grand_economy() or sim.sites[selected_facility].kind in ["barracks","stable"])
	var market_context:bool=grand_controls!=null and grand_controls.market_selected()
	var charter_context:bool=market_context and sim.charter_enabled() and (grand_controls.charter_mode or (compact_doctrine_mechanics_active() and sim.charter_own_state(seat).pending!=""))
	if is_instance_valid(charter_tab_button):
		charter_tab_button.visible=market_context
		charter_tab_button.text="交易" if charter_context else "章程"
		charter_tab_button.disabled=not market_context or sim.charter_own_state(seat).pending!=""
	deck_build_tab.visible=not market_context;deck_train_tab.visible=not market_context
	if is_instance_valid(deck_economy_tab):deck_economy_tab.visible=not market_context
	if deck_facility_seen!=selected_facility:
		deck_facility_seen=selected_facility
		deck_category="train" if can_rally else "build"
	if not pending.is_empty():deck_category=("build" if compact_fortification_context_active() else "train") if pending=="watchtower" else ("economy" if realm_forestry_ui() and pending in ["woodlot","market","forward_depot","forward_depot_assign"] else "build")
	for b in ordinary_build_buttons:b.visible=deck_category=="build" and not can_rally and not market_context
	for b in training_buttons:b.visible=deck_category=="train" and not market_context
	_native_train_facility_context()
	if is_instance_valid(watchtower_button):
		var worker_context:bool=grand_controls!=null and grand_controls.worker_selected()
		watchtower_button.visible=deck_category==("build" if compact_fortification_context_active() else "train") and not market_context and (worker_context or pending=="watchtower")
		var eligible:bool=sim.players[seat].age>=2 and sim.watchtower_count(seat)<MatchModel.WATCHTOWER_MAX
		watchtower_button.disabled=pending!="watchtower" and (not eligible or not grand_controls._afford(MatchModel.WATCHTOWER_SPEC.cost))
		watchtower_button.text="取消塔" if pending=="watchtower" else ("瞭望塔\n80木25鐵" if eligible else ("瞭望塔：上限" if sim.watchtower_count(seat)>=MatchModel.WATCHTOWER_MAX else "瞭望塔\n需時代II"))
		watchtower_button.tooltip_text="時代II｜80木25鐵｜18秒｜每人最多2座"
		deck_train_tab.text="軍事" if worker_context and not compact_fortification_context_active() else "訓練"
		# Existing 568px one-row deck has no room for an extra 5th full button.
		# Reclaim only variable selection-text width, never shrink hit targets.
		var tight:=watchtower_button.visible
		var selection_context:Control=hint_label.get_parent()
		var context_width:float=(133. if premium_realm_hud() and realm_forestry_ui() else (144. if realm_forestry_ui() else 176.)) if tight else 215.
		selection_context.custom_minimum_size.x=context_width
		hint_label.custom_minimum_size.x=context_width
		if premium_realm_hud() and is_instance_valid(realm_card_icon):realm_card_icon.custom_minimum_size=Vector2(44,44) if tight else Vector2(58,54)
	if is_instance_valid(storehouse_button):
		var worker_context5:bool=grand_controls!=null and grand_controls.worker_selected()
		storehouse_button.visible=deck_category=="build" and not can_rally and not market_context and (worker_context5 or pending=="storehouse")
		var eligible5:bool=compact_unified_mechanics_active() and sim.players[seat].age>=2 and (sim as CompactV5Model).storehouse_count(seat)<CompactV5Model.STOREHOUSE_MAX
		storehouse_button.disabled=pending!="storehouse" and (not eligible5 or not grand_controls._afford(CompactV5Model.STOREHOUSE_SPEC.cost))
		storehouse_button.text="取消倉庫" if pending=="storehouse" else ("倉庫" if eligible5 else ("倉庫：上限" if (sim as CompactV5Model).storehouse_count(seat)>=CompactV5Model.STOREHOUSE_MAX else "倉庫\n需時代II"))
		storehouse_button.tooltip_text="時代II｜65木10鐵｜18秒｜每人最多2座"
	if is_instance_valid(workshop_button):
		var want:bool=deck_category=="build" and not can_rally and not market_context and grand_controls!=null and (grand_controls.worker_selected() or pending=="siege_workshop")
		workshop_button.visible=want
		workshop_button.text="取消工場" if pending=="siege_workshop" else ("工場 100木\n30鐵" if sim.players[seat].age==3 else "工場\n需時代III")
		workshop_button.disabled=pending!="siege_workshop" and (not sim.siege_workshop_available(seat) or not grand_controls._afford(MatchModel.SIEGE_WORKSHOP_SPEC.cost))
	if is_instance_valid(woodlot_button):
		var eligible:bool=sim.woodlot_available(seat)
		var existing:bool=sim.woodlot_site(seat)>=0
		woodlot_button.visible=deck_category==("economy" if realm_forestry_ui() else "build") and not can_rally and not market_context and grand_controls!=null and (grand_controls.worker_selected() or pending=="woodlot")
		woodlot_button.text="取消林場" if pending=="woodlot" else ("林場：已有" if existing else ("林場\n45糧8鐵" if eligible else "林場：未開"))
		woodlot_button.disabled=pending!="woodlot" and (not eligible or not grand_controls._afford(MatchModel.WOODLOT_SPEC.cost))
		woodlot_button.tooltip_text="已有林場；需待採完後補種。" if existing else ("時代III或時代II已採完原木。" if not eligible else "45糧8鐵；24秒建造")
		if realm_forestry_ui() and pending!="woodlot":
			var st:Dictionary=sim.woodlot_own_state(seat)
			woodlot_button.text=("林場\n建造中" if not st.done else "林場\n已有") if existing else ("林場\n45糧8鐵" if eligible else ("林場\n需時代II" if sim.players[seat].age<2 else "林場\n原木未盡"))
	if is_instance_valid(depot_button):
		refresh_depot_button(can_rally,market_context)
	if is_instance_valid(market_build_button):
		var eligible:bool=sim.players[seat].age>=2 and sim.market_count(seat)<1
		market_build_button.visible=deck_category==("economy" if realm_forestry_ui() else "build") and not can_rally and not market_context and grand_controls!=null and (grand_controls.worker_selected() or pending=="market")
		market_build_button.disabled=pending!="market" and (not eligible or not grand_controls._afford(MatchModel.MARKET_SPEC.cost))
		market_build_button.text="取消市集" if pending=="market" else ("市集：已有" if sim.market_count(seat)>0 else ("市集\n90木25鐵" if eligible else "市集\n需時代II"))
		market_build_button.tooltip_text="90木25鐵，22秒建造；選交易市集可以交換資源。"
		for k in market_source_buttons.size():
			var source:Button=market_source_buttons[k]
			source.visible=market_context and not charter_context
			source.disabled=market_context and (not sim.sites[selected_facility].market_order.is_empty() or (sim.charter_enabled() and sim.charter_own_state(seat).pending!=""))
			source.button_pressed=market_context and grand_controls.market_source==k
	rally_arm.visible=can_rally and deck_category=="build"
	rally_clear.visible=can_rally and deck_category=="build"
	deck_build_tab.text="集結" if can_rally else "建造"
	deck_build_tab.disabled=not pending.is_empty() and deck_category!="build" or rally_mode and deck_category!="build"
	deck_train_tab.disabled=not pending.is_empty() or rally_mode
	if is_instance_valid(deck_economy_tab):deck_economy_tab.disabled=not pending.is_empty() or rally_mode
	compact_grid_context(can_rally,market_context)
	_r348_refresh_military_context()
	_r102_reflow()
	_r100_request_command_faces()
	if deck_art_state==deck_category:return
	deck_art_state=deck_category
	var deck_tabs:Array=[deck_build_tab,deck_train_tab]
	if is_instance_valid(deck_economy_tab):deck_tabs.append(deck_economy_tab)
	for tab in deck_tabs:
		var active:bool=(tab==deck_build_tab and deck_category=="build") or (tab==deck_train_tab and deck_category=="train") or (tab==deck_economy_tab and deck_category=="economy")
		tab.add_theme_stylebox_override("normal",hud_tile("active" if active else "normal") if premium_realm_hud() else panel_skin(Color("#60513a") if active else Color("#292722"),Color("#e7c583") if active else Color("#655d47")))
		if premium_realm_hud():
			tab.add_theme_stylebox_override("hover",hud_tile("active" if active else "hover"))
			tab.add_theme_color_override("font_color",(Color("#ffe4af") if active else Color("#f5e8ce")) if r99_ironwork_hud() else (Color("#ffe0a0") if active else Color("#f0e3b9")))

func ledger_skin()->StyleBox:
	if fortified_field_hud_active():return V7FieldHUD.frame()
	if r102_city_field_folio():return FieldFolio.frame()
	if r99_ironwork_hud():return IronworkHUD.frame()
	if premium_realm_hud():return PremiumHUD.frame()
	if enable_recovery_hud_skin:return RecoveryHudSkin.frame()
	var skin:=StyleBoxTexture.new()
	skin.texture=load("res://art/settlement/stable_boards.jpg")
	skin.modulate_color=Color("#55493c")
	skin.content_margin_left=12
	skin.content_margin_right=12
	skin.content_margin_top=5
	skin.content_margin_bottom=5
	return skin

# Existing closed/classic HUD remains unchanged. When two optional modes
# are explicitly exposed in the classic header, reclaim ledger whitespace
# (not touch targets) to preserve full-width 568px access.
func compact_preview_ledger()->bool:
	return not sim.grand_economy() and GrandControls.QUALIFIED and GrandControls.assets_ready() and GrandControls.FORESTRY_QUALIFIED and GrandControls.forestry_assets_ready()

func resource_stat(parent:Control,kind:int):
	if fortified_field_hud_active():V7FieldHUD.resource(self,parent,kind);return
	# Compact resource cards use a single information line, not smaller text.
	var pair:BoxContainer=HBoxContainer.new() if r109_command_folio() else VBoxContainer.new()
	pair.custom_minimum_size.x=0.0 if r109_command_folio() else (92.0 if premium_realm_hud() else (88.0 if compact_preview_ledger() else 100.0))
	pair.add_theme_constant_override("separation",4 if r109_command_folio() else 0)
	if premium_realm_hud():
		var tile:=PanelContainer.new();tile.name="ResourceLedger%d"%kind;tile.add_theme_stylebox_override("panel",hud_tile("resource"));parent.add_child(tile);tile.add_child(pair)
	else:parent.add_child(pair)
	var heading:=HBoxContainer.new()
	heading.alignment=BoxContainer.ALIGNMENT_CENTER
	pair.add_child(heading)
	var icon:=TextureRect.new()
	icon.texture=command_resource_symbol(kind)
	icon.custom_minimum_size=Vector2(20.,20.) if r109_command_folio() else (Vector2(26.,26.) if premium_realm_hud() else Vector2(21.,21.))
	icon.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.mouse_filter=Control.MOUSE_FILTER_IGNORE
	icon.modulate=([Color("#66512a"),Color("#5a3e27"),Color("#384c53")] if r102_city_field_folio() else [Color("#dfc47e"),Color("#d7b182"),Color("#a5c1cc")])[kind]
	heading.add_child(icon)
	var descriptor:=Label.new()
	locale.label(descriptor)
	descriptor.text=["糧食","木材","鐵礦"][kind]
	descriptor.add_theme_font_size_override("font_size",16 if r109_command_folio() else 20)
	descriptor.add_theme_color_override("font_color",Color("#30291f") if r102_city_field_folio() else (Color("#e4dccb") if r99_ironwork_hud() else Color("#c4bda7")))
	heading.add_child(descriptor)
	var amount:=Label.new()
	locale.label(amount)
	amount.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	amount.add_theme_font_size_override("font_size",24 if r109_command_folio() else (30 if premium_realm_hud() else 27))
	amount.add_theme_color_override("font_color",Color("#30291f") if r102_city_field_folio() else ([Color("#f6d692"),Color("#e2b782"),Color("#c5dee4")][kind] if premium_realm_hud() else Color("#ffe4ae")))
	pair.add_child(amount)
	resource_values.append(amount)

func make_ui():
	r475_role_buttons.clear();r475_press_token+=1;r475_press_active=false;r475_press_pending=false;r475_press_blocked=false
	native_muster_grid=null;native_muster_cells.clear()
	compact_hall_feedback=null
	r102_feedback=null;r102_command=null;r102_command_row=null
	compact_action_grid=null;compact_grid_heading=null;compact_grid_tabs=null
	compact_grid_target_row=null;compact_grid_target_label=null;compact_grid_reopen=null;compact_grid_close=null
	compact_grid_target_button=null;compact_grid_target_index=-1;compact_grid_want_open=not fortified_field_hud_active() or sim.ticks>0
	var ui=CanvasLayer.new()
	add_child(ui)
	var root=Control.new()
	ui.add_child(root)
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter=Control.MOUSE_FILTER_IGNORE
	if COMPACT_HALL_DAMAGE_FEEDBACK_READY and sim.valley_compact_hall_combat_enabled():
		compact_hall_feedback=CompactHallFeedback.new()
		compact_hall_feedback.mount(root,locale.body)
	if sim.watchtower_enabled():
		enemy_tower_marker_layer=Control.new()
		enemy_tower_marker_layer.name="KnownTowerCenterGlyphs"
		enemy_tower_marker_layer.mouse_filter=Control.MOUSE_FILTER_IGNORE
		enemy_tower_marker_layer.clip_contents=true
		root.add_child(enemy_tower_marker_layer)
		enemy_tower_marker_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var upper=PanelContainer.new()
	upper.name="TeamHeader"
	root.add_child(upper)
	upper.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	upper.offset_left=16.0;upper.offset_right=-16.0;upper.offset_top=10.0
	var ledger_frame:=ledger_skin()
	if r109_command_folio():ledger_frame.content_margin_left=4.;ledger_frame.content_margin_right=4.;ledger_frame.content_margin_top=2.;ledger_frame.content_margin_bottom=2.
	upper.add_theme_stylebox_override("panel",ledger_frame)
	var header=HBoxContainer.new()
	header.add_theme_constant_override("separation",6 if compact_preview_ledger() else 10)
	upper.add_child(header)
	var ledger:=HBoxContainer.new()
	ledger.name="RealmResourceLedger"
	ledger.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	ledger.add_theme_constant_override("separation",4 if r109_command_folio() else (6 if compact_preview_ledger() else 9))
	header.add_child(ledger)
	for kind in 3:resource_stat(ledger,kind)
	var column=VBoxContainer.new()
	column.name="RealmMatchStatusColumn"
	column.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	column.custom_minimum_size.x=104 if compact_preview_ledger() else 110
	ledger.add_child(column)
	var title=Label.new()
	realm_hud_title=title if premium_realm_hud() else null
	title.text="王國征服" if compact_doctrine_mechanics_active() else "章程試驗" if sim.charter_enabled() else (("長局恢復" if realm_difficulty=="recovery" else ("征服練習" if realm_difficulty=="practice" else "王國征服")) if sim.economy_profile=="grand_estates_realm" else ("王國征服" if sim.victory_profile=="conquest" else ("林場王國" if sim.forestry_enabled() else ("大型王國" if sim.grand_economy() else "霧谷王旗"))))
	locale.label(title,"title")
	title.add_theme_font_size_override("font_size",22)
	title.add_theme_color_override("font_color",Color("#efdbb0") if r99_ironwork_hud() else Color("#ddca9c"))
	column.add_child(title)
	score_value=Label.new()
	locale.label(score_value)
	score_value.add_theme_font_size_override("font_size",21)
	score_value.add_theme_color_override("font_color",Color("#dedbd0") if r99_ironwork_hud() else Color("#ead3a4"))
	column.add_child(score_value)
	# Retain the original diagnostic/public status label with no visible duplicate.
	status_label=Label.new()
	status_label.hide()
	column.add_child(status_label)
	var compact_header:bool=REALM_COMPACT_COMMAND_HEADER and sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"]
	var nav=HBoxContainer.new()
	nav.alignment=BoxContainer.ALIGNMENT_END
	nav.add_theme_constant_override("separation",6)
	if compact_header:
		upper.set_anchors_preset(Control.PRESET_TOP_LEFT)
		upper.offset_left=16.;upper.offset_right=514.;upper.offset_top=10.
		var dock:=PanelContainer.new();dock.name="RealmNavigationDock";root.add_child(dock);dock.set_anchors_preset(Control.PRESET_TOP_RIGHT)
		dock.offset_left=-246.;dock.offset_right=-16.;dock.offset_top=10.;var nav_frame:=ledger_skin()
		if r109_command_folio():
			dock.offset_left=-184.;nav_frame.content_margin_left=4.;nav_frame.content_margin_right=4.;nav_frame.content_margin_top=2.;nav_frame.content_margin_bottom=2.;nav.add_theme_constant_override("separation",4)
		dock.add_theme_stylebox_override("panel",nav_frame);dock.add_child(nav)
		match_menu_root=root
	else:header.add_child(nav)
	var navigation:Array=[["四人","four",4],["六人","six",6],["回主城","home",0]]
	if GrandControls.QUALIFIED and GrandControls.assets_ready():
		navigation.append(["經典" if sim.grand_economy() else "大型王國","grand_toggle",0])
		if not stronghold_dev and not sim.grand_economy() and GrandControls.FORESTRY_QUALIFIED and GrandControls.forestry_assets_ready():navigation.append(["林場","grand_forestry_toggle",0])
		if sim.grand_economy():navigation.push_front(["二人","two",2])
	match_nav=navigation.duplicate(true) if compact_header else []
	if compact_header:navigation=[["回主城","home",0]]
	for pair in navigation:
		var button:=order_button(pair[0],pair[1])
		if GrandControls.QUALIFIED and GrandControls.assets_ready():
			button.name="GrandForestryToggle" if pair[1]=="grand_forestry_toggle" else ("GrandModeToggle" if pair[1]=="grand_toggle" else ("TeamMap%d"%pair[2] if pair[2]>0 else "TeamHome"))
			button.custom_minimum_size.y=76.
		if pair[2]==sim.players.size():
			button.add_theme_stylebox_override("normal",hud_tile("active") if premium_realm_hud() else panel_skin(Color("#475749"),Color("#c8b883")))
		button.custom_minimum_size.x=88.0
		if r109_command_folio():_r109_nav_tile(button)
		nav.add_child(button)
	if compact_header:
		var menu_button:=order_button("戰局","open_match_menu")
		menu_button.name="RealmMatchMenu";menu_button.custom_minimum_size=Vector2(104.,76.)
		if r109_command_folio():_r109_nav_tile(menu_button)
		nav.add_child(menu_button)
	var lower=PanelContainer.new()
	lower.name="CommandDeck"
	root.add_child(lower)
	lower.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	lower.grow_vertical=Control.GROW_DIRECTION_BEGIN
	lower.offset_left=16.0;lower.offset_right=-16.0;lower.offset_bottom=-9.0
	var deck_skin:=V7FieldHUD.deck() if fortified_field_hud_active() else ledger_skin()
	if premium_realm_hud():deck_skin.content_margin_top=4.;deck_skin.content_margin_bottom=4.
	if r109_command_folio():deck_skin.content_margin_left=4.;deck_skin.content_margin_right=4.;deck_skin.content_margin_top=0.;deck_skin.content_margin_bottom=0.
	lower.add_theme_stylebox_override("panel",deck_skin)
	var grid_mode:=compact_command_grid_enabled()
	var deck:BoxContainer=VBoxContainer.new() if grid_mode else HBoxContainer.new()
	deck.add_theme_constant_override("separation",5 if r109_command_folio() else 7)
	lower.add_child(deck)
	var context:=VBoxContainer.new()
	context.name="SelectionContext"
	context.custom_minimum_size.x=215.0
	context.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	context.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	context.add_theme_constant_override("separation",1 if premium_realm_hud() else 2)
	if r102_city_field_folio():
		r102_command=lower;r102_command_row=deck
		lower.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
		lower.grow_horizontal=Control.GROW_DIRECTION_BEGIN
		lower.mouse_filter=Control.MOUSE_FILTER_IGNORE
		deck.mouse_filter=Control.MOUSE_FILTER_IGNORE
		r102_feedback=PanelContainer.new();r102_feedback.name="FieldFeedbackTray"
		root.add_child(r102_feedback);r102_feedback.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
		r102_feedback.grow_vertical=Control.GROW_DIRECTION_BEGIN
		r102_feedback.mouse_filter=Control.MOUSE_FILTER_IGNORE
		var feedback_skin:StyleBox=V7FieldHUD.adapted("side",deck_skin) if fortified_field_hud_active() else FieldFolio.adapted("side",deck_skin)
		feedback_skin.content_margin_left=6.;feedback_skin.content_margin_right=6.
		if r109_command_folio():feedback_skin.content_margin_left=4.;feedback_skin.content_margin_right=4.;feedback_skin.content_margin_top=2.;feedback_skin.content_margin_bottom=2.
		r102_feedback.add_theme_stylebox_override("panel",feedback_skin)
		context.mouse_filter=Control.MOUSE_FILTER_IGNORE
		r102_feedback.add_child(context)
		root.resized.connect(_r102_reflow,CONNECT_DEFERRED)
		deck.minimum_size_changed.connect(_r102_reflow,CONNECT_DEFERRED)
		r102_feedback.minimum_size_changed.connect(_r102_reflow,CONNECT_DEFERRED)
	else:deck.add_child(context)
	selection_summary=Label.new()
	selection_summary.name="SelectionSummary"
	locale.label(selection_summary)
	selection_summary.add_theme_font_size_override("font_size",22)
	selection_summary.add_theme_color_override("font_color",Color("#ffe1a1"))
	selection_summary.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	selection_summary.mouse_filter=Control.MOUSE_FILTER_IGNORE
	selection_summary.hide()
	context.add_child(selection_summary)
	if sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"] and realm_card_active:
		realm_card=HBoxContainer.new();realm_card.name="RealmSelectionCard";realm_card.mouse_filter=Control.MOUSE_FILTER_IGNORE
		realm_card.add_theme_constant_override("separation",6);context.add_child(realm_card)
		var portrait_stack:=VBoxContainer.new();portrait_stack.name="RolePortraitStack"
		portrait_stack.mouse_filter=Control.MOUSE_FILTER_IGNORE;portrait_stack.add_theme_constant_override("separation",0);realm_card.add_child(portrait_stack)
		var portrait_frame:=PanelContainer.new();portrait_frame.name="RolePortraitFrame";portrait_frame.mouse_filter=Control.MOUSE_FILTER_IGNORE
		var portrait_style:StyleBox=hud_tile("side")
		portrait_style.content_margin_left=1.;portrait_style.content_margin_right=1.;portrait_style.content_margin_top=1.;portrait_style.content_margin_bottom=1.
		portrait_frame.add_theme_stylebox_override("panel",portrait_style);portrait_stack.add_child(portrait_frame)
		realm_card_icon=TextureRect.new();realm_card_icon.name="RolePortrait";realm_card_icon.custom_minimum_size=Vector2(46,40) if r109_command_folio() else Vector2(58,54)
		realm_card_icon.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;realm_card_icon.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		realm_card_icon.mouse_filter=Control.MOUSE_FILTER_IGNORE;portrait_frame.add_child(realm_card_icon)
		realm_card_health=ProgressBar.new();realm_card_health.name="ActualHealth";realm_card_health.show_percentage=false
		realm_card_health.custom_minimum_size=Vector2(36,20) if fortified_field_hud_active() else (Vector2(36,16) if r109_command_folio() else Vector2(36,20));realm_card_health.mouse_filter=Control.MOUSE_FILTER_IGNORE
		var health_back:=StyleBoxFlat.new();health_back.bg_color=Color("#17221e");health_back.border_color=Color("#b39a70");health_back.set_border_width_all(1)
		var health_fill:=StyleBoxFlat.new();health_fill.bg_color=Color("#66876b");health_fill.border_color=Color("#9fc48a");health_fill.set_border_width_all(1)
		realm_card_health.add_theme_stylebox_override("background",health_back);realm_card_health.add_theme_stylebox_override("fill",health_fill);portrait_stack.add_child(realm_card_health)
		realm_card_value=Label.new();realm_card_value.name="ActualHealthValue";realm_card_value.add_theme_font_size_override("font_size",16 if fortified_field_hud_active() else 13)
		realm_card_value.add_theme_color_override("font_color",Color("#fff3d6"));realm_card_value.add_theme_color_override("font_outline_color",Color("#18251c"));realm_card_value.add_theme_constant_override("outline_size",2)
		realm_card_value.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;realm_card_value.vertical_alignment=VERTICAL_ALIGNMENT_CENTER;realm_card_value.mouse_filter=Control.MOUSE_FILTER_IGNORE
		realm_card_health.add_child(realm_card_value);realm_card_value.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var details:=VBoxContainer.new();details.name="RoleOrderContext";details.size_flags_horizontal=Control.SIZE_EXPAND_FILL;details.size_flags_vertical=Control.SIZE_SHRINK_CENTER
		details.add_theme_constant_override("separation",0);details.mouse_filter=Control.MOUSE_FILTER_IGNORE;realm_card.add_child(details)
		realm_card_title=Label.new();realm_card_title.name="RoleTitle";locale.label(realm_card_title);realm_card_title.add_theme_font_size_override("font_size",21 if fortified_field_hud_active() else (17 if r109_command_folio() else 19))
		realm_card_title.add_theme_color_override("font_color",Color("#ffe5b2"));realm_card_title.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS;realm_card_title.mouse_filter=Control.MOUSE_FILTER_IGNORE;details.add_child(realm_card_title)
		realm_card_hint=Label.new();realm_card_hint.name="RoleOrderStatus";locale.label(realm_card_hint);realm_card_hint.add_theme_font_size_override("font_size",19 if fortified_field_hud_active() else 16)
		realm_card_hint.add_theme_constant_override("line_spacing",0);realm_card_hint.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;realm_card_hint.max_lines_visible=3 if fortified_field_hud_active() else 2;realm_card_hint.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		realm_card_hint.add_theme_color_override("font_color",Color("#e0d3ae"));realm_card_hint.mouse_filter=Control.MOUSE_FILTER_IGNORE;details.add_child(realm_card_hint)
		realm_card.hide()
		native_muster_mount(context)
	hint_label=Label.new()
	locale.label(hint_label)
	hint_label.add_theme_font_size_override("font_size",19 if fortified_field_hud_active() else (17 if r109_command_folio() else 18))
	if premium_realm_hud():hint_label.add_theme_constant_override("line_spacing",1)
	hint_label.custom_minimum_size.x=215.0
	hint_label.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	hint_label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	hint_label.max_lines_visible=2
	hint_label.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	hint_label.add_theme_color_override("font_color",Color("#e4ded1") if r99_ironwork_hud() else Color("#d7ccb2"))
	context.add_child(hint_label)
	if r102_city_field_folio():hint_label.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var tabs:=HBoxContainer.new()
	tabs.add_theme_constant_override("separation",3 if r109_command_folio() else 4)
	if r102_city_field_folio():tabs.mouse_filter=Control.MOUSE_FILTER_IGNORE
	deck.add_child(tabs)
	if grid_mode:
		tabs.add_theme_constant_override("separation",5)
		# Supplemental heading is presentation only; fixed width ensures
		# two/three-tab compact contexts remain stable, and never eats touches.
		compact_grid_heading=Label.new();compact_grid_heading.name="CompactGridHeading";locale.label(compact_grid_heading,"title")
		compact_grid_heading.add_theme_font_size_override("font_size",26)
		compact_grid_heading.add_theme_color_override("font_color",Color("#e7d4a0"))
		compact_grid_heading.mouse_filter=Control.MOUSE_FILTER_IGNORE
		compact_grid_heading.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		compact_grid_heading.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
		compact_grid_heading.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
		compact_grid_heading.text="建造"
		compact_action_grid=GridContainer.new();compact_action_grid.name="CompactActionGrid";compact_action_grid.columns=5
		compact_action_grid.add_theme_constant_override("h_separation",5)
		compact_action_grid.add_theme_constant_override("v_separation",5)
		compact_action_grid.mouse_filter=Control.MOUSE_FILTER_IGNORE
		deck.add_child(compact_action_grid)
		if compact_grid_retract_enabled():
			compact_grid_tabs=tabs
			compact_grid_heading.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
			compact_grid_heading.add_theme_font_size_override("font_size",24)
			compact_grid_target_row=HBoxContainer.new();compact_grid_target_row.name="CompactGridTargetRow"
			compact_grid_target_row.mouse_filter=Control.MOUSE_FILTER_IGNORE
			compact_grid_target_row.add_theme_constant_override("separation",8)
			compact_grid_target_label=Label.new();compact_grid_target_label.name="CompactGridTargetLabel";locale.label(compact_grid_target_label)
			compact_grid_target_label.add_theme_font_size_override("font_size",24)
			compact_grid_target_label.add_theme_color_override("font_color",Color("#e7d4a0"))
			compact_grid_target_label.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
			compact_grid_target_label.mouse_filter=Control.MOUSE_FILTER_IGNORE
			compact_grid_target_label.text="選擇地點"
			compact_grid_target_row.add_child(compact_grid_target_label);deck.add_child(compact_grid_target_row);compact_grid_target_row.hide()
			compact_grid_reopen=compact_grid_toggle_button("CompactGridReopen","指令 +",true);deck.add_child(compact_grid_reopen);compact_grid_reopen.hide()
	for category in (["build","train","economy"] if realm_forestry_ui() else ["build","train"]):
		var tab:=Button.new()
		locale.button(tab)
		tab.text="建造" if category=="build" else ("訓練" if category=="train" else "資源")
		tab.name="BuildCategory" if category=="build" else ("TrainingCategory" if category=="train" else "EconomyCategory")
		tab.custom_minimum_size=Vector2(76 if realm_forestry_ui() else 90,76)
		tab.add_theme_font_size_override("font_size",23)
		tab.add_theme_color_override("font_color",Color("#f5dfb4"))
		if premium_realm_hud():hud_decorate(tab)
		tab.pressed.connect(set_deck_category.bind(category))
		tabs.add_child(tab)
		if category=="build":deck_build_tab=tab
		elif category=="train":deck_train_tab=tab
		else:deck_economy_tab=tab
	if grid_mode:
		tabs.add_child(compact_grid_heading)
		if compact_grid_retract_enabled():
			compact_grid_close=compact_grid_toggle_button("CompactGridClose","指令 -",false);tabs.add_child(compact_grid_close)
	for row in [["兵營","barracks","barracks"],["馬廄","stable","stable"]]:
		var building:=order_button(row[0],row[1],"res://ui/%s.svg" % row[2])
		ordinary_build_buttons.append(building)
		compact_grid_add(building,deck)
	if sim.siege_enabled():
		workshop_button=order_button("工場","grand_workshop","res://ui/siege_workshop.svg")
		workshop_button.name="WorkshopBuild";workshop_button.custom_minimum_size=Vector2(122,76);workshop_button.add_theme_font_size_override("font_size",19);compact_grid_add(workshop_button,deck)
	if sim.charter_enabled():
		charter_tab_button=order_button("章程","grand_charter_tab","res://ui/charter.svg")
		charter_tab_button.name="CharterTab";charter_tab_button.custom_minimum_size=Vector2(112,76);charter_tab_button.hide();compact_grid_add(charter_tab_button,deck)
	if sim.market_enabled():
		market_build_button=order_button("市集","grand_market_build","res://ui/market.svg")
		market_build_button.name="MarketBuild";market_build_button.custom_minimum_size=Vector2(122,76);market_build_button.add_theme_font_size_override("font_size",19);compact_grid_add(market_build_button,deck)
		for k in 3:
			var source:=order_button("付40%s"%["糧","木","鐵"][k],"grand_market_source%d"%k)
			source.name="MarketSource%d"%k;source.custom_minimum_size=Vector2(138,76);source.icon=command_resource_symbol(k);source.expand_icon=true;source.add_theme_constant_override("icon_max_width",24);source.toggle_mode=true;source.hide();compact_grid_add(source,deck);market_source_buttons.append(source)
	if sim.forestry_enabled() and (not sim.realm_forestry_enabled() or realm_forestry_ui()):
		woodlot_button=order_button("林場","grand_woodlot","res://ui/woodlot.svg")
		woodlot_button.name="WoodlotBuild";woodlot_button.custom_minimum_size=Vector2(122,76)
		if realm_forestry_ui():woodlot_button.add_theme_font_size_override("font_size",19)
		compact_grid_add(woodlot_button,deck)
	rally_arm=order_button("集結","rally_point")
	rally_clear=order_button("清除","rally_clear")
	rally_arm.icon=rally_icon(false)
	rally_clear.icon=rally_icon(true)
	for button in [rally_arm,rally_clear]:
		button.add_theme_constant_override("icon_max_width",22)
		button.expand_icon=true
	compact_grid_add(rally_arm,deck)
	compact_grid_add(rally_clear,deck)
	rally_arm.hide()
	rally_clear.hide()
	if sim.forward_depot_enabled():
		depot_button=order_button("前線倉","depot_action","res://ui/forward_depot.svg")
		depot_button.name="ForwardDepotAction";depot_button.custom_minimum_size=Vector2(122,76);depot_button.add_theme_font_size_override("font_size",19);depot_button.hide();compact_grid_add(depot_button,deck)
	if sim.watchtower_enabled():
		watchtower_button=order_button("瞭望塔","watchtower_build","res://ui/watchtower.svg")
		watchtower_button.name="WatchtowerBuild";watchtower_button.custom_minimum_size=Vector2(138,76);watchtower_button.add_theme_font_size_override("font_size",19)
		watchtower_button.hide();compact_grid_add(watchtower_button,deck)
	if compact_unified_mechanics_active():
		storehouse_button=order_button("倉庫","storehouse_build","res://ui/storehouse.svg")
		storehouse_button.name="StorehouseBuild";storehouse_button.custom_minimum_size=Vector2(132,76)
		var store_icon:=TextureRect.new();store_icon.name="ArtPortrait";store_icon.texture=command_portrait("storehouse");store_icon.mouse_filter=Control.MOUSE_FILTER_IGNORE;store_icon.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;store_icon.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		storehouse_button.icon=null;storehouse_button.add_child(store_icon)
		bind_command_price(storehouse_button,"storehouse",CompactV5Model.STOREHOUSE_SPEC.cost)
		storehouse_button.hide();compact_grid_add(storehouse_button,deck)
	for row in [["長槍兵","spear","spearman"],["弓兵","bow","archer"],["騎兵","horse","cavalry"]]:
		var training:=order_button(row[0],row[1],"res://ui/%s.svg" % row[2])
		training_buttons.append(training)
		compact_grid_add(training,deck)
	map_panel=TacticalMap.new()
	map_panel.name="TacticalMap"
	map_panel.set_realm_style(economy_profile in ["grand_estates_realm","grand_estates_realm_charter"],sim.map.hex)
	map_panel.set_ironwork(r99_ironwork_hud())
	map_panel.set_field_folio(r102_city_field_folio())
	map_panel.caption_font=locale.body
	map_panel.show_watchtower_legend=sim.watchtower_enabled()
	root.add_child(map_panel)
	map_panel.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	map_panel.offset_left=-206.0
	map_panel.offset_right=-16.0
	map_panel.offset_top=100.0
	map_panel.offset_bottom=244.0
	if r102_city_field_folio():
		map_panel.custom_minimum_size=Vector2(174.,138.)
		map_panel.offset_left=-190.;map_panel.offset_bottom=238.
	if r109_command_folio():
		map_panel.custom_minimum_size=Vector2(136.,110.);map_panel.offset_left=-152.;map_panel.offset_top=92.;map_panel.offset_bottom=202.
	var extent:float=sim.map.radius*CELL
	var shape:=Vector2(1.0,0.8660254) if sim.map.hex else Vector2.ONE
	map_panel.set_frame(Rect2(-extent*shape,extent*shape*2.0))
	map_panel.destination_requested.connect(jump_map)
	map_panel.native_navigation_host=weakref(self)
	var raster:int=map_panel.raster_size()
	map_pixels.resize(raster*raster)
	realm_map_terrain.resize(map_pixels.size() if map_panel.realm_style else 0)
	realm_map_terrain.fill(0)
	for k in map_pixels.size():
		@warning_ignore("integer_division")
		var uv:Vector2=(Vector2(k%raster,k/raster)+Vector2.ONE*0.5)/float(raster)
		var ground:Vector2=map_panel.bounds.position+uv*map_panel.bounds.size
		var cell:=cell_at(Vector3(ground.x,0,ground.y))
		map_pixels[k]=sim.map.index(cell) if sim.map.distance(cell)<sim.map.radius else -1
	_reset_map_bitmap_cache()
	selection_box=Panel.new()
	selection_box.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var casing=StyleBoxFlat.new()
	casing.bg_color=Color(0.45,0.76,0.82,0.17)
	casing.border_color=Color(0.65,0.90,0.92,0.9)
	casing.set_border_width_all(1)
	selection_box.add_theme_stylebox_override("panel",casing)
	root.add_child(selection_box)
	selection_box.hide()
	if sim.grand_economy():
		grand_controls=V9DoctrineControls.new() if compact_v9_slot_active() else V8DoctrineControls.new() if compact_v8_slot_active() else V7DoctrineControls.new() if compact_v7_slot_active() else DoctrineControls.new() if compact_v6_slot_active() else GrandControls.new()
		grand_controls.preview_fold_enabled=REALM_UNIFIED_DOCK_READY and sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"] and realm_difficulty in ["normal","practice"]
		grand_controls.mount(self,root)
	if compact_v9_slot_active():v6_war_council_button=V9WarCouncil.mount(self,root)
	elif compact_v8_slot_active():v6_war_council_button=V8WarCouncil.mount(self,root)
	elif compact_v7_slot_active():v6_war_council_button=V7WarCouncil.mount(self,root)
	elif compact_v6_slot_active():v6_war_council_button=V6WarCouncil.mount(self,root)
	else:v6_war_council_button=null
	make_end_card(root)
	# Experimental Charter is a distinct ruleset and retains its existing UI;
	# the ordinary practice guide teaches only the qualified ordinary Realm.
	if sim.economy_profile=="grand_estates_realm" and realm_difficulty=="practice":
		practice_guide=PracticeGuide.new();practice_guide.mount(self,root)
	if map_panel.realm_style:
		map_expand_button=Button.new();map_expand_button.name="ExpandTacticalMap"
		locale.button(map_expand_button);map_expand_button.text="大圖"
		map_expand_button.add_theme_font_size_override("font_size",23)
		map_expand_button.custom_minimum_size=Vector2(76,76)
		map_expand_button.add_theme_stylebox_override("normal",map_panel.back())
		root.add_child(map_expand_button)
		map_expand_button.set_anchors_preset(Control.PRESET_TOP_RIGHT)
		map_expand_button.offset_left=-288;map_expand_button.offset_right=-212
		map_expand_button.offset_top=100;map_expand_button.offset_bottom=176
		if r102_city_field_folio():
			map_expand_button.offset_left=-272.;map_expand_button.offset_right=-196.
		if r109_command_folio():
			map_expand_button.offset_left=-232.;map_expand_button.offset_right=-156.;map_expand_button.offset_top=92.;map_expand_button.offset_bottom=168.
		expanded_map=ExpandedMap.new();expanded_map.mount(root,map_panel,locale)
		expanded_map.requested.connect(jump_map)
		expanded_map.map.native_navigation_host=weakref(self)
		expanded_map.dismissed.connect(close_expanded_map)
		expanded_map.pause_requested.connect(toggle_match_pause)
		map_expand_button.pressed.connect(open_expanded_map)
	if sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"]:
		var mirror_save:bool=sim.map.mirror_team_layout() and MIRROR_SLOT_READY and MIRROR_UI_READY
		var valley_save:bool=Valley.PRODUCT_READY and Valley.valid_model(sim) and realm_difficulty=="normal"
		var save_enabled:bool=enable_bots and bots!=null and (valley_save or mirror_save or (not Valley.is_identity(sim.map.mirror_layout_id) and not sim.map.mirror_team_layout() and (not sim.production_halls_enabled() or (sim.production_hall_combat_enabled() and HALL_COMBAT_UI_SAVE_READY))))
		var slot_exists:bool=realm_save_flow.valley_has_header(sim.players.size()) if valley_save else (realm_save_flow.mirror_has_header() if mirror_save else (false if sim.map.mirror_team_layout() or Valley.is_identity(sim.map.mirror_layout_id) else realm_save_flow.has_saved(sim.map.resource_pattern>0,sim.production_hall_combat_enabled(),sim.map.landscape_profile=="highlands",sim.forward_depot_enabled(),realm_difficulty=="recovery")))
		var compact_save:bool=compact_v2_slot_active()
		var compact_v3_save:bool=compact_v3_slot_active()
		var compact_v4_save:bool=compact_v4_slot_active()
		var compact_v5_save:bool=compact_v5_slot_active()
		var compact_v6_save:bool=compact_v6_slot_active()
		var compact_v9_save:bool=compact_v9_slot_active()
		var compact_v8_save:bool=compact_v8_slot_active()
		var compact_v7_save:bool=compact_v7_slot_active()
		if compact_save or compact_v3_save or compact_v4_save or compact_v5_save or compact_v6_save or compact_v7_save or compact_v8_save or compact_v9_save:
			save_enabled=enable_bots and bots!=null
			slot_exists=compact_v9_header_present(sim.players.size()) if compact_v9_save else compact_v8_header_present(sim.players.size()) if compact_v8_save else compact_v7_header_present(sim.players.size()) if compact_v7_save else compact_v6_header_present(sim.players.size()) if compact_v6_save else compact_v5_header_present(sim.players.size()) if compact_v5_save else compact_v4_header_present(sim.players.size()) if compact_v4_save else (compact_v3_header_present(sim.players.size()) if compact_v3_save else not compact_v2_descriptor(sim.players.size()).is_empty())
		pause_ui=V9PauseControl.new() if compact_v9_save else V8PauseControl.new() if compact_v8_save else V7PauseControl.new() if compact_v7_save else PauseControl.new();pause_ui.mount(root,locale,map_panel.back(false),save_enabled,slot_exists,sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"],realm_high_quality,mirror_save,valley_save,compact_save,compact_v3_save,compact_v3_product_match_active(),compact_v4_save,compact_v5_save,compact_v6_save or compact_v7_save or compact_v8_save or compact_v9_save)
		if compact_v9_save:pause_ui.return_requested.connect(request_compact_v9_return)
		elif compact_v8_save:pause_ui.return_requested.connect(request_compact_v8_return)
		elif compact_v7_save:pause_ui.return_requested.connect(request_compact_v7_return)
		elif compact_v6_save:pause_ui.return_requested.connect(request_compact_v6_return)
		elif compact_v5_save:pause_ui.return_requested.connect(request_compact_v5_return)
		elif compact_v4_save:pause_ui.return_requested.connect(request_compact_v4_return)
		elif compact_v3_save:pause_ui.return_requested.connect(request_compact_v3_return)
		elif compact_save:pause_ui.return_requested.connect(request_compact_v2_return)
		pause_ui.toggle_requested.connect(toggle_match_pause)
		pause_ui.save_requested.connect(request_realm_save_slot)
		pause_ui.quality_requested.connect(toggle_realm_render_quality)
		if r102_city_field_folio():
			pause_ui.open_button.offset_left=-352.;pause_ui.open_button.offset_right=-276.
		if r109_command_folio():
			pause_ui.open_button.offset_left=-312.;pause_ui.open_button.offset_right=-236.;pause_ui.open_button.offset_top=92.;pause_ui.open_button.offset_bottom=168.
	refresh_deck()
	compact_grid_present()
	_r102_reflow()
	announce_round("%d 人對局已開始" % sim.players.size(),"running")

func _r109_nav_tile(b:Button):
	b.custom_minimum_size=Vector2(76.,76.)
	b.add_theme_font_size_override("font_size",20)
	for state in ["normal","hover","pressed","disabled"]:
		var st:StyleBox=b.get_theme_stylebox(state).duplicate()
		st.content_margin_left=6.;st.content_margin_right=6.
		b.add_theme_stylebox_override(state,st)

# Layout-only; no changes to the existing buttons, order signals, model or camera.
func _r102_reflow():
	if not is_instance_valid(r102_feedback) or not is_instance_valid(r102_command) or not is_instance_valid(r102_command_row):return
	var bounds:Rect2=get_viewport().get_visible_rect()
	var scale:Vector2=get_viewport().get_stretch_transform().get_scale()
	if scale.x<=0. or scale.y<=0.:return
	# Existing logical safe margin stays conservative; raise it on actual
	# native mobile displays when operating system safe area maps into view.
	var left:=16.;var right:=16.;var bottom:=9.
	if DisplayServer.get_name()!="headless" and OS.get_name() in ["iOS","Android"]:
		var safe:=DisplayServer.get_display_safe_area()
		var inv:=get_viewport().get_stretch_transform().affine_inverse()
		var a:Vector2=inv*Vector2(safe.position);var b:Vector2=inv*Vector2(safe.end)
		if b.x>a.x and b.y>a.y and Rect2(a,b-a).intersects(bounds):
			left=maxf(left,a.x-bounds.position.x+6.);right=maxf(right,bounds.end.x-b.x+6.);bottom=maxf(bottom,bounds.end.y-b.y+6.)
	# Defer to real minimum constraints, never squeeze actual action cells.
	var skin:StyleBox=r102_command.get_theme_stylebox("panel")
	compact_grid_fit_columns(bounds.size.x-left-right-skin.get_minimum_size().x)
	var minimum:Vector2=r102_command_row.get_combined_minimum_size()+skin.get_minimum_size()
	var deck_width:=ceilf(minimum.x);var deck_height:=ceilf(minimum.y)
	var feedback_min:=r102_feedback.get_combined_minimum_size()
	var feedback_width:=maxf(268. if fortified_field_hud_active() else (236. if is_instance_valid(compact_action_grid) else (266. if r109_command_folio() else 227.)),ceilf(feedback_min.x));var feedback_height:=ceilf(feedback_min.y)
	var available:=bounds.size.x-left-right
	# If unforeseen dynamic action widths overflow, leave all buttons in
	# their original order and fail the test explicitly rather than hide.
	if deck_width>available:push_error("Field Folio command minimum exceeds safe width")
	var same_row:=deck_width+feedback_width+8.<=available
	var feedback_bottom:=bottom if same_row else bottom+deck_height+6.
	r102_command.offset_right=-right;r102_command.offset_left=-right-deck_width
	r102_command.offset_bottom=-bottom;r102_command.offset_top=-bottom-deck_height
	r102_feedback.offset_left=left;r102_feedback.offset_right=left+feedback_width
	r102_feedback.offset_bottom=-feedback_bottom;r102_feedback.offset_top=-feedback_bottom-feedback_height

func make_end_card(parent:Control):
	end_card=Panel.new()
	end_card.name="MatchResult"
	parent.add_child(end_card)
	end_card.set_anchors_preset(Control.PRESET_CENTER)
	end_card.offset_left=-240.0
	end_card.offset_right=240.0
	end_card.offset_top=-116.0
	end_card.offset_bottom=116.0
	end_card.add_theme_stylebox_override("panel",hud_panel_skin(Color("#18272b"),Color("#d9b879"),"frame"))
	end_title=Label.new()
	end_title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	end_title.position=Vector2(0,24)
	end_title.size=Vector2(480,58)
	locale.label(end_title)
	end_title.add_theme_font_size_override("font_size",40)
	end_title.add_theme_color_override("font_color",Color("#ecca8a"))
	end_card.add_child(end_title)
	end_detail=Label.new()
	end_detail.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	end_detail.position=Vector2(0,89)
	end_detail.size=Vector2(480,44)
	locale.label(end_detail)
	end_detail.add_theme_font_size_override("font_size",19)
	end_detail.add_theme_color_override("font_color",Color("#e8dfc9"))
	end_card.add_child(end_detail)
	rematch_button=order_button("再戰","rematch")
	rematch_button.name="Rematch"
	end_card.add_child(rematch_button)
	rematch_button.position=Vector2(130,155)
	rematch_button.size=Vector2(220,60)
	end_card.hide()

func announce_round(message:String,phase:String):
	if not OS.has_feature("web"):return
	# The canvas cannot expose changing result text to a screen reader. Mirror
	# only the public label; there is no engine command or state-control API.
	var payload:=JSON.stringify([message,phase])
	JavaScriptBridge.eval("""(function(d){ const id='valley-team-status'; let n=document.getElementById(id);
	if(!n){n=document.createElement('div');n.id=id;n.setAttribute('role','status');n.setAttribute('aria-live','polite');
	n.lang='zh-Hant';n.style.cssText='position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0);pointer-events:none';document.body.appendChild(n);}
	n.dataset.phase=d[1];n.textContent=d[0]; })("""+payload+");",true)

func expanded_map_open()->bool:
	return is_instance_valid(expanded_map) and expanded_map.visible

func open_expanded_map():
	if staff_overview or sim.winner>=0 or not is_instance_valid(expanded_map):return
	preview_worker_tap.clear();touch.reset();selection_box.hide()
	expanded_map.show()
	if is_instance_valid(pause_ui):pause_ui.open_button.hide()
	expanded_map.sync(map_panel)

func close_expanded_map():
	if not is_instance_valid(expanded_map):return
	expanded_map.hide();preview_worker_tap.clear();touch.reset();selection_box.hide()
	if is_instance_valid(pause_ui):pause_ui.open_button.visible=not match_paused and sim.winner<0

func refresh_result():
	if sim.winner<0 or end_announced:return
	end_announced=true
	if is_instance_valid(pause_ui):pause_ui.hide()
	close_expanded_map()
	end_title.text="石衛勝出" if sim.winner==0 else "灰原勝出"
	end_detail.text="守住過半旗點 120 秒" if sim.reason=="territory" else "攻陷敵方所有主城"
	if sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"] and not staff_overview:
		preview_worker_tap.clear();touch.reset();selection_box.hide()
		debrief=Debrief.new();debrief.mount(self)
	else:end_card.show()
	announce_round("%s。%s" % [end_title.text,end_detail.text],"finished")

# A viewport GUI signal must finish dispatching before its CanvasLayer is
# removed. Only map-transition button signals are deferred; paid game
# commands and direct API callers stay synchronous. Ignore duplicate
# pending presses and discard the transition if another caller rebuilt
# the world before the deferred callback runs.
func queue_ui_transition(action:String):
	if transition_pending or not is_instance_valid(world):return
	transition_pending=true
	apply_ui_transition.call_deferred(action,world.get_instance_id())

func apply_ui_transition(action:String,origin:int):
	transition_pending=false
	if not is_instance_valid(world) or world.get_instance_id()!=origin:return
	command(action)

func depot_workers()->Array:
	var result:Array=[]
	if not sim.forward_depot_enabled():return result
	for id:int in picked_units():
		var a:Dictionary=sim._actor(seat,id,true)
		if not a.is_empty() and a.cargo==0 and a.mode not in ["build","depot_build"] and visible_now(a.pos):result.append(id)
	return result

func depot_flag_at(screen:Vector2,cell:Vector2i)->int:
	for i:int in range(1,sim.outposts.size()):
		var f:Dictionary=sim.outposts[i]
		if not visible_now(f.pos) or not sim._visible(seat,f.pos) or f.owner!=seat:continue
		if sim.map.distance(cell-f.pos)<=2 or screen.distance_to(camera.unproject_position(flags[i].position))<=14.:return i
	return -1

func refresh_depot_button(can_rally:bool,market_context:bool):
	var own:Dictionary=sim.forward_depot_own_state(seat)
	var phase:String=own.get("status","")
	if depot_status_prev=="building" and phase!="building" and status=="已付款，村民出發建造前線倉。":
		status="前線倉建造完成。" if phase=="ready" else "前線倉建造取消，已付款不退款。"
	depot_status_prev=phase
	var workers:=depot_workers()
	var worker_selected:bool=grand_controls!=null and grand_controls.worker_selected()
	depot_button.visible=deck_category=="economy" and not can_rally and not market_context and (worker_selected or not own.is_empty() or pending in ["forward_depot","forward_depot_assign"])
	depot_button.disabled=false
	if pending in ["forward_depot","forward_depot_assign"]:depot_button.text="取消前線倉"
	elif own.is_empty():
		var eligible:bool=sim.players[seat].age==3 and range(1,sim.outposts.size()).any(func(f):return sim.forward_depot_available(seat,f) and visible_now(sim.outposts[f].pos))
		depot_button.text="前線倉
60木20鐵" if sim.players[seat].age==3 else "前線倉
需時代III"
		depot_button.disabled=not eligible or workers.is_empty() or not grand_controls._afford(MatchModel.FORWARD_DEPOT_COST)
	elif own.status=="building":
		depot_button.text="前線倉
建造%d秒"%ceili(float(own.left)*MatchModel.DT);depot_button.disabled=true
	elif workers.is_empty() and worker_selected:
		depot_button.text="村民工作中";depot_button.disabled=true
	elif workers.is_empty():
		depot_button.text="確認停止" if depot_abandon_confirm else "停止前線倉"
	else:
		var assigned:=workers.any(func(id):return sim.people[id].has("forward_depot_flag"))
		depot_button.text="清除指定" if assigned else ("前線倉
點旗指定" if own.status=="ready" else "前線倉
未可用")
		depot_button.disabled=not assigned and own.status!="ready"
	depot_button.tooltip_text="時代III｜60木20鐵｜村民到據點建造20秒。已付款不退款。"

func issue_depot_action():
	if not sim.forward_depot_enabled() or not is_instance_valid(depot_button) or not depot_button.visible or depot_button.disabled:return
	if pending in ["forward_depot","forward_depot_assign"]:
		pending="";status="已取消前線倉指令。";return
	if not pending.is_empty():return
	var own:Dictionary=sim.forward_depot_own_state(seat);var workers:=depot_workers()
	if own.is_empty():
		if workers.is_empty():return
		pending="forward_depot";rally_mode=false;selected_facility=-1;deck_category="economy"
		status="點可見自己據點建造前線倉。";return
	if workers.is_empty():
		if grand_controls!=null and grand_controls.worker_selected():return
		if not depot_abandon_confirm:
			depot_abandon_confirm=true;status="再點確認停止前線倉，已付款不退款。";return
		depot_abandon_confirm=false
		if sim.abandon_forward_depot(seat):status="已停止前線倉。"
		return
	var clears:=0
	for id:int in workers:
		if sim.clear_forward_depot_assignment(seat,id):clears+=1
	if clears>0:status="已清除%d名村民指定。"%clears;return
	if own.status=="ready":
		pending="forward_depot_assign";rally_mode=false;selected_facility=-1;deck_category="economy"
		status="點可見前線倉指定村民。"

func try_depot_assignment(flag:int,workers:Array)->bool:
	if flag<1 or not sim._forward_depot_ready(seat,flag):return false
	var assigned:=0
	for id:int in workers:
		if sim.assign_forward_depot(seat,id,flag):assigned+=1
	if assigned<=0:return false
	status="已指定%d名村民前線交貨。"%assigned
	return true

func match_menu_open()->bool:return is_instance_valid(match_menu) and match_menu.visible

func close_match_menu():
	if is_instance_valid(match_menu):
		match_menu.hide();match_menu.queue_free()
	match_menu=null
	preview_worker_tap.clear();touch.reset()

func open_match_menu():
	if title_active or transition_pending or match_paused or expanded_map_open() or match_menu_open() or not is_instance_valid(match_menu_root):return
	preview_worker_tap.clear();touch.reset();selection_box.hide()
	var overlay:=Control.new();overlay.name="RealmMatchMenuOverlay";match_menu=overlay;match_menu_root.add_child(overlay);overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);overlay.mouse_filter=Control.MOUSE_FILTER_STOP
	var shade:=ColorRect.new();shade.color=Color("#14201ee8");overlay.add_child(shade);shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);shade.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var panel:=Panel.new();panel.name="MatchMenuPanel";overlay.add_child(panel);panel.set_anchors_preset(Control.PRESET_CENTER);panel.offset_left=-340.;panel.offset_right=340.;panel.offset_top=-180.;panel.offset_bottom=180.;panel.add_theme_stylebox_override("panel",hud_panel_skin(Color("#202b27"),Color("#b49f6e"),"frame"))
	var title:=Label.new();locale.label(title,"title");title.text="戰局設定";title.add_theme_font_size_override("font_size",36);title.add_theme_color_override("font_color",Color("#eddeb7"));panel.add_child(title);title.position=Vector2(22,16);title.size=Vector2(635,50)
	var warning:=Label.new();locale.label(warning);warning.text="更換地圖會結束現有對局，原存檔保持不變。";warning.add_theme_font_size_override("font_size",22);warning.add_theme_color_override("font_color",Color("#e6c5a2"));panel.add_child(warning);warning.position=Vector2(22,76);warning.size=Vector2(635,38)
	var grid:=GridContainer.new();grid.columns=3;grid.position=Vector2(22,132);grid.add_theme_constant_override("h_separation",12);grid.add_theme_constant_override("v_separation",12);panel.add_child(grid)
	for row:Array in match_nav:
		if row[1]=="home":continue
		var b:=order_button(row[0],row[1]);b.name="RealmNav_"+row[1];b.custom_minimum_size=Vector2(204.,76.)
		if row[2]==sim.players.size():b.disabled=true
		b.pressed.connect(close_match_menu);grid.add_child(b)
	var back:=order_button("返回","close_match_menu");back.name="RealmCloseMatchMenu";back.custom_minimum_size=Vector2(204,76);back.position=Vector2(454,270);back.size=Vector2(204,76);panel.add_child(back)

func construction_retreat_worker()->int:
	if not CONSTRUCTION_RETREAT_UI_READY or realm_difficulty not in ["normal","practice"] or title_active or match_paused or staff_overview or selected_facility>=0 or not pending.is_empty() or rally_mode:return -1
	var ids:Array=picked_units()
	if ids.size()!=1 or not ConstructionRetreat.eligible(sim,seat,ids[0]) or not visible_now(sim.people[ids[0]].pos):return -1
	return ids[0]

func command(action:String):
	if not placement_ui_active():
		_command_original(action)
		return
	var prior_kind:String=str(pending)
	var prior_status:String=str(status)
	_command_original(action)
	if not placement_ui_active() or title_active or transition_pending or match_paused or debrief!=null:return
	if placement_ui_kind(pending) and pending!=prior_kind:
		placement_ui_arm(pending)
	elif placement_ui_kind(prior_kind) and pending.is_empty() and status.begins_with("已取消"):
		placement_ui_cancel(prior_kind)
	elif prior_kind!=pending or prior_status!=status:
		placement_ui_feedback.clear()

func _command_original(action:String):
	if _r455_team_spectator_active() and action not in ["home","open_match_menu","close_match_menu"]:return
	if action=="close_match_menu" and match_menu_open():close_match_menu();return
	if title_active or transition_pending or match_paused:return
	if action=="open_match_menu":construction_retreat_actor=-1;open_match_menu();return
	if match_menu_open():return
	if debrief!=null and action not in ["rematch","debrief_title"]:return
	if action=="r_guard_advance":
		_guard_advance_toggle();return
	if action=="r348_military_stop":
		r_guard_advance_selection.clear()
		_r348_issue_military_stop()
		return
	if action=="construction_retreat":
		var worker:=construction_retreat_worker()
		if worker<0:construction_retreat_actor=-1;return
		construction_retreat_actor=-1 if construction_retreat_actor==worker else worker
		status="選可見空地，未完工程會保留。" if construction_retreat_actor>=0 else "已取消暫停工程。"
		return
	construction_retreat_actor=-1
	if action=="debrief_title":
		if debrief!=null and sim.winner>=0:return_to_launch_title()
		return
	clear_resource_inspection()
	if action=="depot_action":issue_depot_action();return
	depot_abandon_confirm=false
	if action=="grand_forestry_toggle":
		if GrandControls.QUALIFIED and GrandControls.FORESTRY_QUALIFIED and GrandControls.forestry_assets_ready() and not stronghold_dev and not sim.grand_economy():open_map(sim.players.size(),"grand_guilds_forestry")
		return
	if action=="grand_toggle":
		if GrandControls.QUALIFIED and GrandControls.assets_ready():
			# The isolated product preview uses the existing visible Grand
			# choice for the qualified larger castle. Classic return always
			# restores the old compact map; default source behavior remains exact.
			if STRONGHOLD_PRODUCT_PREVIEW:
				if sim.grand_economy():open_map(maxi(4,sim.players.size()),"classic")
				elif realm_lobby_qualified:realm_lobby.show(self)
				else:open_map(sim.players.size(),"grand_estates_realm","stronghold","belt","ponds" if POND_PRODUCT_ROUTE else "plain")
			else:open_map(maxi(4,sim.players.size()) if sim.grand_economy() else sim.players.size(),"classic" if sim.grand_economy() else "grand_guilds","stronghold" if stronghold_dev else "")
		return
	if action=="storehouse_build":
		if not compact_unified_mechanics_active():return
		if pending=="storehouse":pending="";status="已取消建造倉庫。";return
		if grand_controls==null or not grand_controls.worker_selected() or sim.players[seat].age<2 or (sim as CompactV5Model).storehouse_count(seat)>=CompactV5Model.STOREHOUSE_MAX or not grand_controls._afford(CompactV5Model.STOREHOUSE_SPEC.cost):return
		pending="storehouse";rally_mode=false;selected_facility=-1;deck_category="build";status="點資源附近可見空地建造倉庫。";return
	if action=="watchtower_build":
		if not sim.watchtower_enabled():return
		if pending=="watchtower":
			pending="";status="已取消建造瞭望塔。";return
		if grand_controls==null or not grand_controls.worker_selected() or sim.players[seat].age<2 or sim.watchtower_count(seat)>=MatchModel.WATCHTOWER_MAX or not grand_controls._afford(MatchModel.WATCHTOWER_SPEC.cost):return
		pending="watchtower";rally_mode=false;selected_facility=-1;deck_category="build" if compact_fortification_context_active() else "train";status="點可見空地建造瞭望塔。";return
	if action.begins_with("grand_"):
		if grand_controls!=null and grand_controls.issue(action):rally_mode=false
		return
	if action!="rally_point":rally_mode=false
	match action:
		"rally_point":
			if not sim.can_edit_rally(seat,selected_facility) or (sim.grand_economy() and sim.sites[selected_facility].kind not in ["barracks","stable"]):return
			rally_mode=not rally_mode
			status="點可見空地，設定新兵集合點。" if rally_mode else "取消設定集合點。"
		"rally_clear":
			if sim.grand_economy() and (selected_facility<0 or selected_facility>=sim.sites.size() or sim.sites[selected_facility].kind not in ["barracks","stable"]):return
			if sim.clear_rally(seat,selected_facility):status="已清除集合點，新兵留喺門口。"
		"two","four","six":
			if sim.map.mirror_team_layout() or Valley.is_identity(sim.map.mirror_layout_id):return # typed variants remain explicit via lobby
			open_map(2 if action=="two" else (4 if action=="four" else 6),economy_profile,"stronghold" if stronghold_dev else "",sim.map.resource_profile,sim.map.landscape_profile,sim.map.resource_pattern,sim.settlement_profile,sim.development_profile)
		"rematch":
			if sim.winner>=0:
				# Explicit v3 rematch is still v3, not an implicit switch to the
				# old v2 controller. All other normal/legacy rematches unchanged.
				if compact_v9_slot_active():
					compact_v9_new_requested=true
					open_map(sim.players.size(),economy_profile,"stronghold",sim.map.resource_profile,sim.map.landscape_profile,sim.map.resource_pattern,sim.settlement_profile,SatelliteModel.SATELLITE_PROFILE,sim.satellite_layout_identity)
					compact_v9_new_requested=false
					return
				compact_v8_new_requested=compact_v8_slot_active()
				compact_v7_new_requested=compact_v7_slot_active()
				compact_v6_new_requested=compact_v6_slot_active()
				compact_v5_new_requested=compact_v5_slot_active()
				compact_v4_new_requested=compact_v4_slot_active()
				compact_v3_new_requested=compact_v3_slot_active()
				open_map(sim.players.size(),economy_profile,"stronghold" if stronghold_dev else "",sim.map.resource_profile,sim.map.landscape_profile,sim.map.resource_pattern,sim.settlement_profile,sim.development_profile,sim.map.mirror_layout_id)
				compact_v3_new_requested=false
				compact_v4_new_requested=false
				compact_v5_new_requested=false
				compact_v6_new_requested=false
				compact_v7_new_requested=false
				compact_v8_new_requested=false
		"home":
			focus_home()
		"barracks","stable":
			if pending==action:
				pending=""
				status="已取消建造，村民維持原本指令。"
			else:
				selected_facility=-1
				pending=action
				status="點可見空地建造；再撳同一掣可取消。"
		_:
			if selected_facility>=0 and MatchModel.UNIT.has(action):
				if selected_facility>=sim.sites.size() or not sim._can_order(seat):
					selected_facility=-1
					status="所選建築已唔能夠訓練。"
					return
				var target:Dictionary=sim.sites[selected_facility]
				if target.owner!=seat or not target.done or not visible_now(target.pos):
					selected_facility=-1
					status="所選建築唔喺視野內，請重新揀。"
					return
				if MatchModel.UNIT[action].facility!=target.kind:
					status="所選建築唔能夠訓練呢個兵種。"
				elif sim.train(seat,selected_facility,action):
					status="已排入所選%s訓練。" % facility_name(target.kind)
				else:
					status="所選%s未能訓練：檢查資源、人口或隊列。" % facility_name(target.kind)
				return
			for i in sim.sites.size():
				if sim.train(seat,i,action):
					status="已排入訓練。"
					return
			status="未能訓練：檢查建築、資源同人口。"

func focus_home():
	var destination:=where(sim.players[seat].entry)
	if REALM_HOME_FRAME_READY and RealmHomeFrame.enabled(self):
		destination=RealmHomeFrame.plan(self).focus
	focus=destination
	pan(Vector3.ZERO)

# Set once per match, never from a selected object or map focus.
func default_match_camera_offset(home_seat:int)->Vector3:
	var fallback:=REALM_CAMERA_OFFSET if sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"] else CAMERA_OFFSET
	if not REALM_HOME_YAW_READY or not stronghold_dev or realm_difficulty!="normal" or not (Valley.valid_model(sim) or sim.valley_compact_hall_combat_enabled()):return fallback
	if home_seat<0 or home_seat>=sim.players.size():return fallback
	var home:Dictionary=sim.players[home_seat]
	var approach:Vector2=sim.map.world_position(home.entry-home.keep,CELL)
	if not approach.is_finite() or approach.length_squared()<.000001:return fallback
	var forward:=Vector3(approach.x,0.,approach.y).normalized()
	var heading:=forward.rotated(Vector3.UP,PI/4.)
	return heading*REALM_CAMERA_OFFSET.y+Vector3.UP*REALM_CAMERA_OFFSET.y

func pan(delta:Vector3):
	focus+=delta
	var bound:float=sim.map.radius*CELL
	focus.x=clampf(focus.x,-bound,bound)
	focus.z=clampf(focus.z,-bound,bound)
	if REALM_HOME_YAW_READY:camera.position=focus+match_camera_offset
	else:camera.position=focus+(REALM_CAMERA_OFFSET if sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"] else CAMERA_OFFSET)
	camera.look_at(focus)

# Ground-plane inverse projection keeps pointer intent exact at the rotated yaw.
func ground_on_screen(screen:Vector2)->Vector3:
	# Orthographic ground projection is affine. Use the same logical
	# coordinates as unit projection and GUI layout, avoiding one-pixel
	# stretch/aspect discrepancies in Camera3D's inverse ray API.
	var origin:=Vector3(focus.x,0.0,focus.z)
	var center:=camera.unproject_position(origin)
	var x_axis:=camera.unproject_position(origin+Vector3.RIGHT)-center
	var z_axis:=camera.unproject_position(origin+Vector3.BACK)-center
	var det:=x_axis.cross(z_axis)
	if absf(det)<0.00001:return origin
	var delta:=screen-center
	return origin+Vector3(delta.cross(z_axis)/det,0.0,x_axis.cross(delta)/det)

func return_to_launch_title():
	if sim.winner<0 or debrief==null:return
	set_process(false)
	if practice_guide!=null:practice_guide.dispose();practice_guide=null
	if sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
	if is_instance_valid(world):remove_child(world);world.queue_free()
	for level in get_children():
		if level is CanvasLayer:remove_child(level);level.queue_free()
	debrief=null;pause_ui=null;expanded_map=null
	sim=MatchModel.new();bots=null;match_paused=false;clock_remainder=0.;end_announced=false
	preview_worker_tap.clear();touch.reset();title_active=true;title_screen=LaunchTitle.new();title_screen.mount(self);world=title_screen.world
	mount_compact_v2_title()
	announce_round("霧谷王旗","title")

func pan_pixels(delta:Vector2):
	var center:=get_viewport().get_visible_rect().get_center()
	pan(ground_on_screen(center+delta)-ground_on_screen(center))

func advance_one():
	if orientation_suspended or title_active or match_paused or debrief!=null or match_menu_open():return
	var timber:Dictionary=V9TimberHandoff.capture(sim,seat) if compact_v9_slot_active() else V7TimberHandoff.capture(sim,seat) if (compact_v7_slot_active() or compact_v8_slot_active()) else V6TimberHandoff.capture(sim,seat) if compact_v6_slot_active() else {}
	sim.advance_ticks()
	if not timber.is_empty():
		if compact_v9_slot_active():V9TimberHandoff.apply(sim,seat,timber)
		elif compact_v7_slot_active() or compact_v8_slot_active():V7TimberHandoff.apply(sim,seat,timber)
		else:V6TimberHandoff.apply(sim,seat,timber)
	if compact_v9_slot_active():V9StationaryDefense.apply(sim)
	elif compact_v7_slot_active() or compact_v8_slot_active():V7StationaryDefense.apply(sim)
	elif compact_v6_slot_active():V6StationaryDefense.apply(sim)
	if bots!=null:bots.update()

func _process(delta:float):
	if orientation_suspended or title_active or match_paused or debrief!=null or match_menu_open():return
	clock_remainder+=minf(delta,0.25)
	while clock_remainder>=sim.DT:
		clock_remainder-=sim.DT
		advance_one()
	var move=Vector3(float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A)),0,float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W)))
	if move!=Vector3.ZERO and not expanded_map_open():pan_pixels(Vector2(move.x,move.z).normalized()*get_viewport().get_visible_rect().size.y*delta)
	refresh(delta)

# R043 narrowly pinned R032/R035 explicit guarded/haul preview only. A direct first-selection worker hit
# at touch DOWN can survive ordinary short motion until a genuine TAP UP.
# No wider hitbox, no latent click recovery, no model/command changes.
const PREVIEW_WORKER_TAP_MAX_MS:=450
const PREVIEW_WORKER_TAP_MAX_TICKS:=4
const PREVIEW_WORKER_TAP_MAX_WORLD:=2.1*CELL
var preview_worker_tap:Dictionary={}
# R98 only changes the ordinary actor halo for a verified native first
# physical TAP fallback. Synchronous dispatch flag, never a stored target.
var r98_initial_touch_strict_actor:bool=false
func r98_native_first_touch_strict_actor()->bool:return false
func preview_worker_tap_scope()->bool:
	var args:=OS.get_cmdline_user_args()
	return (args==PackedStringArray(["--pocket-guarded-save-r018"]) or args==PackedStringArray(["--pocket-bounded-haul-save-v1"])) and exact_open_pad_fallback_active()
func preview_first_worker_tap_active()->bool:
	return preview_worker_tap_scope() and not staff_overview and not orientation_suspended and not title_active and not transition_pending and not match_paused and debrief==null and not match_menu_open() and not expanded_map_open() and sim.winner<0 and picked_units().is_empty() and selected_facility<0 and selected_resource<0 and pending.is_empty() and not rally_mode and construction_retreat_actor<0
func preview_worker_tap_clear_ground(screen:Vector2)->bool:
	var at:=ground_on_screen(screen)
	var cell:=cell_at(at)
	var ray:Vector3=-camera.global_transform.basis.z
	if not get_viewport().get_visible_rect().has_point(screen) or not visible_now(cell) or not sim._visible(seat,cell):return false
	# Any existing recognized structure retains its original input priority.
	if facility_at(at,ray)>=0 or stronghold_at(cell,at,ray)>=0 or hostile_hall_at(at,ray)>=0 or hostile_tower_at(at,ray)>=0:return false
	if sim.grand_economy() and visible_now(sim.players[seat].keep) and sim.map.distance(cell-sim.players[seat].keep)<=2:return false
	# Unfinished/other visible actual foundations must not acquire a new
	# forgiving actor intercept either. No unknown actor/site readback.
	for s:Dictionary in sim.sites:
		if not visible_now(s.pos) or not sim._visible(seat,s.pos) or s.get("hp",1.)<=0.:continue
		if cell in sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false) if sim.valley_compact_hall_combat_enabled() else false):return false
	return true
func preview_worker_tap_direct_id(screen:Vector2)->int:
	# Same actual original nearest rendered actor ordering and strict
	# direct radius. Do not expand selection on either event.
	var radius:=clampf(get_viewport().get_visible_rect().size.y/camera.size*.8,3.,DIRECT_ACTOR_RADIUS_MAX)
	var closest:=-1;var best:=22.0
	for a:Dictionary in sim.r435_exposed_people():
		if a.hp<=0. or not units.has(a.id) or not units[a.id].visible:continue
		var at:Vector3=units[a.id].position+Vector3.UP*.52
		if camera.is_position_behind(at):continue
		var distance:float=camera.unproject_position(at).distance_to(screen)
		if distance<best:best=distance;closest=a.id
	return closest if closest>=0 and best<=radius else -1
func preview_worker_tap_begin(index:int,screen:Vector2):
	preview_worker_tap.clear()
	if not touch.positions.is_empty() or not preview_first_worker_tap_active():return
	if not preview_worker_tap_clear_ground(screen):return
	var closest:=preview_worker_tap_direct_id(screen)
	if closest<0:return
	var worker:Dictionary=sim._actor(seat,closest,true)
	if worker.is_empty() or not visible_now(worker.pos) or not sim._visible(seat,worker.pos):return
	var model:Node3D=units[closest]
	preview_worker_tap={"index":index,"worker":closest,"match":sim.get_instance_id(),"tick":sim.ticks,"ms":Time.get_ticks_msec(),"root":model.position,"camera":camera.global_transform,"zoom":camera.size,"viewport":get_viewport().get_visible_rect(),"stretch":get_viewport().get_stretch_transform()}
func preview_worker_tap_release(index:int,screen:Vector2)->bool:
	if preview_worker_tap.is_empty():return false
	var intent:Dictionary=preview_worker_tap.duplicate()
	preview_worker_tap.clear()
	# Any captured direct-pick that no longer qualifies must not become a
	# stale movement/build/attack/resource command or choose another actor.
	# The user can immediately tap the current visible target again.
	if not preview_first_worker_tap_active() or index!=intent.index or sim.get_instance_id()!=intent.match:return true
	if camera.global_transform!=intent.camera or camera.size!=intent.zoom or get_viewport().get_visible_rect()!=intent.viewport or get_viewport().get_stretch_transform()!=intent.stretch:return true
	if not preview_worker_tap_clear_ground(screen):return true
	var id:int=intent.worker
	var worker:Dictionary=sim._actor(seat,id,true)
	if worker.is_empty() or not units.has(id) or not units[id].visible or not visible_now(worker.pos) or not sim._visible(seat,worker.pos):return true
	var model:Node3D=units[id]
	if camera.is_position_behind(model.position+Vector3.UP*.52):return true
	if Time.get_ticks_msec()-intent.ms>PREVIEW_WORKER_TAP_MAX_MS or sim.ticks-intent.tick>PREVIEW_WORKER_TAP_MAX_TICKS or model.position.distance_to(intent.root)>PREVIEW_WORKER_TAP_MAX_WORLD:
		# A stationary/accurately followed long touch still gets the
		# original direct pick. Never retarget an expired moving intent.
		return preview_worker_tap_direct_id(screen)!=id
	# Identical selection effects as a current direct actor pick. No sim
	# mutation, order, payment or camera pan. Never runs on the old route.
	depot_abandon_confirm=false
	clear_resource_inspection()
	if placement_ui_active():placement_ui_feedback.clear()
	selected_facility=-1
	selected=id
	selected_group.clear()
	status="已選取 %s #%d" % [unit_name(worker.kind),id]
	compact_grid_after_selection()
	return true


# Raw touch IDs are observed before GUI dispatch, so a finger on the
# consuming HUD cannot be invisible to the world gesture discriminator.
# No GUI events are consumed or retargeted here.
var r_touch_raw_ids:Dictionary={}
func _r_touch_lifecycle_scope()->bool:
	return get_script()!=null and get_script().resource_path in ["res://frontier_r51_spacing_view.gd","res://frontier_r62_duel_art_view.gd","res://frontier_r46_parallel_fronts_view.gd"]

# A rotation/window resize may change the logical coordinate projection
# while a finger is held. Never interpret such a release as a world tap.
# Keep raw IDs until physical UP, so a second finger cannot evade the
# mixed HUD/world suppression after a resize. New taps are not blocked.
func _r_touch_viewport_changed():
	if r475_press_active or r475_press_pending:r475_press_blocked=true
	_native_minimap_cancel_drag()
	if touch.positions.is_empty():return
	preview_worker_tap.clear()
	touch.reset()
	if is_instance_valid(selection_box):selection_box.hide()

func _input(event:InputEvent):
	if not _r_touch_lifecycle_scope() or not event is InputEventScreenTouch or event.device==InputEvent.DEVICE_ID_EMULATION:return
	var e:=event as InputEventScreenTouch
	if not get_viewport().size_changed.is_connected(_r_touch_viewport_changed):
		get_viewport().size_changed.connect(_r_touch_viewport_changed)
	if e.pressed:
		r_touch_raw_ids[e.index]=true
		if r_touch_raw_ids.size()>1 and not touch.positions.is_empty():
			touch.cancel_until_clear=true
			touch.boxing=false
			preview_worker_tap.clear()
			if is_instance_valid(selection_box):selection_box.hide()
	else:
		r_touch_raw_ids.erase(e.index)
	if (r475_press_active or r475_press_pending) and (r_touch_raw_ids.size()>1 or e.canceled):r475_press_blocked=true
	# GUI-consumed touches still have this raw lifecycle. A second finger
	# anywhere invalidates a minimap drag even if it never reaches GUI.
	if is_instance_valid(map_panel):map_panel.native_observe_touch(e,r_touch_raw_ids.size())
	if is_instance_valid(expanded_map) and is_instance_valid(expanded_map.map):expanded_map.map.native_observe_touch(e,r_touch_raw_ids.size())

func _unhandled_input(event:InputEvent):
	if orientation_suspended or transition_pending or debrief!=null:return
	if title_active:
		if is_instance_valid(realm_lobby.layer) and event is InputEventKey and event.pressed and event.keycode==KEY_ESCAPE:
			if is_instance_valid(realm_lobby.rule_overlay):realm_lobby.close_rule_selector()
			else:realm_lobby.close()
		return
	if match_menu_open():
		if event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_ESCAPE:close_match_menu()
		return
	if match_paused:
		if event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_ESCAPE:toggle_match_pause()
		return
	if is_instance_valid(realm_lobby.layer):return
	if is_instance_valid(pause_ui) and not expanded_map_open() and event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_ESCAPE:
		toggle_match_pause();return
	if expanded_map_open():
		if event is InputEventKey and event.pressed and event.keycode==KEY_ESCAPE:close_expanded_map()
		return
	if event.device==InputEvent.DEVICE_ID_EMULATION:return
	if event is InputEventMouseButton and event.pressed:
		preview_worker_tap.clear()
		if event.button_index==MOUSE_BUTTON_LEFT:
			point(event.position)
		elif event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			camera.size=clampf(camera.size*(0.88 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 1.13),12.0,145.0)
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_RIGHT:
		pan_pixels(-event.relative)
	elif event is InputEventScreenTouch:
		if event.pressed:
			if preview_worker_tap_scope() and not _r455_team_spectator_active():preview_worker_tap_begin(event.index,event.position)
			touch.begin(event.index,event.position)
			if _r_touch_lifecycle_scope() and r_touch_raw_ids.size()>1:
				touch.cancel_until_clear=true
				touch.boxing=false
				preview_worker_tap.clear()
			if touch.positions.size()>1 or touch.cancel_until_clear:selection_box.hide()
		else:
			var result:Dictionary=touch.finish(event.index,event.position,gesture_pixel_scale(),event.canceled)
			selection_box.hide()
			if result.kind=="tap":
				if preview_worker_tap_scope() and preview_worker_tap_release(event.index,result.at):return
				# With no captured direct intent, only the actual current strict
				# direct actor can win an initial touch; no wide halo retarget.
				r98_initial_touch_strict_actor=r98_native_first_touch_strict_actor()
				point(result.at)
				r98_initial_touch_strict_actor=false
			else:
				preview_worker_tap.clear()
				if result.kind=="box" and pending.is_empty() and not _r455_team_spectator_active():select_rectangle(result.rect)
	elif event is InputEventScreenDrag:
		var result:Dictionary=touch.drag(event.index,event.position,gesture_pixel_scale())
		if result.kind=="camera":
			selection_box.hide()
			# Keep the actual ground under the two-finger centroid anchored
			# through both zoom and pan in the current canonical native modes.
			# Existing pan() retains map-boundary clipping; legacy views retain
			# their original center-based zoom and gesture discriminator.
			if get_script()!=null and get_script().resource_path in ["res://frontier_r51_spacing_view.gd","res://frontier_r62_duel_art_view.gd","res://frontier_r46_parallel_fronts_view.gd"]:
				var prior_ground:Vector3=ground_on_screen(result.previous_center)
				camera.size=clampf(camera.size*result.scale,12.0,145.0)
				pan(prior_ground-ground_on_screen(result.current_center))
			else:
				camera.size=clampf(camera.size*result.scale,12.0,145.0)
				pan_pixels(-result.center_delta)
		elif result.kind=="box_preview" and pending.is_empty() and not _r455_team_spectator_active():
			selection_box.position=result.rect.position
			selection_box.size=result.rect.size
			selection_box.show()

func gesture_pixel_scale()->float:
	# Default exact legacy distance. Scoped Product Web may use CSS.
	return pixel_scale()

func pixel_scale()->float:
	var axes:Vector2=get_viewport().get_stretch_transform().get_scale()
	return minf(absf(axes.x),absf(axes.y))

func select_rectangle(rect:Rect2):
	if _r455_team_spectator_active():return
	_native_foundation_inspect_clear()
	if placement_ui_active():placement_ui_feedback.clear()
	clear_resource_inspection()
	rally_mode=false
	selected_facility=-1
	var projected:Array=[]
	for a in sim.r435_exposed_people():
		if a.seat!=seat or not units.has(a.id):continue
		var model:Node3D=units[a.id]
		var pos:=model.position+Vector3.UP*0.52
		projected.append({"id":a.id,"seat":a.seat,"alive":a.hp>0.0,
			"visible":model.visible and not camera.is_position_behind(pos),"screen":camera.unproject_position(pos)})
	selected_group=SelectionGesture.pick(rect,seat,projected)
	selected=-1 if selected_group.is_empty() else selected_group[0]
	status="未揀中單位。" if selected<0 else "已選 %d 個單位。" % selected_group.size()
	if selected>=0:compact_grid_after_selection()

func picked_units()->Array:
	var ids:Array=selected_group if not selected_group.is_empty() else ([selected] if selected>=0 else [])
	# Between authoritative tick and next visual refresh, never pass an
	# interior resident to ordinary selection/group/direct commands.
	if sim.has_method("r435_refuge_scope") and sim.r435_refuge_scope():
		return ids.filter(func(id):return sim.r435_actor_exposed(id))
	return ids

func group_attack(kind:String,target:int)->bool:
	r_guard_advance_selection.clear()
	# R351 scopes only exact active current two/six product military.
	# Four-player R232 override, unit pursuit and ordinary context hit
	# classification remain unchanged.
	if kind in ["keep","facility","outpost"] and sim.players.size() in [2,6] and selected_group.size()>=2:
		var context:=r348_military_command_context()
		if not context.is_empty():
			var admitted:Dictionary=sim.r351_structure_group_attack(seat,context.ids,kind,target,visible_now,_r348_native_r102_stop_view())
			if not admitted.is_empty():
				if admitted.accepted.is_empty():return false
				var foe:Dictionary=sim._target(kind,target)
				if not foe.is_empty():show_order_feedback("attack",foe.pos)
				return true
	var acted:=false
	for id in picked_units():
		if sim.attack(seat,id,kind,target):acted=true
	if acted:
		var cell:Variant=null
		match kind:
			"unit":cell=sim.people[target].pos
			"keep":cell=sim.players[target].keep
			"facility":cell=sim.sites[target].pos
			"outpost":cell=sim.outposts[target].pos
		if cell!=null:show_order_feedback("attack",cell)
	return acted

func formation_rank(kind:String)->int:
	match kind:
		"spear":return 0
		"horse":return 1
		"bow":return 2
		_:return 3

func player_move(id:int,to:Vector2i)->bool:
	var accepted:=sim.order_move(seat,id,to)
	if accepted and practice_guide!=null:practice_guide.note_move(id)
	return accepted

func player_gather(id:int,node:int)->bool:
	var accepted:=sim.gather(seat,id,node)
	if accepted:
		if practice_guide!=null:practice_guide.note_gather(id,node)
		show_order_feedback("gather",sim.stock[node].pos)
	return accepted

func group_move(cell:Vector2i)->bool:
	# An ordinary tap to open ground is still a move, not a stance or attack.
	# Preserve old single-unit orders exactly and keep loaded/building workers.
	var ids:Array=picked_units()
	if selected_group.size()<2:
		return not ids.is_empty() and player_move(ids[0],cell)
	if compact_v9_slot_active():
		var satellite_tactical:=V9TacticalFormation.issue(sim,seat,ids,cell,visible_now)
		return not satellite_tactical.ordered.is_empty()
	if compact_v7_slot_active() or compact_v8_slot_active():
		var tactical:=V7TacticalFormation.issue(sim,seat,ids,cell,visible_now)
		return not tactical.ordered.is_empty()
	if compact_v6_slot_active():
		var tactical:=V6TacticalFormation.issue(sim,seat,ids,cell,visible_now)
		return not tactical.ordered.is_empty()
	var actors:Array=[]
	var origin:=Vector2.ZERO
	for id in ids:
		var a:Dictionary=sim.people.get(id,{})
		if a.is_empty() or a.hp<=0.0 or a.seat!=seat or a.cargo>0 or a.mode=="build":continue
		actors.append(a)
		origin+=sim.map.world_position(a.pos,1.0)
	if actors.is_empty():return false
	if actors.size()==1:return _ground_fallback(cell,actors[0].id,{})
	var anchor:Vector2=sim.map.world_position(cell,1.0)
	var heading:Vector2=anchor-origin/actors.size()
	if heading.length_squared()<0.01:heading=Vector2.RIGHT
	heading=heading.normalized()
	var across:=Vector2(-heading.y,heading.x)
	var near:Array=sim.map.area(cell,3).filter(func(p):return sim._free(p))
	near.sort_custom(func(a:Vector2i,b:Vector2i):
		var pa:Vector2=sim.map.world_position(a,1.0)
		var pb:Vector2=sim.map.world_position(b,1.0)
		var aa:=roundi(100.0*pa.distance_squared_to(anchor))
		var bb:=roundi(100.0*pb.distance_squared_to(anchor))
		return aa<bb or (aa==bb and (a.y<b.y or (a.y==b.y and a.x<b.x))))
	var slots:Array=near.slice(0,actors.size())
	slots.sort_custom(func(a:Vector2i,b:Vector2i):
		var pa:Vector2=sim.map.world_position(a,1.0)-anchor
		var pb:Vector2=sim.map.world_position(b,1.0)-anchor
		var fa:=roundi(100.0*pa.dot(heading))
		var fb:=roundi(100.0*pb.dot(heading))
		var la:=roundi(100.0*pa.dot(across))
		var lb:=roundi(100.0*pb.dot(across))
		return fa>fb or (fa==fb and (la<lb or (la==lb and (a.y<b.y or (a.y==b.y and a.x<b.x))))))
	actors.sort_custom(func(a:Dictionary,b:Dictionary):
		var ra:=formation_rank(a.kind)
		var rb:=formation_rank(b.kind)
		var la:=roundi(100.0*sim.map.world_position(a.pos,1.0).dot(across))
		var lb:=roundi(100.0*sim.map.world_position(b.pos,1.0).dot(across))
		return ra<rb or (ra==rb and (la<lb or (la==lb and a.id<b.id))))
	var used:Dictionary={}
	var failed:Array=[]
	var ordered:Array=[]
	for i in actors.size():
		var id:int=actors[i].id
		if i<slots.size() and player_move(id,slots[i]):
			used[slots[i]]=true
			ordered.append(id)
		else:failed.append(id)
	for id in failed:
		if _ground_fallback(cell,id,used,near):ordered.append(id)
	sim.pace_mixed_march(seat,ids,ordered)
	return not ordered.is_empty()

func _ground_fallback(cell:Vector2i,id:int,used:Dictionary,near:Array=[])->bool:
	var choices:Array=near if not near.is_empty() else sim.map.area(cell,3)
	if near.is_empty():
		choices.sort_custom(func(a:Vector2i,b:Vector2i):
			var aa:=a.distance_squared_to(cell)
			var bb:=b.distance_squared_to(cell)
			return aa<bb or (aa==bb and (a.y<b.y or (a.y==b.y and a.x<b.x))))
	for pos in choices:
		if used.has(pos) or not sim._free(pos):continue
		if player_move(id,pos):
			used[pos]=true
			return true
	return false

func r410_wall_site(_s:Dictionary)->bool:return false
func r410_present_wall_site(_i:int)->bool:return false

func try_resume_at(cell:Vector2i)->bool:
	if selected<0:return false
	for i in sim.sites.size():
		var site:Dictionary=sim.sites[i]
		if site.owner!=seat or site.done:continue
		if r410_wall_site(site) or (compact_fortification_context_active() and site.kind in ["watchtower","storehouse"]):
			var footprint:Array[Vector2i]=sim.site_footprint(site.kind,site.pos)
			if site.get("hp",0.0)<=0.0 or not cell in footprint or not footprint.all(func(p):return visible_now(p) and sim._visible(seat,p)):continue
		elif sim._combat_hall(site.kind):
			if not visible_now(site.pos) or site.get("hp",0.0)<=0.0 or not cell in sim.site_footprint(site.kind,site.pos,site.legacy_pad):continue
		elif sim.map.distance(cell-site.pos)>2 or (site.kind in ["housing","farm","woodlot","siege_workshop","market","watchtower"] and (not visible_now(site.pos) or site.get("hp",0.0)<=0.0)):continue
		var incumbent:Dictionary=sim.people.get(site.builder,{})
		if not incumbent.is_empty() and incumbent.hp>0.0 and incumbent.mode=="build" and incumbent.job==i:continue
		for id in picked_units():
			if sim.resume_construction(seat,id,i):
				status="新村民接手林場，不用再付款。" if realm_forestry_ui() and site.kind=="woodlot" else "新村民接手未完工程，唔使再扣木材。"
				return true
	return false

# Direct contextual repair takes priority over selecting a damaged owned
# building or working its farm, only when an actually selected worker can act.
func try_context_repair(kind:String,target:int)->bool:
	if not sim.repair_enabled() or target<0 or sim._repair_target(seat,kind,target).is_empty():return false
	var workers:Array[int]=[]
	for id:int in picked_units():
		if not sim._actor(seat,id,true).is_empty():workers.append(id)
	if workers.is_empty():return false
	for id:int in workers:
		var existing:Dictionary=sim.repair_own_state(seat,id)
		if existing.get("kind","")==kind and existing.get("target",-1)==target:
			repair_feedback={"worker":id,"kind":kind,"target":target}
			status="維修中：3秒最多8耐久、2木。";compact_grid_after_order();return true
		if sim.begin_repair(seat,id,kind,target):
			repair_feedback={"worker":id,"kind":kind,"target":target}
			status="村民出發維修：3秒最多8耐久、2木。";compact_grid_after_order();return true
	status="維修未開始：確認木材、空路同村民。"
	return true

func refresh_repair_feedback():
	if repair_feedback.is_empty():return
	var active:Dictionary=sim.repair_own_state(seat,repair_feedback.worker)
	if active.get("kind","")==repair_feedback.kind and active.get("target",-1)==repair_feedback.target:return
	if status.begins_with("村民出發維修") or status.begins_with("維修中"):
		var full:=false
		if repair_feedback.kind=="keep":
			full=sim.players[seat].hp>=MatchModel.HOME_HP
		elif repair_feedback.target>=0 and repair_feedback.target<sim.sites.size():
			var site:Dictionary=sim.sites[repair_feedback.target]
			full=site.owner==seat and site.done and site.hp>=float(sim._building_spec(site.kind).get("hp",INF))
		status="已完成維修。" if full else "維修已停止。"
	repair_feedback.clear()

# Real accepted commands get a brief, ground-anchored confirmation.
# No target is exposed just because a tap occurred, and hidden ground
# never receives a translucent marker. No simulation or save fields.
func make_order_feedback_marker():
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for segment:int in 32:
		if segment%8>=6:continue
		var a:=TAU*segment/32.
		var b:=TAU*(segment+1)/32.
		var an:=Vector3(cos(a),0,sin(a))
		var bn:=Vector3(cos(b),0,sin(b))
		for p:Vector3 in [an*.81,an,bn,bn,bn*.81,an*.81]:st.add_vertex(p)
	# Four separated arc segments and a small diamond are legible on turf.
	for p:Vector3 in [Vector3(-.19,0,0),Vector3(0,0,-.19),Vector3(.19,0,0),Vector3(-.19,0,0),Vector3(.19,0,0),Vector3(0,0,.19)]:st.add_vertex(p)
	order_feedback_marker=mesh_at(Vector3.ZERO,st.commit(),Color("#c6dba1"))
	order_feedback_marker.name="AcceptedOrderFeedback"
	var mat:=StandardMaterial3D.new()
	mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	mat.albedo_color=Color("#c6dba1")
	order_feedback_marker.material_override=mat
	order_feedback_marker.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	order_feedback_marker.hide()

func show_order_feedback(kind:String,cell:Vector2i):
	if not is_instance_valid(order_feedback_marker) or staff_overview or kind not in ["move","gather","attack"]:return
	order_feedback_cell=cell
	order_feedback_kind=kind
	order_feedback_remaining=1.5
	order_feedback_marker.position=where(cell)+Vector3.UP*.095
	var scale:=1.34 if kind=="gather" else (1.15 if kind=="attack" else .92)
	order_feedback_marker.scale=Vector3.ONE*scale
	order_feedback_marker.material_override.albedo_color={"move":Color("#c5e1ae"),"gather":Color("#f6d580"),"attack":Color("#f0a28b")}[kind]
	refresh_order_feedback(0.)

func refresh_order_feedback(delta:float):
	if not is_instance_valid(order_feedback_marker):return
	order_feedback_remaining=maxf(0.,order_feedback_remaining-maxf(0.,delta))
	var allowed:=order_feedback_remaining>0. and not match_paused and not orientation_suspended and not staff_overview and sim.winner<0
	if allowed:
		var at:=where(order_feedback_cell)
		var margin:float=order_feedback_marker.scale.x+CELL*.75
		for cell:Vector2i in sim.map.area(order_feedback_cell,5):
			var d:Vector3=where(cell)-at
			if absf(d.x)>margin or absf(d.z)>margin:continue
			if not visible_now(cell) or not sim._visible(seat,cell):allowed=false;break
	order_feedback_marker.visible=allowed
	if not allowed and order_feedback_remaining>0. and not match_paused and not orientation_suspended:
		# Do not make an initially unknown target appear later.
		order_feedback_remaining=0.

func clear_resource_inspection():
	if selected_resource<0 and resource_inspection_info.is_empty():return
	selected_resource=-1;resource_inspection_info.clear()
	if is_instance_valid(resource_inspection_marker):resource_inspection_marker.hide()

func refresh_resource_inspection():
	if selected_resource<0:return
	var data:=SatelliteFieldArt.snapshot(self,selected_resource) if SatelliteFieldArt.is_field(self,selected_resource) else ResourceInspection.snapshot(self,selected_resource)
	if data.is_empty():
		clear_resource_inspection();return
	resource_inspection_info=data
	if is_instance_valid(resource_inspection_marker):
		resource_inspection_marker.position=where(data.pos)+Vector3.UP*.075
		resource_inspection_marker.scale=Vector3.ONE*(float(data.edge)/1.95)
		resource_inspection_marker.visible=not data.get("satellite",false) and ResourceInspection.marker_visible(self,data)

# Exact local 4P/default R102 native read-only paid foundation inspection.
# This is not selected_facility and never grants training/repair/rally,
# issues orders, changes worker state, or becomes checkpoint metadata.
var native_foundation_inspected_site:=-1
var native_foundation_inspected_model:=0

func _native_foundation_inspect_scope()->bool:
	if OS.has_feature("web") or sim==null or not has_method("_r334_exact_native_product_count"):return false
	if int(call("_r334_exact_native_product_count")) not in [4,6]:return false
	if sim.get("open_identity") not in ["v17_civic_crossroads_timber_model_4p_v1","v102_parallel_fronts_equal_neutral_model_v1"]:return false
	return not title_active and not staff_overview and not match_paused and not orientation_suspended and not transition_pending and debrief==null and not match_menu_open() and not expanded_map_open() and is_processing_unhandled_input() and not get_viewport().gui_disable_input and not get_viewport().disable_3d and sim._can_order(seat) and pending.is_empty() and not rally_mode and construction_retreat_actor<0 and picked_units().is_empty() and selected_facility<0 and selected_resource<0

func _native_foundation_inspect_clear():
	native_foundation_inspected_site=-1
	native_foundation_inspected_model=0

func _native_foundation_inspect_row(id:int)->Dictionary:
	if not _native_foundation_inspect_scope() or id<0 or id>=sim.sites.size():return {}
	var site:Dictionary=sim.sites[id]
	if site.owner!=seat or site.done or site.get("hp",1.0)<=0. or not sim.role_masks.has(site.kind) or not site.has("remaining") or not site.has("builder"):return {}
	var spec:Dictionary=sim._building_spec(site.kind)
	if spec.get("cost",[]).size()!=3 or not is_finite(float(site.remaining)) or float(site.remaining)<0.:return {}
	var footprint:Array=sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
	if footprint.is_empty() or not footprint.all(func(c):return visible_now(c) and sim._visible(seat,c)):return {}
	var worker:Dictionary=sim._actor(seat,int(site.builder),true)
	var builder:int=-1
	var phase:="stopped"
	if not worker.is_empty() and worker.mode=="build" and worker.job==id:
		builder=int(worker.id)
		if worker.cargo>0:phase="delivery"
		elif worker.pos==worker.goal and worker.pos==site.exit:phase="working"
		elif worker.cursor<0 or worker.cursor>=worker.path.size() or not sim._free(worker.path[worker.cursor]):phase="waiting"
		else:phase="travel"
	return {"id":id,"kind":site.kind,"remaining":float(site.remaining),"builder":builder,"phase":phase}

func _native_foundation_inspect_pick(cell:Vector2i)->int:
	if not _native_foundation_inspect_scope():return -1
	# Exact ground footprint, not a forgiving roof halo. Own current paid
	# foundations cannot overlap a live stock or another paid footprint.
	for id:int in sim.sites.size():
		var site:Dictionary=sim.sites[id]
		if site.owner!=seat or site.done or site.get("hp",1.0)<=0. or not sim.role_masks.has(site.kind):continue
		if cell not in sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)):continue
		if not _native_foundation_inspect_row(id).is_empty():return id
	return -1

func native_foundation_inspector_snapshot()->Dictionary:
	if native_foundation_inspected_site<0:return {}
	if sim==null or native_foundation_inspected_model!=sim.get_instance_id():
		_native_foundation_inspect_clear();return {}
	var row:=_native_foundation_inspect_row(native_foundation_inspected_site)
	if row.is_empty():_native_foundation_inspect_clear()
	return row

func point(screen:Vector2):
	if _r455_team_spectator_active():return
	_native_foundation_inspect_clear()
	if not placement_ui_active():
		_point_original(screen)
		r_guard_advance_selection.clear()
		return
	if title_active or match_paused or debrief!=null:return
	var kind:String=str(pending) if not rally_mode and construction_retreat_actor<0 else ""
	var before:=sim.sites.size()
	_point_original(screen)
	r_guard_advance_selection.clear()
	if placement_ui_kind(kind):
		placement_ui_attempt(kind,before)
	else:
		# A real next map order/selection owns feedback from now on.
		placement_ui_feedback.clear()

# Optional exact route hook: all other native views retain historical
# blank-ground deselection. Called only after real original hit dispatch.
func direct_production_rally_from_blank(_screen:Vector2,_cell:Vector2i)->bool:return false

# Optional specific native human-loaded ground command; no base changes.
func r242_manual_loaded_ground_move(_screen:Vector2,_cell:Vector2i)->bool:return false

# Exact child view may distinguish current visible blank ground from a
# forgiving hostile halo; strict direct actor hit remains authoritative.
func hostile_context_forgiving_hit(_id:int,_screen:Vector2,_cell:Vector2i)->bool:return true

func _point_original(screen:Vector2):
	if title_active or match_paused or debrief!=null:return
	depot_abandon_confirm=false
	var inspect_empty:bool=picked_units().is_empty() and selected_facility<0 and selected_resource<0
	_native_foundation_inspect_clear()
	clear_resource_inspection()
	var ray:Vector3=-camera.global_transform.basis.z
	var at:=ground_on_screen(screen)
	var cell=cell_at(at)
	if construction_retreat_actor>=0:
		if construction_retreat_worker()!=construction_retreat_actor:construction_retreat_actor=-1
		else:
			if visible_now(cell) and ConstructionRetreat.retreat(sim,seat,construction_retreat_actor,cell):
				construction_retreat_actor=-1
				status="工程暫停，村民已出發。再點未完工程續建。"
				show_order_feedback("move",cell)
				compact_grid_after_order()
			else:status="選可見空地，工程未暫停。"
			return
	if rally_mode:
		if not sim.can_edit_rally(seat,selected_facility):
			rally_mode=false
			selected_facility=-1
			status="所選建築唔喺視野內，請重新揀。"
		elif visible_now(cell) and sim.set_rally(seat,selected_facility,cell):
			rally_mode=false
			status="已設集合點，新兵會自動行過去。";compact_grid_after_order()
		else:
			status="集合點要揀可見、行得到嘅空地。"
		return
	if sim.forward_depot_enabled() and pending in ["forward_depot","forward_depot_assign"]:
		var flag:=depot_flag_at(screen,cell);var workers:=depot_workers()
		if pending=="forward_depot":
			for id:int in workers:
				if flag>=1 and sim.begin_forward_depot(seat,id,flag):
					pending="";status="已付款，村民出發建造前線倉。";compact_grid_after_order();return
			status="村民需先到自己可見據點，未付款。"
		elif try_depot_assignment(flag,workers):pending="";compact_grid_after_order()
		else:status="點可見已建前線倉。"
		return
	if (pending in ["housing","farm","woodlot","siege_workshop","market","watchtower"] or (pending=="storehouse" and compact_unified_mechanics_active())) and sim.grand_economy():
		if visible_now(cell):
			for id:int in picked_units():
				if sim.build_open(seat,id,pending,cell):
					status="已付款，村民出發建造%s。"%facility_name(pending);grand_controls.build_site=sim.sites.size()-1;pending="";compact_grid_after_order();return
		status="保留通道，請揀其他空地。未付款。" if stronghold_dev and Precinct.blocks_public_plot(sim.map,sight_now,sim.site_footprint(pending,cell)) else ("林場需可見空地同通路，未付款。" if realm_forestry_ui() and pending=="woodlot" else "揀可見空地，未付款。");return
	if not pending.is_empty():
		var pads:Array=sim.map.seats[seat].yards
		var suggested:=-1
		for i in pads.size():
			if sim.map.distance(cell-pads[i])>sim.map.yard_radius:continue
			# Explicit candidate only: a finger on open ground means that
			# exact cell, not an automatic snap to a nearby proposed yard.
			# Exact pad center retains the original paid reserved-pad API.
			if placement_ui_active() and pending in ["barracks","stable"] and cell!=pads[i]:continue
			suggested=i
			var exact_guarded:bool=exact_open_pad_fallback_active() and placement_ui_active() and pending in ["barracks","stable"] and cell==pads[i]
			if (try_scoped_exact_pad_authority(sim,seat,picked_units(),pending,i,cell,visible_now(cell)) if exact_guarded else try_build_selected(pending,i)):
				pending=""
				status="村民交貨後會去建造，木材已扣除。" if sim.people[sim.sites[-1].builder].cargo>0 else "村民出發建造，木材已扣除。"
				if sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"] and grand_controls!=null:
					grand_controls.build_site=sim.sites.size()-1
					status=("已付款，村民交貨後建造%s。" if sim.people[sim.sites[-1].builder].cargo>0 else "已付款，村民出發建造%s。")%facility_name(sim.sites[-1].kind)
				compact_grid_after_order()
				return
			break
		# A blocked suggestion must not consume a legal off-center touch.
		# Exact scoped pad authority has already handled any legal same-cell retry.
		if (suggested<0 or cell!=pads[suggested]) and visible_now(cell):
			for id in picked_units():
				if sim.build_open(seat,id,pending,cell):
					pending=""
					status="村民交貨後會去建造，木材已扣除。" if sim.people[id].cargo>0 else "村民出發建造，木材已扣除。"
					if sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"] and grand_controls!=null:
						grand_controls.build_site=sim.sites.size()-1
						status=("已付款，村民交貨後建造%s。" if sim.people[id].cargo>0 else "已付款，村民出發建造%s。")%facility_name(sim.sites[-1].kind)
					compact_grid_after_order()
					return
		if suggested>=0 and cell==pads[suggested]:
			if suggested_pad_blocked_by_selected_builder(pending,suggested):
				# Exit placement mode so the next tap can be a normal move.
				# Keep the worker selected; the player explicitly retries the build.
				pending=""
				status="村民企咗喺地基內。點外圍空地移開，再揀建築。"
			else:
				status="未能建造：選村民，確認有木材同空地。"
		else:
			status="保留通道，請揀其他空地。未付款。" if stronghold_dev and Precinct.blocks_public_plot(sim.map,sight_now,sim.site_footprint(pending,cell)) else "未能建造：揀可見空地，避開資源、地標同通道。"
		return
	if try_resume_at(cell):compact_grid_after_order();return
	var production_target:=facility_at(at,ray)
	var hostile_hall_target:=hostile_hall_at(at,ray) if sim.hall_combat_active() else -1
	var hostile_tower_target:=hostile_tower_at(at,ray)
	var keep_target:=stronghold_at(cell,at,ray) if stronghold_dev else -1
	var construction_target:int=_native_foundation_inspect_pick(cell) if inspect_empty and production_target<0 and hostile_hall_target<0 and hostile_tower_target<0 and keep_target<0 else -1
	var logical_pixels_per_m:=get_viewport().get_visible_rect().size.y/camera.size
	var direct_actor_radius:=clampf(logical_pixels_per_m*0.8,3.0,DIRECT_ACTOR_RADIUS_MAX)
	var closest=-1
	var best=22.0
	for a in sim.r435_exposed_people():
		if a.hp<=0.0 or not units.has(a.id) or not units[a.id].visible:continue
		var pos:Vector3=units[a.id].position+Vector3.UP*0.52
		if camera.is_position_behind(pos):continue
		var d=camera.unproject_position(pos).distance_to(screen)
		if d<best:
			best=d
			closest=a.id
	if closest>=0:
		var a:Dictionary=sim.people[closest]
		var active_context:bool=CONTEXT_TOUCH_DIRECT_FRIENDLY_READY and picked_units().any(func(id):return not sim._actor(seat,id).is_empty())
		var open_ground_forgiving:bool=production_target<0 and keep_target<0 and hostile_hall_target<0 and hostile_tower_target<0 and construction_target<0 and not active_context and not r98_initial_touch_strict_actor
		if a.seat==seat and (open_ground_forgiving or best<=direct_actor_radius):
			selected_facility=-1
			selected=closest
			selected_group.clear()
			status="已選取 %s #%d" % [unit_name(a.kind),closest]
			compact_grid_after_selection()
			return
		if not sim.allied(seat,a.seat) and (best<=direct_actor_radius or (hostile_hall_target<0 and hostile_tower_target<0 and hostile_context_forgiving_hit(closest,screen,cell))) and group_attack("unit",closest):
			status="部隊已出發迎敵。";compact_grid_after_order()
			return
	if try_context_repair("keep",keep_target):return
	if try_context_repair("facility",production_target):return
	if stronghold_dev and keep_target>=0:
		if keep_target==seat:
			selected=-1;selected_group.clear();selected_facility=-1;status="已選主城。";compact_grid_after_selection();return
		if group_attack("keep",keep_target):
			status="部隊已出發攻打主城。";compact_grid_after_order();return
	if sim.grand_economy() and visible_now(sim.players[seat].keep) and sim.map.distance(cell-sim.players[seat].keep)<=2:
		selected=-1;selected_group.clear();selected_facility=-1;status="已選主城。";compact_grid_after_selection();return
	var satellite_pick:=SatelliteFieldArt.pick(self,cell)
	if satellite_pick>=0 and production_target<0 and keep_target<0 and hostile_hall_target<0 and hostile_tower_target<0:
		if SatelliteFieldArt.gather_click(self,satellite_pick):return
		if selected<0:
			selected_facility=-1;selected_resource=satellite_pick;refresh_resource_inspection();return
	if selected<0:
		if select_facility(production_target):return
		if construction_target>=0 and not _native_foundation_inspect_row(construction_target).is_empty():
			native_foundation_inspected_site=construction_target
			native_foundation_inspected_model=sim.get_instance_id()
			return
		var stock_id:=ResourceInspection.pick(self,cell,screen)
		if SatelliteFieldArt.is_field(self,stock_id):stock_id=-1 # only exact new field/perimeter picker
		if stock_id>=0:
			selected_facility=-1
			selected_resource=stock_id
			refresh_resource_inspection()
			return
		if selected_facility>=0:
			# No target is treated as ground while any genuine prior actor,
			# building, keep, tower, field or resource pick existed.
			if closest<0 and production_target<0 and hostile_hall_target<0 and hostile_tower_target<0 and keep_target<0 and satellite_pick<0 and stock_id<0 and direct_production_rally_from_blank(screen,cell):return
			selected_facility=-1
			status="已取消選取建築。"
		return
	if hostile_tower_target>=0:
		if group_attack("facility",hostile_tower_target):
			status="部隊已出發攻打%s。"%facility_name(sim.sites[hostile_tower_target].kind);compact_grid_after_order()
		else:status="選部隊攻打%s。"%facility_name(sim.sites[hostile_tower_target].kind)
		return
	if realm_forestry_ui() and production_target>=0:
		var lot:Dictionary=sim.sites[production_target]
		if lot.kind=="woodlot" and lot.owner==seat and lot.done and lot.hp>0.0 and lot.has("timber"):
			var workers:Array=picked_units().filter(func(id):return not sim._actor(seat,id,true).is_empty())
			if not workers.is_empty():
				if sim.stock[lot.timber].left<=0:
					select_facility(production_target)
					status="林場已採完，補種20糧4鐵。"
					return
				for id:int in workers:
					var actor:Dictionary=sim.people[id]
					if actor.mode=="gather" and actor.job==lot.timber:
						status="村民正在採集林場木材。";grand_controls.woodlot_gather_site=production_target;compact_grid_after_order();return
					if player_gather(id,lot.timber):
						status="村民已出發採集林場木材。";grand_controls.woodlot_gather_site=production_target;compact_grid_after_order();return
				status="林場最多1名村民；需空手同可見通路。";return
	if sim.estate_enabled() and production_target>=0:
		var target_site:Dictionary=sim.sites[production_target]
		if target_site.kind=="farm" and target_site.owner==seat and target_site.done:
			var worker_intent:=false;var assigned:=0
			for id:int in picked_units():
				if sim._actor(seat,id,true).is_empty():continue
				worker_intent=true
				if player_gather(id,target_site.crop):assigned+=1
			if worker_intent:
				status="已安排%d名村民耕作（最多2人）。"%assigned if assigned>0 else "農田最多2名村民；請確認有人手、可通行同未載貨。"
				if assigned>0:compact_grid_after_order()
				return
	var nearest:Dictionary={}
	var stock_distance:=3
	for pile in sim.stock:
		if SatelliteFieldArt.is_field(self,pile.id):continue
		if pile.owner!=seat or pile.left<=0 or ((pile.source>=0 or pile.has("farm_site") or pile.has("woodlot_site")) and not visible_now(pile.pos)):continue
		var distance:int=sim.map.distance(cell-pile.pos)
		if distance<stock_distance:
			nearest=pile
			stock_distance=distance
	if nearest.is_empty() and production_target<0 and keep_target<0 and hostile_hall_target<0:
		var canopy_id:=ResourceInspection.canopy_gather_pick(self,cell,at,ray)
		if canopy_id>=0:nearest=sim.stock[canopy_id]
	if not nearest.is_empty():
		var ordered:=false
		for id in picked_units():
			if player_gather(id,nearest.id):ordered=true
		if ordered:
			status="村民已出發採集林場木材。" if nearest.has("woodlot_site") else "村民已出發採集%s。" % ["糧食","木材","鐵礦"][nearest.kind]
			compact_grid_after_order()
			return
	if hostile_hall_target>=0 and group_attack("facility",hostile_hall_target):
		status="部隊已出發攻打%s。"%facility_name(sim.sites[hostile_hall_target].kind);compact_grid_after_order();return
	if sim.grand_economy():
		for i:int in sim.sites.size():
			var foe:Dictionary=sim.sites[i]
			if (foe.kind not in ["housing","farm","woodlot","siege_workshop","market","watchtower"] and not sim._combat_hall(foe.kind)) or sim.allied(seat,foe.owner) or not visible_now(foe.pos) or foe.get("hp",0.0)<=0.0:continue
			var physical_hit:bool=cell in sim.site_footprint(foe.kind,foe.pos,foe.get("legacy_pad",false) if sim.valley_compact_hall_combat_enabled() else false)
			if sim._combat_hall(foe.kind):
				physical_hit=physical_hit or (facilities.has(i) and HallArt.hit(facilities[i].model,at,ray))
			elif foe.kind=="watchtower":
				if compact_fortification_context_active():continue # exact earlier tower context owns this target
				physical_hit=cell==foe.pos if not enemy_tower_full_sight(i) else (physical_hit or (facilities.has(i) and Lookout.hit(facilities[i].model,at,ray)))
			elif realm_forestry_ui() and foe.kind=="woodlot" and not enemy_tower_full_sight(i):physical_hit=cell==foe.pos
			if physical_hit and group_attack("facility",i):status="部隊已出發攻打%s。"%facility_name(foe.kind);compact_grid_after_order();return
	for i in sim.outposts.size():
		var outpost:Dictionary=sim.outposts[i]
		if not visible_now(outpost.pos):continue
		if sim.map.distance(cell-outpost.pos)>2 and screen.distance_to(camera.unproject_position(flags[i].position))>14.0:continue
		if sim.forward_depot_enabled() and i>0 and outpost.owner==seat:
			var workers:=depot_workers()
			if not workers.is_empty() and workers.size()==picked_units().size() and try_depot_assignment(i,workers):compact_grid_after_order();return
		if sim.claim(seat,i):
			status="隊伍已佔領據點。";compact_grid_after_order()
			return
		if group_attack("outpost",i):
			status="部隊已出發攻打據點。";compact_grid_after_order()
			return
	for foe in sim.players:
		if not stronghold_dev and visible_now(foe.keep) and sim.map.distance(cell-foe.keep)<=2 and group_attack("keep",foe.seat):
			status="部隊已出發攻打主城。";compact_grid_after_order()
			return
	# Don't consume an existing contextual resource/attack order if a
	# building's projected roof overlaps the same touch.
	if select_facility(production_target):return
	# Only the actual native contextual dispatch reaching genuinely blank
	# ground can request a loaded-worker detour; failed resource/context
	# orders never become newly authorized manual relocation.
	if nearest.is_empty() and satellite_pick<0 and closest<0 and production_target<0 and hostile_hall_target<0 and hostile_tower_target<0 and keep_target<0 and r242_manual_loaded_ground_move(screen,cell):
		status="已落移動指令；村民保留貨物，抵達後自動交貨。"
		show_order_feedback("move",cell)
		compact_grid_after_order()
		return
	var guard_action:=_guard_advance_armed()
	if guard_action and (not visible_now(cell) or not sim._visible(seat,cell)):
		status="目的地不可見，未下令；請再啟動警戒行軍。";return
	var guard_ids:Array=r_guard_advance_selection.duplicate() if guard_action else []
	r_guard_advance_selection.clear()
	var previous:Dictionary={}
	for id:int in guard_ids:previous[id]=sim.people[id].duplicate(true)
	if group_move(cell):
		# A partially rejected formation must not arm an unchanged prior
		# movement. Only actors whose actual native movement was changed.
		var changed:Array=guard_ids.filter(func(id):return sim.people[id]!=previous[id])
		var guarding:int=sim.r_guard_advance_arm(seat,changed,_r348_native_r102_stop_view()) if not changed.is_empty() else 0
		status="警戒行軍 %d 名｜遇敵接戰後繼續。"%guarding if guarding>0 else "已落移動指令。"
		show_order_feedback("move",cell)
		compact_grid_after_order()

func stronghold_at(cell:Vector2i,ground:Vector3,ray:Vector3)->int:
	for p in sim.players:
		if p.hp<=0 or not visible_now(p.keep):continue
		if sim.map.distance(cell-p.keep)<=sim.map.keep_radius or Precinct.ray_hit(keep_views[p.seat],ground,ray):return p.seat
	return -1

func refresh_road_reservation():
	var cells:=Precinct.road_cells(sim.map,sight_now) if not pending.is_empty() and pending not in ["forward_depot","forward_depot_assign"] and not staff_overview else []
	if cells==road_key:return
	road_key=cells
	if is_instance_valid(road_reservation):
		world.remove_child(road_reservation);road_reservation.queue_free()
	road_reservation=null
	if not cells.is_empty():
		road_reservation=Precinct.cell_mesh(world,sim.map,cells,CELL,.063,false,Precinct.ROAD)
		road_reservation.name="VisibleReservedRoadCells"

func refresh_stronghold_markers():
	var ray:Vector3=-camera.global_transform.basis.z
	for a in sim.r435_exposed_people():
		if a.seat!=seat or not units.has(a.id):continue
		var unit:Node3D=units[a.id]
		var at:=unit.position+Vector3.UP*.52
		var occluded:=false
		if a.hp>0 and unit.visible and not staff_overview:
			for h in keep_views.values():
				if Precinct.occludes_anchor(h,at,ray):occluded=true;break
			if not occluded:
				for i in facilities:
					var s:Dictionary=sim.sites[i]
					if not visible_now(s.pos):continue
					if s.kind=="watchtower" and Lookout.occludes(facilities[i].model,at,ray):occluded=true;break
					if s.kind=="storehouse" and compact_unified_mechanics_active() and StorehouseArt.occludes(facilities[i].model,at,ray):occluded=true;break
					var candidate:Node3D=facilities[i].model
					var authentic:=candidate!=null and candidate.has_meta("compact_architecture_paid_footprint")
					if (sim.production_halls_enabled() or authentic) and s.kind in ["barracks","stable"] and HallArt.occludes(candidate,at,ray):occluded=true;break
					if s.kind in ["housing","farm","market"] and TownArt.occludes(facilities[i].model,at,ray):occluded=true;break
		if not own_keep_markers.has(a.id) and occluded:
			var marker:=Label3D.new()
			marker.name="OwnOccludedKeepActor_%d"%a.id
			marker.text="◆";marker.billboard=BaseMaterial3D.BILLBOARD_ENABLED
			marker.no_depth_test=true;marker.font=locale.body;marker.font_size=30;marker.pixel_size=.017
			marker.modulate=Color("#f6e6b2");marker.outline_size=4
			world.add_child(marker);own_keep_markers[a.id]=marker
		if own_keep_markers.has(a.id):
			var marker:Label3D=own_keep_markers[a.id]
			marker.position=at;marker.visible=occluded

func facility_name(kind:String)->String:
	return {"barracks":"兵營","stable":"馬廄","housing":"民居","farm":"農田","woodlot":"林場","siege_workshop":"工場","market":"市集","watchtower":"瞭望塔","storehouse":"倉庫"}.get(kind,kind)

func hostile_hall_at(ground:Vector3,ray:Vector3)->int:
	# Only actual currently visible, live hostile halls of the optional
	# combat profile. Recognition before the broad actor radius ensures a
	# nearby unit cannot steal a building roof tap, but direct unit taps win.
	var picked:=-1;var best:=INF
	for i:int in sim.sites.size():
		var s:Dictionary=sim.sites[i]
		if not sim._combat_hall(s.kind) or sim.allied(seat,s.owner) or s.hp<=0. or not visible_now(s.pos) or not sim._visible(seat,s.pos):continue
		var body:Node3D=facilities[i].model if facilities.has(i) else null
		if not cell_at(ground) in sim.site_footprint(s.kind,s.pos,s.legacy_pad) and not HallArt.hit(body,ground,ray):continue
		var score:=where(s.pos).distance_squared_to(ground)
		if score<best:picked=i;best=score
	return picked

# V4 only: physical visible tower target before broad actor/stock halos.
# This uses existing model geometry/authority; no synthetic attack orders.
func hostile_tower_at(ground:Vector3,ray:Vector3)->int:
	if not compact_fortification_context_active():return -1
	var cell:=cell_at(ground);var picked:=-1;var best:=INF
	for i:int in sim.sites.size():
		var site:Dictionary=sim.sites[i]
		if not visible_now(site.pos) or not sim._visible(seat,site.pos):continue
		if (site.kind!="watchtower" and not (compact_unified_mechanics_active() and site.kind=="storehouse")) or sim.allied(seat,site.owner):continue
		if site.kind=="storehouse" and not enemy_tower_full_sight(i):continue
		if site.get("hp",0.0)<=0.0:continue
		var hit:bool=cell==site.pos
		if enemy_tower_full_sight(i):
			hit=cell in sim.site_footprint(site.kind,site.pos)
			if not hit and facilities.has(i) and is_instance_valid(facilities[i].model) and facilities[i].model.visible:
				hit=StorehouseArt.hit(facilities[i].model,ground,ray) if site.kind=="storehouse" else Lookout.hit(facilities[i].model,ground,ray)
		if not hit:continue
		var d:=where(site.pos).distance_squared_to(ground)
		if d<best:picked=i;best=d
	return picked

func facility_at(ground:Vector3,ray:Vector3)->int:
	# Check the footprint and the roof projection. Security still comes
	# from the same seat-owned, finished-site gate used by sim.train.
	var picked:=-1
	var best:=INF
	for i in sim.sites.size():
		var site:Dictionary=sim.sites[i]
		if r410_wall_site(site):continue
		if site.owner!=seat or (not site.done and site.kind!="woodlot") or not visible_now(site.pos) or site.get("hp",1.0)<=0.0:continue
		var at:Vector3=where(site.pos)
		if realm_forestry_ui() and site.kind=="woodlot" and sim._visible(seat,site.pos) and cell_at(ground) in sim.site_footprint(site.kind,site.pos):
			var ds:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
			if ds<best:picked=i;best=ds
			continue
		if site.kind=="storehouse" and compact_unified_mechanics_active():
			if not enemy_tower_full_sight(i):continue
			var body5:Node3D=facilities[i].model if facilities.has(i) else null
			if cell_at(ground) in sim.site_footprint(site.kind,site.pos) or StorehouseArt.hit(body5,ground,ray):
				var ds5:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if ds5<best:picked=i;best=ds5
			continue
		if site.kind=="watchtower":
			var body:Node3D=facilities[i].model if facilities.has(i) else null
			if cell_at(ground) in sim.site_footprint(site.kind,site.pos) or Lookout.hit(body,ground,ray):
				var ds:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if ds<best:picked=i;best=ds
			continue
		if (sim.production_halls_enabled() or sim.valley_compact_hall_combat_enabled()) and site.kind in ["barracks","stable"]:
			var body:Node3D=facilities[i].model if facilities.has(i) else null
			var footprint=sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)) if sim.valley_compact_hall_combat_enabled() else sim.site_footprint(site.kind,site.pos)
			if cell_at(ground) in footprint or HallArt.hit(body,ground,ray):
				var ds:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if ds<best:picked=i;best=ds
			continue
		if stronghold_dev and site.kind in ["housing","farm","market"]:
			var body:Node3D=facilities[i].model if facilities.has(i) else null
			if cell_at(ground) in sim.site_footprint(site.kind,site.pos) or TownArt.hit(body,ground,ray):
				var actual_score:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if actual_score<best:picked=i;best=actual_score
			continue
		var footprint_size:Vector2=sim.foundation_size(site.kind,site.get("legacy_pad",false))
		var roof:Vector3=ground+ray*((.25 if site.kind=="farm" else (1.0 if site.kind=="woodlot" else 1.65))/ray.y)
		var base_rect:=Rect2(Vector2(at.x,at.z)-footprint_size*0.5,footprint_size)
		var base2:=Vector2(ground.x,ground.z)
		var roof2:=Vector2(roof.x,roof.z)
		if not base_rect.has_point(base2) and not base_rect.has_point(roof2):continue
		var score:=minf(base2.distance_squared_to(base_rect.get_center()),roof2.distance_squared_to(base_rect.get_center()))
		if score<best:
			picked=i
			best=score
	return picked

func select_facility(picked:int)->bool:
	if picked<0:return false
	clear_resource_inspection()
	if grand_controls!=null:grand_controls.capture_woodlot_worker(picked)
	selected=-1
	selected_group.clear()
	selected_facility=picked
	var site:Dictionary=sim.sites[picked]
	status="已選%s。"%facility_name(site.kind) if site.kind in ["housing","farm","woodlot","siege_workshop","market","watchtower","storehouse"] else "已選%s，兵種會喺呢度訓練。" % facility_name(site.kind)
	compact_grid_after_selection()
	return true

func suggested_pad_blocked_by_selected_builder(kind:String,pad:int)->bool:
	# Diagnostic only for a single selected builder standing in a suggested
	# footprint. Require every examined cell to be known now; the hint
	# must not distinguish a hidden-occupant denial from ordinary denial.
	var picked:=picked_units()
	if picked.size()!=1 or not MatchModel.BUILD.has(kind):return false
	var worker:int=picked[0]
	var actor:Dictionary=sim._actor(seat,worker,true)
	if actor.is_empty() or actor.mode!="idle" or actor.cargo!=0:return false
	var yards:Array=sim.map.seats[seat].yards
	if pad<0 or pad>=yards.size() or pad in sim.players[seat].pledges:return false
	var price:Array=MatchModel.BUILD[kind].cost
	var bank:Array=sim.bank(seat)
	if range(price.size()).any(func(i):return bank[i]<price[i]):return false
	var center:Vector2i=yards[pad]
	var footprint:Array=sim.site_footprint(kind,center,true)
	if not actor.pos in footprint:return false
	if not footprint.all(func(p):return sim._free(p) and visible_now(p)):return false
	for person in sim.r435_exposed_people():
		if person.id!=worker and person.hp>0.0 and person.pos in footprint:return false
	var rim:Array=sim.site_contact(kind,center,true).filter(func(p):return visible_now(p) and sim._free(p))
	var route:Dictionary=sim._search(actor.pos,rim)
	return not route.is_empty() and route.cells.all(func(p):return visible_now(p))

## Exact guarded pad caller; no model mutation beyond the ordinary APIs.
## Legacy accepted order returns immediately. A failed legacy order has
## no site or fee; ordinary retry is same-cell and full authority only.
static func try_scoped_exact_pad_authority(model,owner:int,workers:Array,kind:String,pad:int,cell:Vector2i,current_visible:bool)->bool:
	if not current_visible or kind not in ["barracks","stable"] or owner<0 or owner>=model.players.size():return false
	var pads:Array=model.map.seats[owner].yards
	if pad<0 or pad>=pads.size() or pads[pad]!=cell or not model._visible(owner,cell):return false
	# Legacy oversized footprint must itself be current-visible; otherwise
	# the smaller real footprint may qualify through build_open only.
	if model.site_footprint(kind,cell,true).all(func(q):return model._visible(owner,q)):
		for id:int in workers:
			if model.build(owner,id,kind,pad):return true
	for id:int in workers:
		if model.build_open(owner,id,kind,cell):return true
	return false

func try_build_selected(kind:String,pad:int)->bool:
	for id in picked_units():
		if sim.build(seat,id,kind,pad):return true
	return false

func unit_name(kind:String)->String:
	return {"worker":"村民","spear":"長槍兵","bow":"弓兵","horse":"騎兵","armour":"重甲兵","siege_crew":"攻城隊"}.get(kind,kind)

## Privileged screenshot framing, never exposed through a game button or command.
## Rendering override only: must not teach or mutate the player's knowledge.
func set_staff_overview(enabled:bool):
	if compact_v9_slot_active():return # private V9 evidence stays player fog
	staff_overview=enabled
	terrain_art.set_staff_overview(enabled)
	map_panel.visible=not enabled
	if is_instance_valid(map_expand_button):map_expand_button.visible=not enabled
	if enabled:close_expanded_map()
	refresh(0.0)

func visible_now(p:Vector2i)->bool:
	return sim.map.distance(p)<sim.map.radius and sight_now[sim.map.index(p)]!=0

func on_tower_fired(owner:int,site:int,target_id:int,amount:float):
	if not is_instance_valid(tower_fx) or site<0 or site>=sim.sites.size() or not sim.people.has(target_id) or amount<=0.0:return
	var tower:Dictionary=sim.sites[site];var target:Dictionary=sim.people[target_id]
	if not visible_now(tower.pos) or not visible_now(target.pos) or not sim._visible(seat,tower.pos) or not sim._visible(seat,target.pos):return
	tower_fx.strike(where(tower.pos)+Vector3.UP*2.55,where(target.pos),"bow","unit",sim.players[owner].team)

func refresh_sight():
	var sources:Array=[]
	for ally in sim.players:
		if ally.hp>0.0 and sim.allied(seat,ally.seat):
			sources.append([ally.entry,10])
			sources.append([ally.entry,-1,ally.seat])
	for actor in sim.r435_exposed_people():
		if actor.hp>0.0 and sim.players[actor.seat].hp>0.0 and sim.allied(seat,actor.seat):
			sources.append([actor.pos,8])
	for center:Vector2i in sim.tower_sight_sources(seat):sources.append([center,MatchModel.WATCHTOWER_SIGHT])
	if sources==sight_sources:return
	sight_sources=sources
	# Source list retains its ordinary exact order; model state stays
	# untouched. Only the final union can dirty texture work.
	if not dirty_sight.apply(sources,sim.map,sim.home_sight_indices):return
	sight_now=dirty_sight.now
	sight_then=dirty_sight.explored
	var sight_image:=Image.create_from_data(sim.map.width,sim.map.width,false,Image.FORMAT_R8,dirty_sight.pixels)
	sight_texture.update(sight_image)
	terrain_art.update_soft_sight(sight_image)
	update_map_bitmap()

# Native 4P/6P retain their exact tested contract. Only the two explicitly
# admitted private Web products add the same camera-only minimap sweep.
# This predicate may also hold while the expanded map is open: no native
# world input is admitted by the modal, and the drag guard below remains
# responsible for pause/resize/gesture cancellation.
func native_minimap_route(panel:Control)->bool:
	if not has_method("_r334_exact_native_product_count") or sim==null:return false
	var count:int=int(call("_r334_exact_native_product_count"))
	if OS.has_feature("web"):
		if count==2:
			if not has_method("r455_duel_web_minimap_scope") or not bool(call("r455_duel_web_minimap_scope")):return false
		elif count==6:
			if get_script()==null or get_script().resource_path!="res://frontier_r46_parallel_fronts_view.gd" or sim.open_identity!="v102_parallel_fronts_equal_neutral_model_v1" or not has_method("r402_web_route_gate_valid") or not bool(call("r402_web_route_gate_valid",false)):return false
		else:return false
	elif count not in [4,6] or sim.open_identity not in ["v17_civic_crossroads_timber_model_4p_v1","v102_parallel_fronts_equal_neutral_model_v1"]:return false
	return panel==map_panel or (is_instance_valid(expanded_map) and is_instance_valid(expanded_map.map) and panel==expanded_map.map)

func native_minimap_drag_allowed(panel:Control)->bool:
	if not native_minimap_route(panel) or not panel.is_visible_in_tree() or title_active or transition_pending or orientation_suspended or match_paused or staff_overview or debrief!=null or match_menu_open() or sim.winner>=0 or not is_processing_unhandled_input() or get_viewport().gui_disable_input or get_viewport().disable_3d or not touch.positions.is_empty():return false
	return panel==expanded_map.map if expanded_map_open() else panel==map_panel

func _native_minimap_cancel_drag():
	if is_instance_valid(map_panel):map_panel.native_cancel_drag()
	if is_instance_valid(expanded_map) and is_instance_valid(expanded_map.map):expanded_map.map.native_cancel_drag()

func jump_map(ground:Vector2):
	# Camera jumps cannot change selection, spawn anything or grant knowledge.
	focus=Vector3(ground.x,0,ground.y)
	pan(Vector3.ZERO)
	update_map_marks()

# The map never samples private terrain before observation. Static
# feature classification is cached only after sight_then authorizes it.
func realm_map_feature(k:int)->int:
	var idx:int=map_pixels[k]
	if idx<0 or sight_then[idx]==0:return RealmMapPalette.UNKNOWN
	if realm_map_terrain[k]!=0:return realm_map_terrain[k]
	var cell:Vector2i=sim.map.decode(idx)
	var feature:=RealmMapPalette.GRASS
	if sim.map.pond_cells.has(cell):feature=RealmMapPalette.WATER
	elif sim.map.landscape_profile=="highlands" and sim.map.highland_cells.has(cell):feature=RealmMapPalette.HIGHLANDS
	elif terrain_art.civic_landscape_enabled and terrain_art.civic_atlas!=null:
		var roads:Vector2=terrain_art.civic_atlas.road_at(map_point(cell),cell)
		if roads.x>.18:feature=RealmMapPalette.ROAD
		elif roads.y>.20:feature=RealmMapPalette.TRAIL
	realm_map_terrain[k]=feature
	return feature

func map_bitmap_bytes()->PackedByteArray:
	var rgb:=PackedByteArray()
	rgb.resize(map_pixels.size()*3)
	for k in map_pixels.size():
		var idx:=map_pixels[k]
		var tone:=0 if idx<0 else (2 if sight_now[idx]>0 else (1 if sight_then[idx]>0 else 0))
		if map_panel.realm_style:
			var c:=RealmMapPalette.color_bytes(idx>=0,tone,realm_map_feature(k))
			rgb[k*3]=c[0];rgb[k*3+1]=c[1];rgb[k*3+2]=c[2]
		else:
			rgb[k*3]=[16,43,78][tone]
			rgb[k*3+1]=[26,52,96][tone]
			rgb[k*3+2]=[27,45,66][tone]
	return rgb

func _map_bitmap_delta_scope()->bool:
	if not is_instance_valid(map_panel) or not map_panel.realm_style or sim==null or sim.map==null or get_script()==null:return false
	# Only the current default 4P/R102 native product scene geometries.
	# Old/classic/duel/alternate six routes retain full original generation.
	var path:String=get_script().resource_path
	return (path=="res://frontier_r51_spacing_view.gd" and sim.map.width==257 and not sim.map.hex and sim.get("open_identity")=="v17_civic_crossroads_timber_model_4p_v1") or (path=="res://frontier_r46_parallel_fronts_view.gd" and sim.map.width==337 and sim.map.hex and sim.get("open_identity")=="v102_parallel_fronts_equal_neutral_model_v1")

func _reset_map_bitmap_cache():
	map_bitmap_cache.clear()
	map_bitmap_cache_revision=-1
	map_bitmap_reverse_heads.clear()
	map_bitmap_reverse_next.clear()
	if not _map_bitmap_delta_scope():return
	map_bitmap_reverse_heads.resize(sight_now.size())
	map_bitmap_reverse_heads.fill(-1)
	map_bitmap_reverse_next.resize(map_pixels.size())
	map_bitmap_reverse_next.fill(-1)
	for k:int in map_pixels.size():
		var idx:int=map_pixels[k]
		if idx<0 or idx>=map_bitmap_reverse_heads.size():continue
		map_bitmap_reverse_next[k]=map_bitmap_reverse_heads[idx]
		map_bitmap_reverse_heads[idx]=k

func _map_bitmap_delta_pixel(k:int)->bool:
	# Exact same existing palette/feature authority as the full oracle.
	var idx:int=map_pixels[k]
	var tone:int=0 if idx<0 else (2 if sight_now[idx]>0 else (1 if sight_then[idx]>0 else 0))
	var color:Array=RealmMapPalette.color_bytes(idx>=0,tone,realm_map_feature(k)) if map_panel.realm_style else [[16,26,27],[43,52,45],[78,96,66]][tone]
	var at:int=k*3
	var changed:bool=map_bitmap_cache[at]!=color[0] or map_bitmap_cache[at+1]!=color[1] or map_bitmap_cache[at+2]!=color[2]
	if changed:
		map_bitmap_cache[at]=color[0];map_bitmap_cache[at+1]=color[1];map_bitmap_cache[at+2]=color[2]
	return changed

func update_map_bitmap():
	var raster:int=map_panel.raster_size()
	var revision:int=dirty_sight.revision
	map_bitmap_last_full=true
	map_bitmap_last_delta_pixels=0
	map_bitmap_last_upload=false
	if not _map_bitmap_delta_scope():
		map_bitmap_cache.clear();map_bitmap_cache_revision=-1
		map_bitmap_last_upload=true
		map_panel.set_bitmap(Image.create_from_data(raster,raster,false,Image.FORMAT_RGB8,map_bitmap_bytes()))
		return
	# Only an exact consecutive current union delta can use the prior
	# presentation. Reload/resize/repeated external requests take full path.
	if map_bitmap_cache.size()==map_pixels.size()*3 and map_bitmap_cache_realm==map_panel.realm_style and map_bitmap_cache_revision+1==revision and not dirty_sight.changed_indices.is_empty() and map_bitmap_reverse_heads.size()==sight_now.size() and map_bitmap_reverse_next.size()==map_pixels.size() and map_panel.texture_map!=null and map_panel.texture_map.get_size()==Vector2(raster,raster):
		map_bitmap_last_full=false
		for idx:int in dirty_sight.changed_indices:
			var k:int=map_bitmap_reverse_heads[idx]
			while k>=0:
				if _map_bitmap_delta_pixel(k):map_bitmap_last_delta_pixels+=1
				k=map_bitmap_reverse_next[k]
		map_bitmap_cache_revision=revision
		# No sampled RGB change means the existing texture and its exact
		# palette statistics are still current. Marker/camera refresh is
		# independent and retains its existing ordinary update.
		if map_bitmap_last_delta_pixels==0:return
	else:
		map_bitmap_cache=map_bitmap_bytes()
		map_bitmap_cache_revision=revision
		map_bitmap_cache_realm=map_panel.realm_style
	map_bitmap_last_upload=true
	map_panel.set_bitmap(Image.create_from_data(raster,raster,false,Image.FORMAT_RGB8,map_bitmap_cache))

func map_point(p:Vector2i)->Vector2:
	return sim.map.world_position(p,CELL)

func build_map_marks()->Array:
	var items:Array=[]
	var resource_colors:=[Color("#b5ae69"),Color("#91ae76"),Color("#b39b83")]
	# The player already knows their starting resource plots. On unrevealed
	# terrain represent that knowledge on the map, not as floating world models.
	for pile in sim.stock:
		if SatelliteFieldArt.is_field(self,pile.id):
			if SatelliteFieldArt.center_known(self,pile.id) and pile.left>0:items.append({"kind":"stock","id":pile.id,"where":map_point(pile.pos),"tint":resource_colors[pile.kind]})
			continue
		if pile.owner!=seat or pile.source>=0 or seen_stocks.get(pile.id,0)<=0:continue
		items.append({"kind":"stock","id":pile.id,"where":map_point(pile.pos),"tint":resource_colors[pile.kind]})
	for keep in sim.players:
		if seen_keeps.get(keep.seat,false):
			items.append({"kind":"keep","id":keep.seat,"where":map_point(keep.keep),"tint":TEAMS[keep.team],"home":keep.seat==seat})
	for id in seen_flags:
		var owner:int=seen_flags[id]
		items.append({"kind":"flag","id":id,"where":map_point(sim.outposts[id].pos),
			"tint":Color("#d1bf85") if owner<0 else TEAMS[sim.players[owner].team]})
	if map_panel.realm_style:
		for i in sim.sites.size():
			var site:Dictionary=sim.sites[i]
			if site.owner!=seat or site.get("hp",1.)<=0. or not visible_now(site.pos) or not sim._visible(seat,site.pos):continue
			items.append({"kind":"facility","id":i,"role":site.kind,"done":site.done,"where":map_point(site.pos),"tint":TEAMS[sim.players[seat].team]})
	var selected_ids:Array=picked_units() if map_panel.realm_style else []
	for a in sim.r435_exposed_people():
		if a.hp>0 and (sim.allied(seat,a.seat) or visible_now(a.pos)):
			var mark:Dictionary={"kind":"unit","id":a.id,"where":map_point(a.pos),"tint":TEAMS[sim.players[a.seat].team]}
			if map_panel.realm_style and a.seat==seat and a.id in selected_ids and visible_now(a.pos):mark["selected"]=true
			items.append(mark)
	return items

func update_map_marks():
	if staff_overview or not is_instance_valid(map_panel):return
	var rect:=get_viewport().get_visible_rect()
	var coverage:=PackedVector2Array()
	for p in [rect.position,Vector2(rect.end.x,rect.position.y),rect.end,Vector2(rect.position.x,rect.end.y)]:
		var at:=ground_on_screen(p)
		coverage.append(Vector2(at.x,at.z))
	map_panel.update_marks(build_map_marks(),Vector2(focus.x,focus.z),coverage)
	if expanded_map_open():expanded_map.sync(map_panel)

func presented_scores()->Array:
	if staff_overview:return sim.team_flags()
	var counts=[0,0]
	for owner in seen_flags.values():
		if owner>=0:counts[sim.players[owner].team]+=1
	return counts

# A hostile tower's physical structure is authorized only when the complete
# legal occupied footprint is currently seen. Before that, retain a small
# generic center marker, independent of completion/HP; no concealed roof hit.
func enemy_tower_full_sight(index:int)->bool:
	var s:Dictionary=sim.sites[index]
	return sim.site_footprint(s.kind,s.pos).all(func(p):return visible_now(p) and sim._visible(seat,p))

func update_enemy_tower_memory(index:int,show_marker:bool):
	if not enemy_tower_memory.has(index) and show_marker:
		if not is_instance_valid(enemy_tower_marker_layer):return
		var s:Dictionary=sim.sites[index]
		var marker:=TowerMemoryGlyph.new()
		marker.name=("KnownEnemyWoodlotCenter_" if s.kind=="woodlot" else ("KnownEnemyStorehouseCenter_" if s.kind=="storehouse" else "KnownEnemyTowerCenter_"))+str(index)
		# Cache the authorized static center at observation time only.
		marker.anchor=where(s.pos)
		enemy_tower_marker_layer.add_child(marker)
		enemy_tower_memory[index]=marker
	if enemy_tower_memory.has(index):
		var marker:Control=enemy_tower_memory[index]
		marker.visible=show_marker
		if show_marker:marker.place(camera,pixel_scale())

func restrict_enemy_tower(index:int)->bool:
	var s:Dictionary=sim.sites[index]
	if (s.kind!="watchtower" and not (realm_forestry_ui() and s.kind=="woodlot") and not (compact_unified_mechanics_active() and s.kind=="storehouse")) or sim.allied(seat,s.owner):return false
	if staff_overview:
		update_enemy_tower_memory(index,false)
		return false
	if enemy_tower_full_sight(index):
		if s.get("hp",0.0)<=0.0:
			if enemy_tower_memory.has(index):
				enemy_tower_memory[index].hide()
				enemy_tower_memory[index].queue_free()
				enemy_tower_memory.erase(index)
		else:
			update_enemy_tower_memory(index,true)
			update_enemy_tower_memory(index,false)
		return false
	# Do not distinguish hidden completion or destruction. Existence at an
	# actually observed center is the only information newly authorized.
	var center_visible:bool=visible_now(s.pos) and sim._visible(seat,s.pos)
	var known:bool=enemy_tower_memory.has(index) or seen_sites.has(index)
	if known or (center_visible and s.get("hp",0.0)>0.0):
		update_enemy_tower_memory(index,true)
	if facilities.has(index):
		facilities[index].foundation.hide()
		if facilities[index].model!=null:facilities[index].model.hide()
	return true

# Exact child view may retire historical positive-HP actor visuals after
# their faction loses its keep. Default legacy presentation is unchanged.
func actor_view_presentable(_actor:Dictionary)->bool:return true

func realm_actor_lifecycle_enabled()->bool:
	return REALM_ACTOR_LIFECYCLE_READY and not staff_overview and realm_difficulty in ["normal","practice"] and sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"] and sim.map.profile_id=="stronghold" and sim.map.resource_profile=="belt" and sim.map.landscape_profile!="highlands" and sim.map.resource_pattern==0 and (sim.settlement_profile=="classic" or sim.valley_compact_hall_combat_enabled()) and (sim.development_profile=="standard" or compact_unified_mechanics_active())

func retire_realm_actor_view(id:int,death_fx=null):
	# Only visual objects; authoritative actor, orders, cohort and memory remain.
	if units.has(id):
		var old:Node3D=units[id]
		units.erase(id)
		if is_instance_valid(old):
			var visual_death:bool=death_fx!=null and death_fx.admit(self,id,old)
			if not visual_death:
				old.hide()
				if old.get_parent()!=null:old.get_parent().remove_child(old)
				old.queue_free()
		if death_fx!=null and sim.people.has(id) and sim.people[id].hp<=0.:
			selected_group.erase(id)
			if selected==id:selected=-1 if selected_group.is_empty() else selected_group[0]
	# Existing own-only occlusion marker must never linger after death.
	if own_keep_markers.has(id):
		var marker:Label3D=own_keep_markers[id]
		own_keep_markers.erase(id)
		if is_instance_valid(marker):
			marker.hide()
			if marker.get_parent()!=null:marker.get_parent().remove_child(marker)
			marker.queue_free()

func refresh_paid_workcourt():
	if terrain_art==null or not terrain_art.paid_court_enabled:return
	var descriptors:Array=[]
	if not staff_overview:
		for id in facilities:
			if id<0 or id>=sim.sites.size():continue
			var site:Dictionary=sim.sites[id]
			# Exact current center authorization before inspecting current
			# construction/health, then entire true paid mask authorization.
			if not visible_now(site.pos) or not sim._visible(seat,site.pos):continue
			if site.kind not in ["barracks","stable"] or not site.done or site.hp<=0. or site.get("ruined",false):continue
			var model:Node3D=facilities[id].model
			if model==null or not model.is_visible_in_tree() or not model.has_meta("compact_architecture_paid_footprint"):continue
			var cells:Array=sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
			var fully_current:=true
			for c:Vector2i in cells:
				if not visible_now(c) or not sim._visible(seat,c):fully_current=false;break
			if not fully_current:continue
			descriptors.append({"id":id,"kind":site.kind,"cells":cells.duplicate(),"inverse":model.global_transform.affine_inverse()})
	descriptors.sort_custom(func(a,b):return a.id<b.id)
	terrain_art.update_paid_court(descriptors)

# Exact native product mount routes. Preserve prior R102 admission bit for
# bit, and admit only the no-argument ordinary R51 arena using the same
# existing -Z rider/horse source. No Duel, legacy, Web or explicit pilot.
func _native_mounted_product_scope()->bool:
	if OS.has_feature("web") or staff_overview or sim==null or get_script()==null:return false
	var path:String=get_script().resource_path
	if path=="res://frontier_r46_parallel_fronts_view.gd":
		return sim.open_identity=="v102_parallel_fronts_equal_neutral_model_v1" and not sim.r218_identity() and has_method("_lab_scope") and bool(call("_lab_scope"))
	return path=="res://frontier_r51_spacing_view.gd" and OS.get_cmdline_user_args().is_empty() and sim.players.size()==4 and sim.open_identity=="v17_civic_crossroads_timber_model_4p_v1" and has_method("_lab_scope") and bool(call("_lab_scope"))

# Presentation extension point: all existing routes retain this exact
# original troop animation call unless a scoped derived view opts in.
func present_troop(view:Node3D,a:Dictionary,_delta:float)->void:
	# Sample the exact native rider motion decision for the same current
	# frame's authored horse; other view stages can take >100ms.
	var mount_sample:bool=a.kind=="horse" and _native_mounted_product_scope() and a.hp>0.0 and view.visible and visible_now(a.pos)
	Units.update_troop(view,{"wait":a.cool,"r102_mount_frame_sample":mount_sample},view.position)

func native_audio_cycle()->String:
	var cue=NativeFeedbackCues.prepare(self)
	return NativeFeedbackCues.LABELS[cue.cycle(self)] if cue!=null else NativeFeedbackCues.LABELS[0]

func refresh(delta:float):
	if title_active:return
	refresh_sight()
	refresh_order_feedback(delta)
	var r67_motion=R67InfantryMotion.prepare(self)
	var death_fx=NativeInfantryDeath.prepare(self)
	var audio_cues=NativeFeedbackCues.prepare(self)
	# Exact native product routes only. Legacy/explicit Web presentation
	# remains unchanged until its own browser qualification.
	var worker_native_motion:bool=not OS.has_feature("web") and not staff_overview and get_script().resource_path in ["res://frontier_r51_spacing_view.gd","res://frontier_r62_duel_art_view.gd","res://frontier_r46_parallel_fronts_view.gd"] and has_method("_lab_scope") and bool(call("_lab_scope"))
	# R102/R51 native cavalry is authored in -Z, unlike the +Z infantry
	# movement adapter; current visible actors only.
	var mounted_heading:bool=_native_mounted_product_scope()
	var lazy_actors:=realm_actor_lifecycle_enabled()
	# Before materialization or animation, use the exact existing visibility
	# rule. Evaluate sight/ownership first, so no hidden HP/pose drives a new
	# visual decision. Re-entry creates at actual current authorized position.
	for a in sim.people.values():
		# A sheltered actor lives in the original roster, but has no model,
		# hit marker, selection, fog source or casualty/death animation.
		# Retire even if older/lazy visual gate happens to be inactive.
		if not sim.r435_actor_exposed(a.id):
			retire_realm_actor_view(a.id)
			selected_group.erase(a.id)
			if selected==a.id:selected=-1 if selected_group.is_empty() else selected_group[0]
			continue
		if lazy_actors and (not (sim.allied(seat,a.seat) or visible_now(a.pos)) or a.hp<=0.0 or not actor_view_presentable(a)):
			retire_realm_actor_view(a.id,death_fx)
			continue
		var target=where(a.pos)
		# Separate occupants visually; simulation remains on its existing cell.
		if a.pos==sim.players[a.seat].entry:
			var angle=float(a.id%7)*TAU/7.0
			target+=Vector3(cos(angle),0,sin(angle))*0.72
		if not units.has(a.id):
			var team:int=sim.players[a.seat].team
			var look:Node3D=DonorPolearm.build(world,team) if a.kind=="armour" and sim.armory_enabled() else null
			if a.kind=="siege_crew" and sim.siege_enabled():
				var pack=load("res://art/frontier_donor/covered-ram-game.glb") as PackedScene
				if pack!=null:
					look=Node3D.new();look.name="LicensedCastleSiegeGameArt";world.add_child(look)
					var visual=pack.instantiate() as Node3D;visual.scale=Vector3.ONE*.145;look.add_child(visual)
					if NativeRamWheels.scope(self):NativeRamWheels.attach(look,visual)
					Units.add_markers(look,team,1.8)
				else:push_error("Licensed siege visual missing")
			var use_weathered:=compact_weathered_role_active()
			var use_licensed_farmer:bool=REALM_LICENSED_FARMER_READY and a.kind=="worker" and not staff_overview and realm_difficulty in ["normal","practice"] and sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"]
			var restore_archer_lod:bool=PRODUCT_ARCHER_LOD_ENABLED and a.kind=="bow" and compact_unified_city_art_enabled()
			if look==null:look=Units.build("labor" if a.kind=="worker" else a.kind,team,world,"wardens" if team==0 else "riders",use_licensed_farmer,false,use_weathered,use_weathered,restore_archer_lod)
			if look==null:look=sphere(target+Vector3.UP*0.44,Vector3(0.50,0.88,0.50),TEAMS[team])
			if REALM_ACTOR_READABILITY_EXPERIMENT and sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"]:ActorReadability.apply(look,a.kind)
			if use_weathered:SilhouetteArt.apply(look,a.kind,team,true)
			look.position=target
			units[a.id]=look
		var view:Node3D=units[a.id]
		view.visible=a.hp>0.0 and (sim.allied(seat,a.seat) or visible_now(a.pos)) and actor_view_presentable(a)
		var before_roll:Vector3=view.position
		var shift=target-view.position
		var horse_heading:bool=mounted_heading and a.kind=="horse" and a.hp>0.0 and view.has_meta("mount_body") and view.visible and visible_now(a.pos)
		if shift.length_squared()>0.0001 and delta>0.0:
			var heading:float=atan2(shift.x,shift.z)+(PI if horse_heading else 0.)
			view.rotation.y=lerp_angle(view.rotation.y,heading,minf(1.0,delta*13.0))
		view.position=view.position.lerp(target,1.0 if delta<=0.0 else minf(1.0,delta*14.0))
		if a.kind=="siege_crew" and view.visible and visible_now(a.pos):NativeRamWheels.roll(view,before_roll,delta,CELL*2.)
		# Native cooldown is the existing committed lance-pose envelope,
		# not a second hit calculation. During it face only the exact target
		# visible to both model and view; no old targeting yaw or hidden cue.
		if horse_heading and a.mode=="attack" and a.cool>0. and a.pos==a.goal and (a.seat==seat and sim._live(seat) or sim._visible(seat,a.pos)):
			var aim:Variant=R67InfantryMotion.Visibility.current_yaw(self,view,a.attack)
			if aim!=null:
				var mounted_aim:float=float(aim)+PI
				view.rotation.y=lerp_angle(view.rotation.y,mounted_aim,minf(1.,delta*18.)) if delta>0. and a.cool<.9999 else mounted_aim
		var marker=view.get_node_or_null("Selection") as Node3D
		if marker!=null:marker.visible=a.id==selected or a.id in selected_group
		if a.kind=="worker":
			# A canceled gather order can deliberately retain historical work
			# counters. They do not authorize an idle or moving harvest pose.
			# Use the same own, current visible actor/path, never hidden targets.
			var labor_pose:Dictionary={"building_at_site":a.mode in ["build","repair"] and a.cargo==0 and a.pos==a.goal,"repair_at_site":a.mode=="repair" and a.cargo==0 and a.pos==a.goal,"carry":a.cargo,"phase":a.phase,"load":a.work,"kind":sim.stock[a.job].kind if a.mode=="gather" and a.job>=0 else 0}
			# Own living actor itself is an authoritative 8-cell native sight
			# source (base _visible); no per-worker O(population) visibility
			# rescan is needed for its own cell or an adjacent path step.
			if worker_native_motion and a.seat==seat and a.hp>0.0 and sim._live(seat) and view.has_meta("licensed_farmer") and visible_now(a.pos):
				labor_pose["working_at_stock"]=a.mode=="gather" and a.phase=="seek" and a.cargo==0 and a.pos==a.goal and a.work>0.0 and a.job>=0 and a.job<sim.stock.size() and sim.stock[a.job].owner==a.seat and sim.stock[a.job].left>0 and visible_now(sim.stock[a.job].pos)
				# Native simulation advances on 100 ms ticks/cell pace; rendering
				# may see an unchanged pose between two legitimate path steps.
				# Keep authored walk continuity only while the actual next owned
				# path cell is current, adjacent and traversable. No fake move.
				var ordered_motion:bool=false
				if a.mode in ["move","gather","build","repair","depot_build","house_lost_delivery"] and a.pos!=a.goal and a.cursor>=0 and a.cursor<a.path.size():
					var next_cell:Vector2i=a.path[a.cursor]
					ordered_motion=sim.map.distance(next_cell-a.pos)==1 and visible_now(next_cell) and sim._free(next_cell)
				labor_pose["ordered_motion"]=ordered_motion
			Units.update_labor(view,labor_pose,view.position)
		else:
			if r67_motion==null or not r67_motion.present(self,view,a,delta):present_troop(view,a,delta)
	if audio_cues!=null:audio_cues.observe_selection(self)
	for k in sim.players.size():
		var hold:Dictionary=sim.players[k]
		if sim.allied(seat,k) or visible_now(hold.keep):seen_keeps[k]=hold.hp>0.0
		if stronghold_dev:
			var known:=staff_overview or seen_keeps.has(k)
			var alive:=bool(hold.hp>0.0 if staff_overview else seen_keeps.get(k,false))
			var holder:Node3D=keep_views[k]
			holder.visible=known
			holder.get_node("LicensedCompleteCastle").visible=alive
			var curtain:=holder.get_node_or_null(CurtainCompound.NODE_NAME) as MeshInstance3D
			if curtain!=null:curtain.visible=alive
			Precinct.set_alive(holder,alive)
			for label in holder.find_children("*","Label3D",true,false):
				label.text=("%s %d" % ["石衛" if hold.team==0 else "灰原",k+1]) if alive else "主城遺址"
		else:keep_views[k].visible=hold.hp>0.0 if staff_overview else seen_keeps.get(k,false)
	if stronghold_dev:refresh_road_reservation()
	for i in sim.sites.size():
		var s:Dictionary=sim.sites[i]
		if r410_present_wall_site(i):continue
		if restrict_enemy_tower(i):continue
		if s.kind=="woodlot" and not staff_overview and (not visible_now(s.pos) or not sim._visible(seat,s.pos)):
			if selected_facility==i:selected_facility=-1;rally_mode=false
			if facilities.has(i):
				facilities[i].foundation.hide()
				if facilities[i].model!=null:facilities[i].model.hide()
			continue
		if sim.grand_economy() and (s.kind in ["housing","farm","woodlot","siege_workshop","market","watchtower","storehouse"] or sim._combat_hall(s.kind)) and (visible_now(s.pos) or staff_overview or ((s.kind in ["watchtower","storehouse"] or sim._combat_hall(s.kind)) and sim.allied(seat,s.owner))) and s.get("hp",0.0)<=0.0:
			seen_sites.erase(i)
			if selected_facility==i:selected_facility=-1;rally_mode=false
			if facilities.has(i):
				facilities[i].foundation.hide()
				if facilities[i].model!=null:facilities[i].model.hide()
			continue
		if sim.allied(seat,s.owner) or visible_now(s.pos):seen_sites[i]=s.done
		var known:bool=seen_sites.has(i)
		if not known and not staff_overview:
			if facilities.has(i):
				var hidden:Dictionary=facilities[i]
				hidden.foundation.visible=false
				if hidden.model!=null:hidden.model.visible=false
			continue
		if not facilities.has(i):
			var ground:Vector2=sim.foundation_size(s.kind,s.get("legacy_pad",false))
			var foundation:MeshInstance3D
			if sim.production_halls_enabled() and s.kind in ["barracks","stable"]:
				foundation=HallArt.foundation(world,sim.map,sim.site_footprint(s.kind,s.pos))
			elif sim.estate_enabled() and s.kind=="farm":
				foundation=GrandFarmArt.estate_headland(world,sim.map,sim.site_footprint(s.kind,s.pos),.032)
			else:foundation=box(where(s.pos)+Vector3.UP*0.095,Vector3(ground.x,0.19,ground.y),Color("#927955"))
			facilities[i]={"foundation":foundation,"model":null}
		var v:Dictionary=facilities[i]
		var done:bool=s.done if staff_overview else seen_sites[i]
		if enable_construction_stage_art and stronghold_dev and not staff_overview and s.owner==seat and (s.kind in ConstructionArt.KINDS or (s.kind=="storehouse" and compact_unified_mechanics_active())) and sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"] and not done and not v.has("construction"):
			v.construction=ConstructionArt.mount(v.foundation,sim.map,sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false)),s.pos)
		if done and v.model==null:
			if s.kind=="housing":
				# Completion/visibility authority above is unchanged. Same qualified
				# R94 Warden paid-house helper and historical fallback/fit path below.
				if r95_realm_visuals() and sim.players[s.owner].team==0:
					if warden_paid_house_art==null:
						var art_script=load("res://frontier_realm_warden_house_art.gd")
						if art_script!=null:warden_paid_house_art=art_script.new()
					if warden_paid_house_art!=null:v.model=warden_paid_house_art.mount(world,where(s.pos))
					if v.model==null:push_error("R95 Warden paid-house art unavailable; retaining old house")
				if v.model==null:
					v.model=settlement.build(world,where(s.pos),"cottage",sim.players[s.owner].team)
				if v.model==null:push_error("Grand actual cottage missing");v.foundation.hide();continue
				v.model.scale=Vector3.ONE*.78
				if stronghold_dev and not TownArt.fit_house(v.model,sim.players[s.owner].team):push_error("Stronghold actual house body unavailable")
			elif s.kind=="farm":
				v.model=GrandFarmArt.new().build(world,where(s.pos),stronghold_dev,sim.estate_enabled(),sim.map if sim.estate_enabled() else null,sim.site_footprint(s.kind,s.pos) if sim.estate_enabled() else [],sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"])
			elif s.kind=="storehouse" and compact_unified_mechanics_active():
				v.model=StorehouseArt.attach(world,where(s.pos),sim.players[s.owner].team)
				if v.model==null:push_error("Licensed paid storage donor unavailable");continue
			elif s.kind=="watchtower":
				var tower:=Node3D.new();tower.position=where(s.pos);world.add_child(tower)
				if not Lookout.attach(tower,sim.players[s.owner].team):push_error("Watchtower art unavailable");tower.queue_free();continue
				v.model=tower
			elif s.kind=="siege_workshop":
				var holder:=Node3D.new();holder.position=where(s.pos);world.add_child(holder)
				var packed=load("res://art/settlement/siege-workshop.glb") as PackedScene
				if packed==null:push_error("Workshop asset missing");holder.queue_free();continue
				var structure=packed.instantiate() as Node3D;structure.scale=Vector3.ONE*.36;holder.add_child(structure);v.model=holder
			elif s.kind=="market":
				v.model=MarketArt.new().build(world,where(s.pos))
				v.model.name="GrandPaidMarket"
			elif s.kind=="woodlot":
				v.model=GrandWoodlotArt.new().build(world,where(s.pos),flora)
				if v.model==null:push_error("Managed woodland licensed pine missing");v.foundation.hide();continue
			elif sim.production_halls_enabled() and s.kind in ["barracks","stable"]:
				v.model=HallArt.attach(world,where(s.pos),s.kind,sim.players[s.owner].team)
				if v.model==null:push_error("Licensed full production hall unavailable");continue
			else:
				if s.kind in ["barracks","stable"] and compact_refined_architecture_active():
					var hierarchy:bool=PRODUCT_PAID_HALL_HIERARCHY and compact_unified_city_art_enabled() and s.kind=="barracks"
					var roof_detail:bool=PRODUCT_PAID_ROOF_FREQUENCY and compact_unified_city_art_enabled()
					v.model=CompactArchitecture.attach(world,where(s.pos),sim,s,true,hierarchy,roof_detail,PRODUCT_COHERENT_MASONRY and compact_unified_city_art_enabled())
					if hierarchy and v.model==null:
						# Fail closed to the exact existing authentic hall, not a
						# larger paid plot, path reservation or altered model.
						push_warning("Typed production hierarchy held: "+CompactArchitecture.failure)
						v.model=CompactArchitecture.attach(world,where(s.pos),sim,s,true,false,roof_detail,PRODUCT_COHERENT_MASONRY and compact_unified_city_art_enabled())
					if v.model==null:push_warning("V5 authentic architecture held: "+CompactArchitecture.failure)
					if v.model==null:push_warning("V5 authentic architecture held: "+CompactArchitecture.failure)
					if v.model==null:push_warning("V5 authentic architecture held: "+CompactArchitecture.failure)
				if v.model==null:
					v.model=settlement.build(world,where(s.pos),s.kind,sim.players[s.owner].team,true)
					if v.model==null:v.model=v.foundation
					v.model.scale=Vector3.ONE*1.40
					if RoleFinish.ENABLED and stronghold_dev and realm_difficulty=="normal" and (Valley.valid_model(sim) or compact_unified_mechanics_active() or compact_v4_product_match_active() or compact_v3_product_match_active() or ((compact_v2_ui_enabled() or compact_v3_debug_ui_enabled()) and CompactV2Layout.valid_model(sim))) and s.kind in ["barracks","stable"]:
						if not RoleFinish.apply(v.model,s.kind):push_error("Licensed role finish resources unavailable");continue
		var halted:=false
		if s.owner==seat and not s.done:
			var builder:Dictionary=sim.people.get(s.builder,{})
			halted=builder.is_empty() or builder.hp<=0.0
		if sim.production_halls_enabled() and s.kind in ["barracks","stable"]:
			v.foundation.visible=true
			var floor:StandardMaterial3D=v.foundation.material_override
			floor.albedo_color=Color("#b4a88c") if done else (Color("#c28d56") if halted else Color("#aa9477"))
		else:
			v.foundation.material_override=color_mat(Color("#c28d56") if halted else Color("#927955"))
			v.foundation.visible=not done or v.model==v.foundation
		if v.has("construction"):
			ConstructionArt.present(v.foundation,v.construction,not done and enable_construction_stage_art and not staff_overview,halted)
		if v.model!=null and v.model!=v.foundation:v.model.visible=done
		if s.kind=="woodlot" and v.model!=null:
			v.foundation.hide();v.model.visible=true
			GrandWoodlotArt.new().update(v.model,sim.stock[s.timber].left if s.has("timber") else 0)
	refresh_paid_workcourt()
	if stronghold_dev:refresh_stronghold_markers()
	production_marker.visible=false
	if is_instance_valid(hall_selection_marker):hall_selection_marker.hide()
	rally_marker.hide()
	var can_rally:bool=sim.can_edit_rally(seat,selected_facility) and (not sim.grand_economy() or sim.sites[selected_facility].kind in ["barracks","stable"])
	for i in ordinary_build_buttons.size():
		var build_button:Button=ordinary_build_buttons[i]
		build_button.visible=not can_rally
		var kind: String="barracks" if i==0 else "stable"
		build_button.text="取消" if pending==kind else facility_name(kind)
	rally_arm.visible=can_rally
	rally_clear.visible=can_rally
	rally_arm.text="取消" if rally_mode else "集結"
	rally_clear.disabled=not can_rally or not sim.sites[selected_facility].has("rally")
	refresh_deck()
	if is_instance_valid(compact_hall_feedback):compact_hall_feedback.present(self)
	if selected_facility>=0 and not staff_overview and sim.winner<0:
		var site:Dictionary=sim.sites[selected_facility]
		var center:Vector3=where(site.pos)
		var marker_in_sight:bool=visible_now(site.pos)
		for corner in [Vector3(-1.95,0,-1.95),Vector3(1.95,0,-1.95),Vector3(-1.95,0,1.95),Vector3(1.95,0,1.95)]:
			marker_in_sight=marker_in_sight and visible_now(cell_at(center+corner))
		production_marker.position=center+Vector3.UP*0.065
		production_marker.visible=marker_in_sight
		if sim.production_halls_enabled() and site.kind in ["barracks","stable"]:
			production_marker.hide()
			var mask:Array=sim.site_footprint(site.kind,site.pos)
			if hall_selection_key!=selected_facility or not is_instance_valid(hall_selection_marker):
				if is_instance_valid(hall_selection_marker):hall_selection_marker.queue_free()
				hall_selection_marker=Precinct.cell_mesh(world,sim.map,mask,CELL,.062,false,Color("#e5b957"));hall_selection_key=selected_facility
			hall_selection_marker.visible=mask.all(func(c):return visible_now(c) and sim._visible(seat,c))
		if can_rally and site.has("rally") and visible_now(site.rally) and sim._free(site.rally):
			var target:=where(site.rally)
			var whole:=true
			for corner in [Vector3(-.64,0,-.64),Vector3(.64,0,-.64),Vector3(-.64,0,.64),Vector3(.64,0,.64)]:
				whole=whole and visible_now(cell_at(target+corner))
			rally_marker.position=target+Vector3.UP*.085
			rally_marker.visible=whole
	for pile_id in resource_views:
		var pile:Dictionary=sim.stock[pile_id]
		if SatelliteFieldArt.is_field(self,pile_id):
			for piece in resource_views[pile_id]:SatelliteFieldArt.refresh_field(self,pile_id,piece)
			continue
		if pile.source>=0:
			for piece in resource_views[pile_id]:
				piece.visible=pile.left>0 and pile.owner>=0 and (staff_overview or visible_now(pile.pos))
			continue
		if pile.owner==seat or visible_now(pile.pos):seen_stocks[pile_id]=pile.left
		var remaining:int=pile.left if staff_overview else seen_stocks.get(pile_id,0)
		var explored:=sight_then[sim.map.index(pile.pos)]>0
		for piece in resource_views[pile_id]:
			piece.visible=remaining>0 and (staff_overview or explored)
			if piece.has_meta("realm_stock_photo"):
				# Real photographic art only in complete current sight (or authorized staff view).
				# At a fog edge preserve exactly the previously qualified original art.
				var fully_known:bool=piece.visible and sim.map.stock_mask.has(pile.pos)
				if fully_known and not staff_overview:
					for c:Vector2i in sim.map.stock_mask[pile.pos]:
						if not visible_now(c):fully_known=false;break
				piece.get_meta("realm_stock_photo").visible=fully_known
				piece.get_meta("realm_stock_original").visible=not fully_known
				PhotoBerry.present_mature(self,pile,piece,fully_known)
			if piece.has_meta("belt_photo_mesh"):
				# Photo materials have no per-fragment fog sampler. The complete
				# legal physical mask must be in current sight; at any fog edge
				# restore the exact original fog-aware mesh/material and scale.
				var fully_seen:bool=piece.visible and sim.map.stock_mask.has(pile.pos)
				if fully_seen and not staff_overview:
					for c:Vector2i in sim.map.stock_mask[pile.pos]:
						if not visible_now(c):fully_seen=false;break
				var wanted:Mesh=piece.get_meta("belt_photo_mesh") if fully_seen else piece.get_meta("belt_original_mesh")
				if piece.mesh!=wanted:
					piece.mesh=wanted
					piece.material_override=null if fully_seen else piece.get_meta("belt_original_material")
					piece.scale=Vector3.ONE if fully_seen else piece.get_meta("belt_original_scale")
	for i in flags:
		var flag:Dictionary=sim.outposts[i]
		if visible_now(flag.pos):seen_flags[i]=flag.owner
		var known:bool=seen_flags.has(i) or staff_overview
		for piece in flag_pieces[i]:piece.visible=known
		var owner:int=flag.owner if staff_overview else seen_flags.get(i,-1)
		landmarks.set_color(flags[i],Color("#d3bd87") if owner==-1 else TEAMS[sim.players[owner].team])
	landmarks.refresh_native_hd(self)
	if is_instance_valid(depot_marker):
		var own:Dictionary=sim.forward_depot_own_state(seat)
		var show:bool=not own.is_empty() and own.status!="unobserved" and visible_now(sim.outposts[own.flag].pos) and not staff_overview
		depot_marker.visible=show;depot_caption.visible=show
		if show:
			var p:=where(sim.outposts[own.flag].pos);depot_marker.position=p+Vector3.UP*.07;depot_caption.position=p+Vector3.UP*3.4
			depot_caption.text="前線倉" if own.status=="ready" else ("建造中" if own.status=="building" else "停止使用")
	for i in yard_nodes.size():
		yard_nodes[i].visible=not pending.is_empty() and pending not in ["housing","farm","woodlot","siege_workshop","market","watchtower","storehouse","forward_depot","forward_depot_assign"] and i not in sim.players[seat].pledges
		# Unpledged gold brackets never proved a legal building footprint.
		# Remove misleading suggestions in the explicit direct-touch candidate;
		# keep original actual reserved-road hatching and fog.
		if placement_ui_active() and pending in ["barracks","stable"]:yard_nodes[i].hide()
	refresh_expansion_hint()
	var bank=sim.bank(seat)
	refresh_command_prices(bank)
	var scores=sim.team_flags() if sim.winner>=0 else presented_scores()
	var end="" if sim.winner<0 else "  ｜  %s勝出" % ("石衛" if sim.winner==0 else "灰原")
	status_label.text="%d人  糧%d  木%d  鐵%d   旗 %d:%d%s" % [sim.players.size(),bank[0],bank[1],bank[2],scores[0],scores[1],end]
	for i in resource_values.size():
		if fortified_field_hud_active():V7FieldHUD.resource_value(resource_values[i],bank[i])
		else:resource_values[i].text=str(bank[i])
	score_value.text="%d人 旗 %d:%d" % [sim.players.size(),scores[0],scores[1]]
	if is_instance_valid(realm_hud_title):
		var age:int=sim.players[seat].get("age",1)
		realm_hud_title.text="%s %s"%["征服" if compact_doctrine_mechanics_active() else "章程" if sim.charter_enabled() else ("恢復" if realm_difficulty=="recovery" else ("練習" if realm_difficulty=="practice" else "征服")),["I","II","III"][age-1]]
	if grand_controls!=null:grand_controls.refresh()
	refresh_repair_feedback()
	if selected_facility>=0 and sim.sites[selected_facility].kind in ["housing","farm","woodlot","siege_workshop","market","watchtower","storehouse"]:
		hint_label.text="%s %d/%d"%[facility_name(sim.sites[selected_facility].kind),ceili(sim.sites[selected_facility].hp),ceili(sim._building_spec(sim.sites[selected_facility].kind).hp)]
		if sim.sites[selected_facility].kind=="market" and sim.sites[selected_facility].owner==seat and visible_now(sim.sites[selected_facility].pos):hint_label.text=status
		if sim.estate_enabled() and sim.sites[selected_facility].kind=="farm" and sim.sites[selected_facility].owner==seat and visible_now(sim.sites[selected_facility].pos):
			var crop:int=sim.sites[selected_facility].get("crop",-1)
			var count:=0
			for id in sim.players[seat].worker_ids:
				var a:Dictionary=sim.people[id]
				if a.hp>0 and a.mode=="gather" and a.job==crop:count+=1
			hint_label.text+="  耕作%d/2"%count
	else:hint_label.text=status if selected_facility<0 else "%s 隊列 %d/4" % [status,sim.sites[selected_facility].queue.size()]
	var summary:=own_selection_summary()
	if can_rally and not staff_overview:summary="%s 隊列 %d/4" % [facility_name(sim.sites[selected_facility].kind),sim.sites[selected_facility].queue.size()]
	if selection_summary.text!=summary:selection_summary.text=summary
	selection_summary.visible=not summary.is_empty()
	refresh_resource_inspection()
	refresh_realm_card(summary)
	compact_grid_present()
	_r102_reflow()
	if practice_guide!=null:practice_guide.refresh()
	if is_instance_valid(v6_war_council_button):
		if compact_v9_slot_active():V9WarCouncil.refresh(self,v6_war_council_button)
		elif compact_v8_slot_active():V8WarCouncil.refresh(self,v6_war_council_button)
		elif compact_v7_slot_active():V7WarCouncil.refresh(self,v6_war_council_button)
		else:V6WarCouncil.refresh(self,v6_war_council_button)
	if is_instance_valid(tower_fx):tower_fx.advance(delta,func(p):var cell:=cell_at(p);return visible_now(cell) and sim._visible(seat,cell))
	update_map_marks()
	refresh_result()
	R66CommandArtHUD.refresh(self)

func sync_realm_card_hint():
	if not is_instance_valid(realm_card_hint):return
	var compact_order:bool=deck_category=="train" and is_instance_valid(watchtower_button) and watchtower_button.visible
	var full_hint:String=hint_label.text
	var compact_private_military:bool=is_instance_valid(compact_grid_heading) and compact_grid_heading.has_meta("r453_private_military_heading_hidden") and _r452_private_r402_stop_view()!=null
	var display_hint:String=full_hint.replace("｜","\n") if compact_order and full_hint in ["點資源採集｜點地面移動","點敵人攻擊｜點地面移動"] else full_hint
	if compact_private_military:
		# Short two-line display only. The actual full status/tooltip,
		# selected role, HP and underlying command remain unchanged.
		if full_hint=="點敵人攻擊｜點地面移動":display_hint="點地面移動\n點敵軍攻擊"
		elif full_hint.begins_with("已停止 ") and full_hint.ends_with(" 名部隊｜可重新下令。"):
			var parts:PackedStringArray=full_hint.split(" ")
			if parts.size()==3 and String(parts[1]).is_valid_int():display_hint="已停止%s名\n可再下令"%parts[1]
	realm_card_hint.text=display_hint
	realm_card_hint.tooltip_text=full_hint
	_r476_mixed_role_card(full_hint)
	hint_label.hide()

# Exact native standard 4/6 product only; never expose experimental/Web
# roster state. The slot is passive, and existing model/control contexts
# (including repair and training) remain the sole command authority.
func native_muster_enabled()->bool:
	return not OS.has_feature("web") and has_method("_r334_exact_native_product_count") and int(call("_r334_exact_native_product_count")) in [4,6] and sim!=null and sim.open_identity in ["v17_civic_crossroads_timber_model_4p_v1","v102_parallel_fronts_equal_neutral_model_v1"]

func native_muster_mount(context:Control):
	# Build hidden widgets lazily during the first authenticated live refresh
	# (the title-to-battle transition may not be complete during make_ui).
	native_muster_grid=GridContainer.new()
	native_muster_grid.name="NativeSelectionMuster"
	native_muster_grid.columns=3
	native_muster_grid.mouse_filter=Control.MOUSE_FILTER_IGNORE
	native_muster_grid.add_theme_constant_override("h_separation",3)
	native_muster_grid.add_theme_constant_override("v_separation",3)
	context.add_child(native_muster_grid)
	context.move_child(native_muster_grid,realm_card.get_index())
	native_muster_grid.hide()

func native_muster_snapshot()->Dictionary:
	var roles:Dictionary={}
	if not native_muster_enabled() or staff_overview or sim.winner>=0 or selected_facility>=0:return roles
	for id in picked_units():
		var actor:Dictionary=sim._actor(seat,id)
		if actor.is_empty() or not units.has(id) or not units[id].visible:continue
		var kind:String=actor.kind
		if kind not in NATIVE_MUSTER_ROLES or not visible_now(actor.pos) or not sim._visible(seat,actor.pos):continue
		if not roles.has(kind):roles[kind]={"count":0,"hp":0.0,"max":0.0}
		roles[kind].count+=1
		roles[kind].hp+=maxf(0.,float(actor.hp))
		roles[kind].max+=float(30.0 if kind=="worker" else sim.unit_spec(kind).get("hp",0.0))
	return roles

func native_muster_cell(kind:String)->Dictionary:
	if native_muster_cells.has(kind):return native_muster_cells[kind]
	var card:=PanelContainer.new()
	card.name="Muster_"+kind
	card.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var skin:StyleBox=hud_tile("side")
	skin.content_margin_left=2.;skin.content_margin_right=2.;skin.content_margin_top=2.;skin.content_margin_bottom=2.
	card.add_theme_stylebox_override("panel",skin)
	card.custom_minimum_size.x=69.
	native_muster_grid.add_child(card)
	var column:=VBoxContainer.new()
	column.mouse_filter=Control.MOUSE_FILTER_IGNORE
	column.add_theme_constant_override("separation",1)
	card.add_child(column)
	var portrait:=TextureRect.new();portrait.name="RolePortrait"
	portrait.texture=command_portrait(NATIVE_MUSTER_PORTRAITS[kind])
	if kind=="armour" and portrait.texture==null:portrait.texture=load("res://ui/armour.png")
	portrait.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	portrait.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	portrait.custom_minimum_size=Vector2(40.,36.)
	portrait.mouse_filter=Control.MOUSE_FILTER_IGNORE
	column.add_child(portrait)
	var label:=Label.new();label.name="RoleCount"
	locale.label(label);label.add_theme_font_size_override("font_size",16)
	label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;label.mouse_filter=Control.MOUSE_FILTER_IGNORE
	column.add_child(label)
	var health:=ProgressBar.new();health.name="RoleHealth"
	health.show_percentage=false;health.custom_minimum_size.y=4.;health.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var back:=StyleBoxFlat.new();back.bg_color=Color("#17221e")
	var fill:=StyleBoxFlat.new();fill.bg_color=Color("#9fc48a")
	health.add_theme_stylebox_override("background",back);health.add_theme_stylebox_override("fill",fill)
	column.add_child(health)
	var value:=Label.new();value.name="RoleHealthValue"
	locale.label(value);value.add_theme_font_size_override("font_size",13)
	value.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;value.mouse_filter=Control.MOUSE_FILTER_IGNORE
	column.add_child(value)
	var result:Dictionary={"card":card,"count":label,"health":health,"value":value}
	native_muster_cells[kind]=result
	return result

func native_muster_refresh():
	if not is_instance_valid(native_muster_grid):return
	var roles:=native_muster_snapshot()
	if roles.size()<2:return
	# Stable role order even when a casualty removes/reintroduces a role.
	var visible_index:=0
	for kind in NATIVE_MUSTER_ROLES:
		if not roles.has(kind):
			if native_muster_cells.has(kind):native_muster_cells[kind].card.hide()
			continue
		var data:Dictionary=roles[kind]
		var tile:=native_muster_cell(kind)
		if tile.card.get_index()!=visible_index:native_muster_grid.move_child(tile.card,visible_index)
		visible_index+=1
		var name:String={"worker":"村民","spear":"長槍","bow":"弓兵","horse":"騎兵","armour":"重甲","siege_crew":"攻城"}[kind]
		tile.count.text="%s ×%d"%[name,data.count]
		tile.health.max_value=maxf(1.,data.max);tile.health.value=clampf(data.hp,0.,data.max)
		tile.value.text="%d/%d"%[ceili(data.hp),ceili(data.max)]
		tile.card.tooltip_text="%s ×%d｜總生命 %s"%[unit_name(kind),data.count,tile.value.text]
		tile.card.show()
	native_muster_grid.show()
	# Mixed group must not display the first role's portrait with misleading
	# total HP. Retain the original summary, selection hint and repair context.
	realm_card_icon.get_parent().get_parent().hide()

func refresh_realm_card(summary:String):
	if not is_instance_valid(realm_card):return
	if is_instance_valid(realm_card_title) and realm_card_title.has_meta("r476_mixed_health_title"):
		realm_card_title.remove_meta("r476_mixed_health_title");realm_card_title.tooltip_text=""
	hint_label.show()
	realm_card.hide()
	if is_instance_valid(native_muster_grid):native_muster_grid.hide()
	realm_card_icon.get_parent().get_parent().show()
	if staff_overview or sim.winner>=0:return
	realm_card_icon.modulate=Color.WHITE
	if not resource_inspection_info.is_empty():
		var data:Dictionary=resource_inspection_info
		realm_card_icon.texture=command_resource_symbol(data.kind)
		realm_card_icon.modulate=ResourceInspection.COLORS[data.kind]
		realm_card_icon.show()
		realm_card_title.text=("%s %d"%[ResourceInspection.NAMES[data.kind],data.left]) if data.left>=0 else ResourceInspection.NAMES[data.kind]
		realm_card_health.hide();realm_card_value.hide()
		realm_card.show();selection_summary.hide()
		hint_label.text=data.access if data.get("satellite",false) else "採集村民 %d"%data.assigned
		sync_realm_card_hint()
		return
	var foundation:=native_foundation_inspector_snapshot()
	if not foundation.is_empty():
		var foundation_kind:String=foundation.kind
		var foundation_pic:Texture2D=command_portrait("house" if foundation_kind=="housing" else foundation_kind)
		realm_card_icon.texture=foundation_pic;realm_card_icon.visible=foundation_pic!=null
		realm_card_title.text="%s｜工程"%facility_name(foundation_kind)
		# Existing health widget remains a health widget, never present
		# percentage/timer as HP or create a new command control.
		realm_card_health.hide();realm_card_value.hide()
		var detail:String="停工｜待村民"
		if foundation.builder>=0:
			var foundation_phase:String={"delivery":"交貨中","travel":"前往工地","waiting":"待通路","working":"施工中"}.get(foundation.phase,"待命")
			detail="村民 #%d %s"%[foundation.builder,foundation_phase]
		hint_label.text="已付｜餘%d秒\n%s"%[ceili(float(foundation.remaining)),detail]
		realm_card.show();selection_summary.hide();sync_realm_card_hint()
		return
	var title_text:=""
	var icon_key:=""
	var hp:=0.0
	var hp_max:=0.0
	var count:=0
	if selected_facility>=0 and selected_facility<sim.sites.size():
		var site:Dictionary=sim.sites[selected_facility]
		if site.owner!=seat or not visible_now(site.pos) or not sim._visible(seat,site.pos):return
		title_text=facility_name(site.kind)
		icon_key="house" if site.kind=="housing" else site.kind
		hp_max=float(sim._building_spec(site.kind).get("hp",0.0));hp=float(site.get("hp",0.0))
		if hp_max<=0.:title_text+="  %d/4"%site.queue.size()
	else:
		for id in picked_units():
			var actor:Dictionary=sim._actor(seat,id)
			if actor.is_empty() or not units.has(id) or not units[id].visible:continue
			var kind:String=actor.kind
			if count==0:
				icon_key={"worker":"villager","spear":"spearman","bow":"archer","horse":"cavalry","armour":"armour","siege_crew":"siege_crew"}.get(kind,"")
				title_text=unit_name(kind)
			count+=1
			hp+=maxf(0.,float(actor.hp))
			hp_max+=float(30.0 if kind=="worker" else sim.unit_spec(kind).get("hp",0.0))
		if count>1:title_text=summary
	if title_text.is_empty():return
	var pic:Texture2D=command_portrait(icon_key)
	if icon_key=="armour" and pic==null:pic=load("res://ui/armour.png")
	realm_card_icon.texture=pic;realm_card_icon.visible=pic!=null
	realm_card_title.text=title_text
	realm_card_health.visible=hp_max>0.0
	realm_card_value.visible=hp_max>0.0
	realm_card_health.max_value=maxf(hp_max,1.0);realm_card_health.value=clampf(hp,0.,maxf(hp_max,1.0))
	realm_card_value.text="%d/%d"%[ceili(hp),ceili(hp_max)] if hp_max>0.0 else ""
	realm_card.show()
	selection_summary.hide()
	if selected_facility<0 and count>1:native_muster_refresh()
	if selected_facility>=0:
		var site:Dictionary=sim.sites[selected_facility]
		if compact_unified_mechanics_active() and site.kind=="storehouse":
			hint_label.text="選村民，點倉庫維修。" if site.hp<float(CompactV5Model.STOREHOUSE_SPEC.hp) else "資源較近時自動入倉。";sync_realm_card_hint();return
		if compact_fortification_context_active() and site.kind=="watchtower":
			hint_label.text="選村民，點塔維修。" if site.hp<float(MatchModel.WATCHTOWER_SPEC.hp) else "瞭望塔自動攻擊。";sync_realm_card_hint();return
		if realm_forestry_ui() and site.kind=="woodlot":
			var st:Dictionary=sim.woodlot_own_state(seat)
			var count_workers:int=sim.players[seat].worker_ids.filter(func(w):return sim.people[w].hp>0 and sim.people[w].mode=="gather" and sim.people[w].job==site.get("timber",-1)).size()
			realm_card_title.text="林場 %d/32木"%st.remaining if st.done else "林場"
			hint_label.text=("第%d期｜採集%d/1"%[st.generation,count_workers] if st.remaining>0 else "已採完｜補種12秒") if st.done else ("補種中 %d秒"%ceili(st.plant_left) if site.get("replanting",false) else "建造中 %d秒"%ceili(st.plant_left))
		elif _r454_private_production_context() and not rally_mode and pending.is_empty() and site.kind in ["barracks","stable","siege_workshop"]:
			var cap_info:=native_selected_train_capacity()
			if not cap_info.is_empty():
				# Always current actual FIFO state, including the empty
				# queue after a unit really deploys. No historical order
				# text masquerading as active production.
				var queue_head:String="待訓練"
				var fifo:Array[String]=[]
				for item:Dictionary in site.queue:
					fifo.append("%s %s"%[unit_name(item.kind),"%d秒"%ceili(item.left) if item.left>0. else "待出兵"])
				if not fifo.is_empty():queue_head=fifo[0]
				var queue_text:String="隊列%d/4"%cap_info.hall_queue
				if cap_info.hall_queue>=4:queue_text="隊列滿4/4"
				var reserved:String="兵%d/%d"%[cap_info.reserved,cap_info.cap]
				if cap_info.reserved>=cap_info.cap:reserved="兵額滿%d/%d"%[cap_info.reserved,cap_info.cap]
				# Two compact lines inside the original role inspector;
				# maintain actual health/portrait and all original actions.
				hint_label.text="%s\n%s｜%s"%[queue_head,queue_text,reserved]
				sync_realm_card_hint()
				var actual_fifo:String="未有付費單位" if fifo.is_empty() else " → ".join(fifo)
				realm_card_hint.tooltip_text="隊列%d/4；現役%d、已付排隊%d、兵額%d/%d；先後：%s。"%[cap_info.hall_queue,cap_info.alive,cap_info.queued,cap_info.reserved,cap_info.cap,actual_fifo]
				if not cap_info.reason.is_empty():realm_card_hint.tooltip_text+=" "+cap_info.reason
				return
			hint_label.text=status
		elif premium_realm_hud() and site.kind in ["barracks","stable","siege_workshop"] and not site.queue.is_empty():
			var head:Dictionary=site.queue[0]
			hint_label.text="%s %d秒｜隊列 %d/4"%[unit_name(head.kind),ceili(head.left),site.queue.size()] if head.left>0. else "%s｜出兵待空地"%unit_name(head.kind)
			var cap_info:=native_selected_train_capacity()
			if not cap_info.is_empty():hint_label.text+="\n兵額 %d/%d（排隊%d）"%[cap_info.reserved,cap_info.cap,cap_info.queued]
		elif site.kind=="farm" and sim.estate_enabled():
			var crop:int=site.get("crop",-1)
			var workers:int=sim.players[seat].worker_ids.filter(func(w):return sim.people[w].hp>0.0 and sim.people[w].mode=="gather" and sim.people[w].job==crop).size()
			hint_label.text="耕作 %d/2"%workers
		else:
			hint_label.text=status
	elif status.begins_with("已選取") or (status.begins_with("已選 ") and status.ends_with("個單位。")):
		hint_label.text="點資源採集｜點地面移動" if icon_key=="villager" else "點敵人攻擊｜點地面移動"
	if premium_realm_hud() and selected_facility<0 and count==1 and icon_key=="villager":
		for id:int in picked_units():
			var own:Dictionary=sim._actor(seat,id,true)
			if not own.is_empty() and own.mode=="gather" and own.cargo>0 and own.material in [0,1,2]:
				hint_label.text="%s %d｜%s"%[["糧","木","鐵"][own.material],own.cargo,"交貨中" if own.phase=="deliver" else "採集中"]
	if sim.repair_enabled() and selected_facility<0:
		for id:int in picked_units():
			var order:Dictionary=sim.repair_own_state(seat,id)
			if order.is_empty():continue
			var target:Dictionary=sim._repair_target(seat,order.kind,order.target)
			if target.is_empty():continue
			var name:String="主城" if order.kind=="keep" else facility_name(target.data.kind)
			var active_here:bool=sim.people[id].pos==sim.people[id].goal
			var next_fee:=ceili(minf(MatchModel.REPAIR_HP,target.max_hp-target.data.hp)/MatchModel.REPAIR_HP_PER_WOOD)
			if count==1:realm_card_title.text="村民 維修" if active_here else "村民 出發維修"
			var time_left:=ceili(float(order.left)/10.0)
			hint_label.text="%s %d/%d｜%d木"%[name,ceili(target.data.hp),ceili(target.max_hp),next_fee]
			if active_here and count==1:realm_card_title.text+=" %d秒"%time_left
			break
	# Last actual placement result owns the inspector until next real order.
	# Cargo refresh must not erase it. No new width, widget, hitbox or state.
	if placement_ui_active() and selected_facility<0 and count>0 and not placement_ui_feedback.is_empty():
		hint_label.text=placement_ui_feedback.short
		sync_realm_card_hint()
		realm_card_hint.tooltip_text=placement_ui_feedback.detail
		return
	sync_realm_card_hint()


func own_selection_summary()->String:
	if staff_overview or sim.winner>=0 or selected_facility>=0:return ""
	var counts:Dictionary={}
	var count:=0
	var active_cohorts:Array[Dictionary]=[]
	var marching:=false
	for id in picked_units():
		var actor:Dictionary=sim._actor(seat,id)
		if actor.is_empty() or not units.has(id) or not units[id].visible:continue
		var kind:String=actor.kind
		counts[kind]=int(counts.get(kind,0))+1
		var march:Dictionary=actor.get("march",{})
		if actor.mode=="move" and not march.is_empty() and march.valid:
			for earlier in active_cohorts:
				if is_same(earlier,march):marching=true;break
			active_cohorts.append(march)
		count+=1
	if count<1:return ""
	var tags:=PackedStringArray()
	for kind in ["worker","spear","bow","horse","armour","siege_crew"]:
		if counts.has(kind):
			tags.append({"worker":"村","spear":"槍","bow":"弓","horse":"騎","armour":"甲","siege_crew":"攻"}[kind]+str(counts[kind]))
	return ("行軍 " if marching else "已選 ")+" ".join(tags)

func refresh_expansion_hint():
	if pending!=ExpansionHint.KIND or staff_overview or sim.winner>=0:
		expansion_key.clear()
		expansion_marker.visible=false
		return
	var picked:=picked_units()
	# World positions/resources/sight change on simulation ticks. A different
	# selection can arrive between ticks; recompute then as well.
	var key:Array=[sim.ticks,seat,picked.duplicate()]
	if expansion_key!=key:
		expansion_key=key
		expansion_show=expansion_guide.show_for(sim,seat,picked,visible_now)
	expansion_marker.visible=expansion_show

# Default no-op. Only exact external product subclass may opt in before first native camera enters tree.
func prepare_external_battle_camera_before_tree()->void:
	pass
