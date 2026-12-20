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
		print(JSON.stringify({"players":n,"grid":"axial_hex" if g.hex else "square","allocation_cells":g.solid.size(),"reserved_build_cells":occupancy.size(),"all_seats":sequence[0]}))
	print(JSON.stringify({"checks":checks,"failed":failures,"scope":"standalone routes, resource access and buildable area"}))
	quit(1 if failures else 0)
