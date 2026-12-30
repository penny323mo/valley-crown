extends "res://frontier_spacious_civic_atlas.gd"
## Authored R102 native axial geometry only. No mutable game, stock, fog,
## reservations or unit input. Existing physical world projection retained.
const ParallelMap=preload("res://frontier_v45_civic_parallel_fronts_geometry_candidate.gd")
const SOURCE="res://candidate-layout-balanced-r102.json"
var mask_valid:=false
var home_radii:Array=[]
var primary_count:int=0
var feeder_count:int=0

func static_masks():
	mask_valid=false;home_radii.clear()
	if layout.get_script()!=ParallelMap or not layout.candidate_ready or layout.mirror_layout_id!=ParallelMap.CANDIDATE_ID or layout.width!=337 or not layout.hex or not is_equal_approx(unit,.85):return
	if FileAccess.get_sha256(SOURCE)!=ParallelMap.MANIFEST_SHA:return
	var raw:Variant=JSON.parse_string(FileAccess.get_file_as_string(SOURCE))
	if not raw is Dictionary or raw.schema!=ParallelMap.CANDIDATE_ID:return
	static_open.resize(layout.width*layout.width);static_open.fill(0)
	for i:int in static_open.size():static_open[i]=int(layout.static_solid[i]==0)
	var centers:Dictionary={}
	for seat:int in 6:
		var authored:Array=layout.seats[seat].resources
		if authored.size()!=raw.local_stocks.size():return
		var radii:Array=[]
		for role:int in authored.size():
			var row:Dictionary=raw.local_stocks[role]
			var center:Vector2i=layout.seats[seat].keep+layout.seat_local(Vector2i(int(row.cell[0]),int(row.cell[1])),seat)
			if authored[role].cell!=center or authored[role].kind!=int(row.kind) or authored[role].amount!=int(row.amount):return
			var radius:int=int(row.radius)
			if not _admit_mask(center,radius,centers):return
			radii.append(radius)
		home_radii.append(radii)
	if layout.neutral_stock_rows.size()!=49:return
	for row:Dictionary in layout.neutral_stock_rows:
		if not _admit_mask(row.center,int(row.radius),centers):return
	if centers.size()!=109 or layout.stock_mask.size()!=centers.size():return
	mask_valid=true

func _admit_mask(center:Vector2i,radius:int,centers:Dictionary)->bool:
	if centers.has(center) or radius not in [1,2] or not layout.stock_mask.has(center):return false
	var mask:Array=layout.area(center,radius)
	var original:Array=layout.stock_mask[center]
	if original.size()!=mask.size() or not mask.all(func(c):return original.has(c) and layout.distance(c)<layout.radius):return false
	for c:Vector2i in mask:static_open[layout.index(c)]=0
	centers[center]=true
	return true

func _home_tree(seat:int)->PackedInt32Array:
	var previous:=PackedInt32Array();previous.resize(static_open.size());previous.fill(-1)
	var entry:Vector2i=layout.seats[seat].entry
	if not can_walk(entry) or not layout.district_cells[seat].has(entry):return previous
	var index:int=layout.index(entry);var queue:=PackedInt32Array([index]);previous[index]=index
	var cursor:=0
	while cursor<queue.size():
		var old:int=queue[cursor];cursor+=1
		var p:Vector2i=layout.decode(old)
		for d:Vector2i in layout.HEX_DIRS:
			var q:Vector2i=p+layout.seat_local(d,seat)
			if not layout.district_cells[seat].has(q) or not can_walk(q):continue
			var at:int=layout.index(q)
			if previous[at]>=0:continue
			previous[at]=old;queue.append(at)
	return previous

func routes_build()->bool:
	primary_count=0;feeder_count=0
	if not mask_valid:return false
	for seat:int in 6:
		if layout.artery_paths[seat].size()!=3:return false
		for i:int in 3:
			var points:Array=layout.artery_paths[seat][i]
			if points.is_empty() or points[0]!=layout.seats[seat].entry or points[-1] not in layout.neutral:return false
			if not append_route(points,true,seat,"crown" if i==0 else "outer"):return false
			primary_count+=1
		# A physical local feeder may be omitted if no local walk route.
		# No rotated cross-row copying; one bounded home-only search/seat.
		var previous:=_home_tree(seat)
		var entry:Vector2i=layout.seats[seat].entry
		for role:int in layout.seats[seat].resources.size():
			var center:Vector2i=layout.seats[seat].resources[role].cell
			var radius:int=home_radii[seat][role]+1
			var best:Array=[]
			for q:Vector2i in layout.area(center,radius):
				if layout.distance(q-center)!=radius or not layout.district_cells[seat].has(q) or not can_walk(q):continue
				var found:Array=path(entry,q,previous)
				if found.size()>=2 and (best.is_empty() or found.size()<best.size()):best=found
			if best.is_empty():continue
			# Retain every original cell for minor routes, never smooth a
			# line across district boundaries or native resource masks.
			routes.append({"points":best.duplicate(),"smooth":best.duplicate(),"primary":false,"seat":seat,"role":"resource_feeder"})
			minor_segments+=best.size()-1;feeder_count+=1
	return primary_count==18
