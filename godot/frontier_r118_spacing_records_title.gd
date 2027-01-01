extends "res://frontier_r67_native_immersive_title.gd"
## Explicit new-version records; optional native Continue only after verified chosen row.
const Slot117=preload("res://frontier_r118_four_manual_slot.gd")
var records_button:Button
var records_modal:Control
var records_box:VBoxContainer
var records_body:VBoxContainer
var records_status:Label
var records_close:Button
var r121_last_verify:Dictionary={}
var r148_continue_button:Button
var r148_selected_button:Button
var r148_selected_id:=""
var r148_selected_sha:=""
var r148_selected_tick:=-1
var r148_verify_busy:=false
var r148_continue_busy:=false

# Native read-only Chronicle. Never scans payloads; a detail panel only
# consumes the existing explicitly selected row's successful read_verified.
var r436_chronicle:PanelContainer
var r436_chart:Control
var r436_info:VBoxContainer
var r436_mode:int=0
var r436_detail:Dictionary={}
func r436_scope(mode:int)->bool:
	return not OS.has_feature("web") and get_script()!=null and get_script().resource_path=="res://frontier_r122_cinematic_direct_title.gd" and mode in [4,6,107] and get("r158_modes")!=null and get("r158_modes").chosen==mode and (r148_feature() if mode==4 else (bool(call("native_six_records_enabled")) if mode==6 else bool(call("native_large_records_enabled"))))
func r436_mount(mode:int):
	r436_chronicle=null;r436_chart=null;r436_info=null;r436_detail.clear();r436_mode=0
	if not r436_scope(mode):return
	r436_mode=mode
	r436_chronicle=PanelContainer.new();r436_chronicle.name="R436VerifiedChronicle"
	r436_chronicle.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var edge:=StyleBoxFlat.new();edge.bg_color=Color("#203429");edge.border_color=Color("#9f8751");edge.set_border_width_all(1);edge.content_margin_left=8.;edge.content_margin_right=8.;edge.content_margin_top=6.;edge.content_margin_bottom=6.
	r436_chronicle.add_theme_stylebox_override("panel",edge)
	records_box.add_child(r436_chronicle)
	# Detail above the existing Continue button and row scroll, not a
	# second action or new navigation step.
	records_box.move_child(r436_chronicle,2)
	var rail:=HBoxContainer.new();rail.mouse_filter=Control.MOUSE_FILTER_IGNORE;rail.add_theme_constant_override("separation",10);r436_chronicle.add_child(rail)
	var source:Control=get("r158_modes").r306_atlas.get(mode)
	if is_instance_valid(source) and source.authored_positions.size()==(4 if mode==4 else 6):
		var chart_area:=VBoxContainer.new();chart_area.mouse_filter=Control.MOUSE_FILTER_IGNORE;rail.add_child(chart_area)
		r436_chart=source.duplicate(Node.DUPLICATE_SCRIPTS) as Control
		r436_chart.name="R436StaticOpeningMap";r436_chart.mouse_filter=Control.MOUSE_FILTER_IGNORE
		r436_chart.seat_count=source.seat_count;r436_chart.hex_shape=source.hex_shape;r436_chart.authored_positions=source.authored_positions.duplicate(true);r436_chart.authored_flags=source.authored_flags.duplicate();r436_chart.chart_detail=true
		r436_chart.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT);r436_chart.custom_minimum_size=Vector2(112,72);r436_chart.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		chart_area.add_child(r436_chart);r436_chart.show()
		var caption:=Label.new();locale.label(caption);caption.text="開局地圖示意";caption.add_theme_font_size_override("font_size",16);caption.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;caption.mouse_filter=Control.MOUSE_FILTER_IGNORE;chart_area.add_child(caption)
	r436_info=VBoxContainer.new();r436_info.mouse_filter=Control.MOUSE_FILTER_IGNORE;r436_info.size_flags_horizontal=Control.SIZE_EXPAND_FILL;rail.add_child(r436_info)
	r436_chronicle.hide()
func r436_clear():
	r436_detail.clear()
	if is_instance_valid(r436_chronicle):r436_chronicle.hide()
	if is_instance_valid(r436_info):
		for child:Node in r436_info.get_children():
			r436_info.remove_child(child);child.queue_free()
func r436_row_label(b:Button,id:String,verified_tick:int=-1,failed:bool=false):
	if r436_mode==0 or not is_instance_valid(r436_chronicle):return
	var index:int=int(b.get_meta("r436_slot_number",0))
	if index<1 or index>8:return
	var state: String="確認失敗" if failed else "尚未確認"
	if verified_tick>=0:
		var seconds:float=float(verified_tick)*.1
		state="已確認 · %02d:%02d"%[floori(seconds/60.),floori(fmod(seconds,60.))]
	b.text="%02d   %s   %s"%[index,state,id.substr(0,12)]
func r436_prepare_row(b:Button,id:String,index:int):
	if r436_mode==0 or not is_instance_valid(r436_chronicle):return
	b.set_meta("r436_slot_number",index);b.tooltip_text=id
	b.alignment=HORIZONTAL_ALIGNMENT_LEFT
	b.add_theme_stylebox_override("normal",_button_style(Color("#26372c"),Color("#86774f")))
	b.add_theme_stylebox_override("hover",_button_style(Color("#394d3a"),Color("#e6c78a")))
	r436_row_label(b,id)
func r436_show_verified(mode:int,result:Dictionary,b:Button,id:String):
	r436_clear()
	if mode!=r436_mode or not r436_scope(mode) or not is_instance_valid(r436_chronicle) or not result.get("ok",false) or not result.get("payload") is Dictionary or result.get("id","")!=id:return
	var model=result.payload.get("model")
	var width:int=257 if mode==4 else (389 if mode==107 else 337)
	var count:int=4 if mode==4 else 6
	if model==null or model.players.size()!=count or model.map.width!=width or model.map.hex!=(count==6) or model.ticks!=result.tick or model.home_food_handoff_seat!=0:return
	var bank:Array=model.bank(0)
	if bank.size()!=3:return
	var seconds:float=float(result.tick)*.1
	var title_copy:String=("%d 對 %d · %d 格"%[count/2,count/2,width])
	var mode_label:=Label.new();locale.label(mode_label,"title");mode_label.text=title_copy;mode_label.add_theme_font_size_override("font_size",24);mode_label.add_theme_color_override("font_color",Color("#f3dfae"));mode_label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;r436_info.add_child(mode_label)
	var time_label:=Label.new();locale.label(time_label);time_label.text="戰局時間 %02d:%02d"%[floori(seconds/60.),floori(fmod(seconds,60.))];time_label.add_theme_font_size_override("font_size",19);r436_info.add_child(time_label)
	var own_label:=Label.new();locale.label(own_label);own_label.text="糧食 %d   木材 %d   鐵礦 %d"%[bank[0],bank[1],bank[2]];own_label.add_theme_font_size_override("font_size",19);own_label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;r436_info.add_child(own_label)
	for child:Node in r436_info.get_children():child.mouse_filter=Control.MOUSE_FILTER_IGNORE
	r436_detail={"mode":mode,"tick":result.tick,"own_bank":bank.duplicate(),"own_seat":0,"slot_prefix":id.substr(0,12),"actual_static_map":is_instance_valid(r436_chart),"actual_map_seats":r436_chart.authored_positions.size() if is_instance_valid(r436_chart) else 0,"actual_map_flags":r436_chart.authored_flags.size() if is_instance_valid(r436_chart) else 0,"actual_no_payload_retained":true}
	r436_row_label(b,id,result.tick)
	r436_chronicle.show()
	_layout_records()
func r436_layout(area:Dictionary):
	if r436_mode==0 or not is_instance_valid(r436_chronicle):return
	var scale:float=maxf(.1,float(area.px_per_logical))
	var target:float=44./scale
	var logical_font:int=ceili(maxf(18.,15./scale))
	if is_instance_valid(records_close):records_close.custom_minimum_size=Vector2(maxf(108.,target),maxf(64.,target))
	var six_continue:Button=records_box.find_child("NativeSixContinueVerifiedRecord",true,false) as Button
	if is_instance_valid(six_continue):six_continue.custom_minimum_size=Vector2(0,maxf(62.,target))
	for b:Node in records_body.get_children():
		if b is Button:
			b.custom_minimum_size=Vector2(0,maxf(60.,target))
			b.add_theme_font_size_override("font_size",logical_font)
	if is_instance_valid(r436_chart):r436_chart.custom_minimum_size=Vector2(maxf(112.,target*1.4),maxf(72.,target))
	if is_instance_valid(r436_info):
		for i:int in r436_info.get_child_count():
			var row:Label=r436_info.get_child(i)
			row.add_theme_font_size_override("font_size",ceili(maxf(24. if i==0 else 19.,17./scale if i==0 else 15./scale)))

func r148_feature()->bool:
	return is_instance_valid(owner_view) and owner_view.has_method("r148_continue_enabled") and owner_view.r148_continue_enabled()

func _r148_clear_selection():
	if is_instance_valid(r148_selected_button) and not r148_selected_id.is_empty():
		r148_selected_button.text="核驗存檔 "+r148_selected_id.substr(0,12)
		r436_row_label(r148_selected_button,r148_selected_id)
	r436_clear()
	r148_selected_button=null
	r148_selected_id="";r148_selected_sha="";r148_selected_tick=-1
	if is_instance_valid(r148_continue_button):
		r148_continue_button.disabled=true
		r148_continue_button.text="先選擇存檔核驗"

func _r148_rows_disabled(disabled:bool):
	if not is_instance_valid(records_body):return
	for child:Node in records_body.get_children():
		if child is Button:child.disabled=disabled

func r148_selection_matches(id:String,sha:String,tick:int,modal_id:int,button_id:int,loading:bool)->bool:
	if not r148_feature() or r148_verify_busy or r148_continue_busy!=loading:return false
	if not is_instance_valid(records_modal) or not records_modal.is_visible_in_tree() or records_modal.get_instance_id()!=modal_id:return false
	if not is_instance_valid(records_continue_control()) or not r148_continue_button.is_visible_in_tree() or r148_continue_button.disabled!=loading or r148_continue_button.pressed.get_connections().size()!=1:return false
	if not is_instance_valid(r148_selected_button) or r148_selected_button.get_parent()!=records_body or r148_selected_button.get_instance_id()!=button_id:return false
	return id==r148_selected_id and sha==r148_selected_sha and tick==r148_selected_tick and tick>=0 and Slot117.new().valid_id(id) and sha.length()==64 and r121_last_verify.get("actual_verified",false) and r121_last_verify.get("actual_tick",-1)==tick and r121_last_verify.get("actual_button_instance","")==str(button_id)

func records_continue_control()->Button:return r148_continue_button

func r148_set_loading():
	r148_continue_busy=true
	r148_continue_button.disabled=true
	r148_continue_button.text="正在恢復戰局…"
	title_new.disabled=true;records_button.disabled=true;records_close.disabled=true
	_r148_rows_disabled(true)
	records_status.text="正在核對並恢復四人戰局；恢復後仍會暫停，原存檔不會被改動。"

func r148_restore_rejected():
	r148_continue_busy=false;r148_verify_busy=false
	_r148_clear_selection()
	r121_last_verify.clear()
	title_new.disabled=false;records_button.disabled=false
	if is_instance_valid(records_close):records_close.disabled=false
	_r148_rows_disabled(false)
	if is_instance_valid(records_status):records_status.text="未能恢復戰局，存檔未改動。請重新核驗存檔。"

func _r148_continue_selected():
	if not is_instance_valid(records_modal) or not is_instance_valid(r148_selected_button):return
	var modal_id:int=records_modal.get_instance_id()
	var button_id:int=r148_selected_button.get_instance_id()
	if not r148_selection_matches(r148_selected_id,r148_selected_sha,r148_selected_tick,modal_id,button_id,false):return
	if not owner_view.r148_request_continue(self,r148_selected_id,r148_selected_sha,r148_selected_tick,modal_id,button_id):
		r148_restore_rejected()

func _make_controls():
	super._make_controls()
	records_button=Button.new();records_button.name="R118SavedRecords"
	locale.button(records_button);records_button.text="存檔紀錄"
	records_button.add_theme_stylebox_override("normal",_button_style(Color("#26372c"),Color("#ae9766")))
	records_button.add_theme_stylebox_override("hover",_button_style(Color("#394d3a"),Color("#e6c78a")))
	add_child(records_button)
	records_button.pressed.connect(_open_records)
func _layout():
	super._layout()
	if not is_instance_valid(records_button) or not is_instance_valid(title_new):return
	var area:=_safe_logical()
	var gap:float=maxf(6.,8./float(area.px_per_logical))
	var minimum:float=44./float(area.px_per_logical)
	var width:float=title_new.size.x
	var rhs:float=maxf(minimum,width*.42)
	if width-rhs-gap<minimum:
		records_button.hide();return
	var x:float=title_new.position.x;var y:float=title_new.position.y;var h:float=title_new.size.y
	_place(title_new,x,y,width-rhs-gap,h)
	_place(records_button,x+width-rhs,y,rhs,h)
	_font(records_button,clampf(float(title_new.get_theme_font_size("font_size"))*.88,16.,30.))
	records_button.show()
	if is_instance_valid(records_modal):_layout_records()
func _layout_records():
	var area:Dictionary=_safe_logical()
	var safe:Rect2=area.rect
	records_box.position=safe.position+Vector2(12,12)
	records_box.size=Vector2(maxf(100.,safe.size.x-24),maxf(100.,safe.size.y-24))
	if is_instance_valid(r148_continue_button):r148_continue_button.custom_minimum_size=Vector2(0,maxf(62.,44./float(area.px_per_logical)))
	r436_layout(area)
func _open_records():
	if is_instance_valid(records_modal) or not is_instance_valid(owner_view) or not owner_view.title_active or owner_view.transition_pending:return
	r121_last_verify.clear()
	r148_verify_busy=false;r148_continue_busy=false
	_r148_clear_selection()
	records_modal=Control.new();records_modal.name="R118ReadOnlyRecordsModal"
	records_modal.mouse_filter=Control.MOUSE_FILTER_STOP
	add_child(records_modal);records_modal.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var cover:=ColorRect.new();cover.color=Color("#101b16f8");records_modal.add_child(cover)
	cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);cover.mouse_filter=Control.MOUSE_FILTER_IGNORE
	records_box=VBoxContainer.new();records_modal.add_child(records_box)
	var top:=HBoxContainer.new();records_box.add_child(top)
	var heading:=Label.new();locale.label(heading,"title");heading.text="四人本機存檔" if r148_feature() else "四人本機存檔｜暫未開放續玩";heading.size_flags_horizontal=Control.SIZE_EXPAND_FILL;top.add_child(heading)
	records_close=Button.new();records_close.name="R118CloseRecords";locale.button(records_close);records_close.text="返回";records_close.custom_minimum_size=Vector2(108,64);top.add_child(records_close)
	records_close.pressed.connect(_close_records)
	records_status=Label.new();locale.label(records_status);records_status.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;records_status.text="讀取本版本四人本機存檔…";records_box.add_child(records_status)
	if r148_feature():
		r148_continue_button=Button.new();r148_continue_button.name="R148ContinueVerifiedRecord"
		locale.button(r148_continue_button);r148_continue_button.text="先選擇存檔核驗"
		r148_continue_button.custom_minimum_size=Vector2(0,maxf(62.,44./float(_safe_logical().px_per_logical)))
		r148_continue_button.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		r148_continue_button.add_theme_color_override("font_color",Color("#132016"))
		r148_continue_button.add_theme_color_override("font_hover_color",Color("#132016"))
		r148_continue_button.add_theme_color_override("font_pressed_color",Color("#f8e4b7"))
		r148_continue_button.add_theme_color_override("font_disabled_color",Color("#c0c2b3"))
		r148_continue_button.add_theme_stylebox_override("normal",_button_style(Color("#d9b86f"),Color("#f0d696")))
		r148_continue_button.add_theme_stylebox_override("hover",_button_style(Color("#edce8a"),Color("#ffe9b1")))
		r148_continue_button.add_theme_stylebox_override("pressed",_button_style(Color("#715a34"),Color("#ebce8f")))
		r148_continue_button.add_theme_stylebox_override("disabled",_button_style(Color("#26372c"),Color("#6e795e")))
		r148_continue_button.disabled=true
		records_box.add_child(r148_continue_button)
		r148_continue_button.pressed.connect(_r148_continue_selected)
	var scroll:=ScrollContainer.new();scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL;records_box.add_child(scroll)
	records_body=VBoxContainer.new();records_body.size_flags_horizontal=Control.SIZE_EXPAND_FILL;scroll.add_child(records_body)
	r436_mount(4)
	_layout_records()
	_refresh_records.call_deferred(records_modal.get_instance_id())
func _refresh_records(modal_id:int):
	if not is_instance_valid(records_modal) or records_modal.get_instance_id()!=modal_id:return
	var slots:Dictionary=Slot117.new().list_ids()
	if not slots.ok:records_status.text="未能讀取四人本機紀錄。未有修改任何存檔。";return
	if slots.ids.is_empty():
		records_status.text="暫無本版本四人存檔。進入四人戰局後，暫停時可手動新增。"
		if is_instance_valid(r148_continue_button):r148_continue_button.text="暫無四人存檔"
		return
	records_status.text=("共有 %d 個四人本機紀錄（最多8個）。核驗後可恢復，恢復時戰局仍暫停。"%slots.ids.size()) if r148_feature() else ("共有 %d 個四人本機紀錄（最多8個）。點選可核驗，暫不能續玩。"%slots.ids.size())
	var index:int=0
	for id:String in slots.ids:
		index+=1
		var b:=Button.new();b.name="R118VerifyRecord_"+id
		locale.button(b);b.text="核驗存檔 "+id.substr(0,12)
		b.custom_minimum_size=Vector2(0,maxf(60.,44./float(_safe_logical().px_per_logical)))
		b.size_flags_horizontal=Control.SIZE_EXPAND_FILL;records_body.add_child(b)
		r436_prepare_row(b,id,index)
		b.pressed.connect(_verify_record.bind(id,b,modal_id))
	if r436_mode==4 and is_instance_valid(r436_chronicle):
		records_status.text="共有 %d 個存檔 · 選擇存檔確認"%slots.ids.size()
		_layout_records()
func _verify_record(id:String,b:Button,modal_id:int):
	if not is_instance_valid(records_modal) or records_modal.get_instance_id()!=modal_id:return
	if r148_feature():
		if r148_verify_busy or r148_continue_busy:return
		_r148_clear_selection();r148_verify_busy=true
		_r148_rows_disabled(true)
	r121_last_verify.clear()
	b.disabled=true;records_status.text="核驗選取嘅存檔…"
	_finish_verify.call_deferred(id,b,modal_id)
func _finish_verify(id:String,b:Button,modal_id:int):
	if not is_instance_valid(records_modal) or records_modal.get_instance_id()!=modal_id:return
	var result:Dictionary=Slot117.new().read_verified(id)
	if not is_instance_valid(b):return
	b.disabled=false
	if r148_feature():
		r148_verify_busy=false;_r148_rows_disabled(false)
	r121_last_verify={"actual_verified":result.ok,"visible_prefix":id.substr(0,12),"actual_tick":result.get("tick",-1),"actual_native_read_verified":true,"actual_button_instance":str(b.get_instance_id())}
	if result.ok:
		var seconds:float=float(result.tick)*.1
		b.text="已核驗｜%02d:%02d｜%s"%[floori(seconds/60.),floori(fmod(seconds,60.)),id.substr(0,12)]
		if r148_feature() and is_instance_valid(r148_continue_button):
			r148_selected_button=b;r148_selected_id=id;r148_selected_sha=result.sha256;r148_selected_tick=result.tick
			r148_continue_button.text="繼續已核驗戰局";r148_continue_button.disabled=false
			r436_show_verified(4,result,b,id)
			if not r436_detail.is_empty():r148_continue_button.text="繼續已確認戰局"
			records_status.text="已確認 · 恢復後仍然暫停" if not r436_detail.is_empty() else "已核驗此四人存檔。撳繼續後會先恢復至暫停畫面，再撳繼續才會開始計時。"
		else:records_status.text="此存檔已通過完整資料核驗；續玩功能仍未開放。"
	else:
		b.text="未能核驗｜"+id.substr(0,12)
		r436_row_label(b,id,-1,true)
		records_status.text="此存檔未通過核驗，未有刪除或改動。"
func _close_records():
	if r148_continue_busy:return
	r148_verify_busy=false;_r148_clear_selection();r148_continue_button=null
	r121_last_verify.clear()
	if is_instance_valid(records_modal):remove_child(records_modal);records_modal.queue_free()
	records_modal=null
