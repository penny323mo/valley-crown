extends "res://frontier_v10_openlands_regional_geometry_v2.gd"
## New private geometry-only experiment from exact actual Regional V2 data.
## No factory, model, UI, slot or save registration.
const REGIONAL=preload("res://frontier_v10_openlands_regional_geometry_v2.gd")
const IDS={2:"v11_river_marches_2p_shape_v3",4:"v11_river_marches_4p_shape_v3",6:"v11_river_marches_6p_shape_v3"}
var river_surface:Dictionary={} # all real water coverage, including under deck
var river_blocked:Dictionary={}
var bridge_cells:Dictionary={}
var dry_island:Dictionary={}
var bridge_centres:Array[Vector2i]=[]
var original_routes:Array=[]
var failure:=""
var protected_stock_tracks:Array=[]
func valley_square_team_layout()->bool:return player_count==4 and mirror_layout_id==IDS[4]
func valley_hex_team_layout()->bool:return player_count==6 and mirror_layout_id==IDS[6]
func setup(_count:int,_requested_profile:String="compact",_requested_resources:String="classic",_requested_landscape:String="plain",_requested_pattern:int=0,_requested_layout_identity:String=LEGACY_LAYOUT)->bool:
	# Explicitly no ordinary map factory, must be independently qualified.
	return false
func normal(p:Vector2i)->float:
	if player_count==2:return float(p.x)
	if player_count==4:return float(p.x+p.y)/sqrt(2.)
	return float(p.x+2*p.y)*.5
func longitudinal(p:Vector2i)->float:
	if player_count==2:return float(p.y)
	if player_count==4:return float(p.x-p.y)/sqrt(2.)
	return float(p.x)*sqrt(3.)*.5
func reflected(p:Vector2i)->Vector2i:
	if player_count==2:return Vector2i(-p.x,p.y)
	if player_count==4:return Vector2i(-p.y,-p.x)
	return Vector2i(p.x,-p.x-p.y)
func mark_dry(p:Vector2i)->void:
	for q:Vector2i in [p,-p,reflected(p),-reflected(p)]:dry_island[q]=true
func add_island(p:Vector2i,r:int)->void:
	for q:Vector2i in area(p,r):mark_dry(q)
func copy_public_geometry(base)->void:
	player_count=base.player_count;hex=base.hex;radius=base.radius;base_ring=base.base_ring;inner_ring=base.inner_ring;yard_radius=base.yard_radius;central_gate_half_width=base.central_gate_half_width;width=base.width
	seats=base.seats.duplicate(true);neutral.assign(base.neutral);solid=base.solid.duplicate();static_solid=base.static_solid.duplicate();stock_mask=base.stock_mask.duplicate(true);stock_cover=base.stock_cover.duplicate(true);reclaimed=base.reclaimed.duplicate(true)
	profile_id=base.profile_id;resource_profile=base.resource_profile;resource_pattern=base.resource_pattern;landscape_profile="river_marches_lab"
	keep_radius=base.keep_radius;keep_entry_offset=base.keep_entry_offset
	district_cells=base.district_cells.duplicate(true);artery_paths=base.artery_paths.duplicate(true);artery_cells=base.artery_cells.duplicate(true)
	original_routes=base.artery_paths.duplicate(true);mirror_layout_id=IDS[player_count]
func protect_old_stock_tracks(model)->bool:
	var baseline=model.map
	var dirs:Array=baseline.HEX_DIRS if baseline.hex else baseline.SQUARE_DIRS
	var distances:Dictionary={}
	for pile:Dictionary in model.stock:
		if not model.satellite_fields.has(pile.id):continue
		var flag:Vector2i=model.outposts[pile.source].pos
		if absf(normal(flag))>.001:continue
		if not distances.has(pile.source):distances[pile.source]=baseline.distances_from(flag)
		var steps:PackedInt32Array=distances[pile.source]
		var best:=2147483647
		var goals:Array[Vector2i]=[]
		for p:Vector2i in model.satellite_contacts(pile.id):
			if not baseline.can_walk(p):continue
			var d:int=steps[baseline.index(p)]
			if d<0:continue
			if d<best:best=d;goals.clear();goals.append(p)
			elif d==best:goals.append(p)
		if goals.is_empty():failure="old actual stock contact unavailable";return false
		# Among actual shortest contacts, keep within previously authored
		# dry islands where possible; deterministic reflected/negated union
		# protects equivalent roles even if baseline tied path chooses a side.
		goals.sort_custom(func(a:Vector2i,b:Vector2i):
			if dry_island.has(a)!=dry_island.has(b):return dry_island.has(a)
			if not is_equal_approx(absf(normal(a)),absf(normal(b))):return absf(normal(a))<absf(normal(b))
			return a.x<b.x if a.x!=b.x else a.y<b.y)
		var q:Vector2i=goals[0]
		var path:Array[Vector2i]=[q]
		while q!=flag:
			var current:int=steps[baseline.index(q)]
			var options:Array[Vector2i]=[]
			for offset:Vector2i in dirs:
				var next:=q+offset
				if baseline.can_walk(next) and steps[baseline.index(next)]==current-1:options.append(next)
			if options.is_empty():failure="old real shortest track unreconstructable";return false
			options.sort_custom(func(a:Vector2i,b:Vector2i):
				if dry_island.has(a)!=dry_island.has(b):return dry_island.has(a)
				if not is_equal_approx(absf(normal(a)),absf(normal(b))):return absf(normal(a))<absf(normal(b))
				return a.x<b.x if a.x!=b.x else a.y<b.y)
			q=options[0];path.append(q)
		if path.size()!=best+1:failure="old actual contact length inconsistency";return false
		path.reverse()
		for p:Vector2i in path:add_island(p,1)
		protected_stock_tracks.append({"id":pile.id,"flag":pile.source,"steps":best,"path":path})
	return true
func from_exact_regional_model(model)->bool:
	if model==null or model.map.get_script()!=REGIONAL or not model.openlands_enabled() or model.ticks!=0 or not model.players.size() in [4,6]:return false
	var base=model.map
	copy_public_geometry(base)
	bridge_centres=[Vector2i.ZERO]
	for p:Vector2i in neutral:
		if p!=Vector2i.ZERO and absf(normal(p))<.001:bridge_centres.append(p)
	if bridge_centres.size()!=3:failure="missing exact three contested bridges";return false
	# Actual neutral flags and their actual finite attached stock/contact zones,
	# symmetrized before any permanent terrain is added. Islands remain land.
	var outer_span:float=0.
	var inner_span:float=INF
	for idx:int in neutral.size():
		var flag:Vector2i=neutral[idx]
		if absf(normal(flag))>.001:continue
		add_island(flag,yard_radius+3)
		if idx>0:inner_span=minf(inner_span,absf(longitudinal(flag)));outer_span=maxf(outer_span,absf(longitudinal(flag)))
		for pile:Dictionary in model.stock:
			if pile.source!=idx:continue
			var p:Vector2i=pile.pos
			add_island(p,3)
			if idx>0:outer_span=maxf(outer_span,absf(longitudinal(p)))
	# Contiguous dry spine between border flags and actual outer mineral
	# contacts, not a hidden island unreachable from the paid outpost.
	for y in range(-radius+1,radius):
		for x in range(-radius+1,radius):
			var c:=Vector2i(x,y)
			if distance(c)>=radius:continue
			var t:=absf(longitudinal(c))
			if t>=inner_span-1. and t<=outer_span+1. and absf(normal(c))<=2.5:mark_dry(c)
	# Expand water around every protected island so dry islands cannot become
	# an accidental ford. Each longitudinal bucket shares near-neighbour
	# widening and both reflected banks; ordinary land remains at y=0.
	if not protect_old_stock_tracks(model):return false
	var dry_extent:Dictionary={}
	for c:Vector2i in dry_island:
		var bucket:=roundi(absf(longitudinal(c))*2.)
		dry_extent[bucket]=maxf(float(dry_extent.get(bucket,0.)),absf(normal(c)))
	var home:Dictionary={}
	for district:Dictionary in district_cells:
		for p:Vector2i in district:home[p]=true
	for y in range(-radius+1,radius):
		for x in range(-radius+1,radius):
			var c:=Vector2i(x,y)
			if distance(c)>=radius or dry_island.has(c):continue
			var t:=absf(longitudinal(c))
			var d:=absf(normal(c))
			var b:=roundi(t*2.)
			var wide:=3.+.45*cos(t*.16)+.2*cos(t*.47)
			for k in range(-4,5):
				var bank:float=float(dry_extent.get(absi(b+k),-4.))
				wide=maxf(wide,bank+3.0-.22*absf(k))
			if d>wide:continue
			if home.has(c):failure="river cuts existing home district "+str(c);return false
			if stock_cover.has(index(c)) or model.stock.any(func(pile):return pile.pos==c):failure="river overlaps true stock "+str(c);return false
			river_surface[c]=true
			var deck:=false
			for at:Vector2i in bridge_centres:
				var half:=3.5 if player_count==4 and at==Vector2i.ZERO else 2.5
				if absf(longitudinal(c)-longitudinal(at))<=half:deck=true;break
			if deck:
				if not base.can_walk(c):failure="bridge crosses preexisting permanent or stock collision "+str(c);return false
				bridge_cells[c]=true
			else:
				river_blocked[c]=true;static_solid[index(c)]=1;solid[index(c)]=1
	if bridge_cells.is_empty() or river_blocked.is_empty():failure="empty physical river or bridge";return false
	for c:Vector2i in river_surface:
		for q:Vector2i in [-c,reflected(c),-reflected(c)]:
			if not river_surface.has(q) or bridge_cells.has(q)!=bridge_cells.has(c):failure="asymmetric river/deck raster "+str(c);return false
	# Existing district geometry/stock/roster remains byte-identical; new
	# bridge cells reserved from foundation eligibility even if route tie
	# chooses a neighbouring deck cell. Road reroute separately qualified.
	for c:Vector2i in bridge_cells:artery_cells[c]=true
	return true
