extends SceneTree
const Entry=preload("res://frontier_team_view.tscn")
var checks:=0
var failures:=0
var before:=false
var extent:=Vector2i(844,390)

func _initialize():call_deferred("run")

func need(ok:bool, label:String):
	checks+=1
	if not ok:
		failures+=1
		printerr("FAIL ",label)

func until(g, predicate:Callable, maximum:int)->bool:
	for i in maximum:
		if predicate.call():return true
		g.advance_ticks()
	return predicate.call()

func tap(view,p:Vector3):
	touch_screen(view,view.camera.unproject_position(p))

func touch_screen(view,screen:Vector2):
	for pressed in [true,false]:
		var e:=InputEventScreenTouch.new()
		e.index=0
		e.position=screen
		e.pressed=pressed
		view._unhandled_input(e)

func snap(n:int,label:String):
	var dest:=OS.get_environment("VC_PRODUCTION_CAP")
	if dest=="" or DisplayServer.get_name()=="headless":return
	await process_frame
	await RenderingServer.frame_post_draw
	var shot:=root.get_texture().get_image()
	need(shot.get_size()==extent,"normal landscape viewport")
	shot.save_png(dest.path_join("%d-%s.png"%[n,label]))

func run():
	root.size=Vector2i(844,390)
	await process_frame
	var v=Entry.instantiate()
	v.enable_bots=false
	root.add_child(v)
	v.set_process(false)
	before=not v.has_method("facility_at")
	for raw:Vector3i in [Vector3i(4,100,844),Vector3i(6,100,844),Vector3i(4,145,1132),Vector3i(6,145,1132)]:
		var n:int=raw.x
		extent=Vector2i(raw.z,390)
		root.size=extent
		await process_frame
		need(v.open_map(n),"map open")
		var g=v.sim
		var h=g.players[0]
		var f=g.outposts[1]
		var scout:int=h.troop_ids[0]
		var builder:int=h.worker_ids[0]
		need(g.build(0,builder,"barracks",0),"paid home barracks")
		need(g.order_move(0,scout,f.pos),"scout moves to actual outer flag")
		need(until(g,func():return g.people[scout].pos==f.pos and h.bank[1]>=25,320),"scout and fees ready")
		need(g.claim(0,1),"ordinary paid flag capture")
		var forward:Vector2i=f.pos+(Vector2i(-2,-5) if n==4 else Vector2i(0,-6))
		need(until(g,func():return h.bank[1]>=70 and g.sites[0].done,450),"ordinary earnings and home barracks complete")
		need(g.build_open(0,builder,"barracks",forward),"paid forward barracks")
		if g.sites.size()!=2:continue
		need(until(g,func():return g.sites[1].done and h.bank[0]>=30 and h.bank[1]>=20,550),"ordinary earnings after both completed builds")
		var budget:Array=h.bank.duplicate()
		var x:Vector3=v.where(forward)
		v.jump_map(Vector2(x.x,x.z))
		v.refresh(0)
		var worker_position:Vector3=v.units[builder].position+Vector3.UP*0.52
		var placement:Vector2=v.camera.unproject_position(x+Vector3.UP*1.05)
		var old_marker:Vector2=v.camera.unproject_position(worker_position)
		print("PREP ",n," tick=",g.ticks,"funds=",budget," contact=",g.people[builder].pos," center=",forward," normal touch gap=",placement.distance_to(old_marker))
		var contact_id:int=g.sites[1].builder
		worker_position=v.units[contact_id].position+Vector3.UP*0.52
		var zoom:=float(raw.y)
		v.camera.size=zoom
		var roof_visual:Vector3=x+Vector3.UP*1.33
		var roof_gap:float=v.camera.unproject_position(roof_visual).distance_to(v.camera.unproject_position(worker_position))
		print("CASE ",n," width=",extent.x," zoom=",zoom," roof gap=",roof_gap," builder=",contact_id," worker location=",g.people[contact_id].pos)
		need(roof_gap<22 and roof_gap>6,"actual contact overlaps old forgiving hit radius but not direct actor")
		tap(v,worker_position)
		need(v.selected==contact_id and v.selected_facility<0,"direct worker touch near building")
		var actor_pixel:Vector2=v.camera.unproject_position(worker_position)
		var roof_pixel:Vector2=v.camera.unproject_position(roof_visual)
		var near_screen:Vector2=actor_pixel+(roof_pixel-actor_pixel).normalized()*2.5
		touch_screen(v,near_screen)
		need(v.selected==contact_id and v.selected_facility<0,"tolerance inside 3 logical pixels still chooses worker")
		tap(v,roof_visual)
		var selected_site:int=v.selected_facility
		print("ROOF_SELECTED ",n," facility=",selected_site," unit=",v.selected)
		need(selected_site==(-1 if before else 1),"roof selects covered facility after fix, not nearby worker")
		v.command("spear")
		var q0:int=g.sites[0].queue.size()
		var q1:int=g.sites[1].queue.size()
		need(h.bank==[budget[0]-30,budget[1]-20,budget[2]],"ordinary exact single training debit")
		print("QUEUES ",n," home=",q0," front=",q1)
		need(q0==(1 if before else 0) and q1==(0 if before else 1),"baseline wrong barracks; candidate correctly trains in front")
		v.refresh(0)
		await snap(n,"target-%d"%raw.y)
		g.advance_ticks(60)
		need(h.troop_ids.size()==3,"one unit trained")
		print("SPAWN ",n," actual=",g.people[h.troop_ids[-1]].pos," home=",g.facility_deployment(g.sites[0])," front=",g.facility_deployment(g.sites[1]))
		need(g.people[h.troop_ids[-1]].pos==g.facility_deployment(g.sites[0 if before else 1]).get("cell"),"actual deployment matches route")
		v.refresh(0)
		await snap(n,"arrival-%d"%raw.y)
	print("PRODUCTION CHECKS ",checks-failures,"/",checks)
	quit(1 if failures else 0)
