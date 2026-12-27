extends "res://frontier_v17_civic_crossroads_timber_match.gd"
## Optional stance-enabled Timber 4P model. Internal geometry and economy stay exact.
const STANCE_LAYOUT_VARIANT:="crossroads_timber_frontier_stance_v1"
func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
	if count!=4:return false
	return super.setup(count,profile,map_profile,resource_profile,landscape_profile,requested_settlement,map_pattern,requested_development,requested_layout_identity)

func current_military_stance_scope()->bool:
	return get_script()!=null and get_script().resource_path=="res://frontier_current_timber_military_stance_match.gd" and players.size()==4 and not map.hex and map.radius==128 and openlands_enabled()
