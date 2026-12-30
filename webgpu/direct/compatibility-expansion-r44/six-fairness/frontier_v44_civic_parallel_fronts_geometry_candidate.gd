extends "res://frontier_map_layout.gd"
## R44 standalone typed geometry candidate. NOT bound to a match, save codec,
## bridge, menu, native PCK or public export. Explicit ID and manifest digest
## only. Do not substitute this for V35 ring geometry in an old match.
const CANDIDATE_ID := "v44_civic_parallel_fronts_6p_geometry_candidate_v1"
const MANIFEST_SHA := "86ac3f9163e5abf733e6c438098b4ddc6037e868aebecca9e216d9779a43ae7d"
var candidate_ready := false
var civic_keep_cells: Array = []
var neutral_stock_rows: Array = []

func valley_square_team_layout()->bool:return false
func valley_hex_team_layout()->bool:return false
func mirror_team_layout()->bool:return false
func team_symmetry_layout()->bool:return false # Deliberately rejected by historical codec.

func seat_turns(seat:int)->int:
	# Facing only; NOT a valid substitute for seat_local() on reflected row.
	return 0 if seat<3 else 2

func seat_local(p:Vector2i,seat:int)->Vector2i:
	return p if seat<3 else Vector2i(-p.x,p.x+p.y)

func validate_team_assignment(assignment:Array)->bool:
	return assignment==[0,0,0,1,1,1]

func role_for_seat(assignment:Array,seat:int)->String:
	if not validate_team_assignment(assignment) or seat<0 or seat>5:return ""
	return ["parallel_left","parallel_center","parallel_right"][seat%3]

func _point(a:Array)->Vector2i:return Vector2i(int(a[0]),int(a[1]))

func _abort(reason:String)->bool:
	geometry_error=reason
	return false

func _insert_mask(mask:Array[Vector2i],owner_cells:Dictionary)->bool:
	for c:Vector2i in mask:
		if distance(c)>radius-1 or owner_cells.has(c):return false
	for c:Vector2i in mask:owner_cells[c]=true
	return true

func setup(count:int,requested_profile:String="compact",requested_resources:String="classic",requested_landscape:String="plain",requested_pattern:int=0,requested_layout_identity:String=LEGACY_LAYOUT)->bool:
	candidate_ready=false
	if count!=6 or requested_profile!="stronghold" or requested_resources!="belt" or requested_landscape!="plain" or requested_pattern!=0 or requested_layout_identity!=CANDIDATE_ID:
		return _abort("explicit R44 parallel-front source candidate identity required")
	var path:String=get_script().resource_path.get_base_dir().path_join("candidate-layout.json")
	var source:=FileAccess.get_file_as_string(path)
	if source.sha256_text()!=MANIFEST_SHA:return _abort("candidate manifest digest mismatch")
	var decoded=JSON.parse_string(source)
	if typeof(decoded)!=TYPE_DICTIONARY or decoded.get("schema","")!=CANDIDATE_ID:return _abort("candidate manifest schema mismatch")
	var data:Dictionary=decoded
	player_count=6;hex=true;radius=168;width=337;keep_radius=4;keep_entry_offset=5;yard_radius=4
	# The inherited ring geometry methods are NOT supported by this identity.
	base_ring=0;inner_ring=0;central_gate_half_width=0
	mirror_layout_id=CANDIDATE_ID;profile_id=requested_profile;resource_profile=requested_resources;resource_pattern=0;landscape_profile=requested_landscape
	seats.clear();neutral.clear();stock_mask.clear();stock_cover.clear();reclaimed.clear()
	district_cells.clear();artery_paths.clear();artery_cells.clear();geometry_error=""
	pond_cells.clear();pond_centers.clear();highland_cells.clear();civic_keep_cells.clear();neutral_stock_rows.clear()
	solid.resize(width*width);solid.fill(0)
	var static_masks:Dictionary={}
	var all_masks:Dictionary={}
	var home_all:Dictionary={}
	for row:Array in data.flags:neutral.append(_point(row))
	for s:int in player_count:
		var r:Dictionary=data.seats[s]
		var keep:=_point(r.keep)
		var entry:=_point(r.entry)
		if int(r.seat)!=s or int(r.team)!=(0 if s<3 else 1) or entry!=keep+seat_local(Vector2i(-5,0),s):
			return _abort("candidate seat transform invalid")
		var home:Dictionary={}
		for coordinate:Array in data.home_local_polygon_cells:
			var c:=keep+seat_local(_point(coordinate),s)
			if distance(c)>radius-1 or home_all.has(c):return _abort("candidate home overlap or boundary")
			if neutral.any(func(f):return distance(c-f)<=7):return _abort("candidate home neutral collar")
			home[c]=true;home_all[c]=true
		district_cells.append(home)
		var keep_mask:Array[Vector2i]=[]
		for coordinate:Array in data.keep_local_cells:keep_mask.append(keep+seat_local(_point(coordinate),s))
		if keep_mask.size()!=60 or not _insert_mask(keep_mask,static_masks) or not _insert_mask(keep_mask,all_masks):
			return _abort("candidate keep mask")
		civic_keep_cells.append(keep_mask)
		var resources:Array=[]
		for stock_row:Dictionary in data.local_stocks:
			var center:=keep+seat_local(_point(stock_row.cell),s)
			var mask:=area(center,int(stock_row.radius))
			if not mask.all(func(c):return home.has(c)) or not _insert_mask(mask,all_masks):return _abort("candidate home stock mask")
			stock_mask[center]=mask
			resources.append({"cell":center,"kind":int(stock_row.kind),"amount":int(stock_row.amount)})
		# Suggested native plot selection must be separately qualified. No fake
		# suggested pad positions or old-map assignments are inserted.
		var yards:Array[Vector2i]=[]
		seats.append({"keep":keep,"entry":entry,"team":int(r.team),"role":role_for_seat([0,0,0,1,1,1],s),"yards":yards,"resources":resources})
	for r:Dictionary in data.neutral_stocks:
		var c:=_point(r.cell)
		var mask:=area(c,int(r.radius))
		if not _insert_mask(mask,all_masks) or mask.any(func(p):return home_all.has(p)):
			return _abort("candidate neutral stock overlap")
		stock_mask[c]=mask
		neutral_stock_rows.append({"flag":int(r.flag),"center":c,"kind":int(r.kind),"amount":int(r.amount),"radius":int(r.radius)})
	for c:Vector2i in static_masks:solid[index(c)]=1
	static_solid=solid.duplicate()
	for c:Vector2i in stock_mask:
		for p:Vector2i in stock_mask[c]:
			var idx:=index(p);solid[idx]=1;stock_cover[idx]=int(stock_cover.get(idx,0))+1
	for s:int in player_count:
		var lanes:Array=[]
		var reserved:Dictionary={}
		var e:Vector2i=seats[s].entry
		for raw_path:Array in data.seats[s].routes:
			var points:Array[Vector2i]=[]
			for raw:Array in raw_path:points.append(_point(raw))
			if points.is_empty() or points[0]!=e or points[-1] not in neutral:return _abort("candidate route endpoints")
			var one:Dictionary={}
			for j:int in points.size():
				if j>0 and distance(points[j]-points[j-1])!=1:return _abort("candidate route disconnected")
				for c:Vector2i in area(points[j],1):
					if not can_walk(c) or (reserved.has(c) and distance(c-e)>4):return _abort("candidate route width or independence")
					one[c]=true;artery_cells[c]=true
			reserved.merge(one,true);lanes.append(points)
		if lanes.size()!=3:return _abort("candidate route count")
		artery_paths.append(lanes)
		var reached:=spacious_reach(e,district_cells[s])
		if reached.size()<2759:return _abort("candidate home area")
		if district_cells[s].keys().any(func(c):return can_walk(c) and not reached.has(c)):
			return _abort("candidate home isolated")
	candidate_ready=true
	return true
