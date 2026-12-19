extends SceneTree

func _initialize():
	call_deferred("capture")

func capture():
	var board=load("res://prototype.tscn").instantiate()
	var raid=OS.get_environment("VC_SCENARIO")=="raid"
	board.match_state.ai_enabled=raid
	root.add_child(board)
	board.set_process(false)
	if raid:
		for i in range(800):
			if i%60==0:
				var m=board.match_state
				if m.sides[0].queue.size()<2 and not m.enqueue(0,"bow"):m.enqueue(0,"spear")
				m.set_workers(0,[2,3,0])
				var n=m.troops.filter(func(u):return u.team==0).size()
				m.order(0,Vector2(804,270) if n>=3 else Vector2(289,118))
			board.match_state.step(0.05)
	if OS.get_environment("VC_SCENARIO")=="withdraw":
		var m=board.match_state
		m.spawn(0,"horse");m.spawn(0,"bow");m.spawn(1,"spear")
		var horse=m.troops[0];var reserve=m.troops[1];var spear=m.troops[2]
		horse.pos=Vector2(525,240);reserve.pos=Vector2(371,142);spear.pos=Vector2(555,240)
		spear.goal=spear.pos;reserve.goal=reserve.pos
		board.chosen=[horse.id]
		if "disengage" in horse:
			m.order(0,Vector2(320,240),[horse.id],true)
			board.msg("Selected cavalry withdrawing; reserve holds position.")
		else:
			m.order(0,Vector2(320,240),[horse.id])
			board.msg("Selected cavalry ordered back; reserve holds position.")
		for i in range(24):m.step(0.05)
	board._process(0.0)
	board.queue_redraw()
	await process_frame
	await RenderingServer.frame_post_draw
	var image=root.get_texture().get_image()
	if image==null or image.get_size()!=Vector2i(960,540):
		printerr("Capture did not return the real 960x540 game viewport")
		quit(1)
		return
	quit(0 if image.save_png(OS.get_environment("VC_CAPTURE"))==OK else 1)
