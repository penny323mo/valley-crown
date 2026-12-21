extends SceneTree
const M=preload("res://frontier_team_match.gd")
const A=preload("res://frontier_team_ai.gd")
var checks:=0
var errors:=0
func need(ok:bool,label:String):
	checks+=1
	if not ok: errors+=1;printerr("FAIL ",label)
func place_enemies(s,seat:int,kind:String,n:int,visible:bool):
	var enemy:=0
	for p in s.players:
		if p.team!=s.players[seat].team:enemy=p.seat;break
	var target:Vector2i=s.players[seat].entry+Vector2i(2,1) if visible else s.players[enemy].entry
	for i in n:
		var pt:=target+Vector2i(0,i)
		need(s._visible(seat,pt)==visible,"fixture visibility before spawn")
		s.players[enemy].troop_ids.append(s._spawn(enemy,kind,pt))
func actual_facility(s,seat:int,kind:String)->int:
	var g=s.players[seat]
	for j in s.map.seats[seat].yards.size():
		for worker in g.worker_ids:
			if s.build(seat,worker,kind,j):return s.sites.size()-1
	return -1
func finish(s,site:int):
	for i in 520:
		if s.sites[site].done:return
		s.advance_ticks()
func delta(pre:Array,post:Array)->Array:
	return [pre[0]-post[0],pre[1]-post[1],pre[2]-post[2]]
func test(count:int,mode:String):
	var s=M.new()
	need(s.setup(count),"setup")
	var seat:=0
	var g=s.players[seat]
	var ai=A.new(s,1,91245)
	# Explicit funds fixture only for decision isolation. Natural test is separate.
	g.bank=[300,240,90]
	var barracks:=actual_facility(s,seat,"barracks")
	need(barracks>=0 and g.bank[1]==170,"actual ordinary barracks payment")
	if barracks<0:return
	finish(s,barracks)
	need(s.sites[barracks].done,"actual foundation completed")
	g.bank=[300,240,90]
	if mode=="cavalry":place_enemies(s,seat,"horse",3,true)
	if mode=="infantry":place_enemies(s,seat,"spear",3,true)
	if mode=="hidden":place_enemies(s,seat,"spear",3,false)
	if mode=="blind_budget":
		g.bank=[35,70,0] # Only archers affordable; preserve the old blind choice.
	if mode=="counter_budget":
		var placeholder: int = s._spawn(seat,"spear",g.entry)
		s.people[placeholder].hp=0.0
		g.troop_ids.append(placeholder)
		need(g.troop_ids.size()%2==1,"fixture blind choice is archer")
		place_enemies(s,seat,"horse",3,true)
		g.bank=[35,70,0] # Visible threat prefers spears, but only archers affordable.
	var bank: Array=g.bank.duplicate()
	ai._economy(seat,g)
	var stock=s.sites[barracks].queue
	need(stock.size()==(0 if mode=="blind_budget" else 1),"one paid order or no blind fallback")
	var focus:String="" if stock.is_empty() else stock.front().kind
	var spend:=delta(bank,g.bank)
	match mode:
		"counter_budget":
			need(focus=="bow" and spend==M.UNIT.bow.cost,"unaffordable observed counter falls back once at normal price")
		"blind_budget":
			need(focus=="" and spend==[0,0,0],"blind opening holds its ordinary budget choice")
		"cavalry":
			need(focus=="spear" and spend==M.UNIT.spear.cost,"visible cavalry selects normal-priced spear")
		"infantry":
			need(focus=="bow" and spend==M.UNIT.bow.cost,"visible infantry selects normal-priced archer")
		"hidden","empty":
			need(s.sites.size()==1 and focus=="spear" and spend==M.UNIT.spear.cost,"no counter change for invisible spears or no contacts")
	print("COUNTER_CASE ",count," ",mode," ",focus," ",spend)
func _initialize():
	for c in [4,6]:
		for mode in ["cavalry","infantry","hidden","empty","blind_budget","counter_budget"]:test(c,mode)
	print("COUNTER_CHECKS ",checks," fail ",errors)
	quit(1 if errors else 0)
