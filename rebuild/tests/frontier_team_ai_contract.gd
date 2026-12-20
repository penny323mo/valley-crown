extends SceneTree

const MatchState = preload("res://frontier_team_match.gd")
const TeamAI = preload("res://frontier_team_ai.gd")
var errors := 0
var checks := 0

func _initialize() -> void:
	for count in [4, 6]:
		var first := _trial(count)
		var second := _trial(count)
		_check(first == second, "%d-seat deterministic exact trace" % count)
	print("TEAM_AI_CHECKS %d failures %d" % [checks, errors])
	quit(0 if errors == 0 else 1)

func _check(pass_: bool, label: String) -> void:
	checks += 1
	if not pass_:
		errors += 1
		push_error("AI contract: " + label)

func _trial(count: int) -> Array:
	var state = MatchState.new()
	_check(state.setup(count), "setup")
	var bots = TeamAI.new(state, 0, 91245)
	var seen := [{}, {}]
	var claimed := [0, 0]
	var contact := 0
	var first_contact := 0
	var human_before: Array = state.players[0].troop_ids.duplicate()
	var human_path: Vector2i = state.players[0].entry
	var tick: int = state.ticks
	bots.update()
	_check(state.ticks == tick, "driver does not advance simulation")
	for i in 1800:
		state.advance_ticks()
		bots.update()
		if state.winner >= 0:
			break
	for row: Array in bots.observed_orders:
		var seat: int = row[1]
		if seat <= 0 or seat >= count:
			_check(false, "bot order targets human/invalid seat")
			continue
		var team: int = state.players[seat].team
		var kind: String = row[2]
		seen[team][kind] = seen[team].get(kind, 0) + 1
		if kind == "claim":
			claimed[team] += 1
		if kind.begins_with("attack"):
			contact += 1
			if first_contact == 0:
				first_contact = row[0]
	_check(state.players[0].troop_ids == human_before, "human troop roster not commissioned by bots")
	_check(state.players[0].pledges.is_empty(), "no AI-built human facilities")
	for id in human_before:
		var human_troop: Dictionary = state.people[id]
		_check(human_troop.pos == human_path and human_troop.mode == "idle", "no AI movement of human troop")
	for seat in range(1, count):
		_check(state.players[seat].deposited[0] + state.players[seat].deposited[1] > 0, "real worker deposits seat %d" % seat)
		_check(not state.players[seat].pledges.is_empty(), "paid build seat %d" % seat)
	for team in 2:
		_check(seen[team].has("build") and seen[team].has("train"), "paid facility and recruiting team %d" % team)
		_check(claimed[team] > 0, "territorial pressure team %d" % team)
	_check(contact > 0, "actual rival attacks ordered")
	print("TEAM_AI %d seats t=%.1f first_attack=%.1f claims=%s flags=%s orders=%s winner=%d" % [
		count, state.time, first_contact * MatchState.DT, claimed, state.team_flags(), seen, state.winner])
	return [state.ticks, bots.observed_orders.duplicate(true), seen, claimed, state.team_flags(), state.winner]
