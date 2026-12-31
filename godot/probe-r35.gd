extends SceneTree
const Base=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const Candidate=preload("res://frontier_v35_civic_crossroads_food_access_match.gd")
func _initialize():call_deferred("run")
func run():
	for C in [Base,Candidate]:
		var g=C.new()
		var t=Time.get_ticks_msec()
		var count=6
		var ok=g.setup(count,"grand_estates_realm","stronghold","belt","plain",Base.VALLEY_COMPACT_HALL_COMBAT,0,C.OPEN_MODEL_PROFILE,C.OPEN_MODEL_IDS[count])
		print("SETUP ",C.OPEN_MODEL_IDS[count]," ok=",ok," error=",g.open_failure," ms=",Time.get_ticks_msec()-t)
		if not ok:continue
		for p:Dictionary in g.players:
			var food:Array=[]
			for id:int in p.stocks:
				if g.stock[id].kind!=0:continue
				var f=g._search(p.entry,g.map.area(g.stock[id].pos,3),p.seat)
				food.append(f.get("cells",[]).size() if not f.is_empty() else null)
			print("SEAT ",p.seat," food ",food," worker opening ",g.people[p.worker_ids[0]].path.size()," ",g.people[p.worker_ids[1]].path.size()," north ",g.team_report.seats[p.seat])
	quit()
