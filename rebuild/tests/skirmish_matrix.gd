extends SceneTree
const M=preload("res://skirmish.gd")
func _initialize():
	for f in ["wardens","riders"]:
		for plan in ["idle","territory","raid","tech"]:
			var g=M.new(f)
			for t in range(0,420*20):
				if t%60==0 and plan!="idle":
					var active=g.troops.filter(func(u): return u.team==0)
					var foes=g.troops.filter(func(u): return u.team==1)
					var bows=foes.filter(func(u):return u.kind=="bow").size()
					var horses=foes.filter(func(u):return u.kind=="horse").size()
					var kind="spear" if horses>=maxi(1,bows) else ("horse" if (plan=="raid" and f=="riders") or g.sides[0].age==2 and bows>0 else "bow")
					if plan=="tech" and g.sides[0].age==1:
						g.set_workers(0,[2,1,2])
						g.age_up(0)
					else:
						g.set_workers(0,[3,1,1] if kind=="horse" else [2,3,0])
						if g.sides[0].queue.size()<2:
							if not g.enqueue(0,kind):g.enqueue(0,"spear")
					for site in [1,2,3]:
						if plan!="raid":g.expand(0,site)
					var target=1 if g.site_state[1].owner!=0 else (2 if g.site_state[2].owner!=0 else 2)
					if plan=="raid" and active.size()>=3:target=4
					if g.frontier_count(1)>=2 and target==4:target=2
					g.order(0,M.SITES[target])
				g.step(0.05)
				if g.winner>=0:break
			print(f," ",plan,": winner=",g.winner," reason=",g.victory_reason," time=",roundi(g.now)," sites=",g.frontier_count(0),":",g.frontier_count(1)," hp=",g.sides.map(func(s):return s.hp)," units=",g.troops.map(func(u):return str(u.team)+u.kind))
	quit()
