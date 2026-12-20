extends SceneTree
## Route/build/stock equality is derived from actual generated walkability,
## not a claim about multiplayer, visual terrain, or the current Realm.
const Layout=preload("res://frontier_map_layout.gd")
var checks=0
var failures=0

func _initialize():
	call_deferred("run")

func check(ok:bool,label:String):
	checks+=1
	if not ok:
		failures+=1
		printerr(label)

func metrics(g:RefCounted,id:int,occupied:Dictionary)->Dictionary:
	var s:Dictionary=g.seats[id]
	var standard:PackedInt32Array=g.distances_from(s.entry)
	var flank:PackedInt32Array=g.distances_from(s.entry,true)
	var yards:Array=[]
	for p in s.yards:
		var area:Array=g.area(p,g.yard_radius)
		for c in area:
			check(g.can_walk(c) and standard[g.index(c)]>=0 and not occupied.has(c),"Build footprint blocked, isolated or overlaps seat "+str(id))
			occupied[c]=id
		yards.append(area.size())
	var stocks=[0,0,0]
	var approach:Array=[]
	for node in s.resources:
		stocks[node.kind]+=node.amount
		var best=99999
		for c in g.area(node.cell,3):
			if g.can_walk(c) and standard[g.index(c)]>=0:best=mini(best,standard[g.index(c)])
		check(best<99999,"Resource landmark has no reachable approach")
		approach.append(best)
	var opposing:Array=[]
	var outside:Array=[]
	for i in g.seats.size():
		if i==id:continue
		var entry:Vector2i=g.seats[i].entry
		opposing.append(standard[g.index(entry)])
		outside.append(flank[g.index(entry)])
	opposing.sort()
	outside.sort()
	var contested:Array=[]
	for p in g.neutral:
		var route:int=standard[g.index(p)]
		check(route>0 and g.can_walk(p),"Neutral landmark does not have a traversable approach")
		contested.append(route)
	contested.sort()
	var center:int=standard[g.index(Vector2i.ZERO)]
	check(center>0 and flank[g.index(Vector2i.ZERO)]<0,"Center and outer-independent routes must be distinct")
	check(opposing[0]>=48 and outside[0]>0,"Entrants too close or lack an outer route")
	check(stocks==[220,280,120] and yards.size()==6,"Starting resources or build zones differ from spec")
	check(yards.all(func(n):return n>=(61 if g.hex else 49)),"Not enough fully buildable cells per reserved pad")
	return {"stocks":stocks,"resource_access":approach,"pad_cells":yards,"center":center,
		"contested":contested,"opponent_steps":opposing,"flank_steps":outside}


func verify_team_layout(g:RefCounted,n:int)->Dictionary:
	var expected:Array=[[0,1],[0,0,1,1],[0,0,0,1,1,1]][floori(float(n)*0.5)-1]
	var half=floori(float(n)*0.5)
	var report:Dictionary=g.describe_teams()
	check(report.valid and report.assignment==expected,"Versus teams must use contiguous halves")
	var reverse:Array=[]
	for team in expected:reverse.append(1-team)
	check(g.validate_team_assignment(reverse),"Equivalent sides may swap team labels")
	for i in n:
		var a:Dictionary=report.seats[i]
		var b:Dictionary=report.seats[a.opposed_seat]
		check(a.team==g.seats[i].team and a.role==g.seats[i].role,"Generated seat has inconsistent team/role metadata")
		check(a.team!=b.team and a.role==b.role and a.ally_steps==b.ally_steps and a.rival_steps==b.rival_steps,
			"An opposing flank/support role has unequal central access")
		check(a.ally_outer_steps==b.ally_outer_steps and a.rival_outer_steps==b.rival_outer_steps,
			"An opposing flank/support role has unequal outer access")
		if n>2:
			check(a.ally_steps[0]<=a.rival_steps[0] and a.ally_outer_steps[0]<=a.rival_outer_steps[0],
				"An allied reinforcement starts farther than the nearest rival")
	if n==2:
		check(report.seats[0].role=="solo" and report.seats[0].ally_steps.is_empty(),"Duel must not invent allies")
	elif n==4:
		check(report.seats[0].role=="flank_ccw" and report.seats[1].role=="flank_cw","2v2 requires both mirrored frontage assignments")
	else:
		check(report.seats[0].role=="flank_ccw" and report.seats[1].role=="support" and report.seats[2].role=="flank_cw",
			"3v3 requires front-flank, support core, front-flank")
	var advantage=0
	for local in report.landmarks:
		var partner_id:int=local.opposed_landmark
		check(partner_id>=0 and partner_id<report.landmarks.size(),"Contested pool lost its opposed landmark")
		if partner_id<0 or partner_id>=report.landmarks.size():continue
		var partner:Dictionary=report.landmarks[partner_id]
		check(partner.opposed_landmark==local.landmark and local.ranked_access_by_team[0]==partner.ranked_access_by_team[1] and local.ranked_access_by_team[1]==partner.ranked_access_by_team[0],
			"Team access is unequal across symmetry-equivalent landmarks")
		for seat in n:
			var other=(seat+half)%n
			check(local.steps_by_seat[seat]==partner.steps_by_seat[other],"Exact paired access differs for a seat role")
		advantage+=local.advantage_steps
	var count:Array=report.near_landmark_counts
	check(advantage==0 and count[0]==count[1] and report.landmarks[0].advantage_steps==0,
		"Team pool of early landmark approaches is biased")
	if n>2:
		check(count[0]>=1 and report.shared_landmarks>=1,"Every landmark is being treated as identical rather than shared/internal")
		var alternating:Array=[]
		for i in n:alternating.append(i%2)
		check(not g.validate_team_assignment(alternating) and not g.describe_teams(alternating).valid,
			"Alternating rivals must fail team fairness, even with unchanged unordered geometry")
		var paths:PackedInt32Array=g.distances_from(g.seats[0].entry)
		var alt_ally=99999
		var alt_rival=99999
		for i in range(1,n):
			var k:int=paths[g.index(g.seats[i].entry)]
			if alternating[i]==alternating[0]:alt_ally=mini(alt_ally,k)
			else:alt_rival=mini(alt_rival,k)
		check(alt_ally>alt_rival,"Negative fixture no longer demonstrates the allied reinforcement disadvantage")
		report["alternating_nearest"]=[alt_ally,alt_rival]
	return report

func run():
	var g=Layout.new()
	check(not g.setup(3) and not g.setup(8),"Unsupported player count should fail closed")
	for n in [2,4,6]:
		check(g.setup(n) and g.seats.size()==n,"Missing generated seats")
		var occupancy={}
		var sequence:Array=[]
		for id in n:
			var m=metrics(g,id,occupancy)
			if not sequence.is_empty():check(m==sequence[0],"Seat geometry/resource/path fairness differs")
			sequence.append(m)
		for p in g.neutral:check(not occupancy.has(p),"Neutral site occupies a reserved build pad")
		if g.hex:
			for p in Layout.HEX_DIRS:
				check(is_equal_approx(g.world_position(p,1.0).length(),1.0),"Hex route step is not physically uniform")
		var teams=verify_team_layout(g,n)
		print(JSON.stringify({"team_layout":n,"report":teams}))
		print(JSON.stringify({"players":n,"grid":"axial_hex" if g.hex else "square","allocation_cells":g.solid.size(),"reserved_build_cells":occupancy.size(),"all_seats":sequence[0]}))
	print(JSON.stringify({"checks":checks,"failed":failures,"scope":"standalone routes, resource access and buildable area"}))
	quit(1 if failures else 0)
