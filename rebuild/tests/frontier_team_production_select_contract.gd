extends SceneTree
const Entry=preload("res://frontier_team_view.tscn")
var checks:=0
var failures:=0
var before:=false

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
	var screen:Vector2=view.camera.unproject_position(p)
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
	need(shot.get_size()==Vector2i(844,390),"normal landscape viewport")
	shot.save_png(dest.path_join("%d-%s.png"%[n,label]))

func run():
	root.size=Vector2i(844,390)
	await process_frame
	var v=Entry.instantiate()
	v.enable_bots=false
	root.add_child(v)
	v.set_process(false)
	before=not "selected_facility" in v
	for n in [4,6]:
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
		need(v.visible_now(forward),"actual visual destination")
		tap(v,x+Vector3.UP*1.05)
		if not before:
			need(v.selected_facility==1 and v.selected==-1,"touch selects completed forward barracks")
			v.command("horse")
			need(h.bank==budget and g.sites[0].queue.is_empty() and g.sites[1].queue.is_empty(),"mismatch never moves or charges queue")
		v.command("spear")
		need(h.bank==[budget[0]-30,budget[1]-20,budget[2]],"ordinary exact single training debit")
		need(g.sites[0].queue.size()==(1 if before else 0) and g.sites[1].queue.size()==(0 if before else 1),"old home priority vs new explicit forward queue")
		v.refresh(0)
		await snap(n,"queue")
		var desired:Dictionary=g.facility_deployment(g.sites[0 if before else 1])
		need(not desired.is_empty(),"chosen building exit unlocked")
		g.advance_ticks(60)
		need(h.troop_ids.size()==3,"exactly one new unit")
		need(g.people[h.troop_ids[-1]].pos==desired.get("cell"),"paid soldier spawns at chosen site")
		v.refresh(0)
		await snap(n,"arrival")
		if not before:
			var origin:Vector3=v.where(f.pos)
			var nearby:Vector3=v.where(forward+Vector2i(-4,0))
			tap(v,nearby)
			need(v.selected_facility==-1,"open ground clears production selection")
			tap(v,x+Vector3.UP*1.05)
			need(v.selected_facility==1,"re-select intentional")
			v.select_rectangle(Rect2(v.camera.unproject_position(origin)-Vector2(50,50),Vector2(100,100)))
			need(v.selected_facility==-1,"unit box clears production selection")
			need(until(g,func():return h.bank[0]>=30 and h.bank[1]>=20,450),"ordinary economy supports default training")
			v.command("spear")
			need(g.sites[0].queue.size()==1 and g.sites[1].queue.is_empty(),"no selection retains existing train shortcut")
			for i in h.worker_ids.size():
				var worker:int=h.worker_ids[i]
				until(g,func():return g.people[worker].cargo==0,75)
				g.gather(0,worker,h.stocks[[5,5,5,1,4][i]])
			need(until(g,func():return h.bank[0]>=150 and h.bank[1]>=100,1000),"ordinary production can fill the selected queue")
			v.refresh(0)
			tap(v,x+Vector3.UP*1.05)
			need(v.selected_facility==1,"queue capacity case still targets forward")
			for i in 4:v.command("spear")
			var full:Array=h.bank.duplicate()
			need(g.sites[1].queue.size()==4 and g.sites[0].queue.is_empty(),"selected forward queue fills to four")
			v.command("spear")
			need(g.sites[1].queue.size()==4 and g.sites[0].queue.is_empty() and h.bank==full,"full target refuses without automatic fallback or charge")
			g.winner=1
			v.command("spear")
			need(v.selected_facility==-1 and full==h.bank,"finished match refuses and clears production target")
			g.winner=-1
			tap(v,x+Vector3.UP*1.05)
			need(v.selected_facility==1,"prepare fog guard with valid initial selection")
			until(g,func():return g.sites[1].queue.is_empty(),360)
			for id in h.troop_ids:
				g.order_move(0,id,h.entry)
			for id in h.worker_ids:
				until(g,func():return g.people[id].cargo==0,120)
				g.order_move(0,id,h.entry)
			need(until(g,func():return not g._visible(0,forward),380),"all ordinary local vision withdraws")
			v.refresh(0)
			var fog_budget:Array=h.bank.duplicate()
			var queues:=[g.sites[0].queue.size(),g.sites[1].queue.size()]
			need(not v.production_marker.visible,"lost sight hides marker")
			v.command("spear")
			need(v.selected_facility==-1 and fog_budget==h.bank and queues==[g.sites[0].queue.size(),g.sites[1].queue.size()],"fogged former selection refuses without fallback, stale debit or changed queue")
			v.open_map(n)
			need(v.selected_facility==-1 and not v.production_marker.visible,"rematch clears marker and selection")
		print("PRODUCTION ",n," before=",before," deployment=",desired.get("cell")," errors=",failures)
	print("PRODUCTION CHECKS ",checks-failures,"/",checks)
	quit(1 if failures else 0)
