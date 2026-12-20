extends SceneTree

func _initialize():call_deferred("run")

func touch(index:int,p:Vector2,pressed:bool,canceled:bool=false):
	var e:=InputEventScreenTouch.new()
	e.index=index;e.position=p;e.pressed=pressed;e.canceled=canceled
	root.push_input(e,true)

func drag(index:int,p:Vector2):
	var e:=InputEventScreenDrag.new()
	e.index=index;e.position=p
	root.push_input(e,true)

func model(r:Node)->Dictionary:
	return {"time":r.m.now,"bank":r.m.sides[0].bank.duplicate(),"selected":r.selected.duplicate(),
		"workers":r.selected_workers.duplicate(),"goals":r.m.troops.map(func(t):return t.goal),
		"rally":r.m.sides[0].rally,"site":r.selected_site,"knowledge":r.scout.cells.duplicate()}

func foe_marks(map:Control,kind:String)->Array:
	return map.markers.filter(func(z):return z.kind==kind and z.team==1)

func run():
	var r=load("res://realm.tscn").instantiate()
	root.add_child(r)
	r.set_process(false)
	var map:Control=r.overview
	assert(not map.visible)
	r.begin("wardens");r.m.ai_enabled=false
	await process_frame
	assert(map.visible and map.camera_rect.has_area())
	assert(map.markers.any(func(z):return z.kind=="keep" and z.team==0))
	assert(map.markers.any(func(z):return z.kind=="unit" and z.team==0))
	assert(foe_marks(map,"keep").is_empty())
	var fog_before:Array=map.markers.duplicate(true)
	r.m.territory_hold[1]=31.2
	r.refresh_hud()
	assert(r.objective.text.begins_with("敵軍守點　尚餘 89 秒"))
	assert("敵堡 未偵察" in r.objective.text and map.markers==fog_before,"Public countdown must not reveal sites")
	r.m.territory_hold[1]=0.0;r.refresh_hud()
	assert(r.objective.text.begins_with("據點計時 0／120 秒"))
	# A live foe and differently owned camp must never break fog.
	r.m.spawn(1,"spear")
	var foe:Dictionary=r.m.troops[-1]
	foe.pos=Vector2(805,270);foe.goal=foe.pos
	r.apply_fog()
	assert(foe_marks(map,"unit").is_empty())
	r.scout.step(0,[{"pos":foe.pos,"radius":70.0}],true);r.apply_fog()
	assert(foe_marks(map,"unit").size()==1 and foe_marks(map,"keep").size()==1)
	r.scout.step(0,[],true);r.apply_fog()
	assert(foe_marks(map,"unit").is_empty() and foe_marks(map,"keep").size()==1)
	r.m.site_state[4].owner=0;r.apply_fog()
	assert(foe_marks(map,"keep").size()==1,"Remembered camps must not leak new ownership")
	# Reset right back to a clean match; everything must be recomputed.
	r.begin("wardens");r.m.ai_enabled=false
	assert(foe_marks(map,"keep").is_empty())
	r.selected.assign([r.m.troops[0].id])
	r.refresh_hud()
	var unchanged=model(r)
	var viewport_before:Rect2=map.camera_rect
	var target:Vector2=map.global_position+map.photo(Vector2(700,215))
	touch(0,target,true)
	assert(r.mobile.fingers.is_empty(),"Minimap finger must not enter world router")
	touch(0,target,false)
	assert(r.pan.x>4.0 and map.camera_rect!=viewport_before)
	assert(model(r)==unchanged,"Camera tap must never move troops, advance time or reveal fog")
	var pan:Vector2=r.pan
	touch(0,target,true);drag(0,target+Vector2(31,0));touch(0,target+Vector2(31,0),false)
	assert(r.pan==pan and model(r)==unchanged,"Drag is not a camera click or a box selection")
	touch(0,target,true);touch(1,target-Vector2(132,0),true)
	touch(0,target,false);touch(1,target-Vector2(132,0),false)
	assert(r.pan==pan and r.mobile.fingers.is_empty(),"Two-finger map interaction must not jump camera or leak world actions")
	touch(0,target,true);touch(0,target,false,true)
	assert(r.pan==pan)
	var mouse_target:Vector2=map.global_position+map.photo(Vector2(315,270))
	for pressed in [true,false]:
		var click:=InputEventMouseButton.new()
		click.button_index=MOUSE_BUTTON_LEFT;click.position=mouse_target;click.pressed=pressed
		root.push_input(click,true)
	assert(r.pan.x<0 and model(r)==unchanged)
	var world_tap_at=Vector2(400,216)
	touch(0,world_tap_at,true);drag(0,target);touch(0,target,false)
	assert(map.touches.is_empty(),"A live world gesture must not get captured by the map halfway")
	r.arm_building("cottage");r.refresh_hud()
	assert(r.placement and not map.visible)
	r.cancel_construction_preview()
	assert(map.visible)
	r.credits_menu.show();r.refresh_hud()
	assert(not map.visible)
	r.credits_menu.hide();r.refresh_hud()
	assert(map.visible)
	for surface in [Vector2i(568,320),Vector2i(844,390)]:
		root.size=surface
		for i in 3:await process_frame
		r.layout_hud()
		var box:Rect2=map.get_global_rect()
		assert(root.get_visible_rect().encloses(box))
		assert(not box.intersects(r.hud_top.get_global_rect()))
		assert(not box.intersects(r.hud_lower.get_global_rect()))
		r.hint="馬廄正在訓練騎兵。　｜　弓兵 7秒　騎兵 6秒"
		r.refresh_hud()
		var status:Rect2=r.feedback.get_global_rect()
		assert(status.size.x<=r.hud_lower.size.x-29.0)
		assert(status.position.y>=r.focus.get_global_rect().end.y-1.0,"Status and selection text overlap")
		for tab in r.command_tabs.values():
			assert(not status.intersects(tab.get_global_rect()),"Queue status is covered by command tabs")
		for button in r.mobile.actions.values():
			if button.is_visible_in_tree():
				assert(not status.intersects(button.get_global_rect()),"Queue status is covered by an action %s %s" % [status,button.get_global_rect()])

		assert(not box.intersects(r.objective.get_parent().get_global_rect()))
		var to_css:float=minf(float(surface.x)/root.get_visible_rect().size.x,float(surface.y)/root.get_visible_rect().size.y)
		assert(map.Chart.size.y*to_css>=44.0 and map.Chart.size.x*to_css>=44.0)
		print("Map responsive contract ",surface," active chart CSS dimensions ",map.Chart.size*to_css)
	r.show_briefing()
	assert(not map.visible)
	print("Map input, fog, per-camp observed affiliation and camera rectangle contract passed")
	quit()
