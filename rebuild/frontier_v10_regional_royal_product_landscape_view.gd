extends "res://frontier_v10_regional_royal_product_district_view.gd"
## Bounded production route integration draft. Inherit current role selection,
## direct touch, feedback, district lens, save/Continue lifecycle verbatim.
## No global TeamView, 2P, guarded, Outer or old mode changes.
const Housing=preload("res://frontier_v9_r040_paid_house.gd")
const Finish=preload("res://frontier_v9_r041_district_finish.gd")
const Workshop=preload("res://frontier_v9_r042b_workshop_query.gd")
const RoyalForge=preload("res://frontier_royal_paid_forge_art.gd")
var royal_forge_rows:Dictionary={}
const DistrictForest=preload("res://frontier_v9_r043_woodland_shell.gd")
const DistrictLandscape=preload("res://frontier_v9_r043e_district_contact.gd")
const SettledCartway=preload("res://frontier_royal_standard4_settled_cartway.gd")
var settled_cartway:=SettledCartway.new()
const Folio=preload("res://frontier_v10_regional_command_folio.gd")
const DeskFrame=preload("res://frontier_realm_field_folio.gd")
const CrownRuins=preload("res://frontier_neutral_crown_precinct.gd")
var neutral_crown_ruins
var neutral_crown_attempted:=false
var neutral_crown_ready:=false
var neutral_crown_sight:Array=[]
var neutral_crown_staff:=false
var lower_desk:Panel
var moved_wide_pager:=false
var folio:Control
var folio_queued:=false
const VisibleCombat=preload("res://frontier_v9_bounded_visible_combat.gd")
var product_landscape
var product_landscape_attempted:=false
var battle_console_clock:Panel
var battle_console_clock_value:Label
var battle_console_clock_title:Label
var battle_console_skin_key:Array=[]
func _bounded_landscape_route()->bool:
	return sim!=null and SaveScope.enabled() and _lens_scope() and sim.players.size() in [4,6] and sim.map.landscape_profile=="plain"
func _r040_scope()->bool:
	# Qualified helper compatibility alias: art is allowed only while the
	# actual scoped landscape mounted successfully. No partial hidden
	# art if texture/resource/scene initialization fails.
	return product_landscape!=null and _bounded_landscape_route()
func _release_landscape_art()->void:
	settled_cartway.release()
	RoyalForge.release(self)
	if product_landscape==null:return
	# Return every alternate render/query to exact existing original.
	for id in facilities:
		var holder:Node3D=facilities[id].model
		if not is_instance_valid(holder):continue
		var donor:=holder.get_node_or_null(Housing.NODE) as Node3D
		if is_instance_valid(donor):
			if donor.has_meta("r041_finishes"):Finish.set_enabled(donor,false,"housing")
			Housing.set_enabled(holder,donor,false)
		elif holder.get_child_count()==1:
			var body:=holder.get_child(0) as Node3D
			if is_instance_valid(body) and body.scene_file_path==Workshop.ASSET and body.has_meta("r041_finishes"):Finish.set_enabled(body,false,"siege_workshop")
	for id in resource_views:
		for piece:Node in resource_views[id]:
			if not is_instance_valid(piece) or not piece is MeshInstance3D or not piece.has_meta("r043_prior_photo"):continue
			var prior:Mesh=piece.get_meta("r043_prior_photo")
			if piece.mesh==piece.get_meta("r043_crown"):piece.mesh=prior
			piece.set_meta("belt_photo_mesh",prior)
	product_landscape.restore()
	product_landscape=null
	if terrain_art!=null:terrain_art.set_staff_overview(staff_overview)
	if sim!=null and not title_active and is_instance_valid(camera):refresh_stronghold_markers()
func _crown_route()->bool:
	return neutral_crown_ready and sim!=null and terrain_art!=null and SaveScope.enabled() and _lab_scope() and not title_active and sim.players.size() in [2,4,6] and sim.map.landscape_profile=="plain" and is_instance_valid(world)
func _release_crown():
	if neutral_crown_ruins!=null:
		neutral_crown_ruins.release();neutral_crown_ruins=null
	neutral_crown_attempted=false;neutral_crown_ready=false;neutral_crown_sight.clear()
func _refresh_crown():
	if not _crown_route():
		if neutral_crown_ruins!=null:_release_crown()
		return
	if neutral_crown_ruins==null and not neutral_crown_attempted:
		neutral_crown_attempted=true
		var candidate=CrownRuins.new()
		if candidate.mount(self):
			neutral_crown_ruins=candidate;neutral_crown_sight=sight_sources.duplicate(true);neutral_crown_staff=staff_overview
		else:push_warning("Neutral Crown lawful gatehouse art held: "+candidate.failure)
	if neutral_crown_ruins!=null and (neutral_crown_sight!=sight_sources or neutral_crown_staff!=staff_overview):
		neutral_crown_ruins.refresh(self,true)
		neutral_crown_sight=sight_sources.duplicate(true);neutral_crown_staff=staff_overview
func _exit_tree():
	settled_cartway.release()
	super._exit_tree()
func _show_lab_menu():
	_release_crown()
	if is_instance_valid(lower_desk):lower_desk.hide()
	if is_instance_valid(battle_console_clock):battle_console_clock.hide()
	# Title teardown disables processing and removes the old world before
	# another refresh. Release scoped materials while that world is live.
	_release_landscape_art()
	product_landscape_attempted=false
	super._show_lab_menu()
func rebuild_map_view(profile:String,dev_map:String,restored:Dictionary={})->bool:
	_release_crown()
	_release_landscape_art()
	product_landscape_attempted=false
	if not super.rebuild_map_view(profile,dev_map,restored):return false
	_update_product_landscape()
	neutral_crown_ready=true
	_refresh_crown()
	return true
func _update_product_landscape()->void:
	if not _bounded_landscape_route() or terrain_art==null or not is_instance_valid(world):
		if product_landscape!=null:
			_release_landscape_art()
			product_landscape_attempted=false
		return
	if product_landscape==null and not product_landscape_attempted:
		product_landscape_attempted=true
		var candidate:=DistrictLandscape.new()
		if candidate.mount(self):product_landscape=candidate
		else:push_warning("Bounded coherent landscape held: "+candidate.failure)
	if not _r040_scope():return
	Housing.present(self)
	Finish.present(self)
	RoyalForge.present(self)
	Workshop.markers(self)
	RoyalForge.markers(self)
	DistrictForest.present(self)
	if not product_landscape.refresh(self):
		_release_landscape_art()
		product_landscape_attempted=true
		return
	settled_cartway.sync(self,product_landscape)
func present_troop(view:Node3D,a:Dictionary,delta:float)->void:
	if _bounded_landscape_route() and VisibleCombat.present(self,view,a,delta):return
	VisibleCombat.clear(view)
	super.present_troop(view,a,delta)

func refresh(delta:float):
	super.refresh(delta)
	_refresh_crown()
	_update_product_landscape()
	_refresh_battle_console_clock()
func refresh_sight():
	super.refresh_sight()
	RoyalForge.release_invalid(self)
	_refresh_crown()
func facility_at(ground:Vector3,ray:Vector3)->int:
	RoyalForge.release_invalid(self)
	# Check the footprint and the roof projection. Security still comes
	# from the same seat-owned, finished-site gate used by sim.train.
	if not _r040_scope():return super.facility_at(ground,ray)
	var picked:=-1
	var best:=INF
	for i in sim.sites.size():
		var site:Dictionary=sim.sites[i]
		if site.owner!=seat or (not site.done and site.kind!="woodlot") or not visible_now(site.pos) or site.get("hp",1.0)<=0.0:continue
		var at:Vector3=where(site.pos)
		# New exact body authority only while this own workshop really has
		# the new fully-current visible art. Partial/current fallback keeps
		# the previous picker for the actual unchanged old body.
		if site.kind=="siege_workshop" and RoyalForge.active(self,i)!=null:
			if RoyalForge.hit(self,i,ground,ray):
				var candidate_score:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if candidate_score<best:picked=i;best=candidate_score
			continue
		if site.kind=="siege_workshop" and sim.players[site.owner].team==0 and Workshop.eligible(self,i)!=null:
			if Workshop.hit(self,i,ground,ray):
				var actual_score:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if actual_score<best:picked=i;best=actual_score
			continue
		if realm_forestry_ui() and site.kind=="woodlot" and sim._visible(seat,site.pos) and cell_at(ground) in sim.site_footprint(site.kind,site.pos):
			var ds:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
			if ds<best:picked=i;best=ds
			continue
		if site.kind=="storehouse" and compact_unified_mechanics_active():
			if not enemy_tower_full_sight(i):continue
			var body5:Node3D=facilities[i].model if facilities.has(i) else null
			if cell_at(ground) in sim.site_footprint(site.kind,site.pos) or StorehouseArt.hit(body5,ground,ray):
				var ds5:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if ds5<best:picked=i;best=ds5
			continue
		if site.kind=="watchtower":
			var body:Node3D=facilities[i].model if facilities.has(i) else null
			if cell_at(ground) in sim.site_footprint(site.kind,site.pos) or Lookout.hit(body,ground,ray):
				var ds:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if ds<best:picked=i;best=ds
			continue
		if (sim.production_halls_enabled() or sim.valley_compact_hall_combat_enabled()) and site.kind in ["barracks","stable"]:
			var body:Node3D=facilities[i].model if facilities.has(i) else null
			var footprint=sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)) if sim.valley_compact_hall_combat_enabled() else sim.site_footprint(site.kind,site.pos)
			if cell_at(ground) in footprint or HallArt.hit(body,ground,ray):
				var ds:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if ds<best:picked=i;best=ds
			continue
		if stronghold_dev and site.kind in ["housing","farm","market"]:
			var body:Node3D=facilities[i].model if facilities.has(i) else null
			if cell_at(ground) in sim.site_footprint(site.kind,site.pos) or TownArt.hit(body,ground,ray):
				var actual_score:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if actual_score<best:picked=i;best=actual_score
			continue
		var footprint_size:Vector2=sim.foundation_size(site.kind,site.get("legacy_pad",false))
		var roof:Vector3=ground+ray*((.25 if site.kind=="farm" else (1.0 if site.kind=="woodlot" else 1.65))/ray.y)
		var base_rect:=Rect2(Vector2(at.x,at.z)-footprint_size*0.5,footprint_size)
		var base2:=Vector2(ground.x,ground.z)
		var roof2:=Vector2(roof.x,roof.z)
		if not base_rect.has_point(base2) and not base_rect.has_point(roof2):continue
		var score:=minf(base2.distance_squared_to(base_rect.get_center()),roof2.distance_squared_to(base_rect.get_center()))
		if score<best:
			picked=i
			best=score
	return picked


## R050 actual bounded tactical console redesign: same node ownership and
## semantic signal dispatch. Page controls separate from command categories.
## No gameplay/collision/vision/AI/slot logic is changed.
func bounded_battle_console_v2()->bool:
	return sim!=null and SaveScope.enabled() and SaveScope.enabled() and _lab_scope() and lab_wide and not staff_overview and not title_active and sim.players.size() in [2,4,6]
func _battle_scope()->bool:
	return bounded_battle_console_v2() and console_active and console_plan.get("battle_console_v2",false) and is_instance_valid(console_root)
func mount_console():
	super.mount_console()
	if not _battle_scope() or not is_instance_valid(console_context_frame):return
	# Move only existing page Buttons: no replacement, callback, or hidden
	# copy. Their actual page/cancel/selection ownership stays in parent.
	for b:Button in [console_prev,console_next]:
		if is_instance_valid(b) and b.get_parent()!=console_context_frame:b.reparent(console_context_frame,false)
	battle_console_skin_key.clear()
	_mount_lower_desk()
	_mount_battle_console_clock()
	_ensure_royal_commands()
func _mount_lower_desk():
	if not _battle_scope() or is_instance_valid(lower_desk):return
	lower_desk=Panel.new();lower_desk.name="UnifiedLowerCommandDesk"
	lower_desk.mouse_filter=Control.MOUSE_FILTER_IGNORE
	lower_desk.focus_mode=Control.FOCUS_NONE
	lower_desk.clip_contents=false
	lower_desk.add_theme_stylebox_override("panel",DeskFrame.box("frame",Vector4.ZERO))
	console_root.add_child(lower_desk);console_root.move_child(lower_desk,0);lower_desk.hide()
func _sync_lower_desk()->bool:
	if not is_instance_valid(lower_desk):return false
	var show_:bool=_battle_scope() and is_instance_valid(compact_action_grid) and compact_action_grid.is_visible_in_tree() and not compact_grid_target_row.visible and pending.is_empty() and not rally_mode and construction_retreat_actor<0 and not title_active and not transition_pending and not match_paused and not match_menu_open() and not expanded_map_open() and debrief==null
	if show_:
		var p:Dictionary=console_plan
		var r:=Rect2(Vector2(p.safe.position.x,p.deck.position.y),Vector2(p.safe.size.x,p.deck.size.y))
		Console.place(lower_desk,r)
	lower_desk.visible=show_
	return show_
func _desk_tabs(p:Dictionary,eligible:bool)->Dictionary:
	var sc:Vector2=p.scale;var rail:Rect2=p.deck;var tabs:Array[Button]=[]
	for n:Node in compact_grid_tabs.get_children():
		if n is Button and n.visible:tabs.append(n)
	if tabs.is_empty():return {"moved":false}
	var gap_log:=maxi(1,roundi(4./sc.x));var gap_css:=float(gap_log)*sc.x
	var inner:=floorf(rail.size.x*sc.x-8.);var pager_width:=130.
	var tabs_area:=floorf(inner-pager_width-4.)
	var tw:=floorf((tabs_area-gap_css*float(tabs.size()-1))/float(tabs.size()))
	var move:bool=eligible and p.wide and (console_prev.visible or console_next.visible) and tw>=44. and tabs.all(func(b):return b.get_minimum_size().x*sc.x<=tw)
	if not move:
		tabs_area=inner;tw=maxf(44.,floorf((inner-gap_css*float(tabs.size()-1))/float(tabs.size())))
	compact_grid_tabs.add_theme_constant_override("separation",gap_log)
	for b:Button in tabs:
		Console.control(b,Vector2(tw,44.)/sc,sc,(b==deck_build_tab and deck_category=="build") or (b==deck_train_tab and deck_category=="train") or (b==deck_economy_tab and deck_category=="economy"))
	Console.place(compact_grid_tabs,Rect2(Vector2(4.,4.)/sc,Vector2(tabs_area,44.)/sc))
	return {"moved":move,"tabs_area":tabs_area}
func _mount_battle_console_clock():
	if not _battle_scope():return
	if is_instance_valid(battle_console_clock):return
	battle_console_clock=Panel.new();battle_console_clock.name="TacticalMatchClock"
	battle_console_clock.mouse_filter=Control.MOUSE_FILTER_IGNORE
	battle_console_clock.add_theme_stylebox_override("panel",Console.flat(Color("#28332b"),Color("#9a8056"),3.,2))
	console_root.add_child(battle_console_clock);battle_console_clock.hide()
	battle_console_clock_title=Label.new();battle_console_clock_title.name="BattleClockTitle";locale.label(battle_console_clock_title)
	battle_console_clock_title.text="戰時";battle_console_clock_title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	battle_console_clock_title.mouse_filter=Control.MOUSE_FILTER_IGNORE;battle_console_clock.add_child(battle_console_clock_title)
	battle_console_clock_value=Label.new();battle_console_clock_value.name="BattleClockElapsed";locale.label(battle_console_clock_value)
	battle_console_clock_value.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	battle_console_clock_value.mouse_filter=Control.MOUSE_FILTER_IGNORE;battle_console_clock.add_child(battle_console_clock_value)
func _refresh_battle_console_clock():
	if not is_instance_valid(battle_console_clock):return
	if not _battle_scope() or match_paused or match_menu_open() or expanded_map_open() or debrief!=null:
		battle_console_clock.hide();return
	if not is_instance_valid(battle_console_clock_value):return
	var seconds:int=maxi(0,floori(sim.ticks*sim.DT))
	var next:String="%02d:%02d"%[seconds/60,seconds%60]
	if battle_console_clock_value.text!=next:battle_console_clock_value.text=next
	# Actual visible gap after legacy fold; don't invent an empty 568 slot.
	var header:=find_child("TeamHeader",true,false) as Control
	var toggle:Button=grand_controls.economy_toggle
	if not console_plan.wide or not is_instance_valid(header) or not is_instance_valid(toggle) or not toggle.is_visible_in_tree():
		battle_console_clock.hide();return
	var sc:Vector2=console_plan.scale;var a:Rect2=header.get_global_rect();var b:Rect2=toggle.get_global_rect()
	var r:=Rect2(Vector2(a.end.x+4./sc.x,a.position.y),Vector2(b.position.x-a.end.x-8./sc.x,minf(a.size.y,b.size.y)))
	if r.size.x*sc.x<64. or r.size.y*sc.y<44.:
		battle_console_clock.hide();return
	if not console_plan.header.encloses(r):battle_console_clock.hide();return
	r.position-=console_root.get_global_rect().position
	Console.place(battle_console_clock,r)
	Console.text_label(battle_console_clock_title,11.,sc,Console.MUTED)
	Console.text_label(battle_console_clock_value,17.,sc)
	Console.place(battle_console_clock_title,Rect2(Vector2.ZERO,Vector2(r.size.x,22./sc.y)))
	Console.place(battle_console_clock_value,Rect2(Vector2(0.,22./sc.y),Vector2(r.size.x,r.size.y-22./sc.y)))
	battle_console_clock.show()
func refresh_deck():
	super.refresh_deck()
	if _battle_scope():_battle_inspector()
	_queue_folio()
func _battle_inspector():
	var p:Dictionary=console_plan;var sc:Vector2=p.scale
	realm_card_icon.custom_minimum_size=Vector2(52.,46.)/sc if p.wide else Vector2(48.,44.)/sc
	var portrait:=realm_card_icon.get_parent() as PanelContainer
	if is_instance_valid(portrait):portrait.add_theme_stylebox_override("panel",Console.flat(Color("#26362d"),Color("#b19464"),2.,2))
	realm_card_health.custom_minimum_size.y=10./sc.y
	realm_card_value.custom_minimum_size.y=14./sc.y
	Console.text_label(realm_card_value,12.,sc)
	Console.text_label(realm_card_title,14. if p.wide else 13.,sc)
	Console.text_label(realm_card_hint,12.,sc,Color("#e1d9c7"))
	realm_card_title.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	realm_card_title.max_lines_visible=2
func apply_console(identity:int):
	super.apply_console(identity)
	_queue_folio()
	var unified:=_sync_lower_desk()
	if not _battle_scope():return
	var p:Dictionary=console_plan;var sc:Vector2=p.scale
	var k:Array=[console_layout_key,compact_action_grid.visible,compact_grid_target_row.visible,console_page_label.text,console_prev.visible,console_next.visible,unified]
	if battle_console_skin_key==k:return
	battle_console_skin_key=k.duplicate(true)
	_battle_inspector()
	# Distinct actual minimap, portrait panel and action rail instead of one
	# flat rectangular button grid. Actual map object unchanged.
	map_panel.add_theme_stylebox_override("panel",Console.flat(Color("#1e2824"),Color("#b89b66"),3.,2))
	r102_feedback.add_theme_stylebox_override("panel",Console.flat(Color("#18241f"),Color.TRANSPARENT,4.,0) if unified else Console.flat(Color("#192822"),Color("#ad9468"),4.,2))
	console_rail.add_theme_stylebox_override("panel",Console.flat(Color.TRANSPARENT,Color.TRANSPARENT,0.,0) if unified else Console.flat(Color("#17221d"),Color("#b39b70"),0.,2))
	if compact_action_grid.visible:
		var info:Rect2=p.info;var rail:Rect2=p.deck
		var multiple:bool=console_prev.visible or console_next.visible
		var h:float=48. if multiple else 25.
		var fit:Dictionary=_desk_tabs(p,unified)
		moved_wide_pager=unified and fit.get("moved",false)
		var strip:=Rect2(Vector2(info.position.x,rail.position.y if unified else info.position.y-(h+4.)/sc.y),Vector2(info.size.x,h/sc.y))
		if moved_wide_pager:strip.size.x=rail.end.x-info.position.x
		Console.place(console_context_frame,strip)
		console_context_frame.mouse_filter=Control.MOUSE_FILTER_IGNORE
		console_context_frame.add_theme_stylebox_override("panel",Console.flat(Color.TRANSPARENT,Color.TRANSPARENT,0.,0) if moved_wide_pager else Console.flat(Color("#27362d"),Color("#a18b60"),0.,2))
		if moved_wide_pager:
			var px:float=rail.position.x-info.position.x+(fit.tabs_area+8.)/sc.x
			var left:=Rect2(Vector2(px,2./sc.y),Vector2(44.,44.)/sc)
			var right:=Rect2(Vector2(px+86./sc.x,2./sc.y),Vector2(44.,44.)/sc)
			Console.control(console_prev,left.size,sc);Console.place(console_prev,left)
			Console.control(console_next,right.size,sc);Console.place(console_next,right)
			Console.place(console_page_label,Rect2(Vector2(px+48./sc.x,2./sc.y),Vector2(34.,44.)/sc))
			Console.place(compact_grid_heading,Rect2(Vector2(4./sc.x,0.),Vector2(info.size.x-8./sc.x,48./sc.y)))
			compact_grid_heading.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;console_page_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		elif multiple:
			var left:=Rect2(Vector2(2.,2.)/sc,Vector2(44.,44.)/sc)
			var right:=Rect2(Vector2(strip.size.x-46./sc.x,2./sc.y),Vector2(44.,44.)/sc)
			Console.control(console_prev,left.size,sc);Console.place(console_prev,left)
			Console.control(console_next,right.size,sc);Console.place(console_next,right)
			var mid_x:=48./sc.x;var mid_w:=strip.size.x-96./sc.x
			Console.place(compact_grid_heading,Rect2(Vector2(mid_x,0.),Vector2(mid_w,24./sc.y)))
			Console.place(console_page_label,Rect2(Vector2(mid_x,24./sc.y),Vector2(mid_w,22./sc.y)))
			compact_grid_heading.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;console_page_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		else:
			Console.place(compact_grid_heading,Rect2(Vector2(4.,0.)/sc,Vector2(strip.size.x-42./sc.x,25./sc.y)))
			Console.place(console_page_label,Rect2(Vector2(strip.size.x-38./sc.x,0.),Vector2(34.,25.)/sc))
			compact_grid_heading.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT;console_page_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
		Console.text_label(compact_grid_heading,12.,sc);Console.text_label(console_page_label,11.,sc,Console.MUTED)
		# Same real cards and cost nodes. Enlarge actual authored portraits;
		# dedicated art/caption/price rows rather than a tiny floating image.
		for button:Button in console_commands:
			if is_instance_valid(button) and button.get_parent()==compact_action_grid and button.is_visible_in_tree():_battle_action_card(button,sc)
	elif compact_grid_target_row.visible and is_instance_valid(compact_grid_target_button):
		_battle_action_card(compact_grid_target_button,sc)
	_refresh_battle_console_clock()
func _battle_action_card(button:Button,sc:Vector2):
	var portrait:=button.get_node_or_null("ArtPortrait") as TextureRect
	var price:=button.get_node_or_null("CommandPrice") as Control
	var pictured:=is_instance_valid(portrait) and portrait.visible and portrait.texture!=null
	var priced:=is_instance_valid(price) and price.visible
	if pictured:
		portrait.set_anchors_preset(Control.PRESET_CENTER_TOP)
		portrait.offset_left=-34./sc.x;portrait.offset_right=34./sc.x
		portrait.offset_top=2./sc.y;portrait.offset_bottom=40./sc.y
		portrait.mouse_filter=Control.MOUSE_FILTER_IGNORE
	for state:String in ["normal","hover","pressed","disabled"]:
		var fill:=Color("#25352b");var edge:=Color("#9c845a")
		if state=="hover":fill=Color("#354a38");edge=Console.GOLD
		elif state=="pressed":fill=Color("#665331");edge=Color("#e4c98c")
		elif state=="disabled":fill=Color("#1d2722");edge=Color("#57645a")
		var skin:=Console.flat(fill,edge,2.,2)
		skin.content_margin_top=(42. if pictured else 3.)/sc.y
		skin.content_margin_bottom=(22. if priced else 3.)/sc.y
		button.add_theme_stylebox_override(state,skin)
func settle_console_fold():
	super.settle_console_fold()
	_sync_lower_desk()
	_refresh_battle_console_clock()
func retire_console():
	if is_instance_valid(lower_desk):lower_desk.hide();lower_desk.queue_free()
	lower_desk=null;moved_wide_pager=false
	_hide_folio()
	if is_instance_valid(folio):folio.queue_free()
	folio=null
	if is_instance_valid(battle_console_clock):
		battle_console_clock.hide();battle_console_clock.queue_free()
	battle_console_clock=null;battle_console_clock_title=null;battle_console_clock_value=null
	battle_console_skin_key.clear()
	super.retire_console()

func set_match_paused(paused:bool,background:bool=false):
	if paused:_hide_folio()
	super.set_match_paused(paused,background)
	_sync_lower_desk()
	_queue_folio()
	_refresh_battle_console_clock()
func open_match_menu():
	_hide_folio()
	super.open_match_menu()
	_sync_lower_desk()
	_refresh_battle_console_clock()
func close_match_menu():
	super.close_match_menu()
	_sync_lower_desk()
	_queue_folio()
	_refresh_battle_console_clock()

const RegionalTerrain=preload("res://frontier_v10_regional_terrain.gd")
func draw_ground(town_court:bool=false):
	if not SaveScope.enabled() or not _lab_scope():
		super.draw_ground(town_court);return
	terrain_art=RegionalTerrain.new()
	# Private road appearance only, isolated to explicitly selected compact v2/v3 maps.
	var mature_roads:bool=compact_unified_mechanics_active() or compact_v4_product_match_active() or compact_v3_product_match_active() or ("--mature-roads" in OS.get_cmdline_user_args() and (compact_v2_ui_enabled() or compact_v3_debug_ui_enabled()) and CompactV2Layout.valid_model(sim))
	world.add_child(terrain_art.build(sim.map,CELL,sight_texture,stronghold_dev or (CIVIC_LANDSCAPE_QUALIFIED and sim.map.profile_id=="spacious"),CIVIC_SOFT_FOG_QUALIFIED and sim.map.profile_id=="spacious",sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"],sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"],mature_roads,town_court,PRODUCT_PAID_WORKCOURT and compact_unified_city_art_enabled(),PRODUCT_WORN_ROUTE_PROFILE and compact_unified_city_art_enabled()))
	if sim.map.landscape_profile in ["ponds","river"]:
		var pond:=PondArt.build(sim.map,sight_texture)
		if pond!=null:
			pond.material_override.set_shader_parameter("realm_shallow",sim.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"])
			world.add_child(pond)

	if sim.map.landscape_profile=="highlands":
		var rock:=HighlandArt.build(sim.map,sight_texture)
		if rock!=null:world.add_child(rock)

## Expanded-map input can show/hide the modal synchronously before the
## normal refresh loop has a chance to reflect its visibility. Keep the
## clock's existing scope predicate and actual map callbacks unchanged.
func open_expanded_map():
	_hide_folio()
	super.open_expanded_map()
	_sync_lower_desk()
	_refresh_battle_console_clock()
func close_expanded_map():
	super.close_expanded_map()
	_sync_lower_desk()
	_queue_folio()
	_refresh_battle_console_clock()

# Real new context commands, same whole-card paging and visible selection
# authority. No rendering-side resources, payment or hidden target inference.
var royal_command_buttons:Dictionary={}
var royal_cancel_armed:Array=[]
var royal_refresh_seen:Dictionary={}
func make_ui():
	_hide_folio()
	if is_instance_valid(folio):folio.queue_free()
	folio=null
	royal_command_buttons.clear();royal_cancel_armed.clear();royal_refresh_seen.clear()
	super.make_ui()
	_ensure_royal_commands()
func _ensure_royal_commands():
	# Initial DOM measurement may legitimately delay mount_console until
	# after make_ui returned. Create exact existing actions once per UI.
	# Existing buttons survive resize/remount; never recreate callbacks.
	if not royal_command_buttons.is_empty() or not SaveScope.enabled() or not _lab_scope() or not console_active or not is_instance_valid(compact_action_grid):return
	for row:Array in [["royal_exchequer","RoyalExchequer","財政議會","charter"],["royal_forestry","RoyalForestry","林業議會","woodlot"],["royal_advanced_0","RoyalAdvancedFood","財政換糧","market"],["royal_advanced_1","RoyalAdvancedWood","財政換木","market"],["royal_advanced_2","RoyalAdvancedIron","財政換鐵","market"],["royal_expand","RoyalExpandedForest","擴林補種","woodlot"],["royal_cancel","RoyalCancel","取消工程","charter"]]:
		var b:Button=order_button(row[2],row[0],"res://ui/"+row[3]+".svg")
		b.name=row[1];b.focus_mode=Control.FOCUS_NONE;b.hide();b.disabled=true
		if row[0] in ["royal_exchequer","royal_forestry"]:bind_command_price(b,row[0],FlagModel.COUNCIL_COST)
		elif row[0]=="royal_expand":bind_command_price(b,row[0],FlagModel.FOREST_COST)
		compact_action_grid.add_child(b);compact_grid_tile(b);console_commands.append(b);remember_visual(b)
		for child:Node in b.find_children("*","Control",true,false):remember_visual(child as Control)
		royal_command_buttons[row[0]]=b
	console_signature.clear();_refresh_royal_context();queue_console()

func _royal_context()->bool:
	return SaveScope.enabled() and _lab_scope() and console_active and not title_active and not transition_pending and not staff_overview and not match_paused and not orientation_suspended and sim.winner<0 and not match_menu_open() and not expanded_map_open() and pending.is_empty() and not rally_mode and construction_retreat_actor<0 and grand_controls!=null and selected_facility>=0 and selected_facility<sim.sites.size() and (grand_controls.market_selected() or grand_controls.woodlot_selected())
func _royal_set(action:String,label:String,enabled:bool,tip:String):
	var b:Button=royal_command_buttons[action]
	royal_refresh_seen[action]=true
	# Do not break a genuine press/release spanning normal rendered frames.
	if b.text!=label:b.text=label
	if b.tooltip_text!=tip:b.tooltip_text=tip
	if b.disabled==enabled:b.disabled=not enabled
	if not b.visible:b.show()
func _royal_hide_unseen():
	for action:String in royal_command_buttons:
		var b:Button=royal_command_buttons[action]
		if not is_instance_valid(b) or royal_refresh_seen.has(action):continue
		if b.visible:b.hide()
		if not b.disabled:b.disabled=true
func _royal_cancel_type()->String:
	if not _royal_context():return ""
	var state:Dictionary=sim.council_own_state(seat)
	if grand_controls.market_selected():
		if state.pending!="" and state.market==selected_facility:return "council"
		if sim.sites[selected_facility].market_order.get("paid",0)==FlagModel.EXCHANGE_LOT:return "exchange"
	if grand_controls.woodlot_selected() and sim.royal_plant.has(selected_facility):return "forest"
	return ""
func _refresh_royal_context():
	if royal_command_buttons.is_empty():return
	royal_refresh_seen.clear()
	if not _royal_context():
		royal_cancel_armed.clear();_royal_hide_unseen();return
	var state:Dictionary=sim.council_own_state(seat)
	var site:Dictionary=sim.sites[selected_facility]
	var cancel_kind:=_royal_cancel_type()
	if royal_cancel_armed!=[selected_facility,cancel_kind]:royal_cancel_armed.clear()
	if grand_controls.market_selected():
		if state.pending!="":
			for b:Button in grand_controls.buttons:b.disabled=true
			for b:Button in market_source_buttons:b.disabled=true
			if is_instance_valid(charter_tab_button):charter_tab_button.disabled=true
			hint_label.text="皇家議會研發 %d秒"%ceili(state.left*MatchModel.DT)
		elif state.choice=="" and sim.players[seat].age==3 and sim.players[seat].charter_choice!="":
			var available:bool=site.market_order.is_empty()
			var can_pay:bool=grand_controls._afford(FlagModel.COUNCIL_COST)
			_royal_set("royal_exchequer","財政議會",available and can_pay and sim.council_available(seat,selected_facility,"exchequer"),"45糧40木15鐵；30秒。80資源按九成價值兌換，14秒。永久二選一。")
			var forestry:bool=sim.council_available(seat,selected_facility,"forestry")
			_royal_set("royal_forestry","林業議會" if forestry else "林業未解鎖",available and can_pay and forestry,"45糧40木15鐵；30秒。需已完成林場及實際交付8木。永久二選一；每次補種64木。")
		elif state.choice=="exchequer" and site.market_order.is_empty() and not grand_controls.charter_mode:
			var source:int=grand_controls.market_source
			for k:int in 3:
				if k==source:continue
				var quote:Dictionary=sim.advanced_quote(seat,source,k)
				if quote.is_empty():continue
				var fee:Array=[0,0,0];fee[source]=quote.paid
				_royal_set("royal_advanced_%d"%k,"%d%s換%d%s"%( [quote.paid,["糧","木","鐵"][source],quote.amount,["糧","木","鐵"][k]] ),grand_controls._afford(fee),"財政兌換14秒；實際付款，取消不退款。")
		if state.choice!="":hint_label.text="皇家議會｜"+("財政" if state.choice=="exchequer" else "林業")
	elif grand_controls.woodlot_selected() and state.choice=="forestry":
		if site.done and sim.woodlot_replant_available(seat,selected_facility):
			_royal_set("royal_expand","擴林補種" if grand_controls.replant_worker_valid() else "先選空手村民",grand_controls.replant_worker_valid() and grand_controls._afford(FlagModel.FOREST_COST),"25糧4鐵，村民18秒實際工序，完工一次64木；不直接入庫。")
		if site.has("timber") and site.done:
			var timber:Dictionary=sim.stock[site.timber]
			var expanded:bool=sim.royal_records.any(func(r):return r.kind=="forest" and r.outcome=="complete" and r.timber==site.timber and r.generation==timber.generation)
			if expanded:
				hint_label.text="擴林 %d/64木"%timber.left
				if grand_controls.buttons.size()>0 and grand_controls.actions[0]=="grand_replant" and timber.left>0:grand_controls.buttons[0].text="林場 %d/64木"%timber.left
		elif cancel_kind=="forest":
			hint_label.text="擴林工程 %d秒"%ceili(site.remaining)
	if cancel_kind!="":
		_royal_set("royal_cancel","確定取消" if not royal_cancel_armed.is_empty() else "取消不退款",true,"再次確認取消；所有已付款項不退款。")

	_royal_hide_unseen()

func compact_grid_present():
	_refresh_royal_context()
	super.compact_grid_present()
	_queue_folio()

func command(action:String):
	if not action.begins_with("royal_"):
		royal_cancel_armed.clear();super.command(action);return
	if not _royal_context() or not royal_command_buttons.has(action):return
	var button:Button=royal_command_buttons[action]
	if not is_instance_valid(button) or not button.is_visible_in_tree() or button.disabled:return
	var ok:=false
	if action=="royal_cancel":
		var kind:=_royal_cancel_type()
		if kind=="":return
		if royal_cancel_armed!=[selected_facility,kind]:
			royal_cancel_armed=[selected_facility,kind];status="再按確定取消，付款不退款。";refresh(0.);return
		match kind:
			"council":ok=sim.cancel_royal_council(seat)
			"exchange":ok=sim.cancel_advanced_market_trade(seat,selected_facility)
			"forest":ok=sim.cancel_expanded_replant(seat,selected_facility)
		royal_cancel_armed.clear();status="已取消，不退款。" if ok else "目前不能取消。"
	elif action in ["royal_exchequer","royal_forestry"]:
		ok=sim.begin_royal_council(seat,selected_facility,"exchequer" if action=="royal_exchequer" else "forestry")
		if ok:grand_controls.charter_mode=false
		status="皇家議會已付款，研發中。" if ok else "未付款，條件未達成。"
	elif action.begins_with("royal_advanced_"):
		ok=sim.advanced_market_trade(seat,selected_facility,grand_controls.market_source,int(action.get_slice("_",2)))
		status="財政兌換已付款。" if ok else "未付款，條件未達成。"
	elif action=="royal_expand" and grand_controls.woodlot_selected() and grand_controls.replant_worker_valid():
		ok=sim.expanded_replant(seat,grand_controls.replant_worker,selected_facility)
		if ok:
			grand_controls.replant_pending_site=selected_facility;grand_controls.replant_generation=sim.stock[sim.sites[selected_facility].timber].generation;grand_controls.replant_worker=-1;grand_controls.replant_target=-1
		status="擴林已付款，村民補種中。" if ok else "未付款，條件未達成。"
	refresh(0.)

## Royal-only passive command folio. Do not alter Royal dispatch, model, slots
## or legacy V3/River pages. Synchronous modal/retire restores real card alpha.
func _hide_folio():
	if is_instance_valid(folio):folio.restore()
func _queue_folio():
	if folio_queued:return
	folio_queued=true
	_sync_folio.call_deferred()
func _sync_folio():
	folio_queued=false
	if get_script().resource_path!="res://frontier_v10_regional_royal_product_landscape_view.gd" or not _battle_scope() or _css_portrait_blocked() or not is_instance_valid(compact_action_grid) or not compact_action_grid.visible or not compact_action_grid.is_visible_in_tree() or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or match_paused or transition_pending or match_menu_open() or expanded_map_open() or debrief!=null or sim.winner>=0:
		_hide_folio();return
	if not is_instance_valid(folio):
		folio=Folio.new();folio.name="CommandFolio";folio.mouse_filter=Control.MOUSE_FILTER_IGNORE;folio.focus_mode=Control.FOCUS_NONE
		compact_action_grid.get_parent().add_child(folio)
	folio.update_deck(self,compact_action_grid,console_plan.scale,console_commands)
