extends SceneTree

const MatchState = preload("res://frontier_team_match.gd")
const Team = preload("res://frontier_team_view.tscn")
var checks := 0
var errors := 0

func need(value: bool, label: String) -> void:
	checks += 1
	if not value:
		errors += 1
		printerr(label)

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	root.size = Vector2i(844,390)
	var v = Team.instantiate()
	v.enable_bots = false
	root.add_child(v)
	v.set_process(false)
	for count in [4,6]:
		need(v.open_map(count), "Team mode opens")
		var state: MatchState = v.sim
		var home_size: int = state.home_survey[0].size()
		for player: Dictionary in state.players:
			var i: int = player.seat
			var own_area: Dictionary = state.home_survey[i]
			var mapped: PackedInt32Array = state.home_sight_indices[i]
			var distinct_indices: Dictionary = {}
			for point: Vector2i in own_area:
				distinct_indices[state.map.index(point)] = true
			need(own_area.size() == home_size and mapped.size() == home_size 				and Array(mapped).all(func(x: int) -> bool: return distinct_indices.has(x)),
				"Rotated live home and rendered indexed cells have equal area in every seat")
			v.seat = i
			v.sight_sources.clear()
			v.refresh_sight()
			need(player.stocks.size() == 6 and player.stocks.all(func(x: int) -> bool:
				var cell: Vector2i = state.stock[x].pos
				return state._visible(i,cell) and v.visible_now(cell)),
				"All six starting resource plots visible in simulation and canvas mask")
			need(state.outposts.all(func(x: Dictionary) -> bool:
				return not state._visible(i,x.pos) and not v.visible_now(x.pos)),
				"No neutral objective exposed by home vision")
			for opponent: Dictionary in state.players:
				if state.allied(i,opponent.seat):
					continue
				need(not state._visible(i,opponent.keep) and not v.visible_now(opponent.entry)
					and opponent.stocks.all(func(x: int) -> bool:
						var cell: Vector2i = state.stock[x].pos
						return not state._visible(i,cell) and not v.visible_now(cell)),
					"Opposite starting unit, keep and resource regions remain concealed")
		# Drive a live home-loss state to check no new source survives defeat.
		v.seat = 0
		v.sight_then.fill(0)
		v.sight_sources.clear()
		v.refresh_sight()
		var owned: Dictionary = state.players[0]
		var far_stock: Vector2i = state.stock[owned.stocks.back()].pos
		need(v.visible_now(far_stock), "Home source visible before defeat")
		owned.hp = 0.0
		v.refresh_sight()
		need(not state._visible(0,far_stock) and not v.visible_now(far_stock) 			and v.sight_then[state.map.index(far_stock)] > 0,
			"Defeated home withdraws current sight, preserving only exploration history")
	print("TEAM_HOME_SIGHT_CHECKS ",checks," failures ",errors)
	quit(1 if errors else 0)
