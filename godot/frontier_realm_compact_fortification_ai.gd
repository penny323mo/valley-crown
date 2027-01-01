extends "res://frontier_realm_compact_recovery_ai.gd"
## R129 isolated v4 prototype. No old controller, title, model or save changes.
## Actual paid open tower on a secured own outer resource hub; no hidden intel.
var fortification_orders:Array=[]
var fortification_paid:Array=[]
var counter_siege_orders:Array=[]
var counter_moves:Array=[]
# Source-only v4 controlled order ownership; distinct typed checkpoint needed.
var counter_active:Dictionary={}
var counter_visited:Dictionary={}

func _secure_outer(seat:int,j:int)->bool:
	var g=match_state
	if not _selected(seat) or j<=0 or j>=g.outposts.size():return false
	var f:Dictionary=g.outposts[j]
	if not g._visible(seat,f.pos) or f.owner!=seat or f.hp<=0 or not _flag_secure(seat,j):return false
	# Only protect an actual remaining visible resource source, not an empty
	# flag ornament; active field guard remains in the original doctrine.
	if not f.stocks.any(func(i):return g._visible(seat,g.stock[i].pos) and g.stock[i].left>0 and g.stock[i].owner==seat):return false
	return g.players[seat].troop_ids.any(func(i):var a:Dictionary=g.people[i];return a.hp>0 and a.kind!="siege_crew" and g._visible(seat,a.pos) and g.map.distance(a.pos-f.pos)<=4)

func _tower_in_hub(seat:int,j:int)->int:
	var g=match_state;var p:Vector2i=g.outposts[j].pos
	for i:int in g.sites.size():
		var s:Dictionary=g.sites[i]
		if s.owner==seat and s.kind=="watchtower" and s.hp>0 and g._visible(seat,s.pos) and g.map.distance(s.pos-p)<=5:return i
	return -1

func _visible_idle(seat:int,p:Dictionary)->Array:
	var g=match_state
	return p.worker_ids.filter(func(id):var a:Dictionary=g.people[id];return a.hp>0 and a.mode=="idle" and a.cargo==0 and g._visible(seat,a.pos))

func _tower_plot(seat:int,j:int,id:int)->int:
	var g=match_state;var f:Dictionary=g.outposts[j];var public_cells:Array=[]
	for c:Vector2i in g.map.area(f.pos,5):
		if g.map.distance(c-f.pos)<3 or not g._visible(seat,c):continue
		var cells:Array[Vector2i]=g.site_footprint("watchtower",c)
		if not cells.all(func(q):return g._visible(seat,q)):continue
		# Only inspect legal current occupancy after complete visibility.
		if cells.any(func(q):return not g._free(q) or g.map.artery_cells.has(q) or g.map.distance(q-f.pos)<=1 or g.live_flag_stock_at(q)):continue
		if g.r435_exposed_people().any(func(a):return a.hp>0 and g._visible(seat,a.pos) and cells.has(a.pos)):continue
		public_cells.append(c)
	# Prefer coverage of multiple real live known pile centres then distance
	# from the selected worker. Use canonical seat transform for stable ties.
	var actor:Dictionary=g.people[id]
	public_cells.sort_custom(func(a,b):var x:=_plot_rank(seat,j,id,a);var y:=_plot_rank(seat,j,id,b);return x<y if x!=y else _canonical_less(seat,a,b,f.pos))
	# Bound expensive route flood attempts in one strategy decision.
	for c:Vector2i in public_cells.slice(0,12):
		if g.build_open(seat,id,"watchtower",c):return g.sites.size()-1
	return -1

func _plot_rank(seat:int,j:int,id:int,c:Vector2i)->float:
	var g=match_state;var f:Dictionary=g.outposts[j];var coverage:=0
	for i:int in f.stocks:
		var s:Dictionary=g.stock[i]
		if g._visible(seat,s.pos) and s.left>0 and s.owner==seat and g.map.distance(c-s.pos)<=g.WATCHTOWER_RANGE:coverage+=1
	return float(g.map.distance(c-g.people[id].pos))-float(coverage)*100.

func _fortification_tick(seat:int,p:Dictionary)->bool:
	var g=match_state
	if not _selected(seat) or p.age<2 or not g.watchtower_enabled() or _home_enemy(seat,p):return false
	var workers:=_visible_idle(seat,p)
	if workers.is_empty():return false
	var hubs:Array=[]
	for j:int in range(1,g.outposts.size()):
		if _secure_outer(seat,j):hubs.append(j)
	hubs.sort_custom(func(a,b):var x:int=g.map.distance(g.outposts[a].pos-p.entry);var y:int=g.map.distance(g.outposts[b].pos-p.entry);return x<y if x!=y else _canonical_less(seat,g.outposts[a].pos,g.outposts[b].pos,p.entry))
	for j:int in hubs:
		var s_id:=_tower_in_hub(seat,j)
		if s_id<0:continue
		var s:Dictionary=g.sites[s_id]
		if s.done:continue
		var b:Dictionary=g.people.get(s.builder,{})
		if not b.is_empty() and b.hp>0 and b.mode=="build" and b.job==s_id:continue
		if not g.site_footprint("watchtower",s.pos).all(func(c):return g._visible(seat,c)):continue
		var before:Array=g.bank(seat);var remaining:float=s.remaining
		for wid:int in workers:
			if not g.resume_construction(seat,wid,s_id):continue
			_civic(seat,"compact_tower_resume",s_id)
			fortification_orders.append({"tick":g.ticks,"seat":seat,"kind":"resume","site":s_id,"flag":j,"worker":wid,"remaining_before":remaining,"bank_before":before,"bank_after":g.bank(seat)})
			return true
	# No duplicates per secured outer hub and no more than ordinary model cap.
	if g.watchtower_count(seat)>=g.WATCHTOWER_MAX:return false
	var ordinary:=_ordinary_goal(seat,p)
	var plan:=_reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat))
	if plan.kind!="":return false
	if not _afford(p,g.WATCHTOWER_SPEC.cost,ordinary.goal):return false
	for j:int in hubs:
		if _tower_in_hub(seat,j)>=0:continue
		var before:Array=g.bank(seat)
		for wid:int in workers.slice(0,2):
			var f:=_tower_plot(seat,j,wid)
			if f<0:continue
			var site:Dictionary=g.sites[f]
			var receipt:Dictionary={"tick":g.ticks,"seat":seat,"kind":"build","site":f,"flag":j,"worker":wid,"before":before,"after":g.bank(seat),"cost":g.WATCHTOWER_SPEC.cost.duplicate(),"reserve":ordinary.goal.duplicate(),"empty_worker":g.people[wid].cargo==0,"full_visible":g.site_footprint("watchtower",site.pos).all(func(c):return g._visible(seat,c))}
			_paid_civic(seat,"compact_tower_build",f,before,g.WATCHTOWER_SPEC.cost)
			fortification_paid.append(receipt);fortification_orders.append(receipt.duplicate(true))
			return true
	return false

func _economy(seat:int,p:Dictionary)->void:
	var before:Array=match_state.bank(seat)
	super._economy(seat,p)
	# Preserve existing priority; never spend on a new tower after prior fees.
	if before==match_state.bank(seat):_fortification_tick(seat,p)

# Inverse of actual integer axial/square seat_local transform, not a
# floating visual rotation. Every distinct relative cell has a total order.
func _canonical(seat:int,c:Vector2i,origin:Vector2i)->Vector2i:
	var map=match_state.map
	var q:Vector2i=map.rotate(c-origin,posmod(-map.seat_turns(seat),6 if map.hex else 4))
	if map.mirrored_local_seat(seat):q=Vector2i(q.x+q.y,-q.y) if map.hex else Vector2i(q.x,-q.y)
	return q
func _canonical_less(seat:int,a:Vector2i,b:Vector2i,origin:Vector2i)->bool:
	var x:=_canonical(seat,a,origin);var y:=_canonical(seat,b,origin)
	return x.x<y.x if x.x!=y.x else x.y<y.y

func _directions(seat:int)->Array:
	var map=match_state.map
	var dirs:Array=map.HEX_DIRS if map.hex else map.SQUARE_DIRS
	return dirs.map(func(d):return map.seat_local(d,seat))

func _visible_military(seat:int,at:Vector2i,radius:int)->int:
	var g=match_state;var total:=0
	for a:Dictionary in g.r435_exposed_people():
		if not g._visible(seat,a.pos) or _r50_defeated_contact(a):continue
		if a.hp>0 and a.kind!="worker" and not g.allied(seat,a.seat) and g.map.distance(a.pos-at)<=radius:total+=1
	return total

func _mixed(escort:Array)->bool:
	return escort.size()>=3 and escort.any(func(a):return a.kind=="spear") and escort.any(func(a):return a.kind=="bow")

func _one_step_order(seat:int,a:Dictionary,goal:Vector2i)->bool:
	var g=match_state
	if a.mode!="move" or a.goal!=goal:return false
	if goal==a.pos:return true
	if g.map.distance(goal-a.pos)!=1 or not g._visible(seat,goal):return false
	return a.cursor>=0 and a.cursor==a.path.size()-1 and a.path[a.cursor]==goal

func _safe_escort(seat:int,crew:Dictionary,army:Array,step:Vector2i)->Array:
	var g=match_state
	return army.filter(func(a):
		if a.seat!=seat or a.kind=="worker" or a.kind=="siege_crew" or a.hp<=0 or not g._visible(seat,a.pos) or g.map.distance(a.pos-crew.pos)>3 or g.map.distance(a.pos-step)>3:return false
		if a.mode=="idle":return true
		if a.mode=="move":return _one_step_order(seat,a,a.goal) and g.map.distance(a.goal-step)<=3 and g.map.distance(a.goal-crew.pos)<=3
		return false)

func _stop_counter(seat:int,crew:Dictionary)->bool:
	var g=match_state
	if crew.hp<=0 or crew.seat!=seat:return false
	# The ordinary current-cell movement API is a real legal stop, not
	# a direct path/actor mutation. If blocked underfoot, fail closed and
	# do not issue a speculative route or new advance.
	if crew.mode=="idle" or (crew.mode=="move" and crew.goal==crew.pos):return true
	return g._visible(seat,crew.pos) and g._free(crew.pos) and g.order_move(seat,crew.id,crew.pos)

func _counter_owned(crew:Dictionary)->bool:
	if not counter_active.has(crew.id):return false
	var r:Dictionary=counter_active[crew.id]
	return (r.mode=="attack" and crew.mode=="attack" and crew.attack.get("kind","")=="facility" and crew.attack.get("id",-1)==r.site) or (r.mode=="move" and crew.mode=="move" and crew.goal==r.goal)

func _stop_owned(seat:int):
	var g=match_state
	for id:int in counter_active.keys():
		if not g.people.has(id):counter_active.erase(id);continue
		var a:Dictionary=g.people[id]
		if a.seat!=seat:continue
		if not _counter_owned(a) or _stop_counter(seat,a):counter_active.erase(id)

func _counter_escort_foe(seat:int,actor:Dictionary)->int:
	return _enemy_near(seat,actor,actor.pos,4)

func _escort_follow(seat:int,crew:Dictionary,army:Array):
	var g=match_state
	for a:Dictionary in army:
		if a.seat!=seat or a.hp<=0 or a.kind=="worker" or a.kind=="siege_crew" or not g._visible(seat,a.pos) or g.map.distance(a.pos-crew.pos)>8:continue
		# Existing attack mode is not automatically a safe escort: a distant
		# old keep/flag order can march away. Only current visible nearby
		# ordinary enemy units are valid screening commands.
		var foe:=_counter_escort_foe(seat,a)
		if foe>=0 and g.map.distance(g.people[foe].pos-crew.pos)<=4:
			if not (a.mode=="attack" and a.attack.get("kind","")=="unit" and a.attack.get("id",-1)==foe):g.attack(seat,a.id,"unit",foe)
			continue
		var old_distance:int=g.map.distance(a.pos-crew.pos)
		if old_distance<=2:
			if a.mode!="idle" and not (a.mode=="move" and a.goal==a.pos):_stop_counter(seat,a)
			continue
		var choices:Array=[]
		for d:Vector2i in _directions(seat):
			var q:Vector2i=a.pos+d
			if g._visible(seat,q) and g._free(q) and g.map.distance(q-crew.pos)<old_distance:choices.append(q)
		choices.sort_custom(func(x,y):var dx:int=g.map.distance(x-crew.pos);var dy:int=g.map.distance(y-crew.pos);return dx<dy if dx!=dy else _canonical_less(seat,x,y,crew.pos))
		if choices.is_empty():
			_stop_counter(seat,a);continue
		if not _one_step_order(seat,a,choices[0]):g.order_move(seat,a.id,choices[0])

func _visible_tower(seat:int,crew:Dictionary)->int:
	var g=match_state;var chosen:=-1;var distance:=13
	for i:int in g.sites.size():
		var s:Dictionary=g.sites[i]
		# Don't inspect hidden kind, HP, ownership or footprint.
		if not g._visible(seat,s.pos):continue
		if s.kind!="watchtower" or not s.done or s.hp<=0 or g.allied(seat,s.owner):continue
		if not g.site_footprint("watchtower",s.pos).all(func(c):return g._visible(seat,c)):continue
		var d:int=g.map.distance(crew.pos-s.pos)
		if d<distance or (d==distance and chosen>=0 and _canonical_less(seat,s.pos,g.sites[chosen].pos,crew.pos)):chosen=i;distance=d
	return chosen

func _visible_step(seat:int,crew:Dictionary,tower:int)->Dictionary:
	var g=match_state;var s:Dictionary=g.sites[tower]
	var target:Dictionary={"data":s,"owner":s.owner,"pos":s.pos};var spec:Dictionary=g.unit_spec(crew.kind)
	if g._attack_in_range("facility",target,spec,crew.pos):return {"in_range":true,"goal":crew.pos}
	# Bounded current-visible BFS, using explicit actual walkability.
	# Only issue the first adjacent step, never replay a long path through fog.
	var start:Vector2i=crew.pos
	var seen:Dictionary={start:true};var first:Dictionary={}
	var frontier:Array[Vector2i]=[start];var cursor:=0
	var best:=start;var best_distance:int=g.map.distance(start-s.pos)
	while cursor<frontier.size() and cursor<300:
		var at:Vector2i=frontier[cursor];cursor+=1
		if at!=start and g._attack_in_range("facility",target,spec,at):return {"in_range":false,"goal":first[at]}
		var d_to_tower:int=g.map.distance(at-s.pos)
		if d_to_tower<best_distance or (d_to_tower==best_distance and best!=start and _canonical_less(seat,at,best,start)):
			best=at;best_distance=d_to_tower
		for d:Vector2i in _directions(seat):
			var q:Vector2i=at+d
			if seen.has(q) or g.map.distance(q-start)>8 or not g._visible(seat,q) or not g._free(q):continue
			seen[q]=true;first[q]=q if at==start else first[at];frontier.append(q)
	return {"in_range":false,"goal":first[best]} if best!=start else {}

func _counter_tower(seat:int,army:Array)->bool:
	var g=match_state
	if not _selected(seat) or g.players[seat].age!=3:return false
	for crew:Dictionary in army:
		if crew.seat!=seat or crew.kind!="siege_crew" or crew.hp<=0 or not g._visible(seat,crew.pos):continue
		var escort:Array=army.filter(func(a):return a.seat==seat and a.hp>0 and a.kind!="siege_crew" and a.kind!="worker" and g._visible(seat,a.pos) and g.map.distance(a.pos-crew.pos)<=8)
		var old_owned:=_counter_owned(crew) or counter_active.has(crew.id)
		if not _mixed(escort):
			if old_owned:
				_stop_counter(seat,crew);counter_active.erase(crew.id);return true
			continue
		var chosen:=_visible_tower(seat,crew)
		if chosen<0:
			if old_owned:_stop_counter(seat,crew);counter_active.erase(crew.id);return true
			continue
		# No new advance while currently exposed to ordinary hostile military,
		# or while an escort is still chasing an old unrelated goal.
		_escort_follow(seat,crew,escort)
		if _visible_military(seat,crew.pos,4)>0 or _crew_immediate_danger(seat,crew):
			_stop_counter(seat,crew);counter_active.erase(crew.id);return true
		var next:=_visible_step(seat,crew,chosen)
		if next.is_empty():
			_stop_counter(seat,crew);counter_active.erase(crew.id);return true
		var support:=_safe_escort(seat,crew,escort,next.goal)
		if not _mixed(support) or _visible_military(seat,next.goal,3)>0:
			_stop_counter(seat,crew);counter_active.erase(crew.id);return true
		if next.in_range:
			# Already at the physical attack position: the real model command
			# starts stationary. No long unseen move order is issued.
			if crew.mode=="attack" and crew.attack.get("kind","")=="facility" and crew.attack.get("id",-1)==chosen and crew.goal==crew.pos:
				counter_active[crew.id]={"mode":"attack","site":chosen,"goal":crew.pos};return true
			if not g.attack(seat,crew.id,"facility",chosen):return true
			counter_active[crew.id]={"mode":"attack","site":chosen,"goal":crew.pos}
			_op_record(seat,"compact_counter_tower",chosen,crew.id)
			counter_siege_orders.append({"tick":g.ticks,"seat":seat,"site":chosen,"crew":crew.id,"escort":support.map(func(a):return a.id),"visible":true})
			return true
		if _one_step_order(seat,crew,next.goal):
			counter_active[crew.id]={"mode":"move","site":chosen,"goal":next.goal};return true
		if not g.order_move(seat,crew.id,next.goal):return true
		counter_active[crew.id]={"mode":"move","site":chosen,"goal":next.goal}
		counter_moves.append({"tick":g.ticks,"seat":seat,"site":chosen,"crew":crew.id,"from":crew.pos,"to":next.goal,"escort":support.map(func(a):return a.id)})
		return true
	return false

func _castle_pressure(seat:int,army:Array):
	var g=match_state
	# Exact inherited defender threshold and regroup/counter-screen priority.
	# No tower-specific override when the keep's visible defenders are at
	# least as numerous as the committed army. The inherited action owns it.
	var keep:=_visible_keep(seat,army[0].pos)
	if keep>=0:
		var defenders:=_visible_military(seat,_known_keep_cell(keep),10)
		if defenders>=army.size():
			_stop_owned(seat)
			super._castle_pressure(seat,army);return
	counter_visited[seat]=true
	if _counter_tower(seat,army):return
	_stop_owned(seat)
	super._castle_pressure(seat,army)

func _play(seat:int)->void:
	if not _selected(seat):super._play(seat);return
	counter_visited.erase(seat)
	super._play(seat)
	# Home defense, lost flag/mixed group or any earlier inherited action
	# must not leave our older counter movement/attack running by accident.
	# Do not cancel any *new* inherited command; only stop our tracked order.
	if not counter_visited.has(seat):_stop_owned(seat)
