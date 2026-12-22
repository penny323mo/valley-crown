extends SceneTree
const Match=preload("res://frontier_team_match.gd")
const RECRUITS=["spear","bow","horse","spear","bow","horse"]
var checks:=0
var failures:=0
func _initialize():call_deferred("run")
func need(ok:bool,label:String)->bool:
	checks+=1
	if not ok:failures+=1; printerr("FAIL ",label)
	return ok
func paid_build(g:RefCounted,seat:int,worker:int,role:String,plot:Vector2i)->bool:
	var price:int=Match.BUILD[role].cost[1]
	for wait_ticks in 900:
		var wood:int=g.bank(seat)[1]
		if wood>=price and g.build_open(seat,worker,role,plot):
			return need(g.bank(seat)[1]==wood-price and g.sites.back().pos==plot,"correct paid plot/cost")
		g.advance_ticks()
	return need(false,"no legal paid plot for "+role)

func check_opening(n:int,seat:int,baseline:bool):
	var g=Match.new()
	if not need(g.setup(n),"match setup"):return
	if g.has_method("enable_home_food_handoff"):g.enable_home_food_handoff(seat)
	var h:Dictionary=g.players[seat]
	var builder:int=h.worker_ids[4]
	var local_y:int=g.map.yard_radius+1
	var shoulder:Vector2i=g.map.rotate(Vector2i(0,local_y),seat)
	var first_food:Dictionary=g.stock[h.stocks[0]]
	var other_food:Dictionary=g.stock[h.stocks[5]]
	if not need(first_food.left==110 and other_food.left==110,"real separate home food pools"):return
	if not need(g._visible(seat,other_food.pos),"reserve home food already visible"):return
	if not paid_build(g,seat,builder,"barracks",h.entry+shoulder):return
	for i in 380:
		if g.sites[0].done:break
		g.advance_ticks()
	if not need(g.sites[0].done,"paid barracks complete"):return
	# Resume the builder's original iron job; the two food workers are never
	# given any extra gather order here.
	if not paid_build(g,seat,builder,"stable",h.entry-shoulder):return
	for i in 420:
		if g.sites[1].done:break
		g.advance_ticks()
	if not need(g.sites[1].done,"paid stable complete"):return
	if not need(g.gather(seat,builder,h.stocks[2]),"normal iron order for cavalry"):return
	var entitlements:Array=[]
	for unit in RECRUITS:
		var facility:=1 if unit=="horse" else 0
		var ok:=false
		for t in 1350:
			var old:Array=g.bank(seat).duplicate()
			if g.train(seat,facility,unit):
				need(range(3).all(func(i):return g.bank(seat)[i]==old[i]-Match.UNIT[unit].cost[i]),"exact training debit and prerequisites")
				entitlements.append(g.ticks)
				ok=true
				break
			g.advance_ticks()
		if not ok:break
	for i in 500:
		if h.troop_ids.size()==2+RECRUITS.size():break
		g.advance_ticks()
	print("PAID_FOOD ",n," ",seat," queue=",entitlements," units=",h.troop_ids.size()-2," food=",h.bank[0]," wood=",h.bank[1]," food_from=",h.deposited[0]," reserve_left=",other_food.left," ends=",g.ticks)
	if baseline:
		need(entitlements.size()==5 and h.troop_ids.size()==7,"baseline queues/deploys five; second horse absent")
		need(h.bank[0]==42 and h.bank[1]>=12 and h.bank[2]>=15 and first_food.left==0 and other_food.left==110,"exact food shortfall alone while available reserve idle")
		# Same scenario with ordinary manual retask is the positive control.
		var paused:Array=h.worker_ids.slice(0,2)
		for id in paused:need(g.gather(seat,id,other_food.id),"manual retask reaches real home food")
		var payment:=-1
		for t in 220:
			if g.train(seat,1,"horse"):
				payment=g.ticks
				break
			g.advance_ticks()
		need(payment>=0,"manual retask restores second horse")
	else:
		need(entitlements.size()==6 and h.troop_ids.size()==8,"candidate queues/deploys the full six")
		need(first_food.left==0 and other_food.left<110 and h.deposited[0]>=111,"real second food stock supplied the payment")
		need(h.deposited[0]+first_food.left+other_food.left+g.people[h.worker_ids[0]].cargo+g.people[h.worker_ids[1]].cargo==220,"home food conservation ledger")

func check_guard(count:int,mode:String):
	# Isolated guard fixtures: set only tested exhaustion, visibility, or
	# ownership condition. No timing/economy claims derive from these cases.
	var g=Match.new()
	if not need(g.setup(count),"guard map setup"):return
	if mode!="not_enabled" and g.has_method("enable_home_food_handoff"):g.enable_home_food_handoff(0)
	var home:Dictionary=g.players[0]
	var worker:Dictionary=g.people[home.worker_ids[0]]
	var first:Dictionary=g.stock[home.stocks[0]]
	var alternate:Dictionary=g.stock[home.stocks[5]]
	var bank:Array=g.bank(0).duplicate()
	match mode:
		"not_enabled":
			first.left=0
		"restart":
			g.setup(count)
			home=g.players[0]
			worker=g.people[home.worker_ids[0]]
			first=g.stock[home.stocks[0]]
			alternate=g.stock[home.stocks[5]]
			first.left=0
		"depleted":
			first.left=0
			alternate.left=0
		"concealed":
			first.left=0
			g.home_survey[0].erase(alternate.pos)
			if not need(not g._visible(0,alternate.pos),"isolated alternate is genuinely out of sight"):return
		"unreachable":
			first.left=0
			for tile in g.map.area(alternate.pos,3):g.blockers[tile]=true
			if not need(g._visible(0,alternate.pos),"blocked alternate remains visibly known"):return
			if not need(g._search(worker.pos,g.map.area(alternate.pos,3)).is_empty(),"blocked alternate has no reachable approach"):return
		"foreign":
			first.left=0
			alternate.owner=1
		"flag":
			var claimed:Dictionary=g.outposts[1]
			claimed.owner=0
			var site_food:Dictionary=g.stock[claimed.stocks[0]]
			site_food.owner=0
			if not need(g.gather(0,worker.id,site_food.id),"captured-food fixture accepts ordinary gather order"):return
			site_food.left=0
		"construction":
			first.left=0
			if not need(g.build_open(0,worker.id,"barracks",home.entry+Vector2i(0,g.map.yard_radius+1)),"new paid build overrides gathering"):return
			bank[1]-=70
		"movement":
			first.left=0
			if not need(g.order_move(0,worker.id,home.entry+Vector2i(-2,0)),"explicit movement overrides old gathering"):return
	g.advance_ticks()
	var expected:="move" if mode=="movement" else ("build" if mode=="construction" else "idle")
	need(worker.mode==expected and worker.job!=alternate.id,"%s handoff denied without altering unrelated orders"%mode)
	need(g.bank(0)==bank and (alternate.left==0 if mode=="depleted" else alternate.left==110),"guard neither grants food nor harvests alternate")

func run():
	var baseline:=OS.get_environment("VC_HOME_FOOD_VARIANT")=="before"
	for n in [4,6]:
		for seat in n:check_opening(n,seat,baseline)
		for mode in ["not_enabled","restart","depleted","concealed","unreachable","foreign","flag","movement","construction"]:check_guard(n,mode)
	print("HOME_FOOD ",checks-failures,"/",checks)
	quit(1 if failures else 0)
