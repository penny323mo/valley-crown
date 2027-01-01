extends "res://frontier_map_layout.gd"
## R102 isolated equal-neutral-resource parallel geometry candidate. NOT bound to a match, save codec,
## bridge, menu, native PCK or public export. Explicit ID and manifest digest
## only. Do not substitute this for V35 ring geometry in an old match.
const CANDIDATE_ID := "v102_parallel_fronts_equal_neutral_geometry_v1"
const MANIFEST_SHA := "c7fa574901421f4dfe15f4d37d30956362c8204cd01a8dc6625680ec69c441c2"
const R218_ID="v218_parallel_fronts_equal_service_geometry_v1"
const R218_MANIFEST_SHA="8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf"
# Native-only separate large map, never inferred from width/default route.
const LARGE_ID="vc_large_parallel_research_geometry_v1"
const LARGE_MANIFEST_SHA="7d1de790fb07c89bed840a3971fa4bbd5a51e44fa22f30a1f7925c00df50de57"
const LARGE_NATIVE_ARG="--vc-large-six-native-research"
const LARGE_SAVE_NATIVE_ARG="--vc-large-six-native-save-research"
static func large_save_native_requested()->bool:
	return not OS.has_feature("web") and OS.get_cmdline_user_args()==PackedStringArray([LARGE_SAVE_NATIVE_ARG])
static func large_native_requested()->bool:
	return (not OS.has_feature("web") and OS.get_cmdline_user_args()==PackedStringArray([LARGE_NATIVE_ARG])) or large_save_native_requested()
const R218_NATIVE_ARG="--r218-native-six-balanced-ore"
static func r218_native_requested()->bool:
	return not OS.has_feature("web") and R218_NATIVE_ARG in OS.get_cmdline_user_args()
# Distinct private Web export argument only; not the old native direct
# test argument, query string, storage or JavaScript command admission.
const R272_WEB_ARG="--r272-private-six-balanced-web"
static func r272_web_requested()->bool:
	return OS.has_feature("web") and R272_WEB_ARG in OS.get_cmdline_user_args()
static func r218_variant_requested()->bool:
	return r218_native_requested() or r272_web_requested()
var candidate_ready := false
var civic_keep_cells: Array = []
var neutral_stock_rows: Array = []
var crossroads_ridges:Dictionary={}
var opening_roster:Array=[]
var home_muster_cells:Array=[]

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

func describe_teams(assignment:Array=[])->Dictionary:
	if assignment.is_empty():assignment=[0,0,0,1,1,1]
	if not validate_team_assignment(assignment):return {"valid":false,"reason":"explicit parallel front teams required"}
	var report:=super.describe_teams(assignment)
	if not report.get("valid",false):return report
	# Team reflection fixes every neutral objective, unlike old ring turn.
	for row:Dictionary in report.landmarks:
		row["opposed_landmark"]=row.landmark
		if row.earliest_by_team[0]!=row.earliest_by_team[1]:return {"valid":false,"reason":"parallel-neutral-earliest-mismatch"}
	report["parallel_layout"]=true
	return report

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
	var alternate:bool=requested_layout_identity==R218_ID and r218_variant_requested()
	var large:bool=requested_layout_identity==LARGE_ID and large_native_requested()
	if count!=6 or requested_profile!="stronghold" or requested_resources!="belt" or requested_landscape!="plain" or requested_pattern!=0 or (requested_layout_identity!=CANDIDATE_ID and not alternate and not large):
		return _abort("explicit R45 parallel-front source candidate identity required")
	var path:String=get_script().resource_path.get_base_dir().path_join("candidate-layout-large-six-research.json" if large else ("candidate-layout-balanced-r218.json" if alternate else "candidate-layout-balanced-r102.json"))
	var source:=FileAccess.get_file_as_string(path)
	if source.sha256_text()!=(LARGE_MANIFEST_SHA if large else (R218_MANIFEST_SHA if alternate else MANIFEST_SHA)):return _abort("candidate manifest digest mismatch")
	var decoded=JSON.parse_string(source)
	if typeof(decoded)!=TYPE_DICTIONARY or decoded.get("schema","")!=requested_layout_identity:return _abort("candidate manifest schema mismatch")
	var data:Dictionary=decoded
	player_count=6;hex=true;radius=194 if large else 168;width=2*radius+1;keep_radius=4;keep_entry_offset=5;yard_radius=4
	if int(data.get("radius",-1))!=radius or int(data.get("map_size",-1))!=width:return _abort("candidate explicit dimensions")
	# The inherited ring geometry methods are NOT supported by this identity.
	base_ring=0;inner_ring=0;central_gate_half_width=0
	mirror_layout_id=requested_layout_identity;profile_id=requested_profile;resource_profile=requested_resources;resource_pattern=0;landscape_profile=requested_landscape
	seats.clear();neutral.clear();stock_mask.clear();stock_cover.clear();reclaimed.clear()
	district_cells.clear();artery_paths.clear();artery_cells.clear();geometry_error=""
	pond_cells.clear();pond_centers.clear();highland_cells.clear();civic_keep_cells.clear();neutral_stock_rows.clear()
	crossroads_ridges.clear();opening_roster.clear();home_muster_cells.clear()
	solid.resize(width*width);solid.fill(0)
	# Critical native BFS invariant: every bounding-box cell outside the
	# axial interior is permanently blocked, not just can_walk() guarded.
	# The fast flat-array search relies on this ring to prevent row wrapping.
	for y:int in range(-radius,radius+1):
		for x:int in range(-radius,radius+1):
			var c:=Vector2i(x,y)
			if distance(c)>=radius:solid[index(c)]=1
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
		var yards:Array[Vector2i]=[]
		for coordinate:Array in r.pads:yards.append(_point(coordinate))
		var roster:Array[Vector2i]=[]
		for coordinate:Array in r.roster:roster.append(_point(coordinate))
		if yards.size()!=6 or roster.size()!=9:return _abort("candidate pad/roster count")
		var drive:Array[Vector2i]=[]
		for coordinate:Array in data.local_muster_drive:drive.append(keep+seat_local(_point(coordinate),s))
		opening_roster.append(roster);home_muster_cells.append(drive)
		seats.append({"keep":keep,"entry":entry,"team":int(r.team),"role":role_for_seat([0,0,0,1,1,1],s),"yards":yards,"resources":resources})
	for r:Dictionary in data.neutral_stocks:
		var c:=_point(r.cell)
		var mask:=area(c,int(r.radius))
		if not _insert_mask(mask,all_masks) or mask.any(func(p):return home_all.has(p)):
			return _abort("candidate neutral stock overlap")
		stock_mask[c]=mask
		neutral_stock_rows.append({"flag":int(r.flag),"center":c,"kind":int(r.kind),"amount":int(r.amount),"radius":int(r.radius)})
	# Off-home mirrored ridge geometry is physically real, not decoration.
	for raw:Array in data.terrain_ridge_cells:
		var c:=_point(raw)
		if distance(c)>=radius or all_masks.has(c) or home_all.has(c) or c in neutral:return _abort("candidate ridge overlap")
		static_masks[c]=true;all_masks[c]=true;highland_cells[c]=true;crossroads_ridges[c]=true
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
	# All six full suggested masks, actor geometry and service routes validated
	# against complete current static geometry, without actually reserving them.
	for s:int in player_count:
		var domain:Dictionary=district_cells[s].duplicate()
		var occupied:Dictionary={}
		var e:Vector2i=seats[s].entry
		for c:Vector2i in seats[s].yards:
			for q:Vector2i in area(c,yard_radius):
				if not domain.has(q) or occupied.has(q) or not can_walk(q) or artery_cells.has(q) or q in home_muster_cells[s]:return _abort("candidate pad blocked")
				occupied[q]=true;domain.erase(q)
		if occupied.size()!=366:return _abort("candidate complete pad mask count")
		for j:int in opening_roster[s].size():
			var c:Vector2i=opening_roster[s][j]
			if not domain.has(c) or not can_walk(c) or c==e or artery_cells.has(c) or c in home_muster_cells[s]:
				return _abort("candidate opening roster blocked")
			for k:int in range(j):
				if world_position(c-opening_roster[s][k],1.).length_squared()<2.75*2.75-.0001:return _abort("candidate opening actor overlap")
		var remaining:=spacious_reach(e,domain)
		if remaining.size()!=2699:return _abort("candidate pads break district reach")
		for row:Dictionary in seats[s].resources:
			if not area(row.cell,3).any(func(c):return remaining.has(c)):return _abort("candidate pads cut stock access")
	candidate_ready=true
	return true
