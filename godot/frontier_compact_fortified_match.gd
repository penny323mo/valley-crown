extends "res://frontier_compact_doctrine_match.gd"
## Explicit model-only V7. Never accepted by old V6 slot/AI script checks.
const FORTIFIED_PROFILE:="compact_fortified_keep_v7"
const ORDINARY_KEEP_FACTOR:=0.40
var fortified_scope:=false
var _fortified_initializing:=false

func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
	if count not in [2,4,6] or profile!="grand_estates_realm" or map_profile!="stronghold" or resource_profile!="belt" or landscape_profile!="plain" or requested_settlement!=VALLEY_COMPACT_HALL_COMBAT or map_pattern!=0 or requested_development!=FORTIFIED_PROFILE or requested_layout_identity!=CompactLayout.identity_for(count):return false
	_fortified_initializing=true
	fortified_scope=false
	var ok:=super.setup(count,profile,map_profile,resource_profile,landscape_profile,requested_settlement,map_pattern,DOCTRINE_PROFILE,requested_layout_identity)
	_fortified_initializing=false
	if not ok:return false
	development_profile=FORTIFIED_PROFILE
	fortified_scope=true
	return doctrine_enabled()

func doctrine_enabled()->bool:
	if _fortified_initializing:return super.doctrine_enabled()
	# Exact V6 predicate, distinct explicit development profile and scope.
	return fortified_scope and doctrine_scope and storehouse_scope and development_profile==FORTIFIED_PROFILE and CompactLayout.valid_identity(map.mirror_layout_id,players.size()) and not map.mirror_team_layout() and economy_profile=="grand_estates_realm" and victory_profile=="conquest" and map.profile_id=="stronghold" and map.resource_profile=="belt" and map.landscape_profile=="plain" and valley_compact_hall_combat_enabled() and not production_halls_enabled() and map.resource_pattern==0 and not forward_depot_enabled() and role_masks.has("storehouse")

func _attack_tick(a:Dictionary):
	# Leave every non-keep attack and every chase/invalid/hidden/cooldown
	# branch with the unchanged authoritative parent. Only the ready,
	# ordinary, actual legal keep hit below differs from V6.
	var order:Dictionary=a.attack
	if not doctrine_enabled() or order.kind!="keep" or a.kind=="siege_crew":
		super._attack_tick(a)
		return
	var target:=_target(order.kind,order.id)
	var spec:Dictionary=unit_spec(a.kind)
	if target.is_empty() or target.data.hp<=0.0 or allied(a.seat,target.owner) or not _visible(a.seat,target.pos) or not _attack_in_range(order.kind,target,spec,a.pos) or a.cool>0.00001:
		super._attack_tick(a)
		return
	# Existing keep hit has neither unit counter nor armour reception.
	# Same actual HP clamp, cooldown and ordinary keep elimination.
	var hit:float=spec.get("structure_hit",spec.hit)
	var r67_previous_hp:float=target.data.hp
	target.data.hp=maxf(0.0,target.data.hp-hit*ORDINARY_KEEP_FACTOR)
	a.cool=spec.get("cooldown",1.0)
	if a.kind in ["spear","bow"] and target.data.hp<r67_previous_hp and infantry_visual_action_committed.has_connections():infantry_visual_action_committed.emit(int(a.id),ticks,"attack")
	if target.data.hp<=0.0:_lose_keep(order.id)
