extends SceneTree
## Source-only six-player variant; real native model, pathing, opening economy.
const Base=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const Candidate=preload("res://frontier_v35_civic_crossroads_food_access_match.gd")
var checks:int=0
var failures:Array[String]=[]
func _initialize():call_deferred("run")
func check(ok:bool,msg:String):
	checks+=1
	if not ok:failures.append(msg)
func setup_model(C, count:int):
	var g=C.new()
	var ok:bool=g.setup(count,"grand_estates_realm","stronghold","belt","plain",Base.VALLEY_COMPACT_HALL_COMBAT,0,C.OPEN_MODEL_PROFILE,C.OPEN_MODEL_IDS.get(count,"unsupported"))
	check(ok,"native setup "+str(count)+" "+C.OPEN_MODEL_PROFILE+" "+g.open_failure)
	return g if ok else null
func approach(g,start:Vector2i,cells:Array)->int:
	var f:Dictionary=g._search(start,cells)
	if f.is_empty():return -1
	var last:Vector2i=start
	for p:Vector2i in f.cells:
		if not g._free(p) or g.map.distance(p-last)!=1:return -2
		last=p
	return f.cells.size()
func contacts(g,seat:int,kind:int)->Array:
	var values:Array=[]
	var p:Dictionary=g.players[seat]
	for id:int in p.stocks:
		if g.stock[id].kind!=kind:continue
		values.append(approach(g,p.entry,g.map.area(g.stock[id].pos,3)))
	values.sort()
	return values
func profile(g)->Dictionary:
	var rows:Array=[]
	for p:Dictionary in g.players:
		var amounts:Array=[0,0,0]
		var other_stocks:Array=[]
		for i:int in p.stocks.size():
			var s:Dictionary=g.stock[p.stocks[i]]
			amounts[s.kind]+=s.left
			if i!=0:other_stocks.append([s.pos.x,s.pos.y,s.kind,s.left])
		var food_paths=contacts(g,p.seat,0);var wood_paths=contacts(g,p.seat,1);var iron_paths=contacts(g,p.seat,2)
		var lane_widths:Array=[]
		for lane:Array in g.map.artery_paths[p.seat]:
			var wide:bool=true
			for c:Vector2i in lane:
				if not g.map.area(c,1).all(func(q):return g._free(q)):wide=false;break
			lane_widths.append(wide)
		var actual_friendly:Array=[]
		var actual_rival:Array=[]
		for q:Dictionary in g.players:
			if p.seat==q.seat:continue
			var distance:int=approach(g,p.entry,g.civic_keep_exterior(q.seat))
			if g.allied(p.seat,q.seat):actual_friendly.append(distance)
			else:actual_rival.append(distance)
		actual_friendly.sort();actual_rival.sort()
		var shared_flag_paths:Array=[]
		for flag:Dictionary in g.outposts:
			shared_flag_paths.append(approach(g,p.entry,[flag.pos]))
		shared_flag_paths.sort()
		rows.append({"seat":p.seat,"team":p.team,"role":p.role,"entry":[p.entry.x,p.entry.y],"keep":[p.keep.x,p.keep.y],"bank":p.bank.duplicate(),"stocks":amounts,"other_stock_locations":other_stocks,"food_steps":food_paths,"wood_steps":wood_paths,"iron_steps":iron_paths,"route_width_three":lane_widths,"army":[p.worker_ids.size(),p.troop_ids.size()],"first_food_workers_path_steps":[g.people[p.worker_ids[0]].path.size(),g.people[p.worker_ids[1]].path.size()],"ally_keep_contact_steps":actual_friendly,"enemy_keep_contact_steps":actual_rival,"sorted_neutral_flag_steps":shared_flag_paths,"home_open":g.map.spacious_reach(p.entry,g.map.district_cells[p.seat]).size()})
	var flags:Array=[]
	for f:Dictionary in g.outposts:
		var a:Array=[0,0,0]
		for id:int in f.stocks:
			var s:Dictionary=g.stock[id]
			a[s.kind]+=s.left
		flags.append({"cell":[f.pos.x,f.pos.y],"stock":a})
	return {"rows":rows,"flags":flags,"satellites":g.satellite_fields.size(),"neutral_count":g.outposts.size(),"identity":g.open_identity,"width":g.map.width,"geometry":g.map.mirror_layout_id}
func first_food_tick(g,limit:int=180)->Array:
	var first:Array=[-1,-1,-1,-1,-1,-1]
	# Actual native time progression, ordinary workers left in initial assigned jobs.
	for i:int in limit:
		g.advance_ticks(1)
		for p:Dictionary in g.players:
			if first[p.seat]<0 and p.deposited[0]>0:first[p.seat]=g.ticks
		if first.all(func(v):return v>0):break
	return first
func run():
	var old=setup_model(Base,6)
	var fresh=setup_model(Candidate,6)
	if old==null or fresh==null:
		print("R35_MAP_RESULT ",JSON.stringify({"checks":checks,"failures":failures}))
		quit(1);return
	check(old.roster_enabled() and old.satellite_enabled() and fresh.roster_enabled() and fresh.satellite_enabled(),"real roster/satellite scope")
	var before:=profile(old);var after:=profile(fresh)
	check(before.flags==after.flags and before.satellites==after.satellites and before.width==after.width,"same neutral flag resources and map width")
	for i:int in 6:
		var a:Dictionary=before.rows[i];var b:Dictionary=after.rows[i]
		for key:String in ["seat","team","role","entry","keep","bank","stocks","army","other_stock_locations","wood_steps","iron_steps","ally_keep_contact_steps","enemy_keep_contact_steps","sorted_neutral_flag_steps","home_open"]:
			check(a[key]==b[key],str(i)+" preserve "+key)
		check(b.food_steps[0]>=0 and b.food_steps[0]<a.food_steps[0] and b.food_steps[1]==a.food_steps[1],str(i)+" nearer opening food, unchanged second food")
		check(b.route_width_three==[true,true,true],str(i)+" full width-three reserved routes")
		check(b.first_food_workers_path_steps.max()<a.first_food_workers_path_steps.max(),str(i)+" both initial food workers shorter max path")
		var opposite:Dictionary=after.rows[(i+3)%6]
		check(b.food_steps==opposite.food_steps and b.ally_keep_contact_steps==opposite.ally_keep_contact_steps and b.enemy_keep_contact_steps==opposite.enemy_keep_contact_steps and b.sorted_neutral_flag_steps==opposite.sorted_neutral_flag_steps,str(i)+" opposed same role path access")
	var ticks_before:=first_food_tick(old);var ticks_after:=first_food_tick(fresh)
	for i:int in 6:check(ticks_after[i]>0 and ticks_after[i]<ticks_before[i],str(i)+" real first food deposit faster")
	check(ticks_after.all(func(v):return v==ticks_after[0]),"equal real first food deposit across six seats")
	var blocked=Candidate.new()
	check(not blocked.setup(2,"grand_estates_realm","stronghold","belt","plain",Base.VALLEY_COMPACT_HALL_COMBAT,0,Candidate.OPEN_MODEL_PROFILE,"unsupported"),"2P existing path cannot select candidate")
	check(not blocked.setup(4,"grand_estates_realm","stronghold","belt","plain",Base.VALLEY_COMPACT_HALL_COMBAT,0,Candidate.OPEN_MODEL_PROFILE,"unsupported"),"4P existing path cannot select candidate")
	check(not blocked.setup(6,"grand_estates_realm","stronghold","belt","plain",Base.VALLEY_COMPACT_HALL_COMBAT,0,Base.OPEN_MODEL_PROFILE,Base.OPEN_MODEL_IDS[6]),"old six-player identity cannot load candidate")
	print("R35_MAP_RESULT ",JSON.stringify({"schema":"vc-r35-private-native-food-access/1","candidate_web_playable":false,"active_pck_changed":false,"checks":checks,"failures":failures,"before":before,"after":after,"first_food_deposit_tick_before":ticks_before,"first_food_deposit_tick_after":ticks_after}))
	quit(0 if failures.is_empty() else 1)
