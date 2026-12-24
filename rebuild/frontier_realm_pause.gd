extends Control
## Single-player pause overlay. Explicit save is mounted only by qualified caller.
signal toggle_requested
signal save_requested
signal quality_requested
signal return_requested
var compact_namespace:=false
var compact_v3_namespace:=false
var compact_v4_namespace:=false
var compact_v5_namespace:=false
var compact_v6_namespace:=false
var compact_product_namespace:=false
var open_button:Button
var overlay:Control
var resume_button:Button
var mode_label:Label
var save_button:Button
var quality_button:Button
var mirror_namespace:=false
var valley_namespace:=false
func mount(parent:Control,locale:RefCounted,skin:StyleBox,save_enabled:bool=false,slot_exists:bool=false,quality_enabled:bool=false,high_quality:bool=false,mirror_slot:bool=false,valley_slot:bool=false,compact_slot:bool=false,compact_v3_slot:bool=false,compact_product_slot:bool=false,compact_v4_slot:bool=false,compact_v5_slot:bool=false,compact_v6_slot:bool=false):
	compact_v5_namespace=compact_v5_slot
	compact_v6_namespace=compact_v6_slot
	compact_v4_namespace=compact_v4_slot
	compact_v3_namespace=compact_v3_slot
	compact_product_namespace=compact_v3_slot and compact_product_slot
	compact_namespace=compact_slot or compact_v3_slot or compact_v4_slot or compact_v5_slot or compact_v6_slot
	mirror_namespace=mirror_slot
	valley_namespace=valley_slot
	name="RealmPauseControl"
	parent.add_child(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	open_button=Button.new();open_button.name="PauseMatch"
	locale.button(open_button);open_button.text="暫停"
	open_button.add_theme_font_size_override("font_size",23)
	open_button.add_theme_stylebox_override("normal",skin)
	add_child(open_button);open_button.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	open_button.offset_left=-367;open_button.offset_right=-291
	open_button.offset_top=100;open_button.offset_bottom=176
	open_button.pressed.connect(func():toggle_requested.emit())
	overlay=Control.new();overlay.name="PausedMatchOverlay";add_child(overlay)
	overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	overlay.mouse_filter=Control.MOUSE_FILTER_STOP
	var shade:=ColorRect.new();shade.color=Color("#101818c7");overlay.add_child(shade)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);shade.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var panel:=Panel.new();overlay.add_child(panel);panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.offset_left=-208;panel.offset_right=208;panel.offset_top=-212 if compact_namespace else (-166 if quality_enabled else -126);panel.offset_bottom=212 if compact_namespace else (166 if quality_enabled else 126)
	panel.add_theme_stylebox_override("panel",skin);panel.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var title:=Label.new();locale.label(title,"title");title.text="對局暫停";title.add_theme_font_size_override("font_size",35)
	title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;panel.add_child(title);title.position=Vector2(12,15);title.size=Vector2(392,54)
	mode_label=Label.new();locale.label(mode_label);mode_label.text="保留呢一局嘅目前進度"
	mode_label.add_theme_font_size_override("font_size",22);mode_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	panel.add_child(mode_label);mode_label.position=Vector2(12,83);mode_label.size=Vector2(392,42)
	resume_button=Button.new();resume_button.name="ResumeMatch";locale.button(resume_button)
	resume_button.text="繼續對局";resume_button.custom_minimum_size=Vector2(284,76)
	resume_button.add_theme_font_size_override("font_size",27);panel.add_child(resume_button)
	if save_enabled:
		resume_button.custom_minimum_size=Vector2(190,76)
		resume_button.position=Vector2(212,151);resume_button.size=Vector2(190,76)
		resume_button.add_theme_font_size_override("font_size",25)
		save_button=Button.new();save_button.name=("SaveCompactV3Match" if compact_v3_namespace else "SaveCompactV2Match") if compact_namespace else ("SaveValleyRealmMatch" if valley_namespace else ("SaveMirrorRealmMatch" if mirror_namespace else "SaveRealmMatch"));locale.button(save_button)
		save_button.text=(("覆蓋 v3" if slot_exists else "儲存 v3") if compact_v3_namespace else ("覆蓋 v2" if slot_exists else "儲存 v2")) if compact_namespace else (("覆蓋城區" if slot_exists else "城區儲存") if valley_namespace else (("覆蓋對稱" if slot_exists else "對稱儲存") if mirror_namespace else ("覆蓋存檔" if slot_exists else "儲存進度")));save_button.custom_minimum_size=Vector2(190,76)
		if compact_product_namespace:save_button.text="覆蓋存檔" if slot_exists else "儲存進度"
		if compact_v4_namespace:save_button.name="SaveCompactV4Match";save_button.text="覆蓋 v4" if slot_exists else "儲存 v4"
		if compact_v5_namespace:save_button.name="SaveCompactV5Match";save_button.text="覆蓋存檔" if slot_exists else "儲存進度"
		if compact_v6_namespace:save_button.name="SaveCompactV6Match";save_button.text="覆蓋存檔" if slot_exists else "儲存進度"
		save_button.add_theme_font_size_override("font_size",25);panel.add_child(save_button)
		save_button.position=Vector2(12,151);save_button.size=Vector2(190,76)
		save_button.pressed.connect(func():save_requested.emit())
	else:
		resume_button.position=Vector2(66,151);resume_button.size=Vector2(284,76)
	resume_button.pressed.connect(func():toggle_requested.emit())
	if quality_enabled:
		quality_button=Button.new();quality_button.name="RealmRenderQuality";locale.button(quality_button)
		quality_button.custom_minimum_size=Vector2(392,76);quality_button.add_theme_font_size_override("font_size",24)
		panel.add_child(quality_button);quality_button.position=Vector2(12,241);quality_button.size=Vector2(392,76)
		quality_button.pressed.connect(func():quality_requested.emit())
		show_quality(high_quality)
	if compact_namespace:
		var leave=Button.new();leave.name="ReturnCompactV3Title" if compact_v3_namespace else "ReturnCompactV2Title";locale.button(leave)
		if compact_v4_namespace:leave.name="ReturnCompactV4Title"
		if compact_v5_namespace:leave.name="ReturnCompactV5Title"
		if compact_v6_namespace:leave.name="ReturnCompactV6Title"
		leave.text="返回主選單（不自動儲存）";leave.custom_minimum_size=Vector2(392,76)
		leave.add_theme_font_size_override("font_size",22);panel.add_child(leave);leave.position=Vector2(12,331);leave.size=Vector2(392,76)
		leave.pressed.connect(func():return_requested.emit())
	set_paused(false,false)

func show_quality(high_quality:bool):
	if not is_instance_valid(quality_button):return
	quality_button.text="畫質：平滑（較耗電）" if high_quality else "畫質：標準"

func set_paused(paused:bool,background:bool):
	if not is_instance_valid(overlay):return
	overlay.visible=paused
	open_button.visible=not paused
	if paused:
		if compact_namespace:
			if compact_v5_namespace or compact_v6_namespace:mode_label.text="城區攻防｜保留進度";return
			if compact_v4_namespace:mode_label.text="城區攻防 v4｜分開存檔";return
			mode_label.text="城區攻防｜保留進度" if compact_product_namespace else ("城區攻防 v3｜林場 AI" if compact_v3_namespace else "城區攻防 v2｜分開存檔")
			return
		mode_label.text="遊戲返回前已暫停" if background else ("城區 v1｜保留進度" if valley_namespace else ("對稱地圖 v1｜保留進度" if mirror_namespace else "保留呢一局嘅目前進度"))

func show_save_result(ok:bool,has_slot:bool=false):
	if not is_instance_valid(save_button):return
	if compact_namespace:
		if compact_v5_namespace or compact_v6_namespace:
			mode_label.text="城區攻防已儲存" if ok else "未能儲存，請再試"
			if ok:save_button.text="覆蓋存檔"
			return
		if compact_v4_namespace:
			mode_label.text="城區攻防 v4 已儲存" if ok else "未能儲存，請再試"
			if ok:save_button.text="覆蓋 v4"
			return
		mode_label.text=("城區攻防 v3 已儲存" if compact_v3_namespace else "城區攻防 v2 已儲存") if ok else "未能儲存，請再試"
		if ok:save_button.text="覆蓋 v3" if compact_v3_namespace else "覆蓋 v2"
		if compact_product_namespace:
			mode_label.text="城區攻防已儲存" if ok else "未能儲存，請再試"
			if ok:save_button.text="覆蓋存檔"
		return
	mode_label.text=("城區進度已儲存" if valley_namespace else ("對稱進度已儲存" if mirror_namespace else "進度已儲存")) if ok else ("未能確認儲存，請再試" if has_slot else "未能儲存，請稍後再試")
	if ok:save_button.text="覆蓋城區" if valley_namespace else ("覆蓋對稱" if mirror_namespace else "再次儲存")

func show_load_result():
	if not is_instance_valid(save_button):return
	if compact_namespace:
		if compact_v5_namespace or compact_v6_namespace:mode_label.text="已讀取城區攻防";save_button.text="覆蓋存檔";return
		if compact_v4_namespace:mode_label.text="已讀取城區攻防 v4";save_button.text="覆蓋 v4";return
		mode_label.text="已讀取城區攻防 v3" if compact_v3_namespace else "已讀取城區攻防 v2"
		save_button.text="覆蓋 v3" if compact_v3_namespace else "覆蓋 v2"
		if compact_product_namespace:
			mode_label.text="已讀取城區攻防"
			save_button.text="覆蓋存檔"
		return
	mode_label.text="已讀取城區 v1，繼續對局" if valley_namespace else ("已讀取對稱 v1，繼續對局" if mirror_namespace else "已讀取存檔，繼續對局")
	save_button.text="覆蓋城區" if valley_namespace else ("覆蓋對稱" if mirror_namespace else "覆蓋存檔")
