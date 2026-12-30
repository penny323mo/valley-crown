extends SceneTree
## Future native model-only proof. No browser/physical input claim, no fixture
## cargo/stock/bank/fog injection. One naturally loaded initial worker.
const Entry=preload("res://frontier_r47_duel_private.gd")
const Scope=preload("res://frontier_r47_duel_scope.gd")
var failures:Array[String]=[]
var observed:Array[Dictionary]=[]
var evidence:Dictionary={"schema":"vc-r242-native-loaded-waypoint-delivery/1","actual_physical_input":false,"actual_fixture_grants":false,"actual_fixture_actor_position":false,"actual_fixture_fog":false}
func _initialize():call_deferred("run")
func check(ok:bool,why:String)->bool:
	if not ok:failures.append(why)
	return ok
func finish():
	evidence.pass=failures.is_empty();evidence.failures=failures
	print("R242_NATIVE_LOADED_WAYPOINT "+JSON.stringify(evidence));quit(0 if failures.is_empty() else 1)
func run():
	var opened:Dictionary=Entry.start(Scope.PRESET,2,6)
	if not check(opened.get("ok",false),"actual duel model opening"):finish();return
	var g=opened.model
	g.resource_deposited.connect(func(seat:int,id:int,kind:int,amount:int,crop:int):observed.append({"seat":seat,"id":id,"kind":kind,"amount":amount,"crop":crop,"tick":g.ticks,"cell":[g.people[id].pos.x,g.people[id].pos.y]}))
	var actor_id:int=-1
	var target:=Vector2i.ZERO
	for step:int in range(360):
		g.advance_ticks(1)
		for id:int in g.players[0].worker_ids:
			if not g.r242_loaded_worker_eligible(0,id):continue
			var a:Dictionary=g.people[id]
			for p:Vector2i in g.map.area(a.pos,6):
				if g.map.distance(p-a.pos)<4 or p==a.goal or p==g._deposit_target(a) or not g._visible(0,p) or not g._free(p):continue
				if g._repair_path(0,a.pos,[p]).is_empty():continue
				actor_id=id;target=p;break
			if actor_id>=0:break
		if actor_id>=0:break
	if not check(actor_id>=0,"natural actual ordinary loaded initial worker and visible distinct path"):finish();return
	var a:Dictionary=g.people[actor_id]
	var original:Dictionary={"id":actor_id,"cargo":a.cargo,"material":a.material,"job":a.job,"tick":g.ticks,"cell":[a.pos.x,a.pos.y],"target":[target.x,target.y],"origin_crop":a.get("crop_origin",-1),"origin_woodlot":a.get("woodlot_origin",-1),"origin_satellite":a.get("satellite_origin",-1)}
	evidence.original=original
	var before_bank:Array=g.bank(0)
	if not check(not g.order_move(0,actor_id,target),"ordinary loaded move still rejects") or not check(g.r242_manual_loaded_ground_move(0,actor_id,target),"explicit current human manual move accepted"):finish();return
	if not check(g.bank(0)==before_bank and a.mode=="move" and a.cargo==original.cargo and a.material==original.material and a.job==original.job and a.goal==target,"manual command preserves real cargo/origin and bank immediately"):finish();return
	var arrival_tick:int=-1
	for step:int in range(240):
		g.advance_ticks(1)
		if a.pos==target:arrival_tick=g.ticks;break
		if not check(a.cargo==original.cargo and a.material==original.material and a.job==original.job,"cargo remains through actual movement leg"):finish();return
	if not check(arrival_tick>=0 and a.cargo==original.cargo and a.material==original.material and a.job==original.job and a.mode=="gather" and a.phase=="deliver","real waypoint arrival then original gather-delivery resumes"):finish();return
	evidence.arrival={"tick":arrival_tick,"cell":[a.pos.x,a.pos.y],"cargo":a.cargo,"mode":a.mode,"phase":a.phase}
	var deposit:Dictionary={}
	for step:int in range(480):
		g.advance_ticks(1)
		for row:Dictionary in observed:
			if row.id==actor_id and row.tick>arrival_tick:deposit=row;break
		if not deposit.is_empty():break
	evidence.deposit=deposit
	check(not deposit.is_empty() and deposit.seat==0 and deposit.kind==original.material and deposit.amount==original.cargo and a.cargo==0,"same original physical shipment actually deposits once")
	finish()
