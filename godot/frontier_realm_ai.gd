extends "res://frontier_conquest_ai.gd"
## Explicit Realm doctrine for actual Stronghold/Belt/Estate, independent of former V2.
## A real paid Age III and a mixed field army plus a physical supply guard
## justify planned keep assault. No victory protection or new model command.
var civic_orders:Array=[]
var budget:Dictionary={}
var supply:Array=[]
var committed:Dictionary={}
var siege_proofs:Array=[]
var military_receipts:Array=[]
var market_receipts:Array=[]
var civic_receipts:Array=[]
func _init(state,human:int=0,seed_value:int=1):
	super(state,human,seed_value)
	for p:Dictionary in state.players:supply.append({"flag":-1,"guard":-1,"reported":false})
func _enabled()->bool:return match_state.economy_profile=="grand_estates_realm" and match_state.victory_profile=="conquest" and match_state.map.profile_id=="stronghold" and match_state.map.resource_profile=="belt"
func _op_record(seat:int,action:String,target:int,actor:int=-1):
	super._op_record(seat,action,target,actor)
	if action!="campaign_attack_keep" or not _enabled():return
	# Capture the pre-existing actual policy evidence after an accepted legal
	# keep command; never use these diagnostics to make a decision.
	var flag:int=supply[seat].flag;var guard:int=supply[seat].guard
	var troops:Array=committed.get(seat,[])
	var guard_dist:int=match_state.map.distance(match_state.people[guard].pos-match_state.outposts[flag].pos) if flag>=0 and guard>=0 else -1
	siege_proofs.append({"tick":match_state.ticks,"seat":seat,"target":target,"actor":actor,"age":match_state.players[seat].age,
		"flag":flag,"guard":guard,"guard_dist":guard_dist,"secure":_flag_secure(seat,flag),
		"army":troops.size(),"spear":troops.any(func(t):return t.kind=="spear"),"bow":troops.any(func(t):return t.kind=="bow"),
		"visible_keep":match_state._visible(seat,_known_keep_cell(target))})
func _civic(seat:int,action:String,target:int):
	_record(seat,action,target);civic_orders.append([match_state.ticks,seat,action,target,match_state.bank(seat)])
func _afford(p:Dictionary,cost:Array,reserve:Array=[0,0,0])->bool:
	return range(3).all(func(k):return p.bank[k]>=cost[k]+reserve[k])
# The current 4P native model deliberately retains defeated seat actors
# for exact checkpoint history. They no longer advance, are not genuine
# threats and must not block a living bot's economy or supply. Match
# the original ordinary visible-force/enemy selector's existing liveness
# test, only on exact R50. Other historical model behavior is preserved.
func _r50_defeated_contact(a:Dictionary)->bool:
	var g=match_state
	return not g._live(int(a.seat)) and g.get_script()!=null and g.get_script().resource_path=="res://frontier_r50_timber_reserved_contacts_candidate.gd" and g.has_method("r76_research_scope") and g.r76_research_scope()

func _visible_force(seat:int)->Dictionary:
	var counts:Dictionary=super._visible_force(seat)
	if not _enabled():return counts
	counts["armour"]=0;counts["siege_crew"]=0
	for u:Dictionary in match_state.r435_exposed_people():
		if match_state.allied(seat,u.seat) or not match_state._visible(seat,u.pos) or _r50_defeated_contact(u):continue
		if u.hp>0 and u.kind in ["armour","siege_crew"]:counts[u.kind]+=1
	return counts
func _current_force(seat:int,p:Dictionary)->Dictionary:
	var counts:Dictionary=super._current_force(seat,p)
	if not _enabled():return counts
	counts["armour"]=0;counts["siege_crew"]=0
	for id:int in p.troop_ids:
		var u:Dictionary=match_state.people[id]
		if u.hp>0 and u.kind in ["armour","siege_crew"]:counts[u.kind]+=1
	return counts
func _owned_facility(seat:int,kind:String)->int:
	for i:int in match_state.sites.size():
		var site:Dictionary=match_state.sites[i]
		if site.owner==seat and site.kind==kind and site.get("hp",1.0)>0:return i
	return -1
func _paid_role(seat:int,p:Dictionary,site:int,kind:String,proof:Dictionary)->bool:
	if site<0:return false
	var facility:Dictionary=match_state.sites[site];var spec:Dictionary=match_state.unit_spec(kind)
	if spec.is_empty() or not facility.done or not facility.queue.is_empty() or facility.get("hp",1.0)<=0 or not _afford(p,spec.cost):return false
	var before:Array=match_state.bank(seat)
	if not match_state.train(seat,site,kind):return false
	_record(seat,"train",site)
	military_receipts.append({"tick":match_state.ticks,"seat":seat,"kind":kind,"site":site,"before":before,"after":match_state.bank(seat),"proof":proof})
	return true
func _paid_civic(seat:int,kind:String,target:int,before:Array,cost:Array):
	_civic(seat,kind,target)
	civic_receipts.append({"tick":match_state.ticks,"seat":seat,"kind":kind,"target":target,"before":before,"after":match_state.bank(seat),"cost":cost})
func _home_enemy(seat:int,p:Dictionary)->bool:
	for e:Dictionary in match_state.r435_exposed_people():
		if e.hp<=0.0 or e.kind=="worker" or match_state.allied(seat,e.seat) or not match_state._visible(seat,e.pos) or _r50_defeated_contact(e):continue
		if match_state.map.distance(e.pos-p.entry)<=14:return true
	return false
func _workers(seat:int,p:Dictionary)->Array:
	var ids:Array=[]
	for mode:String in ["idle","gather"]:
		for id:int in p.worker_ids:
			var a:Dictionary=match_state.people[id]
			if a.hp<=0.0 or a.mode!=mode or a.cargo>0:continue
			if a.mode=="gather" and a.job>=0:
				var s:Dictionary=match_state.stock[a.job]
				if s.has("farm_site") or s.has("woodlot_site"):continue
			ids.append(id)
	return ids
func _plot(seat:int,p:Dictionary,kind:String)->int:
	var ids:=_workers(seat,p)
	if ids.is_empty():return -1
	for c:Vector2i in match_state.map.area(p.keep,18):
		if match_state.map.distance(c-p.keep)<6 or not match_state.home_survey[seat].has(c) or not match_state._visible(seat,c):continue
		# Preserve the previously qualified home-settlement policy. Realm
		# human forward construction remains legal; AI still chooses only
		# fully local actual civic/workshop plots, as before open building.
		# Charter is experimental and separately qualified; preserve its tested policy.
		if match_state.economy_profile=="grand_estates_realm" and _enabled() and not match_state.site_footprint(kind,c).all(func(cell):return match_state.home_survey[seat].has(cell)):continue
		for id:int in ids:
			if match_state.build_open(seat,id,kind,c):return match_state.sites.size()-1
	return -1
func _farm(p:Dictionary)->int:
	for i:int in match_state.sites.size():
		var s:Dictionary=match_state.sites[i]
		if s.owner==p.seat and s.kind=="farm" and s.hp>0:return i
	return -1
func _assign_farm(seat:int,p:Dictionary,idx:int):
	if idx<0:return
	var site:Dictionary=match_state.sites[idx]
	if not site.done or site.hp<=0 or not match_state._visible(seat,site.pos):return
	var crop:int=site.crop
	var assigned:int=p.worker_ids.filter(func(id):return match_state.people[id].hp>0 and match_state.people[id].mode=="gather" and match_state.people[id].job==crop).size()
	if assigned>=match_state.farm_capacity():return
	var candidates:=_workers(seat,p)
	var preferred:Array=[]
	for id:int in candidates:
		var a:Dictionary=match_state.people[id]
		if a.mode=="idle" or (a.job>=0 and match_state.stock[a.job].kind==0):preferred.append(id)
	for id:int in candidates:
		if not preferred.has(id):preferred.append(id)
	for id:int in preferred:
		if match_state.gather(seat,id,crop):
			_civic(seat,"realm_farm_work",crop);return
func _sum(a:Array,b:Array)->Array:return [a[0]+b[0],a[1]+b[1],a[2]+b[2]]
func _secure_escort(seat:int,p:Dictionary)->Dictionary:
	var flag:int=supply[seat].flag;var guard:int=supply[seat].guard
	if not _flag_secure(seat,flag) or guard<0 or not p.troop_ids.has(guard):return {}
	var unit:Dictionary=match_state.people[guard]
	if unit.hp<=0 or unit.kind=="siege_crew" or match_state.map.distance(unit.pos-match_state.outposts[flag].pos)>4:return {}
	var army:Array=[]
	for id:int in p.troop_ids:
		var u:Dictionary=match_state.people[id]
		if id!=guard and u.hp>0 and u.kind!="siege_crew":army.append(u)
	if army.size()<4 or not army.any(func(u):return u.kind=="spear") or not army.any(func(u):return u.kind=="bow"):return {}
	return {"flag":flag,"guard":guard,"escort":army.size(),"age":p.age}
func _reserve_need(seat:int,p:Dictionary,field:int,farm:int,workshop:int)->Dictionary:
	var guild:Dictionary=match_state.guild_own_state(seat)
	if field<3:return {"kind":"","cost":[0,0,0]}
	if guild.age==1 and guild.age_left==0 and match_state.age2_available(seat):return {"kind":"age2","cost":MatchState.AGE2_COST}
	if guild.age==2 and farm<0:return {"kind":"farm","cost":MatchState.ESTATE_FARM_SPEC.cost}
	if guild.age==2 and farm>=0 and match_state.guild_available(seat,farm):return {"kind":"guild","cost":MatchState.GUILD_COST}
	if match_state.worker_population(seat)<8 and p.worker_ready==0:return {"kind":"hire","cost":MatchState.WORKER_COST}
	if p.age==3 and field>=5:
		var escort:=_secure_escort(seat,p)
		if not escort.is_empty():
			var own:=_current_force(seat,p)
			if workshop<0:return {"kind":"workshop","cost":_sum(match_state.SIEGE_WORKSHOP_SPEC.cost,match_state.SIEGE_CREW_SPEC.cost),"proof":escort}
			if own.siege_crew==0 and match_state.sites[workshop].done and match_state.sites[workshop].queue.is_empty():return {"kind":"siege_crew","cost":match_state.SIEGE_CREW_SPEC.cost,"proof":escort}
			if not match_state.sites[workshop].done:return {"kind":"workshop_wait","cost":match_state.SIEGE_CREW_SPEC.cost,"proof":escort}
	return {"kind":"","cost":[0,0,0]}
func _market_help(seat:int,p:Dictionary,goal:Array)->bool:
	var deficit:=-1
	for k:int in 3:
		if p.bank[k]>=goal[k]:continue
		var visible_stock:=false
		for n:Dictionary in match_state.stock:
			if n.owner==seat and n.kind==k and n.left>0 and match_state._visible(seat,n.pos):visible_stock=true;break
		if not visible_stock:deficit=k;break
	if deficit<0:return false
	var site:=_owned_facility(seat,"market")
	if site<0:
		if p.age<2 or not _afford(p,match_state.MARKET_SPEC.cost):return false
		var from:=-1
		for k:int in 3:
			if k!=deficit and p.bank[k]>=goal[k]+40+match_state.MARKET_SPEC.cost[k]:from=k;break
		if from<0:return false
		var before:Array=match_state.bank(seat)
		var f:=_plot(seat,p,"market")
		if f<0:return false
		_civic(seat,"realm_market",f)
		market_receipts.append({"tick":match_state.ticks,"seat":seat,"kind":"market","before":before,"after":match_state.bank(seat),"site":f})
		return true
	var m:Dictionary=match_state.sites[site]
	if not m.done or not m.market_order.is_empty():return false
	for from:int in 3:
		if from==deficit or p.bank[from]<goal[from]+40:continue
		var before:Array=match_state.bank(seat)
		if match_state.market_trade(seat,site,from,deficit):
			_civic(seat,"realm_market_trade",site)
			market_receipts.append({"tick":match_state.ticks,"seat":seat,"kind":"exchange","before":before,"after":match_state.bank(seat),"site":site,"quote":m.market_order.duplicate()})
			return true
	return false
func _balance(seat:int,p:Dictionary,goal:Array):
	var stock_by:Array=[[],[],[]];var counts:Array=[0,0,0]
	for n:Dictionary in match_state.stock:
		if n.owner!=seat or n.left<=0 or n.has("farm_site") or n.has("woodlot_site") or not match_state._visible(seat,n.pos):continue
		stock_by[n.kind].append(n.id)
	for id:int in p.worker_ids:
		var a:Dictionary=match_state.people[id]
		if a.hp<=0 or a.mode!="gather" or a.job<0:continue
		var n:Dictionary=match_state.stock[a.job]
		if n.owner==seat and n.left>0 and not n.has("farm_site") and not n.has("woodlot_site"):counts[n.kind]+=1
	var need:Array=[0,0,0]
	for k:int in 3:
		if stock_by[k].is_empty():continue
		need[k]=clampi(1+ceili(float(maxi(goal[k]-p.bank[k],0))/40.0),1,4)
	var wanted:=-1;var deficit:=0
	for k:int in 3:
		if need[k]-counts[k]>deficit:wanted=k;deficit=need[k]-counts[k]
	if wanted<0:return
	for id:int in _workers(seat,p):
		var a:Dictionary=match_state.people[id]
		if a.mode!="idle":
			if a.phase!="seek" or a.work>0.0 or a.job<0:continue
			var n:Dictionary=match_state.stock[a.job]
			if n.kind==wanted or counts[n.kind]<=need[n.kind]:continue
		var chosen:=-1;var rank:=INF
		for sid:int in stock_by[wanted]:
			var node:Dictionary=match_state.stock[sid];var busy:=0
			for oid:int in p.worker_ids:
				var o:Dictionary=match_state.people[oid]
				if o.hp>0 and o.mode=="gather" and o.job==sid:busy+=1
			var score:float=match_state.map.distance(a.pos-node.pos)+5.0*busy
			if score<rank:rank=score;chosen=sid
		if chosen>=0 and match_state.gather(seat,id,chosen):_civic(seat,"castle_balance",chosen);return
func _try_recruit(seat:int,p:Dictionary,facility:int,kind:String)->bool:
	if not _enabled():return super._try_recruit(seat,p,facility,kind)
	var price:Dictionary=match_state.unit_spec(kind)
	if price.is_empty():return false
	if budget.has(seat) and not _afford(p,price.cost,budget[seat]):return false
	return super._try_recruit(seat,p,facility,kind)
func _economy(seat:int,p:Dictionary)->void:
	if not _enabled():super._economy(seat,p);return
	budget.erase(seat)
	var barracks:=_owned_facility(seat,"barracks");var stable:=_owned_facility(seat,"stable");var farm:=_farm(p)
	var workshop:int=match_state.siege_workshop(seat);var market:=_owned_facility(seat,"market")
	for site:int in [barracks,stable,farm,workshop,market]:
		if site>=0:_resume_facility(seat,p,site)
	var ours:=_current_force(seat,p);var their:=_visible_force(seat)
	var field:int=ours.spear+ours.bow+ours.horse+ours.armour
	var ordinary:int=ours.spear+ours.bow+ours.horse
	var urgent:=_home_enemy(seat,p)
	if barracks<0:
		if _afford(p,MatchState.BUILD.barracks.cost):barracks=_try_facility(seat,p,"barracks")
		_balance(seat,p,MatchState.BUILD.barracks.cost);return
	if not match_state.sites[barracks].done:
		_balance(seat,p,MatchState.AGE2_COST);return
	_assign_farm(seat,p,farm)
	var plan:Dictionary=_reserve_need(seat,p,field,farm,workshop) if not urgent else {"kind":"","cost":[0,0,0]}
	var cost:Array=plan.cost
	var action:String=plan.kind
	if action!="":
		budget[seat]=cost.duplicate()
		if _afford(p,cost):
			var civic_before:Array=match_state.bank(seat)
			match action:
				"age2":
					if match_state.begin_age2(seat):_paid_civic(seat,"realm_age2",0,civic_before,MatchState.AGE2_COST)
				"farm":
					var f:=_plot(seat,p,"farm")
					if f>=0:farm=f;_paid_civic(seat,"realm_farm",f,civic_before,MatchState.ESTATE_FARM_SPEC.cost)
				"guild":
					if match_state.begin_guild(seat,farm):_paid_civic(seat,"realm_age3",farm,civic_before,MatchState.GUILD_COST)
				"hire":
					if match_state.hire_worker(seat):_paid_civic(seat,"realm_hire",match_state.worker_population(seat),civic_before,MatchState.WORKER_COST)
				"workshop":
					var before:Array=match_state.bank(seat)
					var f:=_plot(seat,p,"siege_workshop")
					if f>=0:
						workshop=f;_civic(seat,"realm_workshop",f)
						military_receipts.append({"tick":match_state.ticks,"seat":seat,"kind":"workshop","site":f,"before":before,"after":match_state.bank(seat),"proof":plan.proof})
				"siege_crew":
					_paid_role(seat,p,workshop,"siege_crew",plan.proof)
		elif action in ["farm","guild","workshop","siege_crew"]:_market_help(seat,p,cost)
		_balance(seat,p,cost)
	else:
		_balance(seat,p,[55,70,35])
	_assign_farm(seat,p,farm)
	plan=_reserve_need(seat,p,field,farm,workshop) if not urgent else {"kind":"","cost":[0,0,0]}
	budget.erase(seat)
	if plan.kind!="":budget[seat]=plan.cost.duplicate()
	# No new paid commitment if a critical civic fee is currently reserved.
	# Ordinary visible counter and urgent defense are affordable real choices.
	if match_state.valley_compact_hall_combat_enabled() and stable<0 and ordinary>=3 and not urgent and match_state.sites.any(func(s):return s.owner==seat and s.kind=="stable" and s.get("ruined",false)):
		if _afford(p,MatchState.BUILD.stable.cost,budget.get(seat,[0,0,0])):
			var before:Array=match_state.bank(seat)
			stable=_try_facility(seat,p,"stable")
			if stable>=0:_paid_civic(seat,"compact_stable_rebuild",stable,before,MatchState.BUILD.stable.cost);return
	if their.siege_crew>0 and ours.horse<their.siege_crew:
		if stable>=0 and _afford(p,MatchState.UNIT.horse.cost,budget.get(seat,[0,0,0])):
			if _paid_role(seat,p,stable,"horse",{"visible_siege":their.siege_crew}):return
		elif stable<0 and _afford(p,_sum(MatchState.BUILD.stable.cost,MatchState.UNIT.horse.cost),budget.get(seat,[0,0,0])):
			stable=_try_facility(seat,p,"stable")
			if stable>=0:return
	if p.age>=2 and their.bow>=2 and ours.armour<2 and ordinary>=3 and _afford(p,match_state.ARMOUR_SPEC.cost,budget.get(seat,[0,0,0])):
		if _paid_role(seat,p,barracks,"armour",{"visible_bow":their.bow,"age":p.age,"ordinary_field":ordinary}):return
	var preference:="spear" if ours.spear<=ours.bow else "bow"
	if their.horse*2>ours.spear:preference="spear"
	elif their.spear*2>ours.bow:preference="bow"
	# Preserve mixed ordinary force for defense/escort rather than replacing it.
	if field<9 and (urgent or plan.kind=="" or field<4):
		_try_recruit(seat,p,barracks,preference)
	budget.erase(seat)
func _flag_secure(seat:int,j:int)->bool:
	if j<0 or j>=match_state.outposts.size():return false
	var f:Dictionary=match_state.outposts[j]
	if not match_state._visible(seat,f.pos) or f.owner<0 or not match_state.allied(seat,f.owner):return false
	for e:Dictionary in match_state.r435_exposed_people():
		if e.hp<=0 or e.kind=="worker" or match_state.allied(seat,e.seat) or not match_state._visible(seat,e.pos) or _r50_defeated_contact(e):continue
		if match_state.map.distance(e.pos-f.pos)<=4:return false
	return true
func _supply_guard(seat:int,army:Array)->int:
	var plan:Dictionary=supply[seat]
	var j:int=plan.flag
	if not _flag_secure(seat,j):
		j=-1;var best:=INF
		for i:int in match_state.outposts.size():
			if not _flag_secure(seat,i):continue
			var rank:=float(match_state.map.distance(army[0].pos-match_state.outposts[i].pos))
			if rank<best:best=rank;j=i
		plan.flag=j;plan.guard=-1;plan.reported=false
	if j<0:return -1
	var at:Vector2i=match_state.outposts[j].pos
	var id:int=plan.guard
	if not army.any(func(t):return t.id==id):
		var best:=INF;id=-1
		for t:Dictionary in army:
			var rank:=float(match_state.map.distance(t.pos-at))
			if rank<best:best=rank;id=t.id
		plan.guard=id;plan.reported=false
	if id<0:return -1
	var guard:Dictionary=match_state.people[id]
	if match_state.map.distance(guard.pos-at)>4:
		if guard.mode!="attack" and not (guard.mode=="move" and guard.goal==at):
			if match_state.order_move(seat,id,at):_op_record(seat,"castle_supply_march",j,id)
		return id
	if not plan.reported:
		_op_record(seat,"castle_supply_hold",j,id);plan.reported=true
	_threat_order(seat,guard,at,5)
	return id
func _defend_home(seat:int,army:Array)->int:
	var p:Dictionary=match_state.players[seat]
	if not _home_enemy(seat,p):return -1
	var selected:=-1;var rank:=INF
	for t:Dictionary in army:
		var distance:=float(match_state.map.distance(t.pos-p.entry))
		if distance<=18 and distance<rank:selected=t.id;rank=distance
	if selected<0:return -1
	var t:Dictionary=match_state.people[selected]
	if t.mode=="attack":return selected
	var enemy:=_enemy_near(seat,t,p.entry,14)
	if enemy>=0 and match_state.attack(seat,t.id,"unit",enemy):
		_op_record(seat,"castle_home_defend",enemy,t.id)
	return selected
# Compact Valley only. A nearby live visible production site is a tactical
# opportunity before the keep assault. No free troops, hidden-state strategy,
# omniscient path, or alternate victory. Caller retains guard/escort doctrine.
func _compact_hall_raid(seat:int,t:Dictionary)->bool:
	if not match_state.valley_compact_hall_combat_enabled() or t.hp<=0.0 or t.kind=="worker":return false
	if _enemy_near(seat,t,t.pos,4)>=0:return false
	var chosen:=-1
	var best:=999
	for i:int in match_state.sites.size():
		var s:Dictionary=match_state.sites[i]
		if not match_state._combat_hall(s.kind) or match_state.allied(seat,s.owner) or not match_state._visible(seat,s.pos):continue
		if s.get("hp",0.0)<=0.0 or not match_state._live(s.owner):continue
		var distance:int=match_state.map.distance(t.pos-s.pos)
		if distance>8:continue
		if distance<best:chosen=i;best=distance
	if chosen<0:return false
	if t.mode=="attack" and t.attack.get("kind","")=="facility" and t.attack.get("id",-1)==chosen:return true
	if not match_state.attack(seat,t.id,"facility",chosen):return false
	_op_record(seat,"compact_hall_raid",chosen,t.id)
	return true
func _crew_immediate_danger(seat:int,t:Dictionary)->bool:
	return _enemy_near(seat,t,t.pos,2)>=0

func _castle_pressure(seat:int,army:Array):
	var keep:=_visible_keep(seat,army[0].pos)
	if keep<0:_assault(seat,army);return
	var pos:=_known_keep_cell(keep);var defenders:=0
	for e:Dictionary in match_state.r435_exposed_people():
		if match_state.allied(seat,e.seat) or not match_state._visible(seat,e.pos) or _r50_defeated_contact(e):continue
		if e.hp>0 and e.kind!="worker" and match_state.map.distance(e.pos-pos)<=10:defenders+=1
	var flag:int=supply[seat].flag
	if defenders>army.size()+1 and _flag_secure(seat,flag):
		var rally:Vector2i=match_state.outposts[flag].pos
		for t:Dictionary in army:
			if match_state.map.distance(t.pos-rally)<=3 or (t.mode=="move" and t.goal==rally):continue
			if match_state.order_move(seat,t.id,rally):_op_record(seat,"realm_regroup",flag,t.id)
		return
	if defenders>=army.size():
		for t:Dictionary in army:
			if t.mode=="attack":continue
			var e:=_enemy_near(seat,t,pos,10)
			if e>=0 and match_state.attack(seat,t.id,"unit",e):_op_record(seat,"castle_field_screen",e,t.id)
		return
	# Actual visible keep and lawful direct structure command. Ordinary
	# escort engages visible nearby defenders; crew stays building-focused
	# unless threatened at immediate close range.
	var compact_raid_sent:=false
	for t:Dictionary in army:
		if t.kind!="siege_crew":
			if _threat_order(seat,t,t.pos,9):continue
			if not compact_raid_sent and _compact_hall_raid(seat,t):compact_raid_sent=true;continue
		else:
			if _crew_immediate_danger(seat,t) and _flag_secure(seat,flag):
				var home:Vector2i=match_state.outposts[flag].pos
				if match_state.order_move(seat,t.id,home):_op_record(seat,"realm_crew_regroup",flag,t.id);continue
			if t.mode=="attack" and t.attack.kind=="keep" and t.attack.id==keep:continue
		if match_state.attack(seat,t.id,"keep",keep):_op_record(seat,"campaign_attack_keep",keep,t.id)
func _play(seat:int)->void:
	if not _enabled():super._play(seat);return
	var p:Dictionary=match_state.players[seat]
	_economy(seat,p)
	var army:Array=[]
	for id:int in p.troop_ids:
		var t:Dictionary=match_state.people[id]
		if t.hp>0:army.append(t)
	if army.is_empty():return
	var home_guard:=_defend_home(seat,army)
	var mobile:Array=army.filter(func(t):return t.id!=home_guard)
	if mobile.is_empty():return
	if mobile.size()<3 and army.size()<p.troop_ids.size():
		_muster(seat,mobile);return
	# Castle readiness is a doctrine decision, not a game immunity:
	# opponents are legally free to attack any keep at any time.
	if p.age==3 and mobile.size()>=5:
		var guardable:Array=mobile.filter(func(t):return t.kind!="siege_crew")
		if guardable.is_empty():return
		var guard:=_supply_guard(seat,guardable)
		var attackers:Array=mobile.filter(func(t):return t.id!=guard)
		var mixed:bool=attackers.any(func(t):return t.kind=="spear") and attackers.any(func(t):return t.kind=="bow")
		var f:int=supply[seat].flag
		if guard>=0 and attackers.size()>=4 and mixed and _flag_secure(seat,f) and match_state.map.distance(match_state.people[guard].pos-match_state.outposts[f].pos)<=4:
			committed[seat]=attackers
			_castle_pressure(seat,attackers)
			committed.erase(seat);return
		if guard>=0:
			_expand(seat,attackers);return
	_expand(seat,mobile)
