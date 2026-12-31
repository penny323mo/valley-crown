extends "res://r3_frozen/frontier_realm_easy_ai.gd"
const CharterPlanner=preload("res://r3_frozen/frontier_charter_planner.gd")
var charter_planner=CharterPlanner.new()
func _enabled()->bool:
	return super._enabled() or (match_state.economy_profile=="grand_estates_realm_charter" and match_state.victory_profile=="conquest" and match_state.map.profile_id=="stronghold" and match_state.map.resource_profile=="belt")
func _economy(seat:int,p:Dictionary)->void:
	super._economy(seat,p)
	charter_planner.consider(self,seat,p)
