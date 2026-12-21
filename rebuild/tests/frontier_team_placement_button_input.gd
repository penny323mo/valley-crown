extends SceneTree
const Team=preload("res://frontier_team_view.tscn")
var failed:=0
var checks:=0
func _initialize():call_deferred("run")
func need(ok:bool,description:String):
	checks+=1
	if not ok:failed+=1;printerr("FAIL ",description)
func send(logical:Vector2):
	var physical:=root.get_stretch_transform()*logical
	for pressed in [true,false]:
		var e:=InputEventScreenTouch.new()
		e.index=0
		e.pressed=pressed
		e.position=physical
		Input.parse_input_event(e)
		Input.flush_buffered_events()
		await process_frame
func run():
	var view=Team.instantiate()
	view.enable_bots=false
	root.add_child(view)
	view.set_process(false)
	need(Input.emulate_mouse_from_touch,"normal touch -> actual Button hit")
	for resolution in [Vector2i(844,390),Vector2i(568,320)]:
		root.size=resolution
		await process_frame
		await process_frame
		for seats in [4,6]:
			need(view.open_map(seats),"touchable %dP" % seats)
			await process_frame
			await process_frame
			var worker:int=view.sim.players[0].worker_ids[0]
			await send(view.camera.unproject_position(view.units[worker].position+Vector3.UP*0.52))
			need(view.picked_units()==[worker],"raw touch selects actual worker")
			var barracks:Button=view.ordinary_build_buttons[0]
			var stable:Button=view.ordinary_build_buttons[1]
			var deck:Control=view.find_child("CommandDeck",true,false)
			var bank:Array=view.sim.players[0].bank.duplicate()
			for pair in [[barracks,"barracks","兵營"],[stable,"stable","馬廄"]]:
				var button:Button=pair[0]
				await send(button.get_global_rect().get_center())
				view.refresh(0)
				await process_frame
				need(view.pending==pair[1] and button.text=="取消","real button touch arms labelled cancel %s" % pair[1])
				var buttons:=deck.find_children("*","Button",true,false).filter(func(b):return b.is_visible_in_tree())
				need(buttons.size()==5,"armed still five usable controls")
				for target in buttons:
					var box:Rect2=target.get_global_rect()
					need(deck.get_global_rect().encloses(box) and box.size.y*root.get_stretch_transform().get_scale().y>=35.0 and target.icon!=null,"normal icon and full-size target fit")
				await send(button.get_global_rect().get_center())
				view.refresh(0)
				await process_frame
				need(view.pending.is_empty() and button.text==pair[2],"real button touch cancels and restores its label")
				need(view.sim.sites.is_empty() and view.sim.players[0].bank==bank and view.picked_units()==[worker],"button touch cancel retains crew and cash")
			var wood:int=view.sim.players[0].stocks[1]
			await send(view.camera.unproject_position(view.where(view.sim.stock[wood].pos)))
			need(view.sim.people[worker].mode=="gather" and view.sim.people[worker].job==wood,"real ground touch still gathers after cancellation")
			print("ACTUAL GUI TOUCH ",resolution," ",seats," seats")
	print("ACTUAL GUI TOUCH ",checks-failed,"/",checks)
	quit(1 if failed else 0)
