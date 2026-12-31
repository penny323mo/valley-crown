extends RefCounted
# Source-only separate private product route; actual broad R96 old parity,
# initial UI/cache/save qualification and deployment must pass before enabling.
const PRODUCT_READY:=true
const FORMATS:={2:"valley_estates_v1",4:"valley_estates_square_v1",6:"valley_estates_hex_v1"}
const MODEL:="3de20d516c41904eff1771182fbc3aef58067c2e749ad48400f5877d77e45336"
const MAP:="b2a2b76e180c5dd41fa81963b1eaef6937ef21ff12ce8bb7307bdc655e36be5b"
const GATE:="b90ed1ae6743eedd8a9855dc54f7e0f6f05b2a6c460e3ef6712cc2cc64da963c"
const FOOTPRINT:="8bd88d3eb0caa08e61f2496b4a466c6afde976a081ea87e3abec8e37a4c1d742"
const NORMAL_AI:="34460ba45973f04ef351ca8d870c561c3b64012c77e159667c67ca5fc7959dd2"
const SESSION_BUILD:="city-expansion-v1-"+MODEL+"-"+MAP+"-"+GATE+"-"+NORMAL_AI
const VIEW_BUILD:="city-expansion-v1-canonical-realm-memory-r95-"+SESSION_BUILD
static func identity_for(count:int)->String:return FORMATS.get(count,"")
static func is_identity(value:Variant)->bool:return value is String and value in FORMATS.values()
static func valid_identity(value:Variant,count:int)->bool:return is_identity(value) and FORMATS.get(count,"")==value
static func valid_model(g)->bool:
	return valid_identity(g.map.mirror_layout_id,g.players.size()) and not g.map.mirror_team_layout() and g.economy_profile=="grand_estates_realm" and g.victory_profile=="conquest" and g.map.profile_id=="stronghold" and g.map.resource_profile=="belt" and g.map.landscape_profile=="plain" and g.settlement_profile=="classic" and g.development_profile=="standard" and g.map.resource_pattern==0 and not g.forward_depot_enabled()
