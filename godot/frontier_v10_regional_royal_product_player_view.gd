extends "res://frontier_v10_regional_royal_product_preview_view.gd"
## R008 exact new explicit fresh wide no-slot view only. No old routes.
const CameraFrame=preload("res://frontier_v10_regional_royal_camera_frame.gd")
var opening_frame_pending:=false
var opening_frame_receipt:Dictionary={}
func start_lab(count:int,wide:bool)->bool:
	opening_frame_receipt.clear();opening_frame_pending=false
	if not SaveScope.enabled():return false
	release_pocket_title_art()
	var ok:=super.start_lab(count,wide)
	if not ok:
		var reason:=lab_error;_show_lab_menu();lab_status.text=reason;return false
	if not ok or not wide or not _lab_scope() or sim.get_script()!=FlagModel:return ok
	if not mount_player_pause():
		_show_lab_menu();lab_status.text="未能建立獨立存檔選單";return false
	# Same actual New setup, defer projection until real Control minimums
	# settle. No model ticks or raw input before camera decision.
	set_process(false);transition_pending=true;opening_frame_pending=true
	_finish_openlands_frame.call_deferred(sim,focus)
	return true
func _finish_openlands_frame(expected,base_focus:Vector3):
	await get_tree().process_frame
	await get_tree().process_frame
	if not opening_frame_pending:return
	var eligible:bool=is_same(sim,expected) and _lab_scope() and lab_wide and sim.get_script()==FlagModel and sim.ticks==0 and picked_units().is_empty() and not staff_overview and focus.is_equal_approx(base_focus) and is_equal_approx(camera.size,31.) and not compact_grid_want_open
	if eligible:
		var plan_:Dictionary=CameraFrame.plan(self)
		if plan_.get("qualified",false):
			var base_transform:Transform3D=camera.global_transform
			camera.size=float(plan_.size);pan(plan_.focus-focus);refresh(0.)
			var actual:Dictionary=CameraFrame.verify_applied(self,plan_)
			if actual.get("ok",false) and camera.global_transform.basis.is_equal_approx(base_transform.basis):
				opening_frame_receipt=plan_
				opening_frame_receipt["applied"]=actual;opening_frame_receipt["new_size"]=camera.size;opening_frame_receipt["new_focus"]=focus
			else:
				camera.size=31.;pan(base_focus-focus);refresh(0.)
				opening_frame_receipt={"qualified":false,"reason":"actual projection/angle failed, original31 restored","diagnostic":actual}
		else:opening_frame_receipt=plan_
	else:opening_frame_receipt={"qualified":false,"reason":"not exact untouched new wide match"}
	opening_frame_pending=false;transition_pending=false
	if _lab_scope():set_process(true)

const MatureGate=preload("res://frontier_v9_pocket_architecture.gd")
const CivicMass=preload("res://frontier_v9_pocket_civic_mass.gd")
const OuterKeep=preload("res://frontier_v9_pocket_outer_keep.gd")
var outer_keep_rows:Array=[]
var outer_keep_failure:=""
var civic_mass_rows:Array=[]
var civic_mass_failure:=""
var architecture_count:int=0
var architecture_failure:String=""
func rebuild_map_view(profile:String,dev_map:String,restored:Dictionary={})->bool:
	var ok:=super.rebuild_map_view(profile,dev_map,restored)
	architecture_count=0;architecture_failure="";civic_mass_rows.clear();civic_mass_failure="";outer_keep_rows.clear();outer_keep_failure=""
	if not ok or not _lab_scope() or not lab_wide or sim.get_script()!=FlagModel or staff_overview:return ok
	for p:Dictionary in sim.players:
		if p.team!=0:continue
		if not MatureGate.mount(keep_views[p.seat],sim.map,p,CELL):
			architecture_failure="seat "+str(p.seat)+" civic="+str(terrain_art.civic_landscape_enabled)+" meadow="+str(terrain_art.realm_meadow_photo_enabled)+" court="+str(terrain_art.town_court_ground_enabled)+" "+MatureGate.failure
			push_warning("Authentic gate architecture held: "+architecture_failure)
			return false
		architecture_count+=1
	if SaveScope.enabled() and sim.players.size() in [4,6]:
		civic_mass_rows=CivicMass.mount_all(self,sim.map,sim.players,CELL)
		if civic_mass_rows.is_empty():civic_mass_failure=CivicMass.failure # retain exact prior architecture for all seats
		else:
			outer_keep_rows=OuterKeep.mount_all(self,sim.map,sim.players,CELL,civic_mass_rows)
			if outer_keep_rows.is_empty():outer_keep_failure=OuterKeep.failure # retain R029 art, do not enlarge selection
	return true

const PlayerPause=preload("res://frontier_v9_pocket_player_pause.gd")
const PocketSlot=preload("res://frontier_v10_regional_royal_product_slot.gd")
const FastSlot=preload("res://frontier_v10_regional_royal_product_slot_witness.gd")
const FastView=preload("res://frontier_v10_regional_royal_product_view_witness.gd")
const RegionalSaveWitness=preload("res://frontier_v10_regional_royal_product_save_witness.gd")
const RegionalFastModel=preload("res://frontier_v10_regional_royal_product_match_witness.gd")
const AdaptiveSlot=preload("res://frontier_v10_regional_royal_adaptive_product_slot.gd")
const AdaptiveFastSlot=preload("res://frontier_v10_regional_royal_adaptive_product_slot_witness.gd")
const AdaptiveFastView=preload("res://frontier_v10_regional_royal_adaptive_product_view_witness.gd")
const AdaptiveSaveWitness=preload("res://frontier_v10_regional_royal_adaptive_product_save_witness.gd")
const AdaptiveFastModel=preload("res://frontier_v10_regional_royal_adaptive_product_match_witness.gd")
func royal_slot(count:int):return AdaptiveSlot.new(count) if royal_adaptive_selected else PocketSlot.new(count)
func royal_fast_slot(count:int):return AdaptiveFastSlot.new(count) if royal_adaptive_selected else FastSlot.new(count)
func royal_fast_view():return AdaptiveFastView.new() if royal_adaptive_selected else FastView.new()
func royal_save_witness():return AdaptiveSaveWitness.new() if royal_adaptive_selected else RegionalSaveWitness.new()
func royal_forget_witness(tx):
	if royal_adaptive_selected:AdaptiveFastModel.forget(tx)
	else:RegionalFastModel.forget(tx)
var pocket_busy:=false
var pocket_slot_before:=""
var pocket_last_save:Dictionary={}
var pocket_last_load:Dictionary={}

const TitleEmblem=preload("res://frontier_v7_match_emblem.gd")
var pocket_title_diorama
var pocket_title_art_ready:=false
func title_style(fill:Color,edge:Color,width:int=1)->StyleBoxFlat:
	var style:=StyleBoxFlat.new();style.bg_color=fill;style.border_color=edge
	style.set_border_width_all(width);style.set_corner_radius_all(5)
	return style
func title_label(parent:Control,name_:String,value:String,font_:int,at:Vector2,dims:Vector2,ink:Color,center:bool=false,display:bool=false)->Label:
	var l:=Label.new();l.name=name_;l.text=value;locale.label(l,"title" if display else "body")
	l.add_theme_font_size_override("font_size",font_);l.add_theme_color_override("font_color",ink)
	l.position=at;l.size=dims;l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER if center else HORIZONTAL_ALIGNMENT_LEFT
	l.mouse_filter=Control.MOUSE_FILTER_IGNORE;l.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	parent.add_child(l);return l
func title_button(parent:Control,name_:String,text_:String,at:Vector2,dims:Vector2,primary:bool)->Button:
	var b:=Button.new();b.name=name_;b.text=text_;locale.button(b)
	b.add_theme_font_size_override("font_size",25)
	b.add_theme_stylebox_override("normal",title_style(Color("#26392df0") if primary else Color("#1b2924f2"),Color("#c7aa72"),2 if primary else 1))
	b.add_theme_stylebox_override("hover",title_style(Color("#3b5042"),Color("#f3dda4"),2))
	b.add_theme_stylebox_override("pressed",title_style(Color("#4a5e47"),Color("#f3dda4"),2))
	b.add_theme_stylebox_override("disabled",title_style(Color("#17221fdd"),Color("#637165")))
	b.add_theme_color_override("font_color",Color("#f4e6c8"));b.add_theme_color_override("font_disabled_color",Color("#aab8a9"))
	parent.add_child(b);b.position=at;b.custom_minimum_size=dims;b.size=dims
	return b
func release_pocket_title_art():
	if is_instance_valid(world) and title_active:
		var prior=world;world=null;remove_child(prior);prior.free()
	pocket_title_diorama=null;pocket_title_art_ready=false

func _show_lab_menu():
	super._show_lab_menu()
	pocket_busy=false;pocket_title_diorama=null
	# Actual recovered lightweight licensed title castle, not a purported
	# gameplay screenshot. One real camera/keep/plane/road; never loads
	# any old slot or builds a match, and frees before match allocation.
	pocket_title_diorama=LaunchTitle.new()
	world=pocket_title_diorama.create_saved_world(self,"castle")
	pocket_title_art_ready=pocket_title_diorama.authored_ready
	for control:Node in lab_menu.get_children():
		lab_menu.remove_child(control);control.queue_free()
	var cover:=ColorRect.new();cover.color=Color("#101a169e");lab_menu.add_child(cover)
	cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);cover.mouse_filter=Control.MOUSE_FILTER_STOP
	var p:=Control.new();p.name="PocketWarTable";cover.add_child(p)
	p.set_anchors_preset(Control.PRESET_CENTER);p.offset_left=-450;p.offset_right=450;p.offset_top=-250;p.offset_bottom=250;p.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var gold:=Color("#c7aa72");var ivory:=Color("#f4e6c8");var muted:=Color("#c1cdc0")
	title_label(p,"PocketTitle","霧谷王旗",49,Vector2(8,3),Vector2(530,62),ivory,false,true)
	title_label(p,"PocketSubtitle","大型據點戰場",29,Vector2(10,63),Vector2(530,39),gold)
	title_label(p,"PocketMode","單人對局｜2/4/6 人獨立存檔",25,Vector2(10,100),Vector2(600,34),muted)
	var enabled:=SaveScope.enabled()
	for i:int in 3:
		var n:int=[2,4,6][i];var half:int=n>>1;var x:=float(i)*306.
		var b:=title_button(p,"NewPockets"+str(n),"",Vector2(x,144),Vector2(288,216),true)
		b.disabled=not enabled;b.pressed.connect(start_lab.bind(n,true))
		title_label(b,"MatchMode","%d 對 %d"%[half,half],42,Vector2(10,6),Vector2(268,54),ivory,true,true)
		title_label(b,"MatchCount","%d 人大型戰場"%n,23,Vector2(10,60),Vector2(268,31),muted,true)
		var mark:=TitleEmblem.new();mark.name="ActualTeamSchematic";b.add_child(mark);mark.position=Vector2(56,90);mark.size=Vector2(176,79);mark.setup(n)
		title_label(b,"MatchStart","開始新局",27,Vector2(10,173),Vector2(268,37),gold,true)
		var raw:Dictionary=royal_slot(n).read_slot()
		var can_load:bool=enabled and raw.get("ok",false) and not raw.get("text","").is_empty()
		var label_:String=("繼續 %d 人"%n) if can_load else ("未能讀取" if enabled and not raw.get("ok",false) else "未有存檔")
		var c:=title_button(p,"ContinuePockets"+str(n),label_,Vector2(x,372),Vector2(288,80),false)
		c.disabled=not can_load;c.pressed.connect(request_pocket_continue.bind(n))
	lab_status=title_label(p,"PocketSlotStatus","手動儲存｜不會自動覆蓋" if enabled else "此獨立存檔未啟用",23,Vector2(8,462),Vector2(884,35),muted,true)

func mount_player_pause()->bool:
	if not SaveScope.enabled() or not _lab_scope() or not is_instance_valid(pause_ui):return false
	var old=pause_ui
	var parent:=old.get_parent() as Control
	if parent==null:return false
	var anchors:Array=[old.open_button.anchor_left,old.open_button.anchor_top,old.open_button.anchor_right,old.open_button.anchor_bottom]
	var offsets:Array=[old.open_button.offset_left,old.open_button.offset_top,old.open_button.offset_right,old.open_button.offset_bottom]
	parent.remove_child(old);old.queue_free()
	var slot:Dictionary=royal_slot(lab_count).read_slot()
	pause_ui=PlayerPause.new()
	pause_ui.mount_pocket(parent,locale,map_panel.back(false),not slot.get("text","").is_empty(),realm_high_quality)
	pause_ui.open_button.anchor_left=anchors[0];pause_ui.open_button.anchor_top=anchors[1];pause_ui.open_button.anchor_right=anchors[2];pause_ui.open_button.anchor_bottom=anchors[3]
	pause_ui.open_button.offset_left=offsets[0];pause_ui.open_button.offset_top=offsets[1];pause_ui.open_button.offset_right=offsets[2];pause_ui.open_button.offset_bottom=offsets[3]
	pause_ui.toggle_requested.connect(toggle_match_pause)
	pause_ui.quality_requested.connect(toggle_realm_render_quality)
	pause_ui.save_requested.connect(request_realm_save_slot)
	pause_ui.return_requested.connect(request_pocket_title)
	pause_ui.confirm_requested.connect(confirm_pocket_action)
	pause_ui.set_paused(match_paused,false)
	return is_instance_valid(pause_ui.save_button)

func set_match_paused(paused:bool,background:bool=false):
	if pocket_busy:return
	super.set_match_paused(paused,background)
	if _lab_scope() and pause_ui is PlayerPause and match_paused:pause_ui.mode_label.text=("開局調度｜獨立存檔" if royal_adaptive_selected else "大地戰場｜手動儲存")

func request_realm_save_slot():
	if pocket_busy or not royal_live_view() or not pause_ui is PlayerPause:return
	var raw:Dictionary=royal_slot(lab_count).read_slot()
	if not raw.get("ok",false):
		pause_ui.mode_label.text="原有存檔未能確認，不會覆蓋"
		return
	var old_text:String=raw.get("text","")
	pocket_slot_before=old_text.sha256_text() if not old_text.is_empty() else ""
	pause_ui.ask("save",("覆蓋現有 "+str(lab_count)+" 人存檔?") if not old_text.is_empty() else ("儲存目前 "+str(lab_count)+" 人對局?"))

func request_pocket_title():
	if pocket_busy or not royal_live_view() or not pause_ui is PlayerPause:return
	pause_ui.ask("title","返回主選單?未儲存的進度不會保留。")

func confirm_pocket_action(action:String):
	if pocket_busy or not royal_live_view():return
	if action=="title":_show_lab_menu();return
	if action!="save":return
	pocket_busy=true;pocket_last_save={}
	pause_ui.save_button.disabled=true;pause_ui.resume_button.disabled=true;pause_ui.quality_button.disabled=true
	pause_ui.mode_label.text="正在儲存..."
	finish_realm_save_slot.call_deferred()

func finish_realm_save_slot():
	await get_tree().process_frame
	if not pocket_busy or not royal_live_view() or not pause_ui is PlayerPause:return
	var slot=royal_slot(lab_count)
	var raw:Dictionary=slot.read_slot()
	var old_text:String=raw.get("text","")
	var actual_hash:=old_text.sha256_text() if not old_text.is_empty() else ""
	var result:Dictionary={"ok":false,"error":"slot changed or invalid"}
	if raw.get("ok",false) and actual_hash==pocket_slot_before:
		var tx=royal_save_witness()
		if tx.bind(self):
			var captured:Dictionary=royal_fast_view()._capture(self,tx)
			if captured.get("ok",false):
				result=royal_fast_slot(lab_count)._write_slot(captured.text,tx)
				if result.get("ok",false):result["sha"]=captured.text.sha256_text()
			else:result=captured
		royal_forget_witness(tx);tx.close()
	pocket_last_save=result
	pocket_busy=false
	pause_ui.show_save_result(result.get("ok",false),not old_text.is_empty())
	pause_ui.save_button.disabled=false;pause_ui.resume_button.disabled=false;pause_ui.quality_button.disabled=false

func request_pocket_continue(count:int):
	if pocket_busy or transition_pending or not SaveScope.enabled() or not title_active or not SaveScope.count_allowed(count):return
	pocket_busy=true;pocket_last_load={}
	lab_status.text="正在讀取 "+str(count)+" 人存檔..."
	for n:int in [2,4,6]:
		for prefix:String in ["NewPockets","ContinuePockets"]:
			var b:=find_child(prefix+str(n),true,false) as Button
			if is_instance_valid(b):b.disabled=true
	finish_pocket_continue.call_deferred(count)

func finish_pocket_continue(count:int):
	await get_tree().process_frame
	if not pocket_busy or not title_active:return
	var slot=royal_slot(count)
	var raw:Dictionary=slot.read_slot()
	# Full slot identity and count, canonical strict verification before any
	# view state mutation. Invalid data leaves existing title and slot.
	var witness=royal_load_witness()
	if not raw.get("ok",false) or not witness.verify(raw.get("text",""),count,self):
		pocket_last_load={"ok":false,"error":"invalid or cross-layout slot"};pocket_busy=false;_show_lab_menu();lab_status.text="不能讀取存檔，原資料保留";return
	# Parent restored scene function requires paused state; it reconstructs
	# from text independently and never reads any other slot.
	pocket_busy=false
	release_pocket_title_art()
	var ok:=restore_lab_witness(witness,count,raw.text.sha256_text())
	pocket_last_load={"ok":ok,"sha":raw.text.sha256_text()}
	if not ok:_show_lab_menu();lab_status.text="不能重建對局，原存檔保留"

func restore_lab_text(text:String)->bool:
	if not super.restore_lab_text(text):return false
	return _finish_regional_restore()
func restore_lab_witness(w,count:int,sha:String)->bool:
	if not super.restore_lab_witness(w,count,sha):return false
	return _finish_regional_restore()
func _finish_regional_restore()->bool:
	if not mount_player_pause() or not match_paused or not royal_live_view():
		set_process(false)
		return false
	pause_ui.show_load_result()
	# Rebuild deliberately stops processing. Re-arm the normal frame
	# cadence only after the verified paused model and real pause controls
	# are restored. _process returns while match_paused, so no ticks run
	# until the player's ordinary Resume action removes that gate.
	set_process(true)
	return true
