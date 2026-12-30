extends SceneTree
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const PIN={"diff":"cb290db525b86cb9ce398fc42b5547ee79943b68fa2e35c9cf2c4ad3abd3f3bc","normal":"f4a33714608a5ebf0895084a3821d64619f3e565f8840716177cd5be9655f50b","arm":"933b01765a5eb4851ce00eec7d657e005a89a0e5d45ab562cac999f36b16875a"}
const UNIFORM={"diff":"town_pavers","normal":"town_pavers_normal","arm":"town_pavers_arm"}
const SHADER_A="e7601c459af25c83cb813ef71f360ab641a4db5c18aef99c504bb8e97407f09d"
const SHADER_B="d7de2efd0233b43754741c7c28cde36613cac5831e4e9b6caaef9e65d91416e0"
var v
var failures:Array[String]=[]
var e:Dictionary={}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func default_false(raw:Variant)->bool:
 return raw==null or (typeof(raw)==TYPE_BOOL and raw==false)
func same_variant_value(a:Variant,b:Variant)->bool:
 return typeof(a)==typeof(b) and a==b
func state()->Dictionary:
 return {"people":v.sim.people.duplicate(true),"stock":v.sim.stock.duplicate(true),"stock_mask":v.sim.map.stock_mask.duplicate(true),"sites":v.sim.sites.duplicate(true),"bank":v.sim.bank(v.seat).duplicate(),"cells":v.sim.civic_keep_footprint(v.seat).duplicate(),"tick":v.sim.ticks,"actual_model_instance":str(v.sim.get_instance_id()),"native_sight":v.sight_now.duplicate()}
func finish():
 if is_instance_valid(v) and Scope.active_view(v):
  e["final_helper"]=v.r106_cobblestone.receipt(v)
 e.merge({"schema":"vc-r113-staged-native-cobble-forest-proof/1","pass":failures.is_empty(),"failures":failures,"actual_native_method_only":true,"actual_raster":false,"physical_phone":false,"public":false})
 print("R113_NATIVE_COBBLE_FOREST_PROOF "+JSON.stringify(e))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func run():
 var bind_only:=false # exact current R112/R113 authorized B shader, not A probe
 e["proof_scope"]="A binding only" if bind_only else "A plus B authorized shader enabled"
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual native 4P opening"):finish();return
 v.set_process(false)
 if not check(Scope.active_view(v) and v.r53_refresh_actual_landscape(),"actual native district mount"):finish();return
 var prior_photo:Dictionary={}
 for stock_id:int in [1,4]:
  var pieces:Array=v.resource_views.get(stock_id,[])
  if not check(pieces.size()==1 and pieces[0] is MeshInstance3D,"actual initial current photo stock node "+str(stock_id)):finish();return
  var piece:MeshInstance3D=pieces[0]
  if not check(piece.has_meta("belt_photo_mesh") and piece.mesh==piece.get_meta("belt_photo_mesh"),"actual initial prior native photo mesh "+str(stock_id)):finish();return
  prior_photo[stock_id]={"piece":piece,"mesh":piece.mesh}
 var initial:Dictionary=v.r89_courtyard._ground(v,true)
 if not check(not initial.is_empty(),"actual existing legal current foreground"):finish();return
 var m:ShaderMaterial=initial.material
 var id:=m.get_instance_id()
 var orig:Variant=m.get_shader_parameter("town_pavers")
 var n:Variant=m.get_shader_parameter("town_pavers_normal")
 var a:Variant=m.get_shader_parameter("town_pavers_arm")
 var prior_flag:Variant=null
 if not bind_only:prior_flag=m.get_shader_parameter("r109_cobble_full_pbr")
 var actual_shader:String=m.shader.code.sha256_text()
 var prior_town:Variant=m.get_shader_parameter("realm_town_court")
 e["prior_observed"]={"diff_path":orig.resource_path if orig is Texture2D else "","diff_pixels":orig.get_width() if orig is Texture2D else 0,"normal_null":n==null,"arm_null":a==null,"base_paid":v.terrain_art.paid_court_enabled,"base_town_court":v.terrain_art.town_court_ground_enabled,"base_normal_null":v.terrain_art.town_pavers_normal==null,"base_arm_null":v.terrain_art.town_pavers_arm==null,"actual_shader_sha256":actual_shader,"previous_pbr_flag":prior_flag,"previous_pbr_flag_type":typeof(prior_flag),"previous_town_court_flag":prior_town,"previous_town_court_flag_type":typeof(prior_town)}
 # Emit literal initial evidence before any fixture gate or subsequent
 # frame refresh; the native log survives an unexpected later stop.
 print("R111_NATIVE_COBBLE_PRIOR_OBSERVED "+JSON.stringify(e.prior_observed))
 if not check(orig is Texture2D and orig.get_width()==512 and orig.resource_path=="res://art/strongholds/forecourt/court_diff_512.res" and orig==v.terrain_art.town_pavers and n==null and a==null and v.terrain_art.paid_court_enabled and not v.terrain_art.town_court_ground_enabled and v.terrain_art.town_pavers_normal==null and v.terrain_art.town_pavers_arm==null,"exact prior paid-only diffuse512 and genuinely null auxiliaries"):finish();return
 if not check(actual_shader==(SHADER_A if bind_only else SHADER_B) and default_false(prior_town) and (bind_only or default_false(prior_flag)),"exact selected shader, prior town/PBR unset default false or explicit false"):finish();return
 v.sim.advance_ticks(4)
 v.refresh_sight() # ordinary native visibility sync after actual ticks, before invariance snapshot
 var stable:=state()
 var cobble=v.r106_cobblestone
 for i:int in range(12):
  await process_frame
  v.refresh(0.)
  if not check(state()==stable,"native model unchanged during real presentation refresh"):finish();return
  if cobble.attempted:break
 var r:Dictionary=cobble.receipt(v);e["actual_bound_before_reset"]=r
 if not check(r.actual_bound and r.same_material_shader_and_legal_masks and r.actual_aux_bound,"actual scoped three matching source texture bindings: "+str(r.reason)):finish();return
 if not check(r.actual_prior_route.exact_paid_only and r.actual_prior_uniforms.diff.verified_original_512 and r.actual_prior_uniforms.normal.verified_exact_paid_only_missing_aux and r.actual_prior_uniforms.arm.verified_exact_paid_only_missing_aux,"actual prior route and missing aux witnessed via helper"):finish();return
 for role:String in UNIFORM:
  var tex:=m.get_shader_parameter(UNIFORM[role]) as Texture2D
  check(tex!=null and tex==cobble.textures.get(role) and tex.get_width()==2048 and tex.get_height()==2048 and tex.resource_name.contains(PIN[role]),"actual current 2K source identity "+role)
 check(m.get_instance_id()==id and m.shader.code.sha256_text()==actual_shader,"same actual current material and exact shader")
 if bind_only:
  check(not r.actual_paid_only_aux_shader_sampling,"A does not falsely claim active shader sampling")
 else:
  check(r.actual_authorized_aux_shader_enabled and m.get_shader_parameter("r109_cobble_full_pbr")==true and r.shader_source_sha256==SHADER_B,"B authorized paid/timber source aux shading enabled; raster unverified")
 var court:Dictionary=v.r89_courtyard.receipt(v,true);e["actual_court"]=court
 check(court.actual_current_retired_paving.any(func(x):return x.seat==0 and x.actual_existing_gate_stone_pixels==2048 and x.actual_occupied_cells==81 and x.actual_original_query_body_retained),"actual legal original courtyard remains 81 cells with upgraded 2K source")
 # Existing paver binding proof is complete. The staged forest now requires
 # actual process frames and normal native tick progression, not repeated
 # same-tick artificial callbacks. No owner input, no fabricated readiness.
 var environment=v.r82_environment
 var actual_pass_frames:=0
 var trace_complete:=false
 var actual_mount_counts:Array[int]=[]
 var previous_count:=0
 var first_tick:int=v.sim.ticks
 for frame_index:int in range(96):
  await process_frame
  # The fixture keeps v._process disabled (same R111 method proof). Advance
  # one actual native sim tick, then capture stable state BEFORE presentation.
  # Only per-refresh invariance is claimed, not no natural tick changes.
  v.sim.advance_ticks(1)
  v.refresh_sight() # actual native source-driven fog update, not forest intervention
  var before:=state()
  v.refresh(0.)
  if not check(state()==before,"actual model/stock/bank/cells/fog unchanged by staged presentation at tick "+str(v.sim.ticks)):finish();return
  actual_pass_frames+=1
  var live:Dictionary=v.r82_native_environment_receipt()
  var mounted:int=live.actual_active_grove_count
  if not check(mounted<=2 and mounted>=previous_count and mounted<=previous_count+1,"no multi-grove same-frame or missing current complete mount"):finish();return
  actual_mount_counts.append(mounted);previous_count=mounted
  for stock_id:int in [1,4]:
   var piece:MeshInstance3D=prior_photo[stock_id].piece
   if not check(is_instance_valid(piece),"original actual mesh node retained "+str(stock_id)):finish();return
   if not environment.installed.has(stock_id):
    if not check(piece.get_meta("belt_photo_mesh")==prior_photo[stock_id].mesh and piece.mesh==prior_photo[stock_id].mesh,"unmounted current stock retains actual original native photo "+str(stock_id)):finish();return
   else:
    var installed:Dictionary=environment.installed[stock_id]
    if not check(installed.piece==piece and installed.prior_photo==prior_photo[stock_id].mesh and installed.mesh==piece.mesh and piece.mesh==piece.get_meta("belt_photo_mesh") and piece.mesh.get_surface_count()==6,"only complete actual authored grove installed on original node "+str(stock_id)):finish();return
    var pile:Dictionary=v.sim.stock[stock_id]
    if not check(pile.owner==v.seat and pile.left>0 and v.sim.map.stock_mask.has(pile.pos) and v.sim.map.stock_mask[pile.pos].all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c)) and environment._within_stock(v,pile,piece.mesh) and environment._canopy_resolvable(v,pile,piece.mesh),"actual full native current own visible stock mask and installed geometry "+str(stock_id)):finish();return
  if mounted==2:trace_complete=true;break
 var env:Dictionary=v.r82_native_environment_receipt();e["actual_environment"]=env
 e["actual_forest_refresh_frames"]=actual_pass_frames
 e["actual_native_tick_before_staging"]=first_tick;e["actual_native_tick_after_staging"]=v.sim.ticks
 e["actual_mount_counts"]=actual_mount_counts;e["actual_presentation_state_unchanged_each_refresh"]=true
 if not check(trace_complete and env.actual_active_grove_count==2 and env.forest_staged_work.phase=="ready","actual complete authored staged forest within bounded96 process frames"):finish();return
 check(env.actual_normal_maps_bound and env.ground_boundary_profile=="vc-r101-continuous-broad-legal-decor/1","actual existing normal and continuous ground retained")
 check(not env.native_authored_forest_admitted and env.native_authored_forest_pilot_enabled and env.actual_leaf_mip_textures_bound and env.actual_hd_bark_mip_textures_bound and env.actual_leaf_source_dimensions=={"spruce":2048,"beech":2048} and env.actual_bark_source_dimensions=={"spruce":[512,2048],"beech":[1024,2048]},"actual private full exact foliage/bark textures, no public forest claim")
 var ids:Array=[]
 for grove:Dictionary in env.actual_current_groves:
  ids.append(grove.id)
  check(grove.triangles==37114 and grove.surface_count==6 and grove.trees==5 and grove.species==["beech","beech","beech","beech","spruce"] and grove.actual_2k_surface_texture_groups=={"leaf_groups":{"beech":2,"spruce":1},"bark_groups":{"beech":1,"spruce":2},"actual_all_bound":true},"actual exact complete 37114-triangle six-surface source groups")
 ids.sort();check(ids==[1,4],"actual current two own groves 1/4")
 var frames:Dictionary={};var operations:Dictionary={};var last_frame:int=-1;var mount_frames:Array=[]
 var trace:Array=env.forest_staged_work.actual_trace
 for row:Dictionary in trace:
  var frame:int=row.actual_native_process_frame
  check(row.completed and row.actual_duration_usec>=0 and frame>last_frame and not frames.has(frame),"actual distinct successful stage operation per process frame")
  frames[frame]=true;last_frame=frame;operations[row.operation]=int(operations.get(row.operation,0))+1
  if row.operation=="grove_atomic_full_mount":mount_frames.append(frame)
 for key:String in ["spruce_leaf","spruce_bark","beech_leaf","beech_bark"]:
  for step:String in ["compressed","decompress","raw_sha","upload"]:
   check(operations.get(key+":"+step,0)==1,"actual one verified exact source step "+key+":"+step)
 check(operations.get("species_spruce",0)==1 and operations.get("species_beech",0)==1,"actual both source imports one stage each")
 check(mount_frames.size()==2 and mount_frames[0]<mount_frames[1] and operations.get("grove_verify_complete",0)>=1,"actual complete distinct mounts after mesh verification")
 e["actual_stage_operations"]=operations;e["actual_unique_work_frames"]=frames.size();e["actual_atomic_mount_frames"]=mount_frames
 var keep:Dictionary=v.r78_detailed_keep_receipt();e["actual_keep"]=keep
 check(keep.actual_visible_detail and keep.original_visible_query_body_retained and keep.source_triangles==15600 and keep.old_query_triangles==8570 and keep.actual_curtain_masonry.size()==2,"actual current mature castle, original native query and both curtain roles")
 for wall:Dictionary in keep.actual_curtain_masonry:check([wall.diffuse_pixels,wall.normal_pixels,wall.arm_pixels]==[2048,1024,1024],"actual high resolution curtain source")
 var arch:Dictionary=v.r82_native_architecture.receipt(v);e["actual_architecture"]=arch
 check(arch.current_onscreen_castle_roles.size()==3 and arch.current_onscreen_castle_roles.all(func(row):return row.diffuse_pixels==2048 and row.normal_pixels==1024 and row.arm_pixels==1024),"actual current authored castle HD roles")
 var lead:Dictionary=v.r95_lead_roof.receipt(v);e["actual_lead_roof"]=lead
 check(lead.actual_bound and lead.actual_diffuse_normal_arm_dims==[2048,256,256],"actual available lead source and honest auxiliary resolution")
 var civic:Dictionary=v.r102_private_civic.receipt(v);check(not civic.actual_view_active and not civic.normal_match_replacement_allowed,"previous weak civic variant remains disabled")
 # Re-snapshot before paver reset because native ticks legitimately advanced.
 stable=state()
 # Exercise genuine presentation reset; restore exact null originals,
 # never inject replacements and never alter model state.
 cobble.reset()
 check(m.get_shader_parameter("town_pavers")==orig and m.get_shader_parameter("town_pavers_normal")==n and m.get_shader_parameter("town_pavers_arm")==a,"actual reset exact previous diffuse reference and null aux")
 if not bind_only:
  var restored:Variant=m.get_shader_parameter("r109_cobble_full_pbr")
  e["restored_pbr_flag"]={"value":restored,"type":typeof(restored)}
  check(same_variant_value(restored,prior_flag),"actual reset exact prior PBR flag type and value")
 check(same_variant_value(m.get_shader_parameter("realm_town_court"),prior_town),"actual town flag unchanged exact type and value")
 check(state()==stable and not v.r89_courtyard._ground(v,true).is_empty(),"actual reset retains exact model and authorized foreground")
 e["actual_reset_complete"]=failures.is_empty()
 finish()
