extends SceneTree
const Entry=preload("res://frontier_team_view.tscn")
var checks:=0
var failures:=0
func _initialize():call_deferred("run")
func need(ok:bool,desc:String):
	checks+=1
	if not ok:failures+=1;printerr("FAIL ",desc)
func tap(v,at:Vector3):
	var screen:Vector2=v.camera.unproject_position(at)
	for pressed in [true,false]:
		var event:=InputEventScreenTouch.new()
		event.index=0
		event.position=screen
		event.pressed=pressed
		v._unhandled_input(event)
func shot(n:int,phase:String):
	var out:=OS.get_environment("VC_CANCEL_SHOTS")
	if out=="" or DisplayServer.get_name()=="headless":return
	await process_frame
	await RenderingServer.frame_post_draw
	var im:=root.get_texture().get_image()
	need(im.get_size()==Vector2i(844,390),"actual 844x390 render")
	need(im.save_png(out.path_join("%d-%s.png"%[n,phase]))==OK,"raw render captured")
func test(v,n:int):
	need(v.open_map(n),"open Team map")
	var g=v.sim
	var h=g.players[0]
	var worker:int=h.worker_ids[0]
	var pad:Vector2i=g.map.seats[0].yards[0]
	var wood:int=h.stocks[1]
	var at:Vector2i=g.stock[wood].pos
	var barracks:Button=v.ordinary_build_buttons[0]
	var stable:Button=v.ordinary_build_buttons[1]
	tap(v,v.units[worker].position+Vector3.UP*0.52)
	need(v.picked_units()==[worker],"real world touch selects worker")
	tap(v,v.where(at))
	need(g.people[worker].mode=="gather" and g.people[worker].job==wood,"ordinary actual gather before arming")
	var bank:Array=h.bank.duplicate()
	barracks.pressed.emit()
	v.refresh(0)
	need(v.pending=="barracks" and barracks.text=="取消" and stable.text=="馬廄","only active plan has obvious cancel")
	need(v.yard_nodes[0].visible,"armed yard guidance visible")
	await shot(n,"armed")
	tap(v,v.where(h.keep))
	need(v.pending=="barracks" and g.sites.is_empty() and h.bank==bank,"invalid occupied ground retains retry without charge")
	stable.pressed.emit()
	v.refresh(0)
	need(v.pending=="stable" and barracks.text=="兵營" and stable.text=="取消","explicit other plan replaces active plan")
	need(g.sites.is_empty() and h.bank==bank and v.picked_units()==[worker],"switching commits nothing and retains crew")
	barracks.pressed.emit()
	v.refresh(0)
	need(v.pending=="barracks" and barracks.text=="取消","explicit switch back")
	barracks.pressed.emit()
	v.refresh(0)
	need(v.pending.is_empty() and barracks.text=="兵營" and stable.text=="馬廄","same button exits and restores labels immediately")
	need(not v.yard_nodes[0].visible and not v.rally_mode,"cancel removes only placement guidance")
	need(v.status.contains("已取消建造"),"honest cancellation feedback")
	need(v.picked_units()==[worker] and g.sites.is_empty() and h.bank==bank,"cancel retains crew and creates no debit or site")
	need(g.people[worker].mode=="gather" and g.people[worker].job==wood,"cancel does not interrupt prior actor order")
	await shot(n,"cancelled")
	tap(v,v.where(pad))
	need(g.people[worker].mode=="move" and g.people[worker].goal==pad,"next real ground touch moves same worker rather than placing")
	tap(v,v.where(at))
	need(g.people[worker].mode=="gather" and g.people[worker].job==wood,"next real pile touch gathers again")
	stable.pressed.emit()
	stable.pressed.emit()
	v.refresh(0)
	need(v.pending.is_empty() and stable.text=="馬廄" and h.bank==bank,"stable independently cancels for free")
	barracks.pressed.emit()
	tap(v,v.where(h.keep))
	need(v.pending=="barracks","invalid retry remains armed")
	tap(v,v.where(pad))
	v.refresh(0)
	need(v.pending.is_empty() and g.sites.size()==1 and h.bank[1]==bank[1]-70,"valid follow-up commits exactly one paid barracks")
	need(barracks.text=="兵營","paid commit restores normal control")
	if g.sites.is_empty():return
	g.advance_ticks(360)
	need(g.sites[0].done,"original paid path completes normally")
	v.refresh_sight()
	v.refresh(0)
	tap(v,v.where(pad)+Vector3.UP*1.45)
	v.refresh(0)
	need(v.selected_facility==0 and v.rally_arm.visible and not barracks.visible,"completed roof still selects contextual rally controls")
	v.rally_arm.pressed.emit()
	need(v.rally_mode and v.pending.is_empty(),"rally remains independent of construction")
func run():
	root.size=Vector2i(844,390)
	await process_frame
	var v=Entry.instantiate()
	v.enable_bots=false
	root.add_child(v)
	v.set_process(false)
	for n in [4,6]:await test(v,n)
	print("PLACEMENT CANCEL checks ",checks-failures,"/",checks)
	quit(1 if failures else 0)
