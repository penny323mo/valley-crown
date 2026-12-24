extends "res://r3_frozen/frontier_realm_ai.gd"
## Conservative Realm Normal on explicit Charter world; no experimental Charter adoption.
func _enabled()->bool:
	return super._enabled() or (match_state.economy_profile=="grand_estates_realm_charter" and match_state.victory_profile=="conquest" and match_state.map.profile_id=="stronghold" and match_state.map.resource_profile=="belt")
