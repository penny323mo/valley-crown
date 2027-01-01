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
	_native_foundation_touch_hide()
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
	if chosen not in [Versions.NEW,Versions.TIMBER]:return false
	var next=TimberInitial.fresh(count) if chosen==Versions.TIMBER else InitialTemplate.fresh(count)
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
	bots=Versions.TimberAI.new(sim,seat,1) if chosen==Versions.TIMBER else FreshAI.new(sim,seat,1)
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
	for actor in sim.r435_exposed_people():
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
	if not r.get("ok",false) or ver not in [Versions.OLD,Versions.NEW,Versions.TIMBER] or Versions.version(r.bot)!=ver or not Versions.controller(r.model,r.bot) or not Precinct.ready() or not GrandControls.assets_ready() or not StorehouseArt.prepare():return false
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
	if not native_repeat_kind.is_empty():
		# The existing same-kind armed button must keep its original cancel
		# transition; unrelated commands retire this explicit repeat mode.
		var original_cancel:String={"housing":"grand_house","farm":"grand_farm","watchtower":"watchtower_build"}.get(native_repeat_kind,native_repeat_kind)
		_native_repeat_clear(action!=original_cancel)
	if action=="rematch" and _lab_scope() and sim.winner>=0 and Versions.version(bots)==Versions.TIMBER:
		var count:=lab_count;var wide:=lab_wide
		_show_lab_menu();next_variant=Versions.TIMBER;start_lab(count,wide);return
	super.command(action)

# Exact native local foundation preview (4P, Duel and R102). Amber is current
# locally clear only, red is currently visible physical obstruction.
# This Node2D is read-only canvas ink, never an input Control or authority.
const NativeFoundationTile=preload("res://frontier_team_role_occupancy.gd")

var native_foundation_touch_ink
var native_foundation_touch_key:Array=[]
var native_foundation_touch_receipt:Dictionary={}

func _native_foundation_route()->bool:return false
func _native_foundation_hud():return null
func _native_foundation_reason(_kind:String,_center:Vector2i,_ids:Array)->String:return ""

# Local read-only economics, distinct from per-cell red obstruction ink.
# Only exact native4/6 and ordinary housing; no new build permission.
func native_housing_funds_shortfall()->int:
	if OS.has_feature("web") or not _native_foundation_route() or sim==null or sim.players.size() not in [4,6] or not has_method("_r334_exact_native_product_count") or int(call("_r334_exact_native_product_count")) not in [4,6] or sim.open_identity not in ["v17_civic_crossroads_timber_model_4p_v1","v102_parallel_fronts_equal_neutral_model_v1"]:return 0
	var spec:Dictionary=sim._building_spec("housing")
	var cost:Array=spec.get("cost",[])
	var bank:Array=sim.bank(seat)
	if cost.size()!=3 or bank.size()!=3 or cost[0]!=0 or cost[2]!=0:return 0
	return maxi(0,int(cost[1])-int(bank[1]))

func _native_foundation_touch_scope()->bool:
	return not OS.has_feature("web") and _native_foundation_route() and get_tree().current_scene==self and is_processing_unhandled_input() and not get_viewport().gui_disable_input and not get_viewport().disable_3d and not match_paused and not orientation_suspended and not match_menu_open() and not expanded_map_open() and debrief==null and sim.winner<0 and not rally_mode and construction_retreat_actor<0 and placement_ui_kind(pending) and touch.positions.size()==1 and r_touch_raw_ids.size()==1 and r_touch_raw_ids.has(touch.positions.keys()[0]) and not touch.boxing and not touch.cancel_until_clear and _native_foundation_hud()!=null and _native_foundation_hud().active(self)

func _native_foundation_touch_hide():
	if is_instance_valid(native_foundation_touch_ink):
		native_foundation_touch_ink.hide()
		native_foundation_touch_ink.polygons.clear()
		native_foundation_touch_ink.set_process(false)
	native_foundation_touch_key.clear()
	native_foundation_touch_receipt.clear()

func _native_foundation_touch_update():
	if not _native_foundation_touch_scope():
		_native_foundation_touch_hide();return
	var at:Vector2=touch.positions.values()[0]
	if not get_viewport().get_visible_rect().has_point(at):
		_native_foundation_touch_hide();return
	var center:Vector2i=cell_at(ground_on_screen(at))
	var ids:Array=picked_units().duplicate()
	var key:Array=[sim.get_instance_id(),sim.ticks,pending,center,at,ids,camera.global_transform,camera.size,get_viewport().get_visible_rect()]
	if native_foundation_touch_key==key and is_instance_valid(native_foundation_touch_ink) and native_foundation_touch_ink.visible:return
	_native_foundation_touch_hide()
	# Existing HUD excludes actual STOP/buttons, including a clipped child.
	if _native_foundation_hud()._worker_world_exclusions().any(func(r):return Rect2(r[0],r[1],r[2],r[3]).has_point(at)):return
	if not sim.role_masks.has(pending) or sim.map.distance(center)>=sim.map.radius:return
	if not visible_now(center) or not sim._visible(seat,center):return
	# Reserved-pad authority has a different validated footprint; no new
	# open-ground preview or acceptance claim on that route.
	if pending in ["barracks","stable"] and center in sim.map.seats[seat].yards:return
	var cells:Array[Vector2i]=sim.site_footprint(pending,center)
	if cells.is_empty() or cells.size()>128 or not cells.all(func(c):return sim.map.distance(c)<sim.map.radius and visible_now(c) and sim._visible(seat,c)):return
	var tile:Array[Vector2]=NativeFoundationTile.vertices(sim.map)
	var rows:Array=[];var blocked_count:int=0
	for c:Vector2i in cells:
		var causes:Array[String]=[]
		if sim.map.artery_cells.has(c):causes.append("reserved_road")
		if not sim.map.can_walk(c):causes.append("terrain_or_stock")
		elif not sim._free(c) or sim.live_flag_stock_at(c):causes.append("fixture")
		for a:Dictionary in sim.r435_exposed_people():
			if a.pos==c and sim.construction_actor_blocks(pending,a):causes.append("occupied");break
		if not causes.is_empty():blocked_count+=1
		var polygon:=PackedVector2Array()
		for vertex:Vector2 in tile:polygon.append(camera.unproject_position(where(c)+Vector3(vertex.x,.03,vertex.y)))
		rows.append({"cell":c,"polygon":polygon,"blocked":not causes.is_empty(),"causes":causes})
	# Purely local current public reason, never calls build/route-search/pay.
	var reason:String=_native_foundation_reason(pending,center,ids)
	if not is_instance_valid(native_foundation_touch_ink):
		native_foundation_touch_ink=load("res://frontier_native_foundation_touch_ink.gd").new()
		native_foundation_touch_ink.name="NativeFourTouchFoundationInk"
		native_foundation_touch_ink.host=self
		native_foundation_touch_ink.process_mode=Node.PROCESS_MODE_ALWAYS
		add_child(native_foundation_touch_ink)
	native_foundation_touch_ink.font=locale.body
	native_foundation_touch_ink.polygons=rows
	native_foundation_touch_ink.anchor=at
	native_foundation_touch_ink.hint=("地基局部清晰｜放手確認" if reason.is_empty() else reason)+"｜未付款"
	var housing_shortfall:int=native_housing_funds_shortfall() if pending=="housing" else 0
	if housing_shortfall>0 and blocked_count==0:
		# Amber is local geometry only; no path/territorial/legal assertion.
		# If other known denial exists, preserve that original reason.
		if reason.contains("資源不足") or reason.contains("木材差"):
			native_foundation_touch_ink.hint="地基局部無障礙｜欠%d木｜未付款"%housing_shortfall
	native_foundation_touch_key=key
	native_foundation_touch_receipt={"kind":pending,"center":center,"actual_polygons":rows.duplicate(true),"blocked_count":blocked_count,"local_reason":reason,"full_current_footprint_visible":true,"local_clear_only":blocked_count==0 and reason.is_empty(),"native_legal_permission_claimed":false,"native_paid":false}
	if housing_shortfall>0:
		native_foundation_touch_receipt["actual_housing_wood_shortfall"]=housing_shortfall
		native_foundation_touch_receipt["local_physical_cells_clear"]=blocked_count==0
		native_foundation_touch_receipt["actual_hint"]=native_foundation_touch_ink.hint
	native_foundation_touch_ink.show();native_foundation_touch_ink.set_process(true);native_foundation_touch_ink.queue_redraw()

func _input(event:InputEvent):
	super._input(event)
	# A GUI-consumed second finger must immediately retire the live ink.
	if event is InputEventScreenTouch and (r_touch_raw_ids.size()!=1 or touch.cancel_until_clear):_native_foundation_touch_hide()

func _unhandled_input(event:InputEvent):
	super._unhandled_input(event)
	if event is InputEventScreenTouch or event is InputEventScreenDrag:_native_foundation_touch_update()

func set_match_paused(paused:bool,background:bool=false):
	if paused and not native_repeat_kind.is_empty():_native_repeat_clear(true)
	super.set_match_paused(paused,background)
	if paused:_native_foundation_touch_hide()

# R341 exact six R218 authored housing roof only; inherited native
# refresh/input/gameplay remain untouched. Queue a bounded post-frame
# optional art job after R46 current native route publication.
const R341HouseThatch=preload("res://frontier_r341_six_house_thatch.gd")
var r341_house_thatch
var r341_house_thatch_queued:bool=false
const R345BarracksMasonry=preload("res://frontier_r345_six_paid_barracks_masonry.gd")
var r345_barracks_masonry
const R350SixOre=preload("res://frontier_r350_six_native_ore.gd")
var r350_six_ore
func refresh(delta:float):
	super.refresh(delta)
	_native_foundation_touch_update()
	if get_script().resource_path=="res://frontier_r46_parallel_fronts_view.gd" and not r341_house_thatch_queued:
		r341_house_thatch_queued=true
		call_deferred("_r341_house_thatch_tick")

func _r341_house_thatch_tick():
	r341_house_thatch_queued=false
	if r341_house_thatch==null:r341_house_thatch=R341HouseThatch.new()
	r341_house_thatch.tick(self)
	if r345_barracks_masonry==null:r345_barracks_masonry=R345BarracksMasonry.new()
	r345_barracks_masonry.tick(self)
	if r350_six_ore==null:r350_six_ore=R350SixOre.new()
	r350_six_ore.tick(self)

func r341_house_thatch_receipt()->Dictionary:
	return r341_house_thatch.receipt(self) if r341_house_thatch!=null else {}

func r345_barracks_masonry_receipt()->Dictionary:
	return r345_barracks_masonry.receipt(self) if r345_barracks_masonry!=null else {}

func r350_six_ore_receipt()->Dictionary:
	return r350_six_ore.receipt(self) if r350_six_ore!=null else {}


# Native repeat construction is a temporary player presentation action only:
# the ordinary point() path still owns every placement, fee and builder.
# Its visible switch attaches to the actual armed target row, never the
# collapsed command grid. No synthetic orders or persistent queue state.
var native_repeat_button:Button
var native_repeat_kind:=""
var native_repeat_model:int=0
var native_repeat_selection:Array=[]
var native_repeat_used:Array[int]=[]
var native_repeat_receipt:Dictionary={}

func _native_repeat_scope()->bool:
	if OS.has_feature("web") or not _native_foundation_route() or not is_instance_valid(sim) or sim.players.size() not in [4,6] or get_tree().current_scene!=self or not is_processing_unhandled_input() or get_viewport().gui_disable_input or get_viewport().disable_3d:return false
	return not staff_overview and not title_active and not transition_pending and not match_paused and not orientation_suspended and not match_menu_open() and not expanded_map_open() and debrief==null and sim.winner<0 and sim._can_order(seat) and not rally_mode and construction_retreat_actor<0 and not is_instance_valid(realm_lobby.layer) and pending in ["housing","farm","barracks","stable","watchtower"] and _native_foundation_hud()!=null and _native_foundation_hud().active(self)

func _native_repeat_workers()->Array[int]:
	var result:Array[int]=[]
	for id:int in picked_units():
		var a:Dictionary=sim._actor(seat,id,true)
		if a.is_empty() or a.mode=="build" or id in native_repeat_used or id in result or not visible_now(a.pos) or not sim._visible(seat,a.pos):continue
		result.append(id)
	return result

func _native_repeat_available(kind:String,quantity:int)->bool:
	var spec:Dictionary=sim._building_spec(kind)
	var cost:Array=spec.get("cost",[])
	var bank:Array=sim.bank(seat)
	if quantity<1 or cost.size()!=3 or bank.size()!=3:return false
	if kind=="housing" and sim.housing_count(seat)+quantity>MatchModel.GRAND_MAX_HOUSES:return false
	if kind=="farm" and (sim.players[seat].age<2 or sim.farm_count(seat)+quantity>MatchModel.MAX_FARMS):return false
	if kind=="watchtower" and (not sim.watchtower_enabled() or sim.players[seat].age<2 or sim.watchtower_count(seat)+quantity>MatchModel.WATCHTOWER_MAX):return false
	for i:int in 3:
		if bank[i]<cost[i]*quantity:return false
	return true

func _native_repeat_active()->bool:
	if native_repeat_kind.is_empty() or not _native_repeat_scope() or pending!=native_repeat_kind or native_repeat_model!=sim.get_instance_id() or native_repeat_selection!=picked_units() or _native_repeat_workers().is_empty():return false
	# Never hand a new site to a previously used builder that has since
	# completed/left its project, because the original authority chooses
	# the first eligible selected worker. Stop rather than retarget it.
	for id:int in native_repeat_used:
		var a:Dictionary=sim._actor(seat,id,true)
		if not a.is_empty() and a.mode!="build":return false
	return _native_repeat_available(pending,1)

func _native_repeat_clear(cancel_pending:bool=false):
	if cancel_pending and is_instance_valid(sim) and native_repeat_model==sim.get_instance_id() and not native_repeat_kind.is_empty() and pending==native_repeat_kind:
		var kind:String=pending
		pending=""
		status="已停止連建；已付款工程保留。"
		placement_ui_cancel(kind)
	native_repeat_kind="";native_repeat_model=0;native_repeat_selection.clear();native_repeat_used.clear()

func _native_repeat_safe()->bool:
	var b:=native_repeat_button
	if not _native_repeat_scope() or not touch.positions.is_empty() or not is_instance_valid(b) or not b.is_visible_in_tree() or b.disabled or b.get_parent()!=compact_grid_target_row:return false
	var hud=_native_foundation_hud()
	var safe:Rect2=hud.root.get_meta("r70_hud_safe_rect",Rect2())
	var rr:Rect2=b.get_global_rect()
	if not safe.has_area() or not safe.encloses(rr):return false
	var clip:Rect2=rr
	var node:Node=b.get_parent()
	while is_instance_valid(node):
		if node is Control and node.clip_contents:clip=clip.intersection(node.get_global_rect())
		node=node.get_parent()
	if minf(clip.size.x,clip.size.y)*hud.cached_css_scale<44.-.01:return false
	for other in [hud.header,hud.status_dock,hud.nav,hud.pause,hud.map,hud.expand,hud.feedback,compact_grid_target_button]:
		if is_instance_valid(other) and other.is_visible_in_tree() and other.get_global_rect().intersects(rr):return false
	return true

func _native_repeat_toggle():
	if not _native_repeat_safe():return
	if _native_repeat_active():
		_native_repeat_clear(true)
		compact_grid_present()
		_r102_reflow()
		return
	if _native_repeat_workers().size()<2 or not _native_repeat_available(pending,2):return
	native_repeat_kind=pending
	native_repeat_model=sim.get_instance_id()
	native_repeat_selection=picked_units().duplicate()
	native_repeat_used.clear()
	native_repeat_receipt={"kind":native_repeat_kind,"selection":native_repeat_selection.duplicate(),"placements":[]}
	status="連建中｜每點一次空地，單獨支付一座建築。"
	placement_ui_arm(pending)
	compact_grid_present()
	_r102_reflow()

func compact_grid_present():
	if not native_repeat_kind.is_empty() and not _native_repeat_active():_native_repeat_clear(true)
	super.compact_grid_present()
	var active:bool=_native_repeat_active()
	var offer:bool=_native_repeat_scope() and is_instance_valid(compact_grid_target_row) and compact_grid_target_row.is_visible_in_tree() and (active or (_native_repeat_workers().size()>=2 and _native_repeat_available(pending,2)))
	if not offer:
		if is_instance_valid(native_repeat_button):native_repeat_button.hide();native_repeat_button.disabled=true
		return
	var hud=_native_foundation_hud()
	var scale:float=maxf(.01,hud.cached_css_scale)
	var side:float=ceilf(maxf(54.,44./scale))
	var fs:int=ceili(maxf(16.,14./scale))
	var fee:Array=sim._building_spec(pending).cost
	var parts:Array[String]=[]
	for i:int in fee.size():
		if fee[i]>0:parts.append("%d%s"%[fee[i],["糧","木","鐵"][i]])
	var price:String="每座 "+" ".join(parts)
	var caption:String=("%s\n%s"%["停止連建" if active else "連續建造",price])
	var text_width:float=0.
	for line:String in caption.split("\n"):text_width=maxf(text_width,locale.body.get_string_size(line,HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x)
	var wanted:=Vector2(ceilf(maxf(maxf(side,96./scale),text_width+22.)),ceilf(maxf(side,locale.body.get_height(fs)*2.+10.)))
	# An extreme safe-area width may not fit an additional target-row
	# button. Keep the original cancel reachable, do not advertise
	# a repeat action that cannot be physically tapped.
	var safe:Rect2=hud.root.get_meta("r70_hud_safe_rect",Rect2())
	var required_width:float=compact_grid_target_label.get_combined_minimum_size().x+compact_grid_target_button.get_combined_minimum_size().x+wanted.x+2.*compact_grid_target_row.get_theme_constant("separation")+hud.commands.get_theme_stylebox("panel").get_minimum_size().x
	if not safe.has_area() or required_width>safe.size.x:
		if active:
			_native_repeat_clear(true)
			super.compact_grid_present()
		if is_instance_valid(native_repeat_button):native_repeat_button.hide();native_repeat_button.disabled=true
		return
	if not is_instance_valid(native_repeat_button) or native_repeat_button.get_parent()!=compact_grid_target_row:
		if is_instance_valid(native_repeat_button):native_repeat_button.hide();native_repeat_button.queue_free()
		var b:=Button.new()
		b.name="NativeRepeatBuild"
		locale.button(b)
		b.mouse_filter=Control.MOUSE_FILTER_STOP
		b.focus_mode=Control.FOCUS_NONE
		hud_decorate(b)
		b.pressed.connect(_native_repeat_toggle)
		native_repeat_button=b
		compact_grid_target_row.add_child(b)
	if not native_repeat_button.is_pressed():
		if native_repeat_button.text!=caption:native_repeat_button.text=caption
		if native_repeat_button.custom_minimum_size!=wanted:native_repeat_button.custom_minimum_size=wanted
		if native_repeat_button.get_theme_font_size("font_size")!=fs:native_repeat_button.add_theme_font_size_override("font_size",fs)
	native_repeat_button.tooltip_text="%s；每次放手只付款一座，分配不同村民；停止後保留已付款工程。"%price
	native_repeat_button.disabled=false
	native_repeat_button.show()

func point(screen:Vector2):
	if native_repeat_kind.is_empty():
		super.point(screen)
		return
	if not _native_repeat_active():
		_native_repeat_clear(true)
		compact_grid_present()
		return
	var kind:String=pending
	var before:int=sim.sites.size()
	var bank:Array=sim.bank(seat)
	var workers:Array[int]=_native_repeat_workers()
	var fee:Array=sim._building_spec(kind).cost.duplicate()
	super.point(screen)
	if sim.sites.size()==before and pending==kind:return # rejected ordinary plot, no new authority
	if sim.sites.size()!=before+1 or not pending.is_empty():
		_native_repeat_clear(false)
		return
	var site:Dictionary=sim.sites[before]
	var actual:Array=sim.bank(seat)
	if site.owner!=seat or site.kind!=kind or site.builder not in workers or site.builder in native_repeat_used or actual!=[bank[0]-fee[0],bank[1]-fee[1],bank[2]-fee[2]]:
		_native_repeat_clear(false)
		return
	native_repeat_used.append(site.builder)
	native_repeat_receipt.placements.append({"site":before,"builder":site.builder,"kind":kind,"position":site.pos,"before":bank,"after":actual,"fee":fee})
	# Rearm only the next explicit ordinary placement, never a hidden
	# simulation queue. The already paid site keeps its real builder.
	if _native_repeat_workers().is_empty() or not _native_repeat_available(kind,1):
		var housing_shortfall:int=native_housing_funds_shortfall() if kind=="housing" else 0
		if housing_shortfall>0 and sim.housing_count(seat)<MatchModel.GRAND_MAX_HOUSES:
			# Previous placement truly paid. The next one is not even armed;
			# report the real missing wood, not a misleading bad map plot.
			status="已付款建造民居；連建停止，下一座欠%d木。已付款工程保留。"%housing_shortfall
			placement_ui_feedback["short"]="已付款｜下一座欠%d木"%housing_shortfall
			placement_ui_feedback["detail"]=status
		_native_repeat_clear(false)
		return
	pending=kind
	status="已付款建造%s｜連建中，請再點空地。"%facility_name(kind)
	placement_ui_arm(kind)
	placement_ui_feedback["short"]="已付款｜續點空地"
