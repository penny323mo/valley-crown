extends "res://frontier_v15_civic_crossroads_product_preview_view.gd"
## R008 exact new explicit fresh wide no-slot view only. No old routes.
const CameraFrame=preload("res://frontier_v15_civic_crossroads_product_camera_frame.gd")
var opening_frame_pending:=false
var opening_frame_receipt:Dictionary={}
func start_lab(count:int,wide:bool)->bool:
	opening_frame_receipt.clear();opening_frame_pending=false
	if not SaveScope.enabled():return false
	release_pocket_title_art()
	var ok:=super.start_lab(count,wide)
	if not ok:
		var reason:=lab_error;_show_lab_menu();lab_status.text=reason;return false
	if not ok or not wide or not _lab_scope() or not Versions.map_scope(sim):return ok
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
	var eligible:bool=is_same(sim,expected) and _lab_scope() and lab_wide and Versions.map_scope(sim) and sim.ticks==0 and picked_units().is_empty() and not staff_overview and focus.is_equal_approx(base_focus) and is_equal_approx(camera.size,31.) and not compact_grid_want_open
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
	civic_guard_tower.retire()
	civic_guard_tower=TimberGarrison.new() if sim!=null and sim.get_script()==Versions.TimberModel and (restored.is_empty() or Versions.version(restored.get("bot"))==Versions.TIMBER) else GuardTower.new()
	civic_ready=false;gateway_art_ready=false;ash_bastion_ready=false;civic_faces.clear()
	if not super.rebuild_map_view(profile,dev_map,restored):return false
	if not _lab_scope() or not lab_wide or staff_overview:return false
	# Fresh R139 matches select the V2 controller only after rebuild;
	# explicit validated restored envelopes carry their actual typed bot.
	# Never change the historical V1 visual route or any other game mode.
	var use_gateway:bool=restored.is_empty() or Versions.version(restored.get("bot")) in [Versions.NEW,Versions.TIMBER,Versions.RIVERWOOD]
	# The actual fresh Timber model is installed before rebuild and before
	# its controller exists; restored routes already passed their strict
	# version-specific decoder. Preserve old V1/V2 Ash assets precisely.
	var use_timber_ash:bool=sim.get_script()==Versions.TimberModel and (restored.is_empty() or Versions.version(restored.get("bot"))==Versions.TIMBER)
	if not civic_mount(use_gateway,use_timber_ash):return false
	refresh(0.)
	return true

const PlayerPause=preload("res://frontier_v9_pocket_player_pause.gd")
const PocketSlot=preload("res://frontier_v15_civic_crossroads_product_slot.gd")
const FastSlot=preload("res://frontier_v10_regional_product_slot_witness.gd")
const FastView=preload("res://frontier_v10_regional_product_view_witness.gd")
const RegionalSaveWitness=preload("res://frontier_v10_regional_product_save_witness.gd")
const RegionalFastModel=preload("res://frontier_v10_regional_product_match_witness.gd")
var pocket_busy:=false
var pocket_slot_before:=""
var pocket_save_token:Dictionary={}
var pocket_picker:ColorRect
var pocket_picker_count:=0
var title_version_status:Dictionary={}
func title_slot_status(n:int)->Dictionary:
	if not title_version_status.has(n):title_version_status[n]=Versions.inventory(n)
	return title_version_status[n]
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
	civic_guard_tower.retire()
	civic_ready=false;gateway_art_ready=false;ash_bastion_ready=false;civic_faces.clear()
	super._show_lab_menu()
	pocket_busy=false;pocket_title_diorama=null
	pocket_save_token.clear();pocket_picker=null;pocket_picker_count=0;title_version_status.clear()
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
		var info:Dictionary=title_slot_status(n)
		var can_load:bool=enabled and not info.available.is_empty()
		var label_:String=Versions.continue_text(info)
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
	var ver:int=Versions.version(bots)
	if ver==0:return false
	parent.remove_child(old);old.queue_free()
	var slot:Dictionary=Versions.slot(ver,lab_count).read_slot()
	pause_ui=PlayerPause.new()
	pause_ui.mount_pocket(parent,locale,map_panel.back(false),not slot.get("text","").is_empty(),realm_high_quality)
	pause_ui.open_button.anchor_left=anchors[0];pause_ui.open_button.anchor_top=anchors[1];pause_ui.open_button.anchor_right=anchors[2];pause_ui.open_button.anchor_bottom=anchors[3]
	pause_ui.open_button.offset_left=offsets[0];pause_ui.open_button.offset_top=offsets[1];pause_ui.open_button.offset_right=offsets[2];pause_ui.open_button.offset_bottom=offsets[3]
	pause_ui.toggle_requested.connect(toggle_match_pause)
	pause_ui.quality_requested.connect(toggle_realm_render_quality)
	pause_ui.save_requested.connect(request_realm_save_slot)
	pause_ui.return_requested.connect(request_pocket_title)
	pause_ui.confirm_requested.connect(confirm_pocket_action)
	pause_ui.cancel_button.pressed.connect(_clear_pocket_save_token)
	pause_ui.set_paused(match_paused,false)
	if match_paused:pause_ui.mode_label.text=Versions.lineage(ver)+"｜手動儲存"
	return is_instance_valid(pause_ui.save_button)

func _clear_pocket_save_token():pocket_save_token.clear()

func set_match_paused(paused:bool,background:bool=false):
	if pocket_busy:return
	if not paused:pocket_save_token.clear()
	super.set_match_paused(paused,background)
	if _lab_scope() and pause_ui is PlayerPause and match_paused:pause_ui.mode_label.text=Versions.lineage(Versions.version(bots))+"｜手動儲存"

func request_realm_save_slot():
	if pocket_busy or not Versions.live_view(self) or not pause_ui is PlayerPause:return
	var ver:int=Versions.version(bots)
	if ver==0:return
	if ver in [Versions.TIMBER,Versions.RIVERWOOD] and (bots.next_tick<=sim.ticks or not bots.committed.is_empty()):
		pause_ui.mode_label.text="暫時不能儲存，請繼續對局後再暫停"
		return
	var raw:Dictionary=Versions.slot(ver,lab_count).read_slot()
	if not raw.get("ok",false):
		pause_ui.mode_label.text="原有存檔未能確認，不會覆蓋"
		return
	var old_text:String=raw.get("text","")
	pocket_slot_before=old_text.sha256_text() if not old_text.is_empty() else ""
	pocket_save_token={"version":ver,"count":lab_count,"sha":pocket_slot_before,"model":sim.get_instance_id(),"bot":bots.get_instance_id()}
	var punct:="?" if ver in [Versions.TIMBER,Versions.RIVERWOOD] else "？"
	pause_ui.ask("save",("覆蓋"+Versions.lineage(ver)+" "+str(lab_count)+" 人存檔"+punct) if not old_text.is_empty() else ("儲存"+Versions.lineage(ver)+" "+str(lab_count)+" 人對局"+punct))

func request_pocket_title():
	if pocket_busy or not Versions.live_view(self) or not pause_ui is PlayerPause:return
	pocket_save_token.clear();pause_ui.ask("title","返回主選單?未儲存的進度不會保留。")

func confirm_pocket_action(action:String):
	if pocket_busy or not Versions.live_view(self):return
	if action=="title":_show_lab_menu();return
	if action!="save" or not _save_token_valid():return
	pocket_busy=true;pocket_last_save={}
	pause_ui.save_button.disabled=true;pause_ui.resume_button.disabled=true;pause_ui.quality_button.disabled=true
	pause_ui.mode_label.text="正在儲存..."
	finish_realm_save_slot.call_deferred()

func _save_token_valid()->bool:
	return Versions.live_view(self) and not pocket_save_token.is_empty() and pocket_save_token.version==Versions.version(bots) and pocket_save_token.count==lab_count and pocket_save_token.model==sim.get_instance_id() and pocket_save_token.bot==bots.get_instance_id()

func finish_realm_save_slot():
	await get_tree().process_frame
	if not pocket_busy or not Versions.live_view(self) or not pause_ui is PlayerPause:
		pocket_save_token.clear();pocket_busy=false;return
	var ver:int=Versions.version(bots)
	var slot=Versions.slot(ver,lab_count)
	var raw:Dictionary=slot.read_slot()
	var old_text:String=raw.get("text","")
	var actual_hash:=old_text.sha256_text() if not old_text.is_empty() else ""
	var result:Dictionary={"ok":false,"error":"slot changed or invalid"}
	if _save_token_valid() and raw.get("ok",false) and actual_hash==pocket_save_token.sha:
		var captured:Dictionary=Versions.view(ver).capture(self)
		if captured.get("ok",false):
			result=slot.write_slot(captured.text)
			if result.get("ok",false):result["sha"]=captured.text.sha256_text()
		else:result=captured
	pocket_last_save=result
	pocket_save_token.clear();pocket_busy=false
	pause_ui.show_save_result(result.get("ok",false),not old_text.is_empty())
	pause_ui.save_button.disabled=false;pause_ui.resume_button.disabled=false;pause_ui.quality_button.disabled=false

func request_pocket_continue(count:int):
	if pocket_busy or transition_pending or orientation_suspended or not SaveScope.enabled() or not title_active or not SaveScope.count_allowed(count) or is_instance_valid(pocket_picker):return
	var info:=Versions.inventory(count)
	if info.available.is_empty():lab_status.text="不能讀取存檔，原資料保留";return
	if info.available.size()==1 and info.errors==0:
		request_version_continue(count,int(info.available[0]));return
	show_version_picker(count,info)

func show_version_picker(count:int,info:Dictionary):
	if not title_active or is_instance_valid(pocket_picker):return
	pocket_picker_count=count
	pocket_picker=ColorRect.new();pocket_picker.name="CrossroadsSavePicker";pocket_picker.color=Color("#0e1a17e8")
	lab_menu.add_child(pocket_picker);pocket_picker.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);pocket_picker.mouse_filter=Control.MOUSE_FILTER_STOP
	var panel:=Panel.new();pocket_picker.add_child(panel);panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.offset_left=-260;panel.offset_right=260;panel.offset_top=-245;panel.offset_bottom=245
	panel.add_theme_stylebox_override("panel",title_style(Color("#19271f"),Color("#c7aa72"),2));panel.mouse_filter=Control.MOUSE_FILTER_STOP
	title_label(panel,"SavePickerHeading","選擇 "+str(count)+" 人存檔",32,Vector2(20,12),Vector2(480,74),Color("#f4e6c8"),true)
	var river_picker:bool=count==4 and info.rows.size()==4
	if river_picker:
		panel.offset_top=-268;panel.offset_bottom=268
		var heading:=panel.find_child("SavePickerHeading",true,false) as Label
		if is_instance_valid(heading):heading.size.y=42
	for i:int in info.rows.size():
		var row:Dictionary=info.rows[i];var ver:int=row.version
		var label_:String=Versions.lineage(ver)
		if row.error:label_+="｜未能讀取"
		elif not row.present:label_+="｜未有存檔"
		var b:=title_button(panel,"CrossroadsContinueVersion"+str(ver),label_,Vector2(24,58+i*96) if river_picker else Vector2(24,94+i*98),Vector2(472,92) if river_picker else Vector2(472,88),ver==Versions.NEW)
		b.disabled=not row.present;b.pressed.connect(request_version_continue.bind(count,ver))
	var back:=title_button(panel,"CrossroadsCancelPicker","返回",Vector2(24,442) if river_picker else Vector2(24,394),Vector2(472,92) if river_picker else Vector2(472,80),false)
	back.pressed.connect(request_cancel_picker)

func request_cancel_picker():
	if not is_instance_valid(pocket_picker) or pocket_busy:return
	var expected:=pocket_picker
	_finish_cancel_picker.call_deferred(expected)

func _finish_cancel_picker(expected):
	if is_instance_valid(expected) and is_same(expected,pocket_picker) and not pocket_busy:
		expected.hide();expected.queue_free();pocket_picker=null;pocket_picker_count=0

func request_version_continue(count:int,ver:int):
	if pocket_busy or transition_pending or orientation_suspended or not SaveScope.enabled() or not title_active or not SaveScope.count_allowed(count) or ver not in [Versions.OLD,Versions.NEW,Versions.TIMBER,Versions.RIVERWOOD] or (ver==Versions.RIVERWOOD and count!=4):return
	if is_instance_valid(pocket_picker) and pocket_picker_count!=count:return
	var slot=Versions.slot(ver,count)
	var check_raw:Dictionary=slot.read_slot()
	if not check_raw.get("ok",false) or check_raw.get("text","").is_empty():return
	var expected_sha:String=check_raw.text.sha256_text()
	pocket_busy=true;pocket_last_load={}
	lab_status.text="正在讀取 "+Versions.lineage(ver)+"..."
	for n:int in [2,4,6]:
		for prefix:String in ["NewPockets","ContinuePockets"]:
			var b:=find_child(prefix+str(n),true,false) as Button
			if is_instance_valid(b):b.disabled=true
	if is_instance_valid(pocket_picker):
		for name_:String in ["CrossroadsContinueVersion1","CrossroadsContinueVersion2","CrossroadsContinueVersion3","CrossroadsContinueVersion4","CrossroadsCancelPicker"]:
			var b:=pocket_picker.find_child(name_,true,false) as Button
			if is_instance_valid(b):b.disabled=true
	finish_pocket_continue.call_deferred(count,ver,expected_sha)

func finish_pocket_continue(count:int,ver:int,expected_sha:String):
	await get_tree().process_frame
	if not pocket_busy or not title_active:return
	if orientation_suspended or not SaveScope.count_allowed(count):
		pocket_busy=false;_show_lab_menu();return
	var slot=Versions.slot(ver,count)
	var raw:Dictionary=slot.read_slot()
	var decoded:Dictionary=Versions.view(ver).decode(raw.get("text","")) if raw.get("ok",false) and raw.get("text","").sha256_text()==expected_sha else {}
	if not slot._valid_payload(decoded) or Versions.version(decoded.get("bot"))!=ver:
		pocket_last_load={"ok":false,"error":"invalid or cross-layout/version slot"};pocket_busy=false;_show_lab_menu();lab_status.text="不能讀取存檔，原資料保留";return
	pocket_busy=false
	release_pocket_title_art()
	var ok:=_mount_regional_verified(decoded,ver)
	if ok:ok=_finish_regional_restore()
	pocket_last_load={"ok":ok,"sha":raw.text.sha256_text(),"version":ver}
	if not ok:_show_lab_menu();lab_status.text="不能重建對局，原存檔保留"

func restore_lab_text(text:String)->bool:
	if not super.restore_lab_text(text):return false
	return _finish_regional_restore()
func restore_lab_witness(_w,_count:int,_sha:String)->bool:return false

func _finish_regional_restore()->bool:
	if not mount_player_pause() or not match_paused or not Versions.live_view(self):
		set_process(false)
		return false
	pause_ui.show_load_result()
	pause_ui.mode_label.text="已讀取"+Versions.lineage(Versions.version(bots))
	# Rebuild deliberately stops processing. Re-arm the normal frame
	# cadence only after the verified paused model and real pause controls
	# are restored. _process returns while match_paused, so no ticks run
	# until the player's ordinary Resume action removes that gate.
	set_process(true)
	return true

const CivicWarden=preload("res://frontier_v14_civic_tall_warden_v2.gd")
const CivicAsh=preload("res://frontier_v14_civic_tall_ash.gd")
const GatewayArt=preload("res://frontier_v16_crossroads_warden_gatecourt.gd")
const AshBastion=preload("res://frontier_v16_crossroads_ash_bastion.gd")
const GuardTower=preload("res://frontier_v15_civic_crossroads_barracks_guard_tower.gd")
const TimberGarrison=preload("res://frontier_v20_timber_garrison_compound.gd")
var civic_guard_tower=GuardTower.new()
var civic_ready:=false
var gateway_art_ready:=false
var ash_bastion_ready:=false
var civic_faces:Dictionary={}
func compact_town_court_enabled()->bool:return false
func compact_curtain_art_enabled()->bool:return false
func civic_current(c:Vector2i)->bool:
	return visible_now(c) and sim._visible(seat,c)
func civic_full(k:int)->bool:
	if not _lab_scope() or not civic_current(sim.players[k].keep):return false
	var cells:Array=sim.civic_keep_footprint(k)
	if cells.is_empty():return false
	for c:Vector2i in cells:
		if not civic_current(c):return false
	return true
func civic_mount(use_gateway:bool=false,use_timber_ash:bool=false)->bool:
	if not _lab_scope() or not Versions.map_scope(sim) or staff_overview:return false
	# Defence in depth: callers cannot choose new Ash in historical V1/V2.
	ash_bastion_ready=use_timber_ash and sim.get_script()==Versions.TimberModel and AshBastion.prepare()
	if use_timber_ash and not ash_bastion_ready:push_warning("Timber Ash matte bastion art closed: "+AshBastion.reason)
	if not ash_bastion_ready and not CivicAsh.prepare():return false
	# Same actual prior Warden fallback on missing art. A qualification
	# run must prove gateway_art_ready, not confuse fallback with upgrade.
	gateway_art_ready=use_gateway and GatewayArt.prepare()
	if use_gateway and not gateway_art_ready:push_warning("Crossroads gatecourt art closed: "+GatewayArt.reason)
	if not gateway_art_ready and not CivicWarden.prepare():return false
	for p:Dictionary in sim.players:
		var h:Node3D=keep_views[p.seat]
		var old:=h.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
		var old_paving:=h.get_node_or_null("OccupiedPaving") as MeshInstance3D
		if old==null or old_paving==null:return false
		var material:Material=old_paving.material_override
		for i:int in old.mesh.get_surface_count():old.set_surface_override_material(i,null)
		old.mesh=(GatewayArt.mesh if gateway_art_ready else CivicWarden.mesh) if p.team==0 else (AshBastion.mesh if ash_bastion_ready else CivicAsh.mesh)
		for i:int in old.mesh.get_surface_count():old.set_surface_override_material(i,null)
		old.global_transform=CurtainCompound.seat_transform(sim.map,p.keep,p.entry,CELL)
		old_paving.free()
		var new_paving:=Precinct.cell_mesh(h,sim.map,sim.civic_keep_footprint(p.seat),CELL,.031,true,Precinct.FLOOR)
		new_paving.name="OccupiedPaving";new_paving.material_override=material
		for label:Node in h.find_children("*","Label3D",true,false):label.position.y=4.45
	civic_ready=true
	return true
func civic_gate_art():
	if not civic_ready or title_active:return
	for p:Dictionary in sim.players:
		var h:Node3D=keep_views[p.seat]
		var complete:=civic_full(p.seat)
		var m:=h.get_node("LicensedCompleteCastle") as MeshInstance3D
		m.visible=complete and bool(seen_keeps.get(p.seat,false))
		var contact:Variant=get("product_landscape")
		var blended:bool=complete and m.visible and p.hp>0. and contact!=null and contact.courtyard_ready(p.seat)
		h.get_node("OccupiedPaving").visible=complete and not blended
		for label:Node in h.find_children("*","Label3D",true,false):label.visible=complete
func stronghold_at(cell:Vector2i,ground:Vector3,ray:Vector3)->int:
	if not civic_ready or not _lab_scope():return -1
	var chosen:=-1;var best:=INF
	for p:Dictionary in sim.players:
		if not civic_full(p.seat) or p.hp<=0.:continue
		var m:=keep_views[p.seat].get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
		var distance:=triangle_hit(m,ground-ray*10.,ground)
		if distance<best:best=distance;chosen=p.seat
	if chosen>=0:return chosen
	if not civic_current(cell):return -1
	var logical:int=sim.civic_keep_at(seat,cell)
	return logical if logical>=0 and civic_current(sim.players[logical].keep) else -1
func triangle_hit(m:MeshInstance3D,start:Vector3,end:Vector3)->float:
	if m==null or m.mesh==null or not m.is_visible_in_tree():return INF
	var a:=m.to_local(start);var b:=m.to_local(end)
	if m.mesh.get_aabb().intersects_segment(a,b)==null:return INF
	if not civic_faces.has(m.mesh):civic_faces[m.mesh]=m.mesh.get_faces()
	var faces:PackedVector3Array=civic_faces[m.mesh]
	var best:=INF
	for i:int in range(0,faces.size(),3):
		var hit:Variant=Geometry3D.segment_intersects_triangle(a,b,faces[i],faces[i+1],faces[i+2])
		if hit!=null:best=minf(best,start.distance_to(m.to_global(hit)))
	return best

func refresh_stronghold_markers():
	civic_guard_tower.present(self)
	if not civic_ready:super.refresh_stronghold_markers();return
	civic_gate_art()
	var ray:Vector3=-camera.global_transform.basis.z
	for a in sim.people.values():
		if a.seat!=seat or not units.has(a.id):continue
		var unit:Node3D=units[a.id]
		var at:=unit.position+Vector3.UP*.52
		var occluded:=false
		if a.hp>0 and unit.visible and not staff_overview:
			for h in keep_views.values():
				if triangle_hit(h.get_node_or_null("LicensedCompleteCastle"),at-ray*10.,at)<INF:occluded=true;break
			if not occluded:
				for i in facilities:
					var s:Dictionary=sim.sites[i]
					if not visible_now(s.pos):continue
					if s.kind=="watchtower" and Lookout.occludes(facilities[i].model,at,ray):occluded=true;break
					if s.kind=="storehouse" and compact_unified_mechanics_active() and StorehouseArt.occludes(facilities[i].model,at,ray):occluded=true;break
					var candidate:Node3D=facilities[i].model
					var authentic:=candidate!=null and candidate.has_meta("compact_architecture_paid_footprint")
					if (sim.production_halls_enabled() or authentic) and s.kind in ["barracks","stable"] and HallArt.occludes(candidate,at,ray):occluded=true;break
					if s.kind in ["housing","farm","market"] and TownArt.occludes(facilities[i].model,at,ray):occluded=true;break
		if not own_keep_markers.has(a.id) and occluded:
			var marker:=Label3D.new()
			marker.name="OwnOccludedKeepActor_%d"%a.id
			marker.text="◆";marker.billboard=BaseMaterial3D.BILLBOARD_ENABLED
			marker.no_depth_test=true;marker.font=locale.body;marker.font_size=30;marker.pixel_size=.017
			marker.modulate=Color("#f6e6b2");marker.outline_size=4
			world.add_child(marker);own_keep_markers[a.id]=marker
		if own_keep_markers.has(a.id):
			var marker:Label3D=own_keep_markers[a.id]
			marker.position=at;marker.visible=occluded
