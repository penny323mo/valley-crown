extends "res://frontier_compact_storehouse_match.gd"
## Isolated successor model prototype, never overwrite V5. Reuse existing
## actual paid mutually-exclusive Charter mechanics, but unlock only AgeIII.
## New strict versioned codec/controller needed; no current UI/save changes.
const DOCTRINE_PROFILE:="compact_age3_doctrine_v6"
var doctrine_scope:=false
var _doctrine_initializing:=false

func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
	if count not in [2,4,6] or profile!="grand_estates_realm" or map_profile!="stronghold" or resource_profile!="belt" or landscape_profile!="plain" or requested_settlement!=VALLEY_COMPACT_HALL_COMBAT or map_pattern!=0 or requested_development!=DOCTRINE_PROFILE or requested_layout_identity!=CompactLayout.identity_for(count):return false
	# Existing Match.setup already creates four typed charter fields when
	# charter_enabled() is true. Only this explicit successor boot enables
	# them; inherited V5 setup/map/role geometry stays exactly unchanged.
	_doctrine_initializing=true
	doctrine_scope=false
	var ok:=super.setup(count,profile,map_profile,resource_profile,landscape_profile,requested_settlement,map_pattern,STOREHOUSE_PROFILE,requested_layout_identity)
	_doctrine_initializing=false
	if not ok:return false
	development_profile=DOCTRINE_PROFILE
	doctrine_scope=true
	return doctrine_enabled()

func doctrine_enabled()->bool:
	return doctrine_scope and storehouse_scope and development_profile==DOCTRINE_PROFILE and CompactLayout.valid_identity(map.mirror_layout_id,players.size()) and not map.mirror_team_layout() and economy_profile=="grand_estates_realm" and victory_profile=="conquest" and map.profile_id=="stronghold" and map.resource_profile=="belt" and map.landscape_profile=="plain" and valley_compact_hall_combat_enabled() and not production_halls_enabled() and map.resource_pattern==0 and not forward_depot_enabled() and role_masks.has("storehouse")

func storehouse_enabled()->bool:
	if _doctrine_initializing:return super.storehouse_enabled()
	return doctrine_enabled()

func charter_enabled()->bool:
	return _doctrine_initializing or doctrine_enabled()

func charter_available(seat:int,site_id:int)->bool:
	# All exact old market ownership, visibility, alive, complete, empty
	# exchange and mutual exclusivity guards are inherited. AgeIII only.
	return doctrine_enabled() and seat>=0 and seat<players.size() and players[seat].age==3 and super.charter_available(seat,site_id)
