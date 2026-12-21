extends SceneTree
const Model=preload("res://frontier_team_match.gd")
const Entry=preload("res://frontier_team_view.tscn")
var checks:=0
var failures:=0
func _initialize():call_deferred("run")
func need(ok:bool,s:String):
	checks+=1
	if not ok:failures+=1;printerr("FAIL ",s)
func until(g, pred:Callable, max_ticks:int)->bool:
	for i in max_ticks:
		if pred.call():return true
		g.advance_ticks()
	return pred.call()
func tap(view,at:Vector3):
	var screen:Vector2=view.camera.unproject_position(at)
	for pressed in [true,false]:
		var event:=InputEventScreenTouch.new()
		event.index=0
		event.position=screen
		event.pressed=pressed
		view._unhandled_input(event)
func shot(n:int,title:String):
	var dest:=OS.get_environment("VC_RALLY_SHOTS")
	if dest=="" or DisplayServer.get_name()=="headless":return
	await process_frame
	await RenderingServer.frame_post_draw
	var im:=root.get_texture().get_image()
	need(im.get_size()==Vector2i(844,390),"normal viewport screenshot")
	im.save_png(dest.path_join("%d-%s.png"%[n,title]))
func test(v,n:int):
	need(v.open_map(n),"map open")
	var g=v.sim
	var h=g.players[0]
	var f=g.outposts[1]
	var scout:int=h.troop_ids[0]
	var builder:int=h.worker_ids[0]
	var far:Vector2i=g.players[n-1].keep
	need(g.build(0,builder,"barracks",0),"paid home barracks")
	need(not g.set_rally(0,0,h.entry),"unfinished fails")
	need(g.order_move(0,scout,f.pos),"scout moves to outer flag")
	need(until(g,func():return g.people[scout].pos==f.pos and h.bank[1]>=25,320),"normal scouts and fees")
	need(g.claim(0,1),"capture")
	var forward:Vector2i=f.pos+(Vector2i(-2,-5) if n==4 else Vector2i(0,-6))
	need(until(g,func():return h.bank[1]>=70 and g.sites[0].done,450),"ordinary earnings, home barracks complete")
	need(g.build_open(0,builder,"barracks",forward),"paid forward barracks")
	if g.sites.size()!=2:return
	need(until(g,func():return g.sites[1].done and h.bank[0]>=60 and h.bank[1]>=40,750),"both completed with ordinary two-troop wages")
	var rally:=Vector2i(-1000,-1000)
	var front:Vector2i=g.facility_deployment(g.sites[1]).cell
	for direction:Vector2i in g.map.HEX_DIRS if g.map.hex else g.map.SQUARE_DIRS:
		var candidate:Vector2i=front+direction*4
		if g._visible(0,candidate) and g._free(candidate) and g._deployment_routes().has(candidate):
			rally=candidate
			break
	need(rally.x>-1000,"meaningful really sighted rally")
	need(not g.set_rally(1,1,rally),"wrong owner fails")
	need(not g.set_rally(0,1,far),"fogged keep fails")
	need(not g.set_rally(0,1,forward),"impassable paid foundation fails")
	var bank:Array=h.bank.duplicate()
	var wp:Vector3=v.where(forward)
	v.jump_map(Vector2(wp.x,wp.z))
	v.refresh_sight()
	v.refresh(0)
	tap(v,wp+Vector3.UP*1.45)
	need(v.selected_facility==1,"actual roof touch selects paid forward facility")
	v.refresh(0)
	need(v.rally_arm.visible and v.rally_clear.disabled and not v.ordinary_build_buttons[0].visible,"toggling panel swaps two actions")
	v.rally_arm.pressed.emit()
	need(v.rally_mode,"real rally button now armed")
	tap(v,wp)
	need(v.rally_mode and not g.sites[1].has("rally"),"touch blocked ground rejected without setting")
	v.rally_arm.pressed.emit()
	need(not v.rally_mode,"one tap cancels rally mode")
	v.rally_arm.pressed.emit()
	tap(v,v.where(rally))
	need(not v.rally_mode and g.sites[1].get("rally")==rally,"paid forward site native ground touch sets rally")
	v.refresh(0)
	need(v.rally_marker.visible and not v.rally_clear.disabled,"valid marker shown")
	need(g.sites[1].rally==rally and not g.sites[0].has("rally"),"independent facility state")
	await shot(n,"set")
	need(h.bank==bank,"rally itself free")
	need(g.train(0,0,"spear") and g.train(0,1,"spear"),"two independent paid orders")
	need(h.bank==[bank[0]-60,bank[1]-40,bank[2]],"two exact ordinary debits")
	g.advance_ticks(60)
	if h.troop_ids.size()!=4:need(false,"two outputs");return
	var from_home:int=h.troop_ids[-2]
	var from_front:int=h.troop_ids[-1]
	need(g.people[from_home].pos==g.facility_deployment(g.sites[0]).cell and g.people[from_home].mode=="idle","unmodified home spawn stays idle")
	need(g.people[from_front].pos==front and g.people[from_front].goal==rally and g.people[from_front].mode=="move","front spawn emits actual move order")
	need(until(g,func():return g.people[from_front].pos==rally,200),"real actor arrives at rally")
	need(not g.clear_rally(1,1),"cannot clear opponent rally")
	v.refresh(0)
	await shot(n,"arrived")
	v.rally_clear.pressed.emit()
	v.refresh(0)
	need(not g.sites[1].has("rally") and not v.rally_marker.visible,"real clear button removes world marker")
	need(v.open_map(n) and v.sim.sites.is_empty(),"new match no old rally")
	print("RALLY ",n," moved from ",front," to ",rally)
func run():
	root.size=Vector2i(844,390)
	await process_frame
	var v=Entry.instantiate()
	v.enable_bots=false
	root.add_child(v)
	v.set_process(false)
	for n in [4,6]:await test(v,n)
	print("RALLY checks ",checks-failures,"/",checks)
	quit(1 if failures else 0)
