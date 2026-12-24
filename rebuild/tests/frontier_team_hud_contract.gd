extends SceneTree
const Team=preload("res://frontier_team_view.tscn")
const Grand=preload("res://frontier_grand_controls.gd")

# Exact historic geometry checks, now contextual pages rather than the
# obsolete simultaneously visible build+training command row.
func _initialize():call_deferred("run")

func visible_buttons(panel:Control)->Array:
	return panel.find_children("*","Button",true,false).filter(func(b):return b.is_visible_in_tree())

func panel_rect(panel:Control,active:Rect2)->Rect2:
	var r:=panel.get_global_rect()
	assert(active.has_point(r.position) and active.grow(1).has_point(r.end))
	return r

func check_page(panel:Control,expected:Array,icon_actions:Array,active:Rect2,raw:Transform2D,header_rect:Rect2,label:String)->int:
	var actual:=visible_buttons(panel)
	print("HUD_PAGE ",label," count=",actual.size()," texts=",actual.map(func(b):return b.text)," names=",actual.map(func(b):return str(b.name)))
	assert(actual.size()==expected.size())
	assert(expected.all(func(b):return b!=null and actual.has(b)))
	var r:=panel_rect(panel,active)
	assert(not header_rect.intersects(r))
	for b in actual:
		var target:Rect2=b.get_global_rect()
		assert(r.encloses(target) and target.size.y*raw.get_scale().y>=35.0)
		if icon_actions.has(b):assert(b.icon!=null)
	return actual.size()

func check_header(panel:Control,view,active:Rect2,raw:Transform2D)->int:
	var bs:=visible_buttons(panel)
	var expected:Array=["四人","六人","回主城"]
	var names:Array=["TeamMap4","TeamMap6","TeamHome"]
	var grand_ready:bool=Grand.QUALIFIED and Grand.assets_ready()
	if grand_ready:
		expected.append("大型王國");names.append("GrandModeToggle")
		if Grand.FORESTRY_QUALIFIED and Grand.forestry_assets_ready():
			expected.append("林場");names.append("GrandForestryToggle")
	print("HUD_HEADER count=",bs.size()," texts=",bs.map(func(b):return b.text)," names=",bs.map(func(b):return str(b.name))," grand_assets=",grand_ready)
	assert(not view.sim.grand_economy() and not view.stronghold_dev)
	assert(bs.map(func(b):return b.text)==expected)
	if grand_ready:assert(bs.map(func(b):return str(b.name))==names)
	var r:=panel_rect(panel,active)
	for b in bs:
		var target:Rect2=b.get_global_rect()
		assert(r.encloses(target) and target.size.y*raw.get_scale().y>=35.0)
	return bs.size()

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
			var active:Rect2=root.get_visible_rect()
			var raw:=root.get_stretch_transform()
			var header:Control=view.find_child("TeamHeader",true,false)
			var deck:Control=view.find_child("CommandDeck",true,false)
			assert(header!=null and deck!=null)
			checked+=check_header(header,view,active,raw)
			var header_rect:=panel_rect(header,active)
			var tabs:Array=[view.deck_build_tab,view.deck_train_tab]
			assert(tabs[0]!=null and tabs[1]!=null and tabs[0].name=="BuildCategory" and tabs[1].name=="TrainingCategory")
			assert(view.ordinary_build_buttons.size()==2 and view.training_buttons.size()==3)
			assert(view.deck_category=="build")
			checked+=check_page(deck,tabs+view.ordinary_build_buttons,view.ordinary_build_buttons,active,raw,header_rect,"build")
			assert(not view.training_buttons.any(func(b):return b.is_visible_in_tree()))
			var boxes:Array[Rect2]=[header_rect,panel_rect(deck,active)]
			for key in view.sim.players[0].worker_ids:
				var w:Node3D=view.units[key]
				var p:Vector2=view.camera.unproject_position(w.position+Vector3.UP*0.52)
				for rect in boxes:assert(not rect.has_point(p))
			# Use the real category control's pressed signal. Model stays
			# unchanged; this is a presentation-only geometry contract.
			tabs[1].pressed.emit()
			await process_frame
			await process_frame
			assert(view.deck_category=="train")
			checked+=check_page(deck,tabs+view.training_buttons,view.training_buttons,active,raw,header_rect,"train")
			assert(not view.ordinary_build_buttons.any(func(b):return b.is_visible_in_tree()))
			assert(not view.rally_arm.is_visible_in_tree() and not view.rally_clear.is_visible_in_tree())
			# Historical synthetic completed site is retained solely to
			# isolate contextual HUD geometry. Actual paid build/selection/
			# movement are covered by the separate native TeamView contract.
			view.sim.sites.append({"owner":0,"pos":view.sim.players[0].entry,"kind":"barracks","done":true,"queue":[]})
			view.selected_facility=0
			view.refresh(0)
			await process_frame
			await process_frame
			assert(view.sim.can_edit_rally(0,0))
			assert(view.deck_category=="train")
			checked+=check_page(deck,tabs+view.training_buttons,view.training_buttons,active,raw,header_rect,"selected production train")
			assert(not view.ordinary_build_buttons.any(func(b):return b.is_visible_in_tree()))
			tabs[0].pressed.emit()
			await process_frame
			await process_frame
			assert(view.deck_category=="build" and tabs[0].text=="集結")
			var rally:Array=[view.rally_arm,view.rally_clear]
			checked+=check_page(deck,tabs+rally,rally,active,raw,header_rect,"selected production rally")
			assert(not view.ordinary_build_buttons.any(func(b):return b.is_visible_in_tree()) and not view.training_buttons.any(func(b):return b.is_visible_in_tree()))
			print("HUD ",resolution," ",seats," seats | explicit build/train/rally pages | ",boxes)
	print("TEAM_HUD validated ",checked," visible press targets")
	quit()
