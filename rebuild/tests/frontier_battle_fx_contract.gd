extends SceneTree

func _initialize():call_deferred("run")

func expect(ok:bool,reason:String)->bool:
	if not ok:
		printerr(reason)
		quit(1)
	return ok

func run():
	var scene:Node=load("res://realm.tscn").instantiate()
	root.add_child(scene)
	scene.set_process(false)
	scene.begin("wardens")
	scene.m.ai_enabled=false
	var events:Array=[]
	scene.m.strike_landed.connect(func(a:Dictionary,b:Vector2,kind:String,dmg:float):events.append([a.id,b,kind,dmg]))
	var shooter:Dictionary=scene.m.troops[1]
	shooter.pos=Vector2(182,269);shooter.goal=shooter.pos
	scene.m.troops.remove_at(0)
	scene.m.spawn(1,"spear")
	var target:Dictionary=scene.m.troops[-1]
	target.pos=Vector2(278,269);target.goal=target.pos
	scene.m.player_can_see=func(_p):return false
	scene.m.step(0.05)
	if not expect(events.is_empty() and target.hp==95.0,"Unexplored auto-attack leaked enemy location"):return
	scene.scan_front(0.0,true)
	scene.m.player_can_see=func(point):return scene.scout.state(point)==scene.scout.VISIBLE
	scene.draw_units()
	scene.m.step(0.05)
	if not expect(events.size()==1 and events[0][0]==shooter.id and events[0][2]=="unit" and is_equal_approx(95.0-target.hp,24.7),"Visible archer counter must generate exactly one actual damage event"):return
	if not expect(scene.battle_fx.active.size()==1,"Actual visible strike did not reach battlefield effects"):return
	if not expect(absf(absf(scene.unit_views[shooter.id].rotation.y)-PI/2.0)<0.1,"Ranged rig did not face the visible target"):return
	scene.battle_fx.advance(0.04,func(_at):return true)
	if not expect(scene.battle_fx.geometry.get_surface_count()==1,"Visible strikes did not produce a batched layer"):return
	scene.battle_fx.advance(0.01,func(at):return at.x<scene.field(target.pos).x)
	if not expect(scene.battle_fx.active.is_empty() and scene.battle_fx.geometry.get_surface_count()==0,"Effects continued through lost vision"):return
	scene.show_strike(shooter,Vector2(850,300),"unit",12.0)
	if not expect(scene.battle_fx.active.is_empty(),"Hidden target produced a visual trace"):return
	scene.battle_fx.strike(Vector3.ZERO,Vector3.ONE,"spear","unit",0)
	scene.battle_fx.advance(0.31,func(_p):return true)
	if not expect(scene.battle_fx.active.is_empty() and scene.battle_fx.geometry.get_surface_count()==0,"Expired effects left geometry behind"):return
	scene.begin("riders")
	if not expect(scene.battle_fx.active.is_empty(),"Rematch retained prior fight effects"):return
	print("Visible counter damage, facing, fog, expiry and rematch passed")
	quit(0)
