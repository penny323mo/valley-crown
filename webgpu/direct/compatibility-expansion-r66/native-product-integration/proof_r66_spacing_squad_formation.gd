extends SceneTree
## Supplied scenario for later Godot run. Fixture soldiers use actual native
## spawn definitions for squad scale; this is NOT paid production QA.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Formation=preload("res://frontier_r66_spacing_squad_formation.gd")
var errors:Array[String]=[]
var result:Dictionary={"scope":"R66 exact live 4P squad dispatch and native fixed-tick arrival; fixture military spawned for scale, no browser/paid production claim","pass":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:errors.append(label);printerr("FAIL ",label)
	return ok
func finish():
	result["errors"]=errors;result["pass"]=errors.is_empty()
	print("R66_SQUAD_FORMATION_PROOF ",JSON.stringify(result))
	quit(0 if errors.is_empty() else 1)
func _orders(g,ids:Array)->Dictionary:
	var q:Dictionary={}
	for id:int in ids:
		var a:Dictionary=g.people[id]
		q[id]=[a.mode,a.goal,a.path.duplicate(),a.cursor,a.cargo,a.job]
	return q
func run():
	var v=Scene.instantiate()
	root.add_child(v);await process_frame
	if not check(v.start_lab(4,true),"actual R51 scene starts"):finish();return
	v.set_process(false)
	if not check(Scope.active_view(v),"exact R50 model/live controller"):finish();return
	var g=v.sim
	var entry:Vector2i=g.players[0].entry
	var occupied:Dictionary={}
	for a:Dictionary in g.people.values():
		if a.hp>0.0:occupied[a.pos]=true
	var starts:Array[Vector2i]=[]
	for p:Vector2i in g.map.area(entry,10):
		if g._visible(0,p) and g._free(p) and not occupied.has(p):starts.append(p)
	if not check(starts.size()>=12,"twelve distinct currently visible fixture cells"):finish();return
	var ids:Array[int]=[]
	for i:int in 12:
		var kind:String=["spear","horse","bow"][i%3]
		var id:int=g._spawn(0,kind,starts[i])
		g.players[0].troop_ids.append(id)
		ids.append(id)
	v.refresh(0.)
	var before:Dictionary=_orders(g,ids)
	var bank:Array=g.bank(0)
	var anchor=Vector2i.ZERO
	var chosen:Dictionary={}
	# Bounded read-only choice over actual native visible empty ground.
	var attempts:=0
	for p:Vector2i in g.map.area(entry,16):
		if g.map.distance(p-entry)<5 or not v.visible_now(p) or not g._visible(0,p) or not g._free(p):continue
		attempts+=1
		var q:=Formation.plan(g,0,ids,p,v.visible_now)
		if q.get("orders",[]).size()==ids.size():
			anchor=p;chosen=q;break
		if attempts>=32:break
	if not check(not chosen.is_empty(),"complete twelve-slot formation on real Timber map"):finish();return
	check(_orders(g,ids)==before and g.bank(0)==bank,"planning is read-only")
	var seen:Dictionary={}
	var rank_depth:Dictionary={0:[],1:[],2:[]}
	for row:Dictionary in chosen.orders:
		check(not seen.has(row.goal),"distinct arrival goal per actor")
		seen[row.goal]=true
		var start:Vector2i=g.people[row.id].pos
		for cell:Vector2i in row.cells:
			check(g._free(cell) and v.visible_now(cell) and g._visible(0,cell),"actual known walkable route cell")
			check(g.map.distance(cell-start)==1,"adjacent native route cell")
			start=cell
		check(start==row.goal,"route ends at assigned goal")
		var delta:Vector2=g.map.world_position(row.goal,1.0)-g.map.world_position(anchor,1.0)
		rank_depth[{"spear":0,"horse":1,"bow":2}[row.kind]].append(delta.dot(chosen.heading))
	var means:Array=[]
	for band:int in 3:
		var sum_depth:=0.0
		for n:float in rank_depth[band]:sum_depth+=n
		means.append(sum_depth/rank_depth[band].size())
	check(means[0]>means[1] and means[1]>means[2],"spear front, horse middle, bows rear measured from assigned ground slots")
	# A current occupied anchor must refuse the whole formation, not move a
	# subset; preserve an already-active actual native move.
	var worker:int=g.players[0].worker_ids[0]
	var blocked:Vector2i=g.people[worker].pos
	check(g.order_move(0,ids[0],chosen.orders[0].goal),"native previous move installed")
	var prior_moves:=_orders(g,ids)
	var refuse:=Formation.issue(g,0,ids,blocked,v.visible_now)
	check(refuse.get("reason","") in ["occupied_anchor","blocked_anchor"] and refuse.get("ordered",[]).is_empty() and _orders(g,ids)==prior_moves,"atomic occupied formation refusal")
	var foreign:int=g.players[1].troop_ids[0]
	var enemy_before:Dictionary=_orders(g,[foreign])
	check(Formation.issue(g,0,[ids[0],foreign],anchor,v.visible_now).is_empty(),"foreign unit rejected by native actor ownership")
	check(_orders(g,[foreign])==enemy_before,"foreign order unchanged")
	# Real live view ground command path; selection fixture set explicitly,
	# so do not claim that drag/tap hardware itself was tested by this proof.
	v.selected_group.assign(ids);v.selected=ids[0]
	if not check(v.group_move(anchor),"exact native live ground group dispatch"):finish();return
	var ordered:=0;var goals:Dictionary={}
	for id:int in ids:
		var a:Dictionary=g.people[id]
		if a.mode=="move" and a.has("march") and a.has("march_speed"):
			ordered+=1;goals[id]=a.goal
	check(ordered==12,"all twelve received native paced moves")
	check(g.bank(0)==bank,"no resource/economy mutation from movement")
	for i:int in 180:
		g.advance_ticks(1)
		if ids.all(func(id):return g.people[id].pos==goals.get(id) and g.people[id].mode=="idle"):break
	var arrived:=0
	for id:int in ids:
		if g.people[id].pos==goals.get(id) and g.people[id].mode=="idle":arrived+=1
	check(arrived==12,"all twelve reached assigned positions under native simulation")
	result.merge({"fixture_units":ids.size(),"anchor":str(anchor),"rank_depth_means":means,"ordered":ordered,"arrived":arrived,"distinct_goals":seen.size(),"native_tick":g.ticks,"paid_production_tested":false,"physical_phone_tested":false})
	finish()
