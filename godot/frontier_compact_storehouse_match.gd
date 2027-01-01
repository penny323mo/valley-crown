extends "res://frontier_team_match.gd"
## Distinct compact model subclass. No existing Match/codec/title change.
## Real paid storage building, ordinary physical cargo only.
signal storehouse_delivered(owner:int,worker:int,site:int,stock_id:int,kind:int,amount:int)
const CompactLayout=preload("res://frontier_realm_compact_v2_layout.gd")
const STOREHOUSE_SPEC={"cost":[0,65,10],"seconds":18.0,"unit":"","hp":170.0}
const STOREHOUSE_PROFILE:="compact_storehouse_v5"
const STOREHOUSE_MAX:=2
const STOREHOUSE_SERVICE_RADIUS:=12
const STOREHOUSE_MIN_ROUTE_SAVING:=3
# Existing authored GLB Granary raw X 4.70 / centered Z 4.736;
# proposed playable renderer scale .55, conservative 2.90x2.90 ground envelope.
const STOREHOUSE_DIMS:=Vector2(2.9,2.9)
var storehouse_scope:=false

func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
	# Only this new exact compact subclass can create storehouse state.
	# Reject unsupported calls before base state mutation.
	if count not in [2,4,6] or profile!="grand_estates_realm" or map_profile!="stronghold" or resource_profile!="belt" or landscape_profile!="plain" or requested_settlement!=VALLEY_COMPACT_HALL_COMBAT or map_pattern!=0 or requested_development!=STOREHOUSE_PROFILE or requested_layout_identity!=CompactLayout.identity_for(count):return false
	storehouse_scope=false
	if not super.setup(count,profile,map_profile,resource_profile,landscape_profile,requested_settlement,map_pattern,"standard",requested_layout_identity) or not CompactLayout.valid_model(self):return false
	role_masks["storehouse"]=_storehouse_mask()
	# New explicit identity. Old CompactLayout.valid_model remains exact and
	# must reject this scope, even before the first new building.
	development_profile=STOREHOUSE_PROFILE
	storehouse_scope=true
	return true

func storehouse_enabled()->bool:
	return storehouse_scope and development_profile==STOREHOUSE_PROFILE and CompactLayout.valid_identity(map.mirror_layout_id,players.size()) and not map.mirror_team_layout() and economy_profile=="grand_estates_realm" and victory_profile=="conquest" and map.profile_id=="stronghold" and map.resource_profile=="belt" and map.landscape_profile=="plain" and valley_compact_hall_combat_enabled() and not production_halls_enabled() and map.resource_pattern==0 and not forward_depot_enabled() and role_masks.has("storehouse")


func _storehouse_mask()->Array[Vector2i]:
	# Same exact conservative rotated convex-cell occupancy contract as old
	# facility masks; no mutation of inherited role dimensions or layouts.
	var half:=STOREHOUSE_DIMS*.5
	var corners:Array[Vector2]=[-half,Vector2(half.x,-half.y),half,Vector2(-half.x,half.y)]
	var polygons:Array=[]
	var turns:int=6 if map.hex else 4
	for i:int in turns:
		var shape:Array[Vector2]=[]
		for v:Vector2 in corners:shape.append(v.rotated(TAU*float(i)/float(turns)))
		polygons.append(shape)
	var tile:Array[Vector2]=Footprint.vertices(map)
	var result:Array[Vector2i]=[]
	for id:Vector2i in map.area(Vector2i.ZERO,4):
		var world:Vector2=map.world_position(id,Footprint.CELL)
		var moved:Array[Vector2]=[]
		for v:Vector2 in tile:moved.append(v+world)
		for shape in polygons:
			if not Footprint.convex_overlap(moved,shape):continue
			result.append(id);break
	return result

func foundation_size(kind:String,legacy_pad:bool=false)->Vector2:
	return STOREHOUSE_DIMS if kind=="storehouse" and storehouse_enabled() else super.foundation_size(kind,legacy_pad)

func storehouse_count(seat:int)->int:
	if not storehouse_enabled() or not _live(seat):return 0
	return sites.filter(func(s):return s.owner==seat and s.kind=="storehouse" and s.hp>0.).size()

func _building_spec(kind:String)->Dictionary:
	if kind=="storehouse":return STOREHOUSE_SPEC if storehouse_enabled() else {}
	return super._building_spec(kind)

func _own_storehouse_ready(seat:int,index:int)->bool:
	if not storehouse_enabled() or not _live(seat) or index<0 or index>=sites.size():return false
	var s:Dictionary=sites[index]
	if not _visible(seat,s.pos):return false
	return s.owner==seat and s.kind=="storehouse" and s.hp>0. and s.done and site_footprint("storehouse",s.pos).all(func(c):return _visible(seat,c))

func _eligible_source(seat:int,index:int)->bool:
	if not _live(seat) or index<0 or index>=stock.size():return false
	var s:Dictionary=stock[index]
	# Native owned outpost stock already deposits at the flag unchanged.
	# Loaded final bundle may outlive an exhausted finite stock; delivery
	# remains lawful as long as original ownership remains.
	if not _visible(seat,s.pos):return false
	return s.owner==seat and s.source<0

func _visible_source_near(seat:int,center:Vector2i)->bool:
	for i:int in stock.size():
		if not _eligible_source(seat,i):continue
		var s:Dictionary=stock[i]
		if s.left>0 and map.distance(center-s.pos)<=STOREHOUSE_SERVICE_RADIUS:return true
	return false

func build_open(seat:int,worker:int,kind:String,center:Vector2i)->bool:
	if kind=="storehouse":
		var a:=_actor(seat,worker,true)
		if not storehouse_enabled() or a.is_empty() or a.cargo>0 or a.mode=="build" or players[seat].age<2 or storehouse_count(seat)>=STOREHOUSE_MAX or not _visible(seat,center) or not _visible_source_near(seat,center):return false
	return super.build_open(seat,worker,kind,center)

func _build_site(a:Dictionary,kind:String,center:Vector2i,pad:int)->bool:
	if kind!="storehouse":return super._build_site(a,kind,center,pad)
	if not storehouse_enabled() or pad>=0 or a.cargo>0:return false
	var seat:int=a.seat
	var blocked:=site_footprint(kind,center)
	if not blocked.all(func(c):return _visible(seat,c)):return false
	for q:Vector2i in blocked:
		if not _free(q) or live_flag_stock_at(q):return false
	for b:Dictionary in r435_exposed_people():
		if b.hp>0. and b.pos in blocked:return false
	for q:Vector2i in blocked:blockers[q]=true
	# Reuse ordinary global anti-severance safety. Existing global
	# building-acceptance reachability contract retained; no new hidden
	# route used for actual work/delivery selection.
	if not _open_routes_survive(players[seat].entry,seat):
		for q:Vector2i in blocked:blockers.erase(q)
		return false
	var path:=_repair_path(seat,a.pos,site_contact(kind,center))
	if path.is_empty() or not _pay(seat,STOREHOUSE_SPEC.cost):
		for q:Vector2i in blocked:blockers.erase(q)
		return false
	deployment_dirty=true
	var i:=sites.size()
	sites.append({"owner":seat,"kind":kind,"pos":center,"exit":path.goal,"legacy_pad":false,"remaining":STOREHOUSE_SPEC.seconds,"builder":a.id,"queue":[],"done":false,"hp":STOREHOUSE_SPEC.hp})
	_keep_path(a,path)
	a.job=i;a.mode="build"
	return true

func resume_construction(seat:int,worker:int,site_id:int)->bool:
	if site_id<0 or site_id>=sites.size() or sites[site_id].kind!="storehouse":return super.resume_construction(seat,worker,site_id)
	var a:=_actor(seat,worker,true)
	if not storehouse_enabled() or a.is_empty() or a.mode=="build" or a.cargo>0:return false
	var s:Dictionary=sites[site_id]
	if s.owner!=seat or s.done or s.hp<=0. or not site_footprint("storehouse",s.pos).all(func(c):return _visible(seat,c)):return false
	var b:Dictionary=people.get(s.builder,{})
	if not b.is_empty() and b.hp>0. and b.mode=="build" and b.job==site_id:return false
	var path:=_repair_path(seat,a.pos,site_contact("storehouse",s.pos))
	if not _keep_path(a,path):return false
	s.builder=worker;s.exit=path.goal;a.job=site_id;a.mode="build"
	return true

func _work_build(a:Dictionary):
	if a.job>=0 and a.job<sites.size() and sites[a.job].kind=="storehouse":
		var s:Dictionary=sites[a.job]
		if s.hp<=0. or not site_footprint("storehouse",s.pos).all(func(c):return _visible(a.seat,c)):_halt_construction(a,s);return
		var contacts:=site_contact("storehouse",s.pos)
		if not a.goal in contacts or not _visible(a.seat,a.goal) or not _free(a.goal) or (a.pos!=a.goal and (a.cursor>=a.path.size() or not _visible(a.seat,a.path[a.cursor]) or not _route_step_allowed(a.seat,a.path[a.cursor],a.goal))):
			var path:=_repair_path(a.seat,a.pos,contacts)
			if not _keep_path(a,path,false):_halt_construction(a,s);return
			s.exit=path.goal
	super._work_build(a)

func _keep_path(a:Dictionary,found:Dictionary,new_command:bool=true)->bool:
	var ok:=super._keep_path(a,found,new_command)
	if ok and new_command:a.erase("storehouse_drop")
	return ok

func _storehouse_route(seat:int,a:Dictionary)->Dictionary:
	if not storehouse_enabled() or a.cargo<=0 or not _eligible_source(seat,a.job):return {}
	var eligible:Array=[]
	for i:int in sites.size():
		if _own_storehouse_ready(seat,i) and map.distance(sites[i].pos-stock[a.job].pos)<=STOREHOUSE_SERVICE_RADIUS:eligible.append(i)
	if eligible.is_empty():return {}
	var original:=_repair_path(seat,a.pos,[_deposit_target(a)])
	# Require a fully visible legacy comparison: hidden route length may
	# not influence the new strategy acceptance or exposed destination.
	if original.is_empty():return {}
	var best:int=original.cells.size()-STOREHOUSE_MIN_ROUTE_SAVING+1
	var chosen:Dictionary={}
	for i:int in eligible:
		var s:Dictionary=sites[i]
		var path:=_repair_path(seat,a.pos,site_contact("storehouse",s.pos))
		if path.is_empty() or path.cells.size()>=best:continue
		best=path.cells.size();chosen={"site":i,"path":path,"default_cells":original.cells.size(),"storehouse_cells":best}
	return chosen

func _go_home(a:Dictionary):
	if storehouse_enabled() and a.cargo>0:
		var choice:=_storehouse_route(a.seat,a)
		if not choice.is_empty() and _keep_path(a,choice.path):
			a.phase="deliver";a.storehouse_drop=choice.site;return
	super._go_home(a)

func _deposit_cargo(a:Dictionary):
	a.erase("storehouse_drop")
	super._deposit_cargo(a)

func _work_gather(a:Dictionary):
	if a.phase!="deliver" or not a.has("storehouse_drop"):
		super._work_gather(a);return
	var index:int=a.storehouse_drop
	if a.cargo<=0 or not _eligible_source(a.seat,a.job) or not _own_storehouse_ready(a.seat,index):
		a.erase("storehouse_drop");super._work_gather(a);return
	var contacts:=site_contact("storehouse",sites[index].pos)
	if not a.goal in contacts or not _visible(a.seat,a.goal) or not _free(a.goal) or (a.pos!=a.goal and (a.cursor>=a.path.size() or not _visible(a.seat,a.path[a.cursor]) or not _route_step_allowed(a.seat,a.path[a.cursor],a.goal))):
		var path:=_repair_path(a.seat,a.pos,contacts)
		# A newly obstructed route must still outperform the real current
		# fully-visible keep route. An unknown/shorter keep comparison is
		# never a reason to preserve a now-worse warehouse target. Fall
		# back through ordinary gather delivery with identical carried cargo.
		var original:=_repair_path(a.seat,a.pos,[_deposit_target(a)])
		if path.is_empty() or original.is_empty() or original.cells.size()-path.cells.size()<STOREHOUSE_MIN_ROUTE_SAVING or not _keep_path(a,path,false):
			a.erase("storehouse_drop");super._work_gather(a);return
	if not _walk(a,WORKER_SPEED):return
	if not _own_storehouse_ready(a.seat,index) or not a.pos in contacts or not _visible(a.seat,a.pos) or not _free(a.pos):
		a.erase("storehouse_drop");super._work_gather(a);return
	var material:int=a.material;var amount:int=a.cargo;var node:int=a.job
	_deposit_cargo(a)
	storehouse_delivered.emit(a.seat,a.id,index,node,material,amount)
	a.phase="seek";a.work=0.
	var pile:Dictionary=stock[node]
	if not gather(a.seat,a.id,node) and not _continue_home_food(a,pile):a.mode="idle"

func _repair_target(seat:int,kind:String,index:int)->Dictionary:
	if kind!="facility" or index<0 or index>=sites.size() or sites[index].kind!="storehouse":return super._repair_target(seat,kind,index)
	if not repair_enabled() or not _can_order(seat) or not _own_storehouse_ready(seat,index):return {}
	var s:Dictionary=sites[index]
	return {"data":s,"max_hp":STOREHOUSE_SPEC.hp,"contacts":site_contact("storehouse",s.pos)} if s.hp<STOREHOUSE_SPEC.hp else {}

func _target(kind:String,index:int)->Dictionary:
	if kind=="facility" and index>=0 and index<sites.size():
		var s:Dictionary=sites[index]
		if s.kind=="storehouse":
			return {"data":s,"owner":s.owner,"pos":s.pos} if s.hp>0. and storehouse_enabled() and _live(s.owner) else {}
	return super._target(kind,index)

func _estate_farm_target(kind:String,target:Dictionary)->bool:
	return (kind=="facility" and target.data.kind=="storehouse" and storehouse_enabled()) or super._estate_farm_target(kind,target)

func attack(seat:int,id:int,kind:String,target_id:int)->bool:
	if kind!="facility" or target_id<0 or target_id>=sites.size() or sites[target_id].kind!="storehouse":return super.attack(seat,id,kind,target_id)
	var a:=_actor(seat,id)
	var s:Dictionary=sites[target_id]
	if a.is_empty() or a.kind=="worker" or not _visible(seat,s.pos) or not site_footprint("storehouse",s.pos).all(func(c):return _visible(seat,c)) or allied(seat,s.owner) or s.hp<=0. or not _live(s.owner):return false
	var target:=_target(kind,target_id)
	if target.is_empty():return false
	var path:=_repair_path(seat,a.pos,_attack_land(kind,target,unit_spec(a.kind)))
	if not _keep_path(a,path):return false
	a.attack={"kind":kind,"id":target_id};a.mode="attack"
	return true

func _attack_tick(a:Dictionary):
	var order:Dictionary=a.attack
	if order.get("kind","")=="facility" and order.id>=0 and order.id<sites.size() and sites[order.id].kind=="storehouse":
		var s:Dictionary=sites[order.id]
		if not _visible(a.seat,s.pos) or not site_footprint("storehouse",s.pos).all(func(c):return _visible(a.seat,c)) or s.hp<=0. or allied(a.seat,s.owner) or not _live(s.owner):
			a.mode="idle";_clear_path(a);return
		# Same physical current-tile condition used by inherited compact
		# hall combat; no damage from an obstructed/illegal actor position.
		if not _free(a.pos) and not _route_passages(a.seat).has(a.pos):
			a.mode="idle";_clear_path(a);return
		var target:=_target("facility",order.id);var spec:=unit_spec(a.kind)
		if not _free(a.pos) or not _attack_in_range("facility",target,spec,a.pos):
			if not _attack_in_range("facility",target,spec,a.goal) or not _visible(a.seat,a.goal) or not _free(a.goal) or a.cursor>=a.path.size() or not _visible(a.seat,a.path[a.cursor]) or not _route_step_allowed(a.seat,a.path[a.cursor],a.goal):
				var route:=_repair_path(a.seat,a.pos,_attack_land("facility",target,spec))
				if not _keep_path(a,route,false):a.mode="idle";_clear_path(a);return
			_walk(a,spec.speed);return
	super._attack_tick(a)

func _destroy_house(index:int):
	if index<0 or index>=sites.size() or sites[index].kind!="storehouse":
		super._destroy_house(index);return
	var s:Dictionary=sites[index]
	if s.hp<=0. and s.builder==-1:return
	s.hp=0.;_cancel_target_repairs(s.owner,"facility",index)
	for q:Vector2i in site_footprint("storehouse",s.pos):blockers.erase(q)
	deployment_dirty=true
	var builder:Dictionary=people.get(s.builder,{})
	if not builder.is_empty() and builder.mode=="build" and builder.job==index:
		_clear_path(builder);builder.mode="idle";builder.job=-1
	s.builder=-1
	# Existing loaded gatherers retain physical cargo; _work_gather will
	# fall back through normal keep delivery when the current route fails.

func _lose_keep(seat:int):
	if storehouse_enabled():
		for i:int in sites.size():
			if sites[i].owner==seat and sites[i].kind=="storehouse" and sites[i].hp>0.:_destroy_house(i)
		# Base never advances an eliminated owner's workers again. Clear
		# only their stale private routing marker now; do not deposit,
		# discard cargo, rewrite jobs, or touch other living seats.
		for id:int in players[seat].worker_ids:
			if people.has(id):people[id].erase("storehouse_drop")
	super._lose_keep(seat)
