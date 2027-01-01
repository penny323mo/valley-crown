extends RefCounted
## Local skirmish orders for non-human seats. Uses the same payment, pathing,
## visibility and capture APIs as the player. Does not own the match clock.
const MatchState = preload("res://frontier_team_match.gd")
const DECISION_TICKS := 13
const SCOUT_MEMORY_TICKS := 100
const CAVALRY_COMMISSION_TICKS := 450

var match_state
var human_seat: int
var plans: Array = []
var next_tick: int
var observed_orders: Array = []

func _init(state, human: int = 0, seed_value: int = 1):
	match_state = state
	human_seat = human
	next_tick = state.ticks + 1
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	for p in state.players:
		plans.append({"target": -1, "blocked": {}, "tie": rng.randi_range(0, 499), "cavalry_commission_until": -1})

func update() -> void:
	if match_state.winner >= 0 or match_state.ticks < next_tick:
		return
	next_tick = match_state.ticks + DECISION_TICKS
	# Rotate first bot between decisions so seat number is not always the first
	# to claim a contested objective.
	var count: int = match_state.players.size()
	var first := posmod(match_state.ticks, count) if count > 0 else 0
	for i in count:
		var seat := posmod(first + i, count)
		if seat == human_seat or match_state.players[seat].hp <= 0.0:
			continue
		_play(seat)

func _record(seat: int, command: String, target: int) -> void:
	if observed_orders.size() >= 512:
		observed_orders.pop_front()
	observed_orders.append([match_state.ticks, seat, command, target])

func _play(seat: int) -> void:
	var player: Dictionary = match_state.players[seat]
	_economy(seat, player)
	var plan: Dictionary = plans[seat]
	var army: Array = []
	for id in player.troop_ids:
		var troop: Dictionary = match_state.people[id]
		if troop.hp > 0.0:
			army.append(troop)
	if army.is_empty():
		return
	var objective := _objective(seat, plan, army[0].pos)
	plan.target = objective
	if objective < 0:
		_guard(seat, army)
		return
	var point: Dictionary = match_state.outposts[objective]
	if match_state.claim(seat, objective):
		_record(seat, "claim", objective)
		return
	for troop in army:
		if troop.mode == "attack":
			continue
		var threat := _enemy_near(seat, troop, troop.pos, 9)
		if threat >= 0 and match_state.attack(seat, troop.id, "unit", threat):
			_record(seat, "attack_unit", threat)
			continue
		if point.owner >= 0 and not match_state.allied(seat, point.owner) and match_state._visible(seat, point.pos) and match_state.attack(seat, troop.id, "outpost", objective):
			_record(seat, "attack_outpost", objective)
			continue
		if match_state.map.distance(troop.pos - point.pos) <= 3 or (troop.mode == "move" and troop.goal == point.pos):
			continue
		if match_state.order_move(seat, troop.id, point.pos):
			_record(seat, "march", objective)
		else:
			plan.blocked[objective] = match_state.ticks + SCOUT_MEMORY_TICKS

func _objective(seat: int, plan: Dictionary, origin: Vector2i) -> int:
	var chosen := -1
	var score := INF
	var team: int = match_state.players[seat].team
	var report: Array = match_state.team_report.landmarks
	for j in match_state.outposts.size():
		var node: Dictionary = match_state.outposts[j]
		var snapshot: Dictionary = report[j]
		if node.owner >= 0 and match_state.allied(seat, node.owner):
			continue
		if plan.blocked.get(j, 0) > match_state.ticks:
			continue
		var overlap := 0
		for i in plans.size():
			if i != seat and i != human_seat and match_state.allied(seat, i) and plans[i].target == j:
				overlap += 1
		var rival_cost: int = snapshot.earliest_by_team[1 - team]
		var own_cost: int = snapshot.earliest_by_team[team]
		var rank: float = float(snapshot.steps_by_seat[seat]) * 0.45
		rank += float(match_state.map.distance(origin - node.pos)) * 0.55
		rank += float(clampi(own_cost - rival_cost, -14, 14)) * 0.25
		rank += 22.0 * overlap
		if plan.target == j:
			rank -= 6.0
		rank += float(posmod(plan.tie + j * 137, 500)) / 1000.0
		if rank < score:
			score = rank
			chosen = j
	return chosen

func _enemy_near(seat: int, troop: Dictionary, point: Vector2i, radius: int) -> int:
	var choice := -1
	var score := INF
	for enemy: Dictionary in match_state.r435_exposed_people():
		if enemy.hp <= 0.0 or match_state.players[enemy.seat].hp <= 0.0 or match_state.allied(seat, enemy.seat):
			continue
		var distance: int = match_state.map.distance(enemy.pos - point)
		if distance > radius or not match_state._visible(seat, enemy.pos):
			continue
		var rank := float(distance)
		if enemy.kind == "worker":
			rank += 3.0
		elif MatchState.COUNTER.get(troop.kind,"") == enemy.kind or (troop.kind=="horse" and enemy.kind=="siege_crew"):
			rank -= 2.0
		if rank < score:
			score = rank
			choice = enemy.id
	return choice

func _guard(seat: int, army: Array) -> void:
	# Hold at the latest owned objective; if none exists, fall back to home.
	var point: Vector2i = match_state.players[seat].entry
	for node: Dictionary in match_state.outposts:
		if node.owner == seat:
			point = node.pos
	for troop in army:
		if troop.mode == "attack":
			continue
		var threat := _enemy_near(seat, troop, point, 10)
		if threat >= 0 and match_state.attack(seat, troop.id, "unit", threat):
			_record(seat, "attack_unit", threat)
		elif troop.mode != "move" and match_state.map.distance(troop.pos - point) > 5:
			if match_state.order_move(seat, troop.id, point):
				_record(seat, "guard", -1)

# Count only contacts this side can actually see. No opponent economy,
# hidden units, order targets, or last-known state grant information.
func _visible_force(seat: int) -> Dictionary:
	var counts := {"spear":0,"bow":0,"horse":0}
	for unit: Dictionary in match_state.r435_exposed_people():
		if not counts.has(unit.kind) or unit.hp <= 0.0 or match_state.allied(seat,unit.seat):
			continue
		if match_state.players[unit.seat].hp <= 0.0:continue
		if match_state._visible(seat,unit.pos):
			counts[unit.kind] += 1
	return counts

func _current_force(seat: int, player: Dictionary) -> Dictionary:
	var counts := {"spear":0,"bow":0,"horse":0}
	for id in player.troop_ids:
		var unit: Dictionary = match_state.people[id]
		if unit.hp > 0.0 and counts.has(unit.kind): counts[unit.kind] += 1
	return counts

func _try_facility(seat: int, player: Dictionary, building: String) -> int:
	for pad in match_state.map.seats[seat].yards.size():
		for id in player.worker_ids:
			if match_state.build(seat,id,building,pad):
				_record(seat,"build",pad)
				return match_state.sites.size()-1
	return -1

func _try_recruit(seat: int, player: Dictionary, facility: int, kind: String) -> bool:
	if facility < 0: return false
	var site: Dictionary = match_state.sites[facility]
	if not site.done or not site.queue.is_empty():return false
	var price: Array = MatchState.UNIT[kind].cost
	if player.bank[0] < price[0]+15 or player.bank[1] < price[1]+25 or player.bank[2] < price[2]:return false
	if not match_state.train(seat,facility,kind):return false
	_record(seat,"train",facility)
	return true

# Midgame counter investment: three visible enemy archers are needed to justify
# a stable; one visible scout or enemies behind fog never trigger the build.
# Bank must cover the stable, first cavalry and one ordinary flag claim.
func _cavalry_response(seat:int,player:Dictionary,stable:int,their:Dictionary,ours:Dictionary)->bool:
	var plan:Dictionary=plans[seat]
	var bows:int=their.bow
	if stable<0 and bows>=3 and bows>their.spear and ours.horse*2<bows:
		var price:Array=MatchState.UNIT.horse.cost
		var roof:Array=MatchState.BUILD.stable.cost
		for i in 3:
			if player.bank[i]<price[i]+roof[i]+MatchState.CLAIM_PRICE[i]:return false
		stable=_try_facility(seat,player,"stable")
		if stable>=0:
			plan.cavalry_commission_until=match_state.ticks+CAVALRY_COMMISSION_TICKS
			return true # This decision has already paid for a building.
	elif stable>=0:
		var site:Dictionary=match_state.sites[stable]
		if not site.done:
			var builder:Dictionary=match_state.people.get(site.builder,{})
			if builder.is_empty() or builder.hp<=0.0 or builder.mode!="build" or builder.job!=stable:
				plan.cavalry_commission_until=-1
			return false
		if (plan.cavalry_commission_until>match_state.ticks or (bows>=3 and bows>their.spear and ours.horse*2<bows)) and _try_recruit(seat,player,stable,"horse"):
			plan.cavalry_commission_until=-1
			return true # One paid queue per decision, as before.
	return false

func _try_infantry(seat:int,player:Dictionary,site:int,kind:String,reserve_horse:bool)->bool:
	# The finite commission is not a second price: spend only the infantry
	# cost, and allow it even during construction if the first horse stays funded.
	if reserve_horse:
		var horse:Array=MatchState.UNIT.horse.cost
		var infantry:Array=MatchState.UNIT[kind].cost
		for i in 3:
			if player.bank[i]<horse[i]+infantry[i]+MatchState.CLAIM_PRICE[i]:return false
	return _try_recruit(seat,player,site,kind)

# Recover owned, paid work using the same route and payment rules as players.
# Prefer idle workers, then reassign an empty-handed gatherer if all are busy.
func _resume_facility(seat:int,player:Dictionary,facility:int)->void:
	if facility<0:return
	var site:Dictionary=match_state.sites[facility]
	if site.done:return
	var builder:Dictionary=match_state.people.get(site.builder,{})
	if not builder.is_empty() and builder.hp>0.0 and builder.mode=="build" and builder.job==facility:return
	if site.kind=="stable":
		plans[seat].cavalry_commission_until=-1
	for mode in ["idle","gather"]:
		for id in player.worker_ids:
			var worker:Dictionary=match_state.people[id]
			if worker.hp<=0.0 or worker.mode!=mode or worker.cargo>0:continue
			if match_state.resume_construction(seat,id,facility):
				_record(seat,"resume",facility)
				return

func _economy(seat: int, player: Dictionary) -> void:
	var barracks := -1
	var stable := -1
	for i in match_state.sites.size():
		var site: Dictionary = match_state.sites[i]
		if site.owner != seat:continue
		if match_state.production_hall_combat_enabled() and site.kind in ["barracks","stable"] and site.get("hp",0.0)<=0.0:continue
		if barracks < 0 and site.kind == "barracks":barracks=i
		if stable < 0 and site.kind == "stable":stable=i
	_resume_facility(seat,player,barracks)
	_resume_facility(seat,player,stable)
	if barracks < 0 and player.bank[1] >= 70:
		barracks = _try_facility(seat,player,"barracks")
	if barracks >= 0 and match_state.sites[barracks].done and match_state.sites[barracks].queue.is_empty():
		var default_kind := "spear" if player.troop_ids.size() % 2 == 0 else "bow"
		var preference := default_kind
		var their := _visible_force(seat)
		# Preserve the established blind opening. Visible opposing forces
		# can justify a normal paid counter or a later stable investment.
		var ours := _current_force(seat,player)
		var spent:=_cavalry_response(seat,player,stable,their,ours)
		var waiting:bool=plans[seat].cavalry_commission_until>match_state.ticks
		var need_spears: int = their.horse * 2 - ours.spear
		var need_archers: int = their.spear * 2 - ours.bow
		if their.horse > 0 and need_spears > maxi(need_archers,0):
			preference = "spear"
		elif their.spear > 0 and need_archers > maxi(need_spears,0):
			preference = "bow"
		if not spent and not _try_infantry(seat, player, barracks, preference, waiting) and preference != default_kind:
			_try_infantry(seat, player, barracks, default_kind, waiting)
	for id in player.worker_ids:
		var worker: Dictionary = match_state.people[id]
		if worker.hp <= 0.0 or worker.mode != "idle" or worker.cargo > 0:
			continue
		var best := -1
		var score := INF
		for node: Dictionary in match_state.stock:
			if node.owner != seat or node.left <= 0:
				continue
			var weight := 12.0 if node.kind == 2 else (3.0 if node.kind == 0 else 0.0)
			if node.kind != 2 and player.bank[node.kind] < 40:
				weight -= 8.0
			for other_id in player.worker_ids:
				var other: Dictionary = match_state.people[other_id]
				if other.hp > 0.0 and other.mode == "gather" and other.job == node.id:
					weight += 5.0
			var rank: float = weight + match_state.map.distance(worker.pos - node.pos)
			if rank < score:
				score = rank
				best = node.id
		if best >= 0 and match_state.gather(seat, id, best):
			_record(seat, "gather", best)
