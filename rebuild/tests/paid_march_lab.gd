extends SceneTree
const Scene=preload("res://frontier_team_view.tscn")
var failures:=0
func _initialize():call_deferred("run")
func check(b:bool,msg:String)->bool:
	if not b:failures+=1;printerr("FAIL ",msg)
	return b
func advance_until(g, ready:Callable)->bool:
	for tick in 1000:
		if ready.call():return true
		g.advance_ticks()
	return false
func capture(v,n:int,g):
	if DisplayServer.get_name()=="headless":return
	v.focus=v.where(Vector2i(17 if n==4 else 26,0))
	v.camera.size=34.0
	v.pan(Vector3.ZERO)
	v.refresh_sight()
	v.refresh(0.0)
	for i in 3:await process_frame;await RenderingServer.frame_post_draw
	var img:=root.get_texture().get_image()
	check(img.get_size()==Vector2i(844,390),"true landscape pixels")
	check(img.save_png(OS.get_environment("VC_MARCH_SHOTS").path_join("march-%d.png"%n))==OK,"rendered march frame")
	print("MARCH_FRAME ",n," tick=",g.ticks," camera=",v.camera.position," zoom=",v.camera.size)
func one(v,n:int):
	if not check(v.open_map(n),"map"):return
	var g=v.sim
	var p:Dictionary=g.players[0]
	var wolf:int=p.worker_ids[0]
	var pad:=-1
	if not check(advance_until(g,func():return g.bank(0)[1]>=84),"gather stable wood"):return
	for i in g.map.seats[0].yards.size():
		if g.build(0,wolf,"stable",i):pad=i;break
	if not check(pad>=0,"pay stable"):return
	if not check(advance_until(g,func():return g.sites[0].done),"complete stable"):return
	if not check(g.train(0,0,"horse"),"pay horse"):return
	if not check(advance_until(g,func():return p.troop_ids.size()==3),"complete horse"):return
	var ids:Array[int]=[]
	ids.assign(p.troop_ids)
	for id in ids:
		if not check(g.order_move(0,id,p.entry),"muster"):return
	if not check(advance_until(g,func():return ids.all(func(id):return g.people[id].pos==p.entry)),"muster reached"):return
	v.selected_group=ids.duplicate()
	v.selected=ids[0]
	if not check(v.group_move(Vector2i(-2,0)),"Crown group ground order"):return
	var lengths:Array=[]
	var goals:Array=[]
	for id in ids:
		lengths.append(g.people[id].path.size())
		goals.append(g.people[id].goal)
	if not check(lengths.min()>20 and goals[0]!=goals[1] and goals[1]!=goals[2] and goals[2]!=goals[0],"actual separated Crown goals"):return
	var arrival:Dictionary={}
	var max_gap:=0
	for step in 220:
		g.advance_ticks()
		if step==35:await capture(v,n,g)
		for id in ids:
			if not arrival.has(id) and g.people[id].pos==g.people[id].goal:arrival[id]=step+1
		for a in ids:
			for b in ids:max_gap=maxi(max_gap,g.map.distance(g.people[a].pos-g.people[b].pos))
		if arrival.size()==3:break
	if not check(arrival.size()==3,"arrive"):return
	var spread:int=arrival.values().max()-arrival.values().min()
	print("PAID_MARCH ",n," route=",lengths," arrival=",arrival.values()," spread=",spread," peak_pair_hexes=",max_gap)
	if g.has_method("pace_mixed_march"):
		check(spread<=4 and max_gap<=8,"coordinated arrivals and practical cohesion")
		check(g.order_move(0,ids[2],p.entry),"solo horse order")
		var pos:Vector2i=g.people[ids[2]].pos
		g.advance_ticks()
		check(g.map.distance(g.people[ids[2]].pos-pos)==1 and not g.people[ids[2]].has("march"),"solo horse 10 cells/s")
func interruptions(v,n:int):
	if not check(v.open_map(n),"interruption map"):return
	var g=v.sim
	var p:Dictionary=g.players[0]
	var worker:int=p.worker_ids[0]
	if not check(advance_until(g,func():return g.bank(0)[1]>=84),"working wood"):return
	if not check(g.build(0,worker,"stable",0),"interruptions stable"):return
	if not check(advance_until(g,func():return g.sites[0].done) and g.train(0,0,"horse"),"interruptions horse payment"):return
	if not check(advance_until(g,func():return p.troop_ids.size()==3),"interruptions horse"):return
	var ids:Array[int]=[]
	ids.assign(p.troop_ids)
	v.selected_group=ids.duplicate()
	v.selected=ids[0]
	var horse:Dictionary=g.people[ids[2]]
	var bow:Dictionary=g.people[ids[1]]
	var spear:Dictionary=g.people[ids[0]]
	var target:=Vector2i(-2,0)
	if not check(v.group_move(target) and horse.has("march"),"cohort assigned"):return
	var chorus:Dictionary=horse.march
	check(g.order_move(0,bow.id,p.entry) and chorus.valid and not bow.has("march"),"solo order detaches own member only")
	var origin:Vector2i=horse.pos
	g.advance_ticks()
	check(horse.pos==origin and horse.has("march"),"unselected horse keeps original pace")
	if not check(v.group_move(target) and horse.has("march"),"re-form cohort"):return
	chorus=horse.march
	spear.hp=0.0 # Direct fixture for a member death, not a combat test.
	origin=horse.pos
	g.advance_ticks()
	check(not chorus.valid and g.map.distance(horse.pos-origin)==1,"dead member does not slow remaining riders")
	if not check(v.group_move(target) and horse.has("march"),"cap after regroup"):return
	var hidden:=Vector2i(10000,10000)
	for i in range(10,bow.path.size()-2):
		if not g._visible(0,bow.path[i]):
			hidden=bow.path[i]
			break
	if not check(hidden.x<10000,"found concealed obstacle fixture cell"):return
	# Terrain blocker fixture; no enemy building/placement claim.
	g.blockers[hidden]=true
	var remarch:Dictionary=horse.march
	var original_goal:Vector2i=bow.goal
	var rerouted:=false
	for step in 165:
		g.advance_ticks()
		if hidden not in bow.path:rerouted=true
		if bow.pos==original_goal:break
	check(remarch.valid and rerouted and bow.pos==original_goal,"concealed obstruction repaths and finishes without dissolving others")
	print("MARCH_INTERRUPTION ",n," re-order/death/concealed repath=",hidden)
func run():
	root.size=Vector2i(844,390)
	await process_frame
	var v=Scene.instantiate()
	v.enable_bots=false
	root.add_child(v)
	v.set_process(false)
	for n in [4,6]:
		await one(v,n)
		interruptions(v,n)
	quit(0 if failures==0 else 1)
