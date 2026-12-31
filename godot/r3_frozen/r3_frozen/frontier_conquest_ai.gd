extends "res://r3_frozen/frontier_team_ai.gd"
## Optional operational doctrine. Conquest only. Static map-sector scouts,
## actual paid force, legal movement and attack, no hidden opponent intel.
var campaigns:Array=[]
var campaign_orders:Array=[]
func _init(state,human:int=0,seed_value:int=1):
	super(state,human,seed_value)
	for p:Dictionary in state.players:
		campaigns.append({"phase":"expansion","sector":-1,"flag":-1,"cleared":{},"blocked_sector":{},"blocked_flag":{}})
func _enabled()->bool:return match_state.victory_profile=="conquest" and match_state.guild_enabled() and match_state.map.profile_id=="spacious"
func _op_record(seat:int,action:String,target:int,actor:int=-1):
	_record(seat,action,target)
	campaign_orders.append([match_state.ticks,seat,action,target,actor])
func _public_sector(i:int,offset:int=0)->Vector2i:
	# Map radius, predetermined start sectors, and cardinal/axial geometry are
	# fixed public scenario information. A sector waypoint is NOT a live keep.
	return match_state.map.rotate(Vector2i(match_state.map.base_ring-6,offset),match_state.map.seat_turns(i))
func _known_keep_cell(i:int)->Vector2i:
	return match_state.map.rotate(Vector2i(match_state.map.base_ring,0),match_state.map.seat_turns(i))
func _visible_keep(seat:int,origin:Vector2i)->int:
	var choice:=-1;var best:=INF
	var campaign:Dictionary=campaigns[seat]
	for i:int in match_state.map.player_count:
		if match_state.map.seats[i].team==match_state.map.seats[seat].team:continue
		var expected:=_known_keep_cell(i)
		if not match_state._visible(seat,expected):continue
		# Only after ordinary team sight reveals this public candidate cell
		# is the living hostile keep state accessed.
		if match_state.players[i].hp<=0.0:
			campaign.cleared[i]=true;continue
		var rank:=float(match_state.map.distance(origin-expected))
		if rank<best:best=rank;choice=i
	return choice
func _has_visible_supply(seat:int)->bool:
	for f:Dictionary in match_state.outposts:
		if not match_state._visible(seat,f.pos):continue
		if f.owner>=0 and match_state.allied(seat,f.owner):return true
	return false
func _public_flag(seat:int,origin:Vector2i,army_size:int)->int:
	var plan:Dictionary=campaigns[seat]
	var choice:=-1;var best:=INF
	for j:int in match_state.outposts.size():
		var flag:Dictionary=match_state.outposts[j]
		if plan.blocked_flag.get(j,0)>match_state.ticks:continue
		var visible:bool=match_state._visible(seat,flag.pos)
		var hostile:=false
		if visible:
			if flag.owner>=0 and match_state.allied(seat,flag.owner):continue
			hostile=flag.owner>=0
		# Unknown flag state is just an unexplored public location.
		var rank:=float(match_state.map.distance(origin-flag.pos))
		if hostile and army_size<4:rank+=16.0
		for i:int in campaigns.size():
			if i!=seat and i!=human_seat and match_state.allied(seat,i) and campaigns[i].flag==j:rank+=16.0
		if plan.flag==j:rank-=6.0
		rank+=float(posmod(plans[seat].tie+j*137,500))/1000.0
		if rank<best:best=rank;choice=j
	return choice
func _sector(seat:int,origin:Vector2i)->int:
	var plan:Dictionary=campaigns[seat]
	var choice:=-1;var best:=INF
	for i:int in match_state.map.player_count:
		if match_state.map.seats[i].team==match_state.map.seats[seat].team or plan.cleared.has(i):continue
		if plan.blocked_sector.get(i,0)>match_state.ticks:continue
		var rank:=float(match_state.map.distance(origin-_public_sector(i)))
		for j:int in campaigns.size():
			if j!=seat and j!=human_seat and match_state.allied(seat,j) and campaigns[j].sector==i:rank+=12.0
		if plan.sector==i:rank-=8.0
		rank+=float(posmod(plans[seat].tie+i*137,500))/1000.0
		if rank<best:best=rank;choice=i
	return choice
func _threat_order(seat:int,t:Dictionary,point:Vector2i,radius:int)->bool:
	if t.mode=="attack":return true
	var enemy:=_enemy_near(seat,t,point,radius)
	if enemy>=0 and match_state.attack(seat,t.id,"unit",enemy):
		_op_record(seat,"campaign_attack_unit",enemy,t.id);return true
	return false
func _muster(seat:int,army:Array):
	var p:Dictionary=match_state.players[seat]
	for t:Dictionary in army:
		if _threat_order(seat,t,t.pos,9):continue
		if match_state.map.distance(t.pos-p.entry)<=5:continue
		if t.mode=="move" and t.goal==p.entry:continue
		if match_state.order_move(seat,t.id,p.entry):_op_record(seat,"campaign_muster",-1,t.id)
func _expand(seat:int,army:Array):
	var plan:Dictionary=campaigns[seat]
	var j:=_public_flag(seat,army[0].pos,army.size())
	plan.flag=j
	if j<0:
		_muster(seat,army);return
	var f:Dictionary=match_state.outposts[j]
	var visible:bool=match_state._visible(seat,f.pos)
	if visible and f.owner<0 and match_state.claim(seat,j):
		_op_record(seat,"campaign_claim",j);return
	for t:Dictionary in army:
		if _threat_order(seat,t,t.pos,9):continue
		if visible and f.owner>=0 and not match_state.allied(seat,f.owner):
			if match_state.attack(seat,t.id,"outpost",j):
				_op_record(seat,"campaign_attack_flag",j,t.id);continue
		if match_state.map.distance(t.pos-f.pos)<=3 or (t.mode=="move" and t.goal==f.pos):continue
		if match_state.order_move(seat,t.id,f.pos):_op_record(seat,"campaign_scout_flag",j,t.id)
		else:plan.blocked_flag[j]=match_state.ticks+SCOUT_MEMORY_TICKS
func _assault(seat:int,army:Array):
	var plan:Dictionary=campaigns[seat]
	var keep:=_visible_keep(seat,army[0].pos)
	var sector:=keep if keep>=0 else _sector(seat,army[0].pos)
	plan.sector=sector;plan.flag=-1
	if sector<0:
		_expand(seat,army);return
	for t:Dictionary in army:
		if _threat_order(seat,t,t.pos,9):continue
		if keep>=0:
			# A visible keep is the actual attack target; no guessed hidden
			# target or movement bypass. The normal command validates route.
			if match_state.attack(seat,t.id,"keep",keep):
				_op_record(seat,"campaign_attack_keep",keep,t.id);continue
		var accepted:=false
		for offset:int in [0,2,-2]:
			var point:=_public_sector(sector,offset)
			if t.mode=="move" and t.goal==point:accepted=true;break
			if t.pos==point:
				# Sight at this public waypoint normally discovers the keep.
				# Try another public shoulder rather than a speculative attack.
				continue
			if match_state.order_move(seat,t.id,point):
				_op_record(seat,"campaign_scout_sector",sector,t.id);accepted=true;break
		if not accepted:plan.blocked_sector[sector]=match_state.ticks+SCOUT_MEMORY_TICKS
func _play(seat:int)->void:
	if not _enabled():
		super._play(seat);return
	var p:Dictionary=match_state.players[seat]
	_economy(seat,p)
	var army:Array=[]
	for id:int in p.troop_ids:
		var t:Dictionary=match_state.people[id]
		if t.hp>0.0:army.append(t)
	if army.is_empty():return
	var plan:Dictionary=campaigns[seat]
	# Do not feed individual reserve arrivals into an established field
	# defeat. The opening has no losses and still scouts actual flags.
	if army.size()<3 and army.size()<p.troop_ids.size():
		plan.phase="muster";_muster(seat,army);return
	if plan.phase=="muster":
		if army.size()<3:_muster(seat,army);return
		plan.phase="expansion"
	# An earned force of at least four (two initial + ordinary trained
	# army) and actually visible allied supply justify keep operation.
	if plan.phase!="assault" and army.size()>=4 and _has_visible_supply(seat):
		plan.phase="assault"
	if plan.phase=="assault":_assault(seat,army)
	else:_expand(seat,army)
