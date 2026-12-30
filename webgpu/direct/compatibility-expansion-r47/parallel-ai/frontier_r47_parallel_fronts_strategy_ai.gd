extends "res://frontier_r46_parallel_fronts_ai.gd"
## Separate R47 strategy candidate for the qualified V45 parallel geometry.
## All commands pass the inherited native payment/visibility/path/queue gates.
## R46 exact controller admission intentionally does not accept this script.
const STRATEGY_ID:="r47_parallel_front_objective_supply_strategy_v1"
const PARALLEL_NOTE_CAP:=128
var parallel_strategy_receipts:Array=[] # observation only; never a decision input

func update()->void:
	# Inherited update rotates actual seat order, retains 13 native ticks
	# between decisions, excludes human and defeated seats.
	if not _lab_model(match_state):return
	super.update()

func _note_parallel(seat:int,kind:String,detail:Dictionary):
	if parallel_strategy_receipts.size()>=PARALLEL_NOTE_CAP:parallel_strategy_receipts.pop_front()
	var note:Dictionary={"tick":match_state.ticks,"seat":seat,"kind":kind}
	note.merge(detail)
	parallel_strategy_receipts.append(note)

func _canonical(seat:int,c:Vector2i,origin:Vector2i)->Vector2i:
	# V45 seat_local reflection is involutory; inverse ring rotation is
	# mathematically wrong for reflected seat halves.
	if not _lab_model(match_state):return super._canonical(seat,c,origin)
	return match_state.map.seat_local(c-origin,seat)

func _known_keep_cell(i:int)->Vector2i:
	# These are exact public scenario geometry anchors, not live hidden keep
	# state. Inherited _visible_keep queries sight before reading enemy HP.
	if not _lab_model(match_state):return super._known_keep_cell(i)
	return match_state.map.seats[i].keep

func _public_sector(i:int,offset:int=0)->Vector2i:
	# V45 base_ring=0; inherited radial guess sent armies towards the centre.
	# Exact public first artery is entry-to-midline. Use its tested walkable
	# static anchors (near keep) when the target keep is not yet visible.
	if not _lab_model(match_state):return super._public_sector(i,offset)
	var route:Array=match_state.map.artery_paths[i][0]
	var index:=0 if offset==0 else (2 if offset>0 else 4)
	return route[mini(index,route.size()-1)]

func _lane_flags(seat:int)->Array[int]:
	var g=match_state
	var ids:Array[int]=[]
	for r:Array in g.map.artery_paths[seat]:
		var idx:int=g.map.neutral.find(r.back())
		if idx>=0 and not ids.has(idx):ids.append(idx)
	return ids

func _public_flag(seat:int,origin:Vector2i,army_size:int)->int:
	if not _selected(seat):return -1
	var g=match_state
	var lane:Array[int]=_lane_flags(seat)
	var plan:Dictionary=campaigns[seat]
	var choice:=-1
	var best:=INF
	for j:int in g.outposts.size():
		if plan.blocked_flag.get(j,0)>g.ticks:continue
		var flag:Dictionary=g.outposts[j]
		var visible:bool=g._visible(seat,flag.pos)
		var hostile:=false
		if visible:
			if flag.owner>=0 and g.allied(seat,flag.owner):continue
			hostile=flag.owner>=0
		# Only static public lane identity/geometry, own plan and visible
		# flag state contribute. Unseen live owner/HP/stocks are never read.
		var rank:float=float(g.map.distance(origin-flag.pos))
		var lane_index:int=lane.find(j)
		rank+=22.0 if lane_index<0 else (-12.0 if lane_index==0 else -4.0)
		if hostile and army_size<4:rank+=16.0
		for i:int in campaigns.size():
			if i!=seat and i!=human_seat and g.allied(seat,i) and campaigns[i].flag==j:rank+=20.0
		if plan.flag==j:rank-=6.0
		# Mirror-pair stable public objective tie rather than varying seed.
		rank+=float(j)*.0001
		if rank<best:best=rank;choice=j
	return choice

func _sector(seat:int,origin:Vector2i)->int:
	if not _selected(seat):return -1
	var g=match_state
	var plan:Dictionary=campaigns[seat]
	var choice:=-1
	var best:=INF
	for i:int in g.map.player_count:
		if g.map.seats[i].team==g.map.seats[seat].team or plan.cleared.has(i) or plan.blocked_sector.get(i,0)>g.ticks:continue
		var rank:float=float(g.map.distance(origin-_public_sector(i)))
		if i%3==seat%3:rank-=14.0 # own opposing parallel lane
		for j:int in campaigns.size():
			if j!=seat and j!=human_seat and g.allied(seat,j) and campaigns[j].sector==i:rank+=16.0
		if plan.sector==i:rank-=8.0
		rank+=float(i%3)*.0001
		if rank<best:best=rank;choice=i
	return choice

func _guarded_flag(seat:int,j:int)->bool:
	if j!=0:return super._guarded_flag(seat,j)
	# This exact V45 centre owns finite physical stock, unlike former V35.
	# Apply the very same visible ownership, HP and present guard rules.
	var g=match_state
	if not _selected(seat) or g.outposts.is_empty():return false
	var f:Dictionary=g.outposts[0]
	if not g._visible(seat,f.pos) or f.owner!=seat or f.hp<=0. or not _flag_secure(seat,0):return false
	for id:int in g.players[seat].troop_ids:
		var a:Dictionary=g.people[id]
		if not g._visible(seat,a.pos) or a.hp<=0. or a.kind=="siege_crew" or g.map.distance(a.pos-f.pos)>4:continue
		if a.mode=="attack" or (a.mode=="move" and g.map.distance(a.goal-f.pos)>4):continue
		return true
	return false

func _outward_step(seat:int,a:Dictionary,flag:int)->Vector2i:
	# V45 objectives lie on one fixed q=0 frontage. A radial vector from
	# origin points the wrong way on north/south sections, and is zero at
	# centre. Survey the PUBLIC northward frontage and our own half shoulder.
	# No hidden stock rows, kind, live amount or owner used to plan this step.
	if not _selected(seat) or flag<0 or flag>=match_state.outposts.size():return a.pos
	var g=match_state
	var origin:Vector2i=g.outposts[flag].pos
	var heading:Vector2=g.map.world_position(Vector2i(0,-1),1.).normalized()
	var own_side:Vector2=g.map.world_position(g.map.seat_local(Vector2i(1,0),seat),1.).normalized()
	var side_sign:float=signf(heading.cross(own_side))
	var old:Vector2=g.map.world_position(a.pos-origin,1.)
	var choices:Array=[]
	for d:Vector2i in _directions(seat):
		var q:Vector2i=a.pos+d
		if not g._visible(seat,q) or not g._free(q) or g.map.distance(q-origin)>SURVEY_LIMIT or _visible_military(seat,q,5)>0:continue
		var rel:Vector2=g.map.world_position(q-origin,1.)
		var progress:float=rel.dot(heading)
		if progress<=old.dot(heading)+.01:continue
		# Progress along static front, slowly seek the friendly-side shoulder
		# to reveal ordinary local cells; do not target any resource coords.
		var lateral:float=heading.cross(rel)*side_sign
		var shoulder:float=minf(6.,progress*.46)
		choices.append({"cell":q,"score":progress-1.15*absf(lateral-shoulder)})
	choices.sort_custom(func(x,y):return x.score>y.score if not is_equal_approx(x.score,y.score) else _canonical_less(seat,x.cell,y.cell,origin))
	return choices[0].cell if not choices.is_empty() else a.pos

func _centre_departure(seat:int,p:Dictionary,unchanged_workers:Array)->bool:
	var g=match_state
	if not _selected(seat) or seat%3!=1 or satellite_expeditions.has(seat) or retained_guards.has(seat):return false
	if _home_enemy(seat,p) or g.ticks<int(satellite_next_probe.get(seat,0)) or _already_field_worker(seat,p) or not _guarded_flag(seat,0):return false
	var need:Array=_need(seat,p)
	if range(3).all(func(k):return p.bank[k]>=need[k]):return false
	var f:Dictionary=g.outposts[0]
	var seen_rows:=0
	var useful:=false
	for node:int in f.stocks:
		var pile:Dictionary=g.stock[node]
		if not g._visible(seat,pile.pos):continue
		seen_rows+=1
		if pile.owner==seat and pile.left>0 and p.bank[pile.kind]<need[pile.kind]:useful=true
	# Fixed scenario centre has the same six stock slots for both armies.
	# If all are revealed and none useful, do not waste a worker expedition.
	if seen_rows==f.stocks.size() and not useful:return false
	if p.worker_ids.filter(func(id):return g.people[id].hp>0.).size()<5:return false
	# At least one genuinely useful currently visible owned stock, or an
	# honest still-unrevealed field survey is allowed. Never inspect hidden
	# amount/kind. The limited centre may be empty; normal deadline/recall.
	var candidates:Array=[]
	for id:int in unchanged_workers:
		if _spare(seat,p,id):candidates.append(id)
	candidates.sort_custom(func(x,y):var xa:Dictionary=g.people[x];var ya:Dictionary=g.people[y];return xa.mode=="idle" if xa.mode!=ya.mode else x<y)
	if candidates.is_empty():return false
	var worker:int=candidates[0]
	# Preflight parent physical guard choice using tentative controller
	# bookkeeping only. Do not alter actor/stock/bank before accepted order.
	var row:Dictionary={"worker":worker,"flag":0,"phase":"approach","goal":f.pos,"node":-1,"started":g.ticks}
	satellite_expeditions[seat]=row
	var guard:int=_guard_choice(seat,0)
	satellite_expeditions.erase(seat)
	if guard<0:return false
	satellite_next_probe[seat]=g.ticks+PROBE_INTERVAL
	var before:Vector2i=g.people[worker].pos
	if not g.order_move(seat,worker,f.pos):return false
	satellite_expeditions[seat]=row
	retained_guards[seat]={"flag":0,"worker":worker,"guard":guard,"started":g.ticks}
	_note_satellite(seat,"depart",worker,0,{"from":before,"goal":f.pos,"need":need.duplicate(),"centre_new_native_supply":true})
	_retention_log(seat,"retain",retained_guards[seat],{"guard_at":g.people[guard].pos,"visible":g._visible(seat,g.people[guard].pos),"guard_hp":g.people[guard].hp,"flag_at":f.pos,"flag_owner":f.owner,"safety":_flag_secure(seat,0),"worker_goal":g.people[worker].goal})
	_note_parallel(seat,"centre_guarded_supply_departure",{"worker":worker,"guard":guard,"flag":0,"goal":f.pos,"bank":g.bank(seat)})
	return true

func _satellite_tick(seat:int,p:Dictionary,unchanged_workers:Array=[])->bool:
	# Existing owned expedition and two-haul bounds always run first.
	# Centre starts only in a separate otherwise idle boundary. On an
	# actual denied move the normal cooldown prevents another start.
	if not satellite_expeditions.has(seat) and not retained_guards.has(seat) and _centre_departure(seat,p,unchanged_workers):return true
	return super._satellite_tick(seat,p,unchanged_workers)

func _try_recruit(seat:int,p:Dictionary,facility:int,kind:String)->bool:
	# Local lane counter composition only when the actual native fee and
	# original ordinary/claim/protected margins remain affordable.
	# Never replace urgent home defense or specialised paid roles.
	if not _selected(seat):return false
	if kind not in ["spear","bow"] or _home_enemy(seat,p):
		return super._try_recruit(seat,p,facility,kind)
	var g=match_state
	var lane:Array[int]=_lane_flags(seat)
	if lane.is_empty():return super._try_recruit(seat,p,facility,kind)
	var at:Vector2i=g.map.neutral[lane[0]]
	var seen={"spear":0,"bow":0,"horse":0}
	for e:Dictionary in g.people.values():
		if not g._visible(seat,e.pos):continue
		if e.hp<=0. or g.allied(seat,e.seat) or not seen.has(e.kind) or g.map.distance(e.pos-at)>14:continue
		seen[e.kind]+=1
	var ours:Dictionary=_current_force(seat,p)
	var preference:=kind
	if seen.horse>0 and ours.spear<=seen.horse:preference="spear"
	elif seen.spear>=2 and ours.bow<seen.spear:preference="bow"
	else:return super._try_recruit(seat,p,facility,kind)
	if preference==kind:return super._try_recruit(seat,p,facility,kind)
	var fee:Array=g.unit_spec(preference).cost
	if not _afford(p,fee,MatchState.CLAIM_PRICE) or not _afford(p,fee,budget.get(seat,[0,0,0])):return super._try_recruit(seat,p,facility,kind)
	# One inherited attempt; no second direct train, no fee change.
	var before:Array=g.bank(seat)
	var accepted:bool=super._try_recruit(seat,p,facility,preference)
	if accepted:
		# Actual accepted queue may be parent's legitimate cheaper fallback.
		var queue:Array=g.sites[facility].queue.duplicate(true)
		_note_parallel(seat,"visible_lane_counter_recruit",{"requested":kind,"preferred":preference,"seen":seen,"before":before,"after":g.bank(seat),"queue":queue,"facility":facility,"lane":lane[0]})
	return accepted
