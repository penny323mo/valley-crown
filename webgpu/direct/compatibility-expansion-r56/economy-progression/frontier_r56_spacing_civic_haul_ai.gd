extends "res://frontier_r51_spacing_ai.gd"
## Exact R50 corrected four-player model inherited unchanged. Distinct
## controller identity; not adopted by current views, old scope or save codec.
const CivicHaul=preload("res://frontier_r56_civic_haul_planner.gd")
const CIVIC_HAUL_ID:="vc-r56-spacing-civic-haul-ai/1"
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
