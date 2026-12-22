extends RefCounted
## Native team simulation prototype, intentionally not connected to the live
## two-player Realm. Commands are seat-authorized; this is not a network server.
const Layout=preload("res://frontier_map_layout.gd")
const Footprint=preload("res://frontier_team_role_occupancy.gd")
const DT=0.1
const HOLD=120.0
const CLAIM_PRICE=[15,25,0]
const INITIAL_BANK=[75,75,18]
const HOME_HP=820.0
const OUTPOST_HP=160.0
const BUILD={
	"barracks":{"cost":[0,70,0],"seconds":19.0,"unit":"spear"},
	"stable":{"cost":[0,84,0],"seconds":23.0,"unit":"horse"},
}
const UNIT={
	"spear":{"hp":95.0,"hit":12.0,"speed":7.0,"range":2,"cost":[30,20,0],"time":6.0,"facility":"barracks"},
	"bow":{"hp":66.0,"hit":13.0,"speed":6.0,"range":4,"cost":[20,38,0],"time":7.0,"facility":"barracks"},
	"horse":{"hp":116.0,"hit":18.0,"speed":10.0,"range":2,"cost":[43,12,15],"time":9.0,"facility":"stable"},
}
const COUNTER={"spear":"horse","horse":"bow","bow":"spear"}
const WORKER_SPEED=6.0
const LOAD=2.5
const BUNDLE=6

var map=Layout.new()
var players:Array=[]
var people:Dictionary={}
var stock:Array=[]
var outposts:Array=[]
var sites:Array=[]
var flag_stock_cells:Dictionary={}
var blockers:Dictionary={}
var role_masks:Dictionary={}
var deployment_reachable:Dictionary={}
var deployment_dirty:=true
var next_id=1
var ticks=0
var time=0.0
var hold=[0.0,0.0]
var winner=-1
var reason=""
var team_report={}
var home_survey:Array[Dictionary]=[]
var home_sight_indices:Array[PackedInt32Array]=[]
var home_food_handoff_seat:=-1

func setup(count:int)->bool:
	if count not in [4,6]:return false
	if not map.setup(count):return false
	team_report=map.describe_teams()
	if not team_report.valid:return false
	role_masks.clear()
	for kind in BUILD:role_masks[kind]=Footprint.cells(map,kind,true)
	home_survey.clear()
	home_sight_indices.clear()
	home_food_handoff_seat=-1
	players.clear()
	people.clear()
	stock.clear()
	outposts.clear()
	flag_stock_cells.clear()
	sites.clear()
	blockers.clear()
	deployment_reachable.clear()
	deployment_dirty=true
	next_id=1
	ticks=0
	time=0.0
	hold=[0.0,0.0]
	winner=-1
	reason=""
	for i in count:
		var template:Dictionary=map.seats[i]
		var player={"seat":i,"team":template.team,"role":template.role,"keep":template.keep,
			"entry":template.entry,"hp":HOME_HP,"bank":INITIAL_BANK.duplicate(),"deposited":[0,0,0],
			"stocks":[],"worker_ids":[],"troop_ids":[],"pledges":[]}
		players.append(player)
		var survey:Dictionary={}
		var survey_indices:=PackedInt32Array()
		# Live local sight belongs to the surviving team home, not the camera.
		for dx in range(-22,23):
			for dy in range(-14,15):
				# Rounded envelope includes connected approaches and actual plot masks.
				if pow(absf(dx)/22.0,4)+pow(absf(dy)/14.0,4)>1.0:continue
				var p:Vector2i=template.keep+map.rotate(Vector2i(dx,dy),i)
				if map.distance(p)>=map.radius:continue
				survey[p]=true
				survey_indices.append(map.index(p))
		home_survey.append(survey)
		home_sight_indices.append(survey_indices)
		for node in template.resources:
			var nr=_create_stock(node.cell,node.kind,node.amount,i,-1)
			player.stocks.append(nr)
		for j in 5:
			var id=_spawn(i,"worker",template.entry)
			player.worker_ids.append(id)
			# Split opening cutters across both forests so one exhausted pile does not strand both.
			gather(i,id,player.stocks[[0,0,1,4,2][j]])
		for unit in ["spear","bow"]:
			player.troop_ids.append(_spawn(i,unit,template.entry))
	for p in map.neutral:
		var site={"pos":p,"owner":-1,"hp":0.0,"stocks":[]}
		var i=outposts.size()
		var offsets:Array=[Vector2i(-4,0),Vector2i(0,4),Vector2i(4,0)]
		if i==0:
			offsets=[Vector2i(-4,0),Vector2i(0,-4),Vector2i(-2,-2)]
		for kind in 3:
			var target:Vector2i=p+map.rotate(offsets[kind],maxi(i-1,0))
			var allotment:int=[50,50,20][kind]
			if i==0:allotment=[25,25,10][kind]
			var primary:=_create_stock(target,kind,allotment,-1,i)
			flag_stock_cells[target]=primary
			site.stocks.append(primary)
			if i==0:
				var twin:=_create_stock(-target,kind,allotment,-1,i)
				flag_stock_cells[-target]=twin
				site.stocks.append(twin)
		outposts.append(site)
	return true

func _create_stock(at:Vector2i,kind:int,n:int,owner:int,source:int)->int:
	var id=stock.size()
	stock.append({"id":id,"pos":at,"kind":kind,"left":n,"owner":owner,"source":source})
	return id

func _spawn(seat:int,kind:String,at:Vector2i)->int:
	var id=next_id
	next_id+=1
	var worker=kind=="worker"
	people[id]={"id":id,"seat":seat,"kind":kind,"hp":30.0 if worker else UNIT[kind].hp,"pos":at,
		"goal":at,"path":[],"cursor":0,"pace":0.0,"mode":"idle","cool":0.0,
		"job":-1,"phase":"seek","work":0.0,"cargo":0,"material":-1,"attack":{}}
	return id

func _live(seat:int)->bool:
	return seat>=0 and seat<players.size() and players[seat].hp>0.0

func _can_order(seat:int)->bool:
	return winner<0 and _live(seat)

func allied(a:int,b:int)->bool:
	return a>=0 and a<players.size() and b>=0 and b<players.size() and players[a].team==players[b].team

func _actor(seat:int,id:int,worker_only:bool=false)->Dictionary:
	if not _can_order(seat) or not people.has(id):return {}
	var a:Dictionary=people[id]
	if a.seat!=seat or a.hp<=0.0 or (worker_only and a.kind!="worker"):return {}
	return a

func bank(seat:int)->Array:
	return players[seat].bank.duplicate() if seat>=0 and seat<players.size() else []

func _pay(seat:int,cost:Array)->bool:
	var b:Array=players[seat].bank
	for i in 3:
		if b[i]<cost[i]:return false
	for i in 3:b[i]-=cost[i]
	return true

func _free(p:Vector2i)->bool:
	return map.can_walk(p) and not blockers.has(p)

func _search(start:Vector2i,candidates:Array)->Dictionary:
	# One breadth-first search finds the closest valid target approach. Real
	# movement traverses this returned sequence, never the straight line.
	var goals={}
	for p in candidates:
		if _free(p):goals[p]=true
	if goals.is_empty():return {}
	if goals.has(start):return {"goal":start,"cells":[]}
	var previous={}
	previous[start]=start
	var q:Array[Vector2i]=[start]
	var i=0
	var dirs=Layout.HEX_DIRS if map.hex else Layout.SQUARE_DIRS
	while i<q.size():
		var at=q[i]
		i+=1
		for d in dirs:
			var land=at+d
			if previous.has(land) or not _free(land):continue
			previous[land]=at
			if goals.has(land):
				var path:Array[Vector2i]=[]
				var cur:Vector2i=land
				while cur!=start:
					path.append(cur)
					cur=previous[cur]
				path.reverse()
				return {"goal":land,"cells":path}
			q.append(land)
	return {}

# A shared move-only pace never carries into rally, attack or a later order.
func _detach_march(a:Dictionary):
	# A new order detaches this actor only. Its success or failure may rely
	# on fogged ground, so it must not signal through another actor's speed.
	a.erase("march")
	a.erase("march_speed")

func pace_mixed_march(seat:int,selected:Array,accepted:Array):
	# Use visibly chosen unit classes, not hidden route length or successful
	# path count, to choose the speed. Path contents never set another unit's pace.
	var kinds:Dictionary={}
	var slowest:=INF
	for id in selected:
		var a:Dictionary=_actor(seat,id)
		if a.is_empty() or a.kind=="worker":continue
		kinds[a.kind]=true
		slowest=minf(slowest,float(UNIT[a.kind].speed))
	if not kinds.has("horse") or kinds.size()<2:return
	var march:Dictionary={"valid":true}
	for id in accepted:
		var a:Dictionary=_actor(seat,id)
		if a.is_empty() or a.kind=="worker" or a.mode!="move":continue
		a.march=march
		a.march_speed=slowest

func _check_marches(ids:Array):
	for id in ids:
		var a:Dictionary=people[id]
		var march:Dictionary=a.get("march",{})
		if march.is_empty() or not march.valid:continue
		if a.hp<=0.0 or not _live(a.seat) or (a.mode!="move" and a.pos!=a.goal):
			march.valid=false

func _keep_path(a:Dictionary,found:Dictionary,new_command:bool=true)->bool:
	if found.is_empty():return false
	if new_command:_detach_march(a)
	a.goal=found.goal
	a.path=found.cells
	a.cursor=0
	a.pace=0.0
	return true

func _clear_path(a:Dictionary):
	_detach_march(a)
	a.goal=a.pos
	a.path=[]
	a.cursor=0
	a.pace=0.0

func _walk(a:Dictionary,speed:float)->bool:
	if a.pos==a.goal:return true
	if a.cursor>=a.path.size() or not _free(a.path[a.cursor]):
		if not _keep_path(a,_search(a.pos,[a.goal]),false):return false
	a.pace+=speed*DT
	while a.pace>=1.0-0.00001 and a.cursor<a.path.size():
		var p:Vector2i=a.path[a.cursor]
		if not _free(p):break
		a.pace-=1.0
		a.pos=p
		a.cursor+=1
	return a.pos==a.goal

func order_move(seat:int,id:int,to:Vector2i)->bool:
	var a=_actor(seat,id)
	if a.is_empty() or a.cargo>0 or a.mode=="build":return false
	# Do not let an exact ground order probe an enemy's exhausted stock
	# through unexplored ground. Ordinary scouting paths are still allowed.
	if map.reclaimed.has(to) and not _visible(seat,to):return false
	if not _keep_path(a,_search(a.pos,[to])):return false
	a.mode="move"
	a.attack={}
	a.job=-1
	return true

func _deposit_target(a:Dictionary)->Vector2i:
	var seat:int=a.seat
	if a.job>=0 and a.job<stock.size():
		var source:int=stock[a.job].source
		if source>=0 and outposts[source].owner==seat:return outposts[source].pos
	return players[seat].entry

func _go_home(a:Dictionary):
	a.phase="deliver"
	_keep_path(a,_search(a.pos,[_deposit_target(a)]))

func gather(seat:int,id:int,node:int)->bool:
	var a=_actor(seat,id,true)
	if a.is_empty() or a.mode=="build" or a.cargo>0 or node<0 or node>=stock.size():return false
	var target:Dictionary=stock[node]
	if target.owner!=seat or target.left<=0:return false
	var around=map.area(target.pos,3) if target.source<0 else [target.pos]
	if not _keep_path(a,_search(a.pos,around)):return false
	a.mode="gather"
	a.job=node
	a.phase="seek"
	a.work=0.0
	return true

func enable_home_food_handoff(seat:int):
	# The local controller explicitly declares its human seat after setup.
	# Bot workers retain the existing independent economy scheduler.
	home_food_handoff_seat=seat if seat>=0 and seat<players.size() else -1

func _continue_home_food(a:Dictionary,target:Dictionary)->bool:
	# Only food uses this bounded first handoff. Wood and iron can gate
	# settlement or routes; keep existing job selection for those resources.
	if a.seat!=home_food_handoff_seat or target.kind!=0 or target.source>=0 or target.owner!=a.seat or target.left>0:return false
	for id in players[a.seat].stocks:
		var next:Dictionary=stock[id]
		if next.id==target.id or next.kind!=target.kind or next.owner!=a.seat or next.source>=0 or next.left<=0:continue
		if not _visible(a.seat,next.pos):continue
		if gather(a.seat,a.id,next.id):return true
	return false

func _work_gather(a:Dictionary):
	if a.phase=="deliver":
		var destination=_deposit_target(a)
		if a.goal!=destination:_keep_path(a,_search(a.pos,[destination]))
		if _walk(a,WORKER_SPEED) and a.pos==destination:
			_deposit_cargo(a)
			a.phase="seek"
			a.work=0.0
			var node:Dictionary=stock[a.job]
			if not gather(a.seat,a.id,node.id) and not _continue_home_food(a,node):a.mode="idle"
		return
	var target:Dictionary=stock[a.job]
	if target.owner!=a.seat or target.left<=0:
		if not _continue_home_food(a,target):a.mode="idle"
		return
	# A legal new foundation may occupy the old approach tile without
	# closing the stock. Seek the same owned stock from another open tile.
	# A failed re-route releases the task instead of pathfinding every tick.
	if not _free(a.goal):
		if not gather(a.seat,a.id,target.id):a.mode="idle"
		return
	if not _walk(a,WORKER_SPEED):return
	a.work+=DT
	if a.work<LOAD-0.00001:return
	a.cargo=mini(target.left,BUNDLE)
	target.left-=a.cargo
	# A fully cut starting grove leaves usable ground. Keep the other
	# resource reservations unchanged (some screen the 6-seat lanes).
	# The final carried bundle still walks home normally.
	if target.left==0 and target.source<0 and target.kind==1 and map.release_exhausted_stock(target.pos):
		deployment_dirty=true
	a.material=target.kind
	_go_home(a)

func _deposit_cargo(a:Dictionary):
	players[a.seat].bank[a.material]+=a.cargo
	players[a.seat].deposited[a.material]+=a.cargo
	a.cargo=0
	a.material=-1

func build(seat:int,worker:int,kind:String,pad:int)->bool:
	var a=_actor(seat,worker,true)
	if a.is_empty() or a.mode=="build" or not BUILD.has(kind):return false
	var reserved:Array=map.seats[seat].yards
	if pad<0 or pad>=reserved.size() or pad in players[seat].pledges:return false
	return _build_site(a,kind,reserved[pad],pad)

func build_open(seat:int,worker:int,kind:String,center:Vector2i)->bool:
	# Open-ground placements are separate from suggested AI yards. The slot
	# placement API used by existing bots and older clients stays unchanged.
	var a=_actor(seat,worker,true)
	if a.is_empty() or a.mode=="build" or not BUILD.has(kind) or not _visible(seat,center):return false
	var footprint:=site_footprint(kind,center)
	# A partly fogged foundation cannot probe hidden unit or building occupancy.
	for cell in footprint:
		if not _visible(seat,cell):return false
	for i in outposts.size():
		var flag:Dictionary=outposts[i]
		if map.distance(center-flag.pos)>map.yard_radius+2:continue
		# The large perimeter still protects neutral, contested and central
		# objectives. A seat can develop a captured outer station, but never
		# cover its physical flag collar or interrupt live resource access.
		if i==0 or not _visible(seat,flag.pos) or flag.owner!=seat or _flag_contested(i):return false
		if site_footprint(kind,center).any(func(c):return map.distance(c-flag.pos)<=1):return false
	for player in players:
		if map.distance(center-player.entry)>map.yard_radius+1:continue
		# Only your own home shoulders are freed. Keep a full three-tile
		# muster/traffic strip through the middle of the old exclusion.
		if player.seat!=seat or not _clears_home_drive(player,footprint):return false
	return _build_site(a,kind,center,-1)

func _clears_home_drive(player:Dictionary,footprint:Array[Vector2i])->bool:
	var along:=map.rotate(Vector2i.RIGHT,int(player.seat))
	var across:=map.rotate(Vector2i.DOWN,int(player.seat))
	for x in range(-map.yard_radius-2,2):
		for y in range(-1,2):
			if player.entry+x*along+y*across in footprint:return false
	return true

func _flag_contested(id:int)->bool:
	var flag:Dictionary=outposts[id]
	for actor in people.values():
		if actor.hp<=0.0 or actor.kind=="worker" or not _live(actor.seat):continue
		if not allied(flag.owner,actor.seat) and _visible(flag.owner,actor.pos) and map.distance(actor.pos-flag.pos)<=4:return true
	return false

func live_flag_stock_at(cell:Vector2i)->bool:
	var i:int=flag_stock_cells.get(cell,-1)
	return i>=0 and stock[i].left>0

func _open_routes_survive(origin:Vector2i,seat:int=-1)->bool:
	# One flood over real occupied cells. Require all home entries, remaining
	# live resource approaches and neutral objectives to stay connected.
	var seen={origin:true}
	var paths:Array[Vector2i]=[origin]
	var next:=0
	var dirs=Layout.HEX_DIRS if map.hex else Layout.SQUARE_DIRS
	while next<paths.size():
		var point:Vector2i=paths[next]
		next+=1
		for delta in dirs:
			var cell:Vector2i=point+delta
			if seen.has(cell) or not _free(cell):continue
			seen[cell]=true
			paths.append(cell)
	for player in players:
		if player.hp>0.0 and not seen.has(player.entry):return false
	for flag in outposts:
		if not seen.has(flag.pos):return false
	for pile in stock:
		if pile.left<=0:continue
		if pile.source>=0:
			# A foundation may not cut public routes to a visible, active bounty.
			# Ignore unseen bounties here so rules can't probe their depletion.
			if seat>=0 and _visible(seat,pile.pos) and not seen.has(pile.pos):return false
			continue
		if pile.owner<0 or not _live(pile.owner):continue
		if not map.area(pile.pos,3).any(func(cell):return seen.has(cell)):return false
	return true

func site_footprint(kind:String,center:Vector2i,legacy_pad:bool=false)->Array[Vector2i]:
	if legacy_pad:return map.area(center,map.yard_radius)
	var cells:Array[Vector2i]=[]
	for offset in role_masks[kind]:cells.append(center+offset)
	return cells

func site_contact(kind:String,center:Vector2i,legacy_pad:bool=false)->Array[Vector2i]:
	if legacy_pad:
		var radius:int=map.yard_radius+1
		return map.area(center,radius).filter(func(p):return map.distance(p-center)==radius)
	return Footprint.perimeter(map,role_masks[kind],center)

func foundation_size(kind:String,legacy_pad:bool=false)->Vector2:
	if legacy_pad:return Vector2(3.5,3.4)
	return Footprint.profile_dims(kind)

func _build_site(a:Dictionary,kind:String,center:Vector2i,pad:int)->bool:
	var seat:int=a.seat
	var worker:int=a.id
	var blocked:=site_footprint(kind,center,pad>=0)
	for p in blocked:
		if not _free(p) or live_flag_stock_at(p):return false
	for b in people.values():
		if b.hp>0.0 and b.pos in blocked:return false
	# Find work positions around the now-reserved footprint. Failure rolls
	# back provisional blockers and never transfers any of the build cost.
	for p in blocked:blockers[p]=true
	if pad<0 and not _open_routes_survive(players[seat].entry,seat):
		for p in blocked:blockers.erase(p)
		return false
	var approaches:=site_contact(kind,center,pad>=0)
	var deliver:Dictionary={}
	var start:Vector2i=a.pos
	if a.cargo>0:
		start=_deposit_target(a)
		deliver=_search(a.pos,[start])
	var path=_search(start,approaches)
	if path.is_empty() or (a.cargo>0 and deliver.is_empty()) or not _pay(seat,BUILD[kind].cost):
		for p in blocked:blockers.erase(p)
		return false
	if pad>=0:players[seat].pledges.append(pad)
	deployment_dirty=true
	var i=sites.size()
	sites.append({"owner":seat,"kind":kind,"pos":center,"exit":path.goal,
		"legacy_pad":pad>=0,"remaining":BUILD[kind].seconds,"builder":worker,"queue":[],"done":false})
	_keep_path(a,deliver if a.cargo>0 else path)
	a.job=i
	a.mode="build"
	return true

func resume_construction(seat:int,worker:int,site_id:int)->bool:
	# A paid foundation survives a lost builder. Reassignment requires an
	# owned, living, unloaded worker and an actually reachable work position.
	var a=_actor(seat,worker,true)
	if a.is_empty() or a.mode=="build" or a.cargo>0 or site_id<0 or site_id>=sites.size():return false
	var site:Dictionary=sites[site_id]
	if site.owner!=seat or site.done:return false
	var previous:Dictionary=people.get(site.builder,{})
	if not previous.is_empty() and previous.hp>0.0 and previous.mode=="build" and previous.job==site_id:return false
	var approaches:=site_contact(site.kind,site.pos,site.get("legacy_pad",false))
	var path=_search(a.pos,approaches)
	if not _keep_path(a,path):return false
	site.builder=worker
	site.exit=path.goal
	a.job=site_id
	a.mode="build"
	return true

func _halt_construction(a:Dictionary,site:Dictionary):
	_clear_path(a)
	a.mode="idle"
	site.builder=-1 # Retain the paid structure for explicit resume.

func _work_build(a:Dictionary):
	var site:Dictionary=sites[a.job]
	if site.done:return
	if a.cargo>0:
		# Finish the existing delivery before taking the paid site; depositing
		# early or simply discarding a bundle changes the match economy.
		if not _walk(a,WORKER_SPEED):return
		var path=_search(a.pos,site_contact(site.kind,site.pos,site.get("legacy_pad",false)))
		_deposit_cargo(a)
		if path.is_empty():
			_halt_construction(a,site)
			return
		_keep_path(a,path)
		site.exit=path.goal
		return
	# A second paid foundation can occupy our intended approach, or cut
	# the path to it. Keep the existing contact whenever it is reachable.
	if a.pos!=a.goal and (a.cursor>=a.path.size() or not _free(a.path[a.cursor])):
		var path:=_search(a.pos,[a.goal])
		if path.is_empty():
			path=_search(a.pos,site_contact(site.kind,site.pos,site.get("legacy_pad",false)))
			if path.is_empty():
				_halt_construction(a,site)
				return
			site.exit=path.goal
		_keep_path(a,path)
	if not _walk(a,WORKER_SPEED):return
	site.remaining=maxf(0.0,site.remaining-DT)
	if site.remaining<=0.00001:
		site.done=true
		a.mode="idle"
		# A complete facility has its own spawn point and FIFO.
		site.exit=a.pos

func train(seat:int,facility:int,kind:String)->bool:
	if not _can_order(seat) or facility<0 or facility>=sites.size() or not UNIT.has(kind):return false
	var s:Dictionary=sites[facility]
	if s.owner!=seat or not s.done or s.kind!=UNIT[kind].facility or s.queue.size()>=4:return false
	var population=0
	for id in players[seat].troop_ids:
		if people[id].hp>0.0:population+=1
	for other in sites:
		if other.owner==seat:population+=other.queue.size()
	if population>=10 or not _pay(seat,UNIT[kind].cost):return false
	s.queue.append({"kind":kind,"left":UNIT[kind].time})
	return true

func _deployment_routes()->Dictionary:
	if not deployment_dirty:return deployment_reachable
	deployment_dirty=false
	deployment_reachable.clear()
	# Crown Court is a permanent strategic anchor, independent of the
	# owner's home entry and present on both team map profiles.
	var crown:=Vector2i.ZERO
	if not _free(crown):return deployment_reachable
	var queue:Array[Vector2i]=[crown]
	deployment_reachable[crown]=true
	var i:=0
	var dirs=Layout.HEX_DIRS if map.hex else Layout.SQUARE_DIRS
	while i<queue.size():
		var here:Vector2i=queue[i]
		i+=1
		for delta in dirs:
			var next:Vector2i=here+delta
			if deployment_reachable.has(next) or not _free(next):continue
			deployment_reachable[next]=true
			queue.append(next)
	return deployment_reachable

func facility_deployment(s:Dictionary)->Dictionary:
	# Construction contact remains the worker's actual endpoint. Deployment
	# uses the current clear exterior, not that worker's approach tie-break.
	var seat:int=s.owner
	var center:Vector2i=s.pos
	var dirs=Layout.HEX_DIRS if map.hex else Layout.SQUARE_DIRS
	var choices:Array=[]
	var reachable:=_deployment_routes()
	var legacy_pad:bool=s.get("legacy_pad",false)
	for c in site_contact(s.kind,center,legacy_pad):
		if not reachable.has(c):continue
		var clear:int=dirs.filter(func(d):return _free(c+d)).size()
		var future_yard:=false
		for i in map.seats[seat].yards.size():
			if i in players[seat].pledges:continue
			var offset:Vector2i=c-map.seats[seat].yards[i]
			if (map.distance(offset)<=map.yard_radius if legacy_pad else offset in role_masks["stable"]):
				future_yard=true
				break
		var canonical:Vector2i=map.rotate(c-center,(players.size()-seat)%players.size())
		choices.append({"cell":c,"clear":mini(clear,4 if map.hex else 3),"conflict":future_yard,
			"recall_steps":map.distance(c-players[seat].entry),"key":canonical})
	choices.sort_custom(func(a:Dictionary,b:Dictionary):
		if a.clear!=b.clear:return a.clear>b.clear
		if a.conflict!=b.conflict:return not a.conflict
		if a.recall_steps!=b.recall_steps:return a.recall_steps<b.recall_steps
		return a.key.y<b.key.y or (a.key.y==b.key.y and a.key.x<b.key.x))
	return {} if choices.is_empty() else {"cell":choices[0].cell}

# A production order belongs to one owned finished building, not to a
# global unit type. Rallying never targets fog, enemy units or resources.
func can_edit_rally(seat:int,facility:int)->bool:
	if not _can_order(seat) or facility<0 or facility>=sites.size():return false
	var s:Dictionary=sites[facility]
	return s.owner==seat and s.done and _visible(seat,s.pos)

func set_rally(seat:int,facility:int,to:Vector2i)->bool:
	if not can_edit_rally(seat,facility) or not _visible(seat,to):return false
	if not _free(to) or not _deployment_routes().has(to):return false
	sites[facility].rally=to
	return true

func clear_rally(seat:int,facility:int)->bool:
	if not can_edit_rally(seat,facility):return false
	sites[facility].erase("rally")
	return true

func _train_tick():
	for s in sites:
		if not s.done or not _live(s.owner) or s.queue.is_empty():continue
		var item:Dictionary=s.queue[0]
		item.left=maxf(0.0,item.left-DT)
		if item.left<=0.00001 and ticks>=int(item.get("retry_at",0)):
			item.left=0.0
			var deployment:=facility_deployment(s)
			if deployment.is_empty():
				item.retry_at=ticks+10
				continue
			var troop_id:=_spawn(s.owner,item.kind,deployment.cell)
			players[s.owner].troop_ids.append(troop_id)
			s.queue.pop_front()
			# If the marker falls out of current sight there is no order.
			# If later blocked, a trained soldier still spawns with no lost fee.
			if s.has("rally") and _visible(s.owner,s.rally) and _free(s.rally):
				order_move(s.owner,troop_id,s.rally)

func _visible(seat:int,p:Vector2i)->bool:
	for ally in players:
		if ally.hp<=0.0 or not allied(seat,ally.seat):continue
		if map.distance(ally.entry-p)<=10 or home_survey[ally.seat].has(p):return true
	for actor in people.values():
		if actor.hp>0.0 and _live(actor.seat) and allied(seat,actor.seat) and map.distance(actor.pos-p)<=8:return true
	return false

func _target(kind:String,index:int)->Dictionary:
	match kind:
		"unit":
			if people.has(index):return {"data":people[index],"owner":people[index].seat,"pos":people[index].pos}
		"keep":
			if _live(index):return {"data":players[index],"owner":index,"pos":players[index].keep}
		"outpost":
			if index>=0 and index<outposts.size() and outposts[index].owner>=0:
				return {"data":outposts[index],"owner":outposts[index].owner,"pos":outposts[index].pos}
	return {}

func attack(seat:int,id:int,kind:String,target_id:int)->bool:
	var a=_actor(seat,id)
	if a.is_empty() or a.kind=="worker":return false
	var target=_target(kind,target_id)
	if target.is_empty() or target.data.hp<=0.0 or allied(seat,target.owner) or not _visible(seat,target.pos):return false
	var path=_search(a.pos,map.area(target.pos,UNIT[a.kind].range+1 if kind=="keep" else UNIT[a.kind].range))
	if path.is_empty():return false
	a.attack={"kind":kind,"id":target_id}
	a.mode="attack"
	_keep_path(a,path)
	return true

func _lose_outpost(j:int):
	var s:Dictionary=outposts[j]
	s.owner=-1
	s.hp=0.0
	for k in s.stocks:stock[k].owner=-1

func _lose_keep(seat:int):
	for i in outposts.size():
		if outposts[i].owner==seat:_lose_outpost(i)

func _attack_tick(a:Dictionary):
	var order:Dictionary=a.attack
	var target=_target(order.kind,order.id)
	if target.is_empty() or target.data.hp<=0.0 or allied(a.seat,target.owner) or not _visible(a.seat,target.pos):
		a.mode="idle"
		_clear_path(a)
		return
	var spec:Dictionary=UNIT[a.kind]
	var reach:int=spec.range+1 if order.kind=="keep" else spec.range
	if map.distance(a.pos-target.pos)>reach:
		if map.distance(a.goal-target.pos)>reach:
			_keep_path(a,_search(a.pos,map.area(target.pos,reach)))
		_walk(a,spec.speed)
		return
	if a.cool>0.00001:return
	var boost=1.9 if order.kind=="unit" and target.data.kind==COUNTER[a.kind] else 1.0
	target.data.hp=maxf(0.0,target.data.hp-spec.hit*boost)
	a.cool=1.0
	if target.data.hp>0.0:return
	if order.kind=="outpost":_lose_outpost(order.id)
	elif order.kind=="keep":_lose_keep(order.id)

func claim(seat:int,id:int)->bool:
	if not _can_order(seat) or id<0 or id>=outposts.size():return false
	var s:Dictionary=outposts[id]
	if s.owner>=0:return false
	var present=false
	for a in people.values():
		if a.hp<=0.0 or a.kind=="worker" or not _live(a.seat) or map.distance(a.pos-s.pos)>4:continue
		if not allied(seat,a.seat):return false
		if a.seat==seat:present=true
	if not present or not _pay(seat,CLAIM_PRICE):return false
	s.owner=seat
	s.hp=OUTPOST_HP
	for k in s.stocks:stock[k].owner=seat
	return true

func team_flags()->Array:
	var counts=[0,0]
	for site in outposts:
		if site.owner>=0:counts[players[site.owner].team]+=1
	return counts

func _result():
	var living=[0,0]
	for player in players:
		if player.hp>0.0:living[player.team]+=1
	for team in 2:
		if living[team]==0:
			winner=1-team
			reason="keeps"
			return
	var majority=floori(float(outposts.size())*0.5)+1
	var flags=team_flags()
	for team in 2:
		hold[team]=hold[team]+DT if flags[team]>=majority else 0.0
		if hold[team]>=HOLD-0.00001:
			winner=team
			reason="territory"
			return

func advance_ticks(count:int=1):
	# Fixed 100 ms simulation clock; callers cannot add jobs by large dt/wall jumps.
	for i in clampi(count,0,12000):
		if winner>=0:return
		ticks+=1
		time=float(ticks)*DT
		var ids=people.keys()
		_check_marches(ids)
		for id in ids:
			var a:Dictionary=people[id]
			if a.hp<=0.0 or not _live(a.seat):continue
			a.cool=maxf(0.0,a.cool-DT)
			match a.mode:
				"move":
					var speed:float=WORKER_SPEED if a.kind=="worker" else UNIT[a.kind].speed
					var march:Dictionary=a.get("march",{})
					if not march.is_empty():
						if march.valid:speed=a.march_speed
						else:_detach_march(a)
					if _walk(a,speed):
						a.mode="idle"
						a.erase("march")
						a.erase("march_speed")
				"gather":_work_gather(a)
				"build":_work_build(a)
				"attack":_attack_tick(a)
		_train_tick()
		_result()
