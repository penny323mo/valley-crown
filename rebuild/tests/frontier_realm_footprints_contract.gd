extends SceneTree
const Realm=preload("res://realm.tscn")
const Footprints=preload("res://frontier_realm_footprints.gd")
const CLOSE=2.30
const WIDER=2.85
func _initialize():call_deferred("run")

func await_progress(s:Node3D,predicate:Callable,ticks:int)->bool:
	for i in ticks:
		if predicate.call():return true
		s.m.step(0.05);s.economy_tick(0.05);s.scan_front(0.05)
	return predicate.call()

func try_pair(s:Node3D,faction:String,reverse:bool)->bool:
	s.begin(faction)
	s.m.ai_enabled=false
	var chosen:Array[Vector3]=[]
	var d:float=-1.0 if reverse else 1.0
	for x in range(58,253,12):
		for y in range(145,399,12):
			var a:Vector3=s.field(Vector2(x,y))
			var b:=a+Vector3(d*CLOSE,0,0)
			var c:=a+Vector3(d*WIDER,0,0)
			var list:Array[Vector3]=[a,b,c]
			if not list.all(func(p):return s.scout.state(s.board(p))!=s.Scout.UNKNOWN and s.clear_plot(p,"barracks")):continue
			chosen=list
			break
		if not chosen.is_empty():break
	if chosen.is_empty():return false
	var before:Array=s.m.bank(0)
	s.arm_building("barracks")
	s.place(chosen[0])
	if s.cottages.size()!=1 or not is_equal_approx(before[1]-s.m.bank(0)[1],70.0):return false
	if not await_progress(s,func():return s.building_jobs.is_empty() and s.m.bank(0)[1]>=70.0,4000):return false
	# This distance passed the old center guard; failure must be specifically
	# the additive registry, while clean terrain and affordability still allow wider.
	if chosen[0].distance_to(chosen[1])<=s.BUILD.barracks.radius+0.32:return false
	if not Footprints.conflicts(s.construction_footprints,chosen[1],"barracks",faction):return false
	before=s.m.bank(0)
	s.arm_building("barracks")
	s.place(chosen[1])
	if not s.placement or s.m.bank(0)!=before or s.cottages.size()!=1 or not s.building_jobs.is_empty():return false
	if not s.clear_plot(chosen[2],"barracks"):return false
	s.place(chosen[2])
	if s.placement or not is_equal_approx(before[1]-s.m.bank(0)[1],70.0):return false
	if not await_progress(s,func():return s.building_jobs.is_empty(),1400):return false
	if s.facilities.barracks.size()!=2 or s.cottages.size()!=2:return false
	print("REALM_TYPED_FOOTPRINT ",JSON.stringify({"faction":faction,"side":0,"reverse":reverse,"rejected_no_debit":CLOSE,
		"accepted":WIDER,"total_real_debit":140,"time":s.m.now,"sites":chosen.map(func(p):return str(s.board(p)))}))
	return true

func run():
	# Guard symmetric pair math across both factions and five cross-kind order
	# permutations, independent of broader town/river restrictions.
	var plan:Array=[["cottage","wardens"],["cottage","riders"],["barracks","wardens"],["barracks","riders"],["stable","riders"]]
	for a in plan:
		for b in plan:
			for offset in [Vector3(1.8,0,0),Vector3(2.31,0,0.28),Vector3(3.04,0,0),Vector3(0.2,0,2.9)]:
				var from_a:=Footprints.conflicts(Footprints.at(Vector3.ZERO,a[0],a[1]),offset,b[0],b[1])
				var from_b:=Footprints.conflicts(Footprints.at(offset,b[0],b[1]),Vector3.ZERO,a[0],a[1])
				assert(from_a==from_b)
	root.size=Vector2i(960,540)
	await process_frame
	var s:=Realm.instantiate()
	root.add_child(s)
	s.set_process(false)
	for faction in ["wardens","riders"]:
		for reverse in [false,true]:
			if not try_pair(s,faction,reverse):
				printerr("REALM_TYPED_FOOTPRINT failure "+str([faction,reverse]))
				quit(1)
				return
			await process_frame
	quit()
