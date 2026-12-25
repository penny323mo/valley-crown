extends "res://frontier_v13_high_marches_match_rev_b.gd"
## High Marches paid forward recruitment, distinct successor.
## No free resources, new stock, new cap, keep, or map changes.
const SETTLEMENT_PROFILE:="v13_high_marches_frontier_settlement_model_v3"
const MARCHES_SETTLEMENT_IDS:={6:"v13_high_marches_frontier_settlement_model_6p_v3"}
const SETTLEMENT_KIND:="frontier_settlement"
const SETTLEMENT_SPEC={"cost":[50,70,20],"seconds":18.0,"hp":190.0,"unit":""}
const SETTLEMENT_MAX_RADIUS:=7
const SETTLEMENT_MIN_RADIUS:=4
const SETTLEMENT_FOUNDER_RADIUS:=9
const LOCAL_WORKER_TICKS:=120
signal local_worker_born(owner:int,site:int,worker:int)
var _settlement_boot:=false
var settlement_scope:=false
# Diagnostic tape only, never read by decisions or save state.
var settlement_events:Array=[]
func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
	if count!=6 or requested_development!=SETTLEMENT_PROFILE or requested_layout_identity!=MARCHES_SETTLEMENT_IDS.get(count,""):return false
	_settlement_boot=true;settlement_scope=false
	var ok:=super.setup(count,profile,map_profile,resource_profile,landscape_profile,requested_settlement,map_pattern,OPEN_MODEL_PROFILE,OPEN_MODEL_IDS[count])
	_settlement_boot=false
	if not ok:return false
	settlement_events.clear()
	role_masks[SETTLEMENT_KIND]=role_masks["storehouse"].duplicate()
	open_identity=requested_layout_identity;roster_identity=requested_layout_identity
	satellite_layout_identity=requested_layout_identity+"-fields"
	development_profile=SETTLEMENT_PROFILE;settlement_scope=true
	return settlement_enabled()
func openlands_enabled()->bool:
	if _settlement_boot:return super.openlands_enabled()
	return settlement_scope and open_ready and MARCHES_SETTLEMENT_IDS.get(players.size(),"")==open_identity and map.get_script()==OpenMap and map.mirror_layout_id==OpenMap.OPENLANDS_IDS.get(players.size(),"") and development_profile==SETTLEMENT_PROFILE and economy_profile=="grand_estates_realm" and victory_profile=="conquest" and map.profile_id=="stronghold" and map.resource_profile=="belt" and map.landscape_profile=="plain" and map.resource_pattern==0 and valley_compact_hall_combat_enabled()
func settlement_enabled()->bool:return settlement_scope and roster_enabled() and role_masks.has(SETTLEMENT_KIND)
func _log_settlement(seat:int,kind:String,site:int,extra:Dictionary={}):
	var row:Dictionary={"tick":ticks,"seat":seat,"kind":kind,"site":site,"bank":bank(seat)}
	row.merge(extra);settlement_events.append(row)
func settlement_slot(seat:int)->int:
	# The last real site is a historical reservation even if now hidden.
	for i:int in range(sites.size()-1,-1,-1):
		if sites[i].owner==seat and sites[i].kind==SETTLEMENT_KIND:return i
	return -1
func _slot_available(seat:int)->bool:
	var i:=settlement_slot(seat)
	if i<0:return true
	var s:Dictionary=sites[i]
	# Do not free a hidden slot based on secret destruction.
	return _visible(seat,outposts[s.frontier_flag].pos) and site_footprint(SETTLEMENT_KIND,s.pos).all(func(c):return _visible(seat,c)) and s.hp<=0. and s.get("ruined",false)
func frontier_flag_secure(seat:int,flag:int)->bool:
	if not settlement_enabled() or not _can_order(seat) or flag<=0 or flag>=outposts.size():return false
	var f:Dictionary=outposts[flag]
	if not _visible(seat,f.pos):return false
	return f.owner==seat and f.hp>0. and not _flag_contested(flag)
func _found_flag(seat:int,center:Vector2i)->int:
	var choice:=-1;var distance:=999
	for i:int in range(1,outposts.size()):
		var d:int=map.distance(center-outposts[i].pos)
		if d<SETTLEMENT_MIN_RADIUS or d>SETTLEMENT_MAX_RADIUS or not frontier_flag_secure(seat,i):continue
		if d<distance:choice=i;distance=d
	return choice
func _building_spec(kind:String)->Dictionary:
	return SETTLEMENT_SPEC if kind==SETTLEMENT_KIND and settlement_enabled() else super._building_spec(kind)
func foundation_size(kind:String,legacy_pad:bool=false)->Vector2:
	return STOREHOUSE_DIMS if kind==SETTLEMENT_KIND and settlement_enabled() else super.foundation_size(kind,legacy_pad)
func settlement_own_state(seat:int)->Dictionary:
	if not settlement_enabled() or seat<0 or seat>=players.size():return {}
	var i:=settlement_slot(seat)
	if i<0:return {"site":-1,"available":_slot_available(seat)}
	var s:Dictionary=sites[i];var flag:int=s.frontier_flag
	if not _visible(seat,outposts[flag].pos) or not site_footprint(SETTLEMENT_KIND,s.pos).all(func(c):return _visible(seat,c)):return {"site":i,"flag":flag,"status":"unobserved"}
	return {"site":i,"flag":flag,"pos":s.pos,"status":"ruined" if s.hp<=0. else ("ready" if s.done and frontier_flag_secure(seat,flag) else ("contested" if s.done else "founding")),"hp":s.hp,"remaining":s.remaining,"builder":s.builder,"pending":s.local_pending,"left":s.local_left}
func found_settlement(seat:int,worker:int,flag:int,center:Vector2i)->bool:
	return _found_flag(seat,center)==flag and flag>0 and build_open(seat,worker,SETTLEMENT_KIND,center)
func build_open(seat:int,worker:int,kind:String,center:Vector2i)->bool:
	if kind!=SETTLEMENT_KIND:return super.build_open(seat,worker,kind,center)
	var a:=_actor(seat,worker,true);var flag:=_found_flag(seat,center)
	if not settlement_enabled() or a.is_empty() or a.mode=="build" or a.cargo>0 or flag<1 or players[seat].age<2 or not _slot_available(seat) or map.distance(a.pos-outposts[flag].pos)>SETTLEMENT_FOUNDER_RADIUS:return false
	return super.build_open(seat,worker,kind,center)
func _build_site(a:Dictionary,kind:String,center:Vector2i,pad:int)->bool:
	if kind!=SETTLEMENT_KIND:return super._build_site(a,kind,center,pad)
	var seat:int=a.seat;var flag:=_found_flag(seat,center)
	if pad>=0 or flag<1 or not _slot_available(seat) or not settlement_enabled() or players[seat].age<2 or a.cargo>0 or a.mode=="build" or map.distance(a.pos-outposts[flag].pos)>SETTLEMENT_FOUNDER_RADIUS:return false
	var footprint:=site_footprint(kind,center)
	if not footprint.all(func(q):return _visible(seat,q) and _free(q) and not live_flag_stock_at(q)):return false
	for b:Dictionary in people.values():
		if b.hp>0. and b.pos in footprint:return false
	for q:Vector2i in footprint:blockers[q]=true
	var contacts:=site_contact(kind,center).filter(func(q):return _visible(seat,q) and _free(q))
	if contacts.size()<2 or not _open_routes_survive(players[seat].entry,seat,contacts,2):
		for q:Vector2i in footprint:blockers.erase(q)
		return false
	var path:=_repair_path(seat,a.pos,contacts)
	var before:=bank(seat)
	if path.is_empty() or not _pay(seat,SETTLEMENT_SPEC.cost):
		for q:Vector2i in footprint:blockers.erase(q)
		return false
	deployment_dirty=true
	var i:=sites.size()
	sites.append({"owner":seat,"kind":kind,"pos":center,"exit":path.goal,"legacy_pad":false,"remaining":SETTLEMENT_SPEC.seconds,"builder":a.id,"queue":[],"done":false,"hp":SETTLEMENT_SPEC.hp,"frontier_flag":flag,"local_pending":false,"local_left":0,"ruined":false,"foundation_payment":{"tick":ticks,"founder":a.id,"before":before,"after":bank(seat)},"local_order":{},"local_history":[]})
	_keep_path(a,path);a.job=i;a.mode="build"
	_log_settlement(seat,"paid_foundation",i,{"flag":flag,"worker":a.id,"from":a.pos,"center":center,"before":before,"after":bank(seat),"fee":SETTLEMENT_SPEC.cost.duplicate()})
	return true
func _ready_site(seat:int,i:int,require_done:bool=true)->bool:
	if not settlement_enabled() or not _can_order(seat) or i<0 or i>=sites.size():return false
	var s:Dictionary=sites[i]
	if s.kind!=SETTLEMENT_KIND or s.owner!=seat or not _visible(seat,s.pos):return false
	if s.hp<=0. or s.ruined or (require_done and not s.done) or not frontier_flag_secure(seat,s.frontier_flag):return false
	return site_footprint(SETTLEMENT_KIND,s.pos).all(func(c):return _visible(seat,c))
func resume_construction(seat:int,worker:int,site_id:int)->bool:
	if site_id<0 or site_id>=sites.size() or sites[site_id].kind!=SETTLEMENT_KIND:return super.resume_construction(seat,worker,site_id)
	var a:=_actor(seat,worker,true);var s:Dictionary=sites[site_id]
	if a.is_empty() or a.mode=="build" or a.cargo>0 or s.done or not _ready_site(seat,site_id,false) or map.distance(a.pos-outposts[s.frontier_flag].pos)>SETTLEMENT_FOUNDER_RADIUS:return false
	var prior:Dictionary=people.get(s.builder,{})
	if not prior.is_empty() and prior.hp>0. and prior.mode=="build" and prior.job==site_id:return false
	var path:=_repair_path(seat,a.pos,site_contact(SETTLEMENT_KIND,s.pos))
	if not _keep_path(a,path):return false
	s.builder=worker;s.exit=path.goal;a.job=site_id;a.mode="build";_log_settlement(seat,"resume_foundation",site_id,{"worker":worker});return true
func _work_build(a:Dictionary):
	if a.job<0 or a.job>=sites.size() or sites[a.job].kind!=SETTLEMENT_KIND:super._work_build(a);return
	var s:Dictionary=sites[a.job]
	if s.done:return
	if s.hp<=0. or s.builder!=a.id or a.cargo>0:_clear_path(a);a.mode="idle";a.job=-1;return
	# Contest or current sight interruption pauses actual work (no progress).
	if not _ready_site(a.seat,a.job,false):return
	var contacts:=site_contact(SETTLEMENT_KIND,s.pos)
	if not a.goal in contacts or not _visible(a.seat,a.goal) or not _free(a.goal) or (a.pos!=a.goal and (a.cursor>=a.path.size() or not _visible(a.seat,a.path[a.cursor]) or not _free(a.path[a.cursor]))):
		var path:=_repair_path(a.seat,a.pos,contacts)
		if not _keep_path(a,path,false):_halt_construction(a,s);return
		s.exit=path.goal
	var i:int=a.job
	super._work_build(a)
	if s.done:_log_settlement(a.seat,"foundation_completed",i,{"worker":a.id,"pos":a.pos,"flag":s.frontier_flag})
func cancel_settlement(seat:int,i:int)->bool:
	# Explicit own currently visible abandonment. Paid cost forfeited;
	# do not allow a hidden destruction probe through this command.
	if not settlement_enabled() or not _can_order(seat) or i<0 or i>=sites.size():return false
	var s:Dictionary=sites[i]
	if s.kind!=SETTLEMENT_KIND or s.owner!=seat or not _visible(seat,s.pos) or s.hp<=0.:return false
	_destroy_house(i);return true
func _local_reservations(seat:int)->int:
	return sites.filter(func(s):return s.owner==seat and s.kind==SETTLEMENT_KIND and s.hp>0. and s.local_pending).size()
func hire_worker(seat:int)->bool:
	if not settlement_enabled():return super.hire_worker(seat)
	if not _can_order(seat) or worker_population(seat)+_local_reservations(seat)>=worker_cap(seat):return false
	return super.hire_worker(seat)
func hire_local_worker(seat:int,i:int)->bool:
	if not _ready_site(seat,i):return false
	var s:Dictionary=sites[i];var p:Dictionary=players[seat]
	if s.local_pending or worker_population(seat)+int(p.worker_ready>0)+_local_reservations(seat)>=worker_cap(seat):return false
	var before:=bank(seat)
	if not _pay(seat,WORKER_COST):return false
	s.local_pending=true;s.local_left=LOCAL_WORKER_TICKS
	s.local_order={"tick":ticks,"before":before,"after":bank(seat),"elapsed":0,"worked":0}
	_log_settlement(seat,"paid_local_worker",i,{"before":before,"after":bank(seat),"fee":WORKER_COST.duplicate()})
	return true
func cancel_local_worker(seat:int,i:int)->bool:
	if not settlement_enabled() or not _can_order(seat) or i<0 or i>=sites.size():return false
	var s:Dictionary=sites[i]
	if s.kind!=SETTLEMENT_KIND or s.owner!=seat or not _visible(seat,s.pos) or s.hp<=0. or not s.local_pending:return false
	_finish_local_order(s,"cancelled",-1,s.pos);_log_settlement(seat,"cancelled_local_worker",i);return true
func _finish_local_order(s:Dictionary,outcome:String,id:int,at:Vector2i):
	if not s.local_pending:return
	s.local_history.append({"order":s.local_order.duplicate(true),"outcome":outcome,"worker":id,"pos":at,"tick":ticks})
	s.local_pending=false;s.local_left=0;s.local_order={}
func _hire_tick():
	super._hire_tick()
	if not settlement_enabled():return
	for i:int in sites.size():
		var s:Dictionary=sites[i]
		if s.kind!=SETTLEMENT_KIND or s.hp<=0. or not s.local_pending:continue
		s.local_order.elapsed+=1
		if not _ready_site(s.owner,i):continue
		if s.local_left>0:s.local_left-=1;s.local_order.worked+=1
		if s.local_left>0:continue
		# Real shared living cap and current visible free physical contact.
		# An already paid blocked queue remains pending, no free duplicate.
		var seat:int=s.owner
		if worker_population(seat)>=worker_cap(seat):continue
		for c:Vector2i in site_contact(SETTLEMENT_KIND,s.pos):
			if not _visible(seat,c) or not _free(c) or people.values().any(func(a):return a.hp>0. and a.pos==c):continue
			var id:=_spawn(seat,"worker",c)
			players[seat].worker_ids.append(id)
			_finish_local_order(s,"born",id,c)
			_log_settlement(seat,"local_worker_born",i,{"worker":id,"pos":c})
			local_worker_born.emit(seat,i,id);break
func _target(kind:String,index:int)->Dictionary:
	if kind=="facility" and index>=0 and index<sites.size() and sites[index].kind==SETTLEMENT_KIND:
		var s:Dictionary=sites[index]
		return {"data":s,"owner":s.owner,"pos":s.pos} if settlement_enabled() and s.hp>0. and _live(s.owner) else {}
	return super._target(kind,index)
func _estate_farm_target(kind:String,target:Dictionary)->bool:
	return (kind=="facility" and target.data.kind==SETTLEMENT_KIND and settlement_enabled()) or super._estate_farm_target(kind,target)
func attack(seat:int,id:int,kind:String,target_id:int)->bool:
	if kind!="facility" or target_id<0 or target_id>=sites.size() or sites[target_id].kind!=SETTLEMENT_KIND:return super.attack(seat,id,kind,target_id)
	var a:=_actor(seat,id);var s:Dictionary=sites[target_id]
	if a.is_empty() or a.kind=="worker" or not _visible(seat,s.pos) or not site_footprint(SETTLEMENT_KIND,s.pos).all(func(c):return _visible(seat,c)) or allied(seat,s.owner) or s.hp<=0. or not _live(s.owner):return false
	var target:=_target(kind,target_id)
	if target.is_empty():return false
	if not _keep_path(a,_repair_path(seat,a.pos,_attack_land(kind,target,unit_spec(a.kind)))):return false
	a.attack={"kind":kind,"id":target_id};a.mode="attack";return true
func _attack_tick(a:Dictionary):
	var order:Dictionary=a.attack
	if order.get("kind","")=="facility" and order.id>=0 and order.id<sites.size() and sites[order.id].kind==SETTLEMENT_KIND:
		var s:Dictionary=sites[order.id]
		if not _visible(a.seat,s.pos) or not site_footprint(SETTLEMENT_KIND,s.pos).all(func(c):return _visible(a.seat,c)) or s.hp<=0. or allied(a.seat,s.owner) or not _live(s.owner) or not _free(a.pos):
			a.mode="idle";_clear_path(a);return
		var target:=_target("facility",order.id);var spec:=unit_spec(a.kind)
		if not _attack_in_range("facility",target,spec,a.pos):
			if not _attack_in_range("facility",target,spec,a.goal) or not _visible(a.seat,a.goal) or not _free(a.goal) or a.cursor>=a.path.size() or not _visible(a.seat,a.path[a.cursor]) or not _free(a.path[a.cursor]):
				if not _keep_path(a,_repair_path(a.seat,a.pos,_attack_land("facility",target,spec)),false):a.mode="idle";_clear_path(a);return
			_walk(a,spec.speed);return
	super._attack_tick(a)
func _destroy_house(i:int):
	if i<0 or i>=sites.size() or sites[i].kind!=SETTLEMENT_KIND:super._destroy_house(i);return
	var s:Dictionary=sites[i]
	if s.ruined:return
	s.hp=0.;s.ruined=true
	_finish_local_order(s,"destroyed",-1,s.pos)
	for q:Vector2i in site_footprint(SETTLEMENT_KIND,s.pos):blockers.erase(q)
	deployment_dirty=true
	var a:Dictionary=people.get(s.builder,{})
	if not a.is_empty() and a.mode=="build" and a.job==i:_clear_path(a);a.mode="idle";a.job=-1
	s.builder=-1
	_log_settlement(s.owner,"settlement_destroyed",i,{"flag":s.frontier_flag})
func _lose_outpost(j:int):
	var owner:int=outposts[j].owner
	if owner>=0:
		for i:int in sites.size():
			var s:Dictionary=sites[i]
			if s.owner==owner and s.kind==SETTLEMENT_KIND and s.frontier_flag==j and not s.ruined:_destroy_house(i)
	super._lose_outpost(j)
func _lose_keep(seat:int):
	for i:int in sites.size():
		if sites[i].owner==seat and sites[i].kind==SETTLEMENT_KIND and not sites[i].ruined:_destroy_house(i)
	super._lose_keep(seat)
