extends SceneTree
## Real Realm, real paid worker/build/train/capture logic; simulated headless orders, not browser input.
func _initialize():call_deferred("run")
func progress(mode:String,f:String):
	var scene=load("res://realm.tscn").instantiate()
	root.add_child(scene)
	scene.set_process(false);scene.begin(f)
	var m=scene.m
	var record=[]
	var trained=0
	var max_enemy_hold=0.0
	var front=1
	if mode=="initiative":
		scene.to_workers([1,4,0])
		m.order(0,m.SITES[1])
	elif mode=="contest":
		# Barracks-led denial sends the original spear toward North Wood and
		# other units remain available for a later genuine strike at Iron Basin.
		scene.to_workers([1,4,0])
		scene.arm_building("barracks")
		for plot in [Vector3(-8,0,2.4),Vector3(-6,0,1.6),Vector3(-4,0,1.5),Vector3(-9,0,-1.3)]:
			if scene.clear_plot(plot):
				scene.place(plot);break
		m.order(0,m.SITES[1])
	for i in range(14400):
		m.step(0.05);scene.economy_tick(0.05);scene.check_session_result()
		max_enemy_hold=maxf(max_enemy_hold,m.territory_hold[1])
		if i%4==0:scene.scan_front(0.2)
		if i%20==0 and mode!="idle":
			if m.site_state[1].owner==-1 and scene.scout.state(m.SITES[1])>0 and m.expand(0,1):
				record.append(["north",roundi(m.now)])
				if mode=="initiative":front=2
			if mode=="contest" and scene.facilities.has("barracks") and m.sides[0].queue.size()<=1 and trained<3 and m.site_state[1].owner==0:
				var prev:Array=m.bank(0)
				scene.train("bow")
				if m.bank(0)!=prev:
					trained+=1
					record.append(["paid_bow",roundi(m.now)])
			if mode=="contest" and m.site_state[1].owner==0 and m.territory_hold[1]>30 and trained>=2 and front!=2:
				record.append(["enemy_held_before_counter",roundi(m.territory_hold[1])]);front=2
			
			if front==2 and m.site_state[2].owner==-1 and scene.scout.state(m.SITES[2])>0 and m.expand(0,2):record.append(["center",roundi(m.now)])
			if i%60==0:
				m.order(0,m.SITES[front])
		if i%1200==1199:
			record.append(["time",roundi(m.now),m.site_state.map(func(x):return x.owner),m.troops.filter(func(u):return u.team==0).size(),m.troops.filter(func(u):return u.team==1).size(),roundi(m.territory_hold[1]),m.bank(0).map(func(n):return roundi(n))])
		if m.winner>=0:break
	var result={"f":f,"mode":mode,"winner":m.winner,"why":m.victory_reason,"seconds":roundi(m.now),"record":record,"paid":trained,"max_enemy_hold":max_enemy_hold,"enemy_keep":m.sides[1].hp,"player_keep":m.sides[0].hp}
	root.remove_child(scene);scene.free()
	return result
func run():
	var failed=0
	for f in ["wardens","riders"]:
		for plan in ["idle","initiative","contest"]:
			var outcome=progress(plan,f)
			print(JSON.stringify(outcome))
			var expected=1 if plan=="idle" else 0
			if outcome.winner!=expected or outcome.why!="territory" or outcome.seconds>=360 or outcome.enemy_keep!=820.0 or outcome.player_keep!=820.0:
				printerr("Territory result or unmodified keep envelope failed for ",[f,plan])
				failed+=1
			if plan=="contest" and (outcome.paid<2 or outcome.max_enemy_hold<30):
				printerr("Counter did not use genuine paid bow production or recover after sustained hostile control for ",f)
				failed+=1
	quit(1 if failed else 0)
