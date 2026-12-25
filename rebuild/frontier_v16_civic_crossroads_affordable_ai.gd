extends "res://frontier_v15_civic_crossroads_bounded_ai.gd"
## Isolated, experiment-only Crossroads controller. Keep all original economy,
## castle readiness, terrain, command, costs, and visibility authority.
## Fix one narrow contradiction: ordinary forest recovery sees cheap spear
## affordable, while preferred bow recruitment cannot preserve claim reserve.
const AFFORDABLE_POLICY:="civic_crossroads_affordable_reinforcement_v1"
const FALLBACK_DIAGNOSTIC_LIMIT:=256
var affordable_reinforcement_receipts:Array=[] # diagnostic only; never a decision input
func _try_recruit(seat:int,p:Dictionary,facility:int,kind:String)->bool:
	# Preferred branch remains bit-for-bit original, including normal payment.
	if super._try_recruit(seat,p,facility,kind):return true
	if not _selected(seat) or kind!="bow" or p.age<2 or _home_enemy(seat,p):return false
	var g=match_state
	if not g.roster_enabled() or not g.satellite_enabled() or facility<0 or facility>=g.sites.size():return false
	var site:Dictionary=g.sites[facility]
	if site.owner!=seat or site.kind!="barracks" or not site.done or site.get("hp",0.)<=0. or not site.queue.is_empty():return false
	# Never divert a protected civic/age/siege reserve. Only the explicit
	# ordinary no-reservation branch can choose a cheaper paid reinforcement.
	if budget.has(seat) and budget[seat]!=[0,0,0]:return false
	var force:Dictionary=_current_force(seat,p)
	var count:int=force.spear+force.bow+force.horse+force.armour
	if count>=5:return false
	# Preserve the inherited counter-doctrine when an actual visible hostile
	# spear made the bow preferable. Hidden hostile data is never consulted.
	var visible:Dictionary=_visible_force(seat)
	if visible.spear>0:return false
	var bow_fee:Array=g.unit_spec("bow").cost
	var spear_fee:Array=g.unit_spec("spear").cost
	var claim:Array=MatchState.CLAIM_PRICE
	var before:Array=g.bank(seat)
	# Only the observed W-affordability contradiction (45..62 W for
	# current specifications); never bypass reserve or train directly.
	if before[1]>=bow_fee[1]+claim[1] or before[1]<spear_fee[1]+claim[1] or before[0]<bow_fee[0]+claim[0] or before[2]<bow_fee[2]+claim[2]:return false
	if not _afford(p,spear_fee,claim):return false
	if not super._try_recruit(seat,p,facility,"spear"):return false
	if affordable_reinforcement_receipts.size()>=FALLBACK_DIAGNOSTIC_LIMIT:affordable_reinforcement_receipts.pop_front()
	affordable_reinforcement_receipts.append({"tick":g.ticks,"seat":seat,"site":facility,"requested":"bow","accepted":"spear","before":before,"after":g.bank(seat),"bow_cost":bow_fee.duplicate(),"spear_cost":spear_fee.duplicate(),"claim_reserve":claim.duplicate(),"visible_spears":visible.spear,"ordinary_force":count})
	return true
