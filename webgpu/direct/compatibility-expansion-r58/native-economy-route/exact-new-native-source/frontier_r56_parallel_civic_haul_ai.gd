extends "res://frontier_r46_parallel_fronts_ai.gd"
## Exact V45 new six-player parallel model, inherited native authority intact.
## Distinct controller, opt-in fresh-only; no old scope or save admission.
const CivicHaul=preload("res://frontier_r56_civic_haul_planner.gd")
const CIVIC_HAUL_ID:="vc-r56-parallel-civic-haul-ai/1"
var civic_haul=CivicHaul.new()

func _balance(seat:int,p:Dictionary,goal:Array):
	if not _selected(seat) or _home_enemy(seat,p):
		super._balance(seat,p,goal)
		return
	var result:Dictionary=civic_haul.balance(match_state,seat,p,goal,_workers(seat,p))
	if not result.get("handled",false):
		super._balance(seat,p,goal)
	elif result.get("accepted",false):
		_civic(seat,"castle_haul_balance",result.node)
