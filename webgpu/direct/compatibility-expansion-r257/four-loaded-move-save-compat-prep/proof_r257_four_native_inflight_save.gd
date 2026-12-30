extends SceneTree
## Future one actual model-only proof, not a physical Web input or view save.
## Ordinary native opening, naturally loaded real home shipment, explicit
## manual waypoint, mid-route existing R106 save/restore, physical deposit.
## No synthetic bank/stock/actor/fog mutation, no save ABI changes.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Codec=preload("res://frontier_r106_four_model_checkpoint.gd")
var failures:Array[String]=[]
var deposits:Array[Dictionary]=[]
var evidence:Dictionary={"schema":"vc-r257-four-native-loaded-waypoint-inflight-save-proof/1","actual_physical_input":false,"actual_view_save_continue":false,"actual_fixture_grants":false,"actual_fixture_actor_positions":false,"actual_fixture_fog":false}
func _initialize():call_deferred("run")
func check(ok:bool,why:String)->bool:
	if not ok:failures.append(why)
	return ok
func finish():
	evidence.pass=failures.is_empty();evidence.failures=failures
	print("R257_FOUR_NATIVE_LOADED_INFLIGHT_SAVE "+JSON.stringify(evidence));quit(0 if failures.is_empty() else 1)
func run():
	var g=Scope.Model.new()
	if not check(g.setup_candidate(),"actual exact four-player native model setup"):finish();return
	g.enable_home_food_handoff(0)
	if not check(Scope.model(g),"exact current four-player native scope"):finish();return
	var id:int=-1;var target:=Vector2i.ZERO
	for i:int in range(360):
		g.advance_ticks(1)
		for worker:int in g.players[0].worker_ids:
			if not g.r257_loaded_worker_eligible(0,worker):continue
			var a:Dictionary=g.people[worker]
			for p:Vector2i in g.map.area(a.pos,6):
				if g.map.distance(p-a.pos)<5 or p==a.goal or p==g._deposit_target(a):continue
				var route:Dictionary=g._r257_current_route(a,p)
				if route.is_empty() or route.cells.size()<5:continue
				id=worker;target=p;break
			if id>=0:break
		if id>=0:break
	if not check(id>=0,"natural actual loaded worker and distinct legal visible waypoint"):finish();return
	var a:Dictionary=g.people[id];var source_cell:Vector2i=a.pos
	var origin:Dictionary={"id":id,"tick":g.ticks,"cargo":a.cargo,"material":a.material,"job":a.job,"target":[target.x,target.y],"from":[source_cell.x,source_cell.y],"bank":g.bank(0)}
	evidence.origin=origin
	if not check(not g.order_move(0,id,target),"ordinary loaded orders still reject") or not check(g.r257_manual_loaded_ground_move(0,id,target),"explicit human loaded move accepted"):finish();return
	if not check(a.mode=="move" and a.phase=="deliver" and a.cargo==origin.cargo and a.material==origin.material and a.job==origin.job and g.bank(0)==origin.bank,"unchanged real cargo and bank at manual acceptance"):finish();return
	for i:int in range(12):
		g.advance_ticks(1)
		if a.pos!=source_cell:break
	if not check(a.pos!=source_cell and a.pos!=target and a.mode=="move" and a.goal==target and a.cargo==origin.cargo and a.job==origin.job,"native mid-leg physical movement before save"):finish();return
	var mid:Dictionary=a.duplicate(true);var tick:int=g.ticks
	var codec=Codec.new();var saved:Dictionary=codec.save_model(g)
	evidence.existing_save_result={"ok":saved.get("ok",false),"error":saved.get("error",""),"bytes":saved.get("text","").to_utf8_buffer().size(),"tick":tick,"sha256":saved.get("text","").sha256_text()}
	if not check(saved.get("ok",false),"existing R106 exact model codec accepts in-flight loaded move"):finish();return
	var restored:Dictionary=Codec.new().restore_model(saved.text)
	if not check(restored.get("ok",false),"existing exact R106 restore"):finish();return
	var resumed=restored.model;var r:Dictionary=resumed.people[id]
	if not check(resumed.ticks==tick and r==mid and resumed.r257_loaded_worker_eligible(0,id),"restored native actor/cargo/job/path/cursor/pace exact, no new fields"):finish();return
	resumed.resource_deposited.connect(func(seat:int,actor:int,kind:int,amount:int,crop:int):deposits.append({"seat":seat,"actor":actor,"kind":kind,"amount":amount,"crop":crop,"tick":resumed.ticks,"cell":[resumed.people[actor].pos.x,resumed.people[actor].pos.y]}))
	var arrived:int=-1
	for step:int in range(240):
		resumed.advance_ticks(1)
		if r.pos==target:arrived=resumed.ticks;break
		if not check(r.cargo==origin.cargo and r.material==origin.material and r.job==origin.job,"resumed actual movement retains original real shipment"):finish();return
	evidence.arrival={"tick":arrived,"cell":[r.pos.x,r.pos.y],"cargo":r.cargo,"mode":r.mode,"phase":r.phase}
	if not check(arrived>tick and r.pos==target and r.cargo==origin.cargo and r.material==origin.material and r.job==origin.job and r.mode=="gather" and r.phase=="deliver","actual requested waypoint then ordinary delivery resumed"):finish();return
	var delivered:Dictionary={}
	for step:int in range(480):
		resumed.advance_ticks(1)
		for row:Dictionary in deposits:
			if row.actor==id and row.tick>arrived:delivered=row;break
		if not delivered.is_empty():break
	evidence.deposit=delivered
	check(not delivered.is_empty() and delivered.seat==0 and delivered.kind==origin.material and delivered.amount==origin.cargo and r.cargo==0,"same retained cargo delivered physically once after restore")
	finish()
