extends "res://frontier_v15_civic_crossroads_product_field_hud_view.gd"
## Private scene only; all game state, slot and command handlers remain in
## exact R031. New presentation nodes only (no public launcher change).
const Console=preload("res://frontier_v9_pocket_tactical_console.gd")
const CommandTable=preload("res://frontier_v17_crossroads_command_table.gd")
var command_table_hold:=false
func _crossroads_console_plan()->Dictionary:
	return CommandTable.plan(self,Console.layout(self))
const CssBattleMetrics=preload("res://frontier_v10_regional_product_css_metrics.gd")
const CIVIC_CSS_PRODUCT="res://frontier_v15_civic_crossroads_product_landscape_view.gd"
var console_plan:Dictionary={}
var console_root:Control
var console_header:Panel
var console_rail:Panel
var console_context_frame:Panel
var console_restore_visuals:Dictionary={}
var console_layout_key:Array=[]
var fold_identity:=0
var console_parking:Control
var console_page_label:Label
var console_prev:Button
var console_next:Button
var console_commands:Array[Button]=[]
var stance_buttons:Array[Button]=[]
var console_page:int=0
var console_signature:Array=[]
var console_context:Array=[]
var console_queued:=false
var console_active:=false
var console_styled:=false
var console_base:Dictionary={}
var console_paged:=false
# Scoped presentation-only outcome from the real existing ground dispatcher.
# No order queue, paid changes, resource transfer or save schema.
var move_feedback:Dictionary={}
var move_feedback_probe:=false
var move_feedback_attempt:Dictionary={}
# Web-only metrics cache: actual window/visible bounds key, bounded retry
# if the browser backing and viewport resize have not committed together.
var css_battle_metrics_key:Array=[]
var css_battle_metrics_cache:Dictionary={}
var css_battle_metrics_last_ms:int=-1000
var css_console_waiting:=false
var css_console_restore_queued:=false

func _css_battle_scope()->bool:
	return OS.has_feature("web") and get_script()!=null and get_script().resource_path==CIVIC_CSS_PRODUCT and SaveScope.enabled() and _lab_scope() and not staff_overview and not title_active

func regional_css_battle_metrics()->Dictionary:
	if not _css_battle_scope():return {}
	var vp:=get_viewport()
	var window:=get_window()
	if not is_instance_valid(vp) or not is_instance_valid(window):return CssBattleMetrics.fail("viewport_pending")
	var key:Array=[window.size,vp.get_visible_rect(),vp.get_stretch_transform().get_scale().abs()]
	var now:=Time.get_ticks_msec()
	if key==css_battle_metrics_key and now-css_battle_metrics_last_ms<250:
		return css_battle_metrics_cache
	css_battle_metrics_key=key
	css_battle_metrics_last_ms=now
	# Exact Civic scope checked; reuse unchanged shared validator and DOM sampler.
	# Do not widen the legacy Regional for_view exact path gate.
	var text:Variant=JavaScriptBridge.eval(CssBattleMetrics.DOM_SAMPLE,true)
	css_battle_metrics_cache=CssBattleMetrics.validate_sample(vp.get_stretch_transform().get_scale().abs(),vp.get_visible_rect(),window.size,text)
	return css_battle_metrics_cache

func gesture_pixel_scale()->float:
	# Only the real touch classifier uses this CSS distance. Preserve
	# marker display, world projection, logical pointer and camera/pinch.
	if _css_battle_scope():
		var measured:=regional_css_battle_metrics()
		if measured.get("ok",false) and measured.get("mode","")=="web-css":
			var sc:Vector2=measured.scale
			return minf(sc.x,sc.y)
	return super.gesture_pixel_scale()

func _css_portrait_blocked()->bool:
	if not _css_battle_scope():return false
	var dims:=get_viewport().get_visible_rect().size
	return orientation_suspended or (dims.x>0. and dims.y>dims.x)

func restore_css_console(identity:int):
	# Only a CSS layout retirement/uncommitted initial measurement asks
	# for a remount, never a targeting/cancel semantic retirement.
	if not is_inside_tree():
		css_console_restore_queued=false
		return
	await get_tree().process_frame
	if not console_scene_identity(identity):return
	css_console_restore_queued=false
	if not css_console_waiting or console_active or not _css_battle_scope() or _css_portrait_blocked():return
	if not pending.is_empty() or rally_mode or construction_retreat_actor>=0:return
	var next:=_crossroads_console_plan()
	if next.is_empty():return
	console_base.clear()
	console_restore_visuals.clear()
	console_plan=next
	mount_console()
	if console_active:
		css_console_waiting=false
		if has_method("_mount_civic_role_controls"):call("_mount_civic_role_controls")
		queue_console()
func reflow_guarded_pause():
	if not _css_battle_scope():
		super.reflow_guarded_pause();return
	if not SaveScope.enabled() or not _lab_scope() or title_active or not is_instance_valid(pause_ui) or pause_ui.get_script()!=PlayerPause:return
	var measured:=regional_css_battle_metrics()
	if measured.get("ok",false):field_hud_layout=FieldHUD.layout_pause(self,measured.scale)

func movement_feedback_enabled()->bool:
	return SaveScope.enabled() and _lab_scope() and not staff_overview and not title_active and not match_paused and debrief==null

# Explicit scene disposal only, not compact-grid fallback or rotation.
# Parent removes the entire CanvasLayer on title or rebuilt match. Do
# not call the live fallback retirement here: that reparents controls
# and refreshes the currently bound sim, which may already be the new
# model by the time rebuild_map_view starts.
func discard_console_scene_lifetime():
	if is_instance_valid(console_root) and console_root.resized.is_connected(queue_console):
		console_root.resized.disconnect(queue_console)
	if is_inside_tree() and get_tree().process_frame.is_connected(settle_console_fold):
		get_tree().process_frame.disconnect(settle_console_fold)
	console_active=false;console_queued=false;console_styled=false;console_paged=false
	css_console_waiting=false;css_console_restore_queued=false
	fold_identity=0
	console_commands.clear();console_signature.clear();console_context.clear()
	console_base.clear();console_restore_visuals.clear();console_layout_key.clear();console_plan.clear()
	console_root=null;console_header=null;console_rail=null;console_context_frame=null
	console_parking=null;console_page_label=null;console_prev=null;console_next=null
func console_scene_identity(identity:int)->bool:
	return is_inside_tree() and is_instance_valid(console_root) and not console_root.is_queued_for_deletion() and console_root.is_inside_tree() and console_root.get_instance_id()==identity
func make_ui():
	css_battle_metrics_key.clear();css_battle_metrics_cache.clear();css_battle_metrics_last_ms=-1000
	css_console_waiting=false;css_console_restore_queued=false
	move_feedback.clear();move_feedback_attempt.clear();move_feedback_probe=false
	console_active=false;console_queued=false;console_styled=false;console_paged=false
	console_commands.clear();console_signature.clear();console_context.clear();console_base.clear();console_restore_visuals.clear();console_layout_key.clear()
	stance_buttons.clear()
	super.make_ui()
	if sim!=null and sim.get_script()==Versions.StanceModel and Versions.StanceGate.count_allowed(sim.players.size()) and is_instance_valid(compact_action_grid):
		for row:Array in [["停止","military_stop","CurrentMilitaryStop"],["防守","military_defend","CurrentMilitaryDefend"]]:
			var stance_button:=order_button(row[0],row[1]);stance_button.name=row[2];compact_grid_add(stance_button,compact_action_grid);stance_button.hide();stance_buttons.append(stance_button)
	if not SaveScope.enabled() or not _lab_scope() or not is_instance_valid(compact_action_grid):return
	console_root=r102_command.get_parent() as Control
	if not is_instance_valid(console_root):return
	for b:Node in compact_action_grid.get_children():
		if b is Button:console_commands.append(b)
	if _css_battle_scope() and not console_root.resized.is_connected(queue_console):console_root.resized.connect(queue_console,CONNECT_DEFERRED)
	console_plan=_crossroads_console_plan()
	if console_plan.is_empty():
		if _css_battle_scope():
			css_console_waiting=true
			queue_console()
		return
	mount_console()
	queue_console()
func mount_console():
	if console_active:return
	var header:=find_child("TeamHeader",true,false) as PanelContainer
	var nav:=find_child("RealmNavigationDock",true,false) as PanelContainer
	var status:=find_child("RealmMatchStatusColumn",true,false) as Control
	var home:=find_child("TeamHome",true,false) as Button
	var menu:=find_child("RealmMatchMenu",true,false) as Button
	if not is_instance_valid(header) or not is_instance_valid(nav) or not is_instance_valid(status) or not is_instance_valid(home) or not is_instance_valid(menu):return
	# Keep exact original parent hierarchy: GrandControls._fold_space()
	# needs TeamHeader -> ledger -> [three resources, original status],
	# and visible RealmNavigationDock. Reparenting them disables the real
	# existing population/city toggle (observed actual native HOLD).
	var controls:Array[Control]=[compact_grid_tabs,compact_grid_heading,compact_action_grid,compact_grid_target_row,compact_grid_reopen]
	for c:Control in controls:
		if not is_instance_valid(c):return
		console_base[c]={"parent":c.get_parent(),"index":c.get_index()}
		remember_visual(c)
	for c:Control in [header,nav,status,home,menu,grand_controls.economy_toggle]:
		remember_visual(c)
	if grand_controls.unified_header_active:
		# Capture original full (unfolded) geometry, not the transient
		# shrunken resource strip, for exact fallback.
		console_restore_visuals[header].offsets[2]=grand_controls.unified_original_right
		console_restore_visuals[header].offsets[3]=grand_controls.r109_original_bottom
	for k:int in range(3):
		var tile:=find_child("ResourceLedger"+str(k),true,false) as Control
		if not is_instance_valid(tile):return
		remember_visual(tile)
	for c:Control in [map_panel,map_expand_button,r102_feedback,hint_label.get_parent(),hint_label,realm_card_icon,realm_card_health,realm_card_value,realm_card_title,realm_card_hint,compact_grid_close]:
		remember_visual(c)
	for b:Button in console_commands:
		remember_visual(b)
		for n:Node in b.find_children("*","Control",true,false):remember_visual(n as Control)
	for n:Node in compact_grid_tabs.get_children():
		if n is Control:remember_visual(n as Control)
	console_base[realm_card_value]={"parent":realm_card_value.get_parent(),"index":realm_card_value.get_index()}
	var header_host:=Console.crust(console_root,"TacticalLedgerFrame");console_header=header_host
	console_root.move_child(console_header,header.get_index())

	console_rail=Console.crust(console_root,"TacticalCommandRail")
	console_root.move_child(console_rail,r102_command.get_index())
	console_context_frame=Console.crust(console_root,"TacticalContextStrip")
	console_root.move_child(console_context_frame,r102_command.get_index())
	compact_grid_heading.reparent(console_context_frame,false)
	for c:Control in [compact_grid_tabs,compact_action_grid,compact_grid_target_row,compact_grid_reopen]:c.reparent(console_rail,false)
	r102_command.hide()
	console_parking=Control.new();console_parking.name="WholePageParking";console_parking.mouse_filter=Control.MOUSE_FILTER_IGNORE;console_rail.add_child(console_parking);console_parking.hide()
	console_page_label=Label.new();console_page_label.name="ActualCommandPage";locale.label(console_page_label);console_page_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT;console_page_label.mouse_filter=Control.MOUSE_FILTER_IGNORE;console_context_frame.add_child(console_page_label)
	console_prev=page_button("PreviousCommandPage","上頁",-1)
	console_next=page_button("NextCommandPage","下頁",1)
	compact_grid_tabs.add_child(console_prev);compact_grid_tabs.add_child(console_next)
	console_active=true
	if not console_root.resized.is_connected(queue_console):console_root.resized.connect(queue_console,CONNECT_DEFERRED)
	var role_stack:=realm_card_icon.get_parent().get_parent() as VBoxContainer
	if is_instance_valid(role_stack):
		realm_card_value.reparent(role_stack,false);realm_card_value.set_anchors_preset(Control.PRESET_TOP_LEFT)
		realm_card_value.custom_minimum_size=Vector2(0.,23.);realm_card_health.custom_minimum_size=Vector2(36.,12.)
		realm_card_title.add_theme_color_override("font_color",Console.IVORY);realm_card_hint.add_theme_color_override("font_color",Console.MUTED)
	console_signature.clear()
func page_button(name_:String,caption:String,step:int)->Button:
	var b:=Button.new();b.name=name_;b.text=caption;locale.button(b);b.focus_mode=Control.FOCUS_NONE
	b.pressed.connect(change_console_page.bind(step))
	return b
func restore_console_buttons():
	for i:int in range(console_commands.size()):
		var b:=console_commands[i]
		if not is_instance_valid(b) or b.get_parent()==compact_grid_target_row:continue
		if b.get_parent()!=compact_action_grid:b.reparent(compact_action_grid,false)
		compact_action_grid.move_child(b,mini(i,compact_action_grid.get_child_count()-1))
	console_paged=false
func change_console_page(step:int):
	if CommandTable.REVIEW_CANDIDATE and has_method("_restore_command_table_now"):call("_restore_command_table_now")
	if not console_active or not compact_action_grid.visible or match_paused or not pending.is_empty() or rally_mode or construction_retreat_actor>=0:return
	console_page=maxi(0,console_page+step)
	console_signature.clear()
	present_console_page()
	queue_console()
func compact_grid_present():
	if CommandTable.REVIEW_CANDIDATE and (not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or not compact_grid_want_open) and has_method("_restore_command_table_now"):call("_restore_command_table_now")
	if not console_active:
		super.compact_grid_present();return
	var targeting:=not pending.is_empty() or rally_mode or construction_retreat_actor>=0
	if targeting:
		# Parent requires actual original button in grid to own arm/cancel.
		if console_paged:restore_console_buttons()
		console_signature.clear()
	super.compact_grid_present()
	if not targeting:present_console_page()
	else:
		console_prev.hide();console_next.hide();console_page_label.hide()
		if compact_action_grid.visible:retire_console();return
	queue_console()
func present_console_page():
	if not console_active or console_plan.is_empty():return
	# Exact R113 order: preserve live targeting and restore the same original
	# Cancel button through authoritative cleanup before any page reparent.
	if not pending.is_empty() or rally_mode or construction_retreat_actor>=0:return
	if is_instance_valid(compact_grid_target_button):compact_grid_restore_target()
	var context:Array=[deck_category,selected_facility,picked_units().duplicate()]
	var active:Array[Button]=[]
	for b:Button in console_commands:
		if is_instance_valid(b) and b.visible:active.append(b)
	if console_context!=context:console_page=0;console_context=context
	var cap:int=console_plan.cards
	var pages:=maxi(1,ceili(float(active.size())/float(cap)))
	console_page=clampi(console_page,0,pages-1)
	var signature:Array=[context,console_page,cap,compact_action_grid.visible]
	for b:Button in active:signature.append(b.get_instance_id())
	if signature!=console_signature:
		console_signature=signature
		var wanted:Array=active.slice(console_page*cap,mini(active.size(),(console_page+1)*cap))
		for b:Button in console_commands:
			if not is_instance_valid(b) or b.get_parent()==compact_grid_target_row:continue
			var target:Control=compact_action_grid if b in wanted or not b.visible else console_parking
			if b.get_parent()!=target:b.reparent(target,false)
		for b:Button in wanted:compact_action_grid.move_child(b,compact_action_grid.get_child_count()-1)
		console_paged=true
	compact_action_grid.columns=cap
	console_prev.visible=pages>1;console_next.visible=pages>1
	console_prev.disabled=console_page<=0;console_next.disabled=console_page>=pages-1
	console_page_label.visible=compact_action_grid.visible
	console_page_label.text="%d/%d"%[console_page+1,pages]
func _r102_reflow():
	if console_active:queue_console()
	else:
		super._r102_reflow()
		if css_console_waiting:queue_console()
func queue_console():
	if not is_instance_valid(console_root) or console_root.is_queued_for_deletion() or not console_root.is_inside_tree():return
	if not console_active:
		if css_console_waiting and _css_battle_scope() and not css_console_restore_queued and is_instance_valid(console_root):
			css_console_restore_queued=true
			restore_css_console.call_deferred(console_root.get_instance_id())
		return
	if console_queued:return
	console_queued=true
	apply_console.call_deferred(console_root.get_instance_id())
func apply_console(identity:int):
	# Old deferred callbacks must not clear a newly mounted scene's latch.
	if not console_scene_identity(identity):return
	console_queued=false
	if not console_active or title_active:return
	# Existing real portrait guard already blocks touch and pauses a
	# running match. Keep the mounted battle nodes under that guard so
	# rotation back can reflow, rather than destroy pages/callbacks.
	if _css_portrait_blocked():return
	var next:=_crossroads_console_plan()
	# Narrow/too-short fallback retains original controls. A later actual
	# valid CSS resize can recover this presentation without changing orders.
	if next.is_empty():
		if _css_battle_scope():css_console_waiting=true
		retire_console();return
	var plan_changed:=next!=console_plan
	console_plan=next
	var p:=console_plan;var sc:Vector2=p.scale;var slots:Array=p.slots
	var visible_signature:Array=[p,compact_action_grid.visible,compact_grid_target_row.visible,compact_grid_reopen.visible,deck_category,console_page,console_signature,pause_ui.open_button.get_instance_id() if is_instance_valid(pause_ui) else -1]
	# Parent may repurpose an existing GrandAction or its real price/art at
	# the same page and category. Re-layout on concrete changed content,
	# not on each tick or redundant inherited refresh.
	for b:Button in console_commands:
		if not is_instance_valid(b) or not b.is_visible_in_tree():continue
		var pic:=b.get_node_or_null("ArtPortrait") as TextureRect
		var price:=b.get_node_or_null("CommandPrice") as Control
		var pic_key:int=pic.texture.get_instance_id() if is_instance_valid(pic) and pic.visible and pic.texture!=null else 0
		visible_signature.append([b.get_instance_id(),b.text,pic_key,is_instance_valid(price) and price.visible,b.get_meta("compact_grid_style","")])
	if not plan_changed and console_layout_key==visible_signature:return
	console_layout_key=visible_signature
	var header:Rect2=p.header;var rail:Rect2=p.deck
	Console.place(console_header,header)
	# Restyle and reposition the actual existing resource/nav containers,
	# not their children. The live fold keeps original ownership/visibility.
	var original_header:=find_child("TeamHeader",true,false) as PanelContainer
	var original_nav:=find_child("RealmNavigationDock",true,false) as PanelContainer
	var status:=find_child("RealmMatchStatusColumn",true,false) as VBoxContainer
	var live_toggle:Button=grand_controls.economy_toggle
	original_header.add_theme_stylebox_override("panel",Console.flat(Color("#181e18"),Color("#77694f"),2.))
	original_nav.add_theme_stylebox_override("panel",Console.flat(Color("#181e18"),Color("#77694f"),0.))
	original_header.offset_left=header.position.x
	original_header.offset_top=header.position.y
	# Reserve the real resource strip and allow the parent fold to own
	# its existing exact status/toggle gap, checked after actual Control
	# minimum propagation. Status remains a real ledger child.
	for k:int in range(3):
		var tile:=find_child("ResourceLedger"+str(k),true,false) as Control
		var r:Rect2=slots[k]
		tile.custom_minimum_size=Vector2(r.size.x-3./sc.x,0.)
		tile.add_theme_stylebox_override("panel",Console.flat(Color("#202921"),Color("#73664d"),2.))
	if grand_controls.unified_header_active:
		original_header.offset_right=slots[2].end.x+3./sc.x
		grand_controls.unified_resource_right=original_header.offset_right
	else:
		original_header.offset_right=slots[3].end.x
	original_header.offset_bottom=header.end.y
	var navrect:Rect2=Rect2(slots[4].position,Vector2(slots[5].end.x-slots[4].position.x,header.size.y))
	var navrow:=original_nav.get_child(0) as HBoxContainer
	navrow.add_theme_constant_override("separation",roundi(4./sc.x))
	for i:int in range(4,6):
		var nb:Button=[find_child("TeamHome",true,false),find_child("RealmMatchMenu",true,false)][i-4]
		var r:Rect2=slots[i]
		Console.control(nb,r.size,sc)
	Console.place(original_nav,navrect)
	for i:int in range(6,8):
		var b:Button=[pause_ui.open_button,map_expand_button][i-6]
		if not is_instance_valid(b):continue
		remember_visual(b)
		var r:Rect2=slots[i];r.position-=b.get_parent().get_global_rect().position
		Console.control(b,r.size,sc)
		Console.place(b,r)
	# Do not change the existing GrandContextToggle signal or field state.
	# It updates its true two-line bank-independent live population text
	# and original fold semantics when the parent next refreshes.
	if is_instance_valid(live_toggle):
		live_toggle.add_theme_color_override("font_color",Console.IVORY)
		# Keep inherited two-line caption size and minimum width; original
		# fold geometry is authoritative, no duplicate population label.
		live_toggle.add_theme_stylebox_override("normal",Console.flat(Color("#222d24"),Console.GOLD,2.))
	map_panel.custom_minimum_size=Vector2.ZERO;Console.place(map_panel,p.map);map_panel.queue_redraw()
	var info:Rect2=p.info
	r102_feedback.add_theme_stylebox_override("panel",Console.flat(Color("#1a231f"),Console.GOLD,4.))
	var con:=hint_label.get_parent() as Control
	con.custom_minimum_size.x=0.;hint_label.custom_minimum_size.x=0.
	realm_card_icon.custom_minimum_size=Vector2(38.,36.)/sc
	realm_card_health.custom_minimum_size.y=10./sc.y
	realm_card_value.custom_minimum_size.y=13./sc.y
	Console.text_label(realm_card_value,11.,sc)
	Console.text_label(realm_card_title,13.,sc)
	Console.text_label(realm_card_hint,11.,sc,Console.MUTED)
	Console.place(r102_feedback,info)
	# Existing collapsed/target/expanded elements have one owner. Do not
	# put an invisible full lower panel over the exposed field.
	var expanded:bool=compact_action_grid.visible
	var targeted:bool=compact_grid_target_row.visible
	console_rail.visible=expanded or targeted or compact_grid_reopen.visible
	var panel:=rail
	if not expanded:panel=Rect2(Vector2(rail.end.x-(230. if targeted else 90.)/sc.x,rail.end.y-(104. if targeted else 54.)/sc.y),Vector2(230. if targeted else 90.,104. if targeted else 54.)/sc)
	Console.place(console_rail,panel)
	console_context_frame.visible=expanded
	compact_grid_heading.visible=expanded
	console_page_label.visible=expanded
	if expanded:
		Console.text_label(compact_grid_heading,13.,sc)
		Console.text_label(console_page_label,12.,sc,Console.MUTED)
		var strip:=Rect2(Vector2(info.position.x,info.position.y-24./sc.y),Vector2(info.size.x,21./sc.y))
		Console.place(console_context_frame,strip)
		Console.place(compact_grid_heading,Rect2(Vector2(4.,0.)/sc,Vector2(strip.size.x-39./sc.x,21./sc.y)))
		Console.place(console_page_label,Rect2(Vector2(strip.size.x-38./sc.x,0.),Vector2(34.,21.)/sc))
		var card_w:float=floorf((panel.size.x*sc.x-8.-4.*(float(p.cards)-1.))/float(p.cards))
		var card_h:float=float(p.get("card_height_css",96.))
		var tabs:Array[Button]=[]
		for child:Node in compact_grid_tabs.get_children():
			if child is Button and child.visible:tabs.append(child)
		var tw:=maxf(44.,floorf((panel.size.x*sc.x-8.-4.*maxi(0,tabs.size()-1))/maxi(1,tabs.size())))
		compact_grid_tabs.add_theme_constant_override("separation",roundi(4./sc.x))
		for b:Button in tabs:
			Console.control(b,Vector2(tw,44.)/sc,sc,(b==deck_build_tab and deck_category=="build") or (b==deck_train_tab and deck_category=="train") or (b==deck_economy_tab and deck_category=="economy"))
		Console.place(compact_grid_tabs,Rect2(Vector2(4.,4.)/sc,Vector2(panel.size.x-8./sc.x,44./sc.y)))
		compact_action_grid.add_theme_constant_override("h_separation",roundi(4./sc.x))
		for b:Button in console_commands:
			if CommandTable.REVIEW_CANDIDATE:CommandTable.restore_prepared_hitbox(b)
			if b.get_parent()==compact_action_grid:
				var dims:=Vector2(card_w,card_h)/sc
				# Tactical base owns dimensions only; final landscape skin owns
				# the last decoration before the paid overlay hitbox preparation.
				Console.action_card(b,dims,sc)
		Console.place(compact_action_grid,Rect2(Vector2(4.,50.)/sc,Vector2(panel.size.x-8./sc.x,card_h/sc.y)))
		if CommandTable.REVIEW_CANDIDATE:CommandTable.snapshot(self,"post_tactical_grid_place")
	elif targeted:
		if is_instance_valid(compact_grid_target_button):Console.action_card(compact_grid_target_button,Vector2(124.,96.)/sc,sc)
		Console.place(compact_grid_target_row,Rect2(Vector2(4.,4.)/sc,panel.size-Vector2(8.,8.)/sc))
	else:
		Console.control(compact_grid_reopen,panel.size-Vector2(6.,6.)/sc,sc,true)
		Console.place(compact_grid_reopen,Rect2(Vector2(3.,3.)/sc,panel.size-Vector2(6.,6.)/sc))
	if plan_changed and not targeted:
		console_signature.clear();present_console_page();queue_console()
	# Exact parent refresh after container geometry settles. Presentation
	# only; no manual ticks, no game writes.
	fold_identity=identity
	if not get_tree().process_frame.is_connected(settle_console_fold):get_tree().process_frame.connect(settle_console_fold,CONNECT_ONE_SHOT)
func settle_console_fold():
	if not console_active or not is_inside_tree() or not is_instance_valid(console_root) or console_root.get_instance_id()!=fold_identity:return
	if grand_controls!=null:
		grand_controls.refresh()
		compact_grid_present()
func refresh_deck():
	super.refresh_deck()
	if not stance_buttons.is_empty():
		var show_stance:bool=not current_stance_selected_ids().is_empty()
		var changed:=false
		for b:Button in stance_buttons:
			if is_instance_valid(b):
				changed=changed or b.visible!=show_stance
				b.visible=show_stance;b.disabled=not show_stance
		if changed and console_active:console_signature.clear();present_console_page();queue_console()
	if console_active and not console_plan.is_empty():
		var sc:Vector2=console_plan.scale
		(hint_label.get_parent() as Control).custom_minimum_size.x=0.
		hint_label.custom_minimum_size.x=0.
		realm_card_icon.custom_minimum_size=Vector2(38.,36.)/sc
func remember_visual(c:Control):
	if not is_instance_valid(c) or console_restore_visuals.has(c):return
	var data:Dictionary={"anchors":[c.anchor_left,c.anchor_top,c.anchor_right,c.anchor_bottom],"offsets":[c.offset_left,c.offset_top,c.offset_right,c.offset_bottom],"minimum":c.custom_minimum_size}
	if c is Button or c is Label:data["font"]=c.get_theme_font_size("font_size")
	if c is Button:
		var skins:Dictionary={}
		for state:String in ["normal","hover","pressed","disabled"]:skins[state]=c.get_theme_stylebox(state)
		data["skins"]=skins
	elif c is PanelContainer:data["skins"]={"panel":c.get_theme_stylebox("panel")}
	console_restore_visuals[c]=data
func retire_console():
	# Outside supported physical landscape, or a genuinely unsupported arm
	# state, recover the original structure and original reachable controls.
	if not console_active:return
	restore_console_buttons()
	console_active=false
	if grand_controls!=null:grand_controls._restore_unified_header()
	for c:Control in console_base:
		if not is_instance_valid(c):continue
		var old:Dictionary=console_base[c]
		if is_instance_valid(old.parent) and c.get_parent()!=old.parent:c.reparent(old.parent,false)
		if is_instance_valid(old.parent):old.parent.move_child(c,clampi(int(old.index),0,old.parent.get_child_count()-1))
	for raw:Variant in console_restore_visuals:
		if not is_instance_valid(raw):continue
		var c:=raw as Control
		var old:Dictionary=console_restore_visuals[c]
		c.custom_minimum_size=old.minimum
		c.anchor_left=old.anchors[0];c.anchor_top=old.anchors[1];c.anchor_right=old.anchors[2];c.anchor_bottom=old.anchors[3]
		c.offset_left=old.offsets[0];c.offset_top=old.offsets[1];c.offset_right=old.offsets[2];c.offset_bottom=old.offsets[3]
		if old.has("font"):c.add_theme_font_size_override("font_size",old.font)
		if old.has("skins"):
			for key:String in old.skins:c.add_theme_stylebox_override(key,old.skins[key])
	for name_:String in ["TeamHeader","RealmNavigationDock","CommandDeck"]:
		var original:=find_child(name_,true,false) as Control
		if is_instance_valid(original):original.show()
	for c:Control in [console_prev,console_next,console_context_frame,console_rail,console_header]:
		if is_instance_valid(c):
			c.hide();c.queue_free()
	compact_grid_heading.show()
	console_plan={};console_signature.clear();console_layout_key.clear()
	super.compact_grid_present();super._r102_reflow()
	if match_paused:reflow_guarded_pause()
func mount_player_pause()->bool:
	if not super.mount_player_pause():return false
	queue_console()
	return true


# Only a real world point which reaches the inherited group_move path can set
# these outcomes. Friendly actor, stock, facility, enemy and build-placement
# arbitration remain entirely in the parent. A point on any other target
# clears the previous local move feedback.
func point(screen:Vector2):
	move_feedback.clear();move_feedback_attempt.clear()
	move_feedback_probe=movement_feedback_enabled()
	super.point(screen)
	move_feedback_probe=false
	if not move_feedback_attempt.is_empty():
		move_feedback=move_feedback_attempt.duplicate(true)
		status=move_feedback.short
	move_feedback_attempt.clear()

func select_rectangle(rect:Rect2):
	move_feedback.clear();move_feedback_attempt.clear()
	super.select_rectangle(rect)

func compact_grid_after_selection():
	move_feedback.clear()
	super.compact_grid_after_selection()

func compact_grid_after_order():
	move_feedback.clear()
	super.compact_grid_after_order()

# Virtual override only for an exact child command scope. Null preserves old dispatch.
func _scoped_military_formation(_cell:Vector2i)->Variant:return null

func _formation_or_inherited(cell:Vector2i)->bool:
	var planned:Variant=_scoped_military_formation(cell)
	return super.group_move(cell) if planned==null else bool(planned)

func group_move(cell:Vector2i)->bool:
	if not move_feedback_probe:return _formation_or_inherited(cell)
	var ids:Array=picked_units().duplicate()
	var cargo_count:=0
	var build_count:=0
	var owned_count:=0
	for id:int in ids:
		var a:Dictionary=sim._actor(seat,id)
		if a.is_empty() or not units.has(id) or not is_instance_valid(units[id]) or not units[id].visible:continue
		owned_count+=1
		if a.mode=="build":build_count+=1
		elif a.cargo>0:cargo_count+=1
	var accepted:bool=_formation_or_inherited(cell)
	if owned_count==0:return accepted
	# Inherited ordinary scalar/group and formation order paths exclude
	# cargo/build actors. Never infer accepted exact count from bool.
	var short:=""
	var detail:=""
	if cargo_count+build_count>0:
		if accepted:
			short="部分已下令"
			if cargo_count>0 and build_count>0:short+="\n載%d 施工%d"%[cargo_count,build_count]
			elif cargo_count>0:short+="\n載貨%d未移"%cargo_count
			else:short+="\n施工%d未移"%build_count
		else:
			if cargo_count>0 and build_count>0:short="未能移動\n載%d 施工%d"%[cargo_count,build_count]
			elif cargo_count>0:short="載貨未移動\n交貨後再點" if cargo_count==owned_count else "未能移動\n載貨%d人"%cargo_count
			else:short="施工未移動\n原工程保留" if build_count==owned_count else "未能移動\n施工%d人"%build_count
		detail="本次移動部分接受。" if accepted else "本次移動未接受。"
		if cargo_count>0:detail+="%d名載貨村民需先交貨，再點地面。"%cargo_count
		if build_count>0:detail+="%d名施工村民未移動；原工程不變。"%build_count
		if owned_count>cargo_count+build_count and not accepted:detail+="其他單位請選可通行空地。"
	elif not accepted:
		short="未能移動\n請選空地"
		detail="本次移動未接受。請選可通行空地。"
	if not short.is_empty():
		move_feedback_attempt={"short":short,"detail":detail,"ids":ids,"accepted":accepted,"cargo":cargo_count,"building":build_count}
	return accepted

func refresh_realm_card(summary:String):
	super.refresh_realm_card(summary)
	if move_feedback.is_empty():return
	if not movement_feedback_enabled() or status!=move_feedback.short or picked_units()!=move_feedback.ids or selected_facility>=0 or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or not placement_ui_feedback.is_empty():
		move_feedback.clear()
		return
	if not is_instance_valid(realm_card) or not realm_card.is_visible_in_tree() or not is_instance_valid(realm_card_hint):return
	hint_label.text=move_feedback.short
	sync_realm_card_hint()
	realm_card_hint.tooltip_text=move_feedback.detail
