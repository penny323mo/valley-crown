extends SceneTree
## Future isolated native proof; NOT run during the R45 preparation.
const Candidate=preload("res://frontier_v45_civic_parallel_fronts_match_candidate.gd")
var receipt:Dictionary={"scope":"R45 private typed native setup, one real paid housing order and completion if accepted; no browser or export","pass":false}
func _initialize():call_deferred("run")
func finish(message:String):
	receipt["failure"]=message;receipt["pass"]=message.is_empty()
	print("R45_PARALLEL_NATIVE_PROOF ",JSON.stringify(receipt))
	quit(0 if receipt.pass else 1)
func run():
	var g=Candidate.new()
	if not g.setup(6,"grand_estates_realm","stronghold","belt","plain",Candidate.VALLEY_COMPACT_HALL_COMBAT,0,Candidate.PARALLEL_MODEL_PROFILE,Candidate.PARALLEL_MODEL_ID):
		finish("typed setup rejected "+g.open_failure);return
	var per_seat:Array=[]
	for p:Dictionary in g.players:
		var steps:PackedInt32Array=g.map.distances_from(p.entry)
		var rival:int=2147483647
		for e:Dictionary in g.players:
			if e.team==p.team:continue
			for c:Vector2i in g.civic_keep_exterior(e.seat):
				if not g._free(c):continue
				var s:int=steps[g.map.index(c)]
				if s>=0:rival=mini(rival,s)
		var stock_totals:Array=[0,0,0]
		for node:int in p.stocks:stock_totals[g.stock[node].kind]+=g.stock[node].left
		var home_count:int=g.map.spacious_reach(p.entry,g.map.district_cells[p.seat]).size()
		var valid_roads:bool=g.map.artery_paths[p.seat].all(func(lane):return lane.all(func(c):return g.map.area(c,1).all(func(q):return g._free(q))))
		if rival!=90 or home_count!=3065 or stock_totals!=[660,840,240] or not valid_roads or p.worker_ids.size()!=7 or p.troop_ids.size()!=2:
			finish("native geometry/roster mismatch seat "+str(p.seat));return
		per_seat.append({"seat":p.seat,"nearest_rival_keep_steps":rival,"home_cells":home_count,"private_stocks":stock_totals,"valid_roads":valid_roads,"workers":p.worker_ids.size(),"troops":p.troop_ids.size()})
	receipt["native_setup"]={"map":g.map.mirror_layout_id,"model":g.open_identity,"rows":per_seat,"static_ridge_cells":g.map.crossroads_ridges.size(),"neutral_nodes":g.satellite_fields.size()}
	# One paid housing order on distant currently visible empty ground outside
	# suggested pads. Choose a static valid candidate before a single action,
	# never retry an alternate after a native rejection.
	var s0:Dictionary=g.players[0]
	var occupied:Dictionary={}
	for a:Dictionary in g.people.values():
		if a.hp>0.:occupied[a.pos]=true
	var options:Array[Vector2i]=[]
	for c:Vector2i in g.home_survey[0]:
		var radial:int=g.map.distance(c-s0.entry)
		# skip only; no command probes
		if radial<20 or radial>32 or c in g.map.seats[0].yards:continue
		var mask:Array=g.site_footprint("housing",c)
		if mask.any(func(q):return not g.home_survey[0].has(q) or not g._visible(0,q) or not g._free(q) or occupied.has(q) or g.live_flag_stock_at(q) or g.map.artery_cells.has(q)):continue
		if g.outposts.any(func(f):return g.map.distance(c-f.pos)<=g.map.yard_radius+2):continue
		if not g.site_contact("housing",c).any(func(q):return g._free(q)):continue
		options.append(c)
	options.sort_custom(func(a,b):var aa:int=g.map.distance(a-s0.entry);var bb:int=g.map.distance(b-s0.entry);return aa<bb if aa!=bb else (a.x<b.x if a.x!=b.x else a.y<b.y))
	if options.is_empty():
		finish("no distant visible open housing candidate");return
	var target:Vector2i=options[0]
	var before:Array=s0.bank.duplicate()
	var worker:int=s0.worker_ids[0]
	var ok:bool=g.build_open(0,worker,"housing",target)
	receipt["housing"]={"target":[target.x,target.y],"radial_steps":g.map.distance(target-s0.entry),"worker":worker,"bank_before":before,"bank_after_paid":s0.bank.duplicate(),"accepted":ok}
	if not ok or g.sites.size()!=1 or before[1]-s0.bank[1]!=45:
		finish("single native paid reservation rejected");return
	for tick:int in 360:
		if g.sites[0].done:break
		g.advance_ticks(1)
	receipt.housing["completed"]=g.sites[0].done
	receipt.housing["ticks"]=g.ticks
	if not g.sites[0].done:
		finish("native house did not complete in bounded ticks");return
	finish("")
