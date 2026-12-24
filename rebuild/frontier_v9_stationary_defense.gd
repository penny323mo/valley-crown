extends RefCounted
## Symmetric ordinary stationary home self-defense; source-only V7 candidate.
## No chase, no persistent stance, no new damage formula, no hidden target
## intent. Actual existing _attack_tick owns strike, cooldown and counter.
const Doctrine=preload("res://frontier_compact_satellite_match.gd")
const M=preload("res://frontier_team_match.gd")
const HOME_RANGE:=14
static func active(g)->bool:
	return g.get_script()==Doctrine and g.satellite_enabled() and g.doctrine_enabled() and g.home_food_handoff_seat==0 and g.winner<0
static func counter(kind:String,other:String)->bool:
	return M.COUNTER.get(kind,"")==other or (kind=="horse" and other=="siege_crew")
static func choose(g,a:Dictionary,bins:Dictionary)->int:
	var spec:Dictionary=g.unit_spec(a.kind)
	if spec.is_empty():return -1
	var best:=-1;var nearest:=99;var preferred:=false
	for p:Vector2i in g.map.area(a.pos,int(spec.range)):
		if not bins.has(p):continue
		for id:int in bins[p]:
			var enemy:Dictionary=g.people[id]
			if enemy.hp<=0.0 or not g._live(enemy.seat) or g.allied(a.seat,enemy.seat) or not g._visible(a.seat,enemy.pos):continue
			var target:Dictionary=g._target("unit",id)
			if target.is_empty() or not g._attack_in_range("unit",target,spec,a.pos):continue
			var dist:int=g.map.distance(enemy.pos-a.pos)
			var strong:=counter(a.kind,enemy.kind)
			if dist<nearest or (dist==nearest and strong and not preferred) or (dist==nearest and strong==preferred and (best<0 or id<best)):
				best=id;nearest=dist;preferred=strong
	return best
static func apply(g)->Array:
	var events:Array=[]
	if not active(g):return events
	# Spatial candidate index of real live troops. Only query adjacent cells;
	# candidate output and actual damage always use the attacker's own current
	# visibility. Workers never in index, even if hostile/visible/in range.
	var bins:Dictionary={}
	for a:Dictionary in g.people.values():
		if a.hp<=0.0 or a.kind=="worker" or not g._live(a.seat):continue
		if not bins.has(a.pos):bins[a.pos]=[]
		bins[a.pos].append(a.id)
	var n:int=g.players.size()
	# Same rule for all living seats. Rotate reaction priority with the actual
	# simulation tick, avoiding an additional hardcoded human/seat0 priority.
	for offset:int in n:
		var seat:=posmod(g.ticks+offset,n)
		if not g._can_order(seat):continue
		var ids:Array=g.players[seat].troop_ids.duplicate();ids.sort()
		for id:int in ids:
			var a:Dictionary=g._actor(seat,id)
			if a.is_empty() or a.kind=="worker" or a.mode!="idle" or a.cool>0.00001 or g.map.distance(a.pos-g.players[seat].entry)>HOME_RANGE:continue
			var enemy_id:=choose(g,a,bins)
			if enemy_id<0:continue
			var enemy:Dictionary=g.people[enemy_id]
			var prior:Dictionary=a.attack
			var hp:float=enemy.hp
			# Valid target already in existing weapon range and current sight;
			# hence exact combat tick takes hit path, never pursuit/repath.
			# No persistent attack assignment or state schema. Idle stays idle,
			# real normal cooldown drives existing attack animation.
			a.attack={"kind":"unit","id":enemy_id}
			g._attack_tick(a)
			a.attack=prior
			if enemy.hp<hp:events.append({"tick":g.ticks,"seat":seat,"actor":id,"target":enemy_id,"target_seat":enemy.seat,"actual_damage":hp-enemy.hp,"cooldown":a.cool})
	return events
