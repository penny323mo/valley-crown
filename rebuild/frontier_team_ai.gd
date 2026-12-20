extends RefCounted
## Local skirmish orders for non-human seats. Uses the same payment, pathing,
## visibility and capture APIs as the player. Does not own the match clock.
const MatchState = preload("res://frontier_team_match.gd")
const DECISION_TICKS := 13
const SCOUT_MEMORY_TICKS := 100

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
		plans.append({"target": -1, "blocked": {}, "tie": rng.randi_range(0, 499)})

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
	for enemy: Dictionary in match_state.people.values():
		if enemy.hp <= 0.0 or match_state.players[enemy.seat].hp <= 0.0 or match_state.allied(seat, enemy.seat):
			continue
		var distance: int = match_state.map.distance(enemy.pos - point)
		if distance > radius or not match_state._visible(seat, enemy.pos):
			continue
		var rank := float(distance)
		if enemy.kind == "worker":
			rank += 3.0
		elif MatchState.COUNTER[troop.kind] == enemy.kind:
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

func _economy(seat: int, player: Dictionary) -> void:
	var barracks := -1
	for i in match_state.sites.size():
		var site: Dictionary = match_state.sites[i]
		if site.owner == seat and site.kind == "barracks":
			barracks = i
			break
	var wood: int = player.bank[1]
	if barracks < 0 and wood >= 70:
		for pad in match_state.map.seats[seat].yards.size():
			for id in player.worker_ids:
				if match_state.build(seat, id, "barracks", pad):
					_record(seat, "build", pad)
					barracks = match_state.sites.size() - 1
					break
			if barracks >= 0:
				break
	if barracks >= 0 and match_state.sites[barracks].done:
		var site: Dictionary = match_state.sites[barracks]
		# Leave resources for a contested claim and alternate arms after
		# losses. Keep one queued so purchasing cannot consume the entire bank.
		var army_size: int = player.troop_ids.size()
		var kind := "spear" if army_size % 2 == 0 else "bow"
		var price: Array = MatchState.UNIT[kind].cost
		if site.queue.is_empty() and player.bank[0] >= price[0] + 15 and player.bank[1] >= price[1] + 25:
			if match_state.train(seat, barracks, kind):
				_record(seat, "train", barracks)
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
