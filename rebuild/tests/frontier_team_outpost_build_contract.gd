extends SceneTree
const M=preload("res://frontier_team_match.gd")
var errors:=0
func need(ok:bool,label:String):
	if not ok:errors+=1;printerr("FAIL ",label)
func _initialize():
	var baseline:=OS.get_environment("VC_OUTPOST_BASE")=="1"
	for n in [4,6]:
		for i in n:
			check(n,i,baseline)
	print("FORWARD_BUILD_ERRORS ",errors)
	quit(1 if errors else 0)
func check(n:int,i:int,baseline:bool):
	var g=M.new()
	need(g.setup(n),"map initializes")
	var home=g.players[i]
	var flag_id:=i+1
	var flag=g.outposts[flag_id]
	var troop:int=home.troop_ids[0]
	need(g.order_move(i,troop,flag.pos),"actual scouting route")
	for t in 200:
		if g.people[troop].pos==flag.pos:break
		g.advance_ticks()
	need(g.people[troop].pos==flag.pos,"real troop reaches flag")
	var dirs:Array=M.Layout.HEX_DIRS if n==6 else M.Layout.SQUARE_DIRS
	var chosen:Vector2i=flag.pos+g.map.rotate(Vector2i(-2,-5) if n==4 else Vector2i(0,-6),i)
	var footprint:Array=g.site_footprint("barracks",chosen)
	need(g.map.distance(chosen-flag.pos)==g.map.yard_radius+2,"exact rotational counterpart on former outer exclusion edge")
	need(footprint.all(func(c):return g.map.distance(c-flag.pos)>2 and g._visible(i,c) and g._free(c) and not g.live_flag_stock_at(c)),"real clear, seen footprint with active stock untouched")
	need(not g.people.values().any(func(a):return a.hp>0 and a.pos in footprint),"initially unoccupied by units")
	need(DIRS_CLEAR(g,flag.pos,footprint,dirs),"footprint is not physically on flag approaches")
	var worker:int=home.worker_ids[0]
	var before:int=home.bank[1]
	need(not g.build_open(i,worker,"barracks",chosen) and before==home.bank[1],"uncaptured flag protection/no charge")
	need(g.claim(i,flag_id),"actual normal-cost capture")
	for t in 520:
		if home.bank[1]>=70 and g.people[worker].cargo==0:break
		g.advance_ticks()
	if i==0:
		var rival:int=int(n/2.0)
		var raider:int=g.players[rival].troop_ids[0]
		need(g.order_move(rival,raider,flag.pos),"enemy approaches actual flag")
		for t in 260:
			if g.people[raider].pos==flag.pos:break
			g.advance_ticks()
		need(g.people[raider].pos==flag.pos and g._visible(i,flag.pos),"enemy actually occupies visible flag")
		var contested_funds:int=home.bank[1]
		need(not g.build_open(i,worker,"barracks",chosen) and home.bank[1]==contested_funds,"contested flag prohibits new foundation, stock not charged")
		need(g.order_move(rival,raider,g.players[rival].entry),"enemy may withdraw")
		for t in 110:
			if g.map.distance(g.people[raider].pos-flag.pos)>4:break
			g.advance_ticks()
		need(g.map.distance(g.people[raider].pos-flag.pos)>4,"enemy leaves control ring")
	var funds:int=home.bank[1]
	need(funds>=70,"ordinary earned expansion funds")
	var allowed:bool=g.build_open(i,worker,"barracks",chosen)
	need(allowed!=baseline, "same site refused on baseline / allowed when owned on candidate")
	need(home.bank[1]==funds-(0 if baseline else 70),"correct normal cost exactly once")
	if allowed:
		var id:int=g.sites.size()-1
		for t in 410:
			if g.sites[id].done:break
			g.advance_ticks()
		need(g.sites[id].done,"ordinary villager completed it")
		need(not g.facility_deployment(g.sites[id]).is_empty(),"forward barracks still deploys")
		need(DIRS_CLEAR(g,flag.pos,[],dirs),"at least three walkable adjacent flag routes")
		for k in flag.stocks:
			need(g._free(g.stock[k].pos),"new foundation preserves actual pathable resource socket")
	print("OUTPOST ",n," ",i," flag ",flag.pos," center ",chosen," funds ",funds," accepted ",allowed)
func DIRS_CLEAR(g,p:Vector2i,footprint:Array,dirs:Array)->bool:
	return dirs.filter(func(d):return g._free(p+d) and p+d not in footprint).size()>=3
