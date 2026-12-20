extends RefCounted
signal strike_landed(attacker:Dictionary, target:Vector2, target_kind:String, damage_amount:float)
# Original vertical slice. Seconds are simulated, not tied to render FPS.
const TYPES = {
	"spear": {"cost":[30,20,0],"seconds":6,"hp":95,"hit":12,"range":33.0,"speed":40.0},
	"bow": {"cost":[20,38,0],"seconds":7,"hp":66,"hit":13,"range":104.0,"speed":36.0},
	"horse": {"cost":[52,10,18],"seconds":9,"hp":116,"hit":18,"range":31.0,"speed":69.0}
}
const FACTIONS = {
	"wardens": {"name":"Stoneward", "camp":[18,36,0], "camp_hp":220.0, "horse_age":2, "horse_cost":[52,10,18], "horse_seconds":9},
	"riders": {"name":"Ash Riders", "camp":[24,55,0], "camp_hp":140.0, "horse_age":1, "horse_cost":[43,12,15], "horse_seconds":7}
}
const HOLD_SECONDS=120.0
const SITES = [Vector2(108,270),Vector2(289,118),Vector2(460,371),Vector2(650,116),Vector2(804,270)]
const FIELD = Rect2(22,88,916,335)
const COUNTER = {"spear":"horse","bow":"spear","horse":"bow"}
const STOCK = [[90,95,42],[70,150,33],[130,65,95],[70,150,33],[90,95,42]]
var sides=[]
var site_state=[]
var troops=[]
var now=0.0
var winner=-1
var victory_reason=""
var territory_hold=[0.0,0.0]
var serial=0
var next_enemy_action=2.0
var ai_enabled=true
var enemy_home_defense=false
var enemy_seen_sites:Dictionary={}
var route_grid
var external_labor=false
var production_gate:Callable
var player_can_see:Callable
func _init(player_faction:String="wardens"):
	if not FACTIONS.has(player_faction): player_faction="wardens"
	var rival="riders" if player_faction=="wardens" else "wardens"
	var factions=[player_faction,rival]
	for team in 2:
		sides.append({"faction":factions[team],"bank":[75.0,75.0,18.0],"workers":[2,2,1],"queue":[],"age":1,"hp":820.0,"rally":SITES[team*4]})
	for i in SITES.size():
		site_state.append({"stock":STOCK[i].map(func(n):return float(n)),"owner":0 if i==0 else (1 if i==4 else -1),"hp":160.0})
func bank(team:int)->Array: return sides[team].bank.duplicate()
func pay(team:int,cost:Array)->bool:
	var b=sides[team].bank
	for i in 3:
		if b[i]+0.0001<cost[i]:return false
	for i in 3:b[i]-=cost[i]
	return true
func set_workers(team:int,allocation:Array)->bool:
	if allocation.size()!=3 or allocation.any(func(n):return typeof(n)!=TYPE_INT or n<0) or allocation.reduce(func(a,b):return a+b,0)!=5:return false
	sides[team].workers=allocation.duplicate()
	return true
func age_up(team:int)->bool:
	if winner!=-1 or sides[team].age!=1 or not pay(team,[65,40,20]):return false
	sides[team].age=2
	return true
func faction(team:int)->Dictionary: return FACTIONS[sides[team].faction]
func unit_cost(team:int,kind:String)->Array:
	return faction(team).horse_cost if kind=="horse" else TYPES[kind].cost
func frontier_count(team:int)->int:
	var n=0
	for i in range(1,4):
		if site_state[i].owner==team:n+=1
	return n
func enqueue(team:int,kind:String)->bool:
	if winner!=-1 or kind not in TYPES or (kind=="horse" and sides[team].age<faction(team).horse_age) or sides[team].queue.size()>=4:return false
	var origin=Vector2.INF
	if production_gate.is_valid():
		origin=production_gate.call(team,kind)
		if not origin.is_finite():return false
	var cap=6 if sides[team].age==1 else 9
	if troops.filter(func(u):return u.team==team and u.hp>0).size()+sides[team].queue.size()>=cap:return false
	if not pay(team,unit_cost(team,kind)):return false
	sides[team].queue.append({"kind":kind,"origin":origin,"left":float(faction(team).horse_seconds if kind=="horse" else TYPES[kind].seconds)})
	return true
func expand(team:int,index:int)->bool:
	if winner!=-1 or index<1 or index>3 or site_state[index].owner!=-1:return false
	if not troops.any(func(u):return u.team==team and u.hp>0 and u.pos.distance_to(SITES[index])<=66):return false
	if troops.any(func(u):return u.team!=team and u.hp>0 and u.pos.distance_to(SITES[index])<=66):return false
	if not pay(team,faction(team).camp):return false
	site_state[index].owner=team
	site_state[index].hp=faction(team).camp_hp
	return true
func order(team:int,point:Vector2,ids:Array=[],disengage:bool=false):
	if winner!=-1 or not FIELD.has_point(point):return
	if ids.is_empty():sides[team].rally=point
	var group=troops.filter(func(u):return u.team==team and u.hp>0 and (ids.is_empty() or u.id in ids))
	for i in group.size():
		var offset=Vector2((i%3-1)*17,(i/3)*16)
		group[i].disengage=disengage
		group[i].focus=-1
		group[i].goal=(point+offset).clamp(FIELD.position,FIELD.end-Vector2.ONE)
func focus_enemy(team:int,ids:Array,target_id:int)->bool:
	if ids.is_empty() or winner!=-1:return false
	var candidates=troops.filter(func(v):return v.id==target_id and v.team!=team and v.hp>0)
	if candidates.is_empty():return false
	var foe:Dictionary=candidates[0]
	if team==0 and player_can_see.is_valid() and not player_can_see.call(foe.pos):return false
	var did=false
	for unit in troops:
		if unit.team==team and unit.hp>0 and unit.id in ids:
			unit.disengage=false;unit.focus=foe.id;unit.goal=foe.pos;did=true
	return did
func damage(attacker:String,defender:String)->float:
	return TYPES[attacker].hit*(1.9 if COUNTER[attacker]==defender else 1.0)
func hit_unit(attacker:Dictionary, target:Dictionary):
	var dealt:float=damage(attacker.kind,target.kind)
	target.hp-=dealt
	attacker.wait=1.0
	strike_landed.emit(attacker,target.pos,"unit",dealt)

func spawn(team:int,kind:String,origin:Vector2=Vector2.INF):
	serial+=1
	var home=SITES[team*4]+Vector2((1 if team==0 else -1)*24,(serial%5-2)*11) if not origin.is_finite() else origin
	troops.append({"id":serial,"team":team,"kind":kind,"pos":home,"goal":sides[team].rally,"hp":float(TYPES[kind].hp),"wait":0.0,"disengage":false,"focus":-1,"route_goal":Vector2.INF,"route":PackedVector2Array()})
func gather(team:int,dt:float):
	for resource in 3:
		var remaining=sides[team].workers[resource]*dt
		for site in [site_state[team*4],site_state[2],site_state[1],site_state[3]]:
			if site.owner!=team:continue
			var n=minf(remaining,site.stock[resource])
			sides[team].bank[resource]+=n
			site.stock[resource]-=n
			remaining-=n
			if remaining<=0.0:break
# Tactical scouting uses the same home, outpost and military radii as the
# player. Enemy AI does not receive the player's move orders or hidden roster.
func enemy_spots(point:Vector2, scouts:Array)->bool:
	for i in SITES.size():
		if site_state[i].owner!=1:continue
		var radius=224.0 if i==4 else 119.0
		if point.distance_squared_to(SITES[i])<=radius*radius:return true
	for unit in scouts:
		var radius=139.0 if unit.kind=="horse" else 112.0
		if point.distance_squared_to(unit.pos)<=radius*radius:return true
	return false

# Home timber is finite. Without protecting a claim deposit, two opening
# archers and the barracks consume 146 of the home 170 timber and nobody can
# claim. Keep the real faction camp cost in reserve until pressure has begun.
func enemy_can_spend(cost:Array,emergency:bool=false)->bool:
	var reserve=[0,0,0] if emergency or frontier_count(1)>=2 else faction(1).camp
	var bank=sides[1].bank
	for i in 3:
		if bank[i]+0.0001<cost[i]+reserve[i]:return false
	return true

func enemy_queue(kind:String,emergency:bool=false)->bool:
	return enemy_can_spend(unit_cost(1,kind),emergency) and enqueue(1,kind)

func enemy():
	var own=troops.filter(func(u):return u.team==1 and u.hp>0)
	var foes=troops.filter(func(u):return u.team==0 and u.hp>0 and enemy_spots(u.pos,own))
	for i in range(1,4):
		if site_state[i].owner==1 or enemy_spots(SITES[i],own):
			enemy_seen_sites[i]=site_state[i].owner
	var home=SITES[4]
	var intruders=foes.filter(func(u):return u.pos.distance_squared_to(home)<22500.0)
	enemy_home_defense=not intruders.is_empty()
	var stationed=own.size()+sides[1].queue.size()
	var owned=frontier_count(1)
	var kind="spear"
	# Only recently visible troops shape composition; never inspect the unseen
	# player roster, their orders, or actual ownership of unrevealed outposts.
	var bow_count=foes.filter(func(u):return u.kind=="bow").size()
	var spear_count=foes.filter(func(u):return u.kind=="spear").size()
	if foes.any(func(u):return u.kind=="horse"):kind="spear"
	elif bow_count>spear_count and (sides[1].faction=="riders" or sides[1].age==2):kind="horse"
	elif spear_count>0:kind="bow"
	if enemy_home_defense:
		if stationed<5 and not enemy_queue(kind,true) and kind!="spear":enemy_queue("spear",true)
		order(1,home+Vector2(-32,0))
		return
	if stationed<2 or (owned>0 and stationed<4):
		if not enemy_queue(kind) and kind!="spear":enemy_queue("spear")
	if own.size()<2:return
	for i in [3,2,1]:
		if enemy_spots(SITES[i],own) and expand(1,i):
			enemy_seen_sites[i]=1
			break
	owned=frontier_count(1)
	# Keep wood flowing once the first camp is owned; the larger age spend
	# is postponed until a second claim is possible or done.
	if owned>=1 and sides[1].age==1 and enemy_can_spend([65,40,20]):
		age_up(1)
	if owned>=2:
		var defense=-1
		for i in [2,3,1]:
			if site_state[i].owner!=1:continue
			if defense<0:defense=i
			if foes.any(func(u):return u.pos.distance_to(SITES[i])<127.0):
				defense=i
				break
		order(1,SITES[defense])
		return
	var target=-1
	# If scouts have actually seen two hostile flags, break their hold; when no
	# such pressure is known, take the nearest previously neutral or unseen site.
	var known_foe=enemy_seen_sites.values().count(0)
	if known_foe>=2:
		for i in [2,3,1]:
			if enemy_seen_sites.get(i,-1)==0:target=i;break
	if target<0:
		for i in [3,2,1]:
			if site_state[i].owner!=1 and enemy_seen_sites.get(i,-1)!=0:
				target=i;break
	if target<0:
		for i in [2,3,1]:
			if enemy_seen_sites.get(i,-1)==0:
				target=i;break
	if target>=0:order(1,SITES[target])
# A completed facility owns its own FIFO. Keep the shared population/queue
# cap, and keep the old single FIFO when no scene production gate is present.
func active_production(team:int)->Array:
	var active:Array=[]
	var origins:Array[Vector2]=[]
	for job in sides[team].queue:
		var origin:Vector2=job.origin
		if origin in origins:continue
		origins.append(origin)
		active.append(job)
	return active

func update_production(team:int,dt:float):
	var done:Array=[]
	for job in active_production(team):
		job.left-=dt
		if job.left<=0.000001:
			done.append(job)
			spawn(team,job.kind,job.origin)
	if not done.is_empty():
		var q:Array=sides[team].queue
		for job in done:q.erase(job)

func step(dt:float):
	if dt<=0.0 or winner!=-1:return
	now+=dt
	if ai_enabled and now>=next_enemy_action:
		next_enemy_action=now+3.0
		enemy()
	for team in 2:
		if not external_labor:gather(team,dt)
		update_production(team,dt)
	for u in troops:
		if u.hp<=0:continue
		var spec=TYPES[u.kind]
		u.wait=maxf(0,u.wait-dt)
		if u.disengage:
			walk_combatant(u,spec.speed*dt)
			if u.pos.distance_to(u.goal)<0.01:u.disengage=false
			continue
		if u.focus>=0:
			var locked=troops.filter(func(v):return v.id==u.focus and v.hp>0)
			if not locked.is_empty() and (u.team!=0 or not player_can_see.is_valid() or player_can_see.call(locked[0].pos)):
				var foe:Dictionary=locked[0]
				if u.pos.distance_to(foe.pos)<=spec.range:
					if u.wait==0.0:hit_unit(u,foe)
				else:
					if foe.pos.distance_to(u.goal)>12.0:u.goal=foe.pos
					walk_combatant(u,spec.speed*dt)
				continue
			u.focus=-1
		var closest={}
		var best=INF
		for v in troops:
			if u.team==v.team or v.hp<=0:continue
			if u.team==0 and player_can_see.is_valid() and not player_can_see.call(v.pos):continue
			var d:float=u.pos.distance_to(v.pos)
			if d<best:
				best=d
				closest=v
		if not closest.is_empty() and best<=spec.range:
			if u.wait==0.0:
				hit_unit(u,closest)
			continue
		var enemy_home=SITES[(1-u.team)*4]
		if u.pos.distance_to(enemy_home)<=spec.range+11 and u.goal.distance_to(enemy_home)<=44:
			if u.wait==0.0:
				sides[1-u.team].hp-=spec.hit
				u.wait=1.0
				strike_landed.emit(u,enemy_home,"keep",spec.hit)
			continue
		for idx in range(1,4):
			var site=site_state[idx]
			if site.owner!=1-u.team or u.pos.distance_to(SITES[idx])>spec.range+8 or u.goal.distance_to(SITES[idx])>48:continue
			if u.wait==0.0:
				site.hp-=spec.hit
				u.wait=1.0
				strike_landed.emit(u,SITES[idx],"camp",spec.hit)
				if site.hp<=0.0:site.owner=-1
			break
		walk_combatant(u,spec.speed*dt)
	troops=troops.filter(func(u):return u.hp>0)
	for team in 2:
		if sides[team].hp<=0.0:
			winner=1-team
			victory_reason="keep"
			return
	for team in 2:
		territory_hold[team]=territory_hold[team]+dt if frontier_count(team)>=2 else 0.0
		if territory_hold[team]>=HOLD_SECONDS-0.0001:
			winner=team
			victory_reason="territory"
			return

func walk_combatant(unit:Dictionary,distance:float):
	if route_grid==null:
		unit.pos=unit.pos.move_toward(unit.goal,distance)
		return
	if unit.route_goal!=unit.goal:
		unit.route_goal=unit.goal
		unit.route=route_grid.route(unit.pos,unit.goal)
	if unit.route.is_empty():return
	unit.pos=unit.pos.move_toward(unit.route[0],distance*route_grid.movement_at(unit.pos,unit.kind=="horse"))
	if unit.pos.distance_to(unit.route[0])<0.011:unit.route.remove_at(0)
