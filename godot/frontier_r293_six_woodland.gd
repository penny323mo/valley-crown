extends "res://frontier_r82_native_environment.gd"
## Exact native duel/four/six-route authentic beech canopy, using the already qualified native
## R82 leaf/bark/mip source stages; never a merged mesh or new game object.
const DuelScope=preload("res://frontier_r62_duel_art_scope.gd")
const ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Occupancy=preload("res://frontier_team_role_occupancy.gd")
const R332Pine=preload("res://frontier_r332_six_pine_alpha.gd")
var r332_pine=R332Pine.new()
const R338Beech=preload("res://frontier_r338_six_beech_depth.gd")
var r338_beech=R338Beech.new()
const R293_PROFILE="vc-r293-native-six-authored-beech-private/1"
# Native R102 only: conservative ground shadow envelope includes an
# additional two full cells of padding for the existing filtered sun.
# Bounded candidate; if proof is unavailable the entire grove remains OFF.
const NATIVE_R102_SHADOW_MARGIN_CELLS:=2.
const NATIVE_R102_SHADOW_CELL_CAP:=256
const R293_MAX_GROVES:=2
# Exact native 4P only prototype. The existing authorized donor, each
# complete tree, texture resolution and collision footprint remain intact.
const R293_STRATEGIC_TREE_BUDGET:=10
const R293_STRATEGIC_GROVE_CAP:=3
const R293_STRATEGIC_NEAR_ENTER:=42.
const R293_STRATEGIC_NEAR_RETAIN:=38.
const R293_STRATEGIC_MEDIUM_PROMOTE:=46.
const R293_STRATEGIC_MEDIUM_ENTER:=22.
const R293_STRATEGIC_MEDIUM_RETAIN:=18.
var r293_strategic_failed:Dictionary={}

const R293_TREES:=3
const R293_ROOTS=[Vector2(-.42,-.27),Vector2(.43,-.24),Vector2(.02,.49)]
const R293_HEIGHTS=[.99,.82,.72]
const R293_LOAD_ORDER=["leaf","bark","normal"]
const R293_MIN_PROJECTED:=22.
const R293_MAX_HEIGHT:=3.35
# R348 current genuine authored beech already fits its original native
# radius-2 wood stock footprint. Avoid the prior unnecessary 3.35m cap
# on the actual 3.758m native grove. No individual axial distortion.
const R348_MATURE_HEIGHT_LIMIT:=3.76
const R348_MATURE_HEIGHTS=[.985,.89,.82]
const R348_MATURE_ROOTS=[Vector2(-.41,-.25),Vector2(.43,-.25),Vector2(.02,.50)]
# R353: five genuinely authored, individually transformed beech trees
# over the existing full radius-2 stock, with two younger peripheral
# trees and staggered canopy height. No new assets or native blockers.
# Maximum two near-camera groves stays fixed (57,080 mesh triangles).
const R353_DENSE_TREES:=5
const R353_DENSE_HEIGHTS=[.985,.89,.82,.73,.70]
const R353_DENSE_ROOTS=[Vector2(0.,-.12),Vector2(-.60,-.34),Vector2(.59,-.36),Vector2(.61,.57),Vector2(-.56,.61)]
const R353_TREE_TRIANGLES:=5708
var r293_bound:Dictionary={}
var r293_rejected:Dictionary={}
var r293_model:int=0
# Four's inherited ground cache lives in this same owner. The prior R82
# mixed forest remains an authenticated fallback only if the progressive
# beech source itself cannot be qualified in this session.
var r293_four_legacy:=false
const R293_FOUR_MASK_CELLS:=25
# Never reserve consecutive real process frames. The facade may take
# an opening frame first; all remaining art still has at least half.
const R293_FOUR_WORK_FRAME_GAP:=2
const R293_FOUR_HASH_CHUNK:=2097152
var r293_four_hash_original:HashingContext
var r293_four_hash_derived:HashingContext
var r293_four_hash_offset:int=0
var r293_four_hash_item:String=""
var r293_four_hash_peak_source_bytes:int=0
var r293_four_cadence:=false
var r293_four_architecture_frame:int=-1
var r293_four_last_work_frame:int=-100
var r293_index:int=0
var r293_stage:="species_auth"
var r293_ready:=false
var r293_error:=""
var r293_source_hull:PackedVector2Array=PackedVector2Array()
# R357: exact imported small source authentication is grouped by bytes,
# then real 2K leaf first. One temporary authentic five-tree grove can
# appear with retained original bark; all high-res bark/normal work keeps
# the existing one-operation/frame policy and byte budget. No final art
# claim until every exact high source and R338 material is current.
const R357_AUTH_MAX_FILES:=4
const R357_AUTH_MAX_BYTES:=393216
const R357_BEHIND_FRAME_SOURCE_RAW_BUDGET:=36350636
# R360: both admitted visible groves can replace sparse fallback pine
# immediately after the one authentic 2048 foliage asset is ready. Same
# eventual geometry cap; never add a third interim or mature grove.
const R357_EARLY_MAX_GROVES:=2
var r360_early_depth=R338Beech.new()
var r360_early_attempted_ids:Array[int]=[]
var r360_early_mount_ticks:Dictionary={}
var r357_auth_group_sizes:Array[int]=[]
var r357_auth_group_bytes:Array[int]=[]
var r357_early_ready:=false
var r357_early_hold:=""
var r357_original_rows:Array[Dictionary]=[]
var r357_early_mount_tick:int=-1
var r357_first_final_tick:int=-1
var r357_promoted_count:int=0

# R299: Godot Web exports imported GLB as an exact PackedScene + remap,
# not an original GLB byte stream. Actual R294 packed audit pins include
# the four original imported material dependencies. Native still requires
# the original authored GLB SHA. No raw alias or new asset.
const R299_WEB_PACKED_AUTH:Array[Dictionary]=[
	{"path":"res://art/native-r96-forest/tevy-european-beech-lod2-standard.glb.import","sha":"b4d83e8b2960cc14bc081328e15e82ae840cd034568de7c5864470ee24dc6306","bytes":195},
	{"path":"res://.godot/imported/tevy-european-beech-lod2-standard.glb-ceecf4cc67f6faab70b01e17a67e06db.scn","sha":"93bb967c676c85450694c99b265ee5f2f0837e6659427901c8eeea1846775bd2","bytes":284387},
	{"path":"res://art/native-r96-forest/tevy-european-beech-lod2-standard_beech_bark_color_128.png.import","sha":"c879df62a113273dc5f1bc3a7d363c82212bbc00cc07ea6a21b86e90a1d0c26a","bytes":310},
	{"path":"res://.godot/imported/tevy-european-beech-lod2-standard_beech_bark_color_128.png-316768b24708c3f44cbed058ca500902.ctex","sha":"1ee951cb19cde5b38359c18a16807577e2649b9d97d2a3fa64df7fbe8429c52e","bytes":39874},
	{"path":"res://art/native-r96-forest/tevy-european-beech-lod2-standard_beech_bark_normal_128.png.import","sha":"b4d6445ed3c47d3de07bd49ad507e79822d2ad6aa999ff074a2a610bdd8a822a","bytes":311},
	{"path":"res://.godot/imported/tevy-european-beech-lod2-standard_beech_bark_normal_128.png-ac54c91b8468c79af4a96d69c7d4ec14.ctex","sha":"2421a9d6ab56aab7152d6d19f22402ac6665e8f31a624f0c2d35afeed5e7b2b6","bytes":25150},
	{"path":"res://art/native-r96-forest/tevy-european-beech-lod2-standard_beech_leaves_color_512.png.import","sha":"24e51700f3dcd46eefc23aab17a004eb8ea5f25c4469f1e456196ac6b2ab6bcd","bytes":312},
	{"path":"res://.godot/imported/tevy-european-beech-lod2-standard_beech_leaves_color_512.png-4a46f0a4c0b0226ac8a089929b6ee1fb.ctex","sha":"8c9dcb03d3097ff186f4522bd23996ddac1018b9de8018b44ee65e509fda9ddd","bytes":147870},
	{"path":"res://art/native-r96-forest/tevy-european-beech-lod2-standard_beech_leaves_normal.png.import","sha":"186c799bd4378e9414c889191b45cb3c5e1e41ba90ecea449666ae24b3eb5ed9","bytes":309},
	{"path":"res://.godot/imported/tevy-european-beech-lod2-standard_beech_leaves_normal.png-2c4f7c55eab347c3849a4bfbede57524.ctex","sha":"72226f64d891209c321ebe8d2cfbe800205c5445689ae4b9663538346d750af0","bytes":226356},
]
# Private R402 only: imported PackedScene binary resource IDs may vary by
# clean import. Authenticate all nine stable remap/material dependencies
# exactly, then the actual authored three meshes (indices, positions, UV,
# normals/tangents, COLOR_0, hierarchy transforms, texture links). R218
# retains all ten original binary pins. Quantization tolerances are in
# source-space: positions 1e-5, UV/transforms 1e-6, directions 1e-4.
# Pins derived from exact original CC0 GLB SHA in TREES.beech on Godot 4.6.3.
const R402_BEECH_SEMANTIC:Dictionary={
	"tevy-european-beech-lod2-standard_branches_lod2":{"albedo_path":"res://art/native-r96-forest/tevy-european-beech-lod2-standard_beech_bark_color_128.png","colors":"d518c95d089d643a90f1fcc3ab38146a1304dca6e515183fc1d7f94eb9a070ec","indices":"4338c3dfeabeb41936d17e03bde415ee81b0a7403d440c399ddf757991612a39","material":"beech_bark_lod2","normal":"47266b8a58f342cf9f3c6d7814bea44fcc7867a23403b3749f908dd31ef25d08","normal_path":"res://art/native-r96-forest/tevy-european-beech-lod2-standard_beech_bark_normal_128.png","positions":"669f57bcdf0bf91c34fecb30b35350fca5318688a00956fef12fb0dc44188579","tangent":"4244a43aca517b0a5d181c993eb7474414109933c2d22052028042c08049a824","transform":"d0eb1dfd4cad457d208baf4f300542dc92d1dd7c610d16011dc103d452adf0d3","uv":"c5d03189bc4e7cc01f48084b5bf68674087471f1cf66d87000a8a9b412e8f339"},
	"tevy-european-beech-lod2-standard_leaves_lod2":{"albedo_path":"res://art/native-r96-forest/tevy-european-beech-lod2-standard_beech_leaves_color_512.png","colors":"c25bb7636acc21ad588db43242ad026f2f8517ee9a78816f20d06f0c23cd391a","indices":"6057f5ed319dbd85d017b0f190ccde33fc168c0478e1341d442cde63c6e39909","material":"beech_leaves_lod2","normal":"805ee10dc6481a2eb93d13daf09e32ba2365faff29c98d9d7ede5377a34e12ad","normal_path":"res://art/native-r96-forest/tevy-european-beech-lod2-standard_beech_leaves_normal.png","positions":"3be6c06d5947094c8f955b5e651f067bcc94e9a1f374d9a95e3d2316345b1288","tangent":"d06c8e71a6e4fcbd7558126ce865e86b01a942f27a70c27e5eefb3f7d7203c30","transform":"f14362dc8d720c6bf2f1227ed219b4f174189414c9c9929ef2b6a58602abd085","uv":"552219440331761bd8fee897b1bd63f06ac41afbdd77a6342177409cd72a3445"},
	"tevy-european-beech-lod2-standard_trunk_lod2":{"albedo_path":"res://art/native-r96-forest/tevy-european-beech-lod2-standard_beech_bark_color_128.png","colors":"b82c87c089b3fdf1b4bbf35b729fe8a181ce1e32249e0ab7ae8481960b928536","indices":"508f5fe64ca6a4808787371a9601a8c3653c74ff9f439a08f04d15759da83742","material":"beech_bark_lod2","normal":"0fcc263919db5f6e0038e679083d74a7334cd30dbb2d8185b024ba9ebb623db2","normal_path":"res://art/native-r96-forest/tevy-european-beech-lod2-standard_beech_bark_normal_128.png","positions":"10bdcf49cda80f0d7f15b0097a334fabe48e22a8b75167c6666fb3d4403e4a99","tangent":"ec809aeaa589d66af987477299557505a17cf215d6f44fc81b66beb50ef24677","transform":"db2e36009d8a9ac755168b8ce002101930ea28126d341775cc64659e6e8b0f50","uv":"321048ac5521aada154e7d60e8f5b094bba4b555b16d812d3b1ce921e0040fa4"},
}
var r402_auth_active:bool=false
# A packed SCN is an imported container, not the canonical authored GLB.
# Godot 4.6.3 may serialize different internal IDs/compressed containers;
# only the exact private semantic route may observe this bounded size.
const R402_BEECH_SCENE_PATH="res://.godot/imported/tevy-european-beech-lod2-standard.glb-ceecf4cc67f6faab70b01e17a67e06db.scn"
const R402_BEECH_SCENE_MIN_BYTES:=280000
const R402_BEECH_SCENE_MAX_BYTES:=289999
const R402_BEECH_SOURCE_RECEIPT={"path":"res://art/native-r96-forest/european-beech-CONVERSION-RECEIPT.json","bytes":5008,"sha":"e25779c026ccb035c08fe7487723714a35aa90952404cab674434b4969cd60c2"}
var r402_scene_observed_sha:String=""
var r402_scene_observed_bytes:int=0
var r402_source_receipt_verified:bool=false
var r299_auth_failure:String=""
var r402_semantic_verified:bool=false
var r402_actual_semantic:Dictionary={}

func _r402_digest(values:PackedInt32Array)->String:
	var ctx:=HashingContext.new()
	if ctx.start(HashingContext.HASH_SHA256)!=OK:return ""
	if ctx.update(values.to_byte_array())!=OK:return ""
	return ctx.finish().hex_encode()
func _r402_quant_array(values:Variant,factor:float)->String:
	var nums:=PackedInt32Array()
	if values is PackedVector3Array:
		for p:Vector3 in values:nums.append(roundi(p.x*factor));nums.append(roundi(p.y*factor));nums.append(roundi(p.z*factor))
	elif values is PackedVector2Array:
		for p:Vector2 in values:nums.append(roundi(p.x*factor));nums.append(roundi(p.y*factor))
	elif values is PackedFloat32Array:
		for p:float in values:nums.append(roundi(p*factor))
	elif values is PackedColorArray:
		for p:Color in values:
			for i in 4:nums.append(roundi(p[i]*factor))
	elif values is PackedInt32Array:nums=values
	else:return ""
	return _r402_digest(nums)
func _r402_signature(row:Dictionary)->Dictionary:
	var mesh:Mesh=row.mesh;var a:Array=mesh.surface_get_arrays(row.slot)
	var t:Transform3D=row.transform;var tr:=PackedVector3Array([t.basis.x,t.basis.y,t.basis.z,t.origin])
	var m:StandardMaterial3D=row.material
	return {"positions":_r402_quant_array(a[Mesh.ARRAY_VERTEX],100000.),"indices":_r402_quant_array(a[Mesh.ARRAY_INDEX],1.),"uv":_r402_quant_array(a[Mesh.ARRAY_TEX_UV],1000000.),"normal":_r402_quant_array(a[Mesh.ARRAY_NORMAL],10000.),"tangent":_r402_quant_array(a[Mesh.ARRAY_TANGENT],10000.),"colors":_r402_quant_array(a[Mesh.ARRAY_COLOR],255.),"transform":_r402_quant_array(tr,1000000.),"material":m.resource_name,"albedo_path":m.albedo_texture.resource_path if m.albedo_texture!=null else "","normal_path":m.normal_texture.resource_path if m.normal_texture!=null else ""}

func _r402_semantic_auth(rows:Array)->bool:
	if not r402_auth_active:return true
	r402_semantic_verified=false;r402_actual_semantic.clear()
	if rows.size()!=R402_BEECH_SEMANTIC.size() or not r402_source_receipt_verified or r402_scene_observed_sha.is_empty() or r402_scene_observed_bytes<R402_BEECH_SCENE_MIN_BYTES or r402_scene_observed_bytes>R402_BEECH_SCENE_MAX_BYTES:return false
	var current:Dictionary={}
	for row:Dictionary in rows:
		var key:String=row.mesh.resource_name
		if not R402_BEECH_SEMANTIC.has(key) or current.has(key):return false
		var signature:Dictionary=_r402_signature(row)
		if signature!=R402_BEECH_SEMANTIC[key]:return false
		current[key]=signature
	r402_actual_semantic=current;r402_semantic_verified=true
	return true

# Only the router-released, exact private balanced R102 Web route. No
# public/default Web, historical R218, unheld title, or debug direct view.
func _r293_web_r402(v)->bool:
	return OS.has_feature("web") and ParallelScope.active_view(v) and v.sim.open_identity==ParallelScope.Model.PARALLEL_MODEL_ID and v.sim.map.mirror_layout_id==ParallelScope.Geometry.CANDIDATE_ID and not v.sim.r218_identity() and v.has_method("r402_web_route_gate_valid") and v.r402_web_route_gate_valid(false)

# Exact already admitted two-player route of the default private diagnostic
# loopback pack, never default Web, public R15, old R218 or direct scene.
# Model, camera, fog and the actual original controller stay authoritative.
func _r455_web_duel(v)->bool:
	if not OS.has_feature("web") or OS.get_cmdline_user_args()!=PackedStringArray(["--vc-four-startup-memory-probe"]) or not DuelScope.active_view(v) or v.get_tree().current_scene!=v:return false
	var router:Node=v.get_node_or_null("/root/R121NativeMatchRouter")
	if not is_instance_valid(router) or router.get_script()==null or router.get_script().resource_path!="res://frontier_r121_native_match_router.gd":return false
	return not router.pending and router.current_count==2 and not router.r402_private_six_requested() and not router.r272_private_six_requested() and router._actual_match(v,router._mode_row(2))

# Existing direct private 4P title route only. The exact native fresh
# model/controller and no-legacy-save proof are already required by
# R51.start_lab. Manual-create-only records stay unchanged.
func _r457_web_four(v)->bool:
	if not OS.has_feature("web") or OS.get_cmdline_user_args()!=PackedStringArray(["--vc-four-startup-memory-probe"]) or not Scope.active_view(v) or v.get_tree().current_scene!=v:return false
	var router:Node=v.get_node_or_null("/root/R121NativeMatchRouter")
	if not is_instance_valid(router) or router.get_script()==null or router.get_script().resource_path!="res://frontier_r121_native_match_router.gd":return false
	if router.pending or router.current_count!=4 or router.r402_private_six_requested() or router.r272_private_six_requested() or not router._actual_match(v,router._mode_row(4)):return false
	return not v.r148_continue_enabled() and v.last_start.get("entry",false) and v.last_start.get("rebuild",false) and v.last_start.get("bound_controller",false) and v.last_start.get("view_scope",false) and v.last_start.get("no_legacy_save_button",false)

var r299_auth_index:int=0
var r299_verified_packed:Dictionary={}
var r299_native_raw_verified:=false

func _r299_auth_fail(path:String,reason:String)->bool:
	r299_auth_failure=path+":"+reason
	return false

func _r299_auth_source_step(v)->bool:
	# Actual per-frame 4-member / 384KiB cap, including source receipt.
	# Native exact original GLB and historical R218 imported pins remain.
	r299_auth_failure=""
	if not OS.has_feature("web"):
		r299_native_raw_verified=FileAccess.file_exists(TREES.beech.path) and FileAccess.get_sha256(TREES.beech.path)==TREES.beech.sha
		return r299_native_raw_verified
	r402_auth_active=_r293_web_r402(v) or _r455_web_duel(v) or _r457_web_four(v)
	if r299_auth_index>=R299_WEB_PACKED_AUTH.size():return false
	var count:=0;var group_bytes:=0
	if r402_auth_active and not r402_source_receipt_verified:
		# Exact existing archive receipt names the canonical 829176-byte
		# original decoded GLB and SHA; raw GLB itself is not in Web PCK.
		var source:Dictionary=R402_BEECH_SOURCE_RECEIPT
		var receipt:=FileAccess.open(source.path,FileAccess.READ)
		if receipt==null:return _r299_auth_fail(source.path,"missing original conversion receipt")
		var receipt_size:int=receipt.get_length()
		receipt.close()
		if receipt_size!=source.bytes or FileAccess.get_sha256(source.path)!=source.sha:return _r299_auth_fail(source.path,"original conversion receipt mismatch")
		r402_source_receipt_verified=true
		count=1;group_bytes=receipt_size
	while r299_auth_index<R299_WEB_PACKED_AUTH.size() and count<R357_AUTH_MAX_FILES:
		var pin:Dictionary=R299_WEB_PACKED_AUTH[r299_auth_index]
		var semantic_scene:bool=r402_auth_active and r299_auth_index==1 and pin.path==R402_BEECH_SCENE_PATH
		var stream:=FileAccess.open(pin.path,FileAccess.READ)
		if stream==null:return _r299_auth_fail(pin.path,"missing packed source")
		var size:int=stream.get_length()
		stream.close()
		if size<=0 or size>R357_AUTH_MAX_BYTES:return _r299_auth_fail(pin.path,"packed length exceeds group cap")
		if semantic_scene:
			if size<R402_BEECH_SCENE_MIN_BYTES or size>R402_BEECH_SCENE_MAX_BYTES:return _r299_auth_fail(pin.path,"imported scene outside bounded semantic container size "+str(size))
		elif size!=int(pin.bytes):return _r299_auth_fail(pin.path,"exact packed length mismatch "+str(size))
		if group_bytes+size>R357_AUTH_MAX_BYTES:break
		var actual_sha:String=FileAccess.get_sha256(pin.path)
		if semantic_scene:
			# Record, do not trust this variable binary hash. Every original
			# vertex/UV/normal/tangent/color/index/transform and material
			# fingerprint still has to match before any authored mount.
			if actual_sha.length()!=64:return _r299_auth_fail(pin.path,"imported scene digest absent")
			r402_scene_observed_sha=actual_sha;r402_scene_observed_bytes=size
		else:
			if actual_sha!=pin.sha:return _r299_auth_fail(pin.path,"exact packed SHA mismatch")
			r299_verified_packed[pin.path]=pin.sha
		r299_auth_index+=1;count+=1;group_bytes+=size
	if count<=0:return false
	r357_auth_group_sizes.append(count);r357_auth_group_bytes.append(group_bytes)
	return true

func _r299_packed_chain_ready()->bool:
	if not OS.has_feature("web"):return r299_native_raw_verified
	if r402_auth_active:return r299_verified_packed.size()==R299_WEB_PACKED_AUTH.size()-1 and r402_source_receipt_verified and not r402_scene_observed_sha.is_empty() and r402_scene_observed_bytes>=R402_BEECH_SCENE_MIN_BYTES and r402_scene_observed_bytes<=R402_BEECH_SCENE_MAX_BYTES
	return r299_verified_packed.size()==R299_WEB_PACKED_AUTH.size()

func _r299_source_authenticated()->bool:
	return _r299_packed_chain_ready() and (not r402_auth_active or r402_semantic_verified)

func _r293_native_r102(v)->bool:
	# This exact native six route is already admitted by the canonical
	# router. No change to map identity, native admission, or Web flags.
	return not OS.has_feature("web") and ParallelScope.active_view(v) and v.sim.open_identity==ParallelScope.Model.PARALLEL_MODEL_ID and v.sim.map.mirror_layout_id==ParallelScope.Geometry.CANDIDATE_ID and not v.sim.r218_identity()

# Explicit private 389 title route; never relax the old R102 shadow
# gate or accept a direct/debug actor, Web or another map identity.
func _r293_native_large(v)->bool:
	if OS.has_feature("web") or not ParallelScope.active_view(v) or not v.sim.large_identity() or v.get_tree().current_scene!=v:return false
	var router:Node=v.get_node_or_null("/root/R121NativeMatchRouter")
	if router==null:return false
	if v.r_native_large_save_mode():return true
	return router.large_private_native_admitted() and router._exact_view(v,router.LARGE_NATIVE_ROW) and ((router.pending and router.r272_pending_count==router.LARGE_MODE and router.current_count==4 and router.actual_source_view_id!=0) or (not router.pending and router.large_native_mode==router.LARGE_MODE and router.current_count==6))

func _r293_four(v)->bool:
	return Scope.active_view(v) and model_id==v.sim.get_instance_id()

# Native Duel only: no change to Web admission or the canonical 4/6P lane.
func _r293_duel(v)->bool:
	return not OS.has_feature("web") and DuelScope.active_view(v)

func _r293_strategic(v)->bool:
	return not OS.has_feature("web") and _r293_four(v) and not r293_four_legacy

func _r293_square(v)->bool:
	return _r293_four(v) or _r293_duel(v) or _r455_web_duel(v) or _r457_web_four(v)

func bind_ground(v)->bool:
	var ok:bool=super.bind_ground(v)
	if ok:r293_model=model_id
	return ok

func _r293_reset_keep_four_ground():
	# Temporary view-state retirement must not drop the existing exact
	# four-player terrain normal-map ownership. No second texture load.
	var saved_normals:Dictionary=normals.duplicate()
	var saved_material:ShaderMaterial=material
	var saved_model:int=model_id
	var saved_error:String=ground_error
	reset()
	normals=saved_normals;material=saved_material;model_id=saved_model;ground_error=saved_error

func _r293_scope(v)->bool:
	# The original R218 (including its exact private Web route) stays
	# separate. Native R102 now shares the same exact asset and cell gates.
	return _r293_square(v) or (ParallelScope.active_view(v) and (v.sim.r218_identity() or _r293_native_r102(v) or _r293_native_large(v) or _r293_web_r402(v)) and not v.staff_overview)

# Additional medium tier for the already-qualified exact private Web
# 2/4/R102 routes only. Preserve two primary dense groves and reuse the
# same three authenticated original Mesh/material resources. No new
# texture loads, no downsample or new shadows/stock/query objects.
const R462_WEB_MEDIUM_GROVES:=2
const R462_WEB_MEDIUM_TREES:=3
const R462_WEB_MEDIUM_FRAME_GAP:=3
const R462_WEB_MEDIUM_SCREEN_ENTER:=.15
const R462_WEB_MEDIUM_SCREEN_RETAIN:=.08
var r462_web_medium_failed:Dictionary={}
var r462_web_medium_last_frame:int=-100
func _r462_web_medium_scope(v)->bool:
	return _r455_web_duel(v) or _r457_web_four(v) or (_r293_web_r402(v) and (not v.has_method("_r455_team_spectator_active") or not v._r455_team_spectator_active()))
func _r462_web_medium_ids()->Array:
	return r293_bound.keys().filter(func(id):return r293_bound[id].get("r462_web_medium",false))
func _r458_web_primary_count()->int:
	return r293_bound.size()-_r462_web_medium_ids().size()
func _r462_web_medium_source_ready()->bool:
	return r293_ready and r338_beech.ready and r402_auth_active and r402_semantic_verified and _r299_source_authenticated() and r293_error.is_empty() and species.has("beech") and species.beech.rows.size()==3
func _r462_web_medium_step(v,ids:Array)->void:
	if not _r462_web_medium_source_ready() or _r458_web_primary_count()<R293_MAX_GROVES or _r462_web_medium_ids().size()>=R462_WEB_MEDIUM_GROVES:return
	var frame:int=Engine.get_process_frames()
	if frame-r462_web_medium_last_frame<R462_WEB_MEDIUM_FRAME_GAP:return
	for id:int in ids:
		if r462_web_medium_failed.has(id):continue
		var piece:=_r293_stock(v,id)
		if piece==null or piece.layers==0 or _r456_duel_screen_fraction(v,piece)<R462_WEB_MEDIUM_SCREEN_ENTER:continue
		var started:int=_r113_begin_work()
		if started<0:return
		r462_web_medium_last_frame=frame
		var prior_stock:Dictionary=v.sim.stock[id]
		var prior_mask:Array=v.sim.map.stock_mask[prior_stock.pos]
		var prior_query=piece.get_meta("belt_original_mesh")
		var prior_mesh:Mesh=piece.mesh
		var prior:Dictionary={"stock":id,"actual_prior_full_current_mask_cells":prior_mask.size(),"actual_prior_full_current":prior_mask.all(func(c):return _current(v,c)),"actual_prior_projected_fraction":_r456_duel_screen_fraction(v,piece),"actual_prior_projected_rect":_r462_web_medium_screen_rect(v,piece),"actual_prior_layers":piece.layers,"actual_prior_mesh":str(prior_mesh.get_instance_id()),"actual_prior_query":str(prior_query.get_instance_id()) if prior_query is Mesh else "","actual_prior_stock_left":prior_stock.left,"actual_prior_owner":prior_stock.owner,"actual_prior_kind":prior_stock.kind,"actual_prior_tick":v.sim.ticks,"actual_prior_process_frame":frame}
		var ok:bool=_r293_mount(v,id,piece,false,R462_WEB_MEDIUM_TREES)
		if ok:
			var row:Dictionary=r293_bound[id]
			# Existing _mount must prove exact three-tree source reuse and
			# legal fit; no dense substitution or hidden card suppression.
			ok=row.r353_tree_count==R462_WEB_MEDIUM_TREES and row.nodes.size()==R462_WEB_MEDIUM_TREES*3 and not row.r357_early and prior.actual_prior_full_current and prior.actual_prior_projected_fraction>=R462_WEB_MEDIUM_SCREEN_ENTER and prior.actual_prior_layers!=0 and not prior.actual_prior_query.is_empty() and piece.mesh==prior_mesh and piece.get_meta("belt_original_mesh")==prior_query and v.sim.stock[id].left==prior.actual_prior_stock_left and _r293_stock(v,id)==piece
			if ok:
				row["r462_web_medium"]=true
				prior["actual_same_stock_query_mesh_quantity_at_mount"]=true
				row["r462_prior_eligible"]=prior
				r293_bound[id]=row
			else:_r293_restore(id)
		if not ok:r462_web_medium_failed[id]=true
		_r113_record_work(v,"r462_private_web_three_tree_medium",started,ok)
		return
func _r462_web_medium_screen_rect(v,piece:MeshInstance3D)->Array:
	var bounds:=Rect2();var first:=true
	for vertex:Vector3 in _corners(piece.mesh.get_aabb()):
		var point:Vector3=piece.global_transform*vertex
		if not point.is_finite() or v.camera.is_position_behind(point):return []
		var screen:Vector2=v.camera.unproject_position(point)
		if not screen.is_finite():return []
		bounds=Rect2(screen,Vector2.ZERO) if first else bounds.expand(screen);first=false
	return [bounds.position.x,bounds.position.y,bounds.size.x,bounds.size.y] if bounds.has_area() else []
func _r462_web_medium_receipt(v)->Dictionary:
	var rows:Array=[]
	var candidates:Array=[]
	var primary:int=0
	var primary_mesh_ids:Dictionary={};var primary_material_ids:Dictionary={}
	if _r462_web_medium_scope(v) and r293_model==v.sim.get_instance_id():
		# Collect only complete, current authenticated primary render rows.
		# Never grant reuse evidence from a stale/failing partial row.
		if _r462_web_medium_source_ready():
			for primary_id:int in r293_bound:
				var primary_row:Dictionary=r293_bound[primary_id]
				if primary_row.get("r462_web_medium",false) or primary_row.get("r357_early",false):continue
				var primary_piece:=_r293_stock(v,primary_id)
				var primary_holder:Node3D=primary_row.holder
				var count:int=int(primary_row.r353_tree_count)
				if primary_piece==null or primary_piece!=primary_row.piece or primary_piece.mesh!=primary_row.old_mesh or primary_piece.layers!=0 or not is_instance_valid(primary_holder) or primary_holder.get_parent()!=primary_piece or not primary_holder.is_visible_in_tree() or count not in [R293_TREES,R353_DENSE_TREES] or primary_row.nodes.size()!=count*3 or primary_row.r348_planned_local_poses.size()!=count*3:continue
				var mesh_ids:Dictionary={};var material_ids:Dictionary={}
				var total:int=0;var primary_valid:=true
				for i:int in primary_row.nodes.size():
					var node:MeshInstance3D=primary_row.nodes[i]
					if not is_instance_valid(node) or not node.is_visible_in_tree() or node.get_parent()!=primary_holder:primary_valid=false;break
					var source:Dictionary=species.beech.rows[posmod(i,3)]
					var prior:StandardMaterial3D=source.material
					if floori(float(i)/3.) in [1,3] and prior.albedo_texture==leaf_textures.beech:prior=beech_shade
					var current:Material=node.get_active_material(0)
					var finished:Dictionary=r338_beech.current(self,node,0)
					if node.mesh!=source.mesh or current==null or current!=r338_beech.pick(prior) or node.layers!=primary_row.layers or not node.transform.is_equal_approx(primary_row.r348_planned_local_poses[i]) or not finished.get("r338_actual_same_mesh_and_source_vertices",false) or not finished.get("actual_albedo_bound",false):primary_valid=false;break
					mesh_ids[str(node.mesh.get_instance_id())]=true
					material_ids[str(current.get_instance_id())]=true
					total+=int((node.mesh as ArrayMesh).surface_get_array_index_len(0)/3)
				if primary_valid and total==count*R353_TREE_TRIANGLES:
					primary+=1
					primary_mesh_ids.merge(mesh_ids,true)
					primary_material_ids.merge(material_ids,true)
		for id:int in _r462_web_medium_ids():
			var row:Dictionary=r293_bound[id]
			var piece:=_r293_stock(v,id)
			if piece==null or piece!=row.piece or piece.mesh!=row.old_mesh or piece.layers!=0 or not is_instance_valid(row.holder) or not row.holder.is_visible_in_tree() or row.nodes.size()!=9:continue
			var actual_parts:Array=[];var tri:int=0;var valid:=true
			for i:int in row.nodes.size():
				var n:MeshInstance3D=row.nodes[i]
				if not is_instance_valid(n):valid=false;break
				var source:Dictionary=species.beech.rows[posmod(i,3)]
				var mat:StandardMaterial3D=source.material
				if floori(float(i)/3.) in [1,3] and mat.albedo_texture==leaf_textures.beech:mat=beech_shade
				var finished:Dictionary=r338_beech.current(self,n,0)
				if not n.is_visible_in_tree() or n.mesh!=source.mesh or n.get_active_material(0)!=r338_beech.pick(mat) or not n.transform.is_equal_approx(row.r348_planned_local_poses[i]) or n.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or not finished.get("r338_actual_same_mesh_and_source_vertices",false) or not finished.get("actual_albedo_bound",false):valid=false;break
				var mid:String=str(n.mesh.get_instance_id());var sid:String=str(n.get_active_material(0).get_instance_id())
				if not primary_mesh_ids.has(mid) or not primary_material_ids.has(sid):valid=false;break
				tri+=int(n.mesh.surface_get_array_index_len(0)/3)
				actual_parts.append({"mesh":str(n.mesh.get_instance_id()),"material":str(n.get_active_material(0).get_instance_id()),"source_role":n.mesh.surface_get_material(0).resource_name})
			if valid and tri==R462_WEB_MEDIUM_TREES*R353_TREE_TRIANGLES:
				rows.append({"stock":id,"actual_full_current_mask_cells":v.sim.map.stock_mask[v.sim.stock[id].pos].size(),"actual_prior_mesh_query_retained":true,"actual_admission":row.get("r462_prior_eligible",{}),"actual_screen_fraction":_r456_duel_screen_fraction(v,piece),"actual_prior_projected_rect":_r462_web_medium_screen_rect(v,piece),"actual_source_parts":actual_parts,"actual_triangles":tri,"actual_source_material_reused":true,"actual_shadow_parts_on":0})
		# Only current whole-stock and screen-intersecting legacy geometry;
		# do not expose hidden or unavailable records through this receipt.
		for id:int in v.resource_views:
			if r293_bound.has(id):continue
			var piece:=_r293_stock(v,id)
			if piece==null or piece.layers==0:continue
			var fraction:float=_r456_duel_screen_fraction(v,piece)
			if fraction>=R462_WEB_MEDIUM_SCREEN_ENTER:
				candidates.append({"stock":id,"actual_screen_fraction":fraction,"actual_prior_projected_rect":_r462_web_medium_screen_rect(v,piece),"actual_full_current_mask_cells":v.sim.map.stock_mask[v.sim.stock[id].pos].size()})
				if candidates.size()>=8:break
	return {"schema":"vc-r462-private-web-medium-authored-woodland/1","actual_scope":_r462_web_medium_scope(v),"actual_primary_count":primary,"actual_primary_mesh_ids":primary_mesh_ids.keys(),"actual_primary_material_ids":primary_material_ids.keys(),"actual_medium":rows,"actual_current_eligible_legacy":candidates,"max_extra_medium_groves":R462_WEB_MEDIUM_GROVES,"max_total_groves":R293_MAX_GROVES+R462_WEB_MEDIUM_GROVES,"max_total_source_triangles":(R293_MAX_GROVES*R353_DENSE_TREES+R462_WEB_MEDIUM_GROVES*R462_WEB_MEDIUM_TREES)*R353_TREE_TRIANGLES,"actual_extra_texture_or_mesh_upload_claim":false,"actual_raster_verified":false,"phone_verified":false}

func _r293_restore(id:int):
	var row:Dictionary=r293_bound[id]
	var piece:MeshInstance3D=row.piece
	if is_instance_valid(piece) and piece.layers==0:piece.layers=row.layers
	var holder:Node3D=row.holder
	if is_instance_valid(holder):
		holder.hide()
		if holder.get_parent()!=null:holder.get_parent().remove_child(holder)
		holder.queue_free()
	r293_bound.erase(id)

func reset():
	r338_beech.reset()
	r360_early_depth.reset();r360_early_attempted_ids.clear();r360_early_mount_ticks.clear()
	r332_pine.reset()
	for id:int in r293_bound.keys():_r293_restore(id)
	r293_bound.clear();r293_rejected.clear();r293_strategic_failed.clear();r462_web_medium_failed.clear();r462_web_medium_last_frame=-100;r293_model=0;r293_four_legacy=false;r293_four_cadence=false;r293_four_architecture_frame=-1;r293_four_last_work_frame=-100
	_r293_four_hash_reset();r293_four_hash_peak_source_bytes=0
	r293_index=0;r293_stage="species_auth";r293_ready=false;r293_error="";r293_source_hull.clear()
	r357_auth_group_sizes.clear();r357_auth_group_bytes.clear();r357_early_ready=false;r357_early_hold=""
	r357_original_rows.clear();r357_early_mount_tick=-1;r357_first_final_tick=-1;r357_promoted_count=0
	r299_auth_index=0;r299_verified_packed.clear();r299_native_raw_verified=false
	r402_auth_active=false;r402_scene_observed_sha="";r402_scene_observed_bytes=0;r402_source_receipt_verified=false;r299_auth_failure="";r402_semantic_verified=false;r402_actual_semantic.clear()
	super.reset()

func _r293_four_hash_reset():
	r293_four_hash_original=null;r293_four_hash_derived=null
	r293_four_hash_offset=0;r293_four_hash_item=""

func _r293_hold(message:String):
	_r293_four_hash_reset()
	r293_error=message
	# A source failure must never leave the deliberately unfinished bark
	# as finished landscape. Restore exact original native fallback first.
	for id:int in r293_bound.keys():
		if r293_bound[id].get("r357_early",false):_r293_restore(id)
	r357_early_ready=false;r357_original_rows.clear();r360_early_depth.reset()
	_r113_clear_unmounted_source()

func _r357_work_allowed(v)->bool:
	return _r293_scope(v) and not v.match_paused and not v.orientation_suspended and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and v.touch.positions.is_empty() and v.pending.is_empty()

func _r357_prepare_early_species()->bool:
	# Same authored packed scene, original transforms and vertex arrays.
	# Material provenance is deliberately staged: leaf 2048 is already
	# genuine qualified R82; bark remains the exact imported 128x256 band
	# only until authentic later atlas and normal decoding have completed.
	if not _r299_packed_chain_ready() or not forest_coverage_verified.has("beech") or not leaf_textures.has("beech") or leaf_textures.beech.get_size()!=Vector2(2048,2048):return false
	var path:String=TREES.beech.path
	if not ResourceLoader.exists(path,"PackedScene"):return false
	var pack:=ResourceLoader.load(path,"PackedScene") as PackedScene
	if pack==null:return false
	var tree:=pack.instantiate();var original_rows:Array=[]
	var walked:bool=_walk(tree,Transform3D.IDENTITY,original_rows);tree.free()
	if not walked or original_rows.size()!=TREES.beech.surfaces:return false
	var geometry_guard=R338Beech.new()
	if R338Beech.ShaderSource.code.sha256_text()!=R338Beech.SHADER_SHA:return false
	var total:=0;var first:=true;var bounds:=AABB();var alpha_count:=0;var staged:Array[Dictionary]=[]
	for row:Dictionary in original_rows:
		if not geometry_guard._source(self,row):return false
		var src:=row.material as StandardMaterial3D
		if src==null:return false
		var qualified:StandardMaterial3D=src
		if src.resource_name==TREES.beech.leaf_role:
			qualified=_qualified_leaf("beech",src)
			if qualified==null or qualified.albedo_texture!=leaf_textures.beech:return false
			alpha_count+=1
		else:
			var bark:Dictionary=BARKS.beech;var np:Dictionary=R208_BARK_NORMALS.beech
			if src.resource_name not in bark.roles or src.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or src.albedo_texture==null or src.albedo_texture.get_size()!=Vector2(bark.old_width,bark.old_height) or not src.normal_enabled or src.normal_texture==null or src.normal_texture.resource_path!=np.old_path or src.normal_texture.get_size()!=Vector2(np.old_width,np.old_height):return false
		var item:Dictionary=row.duplicate();item.material=qualified
		staged.append(item);r357_original_rows.append(row)
		total+=int(row.triangles)
		for corner:Vector3 in _corners(row.mesh.get_aabb()):
			var q:Vector3=row.transform*corner
			if first:bounds=AABB(q,Vector3.ZERO);first=false
			else:bounds=bounds.expand(q)
	if geometry_guard.source_rows.size()!=3 or total!=TREES.beech.triangles or alpha_count!=1 or bounds.size.y<10. or minf(bounds.size.x,bounds.size.z)<3.:return false
	if not _r402_semantic_auth(original_rows):r293_error="R402 imported authored beech semantic signature held";return false
	# Use the same exact real crown depth shader from R338 for the initial
	# 2K leaf material. Authenticate both crown variants separately while
	# retaining original temporary bark; the future full-bark material
	# owner is still independent and performs its prior exact checks.
	for row:Dictionary in staged:
		var prior:StandardMaterial3D=row.material
		if prior.albedo_texture!=leaf_textures.beech:continue
		var lit:=geometry_guard._leaf(self,prior)
		if lit==null:return false
		geometry_guard.replacements[prior]=lit
	var shade:=geometry_guard._leaf(self,beech_shade)
	if shade==null:return false
	geometry_guard.replacements[beech_shade]=shade
	if geometry_guard.replacements.size()!=2 or geometry_guard.live_rows.size()!=2:return false
	geometry_guard.ready=true;geometry_guard.attempted=true
	r360_early_depth=geometry_guard
	species["beech"]={"rows":staged,"bounds":bounds}
	return _r293_prepare_source_hull()

func _r357_finish_species_materials()->bool:
	# Retain exactly the early imported source Mesh resources and transforms.
	# Do not re-import the scene or create a second high-resolution leaf map.
	if not r357_early_ready or r357_original_rows.size()!=3 or not species.has("beech") or not bark_textures.has("beech") or not r208_bark_normals.has("beech"):return false
	var rows:Array=species.beech.rows
	if rows.size()!=3:return false
	var staged:Array[Dictionary]=[]
	for i:int in rows.size():
		var row:Dictionary=rows[i];var src:Dictionary=r357_original_rows[i]
		if row.mesh!=src.mesh or row.transform!=src.transform or row.slot!=src.slot:return false
		var m:StandardMaterial3D=row.material
		if src.material.resource_name==TREES.beech.leaf_role:
			if m.albedo_texture!=leaf_textures.beech:return false
		else:
			m=_r107_qualified_bark("beech",src.material)
			if m==null or m.albedo_texture!=bark_textures.beech or m.normal_texture!=r208_bark_normals.beech:return false
		var next:Dictionary=row.duplicate();next.material=m;staged.append(next)
	species.beech.rows=staged
	return true

func _r357_raw_budget_ok(pin:Dictionary)->bool:
	# The exact same raw RGBA8 mip allocations as R354: <=36,350,636 bytes
	# across the three textures, with at most one pending decompressed source.
	# This is a source-byte cap, not a measured phone RSS/VRAM assertion.
	if not forest_load_raw.is_empty():return false
	var bytes:int=int(pin.raw_bytes)
	if leaf_textures.has("beech"):bytes+=int(TREES.beech.raw_bytes)
	if bark_textures.has("beech"):bytes+=int(BARKS.beech.raw_bytes)
	if r208_bark_normals.has("beech"):bytes+=int(R208_BARK_NORMALS.beech.raw_bytes)
	return bytes>0 and bytes<=R357_BEHIND_FRAME_SOURCE_RAW_BUDGET

# Square opening is otherwise blocked by two complete 22MB SHA passes
# (original alpha and corrected tiny mips) on one render frame each.
# Authenticate in <=2 MiB slices, updating both hash contexts from the
# same temporary slice. Do not mutate the source buffer until BOTH
# complete hashes match. Exact already-pinned 6P path is untouched.
func _r293_four_hash_step(item:String,pin:Dictionary)->bool:
	if item not in ["leaf","bark"] or forest_load_raw.size()!=int(pin.raw_bytes):return false
	var leaf:bool=item=="leaf"
	var cp:Dictionary=R114_COVERAGE_PINS.beech if leaf else {}
	if leaf and cp.source_sha!=pin.raw_sha:return false
	if r293_four_hash_item.is_empty():
		r293_four_hash_item=item;r293_four_hash_offset=0
		r293_four_hash_original=HashingContext.new()
		if r293_four_hash_original.start(HashingContext.HASH_SHA256)!=OK:return false
		if leaf:
			r293_four_hash_derived=HashingContext.new()
			if r293_four_hash_derived.start(HashingContext.HASH_SHA256)!=OK:return false
	if r293_four_hash_item!=item or r293_four_hash_original==null or (leaf and r293_four_hash_derived==null):return false
	var end:int=mini(forest_load_raw.size(),r293_four_hash_offset+R293_FOUR_HASH_CHUNK)
	var length:int=end-r293_four_hash_offset
	if length<=0:return false
	var tracked_source_bytes:int=forest_load_raw.size()+length
	if leaf_textures.has("beech"):tracked_source_bytes+=int(TREES.beech.raw_bytes)
	if bark_textures.has("beech"):tracked_source_bytes+=int(BARKS.beech.raw_bytes)
	if r208_bark_normals.has("beech"):tracked_source_bytes+=int(R208_BARK_NORMALS.beech.raw_bytes)
	if tracked_source_bytes>R357_BEHIND_FRAME_SOURCE_RAW_BUDGET:return false
	r293_four_hash_peak_source_bytes=maxi(r293_four_hash_peak_source_bytes,tracked_source_bytes)
	var chunk:=forest_load_raw.slice(r293_four_hash_offset,end)
	if chunk.size()!=length or r293_four_hash_original.update(chunk)!=OK:return false
	if leaf:
		for edit:Array in cp.changes:
			var at:int=edit[0]
			if at<r293_four_hash_offset or at>=end:continue
			var local:int=at-r293_four_hash_offset
			if posmod(at,4)!=3 or chunk[local]!=int(edit[1]) or int(edit[2])!=92 or int(edit[1])<=0 or int(edit[1])>=92:return false
			chunk[local]=int(edit[2])
		if r293_four_hash_derived.update(chunk)!=OK:return false
	chunk.clear();r293_four_hash_offset=end
	if end<forest_load_raw.size():return true
	if r293_four_hash_original.finish().hex_encode()!=pin.raw_sha:return false
	if leaf:
		if r293_four_hash_derived.finish().hex_encode()!=cp.derived_sha:return false
		# Only the authenticated exact four nonzero tiny-mip alpha bytes.
		for edit:Array in cp.changes:
			if forest_load_raw[int(edit[0])]!=int(edit[1]):return false
			forest_load_raw[int(edit[0])]=int(edit[2])
		forest_coverage_verified["beech"]={"actual_original_raw_sha_verified":cp.source_sha,"actual_derived_raw_sha_verified":cp.derived_sha,"actual_corrected_alpha_bytes":cp.changes.size()}
	_r293_four_hash_reset();r293_stage="upload"
	return true

# Only the beech lane; do not load spruce or create a whole new native
# forest cache. One authenticated decompression/hash/upload per real frame.
func _r293_load(v)->bool:
	if r293_ready:return true
	if not r293_error.is_empty():return false
	var started:int=_r113_begin_work()
	if started<0:return false
	var ok:=true
	var label:String=r293_stage
	if r293_stage=="species_auth":
		label="species_auth:"+R299_WEB_PACKED_AUTH[r299_auth_index].path if OS.has_feature("web") and r299_auth_index<R299_WEB_PACKED_AUTH.size() else "species_auth:native_raw"
		ok=_r299_auth_source_step(v)
		if not ok and not r299_auth_failure.is_empty():label="species_auth:"+r299_auth_failure
		if ok and _r299_packed_chain_ready():r293_stage="compressed"
	elif r293_stage=="species_early":
		ok=_r357_prepare_early_species()
		if ok:r357_early_ready=true;r293_stage="compressed"
		else:label="species_early_authored_source:"+r293_error if r402_auth_active else "species_early_authored_source"
	elif r293_stage=="species":
		ok=_r299_source_authenticated() and _r357_finish_species_materials()
		if not ok:label="species_final_authored_materials:"+forest_error
		if ok:r293_ready=true
	else:
		var item:String=R293_LOAD_ORDER[r293_index]
		var pin:Dictionary=TREES.beech if item=="leaf" else BARKS.beech if item=="bark" else R208_BARK_NORMALS.beech
		var path:String=FOREST_ROOT+String(pin.leaf_mips if item=="leaf" else pin.file)
		label=item+":"+r293_stage
		match r293_stage:
			"compressed":
				ok=_r357_raw_budget_ok(pin)
				if ok:
					forest_load_compressed=FileAccess.get_file_as_bytes(path)
					ok=forest_load_compressed.size()==pin.mip_bytes and _r113_hash_matches(forest_load_compressed,pin.mip_sha)
				if ok:r293_stage="decompress"
			"decompress":
				forest_load_raw=forest_load_compressed.decompress(int(pin.raw_bytes),FileAccess.COMPRESSION_ZSTD)
				forest_load_compressed.clear()
				ok=forest_load_raw.size()==pin.raw_bytes
				if ok:r293_stage="raw_sha"
			"raw_sha":
				if (_r293_square(v) or _r293_web_r402(v)) and item in ["leaf","bark"]:
					label=item+":raw_sha_chunk:"+str(r293_four_hash_offset)
					ok=_r293_four_hash_step(item,pin)
				else:
					ok=_r113_hash_matches(forest_load_raw,pin.raw_sha)
					if ok:r293_stage="coverage" if item=="leaf" else "upload"
			"coverage":
				# Existing 4P-compatible four corrected nonzero tiny-mip alpha
				# bytes; authored 2048 top mip and all RGB bytes remain unchanged.
				var cp:Dictionary=R114_COVERAGE_PINS.beech
				ok=pin.raw_sha==cp.source_sha
				for edit:Array in cp.changes:
					var at:int=edit[0]
					if at<0 or at>=forest_load_raw.size() or posmod(at,4)!=3 or forest_load_raw[at]!=edit[1] or int(edit[2])!=92 or int(edit[1])<=0 or int(edit[1])>=92:ok=false;break
					forest_load_raw[at]=edit[2]
				ok=ok and _r113_hash_matches(forest_load_raw,cp.derived_sha)
				if ok:
					forest_coverage_verified["beech"]={"actual_original_raw_sha_verified":cp.source_sha,"actual_derived_raw_sha_verified":cp.derived_sha,"actual_corrected_alpha_bytes":cp.changes.size()}
					r293_stage="upload"
			"upload":
				var im:=Image.create_from_data(int(pin.width),int(pin.height),true,Image.FORMAT_RGBA8,forest_load_raw)
				ok=im!=null and im.has_mipmaps() and im.get_mipmap_count()==pin.mip_count
				var tex:ImageTexture=ImageTexture.create_from_image(im) if ok else null
				ok=ok and tex!=null and tex.get_size()==Vector2(pin.width,pin.height)
				if ok:
					if item=="leaf":leaf_textures["beech"]=tex
					elif item=="bark":bark_textures["beech"]=tex
					else:r208_bark_normals["beech"]=tex
					forest_load_raw.clear();r293_index+=1
					r293_stage="species" if r293_index==R293_LOAD_ORDER.size() else "species_early" if r293_index==1 else "compressed"
			_:ok=false
	_r113_record_work(v,"six_beech:"+label,started,ok)
	if not ok:_r293_hold("exact existing beech source held "+label)
	return r293_ready

func _r293_stock(v,id:int)->MeshInstance3D:
	if r293_four_legacy and _r293_four(v):return super._r293_stock(v,id)
	if id<0 or id>=v.sim.stock.size() or not v.resource_views.has(id):return null
	var p:Dictionary=v.sim.stock[id]
	if p.kind!=1 or p.owner!=v.seat or p.source>=0 or p.left<=0 or id not in v.sim.players[v.seat].stocks or Field.is_field(v,id):return null
	if not v.sim.map.stock_mask.has(p.pos):return null
	var mask:Array=v.sim.map.stock_mask[p.pos]
	# Full authored radius-2 hex masks only. Radius-1 and fog edges retain
	# the original small landscape; no stock ownership/location inferred.
	# The canonical four opening uses radius-two square wood footprints.
	# Keep the six hex proof exactly unchanged; never admit a smaller mask.
	if mask.size()!=(R293_FOUR_MASK_CELLS if _r293_square(v) else 19) or not mask.all(func(c):return _current(v,c)):return null
	if not _in_camera(v,p):return null
	var pieces:Array=v.resource_views[id]
	if pieces.size()!=1 or not pieces[0] is MeshInstance3D:return null
	var piece:MeshInstance3D=pieces[0]
	if not piece.is_visible_in_tree() or not piece.has_meta("belt_photo_mesh") or not piece.has_meta("belt_original_mesh") or piece.mesh!=piece.get_meta("belt_photo_mesh") or piece.global_position.distance_to(v.where(p.pos))>.001 or not piece.global_transform.basis.is_equal_approx(Basis.IDENTITY):return null
	var h:float=piece.mesh.get_aabb().end.y
	var at:Vector3=v.where(p.pos)
	var projected:float=v.camera.unproject_position(at).distance_to(v.camera.unproject_position(at+Vector3.UP*h))
	var minimum:float=R293_MIN_PROJECTED
	if _r293_strategic(v) and r293_bound.has(id) and r293_bound[id].get("strategic_requested_trees",5)==3:minimum=R293_STRATEGIC_MEDIUM_RETAIN
	if h<1.8 or projected<minimum:return null
	return piece

# Exact private Duel only. Budget real authored replacements for prior
# stock geometry actually in the playfield, not the general camera's
# padded prefetch region. Projection is conservative AABB coverage,
# not a pixel/occlusion claim. Existing fog, fit and query gates remain.
const R456_DUEL_SCREEN_ENTER:=.15
const R456_DUEL_SCREEN_RETAIN:=.08
func _r456_duel_screen_fraction(v,piece:MeshInstance3D)->float:
	if not is_instance_valid(piece) or piece.mesh==null:return 0.
	var rect:=Rect2();var first:=true
	for vertex:Vector3 in _corners(piece.mesh.get_aabb()):
		var point:Vector3=piece.global_transform*vertex
		if not point.is_finite() or v.camera.is_position_behind(point):return 0.
		var screen:Vector2=v.camera.unproject_position(point)
		if not screen.is_finite():return 0.
		rect=Rect2(screen,Vector2.ZERO) if first else rect.expand(screen)
		first=false
	if not rect.has_area():return 0.
	var clip:Rect2=rect.intersection(v.get_viewport().get_visible_rect())
	return clampf(clip.get_area()/rect.get_area(),0.,1.) if clip.has_area() else 0.

func _r293_prepare_source_hull()->bool:
	# Source vertex envelope computed from actual imported positions and
	# actual donor hierarchy transforms once, not a guessed bounding box.
	var points:=PackedVector2Array()
	for row:Dictionary in species.beech.rows:
		var arrays:Array=row.mesh.surface_get_arrays(row.slot)
		var positions:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		for local:Vector3 in positions:
			var p:Vector3=row.transform*local
			points.append(Vector2(p.x,p.z))
	r293_source_hull=Geometry2D.convex_hull(points)
	if r293_source_hull.size()>1 and r293_source_hull[0].is_equal_approx(r293_source_hull[-1]):r293_source_hull.remove_at(r293_source_hull.size()-1)
	return r293_source_hull.size()>=3 and r293_source_hull.size()<=128

func _r113_begin_work()->int:
	# Existing 4P facade/units/roof stages share this process thread. At
	# least one free real frame between progressive forest source/mesh jobs;
	# facade may claim a frame first. Lifecycle returns remain immediate.
	var frame:int=Engine.get_process_frames()
	if r293_four_cadence and (frame==r293_four_architecture_frame or frame-r293_four_last_work_frame<R293_FOUR_WORK_FRAME_GAP):return -1
	var started:int=super._r113_begin_work()
	if started>=0 and r293_four_cadence:r293_four_last_work_frame=frame
	return started

func _r293_fit(v,p:Dictionary,placement:Transform3D)->bool:
	var mask:Array=v.sim.map.stock_mask[p.pos]
	var polygon:Array[Vector2]=[];var farthest:float=0.
	# The full convex envelope over-admits holes between leaves, while
	# every actual source triangle is inside it. Uniform Y rotation means
	# source Y cannot change any projected XZ location.
	for q:Vector2 in r293_source_hull:
		var local:Vector3=placement*Vector3(q.x,0.,q.y)
		var projected:=Vector2(local.x,local.z)
		polygon.append(projected);farthest=maxf(farthest,projected.length())
	# Square four stock is a complete 5×5 convex tile union. Strictly
	# containing every exact projected source hull vertex inside that
	# verified union proves all authored triangles contained, without
	# repeated SAT against hundreds of disjoint foreign cells. Six hex
	# remains on its existing conservative full SAT path.
	if _r293_square(v):
		var exact:Array=v.sim.map.area(p.pos,2)
		if exact.size()!=R293_FOUR_MASK_CELLS or mask.size()!=exact.size() or not exact.all(func(c):return c in mask and _current(v,c)):return false
		var origin:Vector3=v.where(p.pos)
		var half:float=v.CELL*.5
		for c:Vector2i in exact:
			var actual:Vector3=v.where(c)-origin
			if not is_equal_approx(actual.x,float(c.x-p.pos.x)*v.CELL) or not is_equal_approx(actual.z,float(c.y-p.pos.y)*v.CELL):return false
		var bound:float=half*5.0-.00003
		return polygon.all(func(point):return absf(point.x)<bound and absf(point.y)<bound)
	var reach:int=ceili(farthest/(v.CELL*.5))+3
	if reach>9:return false
	var tile:=Occupancy.vertices(v.sim.map)
	var origin:Vector3=v.where(p.pos)
	for c:Vector2i in v.sim.map.area(p.pos,reach):
		if c in mask and _current(v,c):continue
		var w:Vector3=v.where(c)-origin
		var cell_poly:Array[Vector2]=[]
		for corner:Vector2 in tile:cell_poly.append(Vector2(w.x,w.z)+corner)
		if Occupancy.convex_overlap(polygon,cell_poly):return false
	return true

func _r348_plan(v,p:Dictionary,old:Mesh,b:AABB,mature:bool,dense:bool=false)->Dictionary:
	var height:float=minf(old.get_aabb().end.y,R348_MATURE_HEIGHT_LIMIT if mature else R293_MAX_HEIGHT)
	if height<=0. or b.size.y<=0.:return {}
	var key:int=posmod(hash(p.pos),4)
	var source_center:=Vector3(b.get_center().x,b.position.y,b.get_center().z)
	var transforms:Array=[];var heights:Array=[];var union:=AABB();var first:=true
	for k:int in (R353_DENSE_TREES if dense else R293_TREES):
		# Real source mesh uniform scale only; no expanded paid footprint,
		# doubled trunk axis, opacity trick or new fabricated source.
		var ratio:float=float(R353_DENSE_HEIGHTS[k] if dense else (R348_MATURE_HEIGHTS[k] if mature else R293_HEIGHTS[k]))
		var root:Vector2=R353_DENSE_ROOTS[k] if dense else (R348_MATURE_ROOTS[k] if mature else R293_ROOTS[k])
		var scale_by:float=height*ratio/b.size.y
		var root_xy:Vector2=root.rotated(float(key)*.61)
		var basis:=Basis(Vector3.UP,float(key)*1.17+float(k)*2.39996)*Basis.from_scale(Vector3.ONE*scale_by)
		var tr:=Transform3D(basis,Vector3(root_xy.x,0.,root_xy.y)-basis*source_center)
		var box:AABB=tr*b
		# Existing actual imported source convex envelope must fit wholly
		# inside native visible wood-stock cells, not merely an AABB.
		if box.end.y>old.get_aabb().end.y+.001 or not _r293_fit(v,p,tr):return {}
		union=box if first else union.merge(box);first=false
		transforms.append(tr);heights.append(box.size.y)
	return {"transforms":transforms,"union":union,"heights":heights,"mature":mature,"dense":dense}

# Shadow projection over the *real* imported mesh AABBs is conservative
# (all actual source triangles are contained). Include the complete ray
# segment from each source corner down to native ground y=0: raised
# receivers in the segment cannot escape it. The extra margin is over-
# admitted; each touched hex must be currently visible by both native
# view-side and simulation-side fog, including out-of-map rejection.
func _r293_r102_shadow_cells(v,row:Dictionary,ray:Vector3)->Array[Vector2i]:
	var empty:Array[Vector2i]=[]
	if ray.y>=-.35 or not ray.is_finite():return empty
	var rect:=Rect2();var first:=true
	for n:MeshInstance3D in row.nodes:
		var bounds:=n.get_aabb()
		if not bounds.has_volume():return empty
		for local:Vector3 in _corners(bounds):
			var p:Vector3=n.global_transform*local
			if not p.is_finite() or p.y<-.01:return empty
			var hit:Vector3=p+ray*(-maxf(0.,p.y)/ray.y)
			if not hit.is_finite():return empty
			for xy:Vector2 in [Vector2(p.x,p.z),Vector2(hit.x,hit.z)]:
				rect=Rect2(xy,Vector2.ZERO) if first else rect.expand(xy)
				first=false
	if first or not rect.has_area():return empty
	rect=rect.grow(v.CELL*NATIVE_R102_SHADOW_MARGIN_CELLS)
	var q_min:=INF;var q_max:=-INF;var r_min:=INF;var r_max:=-INF
	for x:float in [rect.position.x,rect.end.x]:
		for z:float in [rect.position.y,rect.end.y]:
			var r:float=z/(v.CELL*sqrt(3.)*.5)
			var q:float=x/v.CELL-.5*r
			q_min=minf(q_min,q);q_max=maxf(q_max,q);r_min=minf(r_min,r);r_max=maxf(r_max,r)
	var q0:=floori(q_min)-2;var q1:=ceili(q_max)+2
	var r0:=floori(r_min)-2;var r1:=ceili(r_max)+2
	if q1-q0>40 or r1-r0>40:return empty
	var cells:Array[Vector2i]=[]
	var half:=Vector2(v.CELL*.5,v.CELL/sqrt(3.))
	for q:int in range(q0,q1+1):
		for r:int in range(r0,r1+1):
			var c:=Vector2i(q,r)
			var centre:Vector2=v.sim.map.world_position(c,v.CELL)
			if not rect.intersects(Rect2(centre-half,half*2.),true):continue
			# Outside the valid hex can never be treated as current.
			if v.sim.map.distance(c)>=v.sim.map.radius:return empty
			cells.append(c)
			if cells.size()>NATIVE_R102_SHADOW_CELL_CAP:return empty
	return cells

func _r293_r102_shadow_step(v,id:int,web_mode:bool=false,permitted:bool=true)->bool:
	var row:Dictionary=r293_bound[id]
	var status:="native_r102_final_source_not_current"
	var cells:Array[Vector2i]=[]
	var active:=false
	# Native behavior is unchanged. R402 can only request this identical
	# conservative real current-source projection in its exact released
	# private route, with the separate one-grove budget. R218, provisional
	# and every unrelated Web route preserve OFF.
	var web_current:bool=web_mode and permitted and _r293_web_r402(v) and r402_semantic_verified and r402_auth_active and r293_model==v.sim.get_instance_id() and v._r289_current_aim_ready() and v.pending.is_empty() and not v.rally_mode
	if ((_r293_native_r102(v) and not web_mode) or web_current) and r293_ready and r338_beech.ready and _r299_source_authenticated() and not row.get("r357_early",false):
		var holder:Node3D=row.holder
		var piece:=_r293_stock(v,id)
		var sun:DirectionalLight3D=v.r142_light_sun
		var geometry_ok:bool=piece!=null and piece==row.piece and piece.layers==0 and is_instance_valid(holder) and holder.get_parent()==piece and holder.transform.is_equal_approx(Transform3D.IDENTITY) and holder.is_visible_in_tree() and row.nodes.size()==row.r353_tree_count*3 and row.r348_planned_local_poses.size()==row.nodes.size()
		if geometry_ok:
			for i:int in row.nodes.size():
				var n:MeshInstance3D=row.nodes[i]
				if not is_instance_valid(n) or not n.is_visible_in_tree() or n.get_parent()!=holder or n.mesh!=species.beech.rows[posmod(i,3)].mesh or not n.transform.is_equal_approx(row.r348_planned_local_poses[i]) or n.layers!=row.layers:
					geometry_ok=false;break
				var current:Dictionary=r338_beech.current(self,n,0)
				if not current.get("r338_actual_same_mesh_and_source_vertices",false) or not current.get("actual_albedo_bound",false):
					geometry_ok=false;break
		if geometry_ok and is_instance_valid(sun) and sun.get_parent()==v.world and v.r142_light_light_model==v.sim.get_instance_id() and sun.shadow_enabled and (sun.light_cull_mask&int(row.layers))!=0:
			var ray:Vector3=-sun.global_transform.basis.z.normalized()
			var prior_ray:Vector3=row.get("r102_shadow_ray",Vector3.ZERO)
			var prior_pose:Transform3D=row.get("r102_shadow_pose",Transform3D.IDENTITY)
			if row.has("r102_shadow_pose") and prior_ray.is_equal_approx(ray) and prior_pose.is_equal_approx(piece.global_transform):
				cells.assign(row.get("r102_shadow_cells",[]))
			else:
				cells=_r293_r102_shadow_cells(v,row,ray)
				row["r102_shadow_ray"]=ray;row["r102_shadow_pose"]=piece.global_transform;row["r102_shadow_cells"]=cells
			status="projected_envelope_held"
			if not cells.is_empty():
				# Recheck on every actual frame, not cached fog. Never expose
				# hidden-cell coordinates to UI/readback.
				active=cells.all(func(c):return _current(v,c))
				status="current_source_and_padded_ground_envelope" if active else "projected_ground_not_current"
		elif geometry_ok:status="original_sun_not_current"
	var on:int=0
	for n:MeshInstance3D in row.nodes:
		if not is_instance_valid(n):continue
		var desired:=GeometryInstance3D.SHADOW_CASTING_SETTING_ON if active else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if n.cast_shadow!=desired:n.cast_shadow=desired
		if n.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_ON:on+=1
	if web_mode:
		row["r402_shadow_receipt"]={"schema":"vc-r402-guarded-current-beech-shadow/1","exact_private_web_only":true,"actual_source_and_projected_ground_current":active,"actual_shadow_parts_on":on,"actual_checked_native_tick":v.sim.ticks if v.sim!=null else -1,"actual_checked_process_frame":Engine.get_process_frames(),"actual_limited_projected_cell_count":cells.size(),"actual_filter_margin_cells":NATIVE_R102_SHADOW_MARGIN_CELLS,"actual_existing_sun_only":active,"actual_caster_set_changed":on>0,"new_mesh_or_texture_uploads":0,"reason":status if permitted else "one_grove_budget_or_not_current","actual_raster_verified":false}
	else:
		row["r102_shadow_receipt"]={"native_r102_only":true,"actual_source_and_projected_ground_current":active,"actual_shadow_parts_on":on,"actual_checked_native_tick":v.sim.ticks,"actual_checked_process_frame":Engine.get_process_frames(),"actual_limited_projected_cell_count":cells.size(),"actual_filter_margin_cells":NATIVE_R102_SHADOW_MARGIN_CELLS,"reason":status,"actual_raster_verified":false}
	r293_bound[id]=row
	return active and on==row.nodes.size()

# One current-visible authenticated beech grove only. Call after
# gameplay/fog refresh, before any optional art-stage return. Every
# existing Web caster is revalidated/disabled synchronously each frame,
# including menu/placement/rotation/pause/fog/route/model change.
func r402_guarded_shadow_tick(v)->void:
	if not OS.has_feature("web") or r293_bound.is_empty():return
	var exact_web:bool=_r293_web_r402(v)
	# Leave historical R218/other Web rows byte-for-byte alone. Only
	# a previously managed R402 caster needs clearing after route loss.
	if not exact_web and not r293_bound.values().any(func(row):return row.has("r402_shadow_receipt")):return
	var allowed:bool=exact_web and r402_semantic_verified and r402_auth_active and r293_model==v.sim.get_instance_id() and v._r289_current_aim_ready() and v.pending.is_empty() and not v.rally_mode
	var wanted:Array=[]
	if allowed:
		var rect:Rect2=v.get_viewport().get_visible_rect()
		for id:int in r293_bound:
			var row:Dictionary=r293_bound[id]
			var piece:=_r293_stock(v,id)
			if piece==null or piece!=row.piece or row.get("r357_early",false) or row.r353_tree_count!=R353_DENSE_TREES or row.nodes.size()!=R353_DENSE_TREES*3:continue
			var at:Vector3=piece.global_position+Vector3.UP*float(row.height)*.5
			if v.camera.is_position_behind(at) or not rect.has_point(v.camera.unproject_position(at)):continue
			wanted.append({"id":id,"dist":v.camera.unproject_position(at).distance_squared_to(rect.get_center())})
		wanted.sort_custom(func(a,b):return a.dist<b.dist if not is_equal_approx(a.dist,b.dist) else a.id<b.id)
	var active_id:=-1
	for offer:Dictionary in wanted:
		var id:int=offer.id
		if _r293_r102_shadow_step(v,id,true,true):active_id=id;break
	# Turn any old, out-of-budget or currently excluded caster OFF; this
	# runs before the current rendered frame and uses no saved fog state.
	for id:int in r293_bound.keys():
		if id!=active_id:_r293_r102_shadow_step(v,id,true,false)

func _r293_mount(v,id:int,piece:MeshInstance3D,early:bool=false,strategic_tier:int=0)->bool:
	if piece==null:return false
	var p:Dictionary=v.sim.stock[id]
	var old:Mesh=piece.mesh;var data:Dictionary=species.beech
	var b:AABB=data.bounds
	var plan:Dictionary={}
	# Only after genuine R338 source-authenticated finish and a native
	# wood grove at least 3.5m tall. Conservative stock test first, then
	# retain the original smaller authored profile if any point fails.
	if (r338_beech.ready or (early and r357_early_ready)) and _r299_source_authenticated() and old.get_aabb().end.y>=(1.8 if _r293_square(v) else 3.5):
		# First attempt authentic five-tree geometry; if ANY source
		# envelope fails the existing actual current cell mask, retain
		# the previous mature three-tree group. Never expand stock mask.
		plan=_r348_plan(v,p,old,b,true,strategic_tier!=3)
		if plan.is_empty() and not early:plan=_r348_plan(v,p,old,b,true)
	# A provisional admission is genuine dense geometry only, not a
	# temporary three-tree variant falsely labelled as the mature grove.
	if early and (plan.is_empty() or not plan.dense):return false
	if plan.is_empty():plan=_r348_plan(v,p,old,b,false)
	if plan.is_empty():return false
	var transforms:Array=plan.transforms;var union:AABB=plan.union
	var holder:=Node3D.new();holder.name="R293AuthenticBeechGrove";holder.hide();piece.add_child(holder)
	var actual_nodes:Array=[];var planned_poses:Array=[];var provisional_materials:Array[Material]=[]
	var tree_count:int=transforms.size()
	if tree_count not in [R293_TREES,R353_DENSE_TREES]:
		piece.remove_child(holder);holder.queue_free();return false
	for k:int in tree_count:
		var by_mesh:Dictionary={}
		for row:Dictionary in data.rows:
			# Imported authored source Mesh resources are reused directly;
			# no SurfaceTool, MultiMesh, GPU merger or substitute geometry.
			var key2:Array=[row.mesh.get_instance_id(),row.transform]
			var mi:MeshInstance3D
			if by_mesh.has(key2):mi=by_mesh[key2]
			else:
				mi=MeshInstance3D.new();mi.name="AuthenticatedBeechPart"+str(k)+"_"+str(by_mesh.size());mi.mesh=row.mesh
				mi.transform=transforms[k]*row.transform;mi.layers=piece.layers
				# No shadows leaking beyond legal stock or into hidden cells.
				mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				holder.add_child(mi);by_mesh[key2]=mi;actual_nodes.append(mi);planned_poses.append(mi.transform)
			var prior:StandardMaterial3D=row.material
			if k in [1,3] and prior.albedo_texture==leaf_textures.beech:prior=beech_shade
			var selected:Material=r360_early_depth.pick(prior) if early else r338_beech.pick(prior)
			mi.set_surface_override_material(row.slot,selected)
			if early:provisional_materials.append(selected)
		if by_mesh.size()!=3:
			piece.remove_child(holder);holder.queue_free();return false
	if actual_nodes.size()!=tree_count*3 or piece.layers==0 or (early and provisional_materials.size()!=actual_nodes.size()):
		piece.remove_child(holder);holder.queue_free();return false
	var old_layers:int=piece.layers
	# Suppress only the original render layer, never piece visibility, mesh,
	# native query metadata or resource_views. Child nodes retain their own
	# draw layers. Existing base visual remains ready for synchronous fallback.
	piece.layers=0;holder.show()
	r293_bound[id]={"piece":piece,"holder":holder,"old_mesh":old,"layers":old_layers,"nodes":actual_nodes,"height":union.size.y,"old_height":old.get_aabb().end.y,"r348_mature":plan.mature,"r348_heights":plan.heights,"r348_planned_local_poses":planned_poses,"r353_dense":plan.dense,"r353_tree_count":tree_count,"r357_early":early,"r357_provisional_materials":provisional_materials}
	if strategic_tier>0:r293_bound[id]["strategic_requested_trees"]=strategic_tier
	if early:
		if r357_early_mount_tick<0:r357_early_mount_tick=v.sim.ticks
		r360_early_mount_ticks[id]=v.sim.ticks
	elif r357_first_final_tick<0:r357_first_final_tick=v.sim.ticks
	return true

func _r357_promote(v,id:int)->bool:
	# One existing grove; atomically switch verified final material slots.
	# Never replace a current native resource, pose, render layer or mesh.
	if not r338_beech.ready or not r293_bound.has(id):return false
	var row:Dictionary=r293_bound[id];var piece:=_r293_stock(v,id)
	if not row.get("r357_early",false) or piece!=row.piece or piece==null or piece.mesh!=row.old_mesh or piece.layers!=0 or not is_instance_valid(row.holder) or not row.holder.is_visible_in_tree():return false
	var source:Array=species.beech.rows
	if source.size()!=3 or row.nodes.size()!=R353_DENSE_TREES*3 or row.r357_provisional_materials.size()!=row.nodes.size() or row.r348_planned_local_poses.size()!=row.nodes.size():return false
	var staged:Array[Material]=[]
	for i:int in row.nodes.size():
		var n:MeshInstance3D=row.nodes[i];var src:Dictionary=source[posmod(i,3)]
		if not is_instance_valid(n) or not n.is_visible_in_tree() or n.mesh!=src.mesh or n.layers!=row.layers or n.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or not n.transform.is_equal_approx(row.r348_planned_local_poses[i]) or n.get_active_material(0)!=row.r357_provisional_materials[i]:return false
		var prior:StandardMaterial3D=src.material
		var k:int=floori(float(i)/3.0)
		if k in [1,3] and prior.albedo_texture==leaf_textures.beech:prior=beech_shade
		var current:Material=r338_beech.pick(prior)
		if current==prior:return false
		staged.append(current)
	for i:int in row.nodes.size():row.nodes[i].set_surface_override_material(0,staged[i])
	var valid:=true
	for i:int in row.nodes.size():
		var n:MeshInstance3D=row.nodes[i];var finish:Dictionary=r338_beech.current(self,n,0)
		if n.get_active_material(0)!=staged[i] or not n.transform.is_equal_approx(row.r348_planned_local_poses[i]) or not finish.get("r338_actual_same_mesh_and_source_vertices",false) or not finish.get("actual_albedo_bound",false):valid=false;break
	if not valid:
		for i:int in row.nodes.size():row.nodes[i].set_surface_override_material(0,row.r357_provisional_materials[i])
		return false
	row.r357_early=false;row.r357_provisional_materials.clear();r293_bound[id]=row
	r357_promoted_count+=1
	if r357_first_final_tick<0:r357_first_final_tick=v.sim.ticks
	return true

func _r357_provisional_receipt(v)->Array[Dictionary]:
	var rows:Array[Dictionary]=[]
	if not _r293_scope(v) or not r357_early_ready or not _r299_source_authenticated():return rows
	for id:int in r293_bound:
		var row:Dictionary=r293_bound[id];var piece:=_r293_stock(v,id)
		if not row.get("r357_early",false) or piece!=row.piece or piece==null or piece.mesh!=row.old_mesh or piece.layers!=0 or not is_instance_valid(row.holder) or not row.holder.is_visible_in_tree() or row.nodes.size()!=R353_DENSE_TREES*3 or row.r357_provisional_materials.size()!=row.nodes.size() or row.r348_planned_local_poses.size()!=row.nodes.size():continue
		var valid:=true;var leaf_count:=0;var bark_count:=0;var triangles:=0
		for i:int in row.nodes.size():
			var node:MeshInstance3D=row.nodes[i]
			if not is_instance_valid(node) or not node.is_visible_in_tree() or node.mesh!=species.beech.rows[posmod(i,3)].mesh or not node.transform.is_equal_approx(row.r348_planned_local_poses[i]) or node.get_active_material(0)!=row.r357_provisional_materials[i] or node.layers!=row.layers or node.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:valid=false;break
			var role:String=node.mesh.surface_get_material(0).resource_name
			if role==TREES.beech.leaf_role:
				var lit:Dictionary=r360_early_depth.current(self,node,0)
				if not lit.get("r338_actual_source_luminance_lighting",false) or not lit.get("r338_actual_same_mesh_and_source_vertices",false) or lit.get("actual_map_pixels",[])!=[2048,2048] or lit.get("actual_normal_pixels",[])!=[512,512]:valid=false;break
				leaf_count+=1
			elif role in BARKS.beech.roles:
				var m:=node.get_active_material(0) as StandardMaterial3D
				if m==null or m.albedo_texture==null or m.normal_texture==null or m.albedo_texture.get_size()!=Vector2(128,256) or m.normal_texture.get_size()!=Vector2(128,256) or m!=r357_original_rows[posmod(i,3)].material:valid=false;break
				bark_count+=1
			else:valid=false;break
			triangles+=int((node.mesh as ArrayMesh).surface_get_array_index_len(0)/3)
		if valid and leaf_count==5 and bark_count==10 and triangles==R353_DENSE_TREES*R353_TREE_TRIANGLES:
			rows.append({"stock":id,"actual_authored_tree_count":5,"actual_authored_triangles":triangles,"actual_genuine_leaf_color_pixels":[2048,2048],"actual_original_leaf_normal_pixels":[512,512],"temporary_authored_bark_color_normal_pixels":[128,256],"actual_leaf_parts":leaf_count,"actual_original_depth_lit_leaf_parts":leaf_count,"actual_early_depth_shader_sha256":R338Beech.SHADER_SHA,"temporary_bark_parts":bark_count,"actual_full_footprint_current":true,"actual_native_resource_mesh_and_query_retained":true,"finished_materials":false,"actual_raster_verified":false})
	return rows

# Deterministic tier strategy: select exact current stock resources only.
# Count full base-index geometry even when the renderer may choose importer
# LODs. Mixed views stay within ten complete source trees (57,080 tris).
func _r293_strategic_wanted(v)->Dictionary:
	var centre:Vector2=v.get_viewport().get_visible_rect().get_center()
	var choices:Array=[]
	for id:int in v.sim.players[v.seat].stocks:
		var piece:=_r293_stock(v,id)
		if piece==null:continue
		var p:Dictionary=v.sim.stock[id]
		var near:float=R293_STRATEGIC_NEAR_ENTER
		var medium:float=R293_STRATEGIC_MEDIUM_ENTER
		var current:int=int(r293_bound[id].get("strategic_requested_trees",5)) if r293_bound.has(id) else 0
		if current==5:near=R293_STRATEGIC_NEAR_RETAIN
		elif current==3:near=R293_STRATEGIC_MEDIUM_PROMOTE;medium=R293_STRATEGIC_MEDIUM_RETAIN
		var projected:float=_r200_height(v,p,piece.mesh)
		var count:int=5 if projected>=near else 3 if projected>=medium else 0
		if count==5 and r293_strategic_failed.has(Vector2i(id,5)):count=3 if projected>=medium else 0
		if count==0 or r293_strategic_failed.has(Vector2i(id,count)):continue
		choices.append({"id":id,"count":count,"distance":v.camera.unproject_position(v.where(p.pos)).distance_squared_to(centre)})
	choices.sort_custom(func(a,b):return a.count>b.count if a.count!=b.count else a.id<b.id if is_equal_approx(a.distance,b.distance) else a.distance<b.distance)
	var wanted:Dictionary={};var remaining:int=R293_STRATEGIC_TREE_BUDGET
	for choice:Dictionary in choices:
		if wanted.size()>=R293_STRATEGIC_GROVE_CAP:break
		if choice.count<=remaining:
			wanted[choice.id]=choice.count;remaining-=int(choice.count)
	return wanted

func _r293_strategic_step(v)->void:
	var wanted:Dictionary=_r293_strategic_wanted(v)
	var retire:Array=[]
	for id:int in r293_bound:
		if not wanted.has(id) or int(r293_bound[id].get("strategic_requested_trees",5))!=int(wanted[id]):retire.append(id)
	var next:int=-1
	for id:int in wanted:
		if not r293_bound.has(id) or id in retire:next=id;break
	# Current camera/fog loss is handled at the top of refresh irrespective
	# of the source job. Tier replacement uses one real work frame; exact
	# original resource card restored when not selected (never blank).
	if next<0:
		for id:int in retire:_r293_restore(id)
		return
	var started:int=_r113_begin_work()
	if started<0:return
	for id:int in retire:_r293_restore(id)
	var tier:int=wanted[next]
	var total:int=tier
	for row:Dictionary in r293_bound.values():total+=int(row.get("strategic_requested_trees",5))
	var ok:bool=total<=R293_STRATEGIC_TREE_BUDGET and r293_bound.size()<R293_STRATEGIC_GROVE_CAP and _r293_mount(v,next,_r293_stock(v,next),false,tier)
	if not ok:r293_strategic_failed[Vector2i(next,tier)]=true
	_r113_record_work(v,"strategic_beech_"+str(tier)+"_tree_mount",started,ok)

func refresh(v,duel_busy:bool=false):
	if not _r293_scope(v):
		if not r293_bound.is_empty() or r293_model!=0:
			if Scope.scene(v) and model_id!=0:_r293_reset_keep_four_ground()
			else:reset()
		return
	if r293_model!=v.sim.get_instance_id():
		if _r293_four(v):_r293_reset_keep_four_ground()
		else:reset()
		r293_model=v.sim.get_instance_id()
	r293_four_cadence=_r293_square(v) and not r293_four_legacy
	# Duel's existing synchronous keep/worker and deferred art scheduler
	# claim frames first. Retirement still runs even while art is busy.
	if _r293_duel(v) or _r455_web_duel(v):
		r293_four_architecture_frame=Engine.get_process_frames() if duel_busy or v.sim.ticks<4 else -1
	else:r293_four_architecture_frame=v.r82_native_architecture.last_upload_frame if r293_four_cadence else -1
	var web_four:bool=_r457_web_four(v)
	if web_four and not r293_error.is_empty():
		for id:int in r293_bound.keys():_r293_restore(id)
		return # Preserve exact original pine + existing ground; no second loader.
	if _r293_four(v) and r293_four_legacy:
		super.refresh(v);return
	if _r293_four(v) and not r293_error.is_empty():
		# Exact source failure means restore every guarded child before
		# re-entering the old independent R82 authenticated forest path.
		# Save terrain bindings across the art-only reset and do not retry.
		_r293_reset_keep_four_ground();r293_model=v.sim.get_instance_id()
		r293_four_legacy=true;super.refresh(v);return
	var web_duel:bool=_r455_web_duel(v)
	var web_screen_square:bool=web_duel or web_four
	for id:int in r293_bound.keys():
		var row:Dictionary=r293_bound[id];var piece:=_r293_stock(v,id)
		if piece!=row.piece or piece==null or piece.mesh!=row.old_mesh or piece.layers!=0:_r293_restore(id)
		elif row.get("r462_web_medium",false) and (not _r462_web_medium_scope(v) or _r456_duel_screen_fraction(v,piece)<R462_WEB_MEDIUM_SCREEN_RETAIN):_r293_restore(id)
		elif web_screen_square and _r456_duel_screen_fraction(v,piece)<R456_DUEL_SCREEN_RETAIN:_r293_restore(id)
	# Validate full exact source and conservative projected current ground
	# before enabling any shadow; immediately restore OFF on fog loss.
	# Web and R218 native retain the sealed original OFF state.
	if _r293_native_r102(v):
		for id:int in r293_bound.keys():_r293_r102_shadow_step(v,id)
	# Exact default native keep facade owns this source-work frame.
	# Current grove restoration/shadow lifecycle above still runs.
	var large:bool=_r293_native_large(v)
	var web_r402:bool=_r293_web_r402(v)
	if ((large or web_r402 or (_r293_native_r102(v) and OS.get_cmdline_user_args().is_empty())) and v.r142_keep.r296_frame==Engine.get_process_frames()):return
	# The actual R330 first-raster trees are legacy pine cards until
	# authenticated beech arrives. Repair the exact source's dark
	# minified alpha edges; then continue original beech loading.
	if not large and not web_r402 and not web_screen_square and r332_pine.step(self,v):return
	if not _r357_work_allowed(v):return
	var ids:Array=[]
	for id:int in v.resource_views:
		if r293_bound.has(id) or r293_rejected.has(id):continue
		var piece:=_r293_stock(v,id)
		if piece!=null and piece.layers!=0 and (not web_screen_square or _r456_duel_screen_fraction(v,piece)>=R456_DUEL_SCREEN_ENTER):ids.append(id)
	if ids.is_empty() and r293_bound.is_empty():return
	var centre:Vector2=v.get_viewport().get_visible_rect().get_center()
	ids.sort_custom(func(a,b):return v.camera.unproject_position(v.where(v.sim.stock[a].pos)).distance_squared_to(centre)<v.camera.unproject_position(v.where(v.sim.stock[b].pos)).distance_squared_to(centre))
	# Both nearest full currently visible radius-2 stocks, one per
	# process frame. Each id is attempted at most once, with at most two
	# provisional attempts in total. The other grove need not wait for
	# bark/normal to finish; genuine depth-lit 2K foliage on both.
	# Square routes' existing photographic pine bark is already full resolution.
	# Keep it until all authentic beech bark/normal material stages are
	# ready; do not show the provisional 128px bark used by prior six.
	var early_ids:Array=ids.filter(func(id):return id not in r360_early_attempted_ids)
	if not large and not web_r402 and not _r293_square(v) and r357_early_ready and r360_early_depth.ready and not r293_ready and r360_early_attempted_ids.size()<R357_EARLY_MAX_GROVES and not early_ids.is_empty() and r293_bound.size()<R357_EARLY_MAX_GROVES:
		var early_started:int=_r113_begin_work()
		if early_started<0:return
		var early_id:int=early_ids[0];r360_early_attempted_ids.append(early_id)
		var early_ok:bool=_r293_mount(v,early_id,_r293_stock(v,early_id),true)
		if not early_ok:r357_early_hold="exact dense provisional stock fit held; original pine retained"
		_r113_record_work(v,"six_beech_early_authored_mount",early_started,early_ok)
		return
	# Continue the preexisting full source pipeline with the provisional
	# grove alive. It must not block stage advancement merely by existing.
	if not _r293_load(v):return
	if not r338_beech.attempted:
		var finish_started:int=_r113_begin_work()
		if finish_started<0:return
		var prepared:bool=r338_beech.prepare(self)
		_r113_record_work(v,"six_beech_authored_depth_material",finish_started,prepared)
		if not prepared:
			# Exact original prior R354 final small authored fallback still
			# available; never leave the temporary 128px bark masquerading.
			for early_id:int in r293_bound.keys():
				if r293_bound[early_id].get("r357_early",false):_r293_restore(early_id)
			r360_early_depth.reset()
			if web_r402:_r293_hold("R402 complete authenticated beech material held: "+r338_beech.error)
			elif web_duel:_r293_hold("Private Duel complete authenticated beech material held: "+r338_beech.error)
			elif web_four:_r293_hold("Private Four complete authenticated beech material held: "+r338_beech.error)
		return
	for early_id:int in r293_bound.keys():
		if not r293_bound[early_id].get("r357_early",false):continue
		var promote_started:int=_r113_begin_work()
		if promote_started<0:return
		var promoted:bool=_r357_promote(v,early_id)
		if not promoted:
			r357_early_hold="exact same-grove full material promotion held"
			_r293_restore(early_id);r293_rejected[early_id]=r357_early_hold
		_r113_record_work(v,"six_beech_same_grove_full_material_promotion",promote_started,promoted)
		return
	# Private 389 retains its original pine until the complete existing
	# source material pipeline is authenticated. Do not show provisional
	# 128px bark or a non-final source material as an upgrade.
	if (large or web_r402 or web_screen_square) and not r338_beech.ready:return
	if _r293_strategic(v) and r338_beech.ready:
		_r293_strategic_step(v);return
	# Exact current private Web only: never reduce the two primary
	# admissions. If one leaves, an already mounted medium can be
	# promoted on the same one-art-operation frame.
	if _r462_web_medium_scope(v):
		if _r458_web_primary_count()>=R293_MAX_GROVES:
			_r462_web_medium_step(v,ids);return
		var primary_ids:Array=ids.duplicate()
		for medium_id:int in _r462_web_medium_ids():
			if not r293_rejected.has(medium_id):primary_ids.append(medium_id)
		primary_ids.sort_custom(func(a,b):return v.camera.unproject_position(v.where(v.sim.stock[a].pos)).distance_squared_to(centre)<v.camera.unproject_position(v.where(v.sim.stock[b].pos)).distance_squared_to(centre))
		ids=primary_ids
	elif r293_bound.size()>=R293_MAX_GROVES:return
	if ids.is_empty():return
	var started:int=_r113_begin_work()
	if started<0:return
	var id:int=ids[0]
	if r293_bound.has(id) and r293_bound[id].get("r462_web_medium",false):_r293_restore(id)
	var ok:bool=_r293_mount(v,id,_r293_stock(v,id))
	if not ok:r293_rejected[id]="exact stock full current axial fit held"
	_r113_record_work(v,"six_beech_mount",started,ok)

func _r293_receipt(v)->Dictionary:
	var rows:Array=[]
	if _r293_scope(v) and r293_model==v.sim.get_instance_id():
		for id:int in r293_bound:
			var row:Dictionary=r293_bound[id];var piece:=_r293_stock(v,id)
			if row.get("r357_early",false):continue
			if piece!=row.piece or piece==null or piece.mesh!=row.old_mesh or piece.layers!=0 or not is_instance_valid(row.holder) or not row.holder.is_visible_in_tree():continue
			var roles:Array=[]
			for node:MeshInstance3D in row.nodes:
				if not is_instance_valid(node) or not node.is_visible_in_tree():continue
				for slot:int in node.mesh.get_surface_count():
					var finished:Dictionary=r338_beech.current(self,node,slot)
					if not finished.is_empty():
						roles.append(finished);continue
					var m:=node.get_active_material(slot) as StandardMaterial3D
					if m==null or m.albedo_texture==null:continue
					var a:Array=node.mesh.surface_get_arrays(slot)
					roles.append({"triangles":int(a[Mesh.ARRAY_INDEX].size()/3),"actual_source_role":node.mesh.surface_get_material(slot).resource_name,"actual_map_pixels":[m.albedo_texture.get_width(),m.albedo_texture.get_height()],"actual_normal_pixels":[m.normal_texture.get_width(),m.normal_texture.get_height()] if m.normal_texture!=null else [],"actual_albedo_bound":m.albedo_texture==leaf_textures.get("beech") or m.albedo_texture==bark_textures.get("beech"),"actual_alpha_scissor":m.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR})
			var total:int=0
			for role:Dictionary in roles:total+=int(role.triangles)
			var count:int=int(row.r353_tree_count)
			if count in [R293_TREES,R353_DENSE_TREES] and roles.size()==count*3 and total==count*R353_TREE_TRIANGLES and roles.all(func(r):return r.actual_albedo_bound):
				var pose_ok:bool=row.nodes.size()==count*3 and row.r348_planned_local_poses.size()==count*3
				for index:int in row.nodes.size():
					var node:MeshInstance3D=row.nodes[index]
					if not is_instance_valid(node) or not node.transform.is_equal_approx(row.r348_planned_local_poses[index]):pose_ok=false;break
				rows.append({"stock":id,"r338_actual_finished_leaf_parts":roles.filter(func(r):return r.get("r338_actual_source_luminance_lighting",false)).size(),"r338_actual_finished_bark_parts":roles.filter(func(r):return r.get("r338_actual_bark_photo_pbr",false)).size(),"actual_source_mesh_parts":roles,"actual_triangles":total, "actual_tree_count":count,"actual_grove_height":row.height,"old_grove_height":row.old_height,"r348_actual_mature_uniform_source_scale":row.r348_mature and not row.r353_dense and pose_ok,"r348_actual_tree_heights_m":row.r348_heights if pose_ok and not row.r353_dense else [],"r348_same_source_geometry_and_triangle_budget":pose_ok and count==R293_TREES,"r353_actual_dense_authored_grove":row.r353_dense and pose_ok and count==R353_DENSE_TREES and roles.all(func(r):return r.get("r338_actual_same_mesh_and_source_vertices",false)),"r353_actual_tree_heights_m":row.r348_heights if pose_ok and row.r353_dense else [],"r353_actual_source_triangle_budget":total if pose_ok else null,"native_resource_mesh_and_query_retained":true,"r456_actual_prior_mesh_projected_viewport_fraction":_r456_duel_screen_fraction(v,piece) if _r455_web_duel(v) or _r457_web_four(v) else null,"native_r102_guarded_shadow":row.get("r102_shadow_receipt",{}),"r402_guarded_shadow":row.get("r402_shadow_receipt",{})})
				if row.get("r462_web_medium",false):
					var medium_row:Dictionary=rows.back();medium_row["r462_private_web_medium"]=true
	var result:Dictionary={"schema":R293_PROFILE,"r457_exact_private_web_four_scope":_r457_web_four(v),"r457_four_full_material_before_mount":_r457_web_four(v),"r457_four_authored_semantic_verified":_r457_web_four(v) and r402_semantic_verified,"r457_four_source_hash_peak_bytes":r293_four_hash_peak_source_bytes if _r457_web_four(v) else 0,"r455_exact_private_web_duel_scope":_r455_web_duel(v),"r455_duel_full_material_before_mount":_r455_web_duel(v),"r455_duel_authored_semantic_verified":_r455_web_duel(v) and r402_semantic_verified,"r455_duel_source_hash_peak_bytes":r293_four_hash_peak_source_bytes if _r455_web_duel(v) else 0,"r402_exact_private_web_scope":_r293_web_r402(v),"r402_full_material_before_mount":_r293_web_r402(v),"r402_imported_scene_observed_sha256":r402_scene_observed_sha if r402_auth_active else "","r402_imported_scene_observed_bytes":r402_scene_observed_bytes if r402_auth_active else 0,"r402_actual_original_conversion_receipt_verified":r402_source_receipt_verified if r402_auth_active else false,"r402_actual_original_conversion_receipt_sha256":R402_BEECH_SOURCE_RECEIPT.sha if r402_auth_active and r402_source_receipt_verified else "","r299_actual_auth_failure":r299_auth_failure,"r402_actual_authored_semantic_verified":r402_semantic_verified if r402_auth_active else false,"r402_actual_semantic_roles":r402_actual_semantic.keys() if r402_semantic_verified else [],"r402_actual_semantic_source_hash_peak_bytes":r293_four_hash_peak_source_bytes if _r293_web_r402(v) else 0,"native_r102_exact_art_scope":_r293_native_r102(v),"native_large_exact_art_scope":_r293_native_large(v),"native_large_full_material_before_mount":_r293_native_large(v),"native_four_exact_art_scope":_r293_four(v),"native_duel_exact_art_scope":_r293_duel(v),"native_duel_full_material_before_mount":_r293_duel(v),"actual_duel_tracked_source_hash_peak_bytes":r293_four_hash_peak_source_bytes if _r293_duel(v) else 0,"native_four_legacy_source_fallback":r293_four_legacy,"native_four_full_material_before_mount":_r293_four(v),"native_four_minimum_process_frame_gap":R293_FOUR_WORK_FRAME_GAP,"native_four_stream_hash_chunk_cap":R293_FOUR_HASH_CHUNK,"actual_four_tracked_source_hash_peak_bytes":r293_four_hash_peak_source_bytes if _r293_four(v) else 0,"r357_progressive_native_beech":{"actual_auth_groups_file_counts":r357_auth_group_sizes.duplicate(),"actual_auth_groups_bytes":r357_auth_group_bytes.duplicate(),"source_auth_group_max_files":R357_AUTH_MAX_FILES,"source_auth_group_max_bytes":R357_AUTH_MAX_BYTES,"actual_provisional_current_groves":_r357_provisional_receipt(v),"actual_provisional_mount_tick":r357_early_mount_tick if r357_early_mount_tick>=0 else null,"actual_first_final_mount_tick":r357_first_final_tick if r357_first_final_tick>=0 else null,"actual_in_place_full_promotion_count":r357_promoted_count,"provisional_cap":R357_EARLY_MAX_GROVES,"r360_actual_provisional_attempted_ids":r360_early_attempted_ids.duplicate(),"r360_actual_provisional_mount_ticks":r360_early_mount_ticks.duplicate(),"r360_depth_shader_ready":r360_early_depth.ready,"r360_provisional_authored_triangles_cap":R357_EARLY_MAX_GROVES*R353_DENSE_TREES*R353_TREE_TRIANGLES,"provisional_is_final_quality":false,"actual_operation_trace":forest_work_trace.duplicate(true),"source_Rgba_mips_byte_cap":R357_BEHIND_FRAME_SOURCE_RAW_BUDGET,"platform_memory_or_phone_FPS_claim":false,"early_hold":r357_early_hold,"actual_raster_verified":false},"r338_native_beech_depth":{"actual_source_material_ready":r338_beech.ready,"error":r338_beech.error,"actual_raster_verified":false},"r332_native_pine_fallback":r332_pine.receipt(self,v),"actual_current_groves":rows,"max_current_groves":R293_MAX_GROVES+R462_WEB_MEDIUM_GROVES if _r462_web_medium_scope(v) else (R293_STRATEGIC_GROVE_CAP if _r293_strategic(v) else R293_MAX_GROVES),"native_strategic_whole_source_tree_budget":R293_STRATEGIC_TREE_BUDGET if _r293_strategic(v) else 0,"native_strategic_base_triangle_budget":R293_STRATEGIC_TREE_BUDGET*R353_TREE_TRIANGLES if _r293_strategic(v) else 0,"native_strategic_no_gpu_lod_claim":true,"r353_max_authored_trees_per_grove":R353_DENSE_TREES,"r353_max_authored_triangles_two_groves":R293_MAX_GROVES*R353_DENSE_TREES*R353_TREE_TRIANGLES,"actual_source_mesh_sha256":TREES.beech.sha if r293_ready else "","r299_source_auth_mode":("packed_remap_and_semantic_auth_r402" if r402_auth_active else ("packed_import_and_remap_chain" if OS.has_feature("web") else "native_original_glb")) if _r299_source_authenticated() else "", "r299_original_authored_glb_sha256":TREES.beech.sha if _r299_source_authenticated() else "", "r299_actual_raw_glb_verified":r299_native_raw_verified,"r299_actual_verified_packed_paths":r299_verified_packed.duplicate(), "r299_web_raw_glb_verified":false,"actual_source_leaf_mips":forest_coverage_verified.get("beech",{}),"source_state":r293_stage,"source_error":r293_error,"fit_holds":r293_rejected.size(),"actual_raster_verified":false,"phone_verified":false,"native_geometry_or_economy_changed":false}
	if _r462_web_medium_scope(v):result["r462_private_medium_woodland"]=_r462_web_medium_receipt(v)
	return result


func receipt(v)->Dictionary:
	var progress:Dictionary=_r293_receipt(v)
	if Scope.scene(v):
		# Existing native ground/legacy mixed-grove reporting remains intact.
		# Separate exact authored five-beech evidence from historical R82 mesh
		# merger fields; do not mislabel the new grove as the old spruce mix.
		var result:Dictionary=super.receipt(v)
		result["r293_four_progressive_authored_beech"]=progress
		return result
	return progress
