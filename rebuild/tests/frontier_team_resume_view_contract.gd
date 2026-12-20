extends SceneTree
const Scene=preload("res://frontier_team_view.tscn")
func _initialize():call_deferred("run")

func click_world(view:Node3D,pos:Vector3):
	var event=InputEventMouseButton.new()
	event.button_index=MOUSE_BUTTON_LEFT
	event.pressed=true
	event.position=view.camera.unproject_position(pos)
	view._unhandled_input(event)

func run():
	root.size=Vector2i(844,390)
	await process_frame
	var view=Scene.instantiate()
	root.add_child(view)
	view.set_process(false)
	view.enable_bots=false
	assert(view.open_map(6))
	await process_frame
	var player:Dictionary=view.sim.players[0]
	var original:int=player.worker_ids[0]
	var replacement:int=player.worker_ids[1]
	var site_pos:Vector2i=view.sim.map.seats[0].yards[0]
	assert(view.sim.build(0,original,"barracks",0))
	view.sim.advance_ticks(80)
	var site:Dictionary=view.sim.sites[0]
	assert(site.remaining>0.0 and not site.done)
	view.sim.people[original].hp=0.0
	view.sim.people[replacement].cargo=0
	view.refresh(0.0)
	click_world(view,view.units[replacement].position+Vector3.UP*0.52)
	assert(view.selected==replacement)
	var wood:int=view.sim.bank(0)[1]
	var remaining:float=site.remaining
	click_world(view,view.where(site_pos))
	assert(view.sim.sites.size()==1 and site.builder==replacement and site.remaining==remaining)
	assert(view.sim.bank(0)[1]==wood)
	view.sim.advance_ticks(360)
	assert(site.done)
	view.refresh(0.0)
	assert(view.facilities[0].model!=null and view.facilities[0].model!=view.facilities[0].foundation)
	print("TEAM_RESUME_VIEW: tap reassigned a paid six-seat foundation; same cost, same site, no lost work")
	quit()
