extends SceneTree
## Read-only opening geometry census of the actual Timber v3 model.
## No game orders, no saved state, no rendered or Web qualification.
const Model = preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const Versions = preload("res://frontier_v19_civic_crossroads_product_versions.gd")
var checks := 0
var failures : Array[String] = []
var findings : Array = []
func _initialize():
	call_deferred("run")
func check(ok:bool, msg:String):
	checks += 1
	if not ok: failures.append(msg)
func metric(m,a:Vector2i,b:Vector2i)->float:
	return m.world_position(a-b,0.85).length()
func rounded(v:float)->float:
	return roundf(v*100.0)/100.0
func run():
	var records:Array=[]
	for count:int in [2,4,6]:
		var g = Model.new()
		var ok:bool=g.setup(count,"grand_estates_realm","stronghold","belt","plain",Model.VALLEY_COMPACT_HALL_COMBAT,0,Model.OPEN_MODEL_PROFILE,Model.OPEN_MODEL_IDS[count])
		check(ok,"setup "+str(count))
		if not ok:continue
		check(g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and Versions.map_scope(g),"actual model scope "+str(count))
		var m=g.map
		var home: Array=[]
		var stock_count: Array=[]
		var banks:Array=[]
		var rosters:Array=[]
		var connected:Array=[]
		var routes:Array=[]
		var closest_rival:Array=[]
		var closest_ally:Array=[]
		var roles:Array=[]
		var teams:Array=[]
		var nearest_stocks:Array=[]
		var outpost_allocation:Array=[]
		var actual_domain:=0
		var actual_walkable:=0
		for y:int in range(1-m.radius,m.radius):
			for x:int in range(1-m.radius,m.radius):
				var c=Vector2i(x,y)
				if m.distance(c)>=m.radius:continue
				actual_domain+=1
				if m.can_walk(c):actual_walkable+=1
		for p:Dictionary in g.players:
			roles.append(p.role);teams.append(p.team)
			var totals: Array[int]=[0,0,0]
			var amounts: Array[int]=[0,0,0]
			var nearest:Array[float]=[INF,INF,INF]
			for id:int in p.stocks:
				var s:Dictionary=g.stock[id]
				check(s.owner==p.seat and s.left>0 and s.kind in [0,1,2],"actual current positive home stock")
				totals[s.kind]+=s.left
				amounts[s.kind]+=1
				nearest[s.kind]=minf(nearest[s.kind],metric(m,p.entry,s.pos))
			home.append(totals)
			stock_count.append(amounts)
			banks.append(p.bank.duplicate())
			rosters.append([p.worker_ids.size(),p.troop_ids.size()])
			nearest_stocks.append(nearest.map(rounded))
			var open:Dictionary=m.spacious_reach(p.entry,m.district_cells[p.seat])
			connected.append(open.size())
			routes.append(m.artery_paths[p.seat].size())
			var ally:float=INF
			var rival:float=INF
			for q:Dictionary in g.players:
				if p.seat==q.seat:continue
				var d:float=metric(m,p.keep,q.keep)
				if p.team==q.team:ally=minf(ally,d)
				else:rival=minf(rival,d)
			closest_rival.append(rounded(rival))
			closest_ally.append(null if is_inf(ally) else rounded(ally))
		var neutrals: Array[int]=[0,0,0]
		for i:int in g.outposts.size():
			var amounts: Array[int]=[0,0,0]
			for id:int in g.outposts[i].stocks:
				var s:Dictionary=g.stock[id]
				check(s.owner==-1 and s.left>0,"actual neutral stock")
				amounts[s.kind]+=s.left
				neutrals[s.kind]+=s.left
			outpost_allocation.append(amounts)
		check(home.all(func(a):return a==home[0]),"equal owned stock "+str(count))
		check(banks.all(func(a):return a==banks[0]),"equal bank "+str(count))
		check(rosters.all(func(a):return a==rosters[0]),"equal roster "+str(count))
		check(stock_count.all(func(a):return a==stock_count[0]),"equal owned stock types "+str(count))
		check(routes.all(func(a):return a==3),"three reserved route branches "+str(count))
		var all_rival_equal:bool=closest_rival.all(func(a):return absf(a-closest_rival[0])<0.02)
		if not all_rival_equal:
			findings.append({"count":count,"issue":"nearest rival keep distance differs between seats","roles":roles,"distances_m":closest_rival,"range_m":[closest_rival.min(),closest_rival.max()],"equal_all_seats":false,"full_fairness_claim":false})
		var half:int=count/2
		for i in half:
			check(roles[i]==roles[i+half] and teams[i]!=teams[i+half] and absf(closest_rival[i]-closest_rival[i+half])<.02,"opposite role-pair reserve distance "+str(count)+" seat "+str(i))
		check(connected.all(func(a):return a==connected[0]),"equal connected home land "+str(count))
		check(connected.all(func(a):return a>0),"each home district connected open space "+str(count))
		# Preview data intentionally excludes actual absolute cells, routes and
		# future hidden enemy state. This is deterministic opening source only.
		records.append({"count":count,"width":m.width,"radius":m.radius,"hex":m.hex,
			"model_identity":g.open_identity,"map_identity":m.mirror_layout_id,
			"domain_cells":actual_domain,"walkable_cells":actual_walkable,"roles":roles,"teams":teams,"equal_rival_keep_distance_all_seats":all_rival_equal,
			"home_bank_per_seat":banks,"home_stock_per_seat":home,"home_stock_count_per_seat":stock_count,"roster_per_seat":rosters,
			"home_connected_open_cells_per_seat":connected,"reserved_routes_per_seat":routes,"nearest_rival_keep_m_per_seat":closest_rival,"nearest_allied_keep_m_per_seat":closest_ally,"nearest_local_stock_m_per_seat":nearest_stocks,
			"neutral_stock_total":neutrals,"neutral_sites":g.outposts.size(),"satellite_fields":g.satellite_fields.size(),
			"neutral_stock_per_site":outpost_allocation,"renderer_verified":false})
		print("AUDITED ",count," seats, ",connected," open connected cells")
	print("MAP_MATRIX_RESULT ",JSON.stringify({"schema":"vc-r34-native-timber-opening-census/1","native_model_only":true,"checks":checks,"failures":failures,"findings":findings,"maps":records}))
	quit(0 if failures.is_empty() else 1)
