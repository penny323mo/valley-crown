extends SceneTree
const Entry=preload("res://frontier_team_view.tscn")
var fails=0
var checks=0

func _initialize():
	call_deferred("run")

func expect(value:bool,desc:String):
	checks+=1
	if not value:
		fails+=1
		push_error(desc)

func click(view:Node3D,p:Vector3):
	var event=InputEventMouseButton.new()
	event.button_index=MOUSE_BUTTON_LEFT
	event.pressed=true
	event.position=view.camera.unproject_position(p)
	view._unhandled_input(event)

func screen_touch(view:Node3D,id:int,pos:Vector2,pressed:bool):
	var touch=InputEventScreenTouch.new()
	touch.index=id
	touch.position=pos
	touch.pressed=pressed
	view._unhandled_input(touch)

func verify_stable_art(view:Node3D):
	var stage:=Node3D.new()
	stage.visible=false
	view.add_child(stage)
	for team in [0,1]:
		var authored:Node3D=view.settlement.build(stage,Vector3.ZERO,"stable",team,true)
		var facade:=authored.get_node_or_null("DoubleBayStable") as MeshInstance3D
		expect(facade!=null,"Team stable loads its authored open-bay facade")
		if facade!=null:
			var b:=facade.get_aabb()
			expect(b.position.x*1.4>=-1.84 and b.end.x*1.4<=1.84 and b.position.z*1.4>=-1.21 and b.end.z*1.4<=1.21,
				"Scaled stable facade fits typed world bounds")
			expect(facade.mesh.get_surface_count()==1,"Stable facade is a single indexed material surface")
		var realm:Node3D=view.settlement.build(stage,Vector3.ZERO,"stable",team)
		expect(realm!=null and realm.get_node_or_null("DoubleBayStable")==null,"Realm retains the existing stable")
	stage.queue_free()

func run():
	root.size=Vector2i(844,390)
	await process_frame
	var view=Entry.instantiate()
	root.add_child(view)
	view.set_process(false)
	view.enable_bots=false
	verify_stable_art(view)
	for count in [4,6]:
		expect(view.open_map(count),"scene starts %d-seat layout" % count)
		expect(view.sim.players.size()==count,"%d actual managed seats" % count)
		expect(view.settlement.ready_count()==5,"real settlement assets imported")
		expect(view.units.size()==count*7,"visible actors correspond to simulation")
		var human=view.sim.players[0]
		var worker:int=human.worker_ids[0]
		expect(view.units[worker].has_meta("rig_anim"),"real modeled villager, not fallback")
		var pad:Vector2i=view.sim.map.seats[0].yards[0]
		var deposit_pile=human.stocks[2]
		var pile_pos:Vector2i=view.sim.stock[deposit_pile].pos
		await process_frame
		click(view,view.units[worker].position+Vector3.UP*0.52)
		expect(view.selected==worker,"left-click picks human worker using perspective")
		click(view,view.where(pile_pos))
		expect(view.sim.people[worker].mode=="gather" and view.sim.people[worker].job==deposit_pile,"target click issues real gather")
		var initial_bank=view.sim.bank(0)
		view.command("barracks")
		view.refresh(0)
		expect(view.yard_nodes[0].visible,"build command shows projected valid plot")
		click(view,view.where(pad))
		view.refresh(0)
		expect(view.sim.sites.size()==1,"real button and target commit one foundation")
		expect(view.sim.bank(0)[1]==initial_bank[1]-70,"construction immediately charges 70 wood")
		expect(view.facilities[0].foundation.visible,"foundation visible")
		view.sim.advance_ticks(360)
		view.refresh(0)
		expect(view.sim.sites[0].done,"worker completes paid build after travel and work")
		expect(view.facilities[0].model!=view.facilities[0].foundation,"completed building uses authored model")
		expect(not view.facilities[0].foundation.visible,"foundation retired at completion")
		view.command("spear")
		expect(view.sim.sites[0].queue.size()==1,"real production command enqueues")
		view.sim.advance_ticks(70)
		view.refresh(0)
		expect(human.troop_ids.size()==3 and view.units.has(human.troop_ids[-1]),"new soldier rendered after training")
		var before:Vector3=view.camera.position
		var event=InputEventMouseMotion.new()
		event.button_mask=MOUSE_BUTTON_MASK_RIGHT
		event.relative=Vector2(58,19)
		view._unhandled_input(event)
		expect(view.camera.position.distance_to(before)>0.1,"drag pans camera")
		view.command("home")
		expect(view.focus.distance_to(view.where(human.entry))<0.001,"return to base restores view")
		var original_selection:int=view.selected
		var original_mode:String=view.sim.people[worker].mode
		var xy=view.camera.unproject_position(view.units[human.troop_ids[0]].position+Vector3.UP*0.52)
		screen_touch(view,0,xy,true)
		screen_touch(view,1,xy+Vector2(32,0),true)
		var drag=InputEventScreenDrag.new()
		drag.index=1
		drag.position=xy+Vector2(68,24)
		var previous_zoom:float=view.camera.size
		view._unhandled_input(drag)
		screen_touch(view,1,drag.position,false)
		screen_touch(view,0,xy,false)
		expect(view.camera.size<previous_zoom and view.focus.distance_to(view.where(human.entry))>0.1,"two-point drag/pinch changes camera")
		expect(view.selected==original_selection and view.sim.people[worker].mode==original_mode,"two-point gesture does not issue commands")
		var army:int=human.troop_ids[0]
		var flag:Vector2i=view.sim.outposts[0].pos
		var on_watch:Vector2i=flag+Vector2i(2,0)
		expect(view.sim.order_move(0,army,on_watch),"valid path to center")
		view.sim.advance_ticks(240)
		view.focus=view.where(flag)
		view.pan(Vector3.ZERO)
		view.camera.size=13.0
		view.refresh(0.0)
		click(view,view.units[army].position+Vector3.UP*0.52)
		expect(view.selected==army,"click selects army near flag")
		click(view,view.flags[0].position)
		expect(view.sim.outposts[0].owner==0,"click captures neutral flag via real claim")
		var foe:Dictionary=view.sim.players[count/2]
		var foe_id:int=foe.troop_ids[0]
		var opposite:Vector2i=flag+Vector2i(-2,1)
		expect(view.sim.order_move(foe.seat,foe_id,opposite),"enemy can approach the center")
		view.sim.advance_ticks(240)
		view.refresh(0.0)
		expect(view.units[foe_id].visible,"enemy revealed near player")
		click(view,view.units[foe_id].position+Vector3.UP*0.52)
		expect(view.sim.people[army].mode=="attack" and view.sim.people[army].attack.id==foe_id,"click orders visible enemy attack")
		view.sim.advance_ticks(25)
		expect(view.sim.people[foe_id].hp<95.0,"visible enemy attack does damage")
		print("TEAM_VIEW %d seats | paid and built barracks | trained spear | modeled villagers | camera pan" % count)
	view.enable_bots=true
	for count in [4,6]:
		expect(view.open_map(count),"live scene starts with bots on %d seats" % count)
		for _i in 20:view.advance_one()
		var ordered={}
		for order in view.bots.observed_orders:ordered[order[1]]=true
		expect(ordered.size()==count-1 and not ordered.has(0),"actual scene tick drives all nonhuman seats only")
		expect(view.sim.ticks==20,"bot update does not own match clock")
	view.enable_bots=false
	for count in [4,6]:
		expect(view.open_map(count),"fresh team field for box selection")
		await process_frame
		var p:Vector2=view.camera.unproject_position(view.where(view.sim.players[0].entry))
		var start:=p-Vector2(32,32)
		var finish:=p+Vector2(32,32)
		screen_touch(view,0,start,true)
		var drag:=InputEventScreenDrag.new()
		drag.index=0
		drag.position=finish
		view._unhandled_input(drag)
		expect(view.selection_box.visible,"one-finger drag shows a selection rectangle")
		screen_touch(view,0,finish,false)
		expect(view.selected_group.size()==7 and not view.selection_box.visible,"lift selects all seven home units and hides rectangle")
		var target:Vector2i=view.sim.players[0].entry+Vector2i(0,5)
		click(view,view.where(target))
		var goals:Dictionary={}
		for id in view.selected_group:
			var a:Dictionary=view.sim.people[id]
			if a.mode=="move":goals[a.goal]=true
		expect(goals.size()==7,"one ground tap issues seven independent non-overlapping paths")
	print("TEAM_VIEW %d/%d" % [checks-fails,checks])
	quit(0 if fails==0 else 1)
