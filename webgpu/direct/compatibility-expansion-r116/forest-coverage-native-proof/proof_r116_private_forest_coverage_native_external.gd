extends SceneTree
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const COVERAGE_PINS:Dictionary={"beech":{"changes":[[22369511,89,92],[22369435,83,92],[22369571,81,92],[22369539,61,92]],"compressed_sha":"e3fbf3b5880c1029de3518ad7d412f3a8ee096f7b1f1d3f0462eebcb936278d4","derived_sha":"4045c0d2f2643c57520f412a2826bfe38a2a0fca28b054f6ffcb0ad4178b35e6","file":"res://art/native-r96-forest/beech-leaf-rgba8-full-mips.bin","raw_bytes":22369620,"raw_sha":"293363f686fec3b36a948723cd9dbede098cfd79f3582c1fbfc15bd58e6cec66","top_rgba_sha":"66ce524b3b619dfcbf2e43c599a40a20cc35eddc2c6fa6d408234fbf2cfeec74"},"spruce":{"changes":[[22369587,70,92],[22369599,70,92]],"compressed_sha":"c36d432be380836a5e84e6e557a28d5a6e95021fbc31f1b8642a4a195880a2b1","derived_sha":"222222ac66577b13d311259abed3725daca008de9dd0be19d85cd091870f4742","file":"res://art/native-r96-forest/spruce-leaf-rgba8-full-mips.bin","raw_bytes":22369620,"raw_sha":"d3a8500e97aea0759fd5308581ee2d80627d33f020375695bcd73ad78ef35c08","top_rgba_sha":"513e146ce87c39571e0fdd2aa10c7dc83f081cfaacdb99e9dd30815c29a39761"}}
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
 e.merge({"schema":"vc-r116-private-native-forest-tiny-mip-coverage-proof/1","pass":failures.is_empty(),"failures":failures,"actual_native_method_only":true,"actual_raster":false,"physical_phone":false,"public":false})
 print("R116_NATIVE_FOREST_COVERAGE_PROOF "+JSON.stringify(e))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func _sha_bytes(bytes:PackedByteArray)->String:
 var h:=HashingContext.new()
 if h.start(HashingContext.HASH_SHA256)!=OK or h.update(bytes)!=OK:return ""
 return h.finish().hex_encode()

func _source_archive_hashes()->Dictionary:
 var hashes:Dictionary={}
 for role:String in COVERAGE_PINS:
  hashes[role]=FileAccess.get_sha256(COVERAGE_PINS[role].file)
 return hashes

# Independent native source byte audit, not GPU texture readback. The actual
# renderer helper separately verified source SHA and derivative SHA on real
# stage operations before upload; the proof matches both to actual bound
# texture objects and independently recomputes the six exact changes.
func _verify_exact_derivative_sources(environment,coverage:Dictionary)->Dictionary:
 var actual:Dictionary={}
 var verified:Dictionary=coverage.actual_verified_leaf_raw_sha_pairs
 var edits_total:=0
 if not check(coverage.private_pilot_configured and coverage.actual_current_complete_derivative_groves_bound and not coverage.claimed_all_original_mip_alpha_preserved and not coverage.actual_gpu_selected_mip_measured and not coverage.actual_raster_qualified and verified.size()==2,"actual private derived source binding, honest no all-mip/GPU/raster claim"):return actual
 for role:String in COVERAGE_PINS:
  var pin:Dictionary=COVERAGE_PINS[role]
  var observed:Dictionary=verified.get(role,{})
  if not check(observed.get("actual_original_raw_sha_verified","")==pin.raw_sha and observed.get("actual_derived_raw_sha_verified","")==pin.derived_sha and observed.get("actual_corrected_alpha_bytes",-1)==pin.changes.size(),"actual renderer stage source/derivative exact raw hash pair "+role):return actual
  var encoded:=FileAccess.get_file_as_bytes(pin.file)
  var compressed_hash:=_sha_bytes(encoded)
  if not check(compressed_hash==pin.compressed_sha,"actual original archived encoded source SHA "+role):return actual
  var raw:=encoded.decompress(int(pin.raw_bytes),FileAccess.COMPRESSION_ZSTD)
  encoded.clear()
  var source_hash:=_sha_bytes(raw)
  var top_before:=_sha_bytes(raw.slice(0,16777216))
  if not check(raw.size()==pin.raw_bytes and source_hash==pin.raw_sha and top_before==pin.top_rgba_sha,"actual archived decoded source and original 2048x2048 full RGBA top mip SHA "+role):return actual
  var changes:Array=[]
  var unique:Dictionary={}
  for edit:Array in pin.changes:
   var at:int=edit[0];var prior:int=edit[1];var next:int=edit[2]
   # 2048..16 full levels occupy bytes [0,22369280); only width8/4
   # alpha positions are legal, never top RGB/alpha, zero or 2/1 mip.
   if not check(at>=22369280 and at<22369600 and posmod(at,4)==3 and at<raw.size() and not unique.has(at) and prior>0 and prior<92 and next==92 and raw[at]==prior,"actual exact nonzero subthreshold original tiny-mip alpha offset "+role):return actual
   unique[at]=true;raw[at]=next;changes.append({"offset":at,"actual_prior_alpha":prior,"actual_derived_alpha":raw[at]})
  var derived_hash:=_sha_bytes(raw)
  var top_after:=_sha_bytes(raw.slice(0,16777216))
  if not check(derived_hash==pin.derived_sha and derived_hash!=source_hash and top_after==top_before,"actual exact recomputed derivative SHA and unchanged full top RGBA "+role):return actual
  var tex:Texture2D=environment.leaf_textures.get(role)
  if not check(tex!=null and tex.get_width()==2048 and tex.get_height()==2048,"actual bound full resolution leaf texture object "+role):return actual
  # Runtime's verified byte SHA pair ties this real object to the independent
  # exact recomputation. No ImageTexture.get_image GPU readback in headless.
  actual[role]={"actual_original_compressed_sha":compressed_hash,"actual_original_raw_sha":source_hash,"actual_original_top_rgba_sha":top_before,"actual_recomputed_top_rgba_sha":top_after,"actual_recomputed_derivative_sha":derived_hash,"actual_runtime_verified_pair":observed,"actual_unique_changed_alpha_offsets":changes,"actual_bound_leaf_texture_object":str(tex.get_instance_id()),"actual_bound_leaf_pixels":[tex.get_width(),tex.get_height()],"actual_gpu_texture_readback":false}
  edits_total+=changes.size();raw.clear()
 check(edits_total==6,"actual independently recomputed six exact source-supported alpha changes only")
 e["actual_total_verified_nonzero_alpha_edits"]=edits_total
 return actual

func run():
 var bind_only:=false # exact current R112/R113 authorized B shader, not A probe
 e["proof_scope"]="original current paver and castle context, private tiny-mip derivative exact native method"
 var archived_before:=_source_archive_hashes()
 e["actual_archived_leaf_sha_before"]=archived_before
 for role:String in COVERAGE_PINS:
  if not check(archived_before.get(role,"")==COVERAGE_PINS[role].compressed_sha,"actual exact archived original before scene "+role):finish();return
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
  check(not grove.source_color_grade_alpha_preserved and grove.actual_top_source_alpha_preserved and grove.actual_tiny_mip_coverage_derivative_bound and grove.actual_native_grove_aabb.size()==6 and grove.actual_native_fitted_source_height>=1.5 and grove.actual_native_fitted_source_height<=3.3 and grove.actual_native_grove_variant_rotation_key>=0 and grove.actual_native_grove_variant_rotation_key<=3 and grove.actual_native_projected_height_logical_px>=38.,"actual current derived grove with real bounded geometry/rotation/projection evidence")
 ids.sort();check(ids==[1,4],"actual current two own groves 1/4")
 if not check(env.authored_forest_profile=="vc-r114-native-tiny-mip-coverage-derivative-private/1","actual exact private derivative profile, no normal public admission"):finish();return
 # Directly confirm leaf and bark roles on actual current mounted mesh surfaces,
 # not just claimed counts. Material objects use the helper's real source textures.
 var leaf_ids:Dictionary={};var actual_surface_rows:Array=[]
 for stock_id:int in ids:
  var installed:Dictionary=environment.installed[stock_id]
  var mesh:Mesh=installed.mesh
  for slot:int in mesh.get_surface_count():
   var mat:=mesh.surface_get_material(slot) as StandardMaterial3D
   var role:="";var band:=""
   if mat!=null:
    for species_name:String in ["beech","spruce"]:
     if mat.albedo_texture==environment.leaf_textures.get(species_name):role=species_name;band="leaf"
     if mat.albedo_texture==environment.bark_textures.get(species_name):role=species_name;band="bark"
   if not check(not role.is_empty() and not band.is_empty(),"actual mounted authored surface texture role identity"):finish();return
   if band=="leaf":
    if not check(mat.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR and absf(mat.alpha_scissor_threshold-.36)<.0001,"actual unchanged authored leaf scissor cutoff"):finish();return
    leaf_ids[role]=str(mat.albedo_texture.get_instance_id())
   else:check(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"actual unchanged opaque bark role")
   actual_surface_rows.append({"stock":stock_id,"slot":slot,"role":role,"band":band,"actual_texture_object":str(mat.albedo_texture.get_instance_id()),"actual_pixels":[mat.albedo_texture.get_width(),mat.albedo_texture.get_height()]})
 e["actual_current_surface_source_texture_roles"]=actual_surface_rows
 var exact_sources:=_verify_exact_derivative_sources(environment,env.forest_tiny_mip_coverage_derivative)
 e["actual_exact_source_derivative_recomputation"]=exact_sources
 if not check(exact_sources.size()==2 and leaf_ids.size()==2,"actual both derivative source-role objects independently verified"):finish();return
 for role:String in leaf_ids:
  check(leaf_ids[role]==exact_sources[role].actual_bound_leaf_texture_object,"actual current mounted texture identity matches exact derivative helper object "+role)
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
 check(operations.get("spruce_leaf:coverage_sha",0)==1 and operations.get("beech_leaf:coverage_sha",0)==1 and operations.get("spruce_bark:coverage_sha",0)==0 and operations.get("beech_bark:coverage_sha",0)==0,"actual one derivative SHA stage per leaf, no bark edit")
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
 var archived_after:=_source_archive_hashes()
 e["actual_archived_leaf_sha_after"]=archived_after
 check(archived_after==archived_before,"actual archived original source files unchanged after derivative and current mount")
 e["actual_camera_logical_reference"]=[v.get_viewport().get_visible_rect().size.x,v.get_viewport().get_visible_rect().size.y]
 e["actual_camera_orthographic_size"]=v.camera.size
 e["actual_gpu_mip_choice_measured"]=false;e["actual_gpu_texture_readback"]=false
 finish()
