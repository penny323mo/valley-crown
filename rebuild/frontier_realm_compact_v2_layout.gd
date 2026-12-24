extends RefCounted
# Source-only separate private product route; actual broad R96 old parity,
# initial UI/cache/save qualification and deployment must pass before enabling.
const STORAGE_READY:=true # private v2 persistence only; no menu or live route
const FORMATS:={2:"valley_estates_v1",4:"valley_estates_square_v1",6:"valley_estates_hex_v1"}
const MODEL:="83d34a9dcd3d909099781fce5e01687f526a993eb7997bddf9f77c2f99494ab2"
const MAP:="b2a2b76e180c5dd41fa81963b1eaef6937ef21ff12ce8bb7307bdc655e36be5b"
const GATE:="b90ed1ae6743eedd8a9855dc54f7e0f6f05b2a6c460e3ef6712cc2cc64da963c"
const FOOTPRINT:="8bd88d3eb0caa08e61f2496b4a466c6afde976a081ea87e3abec8e37a4c1d742"
const NORMAL_AI:="ab707df96024e765cc0582c6b17754ef4f4a9fd4c849fd10a8a34e6a8e1549c3"
const SESSION_BUILD:="city-compact-hall-combat-v2-"+MODEL+"-"+MAP+"-"+GATE+"-"+NORMAL_AI
const VIEW_BUILD:="city-compact-hall-combat-v2-canonical-realm-memory-r111-"+SESSION_BUILD
static func identity_for(count:int)->String:return FORMATS.get(count,"")
static func is_identity(value:Variant)->bool:return value is String and value in FORMATS.values()
static func valid_identity(value:Variant,count:int)->bool:return is_identity(value) and FORMATS.get(count,"")==value
static func valid_model(g)->bool:
	return valid_identity(g.map.mirror_layout_id,g.players.size()) and not g.map.mirror_team_layout() and g.economy_profile=="grand_estates_realm" and g.victory_profile=="conquest" and g.map.profile_id=="stronghold" and g.map.resource_profile=="belt" and g.map.landscape_profile=="plain" and g.valley_compact_hall_combat_enabled() and not g.production_halls_enabled() and g.development_profile=="standard" and g.map.resource_pattern==0 and not g.forward_depot_enabled()
