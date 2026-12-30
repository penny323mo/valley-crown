extends SceneTree
## Future external native-only single bounded fixture. Exactly normal bot
## update + native model clock, no fabricated damage/resources/positions.
## Failure to naturally reach a valid recovery opportunity = explicit HOLD.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const SessionCodec=preload("res://frontier_r110_four_native_session.gd")
const MAX_OPENING_TICKS:=1800
const MAX_REPAIR_TICKS:=240
var failures:Array[String]=[]
var evidence:Dictionary={"schema":"vc-r266-native-four-ai-maintenance-proof/1","actual_fixture_grants":false,"actual_fixture_actor_positions":false,"actual_fixture_damage":false,"actual_browser":false}
var repairs:Array=[]
func _initialize():call_deferred("run")
func check(ok:bool,why:String)->bool:
	if not ok:failures.append(why)
	return ok
func finish():
	evidence.pass=failures.is_empty();evidence.failures=failures
	print("R266_NATIVE_MAINTENANCE "+JSON.stringify(evidence));quit(0 if failures.is_empty() else 1)
func run():
	var g=Scope.Model.new()
	if not check(g.setup_candidate(),"native four-person opening"):finish();return
	g.enable_home_food_handoff(0)
	var bot=Scope.AI.new(g,0,1)
	if not check(Scope.controller(g,bot),"exact native current scope"):finish();return
	# Undamaged opening must not yield an invented repair. No direct call
	# to worker orders; exercise normal real decisions in the full match.
	var command:Array=[]
	for i:int in MAX_OPENING_TICKS:
		var n:int=bot.campaign_orders.size()
		bot.update()
		for row:Array in bot.campaign_orders.slice(n):
			if row[2] in ["r266_repair_keep","r266_repair_facility"]:
				command=row.duplicate();break
		if not command.is_empty() or g.winner>=0:break
		g.advance_ticks(1)
	evidence.actual_native_tick=g.ticks
	evidence.actual_command=command
	if not check(not command.is_empty(),"HOLD: no organically damaged peaceful eligible home / paid native repair decision within bounded ordinary match"):finish();return
	var id:int=command[4];var seat:int=command[1]
	var kind:String="keep" if command[2]=="r266_repair_keep" else "facility"
	var target:int=command[3];var a:Dictionary=g.people[id]
	var offer:Dictionary=g._repair_target(seat,kind,target)
	if not check(seat!=0 and a.seat==seat and a.mode=="repair" and a.cargo==0 and not offer.is_empty() and a.repair_order.kind==kind and a.repair_order.target==target and g._visible(seat,a.goal),"actual selected AI worker and visible native contact on damaged owned target"):finish();return
	var hp_before:float=offer.data.hp
	evidence.accepted={"seat":seat,"worker":id,"kind":kind,"target":target,"tick":g.ticks,"hp":hp_before,"max_hp":offer.max_hp,"bank":g.bank(seat),"worker_native_order":a.repair_order.duplicate(true),"goal":[a.goal.x,a.goal.y]}
	# Existing actual combined model/AI schema must retain the original
	# accepted in-progress repair and command, not reconstruct a new one.
	var saved:Dictionary=SessionCodec.new().save_session(g,bot,1)
	evidence.actual_save={"ok":saved.get("ok",false),"error":saved.get("error",""),"sha256":saved.get("text","").sha256_text(),"bytes":saved.get("text","").to_utf8_buffer().size()}
	if not check(saved.get("ok",false),"existing native R110 exact session save accepts actual repair"):finish();return
	var restored:Dictionary=SessionCodec.new().restore_session(saved.text)
	if not check(restored.get("ok",false),"existing native R110 actual restore"):finish();return
	var resumed=restored.model;var resumed_bot=restored.bot
	if not check(resumed.ticks==g.ticks and resumed.people[id]==a and command in resumed_bot.campaign_orders,"restored exact worker route/job/cargo and original AI command"):finish();return
	resumed.building_repaired.connect(func(owner:int,worker:int,k:String,t:int,amount:float,wood_cost:int):
		if worker!=id:return
		var data:Dictionary=resumed.players[owner] if k=="keep" else resumed.sites[t]
		repairs.append({"owner":owner,"worker":worker,"kind":k,"target":t,"amount":amount,"fee":wood_cost,"tick":resumed.ticks,"hp_after":data.hp,"bank_after":resumed.bank(owner),"real_contact":[resumed.people[worker].pos.x,resumed.people[worker].pos.y]})
	)
	for i:int in MAX_REPAIR_TICKS:
		resumed_bot.update()
		resumed.advance_ticks(1)
		if not repairs.is_empty() or resumed.winner>=0:break
	evidence.actual_paid_repairs=repairs
	if not check(not repairs.is_empty(),"HOLD: original accepted native repair did not physically reach a paid service interval before bound"):finish();return
	var r:Dictionary=repairs[0]
	check(r.owner==seat and r.worker==id and r.kind==kind and r.target==target and r.amount>0. and r.amount<=resumed.REPAIR_HP and r.fee==ceili(float(r.amount)/resumed.REPAIR_HP_PER_WOOD) and r.hp_after>0. and r.hp_after<=float(offer.max_hp),"same real native post-payment heal signal and original target, no free repair")
	finish()
