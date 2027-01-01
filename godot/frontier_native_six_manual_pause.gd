extends "res://frontier_r46_parallel_fronts_pause.gd"
## Own independent create-new control; inherited legacy save_button remains null.
signal manual_save_requested
var manual_button:Button
var leave_button:Button
var _large_profile:=false
var _practice_profile:=false
func _init(large_profile:bool=false,practice_profile:bool=false):_large_profile=large_profile;_practice_profile=practice_profile
func mount_fresh(parent:Control,locale:RefCounted,skin:StyleBox,high_quality:bool):
	super.mount_fresh(parent,locale,skin,high_quality)
	var panel:=resume_button.get_parent() as Control
	resume_button.custom_minimum_size=Vector2(190,76)
	resume_button.position=Vector2(212,151);resume_button.size=Vector2(190,76)
	resume_button.add_theme_font_size_override("font_size",25)
	manual_button=Button.new();manual_button.name="NativeSixManualSaveNew"
	locale.button(manual_button);manual_button.text="新增存檔"
	manual_button.custom_minimum_size=Vector2(190,76)
	manual_button.add_theme_font_size_override("font_size",25)
	panel.add_child(manual_button);manual_button.position=Vector2(12,151);manual_button.size=Vector2(190,76)
	manual_button.pressed.connect(func():manual_save_requested.emit())
	leave_button=find_child("ReturnPocketTitle",true,false) as Button
	if is_instance_valid(leave_button):leave_button.text="返回主選單（不自動儲存）"
func set_paused(paused:bool,background:bool):
	super.set_paused(paused,background)
	if paused and is_instance_valid(mode_label):mode_label.text="練習六人｜手動新增獨立存檔" if _practice_profile else ("大型六人｜手動新增存檔及核驗續玩" if _large_profile else "六人｜手動新增存檔及核驗續玩")
func set_manual_busy(busy:bool):
	for button:Button in [manual_button,resume_button,quality_button,leave_button]:
		if is_instance_valid(button):button.disabled=busy
	if busy and is_instance_valid(mode_label):mode_label.text="正在核驗並儲存…"
func report_saved(result:Dictionary):
	if not is_instance_valid(mode_label):return
	if result.get("ok",false):mode_label.text="已新增練習六人本機存檔｜可核驗續玩" if _practice_profile else ("已新增大型六人本機存檔｜可核驗續玩" if _large_profile else "已新增六人本機存檔｜可核驗續玩")
	elif result.get("error","") in ["storage_full","storage_full_or_exists"]:mode_label.text="存檔已滿（最多8個）｜舊檔保留"
	elif result.get("error","") in ["storage_unavailable","storage_quota_or_unavailable"]:mode_label.text="本機儲存空間不足或不可用"
	else:mode_label.text="未能核驗存檔｜沒有覆蓋舊檔"
