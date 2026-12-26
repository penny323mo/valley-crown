extends "res://frontier_compact_fortified_match.gd"
## Isolated typed simulation only. No old map constructor/codec/view/controller
## changes. The historic map identity stays internally as the authored BASE,
## not as this model's storage identity. Explicit public setup accepts only
## a new proposed satellite identifier and new development selector.
const SatelliteGeometry=preload("res://frontier_satellite_geometry_contract.gd")
const SATELLITE_PROFILE:="compact_satellite_frontier_lab_v1"
signal satellite_delivered(seat:int,worker:int,node:int,kind:int,amount:int,position:Vector2i)
var satellite_layout_identity:=""
var satellite_ready:=false
var satellite_fields:Dictionary={}

func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
	if not SatelliteGeometry.IDENTITIES.has(count) or requested_layout_identity!=SatelliteGeometry.IDENTITIES[count] or requested_development!=SATELLITE_PROFILE or profile!="grand_estates_realm" or map_profile!="stronghold" or resource_profile!="belt" or landscape_profile!="plain" or requested_settlement!=VALLEY_COMPACT_HALL_COMBAT or map_pattern!=0:return false
	satellite_ready=false;satellite_layout_identity="";satellite_fields.clear()
	# Parent constructor hardcodes Layout.new() and all old typed model
	# predicates refer to historic layout identities. Do not mutate either.
	# Isolated exact subtype and separate immutable outer identity are the gate.
	if not super.setup(count,profile,map_profile,resource_profile,landscape_profile,requested_settlement,map_pattern,FORTIFIED_PROFILE,SatelliteGeometry.ORIGINAL[count]):return false
	var records:=SatelliteGeometry.fields(map)
	if records.size()!=3*count:return false
	var covered:Dictionary={}
	for f:Dictionary in records:
		for cell:Vector2i in map.area(f.center,f.radius):
			if not map.can_walk(cell) or map.artery_cells.has(cell) or covered.has(cell) or flag_stock_cells.has(cell):return false
			for district:Dictionary in home_survey:
				if district.has(cell):return false
			for flag:Vector2i in map.neutral:
				if map.distance(cell-flag)<=map.yard_radius+3:return false
			covered[cell]=true
	if covered.size()!=SatelliteGeometry.MASK_COUNTS[count]:return false
	for f:Dictionary in records:
		var field:=f.duplicate(true)
		var node:=_create_stock(field.center,field.kind,field.amount,-1,field.proposed_outer_flag)
		var mask:Array=map.area(field.center,field.radius)
		map.stock_mask[field.center]=mask
		for cell:Vector2i in mask:
			var index:int=map.index(cell)
			map.stock_cover[index]=1
			map.solid[index]=1
		outposts[field.proposed_outer_flag].stocks.append(node)
		flag_stock_cells[field.center]=node
		satellite_fields[node]=field
	satellite_layout_identity=requested_layout_identity
	satellite_ready=true;deployment_dirty=true
	return true

func satellite_enabled()->bool:
	return satellite_ready and SatelliteGeometry.IDENTITIES.get(players.size(),"")==satellite_layout_identity and SatelliteGeometry.ORIGINAL.get(players.size(),"")==map.mirror_layout_id and development_profile==FORTIFIED_PROFILE and doctrine_enabled() and satellite_fields.size()==3*players.size()

func _satellite_flag_access(seat:int,node:int)->bool:
	if not satellite_enabled() or not _can_order(seat) or not satellite_fields.has(node):return false
	var target:Dictionary=stock[node]
	var flag:int=target.source
	if flag<=0 or flag>=outposts.size() or target.owner!=seat:return false
	var site:Dictionary=outposts[flag]
	return site.owner==seat and site.hp>0. and _visible(seat,site.pos) and not _flag_contested(flag)

func _satellite_available(seat:int,node:int)->bool:
	return _satellite_flag_access(seat,node) and stock[node].left>0 and _visible(seat,stock[node].pos)

func satellite_contacts(node:int)->Array:
	if not satellite_fields.has(node):return []
	var field:Dictionary=satellite_fields[node]
	var distance:int=field.radius+1
	return map.area(field.center,distance).filter(func(c):return map.distance(c-field.center)==distance)

func _satellite_reserved(seat:int,worker:int,node:int,position:Vector2i)->bool:
	for id:int in players[seat].worker_ids:
		if id==worker:continue
		var other:Dictionary=people[id]
		if other.hp>0. and other.mode=="gather" and other.job==node and other.phase!="deliver" and other.goal==position:return true
	return false

func gather(seat:int,id:int,node:int)->bool:
	if not satellite_fields.has(node):return super.gather(seat,id,node)
	var a:=_actor(seat,id,true)
	if a.is_empty() or a.mode=="build" or a.cargo>0 or not _satellite_available(seat,node):return false
	var contacts:Array=satellite_contacts(node).filter(func(c):return _visible(seat,c) and _free(c) and not _satellite_reserved(seat,id,node,c))
	if not _keep_path(a,_repair_path(seat,a.pos,contacts)):return false
	a.mode="gather";a.job=node;a.phase="seek";a.work=0.
	return true

func _build_site(a:Dictionary,kind:String,center:Vector2i,pad:int)->bool:
	# Parent build diversion fixes its cargo destination at command time.
	# A satellite flag may be lost mid-walk; don't enter that legacy state.
	# Complete normal dynamic delivery first; all old cargo/builds unchanged.
	if a.cargo>0 and satellite_fields.has(a.get("satellite_origin",-1)):return false
	return super._build_site(a,kind,center,pad)

func _deposit_target(a:Dictionary)->Vector2i:
	# Loaded cargo has immutable provenance even if the flag is lost before
	# delivery. Fall back to own intact keep, no teleport or free deposit.
	var origin:int=a.get("satellite_origin",-1)
	if satellite_fields.has(origin):
		if _satellite_flag_access(a.seat,origin):return outposts[stock[origin].source].pos
		return players[a.seat].entry
	return super._deposit_target(a)

func _go_home(a:Dictionary):
	# Base physical timed loading already decremented finite stock once.
	# Preserve source through a later redirect or construction order.
	if satellite_fields.has(a.job) and a.cargo>0:a.satellite_origin=a.job
	super._go_home(a)

func _deposit_cargo(a:Dictionary):
	var origin:int=a.get("satellite_origin",-1)
	var material:int=a.material;var amount:int=a.cargo;var at:Vector2i=a.pos
	a.erase("satellite_origin")
	super._deposit_cargo(a)
	if satellite_fields.has(origin) and amount>0:satellite_delivered.emit(a.seat,a.id,origin,material,amount,at)

func _work_gather(a:Dictionary):
	if not satellite_fields.has(a.job) or a.phase=="deliver":
		super._work_gather(a);return
	var node:int=a.job;var seat:int=a.seat
	if not _satellite_available(seat,node):
		_clear_path(a);a.mode="idle";a.job=-1;return
	var contacts:Array=satellite_contacts(node)
	if not a.goal in contacts or not _free(a.goal) or not _visible(seat,a.goal) or _satellite_reserved(seat,a.id,node,a.goal) or (a.pos!=a.goal and (a.cursor>=a.path.size() or not _free(a.path[a.cursor]) or not _visible(seat,a.path[a.cursor]))):
		if not gather(seat,a.id,node):
			_clear_path(a);a.mode="idle";a.job=-1
		return
	# Reuse actual ordinary LOAD, GRAND_BUNDLE, material, speed, current
	# physical contact walk, and deposit callback without duplicated economy.
	super._work_gather(a)
	if stock[node].left==0 and a.cargo>0 and map.release_exhausted_stock(stock[node].pos):deployment_dirty=true

# Copy exact R226 route guard control flow, except one isolated typed branch:
# satellite centres are physically blocked, so their currently visible
# perimeter (not centre) must retain a reachable contact. No old guard change.
func _open_routes_survive(origin:Vector2i,seat:int=-1,required_contacts:Array=[],minimum_contacts:int=-1)->bool:
	if not satellite_enabled():return super._open_routes_survive(origin,seat,required_contacts,minimum_contacts)
	return _satellite_placement_routes_survive(origin,seat,{},required_contacts,minimum_contacts)

# Exact same typed route requirements as paid construction. The only
# difference is hypothetical additional occupancy, not existing occupancy.
# Generic/non-satellite model previews continue to delegate to the base.
func _preview_barracks_routes_survive(origin:Vector2i,seat:int,extra:Dictionary)->bool:
	if not satellite_enabled():return super._preview_barracks_routes_survive(origin,seat,extra)
	return _satellite_placement_routes_survive(origin,seat,extra)

func _satellite_placement_routes_survive(origin:Vector2i,seat:int,extra:Dictionary,required_contacts:Array=[],minimum_contacts:int=-1)->bool:
	var seen={origin:true}
	var paths:Array[Vector2i]=[origin]
	var next:=0
	var dirs=Layout.HEX_DIRS if map.hex else Layout.SQUARE_DIRS
	while next<paths.size():
		var point:Vector2i=paths[next]
		next+=1
		for delta in dirs:
			var cell:Vector2i=point+delta
			if seen.has(cell) or not _free(cell) or extra.has(cell):continue
			seen[cell]=true
			paths.append(cell)
	if not required_contacts.is_empty() and required_contacts.filter(func(c):return seen.has(c)).size()<(farm_capacity() if minimum_contacts<0 else minimum_contacts):return false
	for player in players:
		if player.hp>0.0 and not seen.has(player.entry):return false
	for flag in outposts:
		if not seen.has(flag.pos):return false
	for pile in stock:
		if pile.left<=0:continue
		if satellite_fields.has(pile.id):
			if seat>=0 and _visible(seat,pile.pos) and not satellite_contacts(pile.id).any(func(cell):return _visible(seat,cell) and seen.has(cell)):return false
			continue
		if pile.source>=0:
			if seat>=0 and _visible(seat,pile.pos) and not seen.has(pile.pos):return false
			continue
		if pile.owner<0 or not _live(pile.owner):continue
		if estate_enabled() and pile.has("farm_site"):
			if site_contact("farm",pile.pos).filter(func(cell):return seen.has(cell)).size()<farm_capacity():return false
		elif realm_forestry_enabled() and pile.has("woodlot_site"):
			if seat>=0 and allied(seat,pile.owner) and _visible(seat,pile.pos) and not site_contact("woodlot",pile.pos).any(func(c):return seen.has(c)):return false
		elif not map.area(pile.pos,3).any(func(cell):return seen.has(cell)):return false
	if realm_forestry_enabled() and seat>=0:
		for s:Dictionary in sites:
			if s.kind=="woodlot" and s.hp>0.0 and allied(seat,s.owner) and _visible(seat,s.pos):
				if not site_contact("woodlot",s.pos).any(func(c):return seen.has(c)):return false
	return true
