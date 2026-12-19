extends SceneTree

func _initialize():call_deferred("test")

func expect(ok:bool, reason:String)->bool:
	if not ok:
		printerr(reason)
		quit(1)
	return ok

func test():
	var scene:Node=load("res://realm.tscn").instantiate()
	root.add_child(scene)
	scene.set_process(false)
	scene.begin("wardens")
	scene.economy_tick(0.05)
	for view in ["build","army","labor"]:
		scene.set_command_view(view)
		await process_frame
		await process_frame
		var usable:Rect2=root.get_visible_rect()
		var right:Rect2=scene.mobile.dock.get_global_rect()
		var tabs:Array=scene.command_tabs.values()
		if not expect(usable.encloses(right) and not tabs.any(func(tab):return tab.get_global_rect().intersects(right)),"Command columns overlap or escape: "+view):return
	scene.set_command_view("build")
	var wood:float=scene.m.sides[0].bank[1]
	var jobs:int=scene.building_jobs.size()
	scene.arm_building("cottage")
	scene.refresh_hud()
	if not expect(scene.placement and scene.stop_placement.is_visible_in_tree() and not scene.command_tabs.army.is_visible_in_tree() and not scene.mobile.dock.is_visible_in_tree(),"Placement obscures world with unrelated commands"):return
	var panel:Rect2=scene.placement_plate.get_global_rect()
	var usable:Rect2=root.get_visible_rect()
	var hit:Rect2=scene.stop_placement.get_global_rect()
	if not expect(usable.encloses(panel) and panel.size.y<=85 and panel.size.x<usable.size.x*0.55 and panel.encloses(hit) and hit.size.y>=75,"Compact placement should expose the center and fit its cancel target"):return
	scene.hint="此處有地形、樹木或建築阻擋。"
	scene.refresh_hud()
	if not expect(scene.placement_status.text==scene.hint,"Rejected site feedback was hidden"):return
	scene.cancel_construction_preview()
	if not expect(not scene.stop_placement.is_visible_in_tree() and scene.mobile.dock.is_visible_in_tree() and scene.hud_lower.is_visible_in_tree() and not scene.placement and scene.m.sides[0].bank[1]==wood and scene.building_jobs.size()==jobs,"Cancel changed game state"):return
	var candidate=scene.m.troops[0]
	var head:Vector2=scene.camera.unproject_position(scene.field(candidate.pos)+Vector3.UP*1.18)
	var body_ray=scene.position_from_pixel(head)
	if not expect(body_ray!=null and scene.board(body_ray).distance_to(candidate.pos)>17.0,"fixture must lie outside old foot radius"):return
	scene.selected.clear()
	scene.world_tap(head)
	if not expect(scene.selected==[candidate.id] and scene.hint.contains("直接攻擊"),"direct upper-body tap should select the soldier, clear stale hint"):return
	scene.m.spawn(1,"spear",candidate.pos+Vector2(70,0))
	var enemy=scene.m.troops[-1]
	var enemy_head:Vector2=scene.camera.unproject_position(scene.field(enemy.pos)+Vector3.UP*1.18)
	var enemy_ray=scene.position_from_pixel(enemy_head)
	scene.scout.reset()
	if not expect(enemy_ray!=null and scene.pick_combatant(enemy_head,scene.board(enemy_ray),1).is_empty(),"unseen enemy must never be targetable"):return
	scene.scan_front(0.0,true)
	scene.world_tap(enemy_head)
	if not expect(candidate.focus==enemy.id,"visible enemy upper-body tap should issue direct attack"):return

	scene.refresh_hud()
	if not expect(scene.command_view=="army" and scene.mobile.actions.spear.visible and not scene.mobile.actions.cottage.visible,"Army selection did not choose army view"):return
	scene.selected.clear()
	scene.selected_workers.assign([scene.labor.units[0].id])
	scene.refresh_hud()
	if not expect(scene.command_view=="build" and scene.mobile.actions.cottage.visible,"Worker selection did not choose construction view"):return
	print("Context commands: non-overlap, cancellation, worker and army modes")
	quit(0)
