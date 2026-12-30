from pathlib import Path
import hashlib,json
D=Path(__file__).parent;R=Path('/workspace/scratch/539b1a9434de');P=R/'vc-r111-prep/cobblestone-null-default/proof_r111_native_cobble_paid.gd';F=D/'proof_r113_staged_forest_native_external.final.gd'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P)=='8fbe25b3f37f076ab2d2547579f1a89ce4cb9e056994a66d01075c480e91baf1' and sha(D/'source-receipt-final.json')=='c40aefdd7e270418df1790b08b2a3c20f54d2df8b4868f25baafa8b66e8b908a'
s=P.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,a[:120];s=s.replace(a,b,1)
rep('"tick":v.sim.ticks}','"tick":v.sim.ticks,"actual_model_instance":str(v.sim.get_instance_id()),"native_sight":v.sight_now.duplicate()}')
rep('"schema":"vc-r111-native-cobble-paid-route-proof/1"','"schema":"vc-r113-staged-native-cobble-forest-proof/1"')
rep('print("R111_NATIVE_COBBLE_PAID_PROOF "+JSON.stringify(e))','print("R113_NATIVE_COBBLE_FOREST_PROOF "+JSON.stringify(e))')
rep(' v.sim.advance_ticks(4)\n var stable:=state()',' v.sim.advance_ticks(4)\n v.refresh_sight() # ordinary native visibility sync after actual ticks, before invariance snapshot\n var stable:=state()')
rep(' var bind_only:= "--paver-bind-only" in OS.get_cmdline_user_args()',' var bind_only:=false # exact current R112/R113 authorized B shader, not A probe')
# At initial tick before presentation stages record exact current native source photo nodes.
rep(' var initial:Dictionary=v.r89_courtyard._ground(v,true)',''' var prior_photo:Dictionary={}
 for stock_id:int in [1,4]:
  var pieces:Array=v.resource_views.get(stock_id,[])
  if not check(pieces.size()==1 and pieces[0] is MeshInstance3D,"actual initial current photo stock node "+str(stock_id)):finish();return
  var piece:MeshInstance3D=pieces[0]
  if not check(piece.has_meta("belt_photo_mesh") and piece.mesh==piece.get_meta("belt_photo_mesh"),"actual initial prior native photo mesh "+str(stock_id)):finish();return
  prior_photo[stock_id]={"piece":piece,"mesh":piece.mesh}
 var initial:Dictionary=v.r89_courtyard._ground(v,true)''')
rep(''' var env:Dictionary=v.r82_native_environment_receipt();e["actual_environment"]=env
 check(env.actual_normal_maps_bound and env.ground_boundary_profile=="vc-r101-continuous-broad-legal-decor/1","actual existing normal and continuous ground retained")
 # Exercise genuine presentation reset; restore exact null originals,''',''' # Existing paver binding proof is complete. The staged forest now requires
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
 # Exercise genuine presentation reset; restore exact null originals,''')
assert not F.exists();F.write_text(s)
q={'schema':'vc-r113-external-staged-native-forest-proof-source/1','base_r111_paver_fixture_sha256':sha(P),'r113_helper_source_receipt_sha256':sha(D/'source-receipt-final.json'),'new_external_fixture_sha256':sha(F),'bounded_actual_process_frames':96,'native_ticks_progress':True,'presentation_state_unchanged_per_refresh_checked':True,'actual_native_4_6_3_required':True,'actual_run':False,'actual_raster':False,'public':False}
(D/'fixture-source-receipt-final.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(sha(F),sha(D/'fixture-source-receipt-final.json'))
