extends SceneTree
const Entry=preload("res://frontier_team_view.tscn")
var checks:=0
var fails:=0
func _initialize():call_deferred("run")
func expect(value:bool,description:String):
	checks+=1
	if not value:
		fails+=1
		printerr(description)
func run():
	var view=Entry.instantiate()
	root.add_child(view)
	view.set_process(false)
	view.enable_bots=false
	for count in [4,6]:
		expect(view.open_map(count),"open new map")
		var s=view.sim
		var enemy:int=int(count)>>1
		var player:Dictionary=s.players[enemy]
		var scout:Dictionary=s.people[s.players[0].troop_ids[0]]
		var home:Vector2i=scout.pos
		var enemy_pile:int=player.stocks[0]
		var pile:Dictionary=s.stock[enemy_pile]
		var flag:Dictionary=s.outposts[0]
		expect(not view.staff_overview and not view.visible_now(flag.pos) and not view.flags[0].visible,"unscouted flag hidden by default")
		expect(not view.keep_views[enemy].visible and not view.resource_views[enemy_pile][0].visible,"unscouted rival keep and pile hidden")
		var own_id:int=s.players[0].stocks[0]
		var own:Dictionary=s.stock[own_id]
		var own_marks:Array=view.build_map_marks().filter(func(mark):return mark.kind=="stock" and mark.id==own_id)
		expect(view.keep_views[0].visible and own_marks.size()==1 and
			view.seen_stocks[own_id]==own.left,"own known starting stock remains available on tactical map")
		expect(view.resource_views[own_id][0].visible==(view.sight_then[s.map.index(own.pos)]>0),
			"own stock does not float over unexplored territory")
		var original:Vector2i=scout.pos
		scout.pos=own.pos
		view.refresh(0)
		expect(view.visible_now(own.pos) and view.resource_views[own_id][0].visible,
			"scout seeing own resource shows actual world model")
		scout.pos=original
		view.refresh(0)
		expect(s.build(enemy,player.worker_ids[0],"barracks",0),"hostile worker pays for genuine foundation")
		view.refresh(0)
		expect(not view.facilities.has(0),"unscouted hostile site must not instantiate even a foundation")
		view.set_staff_overview(true)
		expect(view.facilities.has(0) and view.keep_views[enemy].visible and view.flags[0].visible and view.resource_views[enemy_pile][0].visible,"explicit staff inspection renders full map")
		view.set_staff_overview(false)
		expect(not view.facilities[0].foundation.visible and not view.keep_views[enemy].visible and not view.flags[0].visible,"staff mode cannot teach player hidden position")
		var site:Dictionary=s.sites[0]
		scout.pos=site.pos
		view.refresh(0)
		expect(view.visible_now(site.pos) and view.facilities[0].foundation.visible,"scout learns the visible hostile foundation")
		scout.pos=home
		view.refresh(0)
		s.advance_ticks(360)
		view.refresh(0)
		expect(site.done,"hostile worker really finishes the barracks")
		expect(view.facilities[0].foundation.visible and view.facilities[0].model==null,"unseen completion cannot swap foundation into building")
		scout.pos=site.pos
		view.refresh(0)
		expect(not view.facilities[0].foundation.visible and view.facilities[0].model.visible,"seeing the plot again reveals completion")
		scout.pos=pile.pos
		view.refresh(0)
		expect(view.visible_now(pile.pos) and s._visible(0,pile.pos) and view.resource_views[enemy_pile][0].visible,"scout observes rival pile")
		scout.pos=home
		view.refresh(0)
		pile.left=0
		view.refresh(0)
		expect(not view.visible_now(pile.pos) and view.resource_views[enemy_pile][0].visible,"offscreen depletion does not alter last seen tree")
		scout.pos=pile.pos
		view.refresh(0)
		expect(not view.resource_views[enemy_pile][0].visible,"seeing depleted location removes old model")
		scout.pos=flag.pos+Vector2i(2,0)
		view.refresh(0)
		expect(view.flags[0].visible and view.seen_flags[0]==-1 and view.presented_scores()==[0,0],"last seen neutral")
		var under_fog=view.build_map_marks().filter(func(mark):return mark.kind=="flag" and mark.id==0)
		expect(under_fog.size()==1,"seen flag appears in tactical map")
		var color=view.flags[0].get_node("Pennant").material_override
		scout.pos=home
		view.refresh(0)
		var enemy_spear=s.people[player.troop_ids[0]]
		enemy_spear.pos=flag.pos
		expect(s.claim(enemy,0),"actual rival troop pays to capture while hidden")
		view.refresh(0)
		expect(view.seen_flags[0]==-1 and view.flags[0].get_node("Pennant").material_override==color and view.presented_scores()==[0,0],"hidden flag swap sends neither color nor HUD score")
		scout.pos=flag.pos+Vector2i(2,0)
		view.refresh(0)
		expect(view.build_map_marks().filter(func(mark):return mark.kind=="flag" and mark.id==0)[0].tint!=under_fog[0].tint,"rescout changes tactical flag color")
		expect(view.seen_flags[0]==enemy and view.flags[0].get_node("Pennant").material_override!=color and view.presented_scores()==[0,1],"authorized rescout reveals flag and score")
		print("FOG TEAM %d complete" % count)
	print("FOG TEAM %d/%d" % [checks-fails,checks])
	quit(0 if fails==0 else 1)
