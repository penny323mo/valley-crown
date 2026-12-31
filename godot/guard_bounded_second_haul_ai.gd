extends "res://frontier_v9_pocket_opportunity_guard_ai.gd"
## Separate source candidate. A genuinely delivered first haul already at
## its own visible safe flag can earn ONE more bounded prospect. No model
## change, paid shortcut, invisible-resource planning, artificial guard,
## forced gather, forced attack, added stock or fee change.
const SECOND_HAUL_POLICY:="openlands_bounded_second_haul_v1"
const SECOND_HAUL_LIMIT:=130 # normal parent PROBE_INTERVAL, no global change.
var second_haul_events:Array=[] # observational; no decision uses it.
func _matching_hauls(seat:int,row:Dictionary)->Array:
	var g=match_state
	return satellite_receipts.filter(func(r):return r.seat==seat and r.worker==row.worker and r.tick>=row.started and g.satellite_fields.has(r.node) and g.satellite_fields[r.node].proposed_outer_flag==row.flag)
func _renewal(seat:int)->Dictionary:
	if not satellite_expeditions.has(seat):return {}
	var row:Dictionary=satellite_expeditions[seat]
	var actual:Array=_matching_hauls(seat,row)
	# Parent removes all expeditions on matching delivery. Exactly one
	# matching actual receipt with remaining same expedition means renewal.
	return actual[0] if actual.size()==1 else {}
func _can_renew(seat:int,row:Dictionary,worker:int,node:int,kind:int,at:Vector2i)->bool:
	var g=match_state
	if not _selected(seat) or not retained_guards.has(seat) or not g.satellite_fields.has(node) or kind<0 or kind>=3:return false
	var p:Dictionary=g.players[seat];var guard_row:Dictionary=retained_guards[seat];var flag:int=row.flag
	if guard_row.worker!=worker or guard_row.flag!=flag or g.satellite_fields[node].proposed_outer_flag!=flag:return false
	if not _guarded_flag(seat,flag) or _home_enemy(seat,p) or _visible_military(seat,g.outposts[flag].pos,LOCAL_ALERT)>0:return false
	var a:Dictionary=g._actor(seat,worker,true)
	if a.is_empty() or a.cargo!=0 or not g._visible(seat,a.pos) or a.pos!=at or at!=g.outposts[flag].pos:return false
	if not _guard_actor(seat,flag,guard_row.guard):return false
	var guard:Dictionary=g.people[guard_row.guard]
	if guard.kind not in ["spear","bow"]:return false
	var ordinary:int=p.troop_ids.filter(func(id):var t:Dictionary=g.people[id];return t.hp>0. and t.kind!="siege_crew").size()
	# Do not hold a healthy combat unit if fewer than three other
	# ordinary living field soldiers could act with the parent doctrine.
	var ratio:float=guard.hp/float(g.unit_spec(guard.kind).hp)
	if ordinary<2 or (ordinary<4 and ratio>WOUNDED_UPPER):return false
	var stock:Dictionary=g.stock[node]
	# A visibly exhausted/lost source is not a reason to hold the escort.
	# If the previously delivered source is now hidden, do not read its
	# live amount/owner or issue a gather. Existing adjacent visible survey
	# may rediscover a real currently visible eligible stock.
	if g._visible(seat,stock.pos) and (stock.owner!=seat or stock.left<=0):return false
	var need:Array=_need(seat,p)
	return p.bank[kind]<need[kind]
func _observe_satellite_delivery(seat:int,worker:int,node:int,kind:int,amount:int,at:Vector2i):
	var old:Dictionary=satellite_expeditions.get(seat,{}).duplicate(true)
	var prior:int=_matching_hauls(seat,old).size() if not old.is_empty() else 0
	super._observe_satellite_delivery(seat,worker,node,kind,amount,at)
	# Always keep inherited authentic receipt and its ordinary next-probe
	# update. Restore only the exact prior worker reservation for one
	# extra prospect; never command a hidden old node or change cargo.
	if old.is_empty() or old.worker!=worker or old.get("node",-1)!=node or prior!=0 or amount<=0:return
	if not _can_renew(seat,old,worker,node,kind,at):return
	satellite_expeditions[seat]=old
	var g=match_state;var guard:Dictionary=g.people[retained_guards[seat].guard];var s:Dictionary=g.stock[node]
	# Visibility first; no hidden stock left/owner/position used to decide.
	var visible:bool=g._visible(seat,s.pos)
	second_haul_events.append({"tick":g.ticks,"seat":seat,"flag":old.flag,"worker":worker,"guard":guard.id,"kind":kind,"first_node":node,"first_amount":amount,"bank":g.bank(seat),"need":_need(seat,g.players[seat]),"guard_hp":guard.hp,"guard_role":guard.kind,"guard_pos":guard.pos,"worker_at":at,"first_stock_visible":visible,"first_stock_left":s.left if visible else -1,"deadline":g.ticks+SECOND_HAUL_LIMIT})
func _stop_expired_renewal(seat:int)->bool:
	var actual:Dictionary=_renewal(seat)
	if actual.is_empty():return false
	var g=match_state
	if retained_guards.has(seat) and g.ticks-actual.tick<SECOND_HAUL_LIMIT:return false
	# Inherited helper honours actual actor state, no interruption of
	# paid build or cargo load. If already released in military phase,
	# recall only if the actual ongoing same expedition still exists.
	var row:Dictionary=satellite_expeditions[seat]
	_finish_expedition(seat,row,true)
	_release_guard(seat,"second_haul_deadline_or_guard_lost")
	return true
func _satellite_tick(seat:int,p:Dictionary,unchanged_workers:Array=[])->bool:
	if _stop_expired_renewal(seat):return false
	return super._satellite_tick(seat,p,unchanged_workers)
func _play(seat:int)->void:
	super._play(seat)
	# If ordinary spending skipped expedition boundary or military phase
	# released the physical guard, enforce bounded recall after higher
	# priority accepted ordinary decisions. Never overwrite new paid work.
	_stop_expired_renewal(seat)
