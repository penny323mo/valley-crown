"""Pure exact R37 native view transform for an isolated R38 Web export."""
import hashlib

BASE = "c847d214bc5ffeea42bf18066e8bcc21dd938a06a6331fda139d3cef598d530a"

def patch(source: str) -> str:
    if hashlib.sha256(source.encode()).hexdigest()!=BASE:
        raise ValueError("Unexpected R37 private native view source")
    def once(a,b):
        nonlocal source
        if source.count(a)!=1: raise ValueError(a)
        source=source.replace(a,b,1)
    once("var title_continue:Button\n", """var title_continue:Button
var title_row:BoxContainer
var title_note:Label
var title_heading:Label
var title_detail:Label
var title_column:VBoxContainer
var title_status_label:Label
var web_readback_timer:Timer
""")
    once("super._ready()\n", """super._ready()
	get_viewport().size_changed.connect(_resize_private_title)
	_resize_private_title.call_deferred()
	# Standalone direct native Web route only. Readback carries actual UI
	# bounds and local lifecycle/tick status; no JS input or state commands.
	if OS.has_feature("web"):
		web_readback_timer=Timer.new()
		web_readback_timer.wait_time=0.5
		web_readback_timer.timeout.connect(_publish_web_readback)
		add_child(web_readback_timer);web_readback_timer.start()
""")
    start=source.index("\tvar box:=VBoxContainer.new();bg.add_child(box);")
    end=source.index("\nfunc _mount_match",start)
    source=source[:start]+"""	var center:=CenterContainer.new();bg.add_child(center);center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var box:=VBoxContainer.new();title_column=box;center.add_child(box);box.add_theme_constant_override("separation",14)
	var title:=Label.new();title_heading=title;locale.label(title,"title");title.text="霧谷王旗｜六人南北前線";title.add_theme_font_size_override("font_size",36);title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;box.add_child(title)
	var detail:=Label.new();title_detail=detail;locale.label(detail);detail.text="3 對 3 · 木材與糧食前線\\n單人領軍、五名原生 AI · 獨立存檔";detail.add_theme_font_size_override("font_size",23);detail.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;box.add_child(detail)
	var row:=BoxContainer.new();title_row=row;row.add_theme_constant_override("separation",14);row.alignment=BoxContainer.ALIGNMENT_CENTER;box.add_child(row)
	title_new=_title_button(row,"NewFoodAccessSix","開始六人戰場");title_new.pressed.connect(request_lab_new.bind(EntryCount,true))
	title_continue=_title_button(row,"ContinueFoodAccessSix","繼續上次六人戰局");title_continue.pressed.connect(request_private_continue)
	# Header/transport only, strict decode is performed once on Continue and
	# never overwrites an unreadable slot. Old storage is not enumerated.
	title_status=FoodSlot.new().read_slot()
	title_continue.disabled=not title_status.get("ok",false) or title_status.get("text","").is_empty()
	lab_status=Label.new();title_status_label=lab_status;locale.label(lab_status);lab_status.text="已保留獨立存檔" if not title_continue.disabled else ("獨立存檔未能讀取｜原資料保留" if not title_status.ok else "未有存檔｜手動儲存")
	lab_status.add_theme_font_size_override("font_size",20);lab_status.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;box.add_child(lab_status)
	var note:=Label.new();title_note=note;locale.label(note);note.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;box.add_child(note)
	_resize_private_title()

func _resize_private_title():
	if not title_active or not is_instance_valid(title_row) or not title_row.is_inside_tree():return
	var viewport_size:=get_viewport().get_visible_rect().size
	var narrow:bool=viewport_size.x<viewport_size.y
	title_row.vertical=narrow
	title_row.add_theme_constant_override("separation",20 if narrow else 18)
	title_column.add_theme_constant_override("separation",22 if narrow else 14)
	var button_size:=Vector2(720,144) if narrow else Vector2(340,100)
	for b:Button in [title_new,title_continue]:
		b.custom_minimum_size=button_size
		b.add_theme_font_size_override("font_size",40 if narrow else 27)
	title_heading.add_theme_font_size_override("font_size",48 if narrow else 36)
	title_detail.add_theme_font_size_override("font_size",32 if narrow else 23)
	title_status_label.add_theme_font_size_override("font_size",32 if narrow else 20)
	title_note.add_theme_font_size_override("font_size",28 if narrow else 18)
	title_note.text="獨立存檔，不修改四人戰局\\n戰場建議橫向顯示" if narrow else "獨立開發場景 · 不會修改四人戰局或舊存檔"

func _readback_button(button:Button)->Dictionary:
	if not is_instance_valid(button) or not button.is_inside_tree() or not button.is_visible_in_tree():return {}
	var full:=button.get_global_rect()
	var clip:=full.intersection(get_viewport().get_visible_rect())
	if clip.size.x<=0 or clip.size.y<=0:return {}
	return {"name":String(button.name),"enabled":not button.disabled,"rect":[full.position.x,full.position.y,full.size.x,full.size.y],"clip":[clip.position.x,clip.position.y,clip.size.x,clip.size.y]}

func _publish_web_readback():
	# No positions, enemy-unit data, storage data, input dispatch or bypass.
	var viewport_size:=get_viewport().get_visible_rect().size
	var buttons:Array=[]
	var pool:Array=[title_new,title_continue] if title_active else []
	if not title_active and is_instance_valid(pause_ui):
		pool=[pause_ui.open_button,pause_ui.resume_button,pause_ui.save_button,pause_ui.confirmed_button,pause_ui.cancel_button,pause_ui.find_child("ReturnPocketTitle",true,false)]
	for button in pool:
		if button is Button:
			var row:=_readback_button(button)
			if not row.is_empty():buttons.append(row)
	var active:=_lab_scope() and not title_active
	var result:Dictionary={"schema":"vc-r38-direct-native-six-readback/1","viewport":[viewport_size.x,viewport_size.y],"title":title_active,"transition":transition_pending or lab_new_pending,"buttons":buttons,"active":active,"paused":match_paused if active else false,
		"tick":sim.ticks if active else -1,"seats":sim.players.size() if active else 0,"keep_nodes":keep_views.size() if active else 0,"fog_size":sight_now.size() if active else 0,"model_bound":FoodScope.controller(sim,bots) if active else false,
		"mount":last_start,"save":last_save,"load":last_load,"save_busy":save_busy}
	JavaScriptBridge.eval("window.ValleyCrownSixPrivateReadback="+JSON.stringify(result),true)
""" +source[end:]
    return source
