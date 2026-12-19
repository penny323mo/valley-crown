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
	if not expect(scene.placement and scene.stop_placement.visible and scene.command_tabs.army.disabled,"Missing visible preview cancellation"):return
	scene.cancel_construction_preview()
	if not expect(not scene.stop_placement.visible and not scene.placement and scene.m.sides[0].bank[1]==wood and scene.building_jobs.size()==jobs,"Cancel changed game state"):return
	scene.selected.assign([scene.m.troops[0].id])
	scene.refresh_hud()
	if not expect(scene.command_view=="army" and scene.mobile.actions.spear.visible and not scene.mobile.actions.cottage.visible,"Army selection did not choose army view"):return
	scene.selected.clear()
	scene.selected_workers.assign([scene.labor.units[0].id])
	scene.refresh_hud()
	if not expect(scene.command_view=="build" and scene.mobile.actions.cottage.visible,"Worker selection did not choose construction view"):return
	print("Context commands: non-overlap, cancellation, worker and army modes")
	quit(0)
