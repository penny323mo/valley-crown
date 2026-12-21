extends SceneTree
const Team=preload("res://frontier_team_view.tscn")

func _initialize():call_deferred("run")

func run():
	var view=Team.instantiate()
	root.add_child(view)
	view.set_process(false)
	var checked:=0
	for resolution in [Vector2i(844,390),Vector2i(568,320)]:
		root.size=resolution
		await process_frame
		await process_frame
		for seats in [4,6]:
			assert(view.open_map(seats))
			await process_frame
			await process_frame
			var boxes:Array[Rect2]=[]
			var active:Rect2=root.get_visible_rect()
			var raw:=root.get_stretch_transform()
			for panel_name in ["TeamHeader","CommandDeck"]:
				var panel:Control=view.find_child(panel_name,true,false)
				assert(panel!=null)
				var rect:=panel.get_global_rect()
				assert(active.has_point(rect.position) and active.grow(1).has_point(rect.end))
				boxes.append(rect)
				var buttons:=panel.find_children("*","Button",true,false).filter(func(b):return b.is_visible_in_tree())
				assert(buttons.size()==(3 if panel_name=="TeamHeader" else 5))
				for button in buttons:
					var target:Rect2=button.get_global_rect()
					assert(rect.encloses(target) and target.size.y*raw.get_scale().y>=35.0)
					if panel_name=="CommandDeck":assert(button.icon!=null)
					checked+=1
			assert(not boxes[0].intersects(boxes[1]))
			for key in view.sim.players[0].worker_ids:
				var w:Node3D=view.units[key]
				var p:Vector2=view.camera.unproject_position(w.position+Vector3.UP*0.52)
				for rect in boxes:assert(not rect.has_point(p))
			# Isolate HUD geometry; the native rally test separately proves
			# normal paid build, selection and actual troop movement.
			view.sim.sites.append({"owner":0,"pos":view.sim.players[0].entry,"kind":"barracks","done":true,"queue":[]})
			view.selected_facility=0
			view.refresh(0)
			await process_frame
			await process_frame
			var deck:Control=view.find_child("CommandDeck",true,false)
			var targets:=deck.find_children("*","Button",true,false).filter(func(b):return b.is_visible_in_tree())
			assert(targets.size()==5 and view.rally_arm in targets and view.rally_clear in targets)
			assert(not view.ordinary_build_buttons.any(func(b):return b.is_visible_in_tree()))
			var deck_rect:=deck.get_global_rect()
			assert(active.has_point(deck_rect.position) and active.grow(1).has_point(deck_rect.end) and not boxes[0].intersects(deck_rect))
			for button in targets:
				var target:Rect2=button.get_global_rect()
				assert(deck_rect.encloses(target) and target.size.y*raw.get_scale().y>=35.0 and button.icon!=null)
				checked+=1
			print("HUD %s %d seats %s" % [resolution,seats,boxes])
	print("TEAM_HUD validated %d visible press targets" % checked)
	quit()
