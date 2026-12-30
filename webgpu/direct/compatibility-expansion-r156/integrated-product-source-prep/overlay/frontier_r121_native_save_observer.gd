extends RefCounted
## Current native save UI observation only. No storage reads, model changes,
## commands, input injection, slot IDs/digests or private saved payload.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Records=preload("res://frontier_r118_spacing_records_title.gd")
const Cinematic=preload("res://frontier_r122_cinematic_direct_title.gd")
const Pause=preload("res://frontier_r118_spacing_manual_pause.gd")
func _row(v,b:Button,role:String,label_text:bool=false)->Dictionary:
	if not is_instance_valid(b) or not b.is_inside_tree() or not b.is_visible_in_tree():return {}
	var rect:Rect2=b.get_global_rect()
	var clip:Rect2=v.r97_art_control_clip(b)
	if not clip.has_area():return {}
	var result={"role":role,"instance":str(b.get_instance_id()),"enabled":not b.disabled,"rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"clip":[clip.position.x,clip.position.y,clip.size.x,clip.size.y],"actual_pressed_connections":b.pressed.get_connections().size()}
	if label_text:result["actual_visible_text"]=b.text
	return result
func snapshot(v)->Dictionary:
	var out:Dictionary={"schema":"vc-r121-four-native-save-readonly/1","native_observation_only":true,"continue_enabled":false,"actual_title":false,"actual_active":false,"actual_paused":false,"actual_modal":false,"controls":{},"record_rows":[],"actual_verified_record":{}}
	if not Scope.scene(v) or v.transition_pending or v.lab_new_pending:return out
	out.continue_enabled=v.r148_continue_enabled()
	if out.continue_enabled:out.actual_continue_available=false
	if v.title_active and is_instance_valid(v.r118_title_records):
		var t=v.r118_title_records.get_parent()
		if not is_instance_valid(t) or t.get_script()!=Cinematic or not t is Records or t.owner_view!=v or t.records_button!=v.r118_title_records:return out
		out.actual_title=true
		if not is_instance_valid(t.records_modal):
			out.controls["new"]=_row(v,v.title_new,"new")
			out.controls["records"]=_row(v,t.records_button,"records")
		if is_instance_valid(t.records_modal) and t.records_modal.is_visible_in_tree():
			out.actual_modal=true
			out.controls["close_records"]=_row(v,t.records_close,"close_records")
			out.actual_records_status=t.records_status.text
			if is_instance_valid(t.records_body):
				for b:Node in t.records_body.get_children():
					if b is Button and String(b.name).begins_with("R118VerifyRecord_"):
						var row:=_row(v,b,"verify_record",true)
						if row.is_empty():continue
						# Only the same truncated prefix visible on the actual native button.
						row["visible_prefix"]=String(b.name).trim_prefix("R118VerifyRecord_").substr(0,12)
						out.record_rows.append(row)
			out.actual_verified_record=t.r121_last_verify.duplicate(true)
			if out.continue_enabled:
				var row:=_row(v,t.records_continue_control(),"continue_verified")
				out.controls["continue_verified"]=row
				out.actual_continue_available=not row.is_empty() and row.enabled and not t.r148_verify_busy and not t.r148_continue_busy and t.r121_last_verify.get("actual_verified",false)
				out.actual_continue_busy=t.r148_continue_busy
		return out
	if not Scope.active_view(v) or not v.pause_ui is Pause:return out
	out.actual_active=true
	out.actual_paused=v.match_paused
	out.actual_model_instance=str(v.sim.get_instance_id())
	out.actual_tick=v.sim.ticks
	var p=v.pause_ui
	if not v.match_paused:
		out.controls["pause"]=_row(v,p.open_button,"pause")
	elif not is_instance_valid(p.confirmation) or not p.confirmation.is_visible_in_tree():
		out.controls["manual_save"]=_row(v,p.manual_button,"manual_save")
		out.controls["resume"]=_row(v,p.resume_button,"resume")
		out.controls["return_title"]=_row(v,p.leave_button,"return_title")
	if is_instance_valid(p.confirmation) and p.confirmation.is_visible_in_tree():
		out.actual_return_confirmation=p.pending_action=="title"
		out.controls["confirm_title"]=_row(v,p.confirmed_button,"confirm_title")
	out.actual_save_busy=v.save_busy
	out.actual_last_ok=v.r118_last_manual.get("ok",false)
	out.actual_last_tick=v.r118_last_manual.get("tick",-1)
	out.actual_error=v.r118_last_manual.get("error","")
	out.actual_legacy_save_present=is_instance_valid(p.save_button)
	return out
