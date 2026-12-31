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
	if action=="rematch" and _lab_scope() and sim.winner>=0 and Versions.version(bots)==Versions.TIMBER:
		var count:=lab_count;var wide:=lab_wide
		_show_lab_menu();next_variant=Versions.TIMBER;start_lab(count,wide);return
	super.command(action)

# Exact native local foundation preview (4P, Duel and R102). Amber is current
# locally clear only, red is currently visible physical obstruction.
# This Node2D is read-only canvas ink, never an input Control or authority.
const NativeFoundationTile=preload("res://frontier_team_role_occupancy.gd")
class NativeFoundationTouchInk extends Node2D:
	var polygons:Array=[]
	var hint:String=""
	var font:Font
	var anchor:=Vector2.ZERO
	var host:Node
	func _draw():
		for row:Dictionary in polygons:
			var poly:PackedVector2Array=row.polygon
			var blocked:bool=row.blocked
			draw_colored_polygon(poly,Color(.88,.19,.12,.34) if blocked else Color(.97,.73,.27,.19))
			var edge:PackedVector2Array=poly.duplicate();edge.append(poly[0])
			draw_polyline(edge,Color(1.,.31,.24,.94) if blocked else Color(.98,.81,.44,.9),1.6,true)
		if font!=null and not hint.is_empty():
			var size:Vector2=font.get_string_size(hint,HORIZONTAL_ALIGNMENT_LEFT,-1.,16)+Vector2(12,10)
			var bounds:Rect2=get_viewport_rect()
			var pos:=Vector2(clampf(anchor.x-size.x*.5,bounds.position.x,maxf(bounds.position.x,bounds.end.x-size.x)),clampf(anchor.y-size.y-38.,bounds.position.y,maxf(bounds.position.y,bounds.end.y-size.y)))
			draw_rect(Rect2(pos,size),Color("#17251eea"))
			draw_string(font,pos+Vector2(6,20),hint,HORIZONTAL_ALIGNMENT_LEFT,-1.,16,Color("#f2dfad"))
	func _process(_delta:float):
		# Active ink also retires if the parent cannot refresh (pause,
		# orientation change, native input suspension or title transition).
		if not is_instance_valid(host):
			hide();polygons.clear();set_process(false)
		elif not host._native_foundation_touch_scope():
			host._native_foundation_touch_hide()

var native_foundation_touch_ink:NativeFoundationTouchInk
var native_foundation_touch_key:Array=[]
var native_foundation_touch_receipt:Dictionary={}

func _native_foundation_route()->bool:return false
func _native_foundation_hud():return null
func _native_foundation_reason(_kind:String,_center:Vector2i,_ids:Array)->String:return ""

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
		for a:Dictionary in sim.people.values():
			if a.pos==c and sim.construction_actor_blocks(pending,a):causes.append("occupied");break
		if not causes.is_empty():blocked_count+=1
		var polygon:=PackedVector2Array()
		for vertex:Vector2 in tile:polygon.append(camera.unproject_position(where(c)+Vector3(vertex.x,.03,vertex.y)))
		rows.append({"cell":c,"polygon":polygon,"blocked":not causes.is_empty(),"causes":causes})
	# Purely local current public reason, never calls build/route-search/pay.
	var reason:String=_native_foundation_reason(pending,center,ids)
	if not is_instance_valid(native_foundation_touch_ink):
		native_foundation_touch_ink=NativeFoundationTouchInk.new()
		native_foundation_touch_ink.name="NativeFourTouchFoundationInk"
		native_foundation_touch_ink.host=self
		native_foundation_touch_ink.process_mode=Node.PROCESS_MODE_ALWAYS
		add_child(native_foundation_touch_ink)
	native_foundation_touch_ink.font=locale.body
	native_foundation_touch_ink.polygons=rows
	native_foundation_touch_ink.anchor=at
	native_foundation_touch_ink.hint=("地基局部清晰｜放手確認" if reason.is_empty() else reason)+"｜未付款"
	native_foundation_touch_key=key
	native_foundation_touch_receipt={"kind":pending,"center":center,"actual_polygons":rows.duplicate(true),"blocked_count":blocked_count,"local_reason":reason,"full_current_footprint_visible":true,"local_clear_only":blocked_count==0 and reason.is_empty(),"native_legal_permission_claimed":false,"native_paid":false}
	native_foundation_touch_ink.show();native_foundation_touch_ink.set_process(true);native_foundation_touch_ink.queue_redraw()

func _input(event:InputEvent):
	super._input(event)
	# A GUI-consumed second finger must immediately retire the live ink.
	if event is InputEventScreenTouch and (r_touch_raw_ids.size()!=1 or touch.cancel_until_clear):_native_foundation_touch_hide()

func _unhandled_input(event:InputEvent):
	super._unhandled_input(event)
	if event is InputEventScreenTouch or event is InputEventScreenDrag:_native_foundation_touch_update()

func set_match_paused(paused:bool,background:bool=false):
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
