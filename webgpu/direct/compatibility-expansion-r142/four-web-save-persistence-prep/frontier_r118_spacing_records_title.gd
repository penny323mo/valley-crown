extends "res://frontier_r67_native_immersive_title.gd"
## Explicit new-version records only. Continue button deliberately absent.
const Slot117=preload("res://frontier_r118_four_manual_slot.gd")
var records_button:Button
var records_modal:Control
var records_box:VBoxContainer
var records_body:VBoxContainer
var records_status:Label
var records_close:Button
var r121_last_verify:Dictionary={}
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
func _open_records():
	if is_instance_valid(records_modal) or not is_instance_valid(owner_view) or not owner_view.title_active or owner_view.transition_pending:return
	r121_last_verify.clear()
	records_modal=Control.new();records_modal.name="R118ReadOnlyRecordsModal"
	records_modal.mouse_filter=Control.MOUSE_FILTER_STOP
	add_child(records_modal);records_modal.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var cover:=ColorRect.new();cover.color=Color("#101b16f8");records_modal.add_child(cover)
	cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);cover.mouse_filter=Control.MOUSE_FILTER_IGNORE
	records_box=VBoxContainer.new();records_modal.add_child(records_box)
	var top:=HBoxContainer.new();records_box.add_child(top)
	var heading:=Label.new();locale.label(heading,"title");heading.text="本機存檔紀錄｜暫未開放續玩";heading.size_flags_horizontal=Control.SIZE_EXPAND_FILL;top.add_child(heading)
	records_close=Button.new();records_close.name="R118CloseRecords";locale.button(records_close);records_close.text="返回";records_close.custom_minimum_size=Vector2(108,64);top.add_child(records_close)
	records_close.pressed.connect(_close_records)
	records_status=Label.new();locale.label(records_status);records_status.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;records_status.text="讀取本版本本機存檔…";records_box.add_child(records_status)
	var scroll:=ScrollContainer.new();scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL;records_box.add_child(scroll)
	records_body=VBoxContainer.new();records_body.size_flags_horizontal=Control.SIZE_EXPAND_FILL;scroll.add_child(records_body)
	_layout_records()
	_refresh_records.call_deferred(records_modal.get_instance_id())
func _refresh_records(modal_id:int):
	if not is_instance_valid(records_modal) or records_modal.get_instance_id()!=modal_id:return
	var slots:Dictionary=Slot117.new().list_ids()
	if not slots.ok:records_status.text="未能讀取本機紀錄";return
	if slots.ids.is_empty():records_status.text="暫無本版本存檔。戰局暫停時可手動新增。";return
	records_status.text="共有 %d 個本版本紀錄（最多8個）。點選可核驗，暫不能續玩。"%slots.ids.size()
	for id:String in slots.ids:
		var b:=Button.new();b.name="R118VerifyRecord_"+id
		locale.button(b);b.text="核驗存檔 "+id.substr(0,12)
		b.custom_minimum_size=Vector2(0,maxf(60.,44./float(_safe_logical().px_per_logical)))
		b.size_flags_horizontal=Control.SIZE_EXPAND_FILL;records_body.add_child(b)
		b.pressed.connect(_verify_record.bind(id,b,modal_id))
func _verify_record(id:String,b:Button,modal_id:int):
	if not is_instance_valid(records_modal) or records_modal.get_instance_id()!=modal_id:return
	r121_last_verify.clear()
	b.disabled=true;records_status.text="核驗選取嘅存檔…"
	_finish_verify.call_deferred(id,b,modal_id)
func _finish_verify(id:String,b:Button,modal_id:int):
	if not is_instance_valid(records_modal) or records_modal.get_instance_id()!=modal_id:return
	var result:Dictionary=Slot117.new().read_verified(id)
	if not is_instance_valid(b):return
	b.disabled=false
	r121_last_verify={"actual_verified":result.ok,"visible_prefix":id.substr(0,12),"actual_tick":result.get("tick",-1),"actual_native_read_verified":true,"actual_button_instance":str(b.get_instance_id())}
	if result.ok:
		var seconds:float=float(result.tick)*.1
		b.text="已核驗｜%02d:%02d｜%s"%[floori(seconds/60.),floori(fmod(seconds,60.)),id.substr(0,12)]
		records_status.text="此存檔已通過完整資料核驗；續玩功能仍未開放。"
	else:
		b.text="未能核驗｜"+id.substr(0,12)
		records_status.text="此存檔未通過核驗，未有刪除或改動。"
func _close_records():
	r121_last_verify.clear()
	if is_instance_valid(records_modal):remove_child(records_modal);records_modal.queue_free()
	records_modal=null
