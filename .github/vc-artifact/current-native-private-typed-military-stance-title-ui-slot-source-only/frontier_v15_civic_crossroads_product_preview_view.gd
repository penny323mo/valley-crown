extends "res://frontier_v9_pocket_console_restore_base.gd"
## Explicit separate fresh no-slot pocket scenario; not old V9/Openlands.
const FlagModel=preload("res://frontier_v15_civic_crossroads_match.gd")
const FlagAI=preload("res://frontier_v15_civic_crossroads_bounded_ai.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const TimberInitial=preload("res://frontier_v17_civic_crossroads_timber_initial.gd")
var next_variant:int=Versions.NEW
const FreshAI=preload("res://frontier_v16_civic_crossroads_affordable_ai.gd")
const InitialTemplate=preload("res://frontier_v15_civic_crossroads_initial_template.gd")
func _lab_scope()->bool:
	return SaveScope.ordinary_active_for(self) and lab_ready and sim!=null and Versions.map_scope(sim) and sim.roster_enabled() and sim.satellite_enabled() and realm_difficulty=="normal"

## Exact typed guarded route only; not old V9/ordinary Openlands.
func exact_open_pad_fallback_active()->bool:
	return SaveScope.enabled() and _lab_scope() and lab_wide and not staff_overview

func _show_lab_menu():
	set_process(false);lab_ready=false;title_active=true;lab_count=0
	if is_instance_valid(world):remove_child(world);world.queue_free()
	for level in get_children():
		if level is CanvasLayer:remove_child(level);level.queue_free()
	world=null;pause_ui=null;debrief=null;bots=null
	lab_menu=CanvasLayer.new();lab_menu.name="PrivatePocketFlagMenu";add_child(lab_menu)
	var root:=ColorRect.new();root.color=Color("#15211b");lab_menu.add_child(root);root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var box:=VBoxContainer.new();root.add_child(box);box.set_anchors_preset(Control.PRESET_CENTER);box.offset_left=-345;box.offset_right=345;box.offset_top=-210;box.offset_bottom=210;box.add_theme_constant_override("separation",12)
	var title:=Label.new();locale.label(title,"title");title.text="霧谷王旗｜外圍據點";title.add_theme_font_size_override("font_size",39);title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;box.add_child(title)
	lab_status=Label.new();locale.label(lab_status);lab_status.text="全新大型資源地圖，據點提供有限視野｜不儲存";lab_status.add_theme_font_size_override("font_size",22);lab_status.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;box.add_child(lab_status)
	for wide:bool in [true]:
		var row:=HBoxContainer.new();row.add_theme_constant_override("separation",12);box.add_child(row)
		for n:int in [2,4,6]:
			var b:=Button.new();b.name="NewPockets"+str(n);locale.button(b);b.text="據點 "+str(n)+"人";b.custom_minimum_size=Vector2(216,78);b.size_flags_horizontal=Control.SIZE_EXPAND_FILL;row.add_child(b)
			b.pressed.connect(start_lab.bind(n,wide))

func start_lab(count:int,wide:bool)->bool:
	if not SaveScope.enabled() or not wide or not SaveScope.count_allowed(count) or not title_active or transition_pending:return false
	if not Precinct.ready() or not GrandControls.assets_ready() or not StorehouseArt.prepare() or not ResourceLoader.exists("res://ui/storehouse.svg"):
		lab_error="required recovered game art unavailable";lab_status.text=lab_error;return false
	var chosen:int=next_variant
	next_variant=Versions.NEW
	if not Versions.new_allowed(count,chosen):return false
	var next=Versions.fresh_stance(count) if chosen==Versions.STANCE else (TimberInitial.fresh(count) if chosen==Versions.TIMBER else InitialTemplate.fresh(count))
	if next==null or not next.roster_enabled():
		lab_error="typed Crossroads setup rejected";lab_status.text="地圖未通過";return false
	set_process(false)
	if sim!=null and sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
	sim=next;realm_difficulty="normal";lab_count=count;lab_wide=wide;lab_ready=true;lab_error=""
	# Parent view renderer/HUD uses actual model, but do not create its old
	# typed bot/old save UI. Install exact new bot before first process tick.
	enable_bots=false
	var ok:=rebuild_map_view("grand_estates_realm","stronghold")
	if not ok:
		lab_ready=false;_show_lab_menu();return false
	bots=Versions.StanceAI.new(sim,seat,1) if chosen==Versions.STANCE else (Versions.TimberAI.new(sim,seat,1) if chosen==Versions.TIMBER else FreshAI.new(sim,seat,1))
	enable_bots=true
	if not _lab_scope() or not Versions.controller(sim,bots) or not bots._selected(1) or is_instance_valid(pause_ui.save_button):
		lab_error="new runtime scope rejected";_show_lab_menu();return false
	if is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="外圍據點｜不儲存"
	set_process(true)
	return true

func refresh_sight():
	var sources:Array=[]
	for ally in sim.players:
		if ally.hp>0.0 and sim.allied(seat,ally.seat):
			sources.append([ally.entry,10])
			sources.append([ally.entry,-1,ally.seat])
	for actor in sim.people.values():
		if actor.hp>0.0 and sim.players[actor.seat].hp>0.0 and sim.allied(seat,actor.seat):
			sources.append([actor.pos,8])
	for center:Vector2i in sim.tower_sight_sources(seat):sources.append([center,MatchModel.WATCHTOWER_SIGHT])
	if _lab_scope():
		for center:Vector2i in sim.pocket_flag_sight_sources(seat):sources.append([center,FlagModel.FLAG_LOCAL_SIGHT])
	if sources==sight_sources:return
	sight_sources=sources
	# Source list retains its ordinary exact order; model state stays
	# untouched. Only the final union can dirty texture work.
	if not dirty_sight.apply(sources,sim.map,sim.home_sight_indices):return
	sight_now=dirty_sight.now
	sight_then=dirty_sight.explored
	var sight_image:=Image.create_from_data(sim.map.width,sim.map.width,false,Image.FORMAT_R8,dirty_sight.pixels)
	sight_texture.update(sight_image)
	terrain_art.update_soft_sight(sight_image)
	update_map_bitmap()


# Separate fresh-scene restore entry, not a generic legacy slot.
# Existing title/save routes untouched; no ordinary Save/Continue button
# exposed before explicit candidate qualification.
const SaveScope=preload("res://frontier_v15_civic_crossroads_product_save_scope.gd")
const SaveView=preload("res://frontier_v15_civic_crossroads_product_view_checkpoint.gd")
const RegionalLoadWitness=preload("res://frontier_v10_regional_product_load_witness.gd")
func restore_lab_text(text:String)->bool:
	if not SaveScope.enabled() or not title_active or transition_pending or staff_overview or _pocket_restoring:return false
	var ver:=Versions.envelope_version(text)
	if ver==0:return false
	var r:Dictionary=Versions.view(ver).decode(text)
	return _mount_regional_verified(r,ver)
func restore_lab_witness(_w,_count:int,_sha:String)->bool:return false

func _mount_regional_verified(r:Dictionary,ver:int=0)->bool:
	if not r.get("ok",false) or not Versions.continue_allowed(r.model.players.size(),ver) or Versions.version(r.bot)!=ver or not Versions.controller(r.model,r.bot) or not Precinct.ready() or not GrandControls.assets_ready() or not StorehouseArt.prepare():return false
	set_process(false)
	sim=r.model;realm_difficulty="normal";lab_count=sim.players.size();lab_wide=true;lab_ready=true;lab_error=""
	enable_bots=true
	_pocket_restoring=true
	var ok:=rebuild_map_view("grand_estates_realm","stronghold",r)
	_pocket_restoring=false
	if not ok or not _lab_scope() or not match_paused or not Versions.controller(sim,bots) or Versions.version(bots)!=ver or not sight_now==r.current or not sight_then==r.explored:
		lab_ready=false;_show_lab_menu();return false
	return true

func preview_worker_tap_scope()->bool:
	return SaveScope.enabled() and exact_open_pad_fallback_active()

## Ordinary no-args V5/V3 predicates remain available on the original Team
## view only. Product uses its own exact typed controller and separate V3
## slot, same effective regional behavior as explicit private V2.
func compact_v2_ui_enabled()->bool:return false
func compact_v2_slot_active()->bool:return false
func compact_v3_debug_ui_enabled()->bool:return false
func compact_v3_product_entry_enabled()->bool:return false
func compact_v3_ui_enabled()->bool:return false
func compact_v3_product_match_active()->bool:return false
func compact_v3_slot_active()->bool:return false
func compact_v4_ui_enabled()->bool:return false
func compact_v4_product_entry_enabled()->bool:return false
func compact_v4_product_match_active()->bool:return false
func compact_v4_slot_active()->bool:return false
func compact_v5_ui_enabled()->bool:return false
func compact_v5_slot_active()->bool:return false
func compact_v6_ui_enabled()->bool:return false
func compact_v6_slot_active()->bool:return false
func compact_v7_ui_enabled()->bool:return false
func compact_v7_slot_active()->bool:return false
func compact_v8_ui_enabled()->bool:return false
func compact_v8_slot_active()->bool:return false
func compact_v9_ui_enabled()->bool:return false
func compact_v9_slot_active()->bool:return false

func refresh_result():
	super.refresh_result()
	if _lab_scope() and sim.winner>=0 and Versions.version(bots) in [Versions.OLD,Versions.TIMBER] and is_instance_valid(debrief):
		var again:=debrief.layer.find_child("DebriefRematch",true,false) as Button
		if is_instance_valid(again):again.text="再戰（木材前線）" if Versions.version(bots)==Versions.TIMBER else "再戰（新版）"

func command(action:String):
	if action in ["military_stop","military_defend"]:
		_issue_current_stance(action);return
	if action=="rematch" and _lab_scope() and sim.winner>=0 and Versions.version(bots)==Versions.STANCE:
		var n:=lab_count;var w:=lab_wide
		_show_lab_menu();next_variant=Versions.STANCE;start_lab(n,w);return
	if action=="rematch" and _lab_scope() and sim.winner>=0 and Versions.version(bots)==Versions.TIMBER:
		var count:=lab_count;var wide:=lab_wide
		_show_lab_menu();next_variant=Versions.TIMBER;start_lab(count,wide);return
	super.command(action)

func current_stance_selected_ids()->Array:
	if sim==null or sim.get_script()!=Versions.StanceModel or not Versions.StanceGate.count_allowed(sim.players.size()) or not sim.current_military_stance_scope() or not _lab_scope() or staff_overview or title_active or transition_pending or orientation_suspended or match_paused or debrief!=null or match_menu_open() or expanded_map_open() or selected_facility>=0 or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or sim.winner>=0:return []
	var ids:Array=picked_units().duplicate()
	if ids.is_empty():return []
	var seen:Dictionary={}
	for id:int in ids:
		var a:Dictionary=sim._actor(seat,id)
		if seen.has(id) or a.is_empty() or a.kind not in ["spear","bow","horse","armour","siege_crew"] or a.cargo!=0 or not sim._visible(seat,a.pos) or not visible_now(a.pos):return []
		seen[id]=true
	ids.sort()
	return ids
func _issue_current_stance(action:String):
	if action not in ["military_stop","military_defend"]:return
	var ids:Array=current_stance_selected_ids()
	if ids.is_empty():return
	var kind:String="stop" if action=="military_stop" else "defend"
	# All actor predicates preflight above, same synchronous model tick.
	for id:int in ids:
		if not sim.set_military_stance(seat,id,kind):push_error("Current stance preflight contradiction");return
	status=("已下停止指令" if kind=="stop" else "已下防守指令")+" %d"%ids.size()
	refresh(0.)
