extends RefCounted
## Ordinary contextual human command. Reuses the exact old model's existing
## paused-foundation and walking transitions; adds no runtime or save fields.
const Scope5=preload("res://frontier_compact_v5_scope.gd")
static func enabled(g)->bool:
	if Scope5.enabled() and Scope5.model(g) and g.victory_profile=="conquest":return true
	return g.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"] and g.victory_profile=="conquest" and g.map.profile_id=="stronghold" and g.map.resource_profile=="belt" and g.map.resource_pattern==0 and g.map.landscape_profile!="highlands" and g.settlement_profile=="classic" and g.development_profile=="standard"
static func eligible(g,seat:int,worker:int)->bool:
	if not enabled(g):return false
	var a:Dictionary=g._actor(seat,worker,true)
	if a.is_empty() or a.cargo>0 or a.mode!="build" or a.job<0 or a.job>=g.sites.size() or not g._visible(seat,a.pos):return false
	var s:Dictionary=g.sites[a.job]
	return s.owner==seat and s.builder==worker and not s.done and s.get("hp",1.0)>0
static func retreat(g,seat:int,worker:int,destination:Vector2i)->bool:
	if not eligible(g,seat,worker) or not g._visible(seat,destination):return false
	var a:Dictionary=g.people[worker]
	if destination==a.pos:return false
	# Do not treat a physical actor tap as an empty-ground retreat order.
	for other:Dictionary in g.people.values():
		if other.pos==destination and other.hp>0:return false
	var s:Dictionary=g.sites[a.job]
	var path:Dictionary=g._repair_path(seat,a.pos,[destination])
	if path.is_empty():return false
	g._halt_construction(a,s)
	g._keep_path(a,path)
	a.mode="move";a.attack={};a.job=-1
	return true
