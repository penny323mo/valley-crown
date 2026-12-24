extends "res://frontier_realm_pause.gd"
## Same measured standard control sizes/placement; independent namespace
## and touch confirmation, never uses any legacy save or return callback.
signal confirm_requested(action:String)
var confirmation:Control
var pending_action:=""
var confirmed_button:Button
var cancel_button:Button
var confirm_text:Label
func mount_pocket(parent:Control,locale:RefCounted,skin:StyleBox,exists:bool,high_quality:bool):
	super.mount(parent,locale,skin,true,exists,true,high_quality,false,false,false,false,false,false,false,true)
	save_button.name="SavePocketMatch"
	save_button.text="覆蓋存檔" if exists else "儲存進度"
	var leave:=find_child("ReturnCompactV6Title",true,false) as Button
	if is_instance_valid(leave):leave.name="ReturnPocketTitle"
	confirmation=Control.new();confirmation.name="PocketExplicitConfirmation";add_child(confirmation)
	confirmation.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	confirmation.mouse_filter=Control.MOUSE_FILTER_STOP
	var veil:=ColorRect.new();veil.color=Color("#11181be8");confirmation.add_child(veil)
	veil.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);veil.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var box:=Panel.new();confirmation.add_child(box);box.set_anchors_preset(Control.PRESET_CENTER)
	box.offset_left=-222;box.offset_right=222;box.offset_top=-126;box.offset_bottom=126
	box.add_theme_stylebox_override("panel",skin);box.mouse_filter=Control.MOUSE_FILTER_IGNORE
	confirm_text=Label.new();locale.label(confirm_text);confirm_text.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	confirm_text.vertical_alignment=VERTICAL_ALIGNMENT_CENTER;confirm_text.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	confirm_text.add_theme_font_size_override("font_size",25);box.add_child(confirm_text);confirm_text.position=Vector2(18,18);confirm_text.size=Vector2(408,112)
	cancel_button=Button.new();cancel_button.name="CancelPocketConfirmation";locale.button(cancel_button);cancel_button.text="取消"
	cancel_button.custom_minimum_size=Vector2(196,76);box.add_child(cancel_button);cancel_button.position=Vector2(16,154);cancel_button.size=Vector2(196,76)
	confirmed_button=Button.new();confirmed_button.name="ConfirmPocketAction";locale.button(confirmed_button);confirmed_button.text="確認"
	confirmed_button.custom_minimum_size=Vector2(196,76);box.add_child(confirmed_button);confirmed_button.position=Vector2(232,154);confirmed_button.size=Vector2(196,76)
	cancel_button.pressed.connect(cancel_confirmation)
	confirmed_button.pressed.connect(func():
		var action:=pending_action
		cancel_confirmation()
		if not action.is_empty():confirm_requested.emit(action))
	confirmation.hide()
func ask(action:String,text:String):
	pending_action=action;confirm_text.text=text;confirmation.show()
func cancel_confirmation():
	pending_action=""
	if is_instance_valid(confirmation):confirmation.hide()
func set_paused(paused:bool,background:bool):
	super.set_paused(paused,background)
	if paused and is_instance_valid(mode_label):mode_label.text="大型據點｜手動儲存"
	if not paused:cancel_confirmation()
func show_save_result(ok:bool,has_slot:bool=false):
	mode_label.text="本局進度已儲存" if ok else ("未能儲存，原存檔保留" if has_slot else "未能儲存，請稍後再試")
	if ok:save_button.text="覆蓋存檔"
func show_load_result():
	mode_label.text="已讀取本局存檔"
	save_button.text="覆蓋存檔"
