extends SceneTree

func _initialize():
	call_deferred("capture")

func capture():
	var board=load("res://prototype.tscn").instantiate()
	board.match_state.ai_enabled=false
	root.add_child(board)
	board.set_process(false)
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
