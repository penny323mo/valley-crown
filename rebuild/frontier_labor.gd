extends RefCounted
# Stock is removed while loading; spendable bank changes only at delivery.
const SPEED=37.0
const BUNDLE=6.0
const LOAD_TIME=2.5
const SITES=[Vector2(108,270),Vector2(289,118),Vector2(460,371),Vector2(650,116),Vector2(804,270)]
const OFFSETS=[Vector2(-42,49),Vector2(49,-19),Vector2(-45,-35)]
var units:Array=[]
var roster=[[],[]]
var match_state
var grid
var construction:Callable
var delivered=[0.0,0.0]
var manual={}
var next_id=0
func _init(m,g):
	match_state=m;grid=g
func tick(dt:float):
	units.clear()
	for side in 2:
		var row=0
		var team_roster:Array=roster[side]
		for material in 3:
			for slot in range(match_state.sides[side].workers[material]):
				if row>=team_roster.size():
					next_id+=1
					team_roster.append({"id":next_id,"team":side,"kind":material,"phase":"out","pos":SITES[side*4],"target":Vector2.INF,"route":PackedVector2Array(),"carry":0.0,"carry_kind":material,"load":0.0,"node":-1,"home":SITES[side*4]+Vector2(15 if side==0 else -15,15)})
				var person:Dictionary=team_roster[row]
				units.append(person)
				if person.team!=side:
					person.team=side;person.carry=0.0;person.phase="out";person.pos=SITES[side*4]
					person.home=SITES[side*4]+Vector2(15 if side==0 else -15,15)
				var order=manual.get(person.id,{})
				var task_kind:int=order.get("resource",material)
				person.requested_site=order.get("site",-1)
				if person.kind!=task_kind:
					person.kind=task_kind
					if person.carry<=0.0:person.phase="out";person.target=Vector2.INF
				if not construction.is_valid() or not construction.call(person,dt):act(person,dt)
				row+=1
		team_roster.resize(row)
func assign(ids:Array,resource:int,site:int=-1)->int:
	if resource<0 or resource>2 or site<-1 or site>=SITES.size():return 0
	if site>=0 and (match_state.site_state[site].owner!=0 or match_state.site_state[site].stock[resource]<=0.001):return 0
	var ordered=0
	for person in roster[0]:
		if person.id not in ids:continue
		manual[person.id]={"resource":resource,"site":site}
		person.load=0.0
		if person.carry<=0.0:person.target=Vector2.INF
		ordered+=1
	return ordered
func reset_player_orders():
	for person in roster[0]:
		manual.erase(person.id)
func gathering_point(_team:int,site:int,kind:int)->Vector2:
	var dir=-1.0 if site in [3,4] else 1.0
	var offset:Vector2=OFFSETS[kind]*Vector2(dir,1)
	return SITES[site]+offset*(1.0 if site in [0,4] else 0.35)
func act(p:Dictionary,dt:float):
	if p.phase=="home":
		if walk(p,p.home,dt):
			match_state.sides[p.team].bank[p.carry_kind]+=p.carry
			delivered[p.team]+=p.carry
			p.carry=0.0;p.phase="out";p.target=Vector2.INF
		return
	var best=-1;var nearest=INF
	for i in SITES.size():
		var stock=match_state.site_state[i]
		if stock.owner!=p.team or stock.stock[p.kind]<=0.001:continue
		var d=p.home.distance_squared_to(gathering_point(p.team,i,p.kind))
		if d<nearest:nearest=d;best=i
	var requested:int=p.get("requested_site",-1)
	if requested>=0:
		var source=match_state.site_state[requested]
		if source.owner==p.team and source.stock[p.kind]>0.001:best=requested
	if best<0:return
	if p.node!=best:p.node=best;p.load=0.0
	if not walk(p,gathering_point(p.team,best,p.kind),dt):return
	p.load+=dt
	if p.load>=LOAD_TIME:
		var r=match_state.site_state[best].stock
		p.carry=minf(r[p.kind],BUNDLE);r[p.kind]-=p.carry
		p.carry_kind=p.kind;p.phase="home";p.target=Vector2.INF;p.load=0.0
func walk(p:Dictionary,target:Vector2,dt:float)->bool:
	if p.target!=target:p.target=target;p.route=grid.route(p.pos,target)
	if p.route.is_empty():return p.pos.distance_to(target)<15.0
	p.pos=p.pos.move_toward(p.route[0],SPEED*dt*grid.movement_at(p.pos,false))
	if p.pos.distance_to(p.route[0])<=0.01:p.route.remove_at(0)
	return p.route.is_empty()
