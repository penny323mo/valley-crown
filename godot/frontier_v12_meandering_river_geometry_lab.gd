extends "res://frontier_v11_river_marches_access_road_lab.gd"
## Explicit new natural physical channel, separate immutable identity.
## The old River/Plains layouts remain unchanged; no runtime factory/slot.
const Straight2=preload("res://frontier_v11_river_marches_road_tail_lab.gd")
const Straight46=preload("res://frontier_v11_river_marches_access_road_lab.gd")
const CURVED_IDS={2:"v12_meandering_river_2p_geometry_lab_v2",4:"v12_meandering_river_4p_geometry_lab_v2",6:"v12_meandering_river_6p_geometry_lab_v2"}
const CURVED_LANDSCAPE="meandering_river_lab_v2"
const AMPLITUDE={2:4.,4:9.,6:12.}
const OUTER_AMPLITUDE={2:8.,4:10.,6:12.}
var bridge_long:=0.
var end_long:=0.
var reference_straight
var curve_receipt:Dictionary={}
func valley_square_team_layout()->bool:return player_count==4 and mirror_layout_id==CURVED_IDS[4]
func valley_hex_team_layout()->bool:return player_count==6 and mirror_layout_id==CURVED_IDS[6]
func centerline(t:float)->float:
	# Smooth odd meander, zero derivative at all actual existing bridge
	# complexes; the physical deck remains perpendicular at crossings.
	var x:=absf(t)
	var sign_:float=signf(t)
	if x<=bridge_long:
		var f:=clampf(x/maxf(bridge_long,.001),0.,1.)
		return sign_*float(AMPLITUDE[player_count])*pow(sin(PI*f),2.)
	var f:=clampf((x-bridge_long)/maxf(end_long-bridge_long,.001),0.,1.)
	return -sign_*float(OUTER_AMPLITUDE[player_count])*pow(sin(PI*f),2.)
func from_exact_regional_model(model)->bool:
	if model==null or model.map.get_script()!=REGIONAL or not model.openlands_enabled() or model.ticks!=0 or model.players.size() not in [2,4,6]:return false
	var base=model.map
	reference_straight=(Straight2.new() if model.players.size()==2 else Straight46.new())
	if not reference_straight.from_exact_regional_model(model):failure="qualified straight reference "+reference_straight.failure;return false
	copy_public_geometry(base);mirror_layout_id=CURVED_IDS[player_count];landscape_profile=CURVED_LANDSCAPE
	bridge_centres.assign(reference_straight.bridge_centres)
	dry_island=reference_straight.dry_island.duplicate(true)
	if player_count in [4,6]:protected_stock_tracks=reference_straight.protected_stock_tracks.duplicate(true)
	if bridge_centres.size()!=3:failure="three real bridge complexes";return false
	for p:Vector2i in bridge_centres:bridge_long=maxf(bridge_long,absf(longitudinal(p)))
	for y in range(-radius+1,radius):
		for x in range(-radius+1,radius):
			var p:=Vector2i(x,y)
			if distance(p)<radius and absf(normal(p))<=3.:end_long=maxf(end_long,absf(longitudinal(p)))
	if bridge_long<=1. or end_long<=bridge_long+4.:failure="physical curve longitudinal extent";return false
	# Same exact protected physical stock/island/contact cells from previously
	# qualified map, no new stock or hidden land. Asymmetric bank envelope
	# grows around actual dry islands so no bypass/ford is ever created.
	var dry_extent:Dictionary={}
	for p:Vector2i in dry_island:
		var b:=roundi(absf(longitudinal(p))*2.)
		dry_extent[b]=maxf(float(dry_extent.get(b,0.)),absf(normal(p)))
	var home:Dictionary={}
	for district:Dictionary in district_cells:
		for p:Vector2i in district:home[p]=true
	var stock_centres:Dictionary={}
	for pile:Dictionary in model.stock:stock_centres[pile.pos]=true
	for y in range(-radius+1,radius):
		for x in range(-radius+1,radius):
			var p:=Vector2i(x,y)
			if distance(p)>=radius or dry_island.has(p):continue
			var t:=longitudinal(p);var d:=normal(p);var abs_t:=absf(t)
			var b:=roundi(abs_t*2.);var width_:float=3.+.45*cos(abs_t*.16)+.2*cos(abs_t*.47)
			var dry_width:float=-4.
			for k in range(-4,5):
				var bank:float=float(dry_extent.get(absi(b+k),-4.))
				dry_width=maxf(dry_width,bank+3.-.22*absf(k))
			var center:=centerline(t)
			# Curve channel physically in the map, taper near pre-existing
			# true dry islands and stock contact corridors. These bounds
			# are not art, but actual permanent collision.
			var lo:=center-width_
			var hi:=center+width_
			if dry_width>0.:
				lo=minf(lo,-dry_width);hi=maxf(hi,dry_width)
			if d<lo or d>hi:continue
			if home.has(p):failure="curved river cuts original home district "+str(p);return false
			if stock_cover.has(index(p)) or stock_centres.has(p):failure="curved river overlaps true stock "+str(p);return false
			river_surface[p]=true
			var deck:=false
			for at:Vector2i in bridge_centres:
				var half:=3.5 if player_count==4 and at==Vector2i.ZERO else 2.5
				if absf(t-longitudinal(at))<=half:deck=true;break
			if deck:
				if not base.can_walk(p):failure="curved deck crosses original collision "+str(p);return false
				bridge_cells[p]=true
			else:
				river_blocked[p]=true;static_solid[index(p)]=1;solid[index(p)]=1
	if river_surface.is_empty() or bridge_cells.is_empty():failure="empty curved physical channel";return false
	for p:Vector2i in river_surface:
		# Genuine meandering centerline cannot be reflected across its old
		# straight axis. Require exact 180-degree symmetry (corresponding
		# opposing seats), and measure actual distances separately.
		if not river_surface.has(-p) or bridge_cells.has(p)!=bridge_cells.has(-p):failure="half-turn physical water symmetry "+str(p);return false
	# Isolated water pockets around protected dry islands are not the
	# physical river. Restore their *original* actual Plains cell state
	# only when every detached component is non-deck, half-turn paired,
	# interior, and demonstrably adjoining protected dry land. Never
	# suppress rendering of a still-solid water cell.
	var seen:Dictionary={};var components:Array=[]
	var dirs:Array=HEX_DIRS if hex else SQUARE_DIRS
	for seed:Vector2i in river_surface:
		if seen.has(seed):continue
		var queue:Array[Vector2i]=[seed];seen[seed]=true;var cursor:=0
		while cursor<queue.size():
			var here:Vector2i=queue[cursor];cursor+=1
			for dir:Vector2i in dirs:
				var q:=here+dir
				if river_surface.has(q) and not seen.has(q):seen[q]=true;queue.append(q)
		components.append(queue)
	components.sort_custom(func(a:Array,b:Array):return a.size()>b.size())
	var main:Dictionary={}
	for p:Vector2i in components[0]:main[p]=true
	var detached:Dictionary={};var pocket_rows:Array=[]
	for i in range(1,components.size()):
		var pool:Array=components[i]
		var near_dry:=0;var deck_count:=0;var boundary:=0
		for p:Vector2i in pool:
			if dirs.any(func(d):return dry_island.has(p+d)):near_dry+=1
			if bridge_cells.has(p):deck_count+=1
			if distance(p)>=radius-1:boundary+=1
			detached[p]=true
		pocket_rows.append({"cells":pool.duplicate(),"near_protected_dry":near_dry,"deck":deck_count,"boundary":boundary})
		if near_dry==0 or deck_count>0 or boundary>0:failure="detached component not isolated protected non-deck interior pocket "+str(pocket_rows.back());return false
	if not main.keys().all(func(p):return main.has(-p)) or not detached.keys().all(func(p):return detached.has(-p)):failure="detached components not exact half-turn pairs";return false
	if not main.keys().any(func(p):return longitudinal(p)>=end_long-3.) or not main.keys().any(func(p):return longitudinal(p)<=-end_long+3.):failure="main river does not reach both original map ends";return false
	for p:Vector2i in detached:
		if not river_blocked.has(p) or stock_cover.has(index(p)) or home.has(p):failure="isolated pool not pure permanent water";return false
		river_surface.erase(p);river_blocked.erase(p)
		static_solid[index(p)]=base.static_solid[index(p)];solid[index(p)]=base.solid[index(p)]
	# Perpendicular width3 bridge authority and actual safe old reserve.
	for p:Vector2i in bridge_cells:artery_cells[p]=true
	var changed:=0
	for p:Vector2i in river_surface:
		if not reference_straight.river_surface.has(p):changed+=1
	var removed:=0
	for p:Vector2i in reference_straight.river_surface:
		if not river_surface.has(p):removed+=1
	curve_receipt={"amplitude":AMPLITUDE[player_count],"outer_amplitude":OUTER_AMPLITUDE[player_count],"bridge_long":bridge_long,"end_long":end_long,"added":changed,"removed":removed,"old_water":reference_straight.river_surface.size(),"new_water":river_surface.size(),"removed_isolated_pockets":pocket_rows,"removed_isolated_cell_count":detached.size(),"physical_components_before":[components.size(),main.size()]}
	# Existing qualified physical road-tail planner, unchanged limits. Home
	# and all true roads remain actual traversable width three; no shortcuts.
	var old_roads:Dictionary=artery_cells.duplicate(true)
	var next_paths:Array=[]
	var next_reserve:Dictionary={}
	for p:Vector2i in bridge_cells:next_reserve[p]=true
	for seat in player_count:
		var originals:Array=original_routes[seat]
		var prefixes:Array=[]
		for lane:Array in originals:
			var prefix:=_home_prefix(lane,home)
			if prefix.is_empty() or not _wide_path(prefix):failure="old home route prefix not preserved seat "+str(seat);return false
			prefixes.append(prefix)
		var cache:Dictionary={};var found:Array=[]
		# Stable preference for primary road, then deterministic alternate
		# ordering if both non-home tails need new independent routes.
		for order:Array in [[0,1],[1,0]]:
			var chosen:Array=[[],[]]
			var first:int=order[0];var second:int=order[1]
			var initial:Array=originals[first] if _wide_path(originals[first]) else _tail(prefixes[first],originals[first],seat,home,prefixes[second],cache,first==0)
			if initial.is_empty():continue
			chosen[first]=initial
			var reserve:=_blocked_union(initial,originals[second][0])
			var second_old:Array=originals[second]
			var unaffected:bool=_wide_path(second_old) and not second_old.any(func(q):return reserve.has(q))
			var second_lane:Array=second_old if unaffected else _tail(prefixes[second],second_old,seat,home,initial,cache,second==0)
			if second_lane.is_empty():continue
			chosen[second]=second_lane
			if chosen[second].any(func(q):return reserve.has(q)):continue
			found=chosen;break
		if found.is_empty():failure="no independent width3 non-home route-tail reroute seat "+str(seat);return false
		for lane:Array in found:
			for p:Vector2i in lane:
				for q:Vector2i in area(p,1):next_reserve[q]=true
		next_paths.append(found)
		tail_receipt.append({"old_steps":[originals[0].size()-1,originals[1].size()-1],"new_steps":[found[0].size()-1,found[1].size()-1],"retained_prefix":[prefixes[0].size(),prefixes[1].size()]})
	# No change to any real buildable/home road reservation, no hidden roads.
	for p:Vector2i in home:
		if old_roads.has(p)!=next_reserve.has(p):failure="new road alters home reserve "+str(p);return false
	artery_paths=next_paths;artery_cells=next_reserve;mirror_layout_id=CURVED_IDS[player_count]
	return true
