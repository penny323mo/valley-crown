extends RefCounted
## Uses the actual shared native title's modal shell. Never reads old four,
## old Timber or Web records. Only exact selected native Six can request
## the router's distinct verified continuation.
const Slot=preload("res://frontier_native_six_manual_slot.gd")
const View=preload("res://frontier_native_six_view_checkpoint.gd")
var host:WeakRef
var active:=false
var busy:=false
var selected:Button
var selected_id:=""
var selected_sha:=""
var selected_tick:=-1
var continue_button:Button
var rows:Dictionary={}
var verify_ok:=false
var _large_profile:=false
var _practice_profile:=false
func _init(large_profile:bool=false,practice_profile:bool=false):
	_large_profile=large_profile
	_practice_profile=practice_profile
func _enabled()->bool:return View.new(_large_profile,_practice_profile)._native_enabled()
func _allowed(t)->bool:return t.native_practice_records_enabled() if _practice_profile else (t.native_large_records_enabled() if _large_profile else t.native_six_records_enabled())
func _word(text:String)->String:return text.replace("六人","練習六人") if _practice_profile else (text.replace("六人","大型六人") if _large_profile else text)
func _title():return host.get_ref() if host!=null else null
func clear_choice():
	if is_instance_valid(selected) and not selected_id.is_empty():
		selected.text="核驗存檔 "+selected_id.substr(0,12)
		var t=_title()
		if is_instance_valid(t):t.r436_row_label(selected,selected_id)
	var title=_title()
	if is_instance_valid(title):title.r436_clear()
	selected=null;selected_id="";selected_sha="";selected_tick=-1;verify_ok=false
	if is_instance_valid(continue_button):continue_button.disabled=true;continue_button.text=_word("先選擇六人存檔核驗")
func _rows_disabled(value:bool):
	for b:Button in rows.values():
		if is_instance_valid(b):b.disabled=value
func open(t):
	if not _enabled() or active or not is_instance_valid(t) or is_instance_valid(t.records_modal) or not _allowed(t) or not t.owner_view.title_active or t.owner_view.transition_pending:return
	host=weakref(t);active=true;busy=false;rows.clear();clear_choice()
	t.records_modal=Control.new();t.records_modal.name="R118ReadOnlyRecordsModal"
	t.records_modal.mouse_filter=Control.MOUSE_FILTER_STOP
	t.add_child(t.records_modal);t.records_modal.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var cover:=ColorRect.new();cover.color=Color("#101b16f8");t.records_modal.add_child(cover)
	cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);cover.mouse_filter=Control.MOUSE_FILTER_IGNORE
	t.records_box=VBoxContainer.new();t.records_modal.add_child(t.records_box)
	var top:=HBoxContainer.new();t.records_box.add_child(top)
	var heading:=Label.new();t.locale.label(heading,"title");heading.text=_word("六人本機存檔");heading.size_flags_horizontal=Control.SIZE_EXPAND_FILL;top.add_child(heading)
	t.records_close=Button.new();t.records_close.name="NativeSixCloseRecords";t.locale.button(t.records_close);t.records_close.text="返回";t.records_close.custom_minimum_size=Vector2(108,64);top.add_child(t.records_close)
	t.records_close.pressed.connect(close)
	t.records_status=Label.new();t.locale.label(t.records_status);t.records_status.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;t.records_status.text=_word("讀取六人本機存檔…");t.records_box.add_child(t.records_status)
	continue_button=Button.new();continue_button.name="NativeSixContinueVerifiedRecord";t.locale.button(continue_button)
	continue_button.text=_word("先選擇六人存檔核驗");continue_button.disabled=true
	continue_button.custom_minimum_size=Vector2(0,maxf(62.,44./float(t._safe_logical().px_per_logical)));continue_button.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	t.records_box.add_child(continue_button);continue_button.pressed.connect(_request_continue)
	var scroll:=ScrollContainer.new();scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL;t.records_box.add_child(scroll);t.records_body=VBoxContainer.new();t.records_body.size_flags_horizontal=Control.SIZE_EXPAND_FILL;scroll.add_child(t.records_body)
	if not _practice_profile:t.r436_mount(107 if _large_profile else 6)
	else:t.r436_mount(108)
	if t.r436_mode!=0:
		continue_button.text="先選擇存檔確認"
		continue_button.add_theme_color_override("font_color",Color("#132016"))
		continue_button.add_theme_stylebox_override("normal",t._button_style(Color("#d9b86f"),Color("#f0d696")))
		continue_button.add_theme_stylebox_override("disabled",t._button_style(Color("#26372c"),Color("#6e795e")))
	t._layout_records()
	_refresh.call_deferred(t.records_modal.get_instance_id())
func _current(modal_id:int)->bool:
	var t=_title()
	return active and _enabled() and is_instance_valid(t) and _allowed(t) and is_instance_valid(t.records_modal) and t.records_modal.get_instance_id()==modal_id and t.records_modal.is_visible_in_tree() and is_instance_valid(t.owner_view) and t.owner_view.title_active and not t.owner_view.transition_pending and t.owner_view.lab_menu.is_ancestor_of(t)
func _refresh(modal_id:int):
	if not _current(modal_id):return
	var t=_title()
	var ids:Dictionary=Slot.new(_large_profile,_practice_profile).list_ids()
	if not ids.ok:t.records_status.text=_word("未能讀取六人本機紀錄。存檔未有改動。");return
	if ids.ids.is_empty():t.records_status.text=_word("暫無六人存檔。進入六人戰局後，暫停時可手動新增。");continue_button.text=_word("暫無六人存檔");return
	t.records_status.text=_word("共有 %d 個六人本機紀錄（最多8個），核驗後可續玩。")%ids.ids.size()
	var index:int=0
	for id:String in ids.ids:
		index+=1
		var b:=Button.new();b.name="NativeSixVerifyRecord_"+id;t.locale.button(b);b.text="核驗存檔 "+id.substr(0,12);b.custom_minimum_size=Vector2(0,maxf(60.,44./float(t._safe_logical().px_per_logical)));b.size_flags_horizontal=Control.SIZE_EXPAND_FILL;t.records_body.add_child(b)
		t.r436_prepare_row(b,id,index)
		rows[id]=b;b.pressed.connect(_verify.bind(id,b,modal_id))
	if t.r436_mode!=0:
		t.records_status.text="共有 %d 個存檔 · 選擇存檔確認"%ids.ids.size()
		t._layout_records()
func _verify(id:String,b:Button,modal_id:int):
	if busy or not _current(modal_id) or not rows.has(id) or rows[id]!=b:return
	clear_choice();busy=true;_rows_disabled(true)
	_title().records_status.text=_word("核驗六人存檔…")
	_finish_verify.call_deferred(id,b,modal_id)
func _finish_verify(id:String,b:Button,modal_id:int):
	if not _current(modal_id):return
	var t=_title()
	var result:Dictionary=Slot.new(_large_profile,_practice_profile).read_verified(id)
	busy=false;_rows_disabled(false)
	if not is_instance_valid(b):return
	if result.ok:
		selected=b;selected_id=id;selected_sha=result.sha256;selected_tick=result.tick;verify_ok=true
		var seconds:float=float(result.tick)*.1
		b.text="已核驗｜%02d:%02d｜%s"%[floori(seconds/60.),floori(fmod(seconds,60.)),id.substr(0,12)]
		continue_button.disabled=false;continue_button.text=_word("繼續已核驗六人戰局")
		t.records_status.text="存檔已核驗。撳繼續後先恢復至暫停，再撳繼續才開始計時。"
		if not _practice_profile:
			t.r436_show_verified(107 if _large_profile else 6,result,b,id)
			if not t.r436_detail.is_empty():continue_button.text="繼續已確認戰局";t.records_status.text="已確認 · 恢復後仍然暫停"
	else:
		t.r436_row_label(b,id,-1,true)
		t.records_status.text=_word("未能核驗此六人存檔。未有修改或刪除。")
func selection_matches(id:String,sha:String,tick:int,modal_id:int,button_id:int,loading:bool)->bool:
	var t=_title()
	return _current(modal_id) and busy==loading and verify_ok and is_instance_valid(continue_button) and continue_button.disabled==loading and continue_button.pressed.get_connections().size()==1 and is_instance_valid(selected) and selected.get_parent()==t.records_body and selected.get_instance_id()==button_id and rows.get(id)==selected and id==selected_id and sha==selected_sha and sha.length()==64 and tick==selected_tick and tick>=0 and Slot.new(_large_profile,_practice_profile).valid_id(id)
func set_loading():
	busy=true;continue_button.disabled=true;continue_button.text=_word("正在恢復六人戰局…");_rows_disabled(true)
	var t=_title();t.title_new.disabled=true;t.records_button.disabled=true;t.records_close.disabled=true
	t.records_status.text=_word("重新核驗並恢復六人戰局；恢復後仍暫停。存檔未改動。")
func restore_rejected():
	busy=false;clear_choice();_rows_disabled(false)
	var t=_title()
	if is_instance_valid(t):
		t.title_new.disabled=false;t.records_button.disabled=false;t.records_close.disabled=false;t.records_status.text=_word("未能恢復六人戰局，存檔未改動。請重新核驗。")
func _request_continue():
	var t=_title()
	if not is_instance_valid(t) or not is_instance_valid(t.records_modal) or not is_instance_valid(selected):return
	var modal_id:int=t.records_modal.get_instance_id();var bid:int=selected.get_instance_id()
	if not selection_matches(selected_id,selected_sha,selected_tick,modal_id,bid,false):return
	var router:Node=t.get_node_or_null("/root/R121NativeMatchRouter")
	if router==null or not router.request_six_resume(t.owner_view,t,selected_id,selected_sha,selected_tick,modal_id,bid,_large_profile,_practice_profile):restore_rejected()
func close():
	if busy:return
	var t=_title()
	if is_instance_valid(t) and is_instance_valid(t.records_modal):
		t.r436_clear()
		t.remove_child(t.records_modal);t.records_modal.queue_free();t.records_modal=null
	active=false;rows.clear();selected=null;continue_button=null;verify_ok=false
