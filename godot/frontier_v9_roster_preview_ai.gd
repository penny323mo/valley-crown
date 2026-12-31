extends "res://frontier_realm_compact_fortified_sequential_ai.gd"
## Explicit candidate AI only. Existing paid military/civic economy and
## campaign claim remain authoritative. No old controller/store changes.
const RosterModel=preload("res://frontier_v9_roster_lab_match.gd")
const OpenModel=preload("res://frontier_v9_openlands_roster_match.gd")
func _lab_model(g)->bool:
	return (g.get_script()==RosterModel or g.get_script()==OpenModel) and g.roster_enabled() and g.satellite_enabled()
const FIELD_NEED_FLOOR:=[100,120,50]
const EXPEDITION_LIMIT:=1000
const SURVEY_LIMIT:=24
const PROBE_INTERVAL:=130
var satellite_expeditions:Dictionary={}
var satellite_next_probe:Dictionary={}
var satellite_orders:Array=[] # diagnostic only; except real delivered callback marks matching order
var satellite_receipts:Array=[] # observations, not inputs

func _init(state,human:int=0,seed_value:int=1):
	super(state,human,seed_value)
	if _lab_model(state):state.satellite_delivered.connect(_observe_satellite_delivery)

func _selected(seat:int)->bool:
	return super._enabled() and _lab_model(match_state) and match_state._can_order(seat) and seat!=human_seat

func _observe_doctrines():
	# Exact R205 inherited observation, substitute explicit subtype only.
	var g=match_state
	if not _lab_model(g):return
	for seat:int in doctrine_pending.keys():
		var row:Dictionary=doctrine_pending[seat]
		var p:Dictionary=g.players[seat]
		if p.charter_pending==row.choice and p.charter_site==row.site:continue
		var outcome:="completed" if p.charter_choice==row.choice else "cancelled"
		doctrine_observed.append({"tick":g.ticks,"seat":seat,"kind":outcome,"site":row.site,"choice":row.choice,"paid_tick":row.tick,"ready":row.ready})
		doctrine_pending.erase(seat)

func _timber(seat:int)->Dictionary:
	# Preserve R205 old finite/managed accounting. Do not let hidden new
	# satellite node existence or hidden balance become an economy signal.
	var g=match_state
	if not _lab_model(g):return super._timber(seat)
	var finite:=0;var managed:=0;var cargo:=0;var unknown:=false
	for s:Dictionary in g.stock:
		if g.satellite_fields.has(s.id) and not g._visible(seat,s.pos):continue
		if s.owner!=seat or s.kind!=1:continue
		if not g._visible(seat,s.pos):unknown=true;continue
		if s.has("woodlot_site"):managed+=s.left
		else:finite+=s.left
	for id:int in g.players[seat].worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0:continue
		if not g._visible(seat,a.pos):unknown=true;continue
		if a.cargo>0 and a.material==1:cargo+=a.cargo
	return {"finite":finite,"managed":managed,"cargo":cargo,"unknown":unknown}

func _observe_satellite_delivery(seat:int,worker:int,node:int,kind:int,amount:int,at:Vector2i):
	satellite_receipts.append({"tick":match_state.ticks,"seat":seat,"worker":worker,"node":node,"kind":kind,"amount":amount,"at":at})
	# Real receipt releases the first expedition reservation; parent policy
	# may keep a productive ordinary gatherer or retask it afterwards.
	if satellite_expeditions.has(seat):
		var row:Dictionary=satellite_expeditions[seat]
		if row.worker==worker and row.get("node",-1)==node:
			satellite_expeditions.erase(seat)
			satellite_next_probe[seat]=match_state.ticks+PROBE_INTERVAL

func _workers(seat:int,p:Dictionary)->Array:
	var ids:Array=super._workers(seat,p)
	if not _selected(seat) or not satellite_expeditions.has(seat):return ids
	# One accepted exploration task at a time, reservation lasts at most one
	# genuine receipt or a deadline. Standard emergency resume can still take
	# the empty worker through its own direct priority path.
	var who:int=satellite_expeditions[seat].worker
	return ids.filter(func(id):return id!=who)

func _need(seat:int,p:Dictionary)->Array:
	var goal:Dictionary=_ordinary_goal(seat,p)
	return [maxi(FIELD_NEED_FLOOR[0],goal.goal[0]),maxi(FIELD_NEED_FLOOR[1],goal.goal[1]),maxi(FIELD_NEED_FLOOR[2],goal.goal[2])]

func _satellite_first_flag()->int:return 1

func _guarded_flag(seat:int,j:int)->bool:
	var g=match_state
	if j<_satellite_first_flag() or j>=g.outposts.size():return false
	var f:Dictionary=g.outposts[j]
	if not g._visible(seat,f.pos) or f.owner!=seat or f.hp<=0. or not _flag_secure(seat,j):return false
	for id:int in g.players[seat].troop_ids:
		var a:Dictionary=g.people[id]
		if not g._visible(seat,a.pos) or a.hp<=0. or a.kind=="siege_crew" or g.map.distance(a.pos-f.pos)>4:continue
		if a.mode=="move" and g.map.distance(a.goal-f.pos)>4:continue
		if a.mode=="attack":continue
		return true
	return false

func _spare(seat:int,p:Dictionary,id:int)->bool:
	var g=match_state;var a:Dictionary=g.people[id]
	if a.hp<=0. or a.cargo>0 or not g._visible(seat,a.pos):return false
	if a.mode=="idle":return true
	if a.mode!="gather" or a.phase!="seek" or a.work>0. or a.job<0 or a.job>=g.stock.size():return false
	var s:Dictionary=g.stock[a.job]
	if not g._visible(seat,s.pos) or s.owner!=seat or s.source>=0 or s.has("farm_site") or s.has("woodlot_site"):return false
	# Only spare redundant ordinary home collector; never managed crops or
	# sole source of that resource, never interrupt timed loading.
	return p.worker_ids.any(func(other):
		if other==id:return false
		var w:Dictionary=g.people[other]
		if w.hp<=0. or w.mode!="gather" or w.job<0 or w.job>=g.stock.size():return false
		var pile:Dictionary=g.stock[w.job]
		return g._visible(seat,pile.pos) and pile.owner==seat and pile.source<0 and pile.kind==s.kind and pile.left>0)

func _already_field_worker(seat:int,p:Dictionary)->bool:
	var g=match_state
	return p.worker_ids.any(func(id):
		var a:Dictionary=g.people[id]
		return a.hp>0. and (a.has("satellite_origin") or (a.mode=="gather" and g.satellite_fields.has(a.job))))

func _note_satellite(seat:int,kind:String,worker:int,flag:int,extra:Dictionary={}):
	var g=match_state
	var row:Dictionary={"tick":g.ticks,"seat":seat,"kind":kind,"worker":worker,"flag":flag,"bank":g.bank(seat)}
	row.merge(extra)
	satellite_orders.append(row)
	_record(seat,"satellite_"+kind,extra.get("node",flag))

func _finish_expedition(seat:int,row:Dictionary,recall:bool):
	var g=match_state
	var a:Dictionary=g.people.get(row.worker,{})
	if recall and not a.is_empty() and a.hp>0. and a.cargo==0 and a.mode in ["idle","move","gather"] and (a.mode!="move" or a.goal==row.goal) and (a.mode!="gather" or a.job==row.get("node",-1)):
		if g.order_move(seat,a.id,g.players[seat].entry):_note_satellite(seat,"return",a.id,row.flag,{"from":a.pos,"goal":g.players[seat].entry})
		elif g._visible(seat,a.pos) and g._free(a.pos) and g.order_move(seat,a.id,a.pos):_note_satellite(seat,"stop",a.id,row.flag,{"from":a.pos,"goal":a.pos})
	satellite_expeditions.erase(seat)
	satellite_next_probe[seat]=g.ticks+PROBE_INTERVAL

func _visible_choice(seat:int,worker:int,j:int,need:Array)->bool:
	var g=match_state;var a:Dictionary=g.people[worker];var f:Dictionary=g.outposts[j]
	var choices:Array=[]
	for node:int in f.stocks:
		var s:Dictionary=g.stock[node]
		# Public positions only as visibility query; never read a hidden
		# amount, owner, field kind or contact for planning.
		if not g._visible(seat,s.pos):continue
		if not g.satellite_fields.has(node) or s.owner!=seat or s.left<=0 or g.players[seat].bank[s.kind]>=need[s.kind]:continue
		if _visible_military(seat,s.pos,5)>0:continue
		choices.append({"node":node,"gap":need[s.kind]-g.players[seat].bank[s.kind],"distance":g.map.distance(a.pos-s.pos)})
	choices.sort_custom(func(x,y):return x.gap>y.gap if x.gap!=y.gap else (x.distance<y.distance if x.distance!=y.distance else _canonical_less(seat,g.stock[x.node].pos,g.stock[y.node].pos,f.pos)))
	for item:Dictionary in choices:
		var node:int=item.node
		if not g.gather(seat,worker,node):continue
		var row:Dictionary=satellite_expeditions[seat]
		row.phase="gather";row.node=node;row.goal=a.goal
		_note_satellite(seat,"gather",worker,j,{"node":node,"from":a.pos,"goal":a.goal,"left":g.stock[node].left,"need":need.duplicate(),"visible":true})
		return true
	return false

func _outward_step(seat:int,a:Dictionary,flag:int)->Vector2i:
	var g=match_state
	var origin:Vector2i=g.outposts[flag].pos
	var heading:Vector2=g.map.world_position(origin,1.).normalized()
	var old:Vector2=g.map.world_position(a.pos-origin,1.)
	var dirs:Array=g.map.HEX_DIRS if g.map.hex else g.map.SQUARE_DIRS
	var choices:Array=[]
	for d:Vector2i in dirs:
		var q:Vector2i=a.pos+d
		if not g._visible(seat,q) or not g._free(q) or g.map.distance(q-origin)>SURVEY_LIMIT or _visible_military(seat,q,5)>0:continue
		var rel:Vector2=g.map.world_position(q-origin,1.)
		if rel.dot(heading)<=old.dot(heading)+.01:continue
		choices.append({"cell":q,"score":rel.dot(heading)-1.5*absf(rel.cross(heading))})
	choices.sort_custom(func(x,y):return x.score>y.score if not is_equal_approx(x.score,y.score) else _canonical_less(seat,x.cell,y.cell,origin))
	return choices[0].cell if not choices.is_empty() else a.pos

func _satellite_tick(seat:int,p:Dictionary,unchanged_workers:Array=[])->bool:
	var g=match_state
	if not _selected(seat):return false
	var need:=_need(seat,p)
	if satellite_expeditions.has(seat):
		var row:Dictionary=satellite_expeditions[seat]
		var a:Dictionary=g.people.get(row.worker,{})
		# Existing priority orders may have preempted the worker. Abandon
		# reservation rather than overwrite a real paid build or home order.
		if a.is_empty() or a.hp<=0. or a.mode in ["build","repair"] or (a.mode=="move" and a.goal!=row.goal) or (a.mode=="gather" and (row.phase!="gather" or a.job!=row.node)):
			_finish_expedition(seat,row,false);return false
		if g.ticks-row.started>EXPEDITION_LIMIT or _home_enemy(seat,p) or not _guarded_flag(seat,row.flag):
			_finish_expedition(seat,row,true);return false
		if a.cargo>0 or (row.phase=="gather" and a.mode=="gather"):return false
		if a.mode=="move" and a.pos!=a.goal:return false
		if range(3).all(func(k):return p.bank[k]>=need[k]):
			_finish_expedition(seat,row,true);return false
		if _visible_choice(seat,a.id,row.flag,need):return true
		var target:=_outward_step(seat,a,row.flag)
		if target==a.pos:
			_finish_expedition(seat,row,true);return false
		if g.order_move(seat,a.id,target):
			row.phase="survey";row.goal=target
			_note_satellite(seat,"survey",a.id,row.flag,{"from":a.pos,"goal":target,"visible":true})
			return true
		_finish_expedition(seat,row,true);return false
	if _home_enemy(seat,p) or g.ticks<int(satellite_next_probe.get(seat,0)) or _already_field_worker(seat,p) or range(3).all(func(k):return p.bank[k]>=need[k]):return false
	var living:int=p.worker_ids.filter(func(id):return g.people[id].hp>0.).size()
	if living<5:return false
	satellite_next_probe[seat]=g.ticks+PROBE_INTERVAL
	var spare:Array=[]
	for id:int in unchanged_workers:
		if _spare(seat,p,id):spare.append(id)
	spare.sort_custom(func(x,y):
		var xa:Dictionary=g.people[x];var ya:Dictionary=g.people[y]
		return xa.mode=="idle" if xa.mode!=ya.mode else x<y)
	if spare.is_empty():return false
	var flags:Array=[]
	for j:int in range(_satellite_first_flag(),g.outposts.size()):
		if _guarded_flag(seat,j):flags.append(j)
	if flags.is_empty():return false
	var a:Dictionary=g.people[spare[0]]
	flags.sort_custom(func(x,y):
		var dx:int=g.map.distance(a.pos-g.outposts[x].pos);var dy:int=g.map.distance(a.pos-g.outposts[y].pos)
		return dx<dy if dx!=dy else _canonical_less(seat,g.outposts[x].pos,g.outposts[y].pos,p.entry))
	for j:int in flags:
		var f:Dictionary=g.outposts[j]
		# Normal ordinary move to an actually visible friendly public flag;
		# later survey steps are adjacent and visible. Do not precompute a
		# route to hidden resource coordinates or manufacture a scout result.
		if not g.order_move(seat,a.id,f.pos):continue
		satellite_expeditions[seat]={"worker":a.id,"flag":j,"phase":"approach","goal":f.pos,"node":-1,"started":g.ticks}
		_note_satellite(seat,"depart",a.id,j,{"from":a.pos,"goal":f.pos,"need":need.duplicate(),"visible":true})
		return true
	return false

func _economy(seat:int,p:Dictionary)->void:
	if not _selected(seat):return
	var g=match_state
	var before:Dictionary={}
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		before[id]=[a.mode,a.job,a.goal,a.cargo,a.work]
	var money:Array=g.bank(seat)
	super._economy(seat,p)
	# No new departure may undo a same-boundary accepted ordinary purchase
	# or retask. An existing survey can wait until next ordinary boundary.
	if money!=g.bank(seat):return
	var unchanged:Array=[]
	for id:int in p.worker_ids:
		if not before.has(id):continue
		var a:Dictionary=g.people[id]
		if before[id]==[a.mode,a.job,a.goal,a.cargo,a.work]:unchanged.append(id)
	_satellite_tick(seat,p,unchanged)
