extends "res://frontier_v9_roster_preview_view.gd"
## Fresh typed no-save preview only. Parent R002 old route remains exact.
## Reuse real V7 field-console hierarchy and R002 placement/wood volume,
## never set old V9 slot predicate or replace any paid command callback.
const RecoveryWood=preload("res://frontier_v9_woodland_volume.gd")
var _pocket_restoring:bool=false
var lab_console_volume_count:int=0
var lab_console_original_count:int=0

func _console_active()->bool:
	return _lab_scope() and not staff_overview

# Existing dark field console builds genuine stacked resource labels,
# compact unit inspector and retractable existing command grid. No new
# polling, action nodes or displayed imitation of a paid command.
func fortified_field_hud_active()->bool:return _console_active() and r109_command_folio()
func placement_ui_active()->bool:return _console_active()

# Selecting a unit does not cover the neighbouring unit you're trying to
# select. Direct orders remain direct; explicit existing command tab
# reopens the same real buttons. Facility selection opens its train deck.
func compact_grid_after_selection():
	if not _console_active():super.compact_grid_after_selection();return
	if compact_grid_retract_enabled() and selected_facility>=0:
		compact_grid_want_open=true

func rebuild_map_view(profile:String,dev_map:String,restored:Dictionary={})->bool:
	if not restored.is_empty() and (not _pocket_restoring or not _lab_scope() or restored.get("model")!=sim or restored.get("bot")==null):return false
	var ok:=super.rebuild_map_view(profile,dev_map,restored)
	if not ok or not _console_active():return ok
	# Apply the exact R002 volume transform to the actual stored mature
	# woodland mesh only when source envelope and existing fit gate agree.
	# Ordinary refresh chooses it only in fully current-visible full masks;
	# unknown pixels use the existing fog-aware original mesh unchanged.
	lab_console_volume_count=0;lab_console_original_count=0
	for id:int in resource_views:
		var pile:Dictionary=sim.stock[id]
		if pile.kind!=1 or pile.owner<0 or id not in sim.players[pile.owner].stocks:continue
		for piece:Node in resource_views[id]:
			if not piece is MeshInstance3D or not piece.has_meta("belt_photo_mesh") or not piece.has_meta("mature_grove_amount"):continue
			lab_console_original_count+=1
			var photo:Mesh=piece.get_meta("belt_photo_mesh")
			if not photo is ArrayMesh:continue
			var volume:Dictionary=RecoveryWood.derive(photo)
			if volume.is_empty() or not BeltPhotoPine.fits_stock(self,pile.pos,volume.mesh):continue
			piece.set_meta("v9_original_photo_mesh",photo)
			piece.set_meta("v9_volume_record",volume)
			piece.set_meta("belt_photo_mesh",volume.mesh)
			lab_console_volume_count+=1
	# Same existing authoritative rendering/visibility and conditional mesh
	# switch; no manual visible state or player knowledge mutations.
	_r334_native_leave_button()
	refresh(0.0)
	return true

# R305 six-only contextual paid work. Existing native selection, build,
# queue/rally handlers and all model rules remain the sole authority.
# This shared ancestor changes behavior only for the exact R218 six view.
func _r305_six_paid_context()->bool:
	return get_script()!=null and get_script().resource_path=="res://frontier_r46_parallel_fronts_view.gd" and _lab_scope() and sim!=null and sim.has_method("r218_identity") and sim.r218_identity() and sim.players.size()==6 and seat==0 and not staff_overview and not title_active and not transition_pending and not orientation_suspended and not match_paused and debrief==null and not match_menu_open() and not expanded_map_open() and sim.winner<0 and is_instance_valid(camera)

# Product feedback only: both exact native six identities share paid
# open-ground authority. Keep R218-only queue/card behavior scoped.
func _open_placement_feedback_context()->bool:
	if _r305_six_paid_context():return true
	return get_script()!=null and get_script().resource_path=="res://frontier_r46_parallel_fronts_view.gd" and _lab_scope() and sim!=null and sim.has_method("parallel_identity_matches") and sim.parallel_identity_matches() and sim.players.size()==6 and seat==0 and not staff_overview and not title_active and not transition_pending and not orientation_suspended and not match_paused and debrief==null and not match_menu_open() and not expanded_map_open() and sim.winner<0 and is_instance_valid(camera)

func _r305_rejection(short:String,detail:String)->Dictionary:
	return {"short":short,"detail":detail}

func _r305_open_build_reason(kind:String,cell:Vector2i,workers:Array)->Dictionary:
	# Used for a genuinely rejected exact open-ground command (no fee/site
	# change) or an existing local preview; no legal acceptance claim. Never call a mutating validation, path search or pay.
	if not visible_now(cell) or not sim._visible(seat,cell):return _r305_rejection("先開視野","地點目前不可見")
	if not sim.role_masks.has(kind):return _r305_rejection("未解鎖","該建築尚未解鎖")
	var footprint:Array[Vector2i]=sim.site_footprint(kind,cell)
	if footprint.is_empty() or not footprint.all(func(q):return sim.map.distance(q)<sim.map.radius and visible_now(q) and sim._visible(seat,q)):
		return _r305_rejection("先開視野","地基未完全可見或超出地圖")
	var eligible:Array=[]
	for id:int in workers:
		var a:Dictionary=sim._actor(seat,id,true)
		if not a.is_empty() and a.mode!="build":eligible.append(a)
	if eligible.is_empty():return _r305_rejection("選空閒村民","需要未在施工嘅村民")
	var spec:Dictionary=sim._building_spec(kind)
	if spec.is_empty():return _r305_rejection("未解鎖","該建築尚未解鎖")
	var bank:Array=sim.bank(seat);var cost:Array=spec.cost
	var names:Array[String]=["糧食","木材","鐵礦"];var missing:Array[String]=[]
	for i:int in mini(3,mini(bank.size(),cost.size())):
		if bank[i]<cost[i]:missing.append("%s差%d"%[names[i],cost[i]-bank[i]])
	if not missing.is_empty():return _r305_rejection("資源不足","資源不足："+ "、".join(missing))
	if kind in ["farm","market","watchtower","storehouse"] and sim.players[seat].age<2:return _r305_rejection("第二時代","需要第二時代")
	if kind=="housing" and sim.housing_count(seat)>=sim.GRAND_MAX_HOUSES:return _r305_rejection("房屋已滿","房屋已達數量上限")
	if kind=="farm" and sim.farm_count(seat)>=sim.MAX_FARMS:return _r305_rejection("農田已滿","農田已達數量上限")
	if kind=="market" and sim.market_count(seat)>=1:return _r305_rejection("市場已滿","市場已達數量上限")
	if kind=="watchtower" and sim.watchtower_count(seat)>=sim.WATCHTOWER_MAX:return _r305_rejection("塔已滿","瞭望塔已達數量上限")
	if kind=="storehouse":
		if not sim.storehouse_enabled():return _r305_rejection("未解鎖","倉庫尚未解鎖")
		if sim.storehouse_count(seat)>=sim.STOREHOUSE_MAX:return _r305_rejection("倉庫已滿","倉庫已達數量上限")
		if eligible.all(func(a):return a.cargo>0):return _r305_rejection("先交貨","建倉庫前村民要先交貨")
		if not sim._visible_source_near(seat,cell):return _r305_rejection("靠近資源","倉庫需靠近自己現時可見嘅資源")
	if kind=="woodlot" and not sim.woodlot_available(seat):return _r305_rejection("未解鎖","未符合林場解鎖條件")
	if kind=="siege_workshop" and not sim.siege_workshop_available(seat):return _r305_rejection("未解鎖","未符合攻城工場解鎖條件")
	if sim.map.profile_id in ["spacious","stronghold"] and footprint.any(func(q):return sim.map.artery_cells.has(q)):
		return _r305_rejection("避開道路","地基覆蓋保留道路；向旁邊移")
	if sim.map.distance(cell-sim.players[seat].entry)<=sim.map.yard_radius+1 and not sim._clears_home_drive(sim.players[seat],footprint):
		return _r305_rejection("避開城門","地基覆蓋主城出入通道")
	if footprint.any(func(q):return not sim.map.can_walk(q)):return _r305_rejection("地形阻擋","地基有不可通行地形或資源")
	if footprint.any(func(q):return not sim._free(q) or sim.live_flag_stock_at(q)):return _r305_rejection("地基有障礙","地基與現有障礙重疊")
	for a:Dictionary in sim.r435_exposed_people():
		if a.hp>0. and a.pos in footprint:return _r305_rejection("單位擋路","可見地基有單位佔用，請移開")
	# Unknown path/contact/neutral territory constraints remain generic:
	# never guess a hidden obstruction or suggest a restricted build radius.
	return {}

func point(screen:Vector2):
	var kind:String=str(pending)
	var inspect:bool=_open_placement_feedback_context() and placement_ui_kind(kind) and not rally_mode and construction_retreat_actor<0
	var cell:=Vector2i.ZERO;var workers:Array=[];var count:int=0;var bank:Array=[]
	if inspect:
		cell=cell_at(ground_on_screen(screen))
		workers=picked_units().duplicate();count=sim.sites.size();bank=sim.bank(seat)
		# Reserved pad route has separate native semantics and feedback.
		if kind in ["barracks","stable"] and cell in sim.map.seats[seat].yards:inspect=false
	super.point(screen)
	if not inspect or not _open_placement_feedback_context() or sim.sites.size()!=count or sim.bank(seat)!=bank or pending!=kind or placement_ui_feedback.get("state","")!="rejected":return
	var reason:Dictionary=_r305_open_build_reason(kind,cell,workers)
	if reason.is_empty():return
	status=reason.detail+"。未付款。"
	placement_ui_feedback["short"]="未付款｜"+reason.short
	placement_ui_feedback["detail"]=status

func refresh_realm_card(summary:String):
	super.refresh_realm_card(summary)
	if not _r305_six_paid_context() or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or not resource_inspection_info.is_empty() or not is_instance_valid(realm_card) or not realm_card.is_visible_in_tree() or not is_instance_valid(realm_card_hint):return
	# Existing native cards already show active queue head on 4P. Give the
	# exact six player the paid slot count even when empty, and the current
	# actual rally setting, without replacing or arming the existing button.
	if selected_facility>=0 and selected_facility<sim.sites.size():
		var s:Dictionary=sim.sites[selected_facility]
		if s.owner!=seat or s.kind not in ["barracks","stable","siege_workshop"] or not s.done or not sim.can_edit_rally(seat,selected_facility) or not visible_now(s.pos) or not sim._visible(seat,s.pos) or s.queue.size()>4:return
		var head_text:String="待訓練"
		if not s.queue.is_empty():
			var item:Dictionary=s.queue[0]
			head_text=unit_name(item.kind)+" "+(str(ceili(item.left))+"秒" if item.left>0. else "待出兵")
		var rally_text:String="集合點已設" if s.has("rally") else "未設集合點"
		hint_label.text=head_text+"｜"+str(s.queue.size())+"/4\n"+rally_text
		sync_realm_card_hint()
		realm_card_hint.tooltip_text=head_text+"；實際已付款隊列 "+str(s.queue.size())+"/4。"+rally_text+"。"
		return
	if picked_units().size()!=1 or selected_facility>=0:return
	var worker:Dictionary=sim._actor(seat,int(picked_units()[0]),true)
	if worker.is_empty() or worker.mode!="build" or worker.job<0 or worker.job>=sim.sites.size():return
	var s:Dictionary=sim.sites[worker.job]
	if s.owner!=seat or s.done or s.get("replanting",false) or s.get("hp",1.)<=0. or s.builder!=worker.id or not visible_now(s.pos) or not sim._visible(seat,s.pos):return
	var spec:Dictionary=sim._building_spec(s.kind)
	var duration:float=float(spec.get("seconds",0.));var left:float=float(s.get("remaining",-1.))
	if duration<=0. or left<0. or left>duration:return
	var percent:int=floori(clampf(1.-left/duration,0.,1.)*100.)
	var phase:String="交貨後施工" if worker.cargo>0 else ("前往工地" if worker.pos!=worker.goal else "施工中")
	# Remaining work time is not travel ETA; actual native progress only.
	hint_label.text=facility_name(s.kind)+" "+str(percent)+"%\n"+phase+"｜餘"+str(ceili(left))+"秒工程"
	sync_realm_card_hint()
	realm_card_hint.tooltip_text="已付款。"+facility_name(s.kind)+" "+str(percent)+"%。"+phase+"；實際剩餘工程 "+str(ceili(left))+"秒（不含路程）。"

# R334: the inherited generic map-switch overlay has dead commands in
# all three exact typed product views. Reuse the existing real pause
# and confirmed return flow; never try to open an unsupported map/save.
func _r334_exact_native_product_count()->int:
	if get_script()==null or not is_inside_tree() or get_tree().current_scene!=self or title_active or staff_overview or not _lab_scope() or sim==null or seat!=0:return 0
	var path:String=get_script().resource_path
	var count:int=2 if path=="res://frontier_r62_duel_art_view.gd" else (4 if path=="res://frontier_r51_spacing_view.gd" else (6 if path=="res://frontier_r46_parallel_fronts_view.gd" else 0))
	return count if count>0 and lab_count==count and sim.players.size()==count else 0

func _r334_native_leave_button():
	if _r334_exact_native_product_count()==0 or not is_instance_valid(match_menu_root):return
	var b:=match_menu_root.find_child("RealmMatchMenu",true,false) as Button
	if b==null:return
	# Same short two-character label, original native button and callback.
	# The existing R70/R301 phone safe-area geometry remains unchanged.
	b.text="離開"
	b.tooltip_text="返回主選單（需確認）"

func open_match_menu():
	var count:int=_r334_exact_native_product_count()
	if count==0:super.open_match_menu();return
	if transition_pending or match_paused or orientation_suspended or expanded_map_open() or match_menu_open() or debrief!=null or sim.winner>=0 or not is_instance_valid(pause_ui):return
	var method:String="_request_duel_title" if count==2 else ("_request_spacing_title" if count==4 else "_request_parallel_title")
	if not has_method(method) or not pause_ui.has_method("ask"):return
	# Actual existing pause lifecycle resets gestures; its existing own
	# view handler shows the original explicit no-save / saved-record
	# warning and Cancel/Confirm. No direct route switch or automatic save.
	toggle_match_pause()
	if match_paused:call(method)

func command(action:String):
	# The V9 ancestor's old debrief-title command calls _show_lab_menu
	# directly, bypassing actual 2/6 router return. Exact product debriefs
	# must go through the existing per-view return method instead.
	if action=="debrief_title" and _r334_exact_native_product_count()!=0 and sim.winner>=0 and debrief!=null and not transition_pending:
		return_to_launch_title()
		return
	super.command(action)

func refresh_result():
	super.refresh_result()
	if _r334_exact_native_product_count()==0 or sim.winner<0 or debrief==null or not is_instance_valid(debrief.layer):return
	var again:=debrief.layer.find_child("DebriefRematch",true,false) as Button
	var title:=debrief.layer.find_child("DebriefTitle",true,false) as Button
	# The only real shared next-match entry is the main menu. Do not show
	# a second button which suggests unsupported immediate rematch.
	if again!=null and title!=null:
		again.hide()
		title.text="返回主選單"
