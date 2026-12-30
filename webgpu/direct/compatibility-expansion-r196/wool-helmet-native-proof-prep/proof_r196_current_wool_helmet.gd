extends SceneTree
## Exact current actual native seeded opening. No grant, added actor,
## injected position/fog, gameplay command, paid action, or actual raster.
## One narrow worker material/current work proof and a passive earlier
## helmet source mount witness; previous six-role topology not repeated.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Detail=preload("res://frontier_r83_native_worker_detail.gd")
const PINS={"art/frontier_donor/vinish-farmer-work-native.scn":"771eaf071bb0f1b24004383fb05d6aef3a82f33ad277dabf1e768b5bfc341798","art/native-r130-actor-body/man-at-arms-skinned-body.bin":"b81c8f076dd469fee2b28d55035171651de9cf034c78a358148d62ba9a661cc6","art/native-r145-woven/Fabric019_2K-JPG_Color.jpg.bin":"03ffdd6452d75298d3df48a0e48254ca45c29b80879200a6fcc939eb0a9f1d8f","art/native-r145-woven/Fabric019_2K-JPG_NormalGL.jpg.bin":"0b74a2ddefc1c19fdb8c24abced8d3607a263a282af99bbcff9d340c67586666","art/native-r145-woven/Fabric019_2K-JPG_Roughness.jpg.bin":"da5f6b02805c5193079bcdce8d5c58ba3809259c5a7fb9e76099d7d309b0b02f","art/native-r145-woven/SOURCE-CREDITS.md":"981dcbb14810903fc3fb39b9e4e69e84fcf714c27e0a70a6ccbb50725f7d6256","art/native-r145-woven/source-files.json":"b71b9e6ceccc45ea6c5bdf62f02568c29a311d6d6811dbfebab5a27ca88c00c2","art/native-r170-helmet/Metal053A_2K-JPG_Color.jpg.bin":"60a0d63db9c2c3b47ff304d4c25e08de60081fce72357df33e89b5933d99350c","art/native-r170-helmet/Metal053A_2K-JPG_Metalness.jpg.bin":"cf972a463225331ad37419d873e5077bf0c5a9978eebd98f2bed2aacd5ee3bc4","art/native-r170-helmet/Metal053A_2K-JPG_NormalGL.jpg.bin":"9a5dcecbac6d8ff8d8f2e7f1d4f4f2d9698b75d6d2ecce22f1fcaed7df449bf7","art/native-r170-helmet/Metal053A_2K-JPG_Roughness.jpg.bin":"d6f63e5522620485f83763c900d0ebe3600fa35f52e66650c8f1d75d55122138","art/native-r170-helmet/SOURCE-CREDITS.md":"4e5bff23bfce23e97fca4126d337dc7d3e10587c18420a03ae83360202cbec7f","art/native-r170-helmet/helmet-role-uv2-tangent.bin":"6140083c31d539d932e36059a890c3d196ed6abe6eb44632f8096e27c51c3723","art/native-r170-helmet/source-files.json":"2170606658dcb5705953a76c45287b2a46207c930dc0cbed3c90cb2858a48100","art/native-r83-workers/rough_linen_neutral_diff_r55_2k.png.bin":"7f7ef6ab8144fee8d45e507308a2a135441158b7aeca7e0ccfb34d7bbc58c682","art/native-r83-workers/rough_linen_nor_gl_r83_1k.jpg.bin":"90d3f590a8a132c78537c8a44b8288a442a351997d2d14266b1dae3fe61fc661","art/native-r83-workers/vinish-farmer-detail-body.glb":"7f802904aceaa19d2b052096768d0c49f45e786e6503a21e3b017248e0fb05ca","frontier_r126_native_field_skin.gd":"fdd19b8dbd01d762395afb4d1e24fc19049027da8cc5d17461ab932e1aa2b833","frontier_r130_native_armored_spear.gd":"66530b7823c8d39c2156bb5e84f4baceaf2b0cf97c2324fa9819c67f07d09adb","frontier_r133_armored_leather.gd":"90cbbed729cd4312aff8ff21fa616d1b972d2d13602bde657c706200b08c4086","frontier_r140_armored_chainmail.gd":"3034bf2f61ca395332727f6b4ea22c98e01e89e51c822d48863c0a80b09024e9","frontier_r145_armored_woven.gd":"69f823eb58f96a7393c7f97539ab081b09f4ca04032684cbbbd1e40ed76852f8","frontier_r170_helmet_detail.gdshader":"38bf39c5af2a875633d4e142a1c26149d3c3d4009c2b155b47d815659f33ccdf","frontier_r170_native_helmet.gd":"41a2f2be0e656fb307dde7b1e326f612a7028478583973f4c2ced6d6d145fe05","frontier_r193_native_worker_wool.gd":"be562656c793ecb32b4dbf7dc14f300dab7794cbd4546c2e02329482c2fa3eb3","frontier_r193_worker_wool.gdshader":"2f895b6d2e7d46565d05f3bfedb3dd21f7723eaa3b1cdd93c037551783500868","frontier_r194_slate_pitched_roof.gdshader":"d87b7e8abba3f7b9dc9f754e68727624cab384264a75d1d34b4fcaa954886953","frontier_r51_spacing_scope.gd":"8d1a03dff1775f63b88a4b0d78220a637b26af132e41adc753cb41c3aa8b75ec","frontier_r51_spacing_view.gd":"20b408f38dc22585a8191395430e80b81c0254f4655e8c13dff3d93de76c5c79","frontier_r70_native_battle_hud_layout.gd":"b4b813151848f222586f3ad8ee34fca07f50007fb4c55f26bb9f83568749b207","frontier_r83_native_worker_detail.gd":"c614d2239193b5c7d78a63519e7f765ce08be9488f053d0333642c535f28d131","frontier_r95_native_lead_roof.gd":"1baf6a557bc5cac63ec0a4a716df276fbeeaa0ea76ca0a931d2d662948116800","frontier_units.gd":"01cc4ca2651fcfb1eb7d8d6500cbcf980ca4440b2012a59e78d166bc7792082c"}
const FLAGS=["--r130-armored-spear-pilot","--r133-armored-leather-pilot","--r140-armored-chainmail-pilot","--r145-armored-woven-pilot","--r170-armored-helmet-pilot","--r193-worker-wool-pilot"]
const WORK_CLIPS=["gather_wood","gather_food","build","repair","carry_walk"]
const MAP_SHA={"color":"03ffdd6452d75298d3df48a0e48254ca45c29b80879200a6fcc939eb0a9f1d8f","normal":"0b74a2ddefc1c19fdb8c24abced8d3607a263a282af99bbcff9d340c67586666","rough":"da5f6b02805c5193079bcdce8d5c58ba3809259c5a7fb9e76099d7d309b0b02f"}
var v
var errors:Array[String]=[]
var evidence:Dictionary={"schema":"vc-r196-native-current-worker-wool-helmet-cadence/1","actual_browser":false,"actual_raster":false,"phone":false,"public":false,"fixture_grants":false,"fixture_positions":false,"fixture_fog":false,"fixture_new_actor":false,"repeated_prior_six_role_topology":false,"actual_gpu_completion":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:errors.append(label);printerr("FAIL ",label)
 return ok
func finish():
 evidence["pass"]=errors.is_empty();evidence["failures"]=errors
 print("R196_NATIVE_CURRENT_WOOL_HELMET_PROOF "+JSON.stringify(evidence))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if errors.is_empty() else 1)
func state()->Dictionary:
 var g=v.sim
 return {"people":g.people.duplicate(true),"stock":g.stock.duplicate(true),"players":g.players.duplicate(true),"sites":g.sites.duplicate(true),"blockers":g.blockers.duplicate(true),"stock_mask":g.map.stock_mask.duplicate(true),"ticks":g.ticks}
func query(actor:Node3D)->int:return v.preview_worker_tap_direct_id(v.camera.unproject_position(actor.position+Vector3.UP*.52))
func own_current(id:int,kind:String)->bool:
 if not v.sim.people.has(id) or not v.units.has(id):return false
 var a:Dictionary=v.sim.people[id]
 return a.seat==v.seat and a.kind==kind and a.hp>0. and v.visible_now(a.pos) and v.sim._visible(v.seat,a.pos) and is_instance_valid(v.units[id]) and v.units[id].is_visible_in_tree()
func worker_snapshots(h)->Dictionary:
 var rows:Dictionary={}
 for id:int in v.sim.players[v.seat].worker_ids:
  if not own_current(id,"worker"):continue
  var actor:Node3D=v.units[id]
  var b:MeshInstance3D=h._actual_body(actor)
  if b==null or b.mesh.get_surface_count()!=2 or b.skin==null or b.skin.get_bind_count()!=20:continue
  var sk:=b.get_node_or_null(b.skeleton) as Skeleton3D
  var anim:=actor.get_meta("rig_anim") as AnimationPlayer
  var sel:=actor.get_node_or_null("Selection") as MeshInstance3D
  if sk==null or anim==null or sel==null:continue
  var clips:Dictionary={}
  for clip:String in Detail.CLIPS:
   if anim.has_animation(clip):clips[clip]=anim.get_animation(clip)
  if clips.size()!=8 or h._triangles(b.mesh,0)!=5150 or h._triangles(b.mesh,1)!=264:continue
  var row={"actor":actor,"body":b,"mesh":b.mesh,"skin":b.skin,"sk":sk,"anim":anim,"sel":sel,"tools":b.get_active_material(1),"pose":b.transform,"overrides":[b.get_surface_override_material(0),b.get_surface_override_material(1)],"clips":clips,"actual_query":query(actor)}
  rows[id]=row
 return rows
func run():
 for file:String in PINS:
  if not check(FileAccess.get_sha256("res://"+file)==PINS[file],"exact R196 source "+file):finish();return
 for flag:String in FLAGS:
  if not check(flag in OS.get_cmdline_user_args(),"exact private source opt-in "+flag):finish();return
 root.size=Vector2i(960,540);await process_frame
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual native seeded four-seat opening"):finish();return
 v.set_process(false);v.refresh(0.)
 if not check(Scope.active_view(v) and v.session_seed==1 and v.seat==0,"actual current original native 4P seat0 seed1"):finish();return
 var h=v.r83_worker_detail;var p=v.r130_armored_spear
 var originals:=worker_snapshots(h)
 if not check(originals.size()>0,"actual current original worker snapshots, native 20 bind and eight source clips"):finish();return
 # Native current opening spear actor8, exact original query and rig.
 if not check(own_current(8,"spear"),"actual original own spear8 exists/current"):finish();return
 var spear:Node3D=v.units[8]
 var sr:Dictionary=p._current(v,8)
 if not check(not sr.is_empty(),"actual current original spear eligible by current native source gate"):finish();return
 var spear_old:MeshInstance3D=sr.old;var spear_mesh:Mesh=spear_old.mesh;var spear_skin:Skin=spear_old.skin;var spear_query:=query(spear)
 evidence["original"]={"workers":originals.keys(),"actual_spear":8,"native_spear_query":spear_query,"actual_native_tick":v.sim.ticks,"camera_size":v.camera.size}
 if not check(spear_query==8 and spear_skin.get_bind_count()==25,"actual original native spear query and existing 25 bind rig"):finish();return
 # Advance actual native model exactly to its normal visual admission
 # floor. Present real process frames without artificially advancing native
 # simulation between them: R195 source progression is measured separately.
 v.sim.advance_ticks(26)
 var first_helmet:Dictionary={};var first_worker:Dictionary={};var worker_id:=-1
 var action_frames:Dictionary={};var native_frame_count:=0
 var worker_read:Dictionary={};var spear_read:Dictionary={}
 for k:int in range(32):
  var stable:=state()
  await process_frame;native_frame_count+=1
  v.refresh(0.)
  if not check(state()==stable,"actual native refresh changes no authoritative gameplay state"):finish();return
  worker_read=h.receipt(v);spear_read=p.receipt(v)
  var cad:Dictionary=spear_read.r195_native_stage_cadence
  if cad.actual_distinct_process_frame_action>=0:
   action_frames[str(cad.actual_distinct_process_frame_action)]=cad.last_stage_reason
  if first_helmet.is_empty() and spear_read.native_helmet_semantic_source.actual_current_bound and spear_read.current_rows.any(func(x):return x.id==8):
   first_helmet={"tick":v.sim.ticks,"actual_distinct_process_frames":native_frame_count,"cadence":cad}
  for row:Dictionary in worker_read.current_onscreen_worker_rows:
   var id:int=row.id
   if not originals.has(id) or not own_current(id,"worker") or row.get("r193_actual_current_wool",[]).size()!=2:continue
   if query(v.units[id])!=id:continue
   if first_worker.is_empty():
    first_worker={"tick":v.sim.ticks,"actual_distinct_process_frames":native_frame_count,"id":id}
   if row.native_clip in WORK_CLIPS:worker_id=id
   elif worker_id<0:worker_id=id
  if not worker_read.error.is_empty() or not worker_read.r193_source_error.is_empty() or not spear_read.error.is_empty() or not spear_read.native_helmet_semantic_source.error.is_empty():break
  if not first_helmet.is_empty() and worker_id>=0:break
 evidence["actual_first_helmet_mount"]=first_helmet
 evidence["actual_first_worker_wool"]=first_worker
 evidence["actual_stage_action_frames"]=action_frames
 evidence["actual_worker_readback"]=worker_read
 evidence["actual_spear_readback"]=spear_read
 if not check(worker_read.error.is_empty() and worker_read.r193_source_error.is_empty() and worker_id>=0 and h.bound.has(worker_id),"actual current worker wool role mounted: "+str(worker_read.r193_source_error)):finish();return
 # The optional cadence witness must be genuine current spear at EARLIER
 # native tick<=52, not replay six-surface geometry or force source state.
 var mounted:bool=not first_helmet.is_empty() and first_helmet.tick<=52 and first_helmet.actual_distinct_process_frames>1 and p.bound.has(8) and own_current(8,"spear")
 if mounted:
  var sp:Dictionary=p.bound[8]
  mounted=sp.actor==spear and sp.old==spear_old and spear_old.mesh==spear_mesh and sp.new_body.skin==spear_skin and sp.anim==sr.anim and sp.selection==sr.selection and sp.shield==sr.shield and query(spear)==spear_query and spear_read.native_helmet_semantic_source.actual_2k_original_color_normal_rough_metal_pixels==[2048,2048,2048,2048] and spear_read.r195_native_stage_cadence.same_current_model and not spear_read.r195_native_stage_cadence.actual_gpu_completion_verified
 check(mounted,"earlier genuine current native spear helmet source bound at actual same native tick<=52; no GPU claim")
 # Natural normal work-state witness if currently still walking/idle. Do not
 # issue any work orders or change positions/fog. Max two actual native steps.
 for q:int in range(2):
  var current:Dictionary=h.receipt(v)
  var work_ids:Array=[]
  for row:Dictionary in current.current_onscreen_worker_rows:
   var id:int=row.id
   if originals.has(id) and own_current(id,"worker") and row.get("r193_actual_current_wool",[]).size()==2 and row.native_clip in WORK_CLIPS and query(v.units[id])==id:work_ids.append(id)
  if not work_ids.is_empty():worker_id=work_ids[0];break
  v.sim.advance_ticks(13)
  var stable:=state();await process_frame;v.refresh(0.)
  if not check(state()==stable,"actual work presentation refresh preserves native state"):finish();return
 if not check(own_current(worker_id,"worker") and h.bound.has(worker_id),"same actual own current worker after natural work"):finish();return
 var row:Dictionary=h.bound[worker_id];var before:Dictionary=originals[worker_id]
 var actor:Node3D=v.units[worker_id];var body:MeshInstance3D=row.body;var anim:AnimationPlayer=row.anim
 var current_wool:Array=h.r193_worker_wool.current(h,row,h._current(v,worker_id,true).height)
 if not check(current_wool.size()==2 and body==before.body and actor==before.actor and body.skin==before.skin and body.get_node_or_null(body.skeleton)==before.sk and body.transform==before.pose and actor.get_meta("rig_anim")==before.anim and actor.get_node_or_null("Selection")==before.sel and row.tools==before.tools and body.get_active_material(9)==before.tools and query(actor)==worker_id,"actual same native worker actor/rig/skin/tool material/query/selection, both new material role rows"):finish();return
 for clip:String in Detail.CLIPS:
  if not check(anim.get_animation(clip)==before.clips[clip],"actual unchanged authored native clip resource "+clip):finish();return
 var actual_body_triangles:=0
 for slot:int in 9:actual_body_triangles+=h._triangles(body.mesh,slot)
 if not check(body.mesh==h.detail_mesh and body.mesh.get_surface_count()==10 and actual_body_triangles==16816 and h._triangles(body.mesh,9)==264 and h._same_arrays(body.mesh,9,before.mesh.surface_get_arrays(1)),"actual authored high-detail body plus same exact native work tool arrays"):finish();return
 var roles:Dictionary={}
 for role:Dictionary in current_wool:roles[role.role]=role
 if not check(roles.size()==2 and roles.has("Wool_Green") and roles.has("Wool_Cream") and roles.Wool_Green.triangles==1304 and roles.Wool_Cream.triangles==4828 and roles.Wool_Cream.original_uv_degenerate_normal_gated==228,"exact original green cap and cream tunic source faces, explicit degenerate normal gate"):finish();return
 for slot:int in row.r193_cloth:
  var material:ShaderMaterial=row.r193_cloth[slot]
  if not check(body.get_active_material(slot)==material and material.shader.code.sha256_text()==PINS["frontier_r193_worker_wool.gdshader"],"actual current native wool material direct object"):finish();return
  for key:String in MAP_SHA:
   var tex:Texture2D=h.r193_worker_wool.textures.get(key)
   if not check(tex!=null and tex.get_width()==2048 and tex.get_height()==2048 and tex.resource_name.contains(MAP_SHA[key]) and tex==p.r145_woven.textures.get(key) and material.get_shader_parameter("wool_"+key)==tex,"actual same original genuine 2K shared source texture object "+key):finish();return
 evidence["actual_worker_current"]={"id":worker_id,"native_clip":str(anim.current_animation),"native_model_mode":str(v.sim.people[worker_id].mode),"actual_phase":anim.current_animation_position,"actual_direct_query":query(actor),"actual_current_height":h._current(v,worker_id,true).height,"actual_role_rows":current_wool,"same_native_skin_query_tools_clips":true,"actual_shared_source_objects":true,"actual_body_triangles":actual_body_triangles,"actual_tool_triangles":264}
 check(anim.current_animation in WORK_CLIPS,"actual naturally current native work clip, no injected gameplay command")
 var stable:=state()
 h.reset()
 check(body.mesh==before.mesh and body.skin==before.skin and body.transform==before.pose and body.get_surface_override_material(0)==before.overrides[0] and body.get_surface_override_material(1)==before.overrides[1] and body.get_active_material(1)==before.tools and state()==stable,"actual original worker fallback body/tool/skin/model restored")
 p.reset()
 check(spear_old.mesh==spear_mesh and spear_old.skin==spear_skin and spear_old.visible and state()==stable,"actual original native spear fallback restored")
 finish()
