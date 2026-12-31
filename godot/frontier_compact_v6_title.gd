extends "res://frontier_compact_v5_title.gd"
## Distinct V6 candidate selector. Main no-args launcher remains V5 until
## exact V6 view/session/slot and mobile product are qualified.
func mount(v):
	super.mount(v)
	if is_instance_valid(launcher):
		launcher.name="TitleCompactV6"
		launcher.text="城區攻防"

func show_selector():
	if not view.compact_v6_ui_enabled() or not view.title_active or view.transition_pending or is_instance_valid(overlay):return
	var p=panel("城區攻防","擴張 · 採集 · 時代III章程 · 攻陷主城")
	overlay.name="CompactV6Selector"
	for i:int in range(3):
		var count:int=[2,4,6][i];var x:=24.+float(i)*247.
		put(p,"CompactV6New%d"%count,"%d 人新局\n%d 對 %d"%[count,count>>1,count>>1],func():view.request_compact_v6_new(count),true,Vector2(x,140),Vector2(236,88))
		var hint:Dictionary=view.compact_v6_continue_hint(count)
		var b:=put(p,"CompactV6Continue%d"%count,"繼續 %d 人\n讀取時檢查"%count,func():view.request_compact_v6_continue(count,hint.get("sha","")),false,Vector2(x,241),Vector2(236,88));b.disabled=hint.is_empty()
	put(p,"CompactV6Back","返回",close_selector,false,Vector2(24,355),Vector2(360,88))
	if view.compact_v6_history_present():put(p,"CompactV6History","舊存檔",show_history,false,Vector2(396,355),Vector2(360,88))
func show_history():
	close_selector()
	var p=panel("舊存檔","原本版本繼續，不轉換或覆蓋")
	overlay.name="CompactV6History"
	for ver:int in [2,3,4,5]:
		for i:int in range(3):
			var count:int=[2,4,6][i];var meta:Dictionary=view.compact_v6_history_descriptor(ver,count)
			var b:=put(p,"CompactV6History%dContinue%d"%[ver,count],"v%d · %d 人"%[ver,count],func():view.request_compact_v6_history_continue(ver,count,meta.get("sha","")),false,Vector2(24.+i*247.,104.+(ver-2)*65.),Vector2(236,60));b.disabled=meta.is_empty()
	put(p,"CompactV6HistoryBack","返回",return_selector,false,Vector2(24,367),Vector2(732,76))
