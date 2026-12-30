from pathlib import Path
import hashlib,json,sys
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/workspace/scratch/539b1a9434de/vc-r80-actual-paid-tech-proof/project')
out=Path(__file__).resolve().parent
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
pins={'proof_r76_paid_military_research.gd':'ceb672e2c5c11b357a3ae99bedc08648b7f0e0e2b5085d3540d4440254e65f3a','frontier_team_match.gd':'18b060960b238c6b30c3be3dbd8e2f663dbf620b7ecdfb97ff8148fb99a12874','frontier_r49_timber_native_traffic_candidate.gd':'5aacb7eb49b4c88c3bd7bebbbb5756077e69ecdf18eda968d533d50c706faa50','frontier_r50_timber_reserved_contacts_candidate.gd':'7544981dbd067a9b39ee2c18a3f76d7a82ff0f2c074abc20c189e369d92c6754'}
for f,h in pins.items():assert sha(base/f)==h,(f,'exact held fixture input mismatch')
p=base/'proof_r76_paid_military_research.gd';s=p.read_text()
marker='func run():\n'
assert s.count(marker)==1
helper=r'''# R81 distinct fixture-only controlled crop episode. Do not mutate the model,
# crop counters, stock sentinel, actor position/cargo/phase or authored fees.
# Real opening gather traffic is deliberately parked by actual legal orders
# to isolate the guild/technology proof from unrelated congestion.
func _cell(p:Vector2i)->Array:return [p.x,p.y]
func _actor_sample(g,id:int)->Dictionary:
	if not g.people.has(id):return {"id":id,"missing":true}
	var a:Dictionary=g.people[id]
	return {"id":id,"tick":g.ticks,"kind":a.kind,"hp":a.hp,"mode":a.mode,"phase":a.phase,"job":a.job,"pos":_cell(a.pos),"goal":_cell(a.goal),"cursor":a.cursor,"path_steps":a.path.size(),"cargo":a.cargo,"material":a.material,"work":a.work,"crop_origin":a.get("crop_origin",-1)}
func _crop_route_cells(g,farm:int,worker:int)->Dictionary:
	var entry:Vector2i=g.players[0].entry
	var s:Dictionary=g.sites[farm]
	var protect:Dictionary={entry:true}
	var contacts:Array=g.site_contact("farm",s.pos).filter(func(c):return g._visible(0,c) and g._free(c))
	if contacts.is_empty():return {}
	var a:Dictionary=g.people[worker]
	if a.pos not in contacts:return {}
	# Native BFS for dynamic farm has no home-stock tie override. Reserve
	# each potential native legal contact/access path, not an invented tile.
	protect[a.pos]=true
	var route:Dictionary=g._search(a.pos,[entry])
	if route.is_empty():return {}
	for c:Vector2i in route.cells:protect[c]=true
	for p:Vector2i in contacts:
		protect[p]=true
		var one:Dictionary=g._search(entry,[p])
		if one.is_empty():continue
		for c:Vector2i in one.cells:protect[c]=true
		var home:Dictionary=g._search(p,[entry])
		if home.is_empty():continue
		for c:Vector2i in home.cells:protect[c]=true
	return protect
func _parking_goal(g,a:Dictionary,protect:Dictionary)->Dictionary:
	# Prefer stopping a genuine currently unloaded home worker at its
	# current unprotected cell via normal order_move. If on the crop lane,
	# choose bounded visible legal parking using the exact native BFS.
	var own:Dictionary=g._owned_traffic_cells(a)
	var candidates:Array=g.map.area(a.pos,9)
	candidates.sort_custom(func(x:Vector2i,y:Vector2i):
		var dx:int=g.map.distance(x-a.pos);var dy:int=g.map.distance(y-a.pos)
		return dx<dy if dx!=dy else (x.x<y.x if x.x!=y.x else x.y<y.y))
	var inspected:=0
	for pos:Vector2i in candidates:
		if protect.has(pos) or own.has(pos) or not g._visible(0,pos) or not g._free(pos):continue
		var r:Dictionary=g._search(a.pos,[pos])
		inspected+=1
		if not r.is_empty() and r.goal==pos and r.cells.size()<=26 and r.cells.all(func(c):return g._visible(0,c) and not own.has(c)):
			return {"goal":pos,"path_steps":r.cells.size(),"inspected":inspected}
		if inspected>=32:break
	return {}
func _park_other_workers_and_troops(g,worker:int,protect:Dictionary)->bool:
	var parked:Array=[]
	evidence["controlled_crop_parking"]=parked
	var ids:Array=g.players[0].worker_ids+g.players[0].troop_ids
	ids.sort()
	var pending:Array=ids.filter(func(id):return id!=worker and g.people.has(id) and g.people[id].hp>0.)
	# Move unloaded blockers first; waiting on a loaded worker before moving
	# an idle troop could recreate the very common-entry hold under diagnosis.
	var total_wait:=0
	while not pending.is_empty():
		var eligible:Array=pending.filter(func(id):return g.people[id].hp>0. and g.people[id].cargo==0 and g.people[id].mode!="build")
		if eligible.is_empty():
			if total_wait>=240:
				evidence["controlled_crop_loaded_hold"]=pending.map(func(id):return _actor_sample(g,id))
				return false
			g.advance_ticks(1)
			total_wait+=1
			continue
		var id:int=eligible[0]
		pending.erase(id)
		var a:Dictionary=g.people[id]
		var row:Dictionary={"before":_actor_sample(g,id),"actual_total_cargo_wait_ticks":total_wait}
		parked.append(row)
		if a.mode=="idle" and not protect.has(a.pos):
			row["already_idle_outside_lane"]=true
			continue
		var choice:Dictionary=_parking_goal(g,a,protect)
		if choice.is_empty():
			row["hold"]="no actual visible unoccupied parking route"
			return false
		var goal:Vector2i=choice.goal
		row["requested_goal"]=_cell(goal)
		row["native_preview_steps"]=choice.path_steps
		if not g.order_move(0,id,goal):
			row["hold"]="native legal move rejected"
			return false
		var t:=0
		while t<160 and (a.pos!=goal or a.mode!="idle"):
			g.advance_ticks(1)
			t+=1
		row["actual_move_ticks"]=t
		row["after"]=_actor_sample(g,id)
		if a.pos!=goal or a.mode!="idle":
			row["hold"]="native movement did not reach legal parking"
			return false
	# Assert actual end state, not merely accepted order. No own idle blocker
	# may remain on the native farm-to-entry access cells.
	for id:int in ids:
		if id==worker or not g.people.has(id) or g.people[id].hp<=0.:continue
		var a:Dictionary=g.people[id]
		if a.mode!="idle" or a.cargo>0 or protect.has(a.pos):
			evidence["controlled_crop_parking_hold"]=_actor_sample(g,id)
			return false
	return true
func _crop_diag(g,worker:int,crop:int,label:String)->Dictionary:
	var stock:Dictionary=g.stock[crop]
	var row:Dictionary={"label":label,"actor":_actor_sample(g,worker),"crop_produced":stock.produced,"crop_left_sentinel":stock.left,"crop_delivered":g.players[0].crop_delivered,"food_bank":g.bank(0)[0]}
	var traffic:Array=[]
	for event:Dictionary in g.traffic_events:
		if event.id==worker and event.event in ["blocked","hold","replan_step_blocked","request_idle_worker_yield","reciprocal_pocket"]:
			traffic.append(event)
			if traffic.size()>12:traffic.pop_front()
	row["actual_farmer_traffic"]=traffic
	return row
func _prove_actual_crop(g,farm:int)->bool:
	var site:Dictionary=g.sites[farm]
	var worker:int=site.builder
	var crop:int=site.crop
	evidence["controlled_crop_fixture"]={"fixture_only":true,"farmer":worker,"farm":farm,"crop":crop,"required":g.GUILD_FOOD_REQUIRED,"route_scope":"one actual paid-farm builder; other own actors parked by legal moves","not_concurrent_traffic_claim":true}
	if not g.people.has(worker) or g.people[worker].hp<=0. or g.people[worker].kind!="worker" or g.people[worker].cargo!=0 or g.people[worker].mode!="idle":
		evidence["controlled_crop_builder_hold"]=_actor_sample(g,worker)
		return false
	var protect:=_crop_route_cells(g,farm,worker)
	evidence["controlled_crop_fixture"]["protected_native_access_cells"]=protect.size()
	if protect.is_empty():return false
	if not _park_other_workers_and_troops(g,worker,protect):return false
	var builder:Dictionary=g.people[worker]
	var exit_cell:Vector2i=site.exit
	if builder.pos!=exit_cell or builder.mode!="idle":
		# A genuine traffic yield while parking may have moved the idle
		# builder. Re-enter the real free owned contact by legal native order.
		var restore:Dictionary={"before":_actor_sample(g,worker),"actual_contact":_cell(exit_cell)}
		evidence["controlled_crop_builder_rejoin"]=restore
		if not g._visible(0,exit_cell) or not g._free(exit_cell) or not g.order_move(0,worker,exit_cell):return false
		var ticks:=0
		while ticks<160 and (builder.pos!=exit_cell or builder.mode!="idle"):
			g.advance_ticks(1);ticks+=1
		restore["actual_ticks"]=ticks;restore["after"]=_actor_sample(g,worker)
		if builder.pos!=exit_cell or builder.mode!="idle":return false
	# Real farm builder is already on an actual accepted construction
	# contact. No speculative second farmer or arbitrary contact competition.
	var before_delivered:int=g.players[0].crop_delivered
	var before_produced:int=g.stock[crop].produced
	if before_delivered>=g.GUILD_FOOD_REQUIRED:return false
	var deposits:Array=[]
	g.resource_deposited.connect(func(seat:int,id:int,kind:int,amount:int,origin:int):
		if seat==0 and id==worker and kind==0 and origin==crop:
			deposits.append({"tick":g.ticks,"actor":id,"actual_crop_origin":origin,"amount":amount,"delivered_counter":g.players[0].crop_delivered}))
	evidence["actual_crop_deposits"]=deposits
	var trace:Array=[]
	evidence["actual_crop_trace"]=trace
	g.traffic_trace_enabled=true
	if not g.gather(0,worker,crop):
		trace.append(_crop_diag(g,worker,crop,"native_gather_rejected"))
		return false
	trace.append(_crop_diag(g,worker,crop,"native_gather_accepted"))
	for tick:int in 1000:
		if g.players[0].crop_delivered>=g.GUILD_FOOD_REQUIRED:break
		g.advance_ticks(1)
		if tick%40==39:trace.append(_crop_diag(g,worker,crop,"sample"))
	trace.append(_crop_diag(g,worker,crop,"terminal"))
	var actual_sum:=0
	for d:Dictionary in deposits:actual_sum+=int(d.amount)
	var delivered_delta:int=g.players[0].crop_delivered-before_delivered
	var produced_delta:int=g.stock[crop].produced-before_produced
	evidence["actual_crop_conservation"]={"produced_delta":produced_delta,"delivered_delta":delivered_delta,"same_farmer_same_crop_deposit_signal_sum":actual_sum,"actual_crop_counter":g.players[0].crop_delivered}
	# Genuine physical harvest + normal deposited event lineage must match
	# the native counter; no fixture granting the AgeIII crop requirement.
	return g.players[0].crop_delivered>=g.GUILD_FOOD_REQUIRED and actual_sum==delivered_delta and actual_sum>=g.GUILD_FOOD_REQUIRED-before_delivered and produced_delta>=actual_sum

'''
s=s.replace(marker,helper+marker,1)
a=s.index('\tvar farm:=build_paid(g,"farm")');b=s.index('\tbefore=g.bank(0)\n\tif not check(g.begin_guild',a)
s=s[:a]+'''	# Previously accepted two arbitrary farmer orders while paid recruits
	# might still spawn and all opening labor competed for one native entry.
	# Settle existing actual recruitment; do not clear/modify queue data.
	var wait_queue:=0
	while not g.sites[barracks].queue.is_empty() and wait_queue<600:
		g.advance_ticks(1)
		wait_queue+=1
	evidence["paid_existing_queue_settle_ticks"]=wait_queue
	if not check(g.sites[barracks].queue.is_empty(),"actual prior paid recruitment queue settled"):finish();return
	var farm:=build_paid(g,"farm")
	if not check(farm>=0,"actual paid finished farm for AgeIII"):finish();return
	if not check(_prove_actual_crop(g,farm),"actual harvested and deposited crop unlock, controlled native lane"):finish();return
'''+s[b:]
(out/p.name).write_text(s)
receipt={'schema':'vc-r81-paid-tech-crop-fixture-source/1','inputs':{f:{'sha256':v,'bytes':(base/f).stat().st_size} for f,v in pins.items()},'output':{'file':p.name,'sha256':sha(out/p.name),'bytes':(out/p.name).stat().st_size},'held_r80_native_log_sha256':'5b42452dcacbaaf30e6926b6cbe3c22ace5f9f289b8386a0cbea723c62fad001','production_model_unchanged':True,'fixture_only_legal_owned_moves_actual_crop_deposit_lineage':True,'actual_previous_crop_hold_root_cause_not_yet_proven':True,'native_runtime':False,'export':False,'push':False,'deployment':False}
(out/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(receipt['output'])
