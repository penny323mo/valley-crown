extends "res://frontier_r83_native_worker_detail.gd"
## Exact native six/duel original authored worker body on the incumbent animated
## native worker; no replacement actor, skeleton, parent, tools or query.
const ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const DuelScope=preload("res://frontier_r62_duel_art_scope.gd")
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

func _r316_scope(v)->bool:
 return ((ParallelScope.active_view(v) and (v.sim.r218_identity() or _r316_native_r102(v))) or _r316_native_duel(v)) and not v.staff_overview and not v.orientation_suspended

func reset()->void:
 super.reset()
 r325_auth_frames=0;r325_auth_bytes=0;r325_first_bound_tick=-1;r325_stage="awaiting_current_worker"
 r316_auth_index=0;r316_auth_native=false;r316_ready=false;r316_verified.clear();r316_next_tick=0;r316_last_frame=-1;r316_last_scope=false

func _r316_auth_step()->bool:
 if not OS.has_feature("web"):
  r316_auth_native=FileAccess.file_exists(ASSET) and FileAccess.get_sha256(ASSET)==ASSET_SHA and FileAccess.file_exists(R316_NATIVE_RIG) and FileAccess.get_sha256(R316_NATIVE_RIG)==R316_NATIVE_RIG_SHA
  return r316_auth_native
 if r316_auth_index>=R316_WEB_AUTH.size():return false
 var count:int=0;var bytes:int=0
 while r316_auth_index<R316_WEB_AUTH.size() and count<R325_AUTH_FRAME_FILES:
  var pin:Dictionary=R316_WEB_AUTH[r316_auth_index]
  # An oversized source (native rig/scene) is the sole hash of its
  # process frame. The 12 remap files can share one tiny <4KiB job.
  if count>0 and bytes+int(pin.bytes)>R325_AUTH_FRAME_BYTES:break
  var file:=FileAccess.open(pin.path,FileAccess.READ)
  if file==null:return false
  var size:int=file.get_length()
  file.close()
  if size!=int(pin.bytes) or FileAccess.get_sha256(pin.path)!=pin.sha:return false
  r316_verified[pin.path]=pin.sha;r316_auth_index+=1
  bytes+=size;count+=1
  if bytes>=R325_AUTH_FRAME_BYTES:break
 r325_auth_frames+=1;r325_auth_bytes+=bytes
 return count>0

func _r316_authenticated()->bool:
 return r316_auth_index==R316_WEB_AUTH.size() and r316_verified.size()==R316_WEB_AUTH.size() if OS.has_feature("web") else r316_auth_native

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
 if not _r316_authenticated():
  r325_stage="packed_source_auth"
  if not _r316_auth_step():error="exact original worker native/packed source held"
  return
 if donor_mesh==null:
  r325_stage="original_authored_body"
  if not _load_donor():error="exact original nine-role source held"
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
 if not _r316_native_duel(v) and _r355_current_leather_step(chosen):return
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
 return {"schema":"vc-r316-native-duel-original-authored-worker-wool/1" if _r316_native_duel(v) else "vc-r316-six-original-authored-worker-wool/1","native_duel_exact_worker_art_scope":_r316_native_duel(v),"native_r102_exact_worker_art_scope":_r316_native_r102(v),"actual_current_rows":rows,"source_geometry_sha256":ASSET_SHA,"source_native_rig_sha256":R316_NATIVE_RIG_SHA,"actual_source_authenticated":_r316_authenticated(),"r325_stage":r325_stage,"r325_actual_auth_process_jobs":r325_auth_frames,"r325_actual_authenticated_bytes":r325_auth_bytes,"r325_first_successful_native_bind_tick":r325_first_bound_tick,"r325_actual_uploaded_texture_count":r193_worker_wool.textures.size(),"r325_actual_source_detail_prepared":detail_mesh!=null,"actual_web_packed_files_verified":r316_verified.size(),"bound_cap":R316_CAP,"ready":r316_ready,"r355_exact_original_leather_enabled":not _r316_native_duel(v) and r224_worker_leather.enabled(),"r355_exact_original_leather_uploaded":r224_worker_leather.textures.size(),"r355_exact_original_leather_error":r224_worker_leather.error,"full_body_hd_claim":false,"actual_raster_verified":false,"actual_phone_verified":false,"error":error}
