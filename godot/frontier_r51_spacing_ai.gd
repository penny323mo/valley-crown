extends "res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd"
## Exact new model gate only. Existing V19 paid strategic behavior is
## inherited; old AI, controllers and codecs remain untouched.
const SpacingModel=preload("res://frontier_r50_timber_reserved_contacts_candidate.gd")
func _lab_model(g)->bool:
	return g!=null and g.get_script()==SpacingModel and g.players.size()==4 and g.open_identity==SpacingModel.OPEN_MODEL_IDS[4] and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and g.traffic_scope() and g.throughput_scope()

## Separate source candidate: only existing expansion decisions may use
## visible-contact tactical reform; all exact existing model fences stay.
const TacticalReform=preload("res://frontier_r66_tactical_regroup.gd")
var tactical_reform
var _reform_visited:Dictionary={}
func _init(state,human:int=0,seed_value:int=1):
	super(state,human,seed_value)
	tactical_reform=TacticalReform.new(state)
func _play(seat:int)->void:
	# Clear the expansion retreat intention when overriding home defence
	# becomes necessary; inherited home/paid logic still owns this update.
	if tactical_reform!=null and _selected(seat) and _home_enemy(seat,match_state.players[seat]):
		tactical_reform.cancel(seat)
	_reform_visited.erase(seat)
	super._play(seat)
	if tactical_reform!=null and not _reform_visited.has(seat):tactical_reform.cancel(seat)
func _expand(seat:int,army:Array):
	if _selected(seat) and not _home_enemy(seat,match_state.players[seat]) and tactical_reform!=null:
		_reform_visited[seat]=true
		var protected_guard:int=-1
		# Protected worker-expedition guard is not moved by this feature.
		if retained_guards.has(seat):protected_guard=int(retained_guards[seat].guard)
		var supply_guard:int=int(supply[seat].guard)
		var mobile:Array=army.filter(func(t):return t.hp>0. and t.seat==seat and t.kind!="worker" and t.id!=protected_guard and t.id!=supply_guard)
		if tactical_reform.tick(seat,mobile,Callable(self,"_op_record")):return
	super._expand(seat,army)

## Paid population growth is deliberately subordinate to every inherited
## purchase, defense, charter, recovery and secure siege decision.
const CompetitiveGrowth=preload("res://frontier_r76_competitive_growth.gd")
const R76ResearchPolicy=preload("res://frontier_r76_research_ai_policy.gd")
var competitive_growth=CompetitiveGrowth.new()
func _economy(seat:int,p:Dictionary)->void:
	var g=match_state
	var before:Array=g.bank(seat)
	var worker_before:Dictionary={}
	if _selected(seat):
		for id:int in p.worker_ids:
			var a:Dictionary=g.people[id]
			worker_before[id]=[a.mode,a.job,a.phase,a.goal,a.cargo,a.work]
	super._economy(seat,p)
	if not _selected(seat) or before!=g.bank(seat):return
	if _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat):return
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field<4 or p.age<2:return
	var reserve:Dictionary=_reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat))
	if reserve.kind!="" or (budget.has(seat) and budget[seat]!=[0,0,0]):return
	# Retention of the ordinary preferred recruit + claim fee, even when
	# the inherited bank did not spend because production was busy.
	var surplus_reserve:Array=ordinary.goal.duplicate()
	var unchanged:Array=[]
	for id:int in _workers(seat,p):
		var a:Dictionary=g.people[id]
		if worker_before.has(id) and worker_before[id]==[a.mode,a.job,a.phase,a.goal,a.cargo,a.work]:
			unchanged.append(id)
	# Record actual current worker commands immediately before this lower
	# priority growth step, not its diagnostic tape (never decision input).
	var before_growth:Dictionary={}
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		before_growth[id]=[a.mode,a.job,a.phase,a.goal,a.cargo,a.work,a.cursor,a.pace]
	var old_ready:int=p.worker_ready
	var old_sites:int=g.sites.size()
	competitive_growth.tick(g,seat,p,ordinary.field,surplus_reserve,unchanged,Callable(self,"_op_record"))
	# Only the last unused economy decision may consider research. No
	# same-step spending or competing hire/build/resume/idle reassignment.
	if before!=g.bank(seat) or old_ready!=p.worker_ready or old_sites!=g.sites.size():return
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if before_growth.get(id)!=[a.mode,a.job,a.phase,a.goal,a.cargo,a.work,a.cursor,a.pace]:return
	R76ResearchPolicy.consider(self,seat,p,before,surplus_reserve)

# R201 resource-aware frontier: a real paid neutral objective can be more
# valuable than the nearest flag when our own ordinary economy is short.
# Pure additional ranking; no new orders, prices, resources, visibility,
# unit/stock placements, or persistent strategic state.
const R201_MIN_ARMY:=3
const R201_MAX_EXTRA_STEPS:=8
const R201_MIN_SHORTFALL:=24
const R201_MIN_ALTERNATE_GAIN:=24
const R201_MIN_STOCK:=32
var r201_pending_frontier:Dictionary={} # may explain a real accepted command only
var r201_frontier_orders:Array=[] # bounded observation, never decision input

func _r201_neutral_safe(seat:int,j:int)->bool:
	var g=match_state
	if j<0 or j>=g.outposts.size():return false
	var f:Dictionary=g.outposts[j]
	if not g._visible(seat,f.pos) or f.owner!=-1:return false
	if campaigns[seat].blocked_flag.get(j,0)>g.ticks:return false
	for a:Dictionary in g.people.values():
		if g.allied(seat,a.seat) or not g._visible(seat,a.pos):continue
		if a.hp>0. and a.kind!="worker" and g.map.distance(a.pos-f.pos)<=9:return false
	return true

func _r201_owned_supply(seat:int,material:int)->Dictionary:
	var g=match_state
	var available:=0
	for s:Dictionary in g.stock:
		if s.owner!=seat or s.kind!=material:continue
		if not g._visible(seat,s.pos):return {"known":false}
		# A captured pocket is useful only with its actual physical guard;
		# otherwise this controller cannot safely transfer a worker there.
		if s.source>=0 and not _guarded_flag(seat,s.source):continue
		available+=int(s.left)
	for id:int in g.players[seat].worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp>0. and a.material==material and a.cargo>0:available+=int(a.cargo)
	return {"known":true,"amount":available}

func _r201_visible_resource_offer(seat:int,j:int,shortfalls:Array)->Dictionary:
	var g=match_state
	var f:Dictionary=g.outposts[j]
	var available:Array=[0,0,0]
	for id:int in f.stocks:
		if id<0 or id>=g.stock.size():continue
		var s:Dictionary=g.stock[id]
		if not g._visible(seat,s.pos):continue
		if s.owner!=-1 or s.source!=j or s.kind<0 or s.kind>2 or s.left<R201_MIN_STOCK:continue
		available[s.kind]+=int(s.left)
	var gain:=0
	for m:int in range(3):gain+=mini(int(shortfalls[m]),int(available[m]))
	return {"amount":available,"gain":gain}

func _public_flag(seat:int,origin:Vector2i,army_size:int)->int:
	var ordinary:int=super._public_flag(seat,origin,army_size)
	r201_pending_frontier.erase(seat)
	var g=match_state
	if ordinary<0 or not _selected(seat) or army_size<R201_MIN_ARMY:return ordinary
	var p:Dictionary=g.players[seat]
	if p.age<2 or _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat):return ordinary
	if not _afford(p,MatchState.CLAIM_PRICE) or not _r201_neutral_safe(seat,ordinary):return ordinary
	# Existing commitment has priority: never thrash an ordinary march,
	# claim, retreat or assault plan for a marginal resource advantage.
	var committed_flag:int=campaigns[seat].flag
	for id:int in p.troop_ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0.:continue
		if a.mode=="attack" or g.map.distance(a.pos-g.outposts[ordinary].pos)<=4:return ordinary
		if committed_flag>=0 and committed_flag<g.outposts.size() and a.mode=="move" and a.goal==g.outposts[committed_flag].pos:return ordinary
	var needs:Array=_need(seat,p)
	var deficits:Array=[0,0,0]
	for m:int in range(3):
		var supply_now:Dictionary=_r201_owned_supply(seat,m)
		if not supply_now.get("known",false):continue
		# Retain ordinary training/claim demand, but count actual existing
		# available material before treating a transient low bank as scarcity.
		var funds_after_claim:int=int(p.bank[m])-int(MatchState.CLAIM_PRICE[m])
		var shortage:=maxi(0,int(needs[m])-funds_after_claim-int(supply_now.amount))
		if shortage>=R201_MIN_SHORTFALL:deficits[m]=shortage
	if deficits==[0,0,0]:return ordinary
	var base_offer:Dictionary=_r201_visible_resource_offer(seat,ordinary,deficits)
	var near_distance:int=g.map.distance(origin-g.outposts[ordinary].pos)
	var selected_flag:=ordinary
	var selected_score:=int(base_offer.gain)
	var selected_offer:Dictionary=base_offer
	var selected_distance:=near_distance
	# Existing public grid ranks the objectives. No hidden path probe; the
	# original native campaign must still accept its own legal order/claim.
	for j:int in g.outposts.size():
		if j==ordinary or not _r201_neutral_safe(seat,j):continue
		var ally_committed:=false
		for i:int in campaigns.size():
			if i!=seat and i!=human_seat and g.allied(seat,i) and campaigns[i].flag==j:ally_committed=true
		if ally_committed:continue
		var distance:int=g.map.distance(origin-g.outposts[j].pos)
		if distance>near_distance+R201_MAX_EXTRA_STEPS:continue
		var offer:Dictionary=_r201_visible_resource_offer(seat,j,deficits)
		# Require enough visible material benefit to justify the detour.
		var score:int=int(offer.gain)-maxi(0,distance-near_distance)*3
		if score<base_offer.gain+R201_MIN_ALTERNATE_GAIN or score<=selected_score:continue
		selected_flag=j;selected_score=score;selected_offer=offer;selected_distance=distance
	if selected_flag!=ordinary:
		r201_pending_frontier[seat]={"tick":g.ticks,"seat":seat,"ordinary_flag":ordinary,"resource_flag":selected_flag,"ordinary_distance":near_distance,"chosen_distance":selected_distance,"visible_offer":selected_offer.amount,"visible_ordinary_offer":base_offer.amount,"actual_shortfalls":deficits,"actual_bank":g.bank(seat),"actual_claim_price":MatchState.CLAIM_PRICE.duplicate(),"net_gain":selected_score-int(base_offer.gain)}
	return selected_flag

func _op_record(seat:int,action:String,target:int,actor:int=-1):
	super._op_record(seat,action,target,actor)
	if action not in ["campaign_scout_flag","campaign_claim"]:return
	var row:Dictionary=r201_pending_frontier.get(seat,{})
	if row.is_empty() or row.tick!=match_state.ticks or row.resource_flag!=target:return
	# Only the existing accepted native command can enter this tape.
	var receipt:Dictionary=row.duplicate(true)
	receipt["action"]=action;receipt["actor"]=actor;receipt["bank_after_native_command"]=match_state.bank(seat)
	if r201_frontier_orders.size()>=128:r201_frontier_orders.pop_front()
	r201_frontier_orders.append(receipt)
	r201_pending_frontier.erase(seat)
