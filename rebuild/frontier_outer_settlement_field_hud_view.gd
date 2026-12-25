extends "frontier_outer_settlement_title_view.gd"
## Guarded route only. Presentation overlay; codecs, model, bot, save keys,
## existing control signals, touch, camera and old routes remain unchanged.
const FieldHUD=preload("res://frontier_v9_pocket_guarded_field_hud.gd")
var field_hud_layout:Dictionary={}
func make_ui():
	super.make_ui()
	if SaveScope.enabled() and _lab_scope():
		FieldHUD.style_field(self)
		mount_outer_controls()
func compact_grid_tile(button:Button,grand:bool=false):
	super.compact_grid_tile(button,grand)
	if SaveScope.enabled() and _lab_scope():FieldHUD.style_command(button)
func mount_player_pause()->bool:
	if not super.mount_player_pause():return false
	if not SaveScope.enabled():return false
	field_hud_layout.clear()
	if not pause_ui.resized.is_connected(reflow_guarded_pause):pause_ui.resized.connect(reflow_guarded_pause,CONNECT_DEFERRED)
	reflow_guarded_pause.call_deferred()
	settle_guarded_pause.call_deferred(pause_ui)
	return true
func reflow_guarded_pause():
	if SaveScope.enabled() and _lab_scope() and not title_active and is_instance_valid(pause_ui) and pause_ui.get_script()==PlayerPause:field_hud_layout=FieldHUD.layout_pause(self)
func settle_guarded_pause(expected:Control):
	# Allow Control minimum-size invalidation to finish, then reapply only
	# to the same still-mounted exact pause. No old scene or timer wiring.
	if not is_inside_tree():return
	await get_tree().process_frame
	if is_inside_tree() and is_instance_valid(expected) and is_same(pause_ui,expected) and expected.get_script()==PlayerPause:reflow_guarded_pause()
func set_match_paused(paused:bool,background:bool=false):
	super.set_match_paused(paused,background)
	if paused:reflow_guarded_pause()
func toggle_realm_render_quality():
	super.toggle_realm_render_quality()
	if match_paused and is_instance_valid(pause_ui) and pause_ui.get_script()==PlayerPause:
		reflow_guarded_pause()
		settle_guarded_pause.call_deferred(pause_ui)

# New explicit route only; actual model validates all payments and occupancy.
var outer_build_button:Button
var outer_hire_button:Button
var outer_cancel_worker_button:Button
var outer_abandon_button:Button
var outer_confirm:=""
func outer_full_sight(i:int)->bool:
	if not _lab_scope() or i<0 or i>=sim.sites.size():return false
	var s:Dictionary=sim.sites[i]
	return s.kind==sim.SETTLEMENT_KIND and visible_now(s.pos) and sim._visible(seat,s.pos) and sim.site_footprint(s.kind,s.pos).all(func(c):return visible_now(c) and sim._visible(seat,c))
func outer_selected_site()->int:
	if not outer_full_sight(selected_facility):return -1
	var s:Dictionary=sim.sites[selected_facility]
	return selected_facility if s.owner==seat and s.hp>0. else -1
func outer_afford(cost:Array)->bool:
	var bank:Array=sim.bank(seat)
	for i:int in cost.size():
		if bank[i]<cost[i]:return false
	return true
func mount_outer_controls():
	outer_confirm=""
	outer_build_button=order_button("前線村落","outer_build","res://ui/house.svg")
	outer_hire_button=order_button("村民","outer_hire","res://ui/villager.svg")
	outer_cancel_worker_button=order_button("取消村民","outer_cancel_worker")
	outer_abandon_button=order_button("取消村落","outer_abandon")
	outer_build_button.name="OuterSettlementBuild"
	outer_hire_button.name="OuterSettlementHire"
	outer_cancel_worker_button.name="OuterSettlementCancelWorker"
	outer_abandon_button.name="OuterSettlementAbandon"
	bind_command_price(outer_build_button,"outer_build",sim.SETTLEMENT_SPEC.cost)
	bind_command_price(outer_hire_button,"outer_hire",sim.WORKER_COST)
	outer_build_button.tooltip_text="時代II｜50糧70木20鐵｜18秒｜需先佔有據點"
	outer_hire_button.tooltip_text="35糧15木｜12秒｜人口上限"
	for b:Button in [outer_build_button,outer_hire_button,outer_cancel_worker_button,outer_abandon_button]:
		compact_grid_add(b,compact_action_grid);b.hide()
func refresh_outer_controls():
	if not is_instance_valid(outer_build_button) or not _lab_scope():return
	var i:=outer_selected_site()
	var armed:bool=pending==sim.SETTLEMENT_KIND
	var worker:bool=picked_units().any(func(id):return not sim._actor(seat,id,true).is_empty())
	outer_build_button.visible=i<0 and deck_category=="build" and (worker or armed)
	outer_build_button.text="取消村落" if armed else ("前線村落" if sim.players[seat].age>=2 else "需時代II")
	outer_build_button.disabled=not armed and (not worker or sim.players[seat].age<2 or not sim._slot_available(seat) or not outer_afford(sim.SETTLEMENT_SPEC.cost))
	outer_hire_button.hide();outer_cancel_worker_button.hide();outer_abandon_button.hide()
	if i<0:outer_confirm="";return
	var s:Dictionary=sim.sites[i]
	outer_hire_button.visible=s.done
	var room:bool=sim.worker_population(seat)+int(sim.players[seat].worker_ready>0)+sim._local_reservations(seat)<sim.worker_cap(seat)
	outer_hire_button.disabled=not sim._ready_site(seat,i) or s.local_pending or not room or not outer_afford(sim.WORKER_COST)
	outer_hire_button.text="排隊中" if s.local_pending else ("人口上限" if not room else "村民")
	outer_cancel_worker_button.visible=s.local_pending
	outer_cancel_worker_button.text="再點確認" if outer_confirm=="outer_cancel_worker" else "取消村民"
	outer_abandon_button.show()
	outer_abandon_button.text="再點確認" if outer_confirm=="outer_abandon" else "取消村落"
func placement_ui_kind(kind:String)->bool:
	return (_lab_scope() and kind==sim.SETTLEMENT_KIND) or super.placement_ui_kind(kind)
func compact_grid_armed_button()->Button:
	if _lab_scope() and pending==sim.SETTLEMENT_KIND:return outer_build_button
	return super.compact_grid_armed_button()
func _command_original(action:String):
	if action not in ["outer_build","outer_hire","outer_cancel_worker","outer_abandon"]:
		outer_confirm="";super._command_original(action);return
	if not _lab_scope() or title_active or transition_pending or match_paused or debrief!=null or match_menu_open():return
	if action=="outer_build":
		outer_confirm=""
		if pending==sim.SETTLEMENT_KIND:
			pending="";status="已取消建造前線村落。";return
		if not is_instance_valid(outer_build_button) or outer_build_button.disabled:return
		pending=sim.SETTLEMENT_KIND;rally_mode=false;selected_facility=-1;deck_category="build"
		status="據點附近可見空地｜未付款"
		return
	var i:=outer_selected_site()
	if i<0:return
	if action=="outer_hire":
		outer_confirm=""
		status="已付款｜村民排隊中" if sim.hire_local_worker(seat,i) else "未付款｜村民未排隊"
		return
	if outer_confirm!=action:
		outer_confirm=action;status="再點確認｜不退款";return
	outer_confirm=""
	var ok:bool=sim.cancel_local_worker(seat,i) if action=="outer_cancel_worker" else sim.cancel_settlement(seat,i)
	status="已取消｜不退款" if ok else "未取消"
	if ok and action=="outer_abandon":selected_facility=-1
func _point_original(screen:Vector2):
	outer_confirm=""
	if not _lab_scope() or pending!=sim.SETTLEMENT_KIND:
		super._point_original(screen);return
	if title_active or transition_pending or match_paused or debrief!=null or match_menu_open():return
	var cell:=cell_at(ground_on_screen(screen))
	if visible_now(cell):
		for id:int in picked_units():
			if sim.build_open(seat,id,sim.SETTLEMENT_KIND,cell):
				status="已付款，村民出發建造前線村落。";grand_controls.build_site=sim.sites.size()-1;pending="";compact_grid_after_order();return
	status="揀可見空地，未付款。"
func facility_name(kind:String)->String:
	return "前線村落" if _lab_scope() and kind==sim.SETTLEMENT_KIND else super.facility_name(kind)
func facility_at(ground:Vector3,ray:Vector3)->int:
	var result:=super.facility_at(ground,ray)
	if not _lab_scope():return result
	var best:=INF if result<0 else where(sim.sites[result].pos).distance_squared_to(ground)
	if result>=0 and sim.sites[result].kind==sim.SETTLEMENT_KIND and not outer_full_sight(result):result=-1;best=INF
	for i:int in sim.sites.size():
		var s:Dictionary=sim.sites[i]
		if s.kind!=sim.SETTLEMENT_KIND or s.owner!=seat or s.hp<=0. or not outer_full_sight(i):continue
		if cell_at(ground) not in sim.site_footprint(s.kind,s.pos) and not TownArt.hit(facilities[i].model if facilities.has(i) else null,ground,ray):continue
		var d:=where(s.pos).distance_squared_to(ground)
		if d<best:result=i;best=d
	return result
func hostile_tower_at(ground:Vector3,ray:Vector3)->int:
	var result:=super.hostile_tower_at(ground,ray)
	if not _lab_scope():return result
	var best:=INF if result<0 else where(sim.sites[result].pos).distance_squared_to(ground)
	for i:int in sim.sites.size():
		var s:Dictionary=sim.sites[i]
		if s.kind!=sim.SETTLEMENT_KIND or sim.allied(seat,s.owner) or s.hp<=0. or not outer_full_sight(i):continue
		if cell_at(ground) not in sim.site_footprint(s.kind,s.pos) and not TownArt.hit(facilities[i].model if facilities.has(i) else null,ground,ray):continue
		var d:=where(s.pos).distance_squared_to(ground)
		if d<best:result=i;best=d
	return result
func select_facility(picked:int)->bool:
	outer_confirm=""
	if not super.select_facility(picked):return false
	if outer_selected_site()>=0:status="已選前線村落。"
	return true
func build_map_marks()->Array:
	var marks:=super.build_map_marks()
	return marks.filter(func(m):return m.kind!="facility" or m.role!=sim.SETTLEMENT_KIND or outer_full_sight(m.id)) if _lab_scope() else marks
func restrict_enemy_tower(i:int)->bool:
	if not _lab_scope() or sim.sites[i].kind!=sim.SETTLEMENT_KIND:return super.restrict_enemy_tower(i)
	var s:Dictionary=sim.sites[i]
	if not outer_full_sight(i) or s.hp<=0.:
		seen_sites.erase(i)
		if selected_facility==i:selected_facility=-1;rally_mode=false;outer_confirm=""
		if facilities.has(i):
			facilities[i].foundation.hide()
			if is_instance_valid(facilities[i].model):facilities[i].model.hide()
		return true
	seen_sites[i]=s.done
	if not facilities.has(i):
		var base:=HallArt.foundation(world,sim.map,sim.site_footprint(s.kind,s.pos))
		facilities[i]={"foundation":base,"model":null}
		var v:Dictionary=facilities[i]
		v.construction=ConstructionArt.mount(base,sim.map,sim.site_footprint(s.kind,s.pos),s.pos)
	var v:Dictionary=facilities[i]
	if s.done and not is_instance_valid(v.model):
		var holder:Node3D=settlement.build(world,where(s.pos),"cottage",sim.players[s.owner].team)
		if holder!=null:
			# Actual existing licensed house; fit body within reserved footprint.
			var span:=0.
			for mesh:MeshInstance3D in TownArt.meshes(holder):
				var aabb:=mesh.mesh.get_aabb()
				for corner:int in 8:
					var pt:=holder.to_local(mesh.to_global(aabb.get_endpoint(corner)))
					span=maxf(span,maxf(absf(pt.x),absf(pt.z)))
			if span>1.25:holder.scale=Vector3.ONE*(1.25/span)
			holder.name="OuterSettlementLicensedCottage"
			var cloth:=MeshInstance3D.new();var quad:=QuadMesh.new();quad.size=Vector2(.34,.48);cloth.mesh=quad
			var mat:=StandardMaterial3D.new();mat.albedo_color=TEAMS[sim.players[s.owner].team];mat.cull_mode=BaseMaterial3D.CULL_DISABLED
			cloth.material_override=mat;cloth.position=Vector3(.96,1.46,0.);cloth.name="OuterSettlementBanner";holder.add_child(cloth)
			var pole:=MeshInstance3D.new();var cylinder:=CylinderMesh.new();cylinder.top_radius=.025;cylinder.bottom_radius=.035;cylinder.height=1.72;pole.mesh=cylinder
			var wood:=StandardMaterial3D.new();wood.albedo_color=Color("#59442c");pole.material_override=wood;pole.position=Vector3(.78,.86,0.);holder.add_child(pole)
			v.model=holder
		else:push_error("Outer settlement licensed cottage unavailable")
	v.foundation.visible=not s.done
	ConstructionArt.present(v.foundation,v.construction,not s.done,s.owner==seat and not sim.frontier_flag_secure(seat,s.frontier_flag))
	if is_instance_valid(v.model):v.model.visible=s.done
	return true
func refresh_realm_card(summary:String):
	super.refresh_realm_card(summary)
	var i:=outer_selected_site()
	if i<0:return
	var s:Dictionary=sim.sites[i]
	realm_card_icon.texture=command_portrait("house");realm_card_icon.visible=realm_card_icon.texture!=null
	var safe:bool=sim.frontier_flag_secure(seat,s.frontier_flag)
	var caption:="村民35糧15木"
	if not safe:caption="受敵停工"
	elif not s.done:caption="建造中 %d秒"%ceili(s.remaining)
	elif s.local_pending:caption="等待空地" if s.local_left==0 else "村民 %d秒"%ceili(float(s.local_left)/10.)
	hint_label.text=caption;sync_realm_card_hint()
func refresh_deck():
	super.refresh_deck();refresh_outer_controls()
