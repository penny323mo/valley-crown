extends "res://frontier_r83_native_worker_detail.gd"
## Exact native six/duel original authored worker body on the incumbent animated
## native worker; no replacement actor, skeleton, parent, tools or query.
const ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const DuelScope=preload("res://frontier_r62_duel_art_scope.gd")
# R464 existing exact private Duel warm-export scene; distinct from R218
# historical pack pin. All remaining remap/source texture pins unchanged.
const R464_DUEL_SCENE={"path":"res://.godot/imported/vinish-farmer-detail-body.glb-f061b2ca673c83b23f1ee5930a59fc3a.scn","sha":"4428d5f97ef66afe470e67194ec2c872b157dc827a58893ba88a06cb0a46c9c4","bytes":384117}
const R464_DUEL_SOURCE_RECEIPT={"path":"res://art/native-r83-workers/ASSET-RECEIPT.json","sha":"fdf9668a003fd676c400b935bbfbcb167848cea5426e8d143838e433c803bd77","bytes":9750}
# Deterministic ArrayMesh buffer fingerprints from exact canonical source
# and known Godot 4.6.3 imported bytes; no generated scene resource IDs.
# Offline derivation validated all original GLB accessor hashes and exact
# imported POSITION multisets. Runtime storage API must still qualify.
const R464_SEMANTIC_SURFACES:Dictionary={
 "Skin_2":{"format":34359745543,"primitive":3,"vertices":1424,"indices":3924,"triangles":1308,"albedo":"","normal":"","material":{"albedo_color":[0.8784313797950745,0.6627451181411743,0.5137255191802979,1.0],"roughness":0.6200000047683716,"cull_mode":0,"normal_enabled":false,"metallic":0.0,"transparency":0},"vertex_data":{"bytes":28480,"sha":"9139df4a6069aeb237db1661025df31bffa6868d4bbc36e12454f8a415aba992"},"attribute_data":{"bytes":0,"sha":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},"skin_data":{"bytes":22784,"sha":"047ec6990f05b2d3e24af8d916975cf0f6db8cdac12c73f06b9f894aa5e699b3"},"index_data":{"bytes":7848,"sha":"5a4c6c3d31803e06523460ba761c35ef45bd2e6bd6579f5f6c6c7f7ad0e0ccdb"}},
 "Hair_Brown":{"format":34359745559,"primitive":3,"vertices":3423,"indices":6720,"triangles":2240,"albedo":"hair.jpg","normal":"hair_normal.jpg","material":{"albedo_color":[0.47843137383461,0.3215686082839966,0.21176469326019287,1.0],"roughness":0.550000011920929,"cull_mode":2,"normal_enabled":true,"metallic":0.0,"transparency":0},"vertex_data":{"bytes":68460,"sha":"e7dffe5a1ac5223a284e3fee87aee50c6212cbd88c14ba845b62cd7e0dab144f"},"attribute_data":{"bytes":27384,"sha":"56b173f3ad5b060378296a06b2d5572914410e27480766f2a2b248286e65650b"},"skin_data":{"bytes":54768,"sha":"524c8a738b9b287aae2d19aee3b4843c09473bd07ffda6037c1a2913ea492be9"},"index_data":{"bytes":13440,"sha":"c2a30b475d1db252ef875e24b9b33a3c0aac8b78347dc32699c717ef9a9ac1da"}},
 "Leather_Brown":{"format":34359745559,"primitive":3,"vertices":803,"indices":3384,"triangles":1128,"albedo":"leather.jpg","normal":"leather_normal.jpg","material":{"albedo_color":[0.5411764979362488,0.3921568691730499,0.27450981736183167,1.0],"roughness":0.550000011920929,"cull_mode":0,"normal_enabled":true,"metallic":0.0,"transparency":0},"vertex_data":{"bytes":16060,"sha":"21140f146d7862d44771c87c3cbe17c1c62f269843652772dddc88cdc021fba8"},"attribute_data":{"bytes":6424,"sha":"a8b38afaadb69e73703a0231ad0e7a6d8736255008c87535e92e362fcba59dc5"},"skin_data":{"bytes":12848,"sha":"3a48635d0466841df8c3e9f8a35e42745fbbc6d6364e314df71cbd6e05fb45ea"},"index_data":{"bytes":6768,"sha":"f55a6d064e14b8891999d3e66df43abeefab30b1dbca6ceb7738a45e7c24dfe4"}},
 "Sole_Black":{"format":34359745543,"primitive":3,"vertices":104,"indices":600,"triangles":200,"albedo":"","normal":"","material":{"albedo_color":[0.11372549831867218,0.11372549831867218,0.12156864255666733,1.0],"roughness":0.8500000238418579,"cull_mode":0,"normal_enabled":false,"metallic":0.0,"transparency":0},"vertex_data":{"bytes":2080,"sha":"a2680bd3d25c1e71cfe9bc3b962717d69be3e9702483ca57f45d3cbbdae36479"},"attribute_data":{"bytes":0,"sha":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},"skin_data":{"bytes":1664,"sha":"ccac178bd3af04881fabae9a699446cc21441ab615e5f13e92268f80fbb5bf19"},"index_data":{"bytes":1200,"sha":"aff91fe6a3ab99acee1e934a5bc5ca21e6bbf65a7164232fa134853a9a18f164"}},
 "Face_G":{"format":34359745559,"primitive":3,"vertices":1617,"indices":9216,"triangles":3072,"albedo":"face_g.jpg","normal":"","material":{"albedo_color":[1,1,1,1],"roughness":0.6200000047683716,"cull_mode":0,"normal_enabled":false,"metallic":0.0,"transparency":0},"vertex_data":{"bytes":32340,"sha":"cdc0db71506c52a3b7dfc098540ad0f9be55be6b32a9cfd846487ce05eb0dfe3"},"attribute_data":{"bytes":12936,"sha":"8de21a7a318551d0920ee25afeb44efd5e25dd11011c9d58215d81863d54311b"},"skin_data":{"bytes":25872,"sha":"3b93a8b7642edb288566bb5c7826201041adeb00a7f8cd962ff767fcc142df31"},"index_data":{"bytes":18432,"sha":"943df19c73c98e78cdea2128c46b5dbe7c2f4fc33eb5e8235c021c8f748ee3b9"}},
 "Wool_Brown":{"format":34359745559,"primitive":3,"vertices":800,"indices":4428,"triangles":1476,"albedo":"wool.jpg","normal":"wool_normal.jpg","material":{"albedo_color":[0.3686274588108063,0.27450981736183167,0.1882352977991104,1.0],"roughness":0.949999988079071,"cull_mode":0,"normal_enabled":true,"metallic":0.0,"transparency":0},"vertex_data":{"bytes":16000,"sha":"8c1c517ecbdbd60df410d9030d3b8a0a7edfd9f922601396c0cd5402634e6136"},"attribute_data":{"bytes":6400,"sha":"3dbc265035bf67746387cf4a0593e48ee6de7bdc219c03ad5d663043f0b70ff9"},"skin_data":{"bytes":12800,"sha":"3c0e3de2ff6dc4f67291b54fa2f50f881ce3b875822094950fb50c54c2ed91d9"},"index_data":{"bytes":8856,"sha":"4813b134c81809bc6f25287d93e6e5f17e6aa4655a6a6c438286a989de2cf3ec"}},
 "Wool_Green":{"format":34359745559,"primitive":3,"vertices":3912,"indices":3912,"triangles":1304,"albedo":"wool.jpg","normal":"wool_normal.jpg","material":{"albedo_color":[0.30588236451148987,0.3529411852359772,0.22745099663734436,1.0],"roughness":0.949999988079071,"cull_mode":0,"normal_enabled":true,"metallic":0.0,"transparency":0},"vertex_data":{"bytes":78240,"sha":"b0f05e855f697159789d8888e5eceb567fd16c2c20576b1fa62590629cb26c01"},"attribute_data":{"bytes":31296,"sha":"e94f77b0d5953cce351b27ac538b2e8c70c266920fbdb5e75a93aa8040ce3fab"},"skin_data":{"bytes":62592,"sha":"0d9fcd11144937ceebef820db1dc51e935f3319371e2d0e4a472af9f5b6a479e"},"index_data":{"bytes":7824,"sha":"50c51b215aa31d0482feb47efcc7adabcf4c61b538c9e2df02a55c4e9c9abdb8"}},
 "Wool_Cream":{"format":34359745559,"primitive":3,"vertices":2766,"indices":14484,"triangles":4828,"albedo":"wool.jpg","normal":"wool_normal.jpg","material":{"albedo_color":[0.8117647171020508,0.7686274647712708,0.658823549747467,1.0],"roughness":0.949999988079071,"cull_mode":0,"normal_enabled":true,"metallic":0.0,"transparency":0},"vertex_data":{"bytes":55320,"sha":"69246723ea2562f1e58ff4b91bf582215de20fcb0733e2dfdbe2083d036e12b2"},"attribute_data":{"bytes":22128,"sha":"f1c6bfe0ce5fcb20bf1c54adbad6431b56fcee56f69fc1155be41cfbbfb6655b"},"skin_data":{"bytes":44256,"sha":"836acf0b9e53f60941726c3c05cbcc3f626afdc7c0d803f1237417a954984f20"},"index_data":{"bytes":28968,"sha":"d8078bc9cb0c6ff10fd7ca92aa6fa73da72b3bfd3706b01db92a4773080f56e4"}},
 "Wrap_Wool":{"format":34359745559,"primitive":3,"vertices":686,"indices":3780,"triangles":1260,"albedo":"wrap.jpg","normal":"wrap_normal.jpg","material":{"albedo_color":[0.5490196347236633,0.48627451062202454,0.3843137323856354,1.0],"roughness":0.949999988079071,"cull_mode":0,"normal_enabled":true,"metallic":0.0,"transparency":0},"vertex_data":{"bytes":13720,"sha":"2b07b94db8b3b21b3a2f026bf5bda035c1e7b7d23b505acd7ad0a3d07841cc38"},"attribute_data":{"bytes":5488,"sha":"e80cecf5f42fe18d7bf9e412f88f5fd54cf4162ec1cc7fdb439434d2e9d96915"},"skin_data":{"bytes":10976,"sha":"582534cb71f9b243c081bd2960d9482e9b509d07e32282d083fb48d5ba000f20"},"index_data":{"bytes":7560,"sha":"7e3c4e003cea726112e6d7a8ac2469cda4ecbda39618849dd21bb889c5cef2ba"}},
}
const R316_CAP:=3
const R316_MIN_PROJECTED:=12.
const R316_KEEP_PROJECTED:=10.
const R316_NATIVE_RIG="res://art/frontier_donor/vinish-farmer-work-native.scn"
const R316_NATIVE_RIG_SHA="771eaf071bb0f1b24004383fb05d6aef3a82f33ad277dabf1e768b5bfc341798"
const R316_WEB_AUTH:Array[Dictionary]=[
	{"path":"res://art/frontier_donor/vinish-farmer-work-native.scn","sha":"771eaf071bb0f1b24004383fb05d6aef3a82f33ad277dabf1e768b5bfc341798","bytes":1665006},
	{"path":"res://art/native-r83-workers/vinish-farmer-detail-body.glb.import","sha":"70bbbe3592860454a5e433413a5cbc17271787220df485975c11ff9f13b6fa0b","bytes":186},
	{"path":"res://art/native-r83-workers/vinish-farmer-detail-body_face_g.jpg.import","sha":"b2bcb16e9ef076ca8db0194b7f5da5496e44468efba5204199ac245a56658bb9","bytes":288},
	{"path":"res://art/native-r83-workers/vinish-farmer-detail-body_hair.jpg.import","sha":"f54b1a89c6217fa77227ee1e5ed2095e4d4a450beee9ccd645e64122748c5123","bytes":286},
	{"path":"res://art/native-r83-workers/vinish-farmer-detail-body_hair_normal.jpg.import","sha":"8376a6e07448e83b95b77455764aacb79fe3ca9f18195547c8dee644d46225b5","bytes":293},
	{"path":"res://art/native-r83-workers/vinish-farmer-detail-body_leather.jpg.import","sha":"24644351989342096a33ff0507fb9aeb043f627fcecc7bbf328bfd6e08386856","bytes":289},
	{"path":"res://art/native-r83-workers/vinish-farmer-detail-body_leather_normal.jpg.import","sha":"3f1b343c0e11bd4d9e51c73ae5777bbf861bf6364342fe73ea0be4d9ff06faa3","bytes":296},
	{"path":"res://art/native-r83-workers/vinish-farmer-detail-body_woodh.jpg.import","sha":"1a222b324afa6d98fd752ad2478835c11d712054ad0669c7d34fbcce2e9eb9b6","bytes":286},
	{"path":"res://art/native-r83-workers/vinish-farmer-detail-body_woodh_normal.jpg.import","sha":"f9312a2bc2bd2da395f2c7bdab7b26933c5e55c77de43a1c28d39211c6b3ccf2","bytes":293},
	{"path":"res://art/native-r83-workers/vinish-farmer-detail-body_wool.jpg.import","sha":"58fe7dfaa08212761187eba42205a06c4c9b16ef4cb08aa5076651cdd0f23ef4","bytes":286},
	{"path":"res://art/native-r83-workers/vinish-farmer-detail-body_wool_normal.jpg.import","sha":"346f1c63a0ac3b89bfe03d18a8453bb302a57f1e3d62975f9d903aa33ae3cefd","bytes":292},
	{"path":"res://art/native-r83-workers/vinish-farmer-detail-body_wrap.jpg.import","sha":"76b53f91e5633727ab54eaa4f187810fe7af91ece52e6b298e663ef4579f21b0","bytes":286},
	{"path":"res://art/native-r83-workers/vinish-farmer-detail-body_wrap_normal.jpg.import","sha":"8729f23d0bfa51a690931f1813107ca9126a87e6a7fd3d6dbc511191278d49dd","bytes":292},
	{"path":"res://.godot/imported/vinish-farmer-detail-body.glb-f061b2ca673c83b23f1ee5930a59fc3a.scn","sha":"373f0bfceac8416aa7e76a01804de73aa4514f30370269f310112dcb892bd4ce","bytes":384118},
	{"path":"res://.godot/imported/vinish-farmer-detail-body_face_g.jpg-797923d2ae18ed9f67c58dee367dbe5b.ctex","sha":"a5d9709f65729cc10f6beaa8d9b9582864400ee5f7dada9635f0d01990e60bfc","bytes":23780},
	{"path":"res://.godot/imported/vinish-farmer-detail-body_hair.jpg-7ff7cd8226df0680664196bef0a24de6.ctex","sha":"5da00c7099c0a8665552faad301b771319e0017b02396de0d1e8089f93f7b9bd","bytes":23132},
	{"path":"res://.godot/imported/vinish-farmer-detail-body_hair_normal.jpg-1ee15e788960079640ccefcb1127a92e.ctex","sha":"98f14104cd7c64719ba75ce9eefec7f34ec54f9c4e9b9f709119de176c9745cd","bytes":68962},
	{"path":"res://.godot/imported/vinish-farmer-detail-body_leather.jpg-10b349df8c8818e5093d49a42cce76fc.ctex","sha":"fb54907005c6119d72167f684daba7e1ad3febe569e6899342182f20da49f5ad","bytes":37090},
	{"path":"res://.godot/imported/vinish-farmer-detail-body_leather_normal.jpg-c8d98a6c47dfad7e623a0fd3e9495649.ctex","sha":"80d56abfec60e618447906382b3b1970049a2ba0a1609ea9795f4d34c432ab98","bytes":139832},
	{"path":"res://.godot/imported/vinish-farmer-detail-body_woodh.jpg-0d50f7b86fcbecd242619b5c82d9f256.ctex","sha":"2586f8318e7078fa3d7fdc11c55779d34d2193224fb689d49b06c2d24a9a7540","bytes":76820},
	{"path":"res://.godot/imported/vinish-farmer-detail-body_woodh_normal.jpg-5b96aab91870dca11a7e9afb576014b4.ctex","sha":"bb6cf930494ae5c27aa977590916ca2cc31e1dc38e9aab127cca2d053dc24fe3","bytes":134032},
	{"path":"res://.godot/imported/vinish-farmer-detail-body_wool.jpg-ec7c9e631de5fa554d9e32bc7933c80e.ctex","sha":"0f16c1a418669e4968492c51768d4657a5cb6e6d3637920de7937f35d6905355","bytes":57308},
	{"path":"res://.godot/imported/vinish-farmer-detail-body_wool_normal.jpg-9dc41069ba5f26ef483b31dfbc9d8c10.ctex","sha":"1983d5eb4cd637d533a56aad38af70208afdfad1ce415cb096eee58076394876","bytes":175492},
	{"path":"res://.godot/imported/vinish-farmer-detail-body_wrap.jpg-9a53b2f67155b57a045a9debe6dc2928.ctex","sha":"818d35043005ae280c00bf4860e8b127191092421838b551ef1eb0a86e3eb806","bytes":39284},
	{"path":"res://.godot/imported/vinish-farmer-detail-body_wrap_normal.jpg-205de5891aa2e67e1186ba1ee734451b.ctex","sha":"9a0bae8c907b0a6f021ad9ba896a50e37c9514e852ebf29d93c074c75b2ef4ba","bytes":68772},
]
# Group only inexpensive packed-source hashes. A large file stays an
# independent job. Exact size+SHA and complete closure unchanged.
const R325_AUTH_FRAME_FILES:=12
const R325_AUTH_FRAME_BYTES:=256*1024
var r325_auth_frames:int=0
var r325_auth_bytes:int=0
var r325_first_bound_tick:int=-1
var r325_stage:="awaiting_current_worker"
var r464_source_receipt_verified:=false
var r464_scene_observed_sha:=""
var r464_semantic_verified:=false
var r464_semantic_role_count:=0
var r316_auth_index:int=0
var r316_auth_native:=false
var r316_ready:=false
var r316_verified:Dictionary={}
var r316_next_tick:int=0
var r316_last_frame:int=-1
var r316_last_scope:=false

# Exact already-admitted canonical native 3v3, not a new model identity
# or private Web flag. Original R218 admission remains unchanged.
func _r316_native_r102(v)->bool:
 return not OS.has_feature("web") and ParallelScope.active_view(v) and v.sim.open_identity==ParallelScope.Model.PARALLEL_MODEL_ID and v.sim.map.mirror_layout_id==ParallelScope.Geometry.CANDIDATE_ID and not v.sim.r218_identity()

func _r316_native_duel(v)->bool:
 # No Web or legacy duel route; native title's exact admitted R62 model.
 return not OS.has_feature("web") and DuelScope.active_view(v)

func _r464_web_duel(v)->bool:
 if not OS.has_feature("web") or not DuelScope.active_view(v) or v.get_tree().current_scene!=v:return false
 if not v.r293_duel_woodland._r455_web_duel(v) or v.r_native_duel_save_mode():return false
 var start:Dictionary=v.last_start
 return start.get("entry",false) and start.get("rebuild",false) and start.get("bound_controller",false) and start.get("view_scope",false) and start.get("no_legacy_save_button",false)

# R469: exact private released six-player balanced Web only. Reuse the
# already-qualified R464 source closure, never the historical R218 import
# or a held title, native research route, restore or spectator model.
func _r469_web_six(v)->bool:
 return OS.has_feature("web") and ParallelScope.active_view(v) and v.get_tree().current_scene==v and v.r293_woodland._r293_web_r402(v) and v.r402_web_route_gate_valid(false) and not v._r455_team_spectator_active()

# R472 exact private current fresh four-player controller. Existing
# title/router, R457 route and no-continue constraints remain authoritative.
func _r472_web_four(v)->bool:
 return OS.has_feature("web") and Scope.active_view(v) and v.r82_environment._r457_web_four(v)

func _r469_private_source(v)->bool:
 return _r464_web_duel(v) or _r469_web_six(v) or _r472_web_four(v)

func _r316_scope(v)->bool:
 return ((ParallelScope.active_view(v) and (v.sim.r218_identity() or _r316_native_r102(v))) or _r316_native_duel(v) or _r469_private_source(v)) and not v.staff_overview and not v.orientation_suspended

func reset()->void:
 super.reset()
 r325_auth_frames=0;r325_auth_bytes=0;r325_first_bound_tick=-1;r325_stage="awaiting_current_worker"
 r464_source_receipt_verified=false;r464_scene_observed_sha="";r464_semantic_verified=false;r464_semantic_role_count=0;r316_auth_index=0;r316_auth_native=false;r316_ready=false;r316_verified.clear();r316_next_tick=0;r316_last_frame=-1;r316_last_scope=false

func _r316_auth_step(private_duel:bool=false)->bool:
 if not OS.has_feature("web"):
  r316_auth_native=FileAccess.file_exists(ASSET) and FileAccess.get_sha256(ASSET)==ASSET_SHA and FileAccess.file_exists(R316_NATIVE_RIG) and FileAccess.get_sha256(R316_NATIVE_RIG)==R316_NATIVE_RIG_SHA
  return r316_auth_native
 if r316_auth_index>=R316_WEB_AUTH.size():return false
 var count:int=0;var bytes:int=0
 while r316_auth_index<R316_WEB_AUTH.size() and count<R325_AUTH_FRAME_FILES:
  var pin:Dictionary=R316_WEB_AUTH[r316_auth_index]
  if private_duel and pin.path==R464_DUEL_SCENE.path:pin=R464_DUEL_SCENE
  # An oversized source (native rig/scene) is the sole hash of its
  # process frame. The 12 remap files can share one tiny <4KiB job.
  if count>0 and bytes+int(pin.bytes)>R325_AUTH_FRAME_BYTES:break
  if private_duel and pin.path==R464_DUEL_SCENE.path:
   # Exact source receipt is included in the current pack, while the
   # raw GLB remains in canonical source (not exported raw). The existing
   # authored role/skin/bounds/clip checks still apply on the live import.
   # A different imported scene hash remains HOLD unless every actual
   # source surface payload and material fingerprint qualifies.
   var source_file:=FileAccess.open(R464_DUEL_SOURCE_RECEIPT.path,FileAccess.READ)
   if source_file==null or source_file.get_length()!=R464_DUEL_SOURCE_RECEIPT.bytes or FileAccess.get_sha256(R464_DUEL_SOURCE_RECEIPT.path)!=R464_DUEL_SOURCE_RECEIPT.sha:return false
   source_file.close()
   r464_source_receipt_verified=true
  var file:=FileAccess.open(pin.path,FileAccess.READ)
  if file==null:return false
  var size:int=file.get_length()
  file.close()
  if private_duel and pin.path==R464_DUEL_SCENE.path:
   # Bounded imported SCN observation, not an authenticated binary pin.
   # Only this one resource may take the semantic route; all other exact
   # remaps, native motion rig and texture bytes still must match.
   if size<380000 or size>390000:return false
   var observed:String=FileAccess.get_sha256(pin.path)
   if observed.length()!=64:return false
   r464_scene_observed_sha=observed
   if size==int(R464_DUEL_SCENE.bytes) and observed==R464_DUEL_SCENE.sha:r316_verified[pin.path]=pin.sha
  else:
   if size!=int(pin.bytes) or FileAccess.get_sha256(pin.path)!=pin.sha:return false
   r316_verified[pin.path]=pin.sha
  r316_auth_index+=1
  bytes+=size;count+=1
  if bytes>=R325_AUTH_FRAME_BYTES:break
 r325_auth_frames+=1;r325_auth_bytes+=bytes
 return count>0

func _r464_packed_chain_ready()->bool:
 # Observed noncanonical SCN is explicitly excluded from binary pin count.
 return r464_source_receipt_verified and r464_scene_observed_sha.length()==64 and r316_auth_index==R316_WEB_AUTH.size() and r316_verified.size()==R316_WEB_AUTH.size()-(0 if r316_verified.has(R464_DUEL_SCENE.path) else 1)

func _r316_authenticated()->bool:
 if not OS.has_feature("web"):return r316_auth_native
 if not r464_scene_observed_sha.is_empty():return _r464_packed_chain_ready() and (r316_verified.has(R464_DUEL_SCENE.path) or r464_semantic_verified)
 return r316_auth_index==R316_WEB_AUTH.size() and r316_verified.size()==R316_WEB_AUTH.size()

func _r464_hash(data:PackedByteArray)->String:
 if data.is_empty():return "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
 var ctx:=HashingContext.new()
 if ctx.start(HashingContext.HASH_SHA256)!=OK:return ""
 if ctx.update(data)!=OK:return ""
 return ctx.finish().hex_encode()

func _r464_actual_surface_fingerprint()->bool:
 r464_semantic_verified=false;r464_semantic_role_count=0
 if donor_mesh==null or not _r464_packed_chain_ready():return false
 # Fail closed if this Godot version does not expose its own serialized
 # ArrayMesh surface payload. Do not substitute role counts alone.
 var property_present:bool=false
 for p:Dictionary in donor_mesh.get_property_list():
  if p.name=="_surfaces":property_present=true;break
 if not property_present:return false
 var surfaces=donor_mesh.get("_surfaces")
 if not surfaces is Array or surfaces.size()!=R464_SEMANTIC_SURFACES.size():return false
 var seen:Dictionary={}
 for i:int in surfaces.size():
  if not surfaces[i] is Dictionary:return false
  var surface:Dictionary=surfaces[i]
  var mat:=donor_mesh.surface_get_material(i) as StandardMaterial3D
  if mat==null or seen.has(mat.resource_name) or not R464_SEMANTIC_SURFACES.has(mat.resource_name):return false
  var pin:Dictionary=R464_SEMANTIC_SURFACES[mat.resource_name]
  if int(surface.get("format",-1))!=int(pin.format) or int(surface.get("primitive",-1))!=int(pin.primitive) or int(surface.get("vertex_count",-1))!=int(pin.vertices) or int(surface.get("index_count",-1))!=int(pin.indices) or _triangles(donor_mesh,i)!=int(pin.triangles):return false
  for key:String in ["vertex_data","attribute_data","skin_data","index_data"]:
   var buf=surface.get(key,PackedByteArray())
   if not buf is PackedByteArray or buf.size()!=int(pin[key].bytes) or _r464_hash(buf)!=pin[key].sha:return false
  var albedo_path:String=mat.albedo_texture.resource_path if mat.albedo_texture!=null else ""
  var normal_path:String=mat.normal_texture.resource_path if mat.normal_texture!=null else ""
  var prefix:String=FOLDER+"vinish-farmer-detail-body_"
  if albedo_path!=(prefix+pin.albedo if not pin.albedo.is_empty() else "") or normal_path!=(prefix+pin.normal if not pin.normal.is_empty() else ""):return false
  var color:Array=pin.material.albedo_color
  if not mat.albedo_color.is_equal_approx(Color(color[0],color[1],color[2],color[3])) or not is_equal_approx(mat.roughness,float(pin.material.roughness)) or not is_equal_approx(mat.metallic,float(pin.material.metallic)) or mat.cull_mode!=pin.material.cull_mode or mat.normal_enabled!=pin.material.normal_enabled or mat.transparency!=pin.material.transparency or mat.metallic_texture!=null or mat.roughness_texture!=null:return false
  seen[mat.resource_name]=true
 r464_semantic_role_count=seen.size()
 r464_semantic_verified=r464_semantic_role_count==R464_SEMANTIC_SURFACES.size()
 return r464_semantic_verified

func _r316_current(v,id:int,hold:bool=false)->Dictionary:
 var own:Dictionary=v.sim._actor(v.seat,id,true)
 if own.is_empty() or own.kind!="worker" or not v.visible_now(own.pos) or not v.sim._visible(v.seat,own.pos):return {}
 var row:=_current(v,id,hold)
 if row.is_empty() or row.height<(R316_KEEP_PROJECTED if hold else R316_MIN_PROJECTED):return {}
 var rig:Node3D=row.actor.get_meta("rig_mesh") as Node3D
 if rig==null or rig.scene_file_path!=R316_NATIVE_RIG:return {}
 # Current legitimate native worker geometry and exact unchanged size.
 if not rig.scale.is_equal_approx(Vector3.ONE*.5777594):return {}
 if row.actor.get_node_or_null("Selection")==null:return {}
 return row

func _r316_current_material(row:Dictionary,slot:int)->bool:
 if not row.has("r193_cloth") or not row.r193_cloth.has(slot) or not _r115_current_body(row,row.body):return false
 var m:ShaderMaterial=row.r193_cloth[slot]
 var old:StandardMaterial3D=row.cloth[slot]
 var role:String=body_material_slots[slot]
 if m==null or m.shader!=R193WorkerWool.ShaderSource or row.body.get_active_material(slot)!=m or not R193WorkerWool.ROLES.has(role):return false
 if m.get_shader_parameter("faction_dye")!=Vector3(old.albedo_color.r,old.albedo_color.g,old.albedo_color.b) or absf(float(m.get_shader_parameter("physical_scale"))-float(R193WorkerWool.ROLES[role].scale))>.00001:return false
 for pin:Dictionary in R193WorkerWool.PINS:
  var tex:Texture2D=r193_worker_wool.textures.get(pin.key)
  if not r193_worker_wool._same_texture(tex,pin) or m.get_shader_parameter("wool_"+pin.key)!=tex:return false
 return true

func _r316_apply(a:Dictionary)->bool:
 if not _apply(a.actor,a.body,a.team,a.id):return false
 var row:Dictionary=bound[a.id]
 row["r316_selection"]=a.actor.get_node_or_null("Selection")
 var replacements:Dictionary={}
 for slot:int in row.cloth:
  var m:=r193_worker_wool._material(self,row,slot)
  if m==null:
   _restore(row);bound.erase(a.id);return false
  replacements[slot]=m
 if replacements.size()!=2:
  _restore(row);bound.erase(a.id);return false
 row["r193_cloth"]=replacements
 for slot:int in replacements:row.body.set_surface_override_material(slot,replacements[slot])
 for slot:int in replacements:
  if not _r316_current_material(row,slot):
   _restore(row);bound.erase(a.id);return false
 return true

func tick(v)->void:
 if not _r316_scope(v):
  if r316_last_scope:reset()
  return
 r316_last_scope=true
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id();r316_last_scope=true
 # Remove immediately on loss of current visibility, actor, scope or zoom;
 # no detail row is left resident on a hidden/retired actor.
 for id:int in bound.keys():
  var current:=_r316_current(v,id,true)
  if current.is_empty():
   _restore(bound[id]);bound.erase(id)
  elif current.height<R224WorkerLeather.MIN_PROJECTED:
   r224_worker_leather.restore(bound[id])
 if not error.is_empty():r325_stage="held";return
 # Do not hold real opening art until arbitrary simulation tick 26.
 # The actual own current actor and rig predicates still gate every
 # job; no prewarming until this genuine live route exists.
 if v.sim.ticks<3 or v.sim.ticks<r316_next_tick:return
 # New native R102 worker art is not a first-frame dependency. Respect
 # earlier actual forest/keep art frame owners in this route, and retain
 # the original R218 cadence. Visibility/LOD retirements already ran.
 if _r316_native_r102(v):
  var shared_frame:int=Engine.get_process_frames()
  if v.sim.ticks<26 or v.r293_woodland.forest_work_frame==shared_frame or v.r142_keep.r296_frame==shared_frame:
   r325_stage="native_r102_shared_art_stage_held";return
 # Keep R83 duel masonry and worker source upload jobs on separate actual
 # frames. Same exact native worker rig and subsequent input gates below.
 if _r316_native_duel(v):
  if v.sim.ticks<26 or v.duel_detailed_keep.full_aux_frame==Engine.get_process_frames():
   r325_stage="native_duel_shared_art_stage_held";return
 # Real private warm-start only. Reserve an odd fourth frame (the V16
 # castle uses even frames). Existing deferred woodland refuses this
 # worker's occupied frame; synchronous keep/house work gets first use.
 if _r464_web_duel(v):
  var web_frame:int=Engine.get_process_frames()
  if v.sim.ticks<40 or web_frame%4!=3 or v.duel_detailed_keep.full_aux_frame==web_frame or v.duel_product_materials.duel_woodland_house_frame==web_frame or v.r293_duel_woodland.forest_work_frame==web_frame or v.r459_gatecourt.last_work_frame==web_frame:
   r325_stage="private_duel_shared_art_stage_held";return
 # After the real existing ground/keep/woodland art stages. Reserve
 # at most one in four frames, never alongside the earlier actual art
 # jobs. The later production/actor scheduler already sees last_frame.
 if _r469_web_six(v):
  var six_frame:int=Engine.get_process_frames()
  if v.sim.ticks<40 or six_frame%4!=3 or v.r142_keep.r296_frame==six_frame or v.r293_woodland.forest_work_frame==six_frame:
   r325_stage="private_six_shared_art_stage_held";return
 # R51's existing art scheduling members remain authoritative; this
 # replacement is the existing worker owner, not another parallel cache.
 if _r472_web_four(v):
  var four_frame:int=Engine.get_process_frames()
  if v.sim.ticks<40 or four_frame%4!=3 or v.r82_environment.forest_work_frame==four_frame or v.r82_native_architecture.last_upload_frame==four_frame or v.r458_gatecourt.last_work_frame==four_frame:
   r325_stage="private_four_shared_art_stage_held";return
 if v.match_paused or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.touch.positions.is_empty() or not v.pending.is_empty():
  r325_stage="input_or_modal_held";return
 var candidates:Array=[]
 for id:int in v.sim.players[v.seat].worker_ids:
  var a:=_r316_current(v,id,bound.has(id))
  if not a.is_empty():candidates.append(a)
 candidates.sort_custom(func(a,b):return a.id<b.id if is_equal_approx(a.rank,b.rank) else a.rank<b.rank)
 var chosen:Array=candidates.slice(0,R316_CAP)
 var ids:Array=chosen.map(func(a):return a.id)
 for id:int in bound.keys():
  if id not in ids:_restore(bound[id]);bound.erase(id)
 if chosen.is_empty():r325_stage="awaiting_current_worker";r316_next_tick=v.sim.ticks+13;return
 var frame:int=Engine.get_process_frames()
 if r316_last_frame==frame:return
 r316_last_frame=frame
 if _r472_web_four(v):last_load_frame=frame
 if not (_r464_packed_chain_ready() if _r469_private_source(v) else _r316_authenticated()):
  r325_stage="packed_source_auth"
  if not _r316_auth_step(_r469_private_source(v)):error="exact original worker native/packed source held"
  return
 if _r469_private_source(v) and not r464_source_receipt_verified:error="exact private worker source receipt held";return
 if donor_mesh==null:
  r325_stage="original_authored_body"
  if not _load_donor():error="exact original nine-role source held"
  return
 # Existing exact warm SCN is still byte-authenticated. A differing
 # generated SCN must satisfy every actual raw mesh/material role before
 # any donor bind or original 2K texture allocation.
 if _r469_private_source(v) and not _r316_authenticated():
  r325_stage="original_authored_surface_fingerprint"
  if not _r464_actual_surface_fingerprint():error="exact private worker original surface fingerprint held"
  return
 for pin:Dictionary in R193WorkerWool.PINS:
  if r193_worker_wool.textures.has(pin.key):continue
  r325_stage="original_2k_"+pin.key
  if not r193_worker_wool._load(pin):error="exact original 2K wool source held "+pin.key
  return
 # Reuse the exact uploaded 2K originals for the synchronous inherited
 # base binding; no legacy 1K normal load or duplicate GPU allocation.
 cloth_textures["diff"]=r193_worker_wool.textures["color"]
 cloth_textures["normal"]=r193_worker_wool.textures["normal"]
 if detail_mesh==null:
  r325_stage="exact_native_skin_match"
  if not _prepare_detail(chosen[0].body):error="exact native worker rig/body/pose closure held"
  return
 for a:Dictionary in chosen:
  if bound.has(a.id):continue
  r325_stage="current_native_worker_binding"
  if not _r316_apply(a):error="exact native worker wool binding held"
  elif r325_first_bound_tick<0:r325_first_bound_tick=v.sim.ticks
  return
 r325_stage="current_worker_art_ready"
 r316_ready=true
 # Wool has completed; load at most one additional genuine leather map
 # or bind one currently owned visible authored body per process-frame.
 if not _r316_native_duel(v) and not _r469_private_source(v) and _r355_current_leather_step(chosen):return
 r316_next_tick=v.sim.ticks+13

func _r355_current_leather_step(chosen:Array)->bool:
 var leather=r224_worker_leather
 if not leather.owns_role():return false
 var eligible:Array=[]
 for a:Dictionary in chosen:
  if not bound.has(a.id) or a.height<R224WorkerLeather.MIN_PROJECTED:continue
  var row:Dictionary=bound[a.id]
  if a.body==row.body and _r115_current_body(row,row.body):eligible.append(a)
 if eligible.is_empty():return false
 # The six view derives directly from V15, not R51. Do not invoke the
 # inherited four-worker step, which dereferences a four-only provider.
 # This controller is reset per native model, sharing one exact texture
 # set over at most three current workers (no per-worker GPU copy).
 leather.cache_mode="standalone_exact_six_worker"
 for pin:Dictionary in R224WorkerLeather.PINS:
  if leather.textures.has(pin.key):
   if not leather._same_texture(leather.textures[pin.key],pin):
    leather._hold(self,"six exact leather cached source identity held");return false
   continue
  if not leather._load(pin):leather._hold(self,"six exact original leather 2K load held "+pin.key)
  return true
 var slot:int=body_material_slots.find(R224WorkerLeather.ROLE)
 if not leather._prepare(self,slot):
  leather._hold(self,"six actual authored leather role/UV closure held");return false
 for a:Dictionary in eligible:
  var row:Dictionary=bound[a.id]
  if not leather.current(self,row,a.height).is_empty():continue
  var body:MeshInstance3D=row.body
  if body.get_active_material(slot)!=leather.source_material:
   leather._hold(self,"six actual original leather slot identity held");return false
  row["r224_leather"]={"slot":slot,"material":leather.material,"original_override":body.get_surface_override_material(slot)}
  body.set_surface_override_material(slot,leather.material)
  if leather.current(self,row,a.height).is_empty():
   leather.restore(row);leather._hold(self,"six native leather assignment held")
  return true
 return false

func receipt(v)->Dictionary:
 var rows:Array=[]
 if _r316_scope(v) and model_id==v.sim.get_instance_id() and _r316_authenticated():
  for id:int in bound:
   var row:Dictionary=bound[id];var current:=_r316_current(v,id,true)
   if current.is_empty() or current.actor!=row.actor or current.body!=row.body or not is_instance_valid(row.r316_selection) or current.actor.get_node_or_null("Selection")!=row.r316_selection:continue
   var roles:Array=[]
   for slot:int in row.cloth:
    if not _r316_current_material(row,slot):continue
    var role:String=body_material_slots[slot]
    roles.append({"role":role,"actual_original_2k_color_normal_rough":[2048,2048,2048],"triangles":R193WorkerWool.ROLES[role].triangles,"actual_physical_design_uv_scale":R193WorkerWool.ROLES[role].scale,"actual_original_uv_degenerate_normal_gated":R193WorkerWool.ROLES[role].degenerate})
   if roles.size()!=2:continue
   var anim:AnimationPlayer=row.anim
   rows.append({"id":id,"actual_original_body_triangles":16816,"old_body_triangles":5150,"native_tool_triangles":264,"actual_same_skin_and_animation_object":true,"actual_same_body_pose_and_selection_node":true,"actual_native_clip":str(anim.current_animation),"actual_native_clip_position":anim.current_animation_position,"actual_logical_projected_height":current.height,"roles":roles,"r355_actual_current_original_leather":r224_worker_leather.current(self,row,current.height)})
 var six:bool=_r469_web_six(v)
 var four:bool=_r472_web_four(v)
 var six_source:Dictionary={}
 if six or four:
  six_source={"actual_exact_released_private_six":six,"actual_exact_private_four":four,"actual_original_source_receipt_verified":r464_source_receipt_verified,"actual_observed_scene_sha":r464_scene_observed_sha,"actual_semantic_verified":r464_semantic_verified,"actual_semantic_role_count":r464_semantic_role_count,"actual_auth_mode":("exact_warm_scene" if r316_verified.has(R464_DUEL_SCENE.path) else ("all_original_surface_payloads" if r464_semantic_verified else "held")),"actual_pinned_scene_sha":r316_verified.get(R464_DUEL_SCENE.path,""),"actual_shared_wool_texture_objects":r193_worker_wool.textures.values().map(func(t):return str(t.get_instance_id())),"actual_last_art_job_process_frame":r316_last_frame}
 return {"schema":"vc-r472-private-four-original-authored-worker-wool/1" if four else "vc-r469-private-six-original-authored-worker-wool/1" if six else "vc-r464-private-duel-original-authored-worker-wool/1" if _r464_web_duel(v) else ("vc-r316-native-duel-original-authored-worker-wool/1" if _r316_native_duel(v) else "vc-r316-six-original-authored-worker-wool/1"),"r469_private_six":six_source if six else {},"r472_private_four":six_source if four else {},"r464_exact_private_duel":_r464_web_duel(v),"r464_original_source_receipt_verified":r464_source_receipt_verified if _r464_web_duel(v) else false,"r464_actual_observed_scene_sha":r464_scene_observed_sha if _r464_web_duel(v) else "","r464_actual_semantic_verified":r464_semantic_verified if _r464_web_duel(v) else false,"r464_actual_semantic_role_count":r464_semantic_role_count if _r464_web_duel(v) else 0,"r464_actual_auth_mode":("exact_warm_scene" if r316_verified.has(R464_DUEL_SCENE.path) else ("all_original_surface_payloads" if r464_semantic_verified else "held")) if _r464_web_duel(v) else "","r464_actual_pinned_scene_sha":r316_verified.get(R464_DUEL_SCENE.path,"") if _r464_web_duel(v) else "","r464_actual_shared_wool_texture_objects":r193_worker_wool.textures.values().map(func(t):return str(t.get_instance_id())) if _r464_web_duel(v) else [],"native_duel_exact_worker_art_scope":_r316_native_duel(v),"native_r102_exact_worker_art_scope":_r316_native_r102(v),"actual_current_rows":rows,"source_geometry_sha256":ASSET_SHA,"source_native_rig_sha256":R316_NATIVE_RIG_SHA,"actual_source_authenticated":_r316_authenticated(),"r325_stage":r325_stage,"r325_actual_auth_process_jobs":r325_auth_frames,"r325_actual_authenticated_bytes":r325_auth_bytes,"r325_first_successful_native_bind_tick":r325_first_bound_tick,"r325_actual_uploaded_texture_count":r193_worker_wool.textures.size(),"r325_actual_source_detail_prepared":detail_mesh!=null,"actual_web_packed_files_verified":r316_verified.size(),"bound_cap":R316_CAP,"ready":r316_ready,"r355_exact_original_leather_enabled":not _r316_native_duel(v) and not six and not four and r224_worker_leather.enabled(),"r355_exact_original_leather_uploaded":r224_worker_leather.textures.size(),"r355_exact_original_leather_error":r224_worker_leather.error,"full_body_hd_claim":false,"actual_raster_verified":false,"actual_phone_verified":false,"error":error}
