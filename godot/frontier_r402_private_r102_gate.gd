extends RefCounted
## Pure exact private Web capability. This is not authentication, not a
## router or restore witness; actual router/view/hold checks are separate.
const ARG="--r402-private-six-r102-web"
const ARGS=["--vc-four-startup-memory-probe",ARG]
const MANIFEST="res://candidate-layout-balanced-r102.json"
const MANIFEST_SHA="c7fa574901421f4dfe15f4d37d30956362c8204cd01a8dc6625680ec69c441c2"
const SCENE="res://frontier_r46_parallel_fronts_view.tscn"
const VIEW="res://frontier_r46_parallel_fronts_view.gd"
const MODEL="res://frontier_v45_civic_parallel_fronts_match_candidate.gd"
const MODEL_ID="v102_parallel_fronts_equal_neutral_model_v1"
const GEOMETRY_ID="v102_parallel_fronts_equal_neutral_geometry_v1"
const PROFILE="vc-r402-private-r102-six-web/1"
static func exact_args(args:PackedStringArray)->bool:
	return args.size()==ARGS.size() and range(ARGS.size()).all(func(i):return args[i]==ARGS[i])
static func manifest_verified()->bool:
	return FileAccess.file_exists(MANIFEST) and FileAccess.get_sha256(MANIFEST)==MANIFEST_SHA
static func enabled()->bool:
	return OS.has_feature("web") and exact_args(OS.get_cmdline_user_args()) and manifest_verified() and ResourceLoader.exists(SCENE) and ResourceLoader.exists(VIEW) and ResourceLoader.exists(MODEL)

# Pure actual constructed state check, no capability or input grant. Called
# only by live held router for acceptance; native fixture may check values.
static func actual_fresh_model_proof(g)->Dictionary:
	if g==null or g.get_script()==null or g.get_script().resource_path!=MODEL or g.ticks!=0:return {}
	if g.open_identity!=MODEL_ID or g.map.mirror_layout_id!=GEOMETRY_ID or not g.openlands_enabled() or not g.roster_enabled() or not g.satellite_enabled() or g.satellite_fields.size()!=49:return {}
	var home:Array=[];var neutral:Array=[]
	for p:Dictionary in g.players:
		if p.stocks.size()!=10 or p.worker_ids.size()!=7 or p.troop_ids.size()!=2:return {}
		var sums:Array=[0,0,0]
		for id:int in p.stocks:
			if g.stock[id].owner!=p.seat or g.stock[id].source!=-1:return {}
			sums[g.stock[id].kind]+=g.stock[id].left
		if sums!=[660,840,240]:return {}
		home.append(sums)
	for flag:Dictionary in g.outposts:
		if flag.stocks.size()!=7:return {}
		var sums:Array=[0,0,0]
		for id:int in flag.stocks:
			if g.stock[id].owner!=-1:return {}
			sums[g.stock[id].kind]+=g.stock[id].left
		if sums!=[230,260,85]:return {}
		neutral.append(sums)
	if home.size()!=6 or neutral.size()!=7:return {}
	return {"ok":true,"actual_tick":g.ticks,"model":g.open_identity,"geometry":g.map.mirror_layout_id,"actual_home_totals":home,"actual_neutral_totals":neutral,"manifest_sha":MANIFEST_SHA,"r218_service_claim":false}
