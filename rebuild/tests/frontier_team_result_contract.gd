extends SceneTree
const Team=preload("res://frontier_team_view.tscn")
func _initialize():call_deferred("run")
func capture(count:int,phase:String):
	var folder:=OS.get_environment("VC_TEAM_RESULT_OUT")
	if folder.is_empty():return
	for frame in 3:
		await process_frame
		await RenderingServer.frame_post_draw
	var im:=root.get_texture().get_image()
	assert(im.get_size()==Vector2i(844,390))
	assert(im.save_png(folder+"/team-%d-%s-844x390.png" % [count,phase])==OK)

func run():
	root.size=Vector2i(844,390)
	var view=Team.instantiate()
	root.add_child(view)
	view.set_process(false)
	for count in [4,6]:
		assert(view.open_map(count))
		assert(not view.end_card.visible)
		view.command("rematch")
		assert(view.sim.ticks==0 and not view.end_card.visible)
		for k in 2400:
			if view.sim.winner>=0:break
			view.advance_one()
		assert(view.sim.winner>=0,"natural match did not finish")
		view.refresh(0.0)
		await process_frame
		assert(view.end_card.visible and view.rematch_button.visible)
		assert(view.end_title.text in ["石衛勝出","灰原勝出"] and not view.end_detail.text.is_empty())
		assert(root.get_visible_rect().encloses(view.rematch_button.get_global_rect()))
		print("TEAM_TERMINAL %d ticks=%d title=%s condition=%s" % [count,view.sim.ticks,view.end_title.text,view.sim.reason])
		await capture(count,"natural-result")
		view.rematch_button.pressed.emit()
		await process_frame
		assert(view.sim.players.size()==count and view.sim.winner==-1 and not view.end_card.visible)
		assert(view.sim.sites.is_empty() and view.sim.team_flags()==[0,0] and view.sim.ticks==0)
		await capture(count,"rematch")
	quit()
