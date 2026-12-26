extends SceneTree
## Actual R190 official PCK, one private optional bridge source overlay, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const Layout=preload("res://frontier_map_layout.gd")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
const Twin=preload("res://frontier_r272_typed_twin.gd")
var twin=Twin.new()
const SceneRef=preload("res://frontier_r270_reference_authorized_scene.gd")
const Context=preload("res://frontier_r272_cpu_context_subset.gd")
var geometry_ref=SceneRef.new()
var context=Context.new()
var failures:Array=[]
var checks:=0
var h
var v
var lineage:int=0
var trace:Array=[]
var result:Dictionary={}
var arm:String=""
var rid:int=0
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("R185_NATIVE ", "PASS " if ok else "HOLD ",msg)
 if not ok:failures.append(msg)
 return ok
func frames(n:int=4):
 for i:int in n:await process_frame
func wait_for(p:Callable,n:int=1200)->bool:
 for i:int in n:
  if p.call():return true
  await process_frame
 return false
func raw(name_:String)->bool:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled,"actual raw enabled "+name_):return false
 var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=r.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 await frames()
 return true
func enter()->bool:
 await frames(6)
 if not is_instance_valid(v.find_child("CompactV5Selector",true,false)):
  if not await raw("TitleCompactV5"):return false
 var id:int=v.get_instance_id()
 if not await raw("CompactV5CivicProduct"):return false
 if not ck(await wait_for(func():return OldRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Civic title"):return false
 v=h.match_view;await frames(7);id=v.get_instance_id()
 if not await raw("OpenCrossroads"):return false
 if not ck(await wait_for(func():return NewRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Crossroads title"):return false
 v=h.match_view;await frames(7)
 return ck(v.title_active and NewRoute.ordinary_active_for(v) and not OldRoute.ordinary_active(),"exact intended title authority")
func ready()->bool:
 return not v.title_active and not v.transition_pending and not v.opening_frame_pending and not v.pocket_busy and v.hero_route_pending.is_empty() and v._lab_scope()
func files()->Dictionary:
 var a:Dictionary={}
 var d:=DirAccess.open("user://")
 if d==null:return {"PROFILE_UNREADABLE":true}
 for f:String in d.get_files():
  if f.ends_with(".json") or f.ends_with(".tmp"):a[f]=FileAccess.get_sha256("user://"+f)
 return a
func finish():
 var payload:Dictionary={"schema":"vc-r272m-actual-typed-satellite-preview-paid-v1","arm":arm,"checks":checks,"failures":failures,"lineage":lineage,"native_only":true,"webgpu_rendered":false,"actual_paid":result.get("actual_paid",false),"actual_readonly_preview":result.get("actual_readonly_preview",false),"public":false,"result":result,"trace":trace}
 var f:=FileAccess.open(OS.get_environment("VC_R185_RECEIPT"),FileAccess.WRITE)
 if f!=null:f.store_string(JSON.stringify(payload));f.close()
 else:failures.append("actual receipt write failed")
 print("R198_NATIVE_RESULT ",JSON.stringify(payload));quit(0 if failures.is_empty() else 1)
func xy(p:Vector2)->Array:return [p.x,p.y]
func bank()->Array:return v.sim.bank(0).duplicate()
func request(b,typ:String,extra:Dictionary={},explicit_id:int=-1)->Dictionary:
 if explicit_id<0:rid+=1
 var id:int=rid if explicit_id<0 else explicit_id
 var q:Dictionary={"schema":Bridge.PROTOCOL,"type":typ,"session":b.session(),"request_id":id}
 q.merge(extra,true)
 var before:Array=bank();var tick:int=v.sim.ticks;var sites:int=v.sim.sites.size()
 var r:Dictionary=b.dispatch(JSON.stringify(q))
 trace.append({"type":typ,"request":q,"accepted":r.get("accepted",false),"reason":r.get("reason",""),"tick_before":tick,"tick_after":v.sim.ticks,"bank_before":before,"bank_after":bank(),"site_count_before":sites,"site_count_after":v.sim.sites.size(),"pending":v.pending,"selected":v.picked_units().duplicate()})
 ck(v.sim.ticks==tick,"routed actual command did not advance native tick")
 return r
func rows(s:Dictionary,action:String)->Array:
 return s.hud.commands.filter(func(c):return c.action==action and c.method=="grand_slot")
func capture(b,path:String)->bool:
 var s:Dictionary=b.snapshot()
 var f:=FileAccess.open(OS.get_environment("VC_R198_OUT").path_join(path),FileAccess.WRITE)
 if f==null:return ck(false,"actual snapshot write "+path)
 f.store_string(JSON.stringify(s));f.close();return true
func normalized(s:Dictionary)->Dictionary:
 var x:Dictionary=s.duplicate(true);x.erase("sequence")
 for a:Dictionary in x.actors:
  if a.has("visual"):a.visual.erase("phase")
 for row:Dictionary in x.hud.commands:row.erase("token")
 for row:Dictionary in x.hud.lifecycle_commands:row.erase("token")
 x.hud.commands.sort_custom(func(a,b):return JSON.stringify(a)<JSON.stringify(b))
 x.hud.lifecycle_commands.sort_custom(func(a,b):return JSON.stringify(a)<JSON.stringify(b))
 return x
func actual_house_button()->Button:
 var node:=v.find_child("GrandAction0",true,false) as Button
 if node==null or not node.is_visible_in_tree() or node.disabled:return null
 var controls:Variant=v.get("grand_controls")
 if not is_instance_valid(controls) or not is_same(controls.buttons[0],node) or controls.actions[0]!="grand_house" or not controls._actions_open():return null
 return node
func select_worker(b)->int:
 var g=v.sim
 var ids:Array=g.players[0].worker_ids.duplicate();ids.sort()
 for id:int in ids:
  var a:Dictionary=g.people[id]
  if a.hp<=0. or not v.visible_now(a.pos) or not g._visible(0,a.pos) or not v.units.has(id):continue
  var p:Vector2=v.camera.unproject_position(v.units[id].global_position+Vector3.UP*.52)
  if not b._world_point(v,p):continue
  var r:Dictionary=request(b,"world_tap_px",{"at":xy(p)})
  if r.accepted and v.picked_units()==[id]:return id
 return -1

func model_guard()->String:
 var g=v.sim
 return Marshalls.raw_to_base64(var_to_bytes({"tick":g.ticks,"people":g.people,"sites":g.sites,"stock":g.stock,"players":g.players,"blockers":g.blockers,"bfs_epoch":g._bfs_epoch,"bfs_seen":g._bfs_seen,"bfs_target":g._bfs_target,"bfs_parent":g._bfs_parent,"files":files()})).sha256_text()

func actual_ordinary_tick_scope()->bool:
 return not v.orientation_suspended and not v.title_active and not v.match_paused and v.debrief==null and not v.match_menu_open() and not v.compact_v9_slot_active() and not v.compact_v8_slot_active() and not v.compact_v7_slot_active() and not v.compact_v6_slot_active()
func open_real_ordinary(label:String)->bool:
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter() or not await raw("NewPockets4") or not await raw("CrossroadsNewTimber") or not ck(await wait_for(ready),"actual ordinary Timber4 ready "+label):return false
 v.set_process(false)
 if not ck(not OS.has_feature("web") and v._web_render_bridge==null and v.camera.cull_mask==1048575 and v.sim.ticks in [0,1],"actual default native optout and frozen opening "+label):return false
 var before:int=v.sim.ticks
 if v.sim.ticks==0:v.advance_one()
 v.refresh(0.)
 if not ck(v.sim.ticks==1 and Versions.version(v.bots)==3 and Versions.controller(v.sim,v.bots) and actual_ordinary_tick_scope(),"actual original ordinary tick1 model/AI scope "+label):return false
 if not result.has("actual_two_openings"):result.actual_two_openings=[]
 result.actual_two_openings.append({"label":label,"initial_tick_before_manual":before,"tick":v.sim.ticks,"actual_model_id":str(v.sim.get_instance_id()),"actual_bot_id":str(v.bots.get_instance_id()),"actual_view_id":str(v.get_instance_id()),"actual_native_optout":true})
 return true
func run():
 arm=OS.get_environment("VC_R198_ARM");lineage=3
 if arm!="new" or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:Dictionary=files()
 if not ck(initial.is_empty(),"actual fresh isolated storage"):finish();return
 if not await open_real_ordinary("detached_cpu_model_source"):finish();return
 # Keep only model+AI references. Explicit private fixture teardown is not
 # a claimed actual user Return/Save; first world/renderer must be freed.
 var candidate=v.sim;var candidate_bot=v.bots
 var candidate_id:int=v.get_instance_id();var world_id:int=v.world.get_instance_id()
 var first_guard:=model_guard()
 var first_scratch:Dictionary=Twin.scratch(candidate)
 var first_canonical:Dictionary=Twin.canonical(candidate,candidate_bot)
 var first_payload:Dictionary=Twin.detached_payload(candidate,candidate_bot)
 if not ck(not first_canonical.is_empty() and not first_payload.is_empty() and first_guard==model_guard(),"actual first ordinary fresh canonical capture read-only"):finish();return
 root.remove_child(h);h.queue_free();h=null;v=null
 await frames(8)
 if not ck(not is_instance_id_valid(candidate_id) and not is_instance_id_valid(world_id) and is_instance_valid(candidate) and is_instance_valid(candidate_bot),"actual first native view/world destroyed, independent model and AI retained"):finish();return
 var after_teardown:Dictionary=Twin.canonical(candidate,candidate_bot)
 var after_payload:Dictionary=Twin.detached_payload(candidate,candidate_bot)
 var scratch_exact:bool=Twin.scratch(candidate)==first_scratch
 var storage_exact:bool=files()==initial
 var original_composite:bool=after_teardown==first_canonical and scratch_exact and storage_exact
 var native_route:bool=NewRoute.ordinary_active()
 var controller:bool=Versions.controller(candidate,candidate_bot)
 var payload_exact:bool=not after_payload.is_empty() and after_payload==first_payload
 result["actual_detached_route_diagnostic"]={"original_composite_exact":original_composite,"native_route_active":native_route,"controller_scope":controller,"canonical_available":not after_teardown.is_empty(),"raw_original_model_ai_payload_exact":payload_exact,"scratch_exact":scratch_exact,"storage_exact":storage_exact,"before_model_sha256":first_payload.model_text.sha256_text(),"after_model_sha256":str(after_payload.get("model_text","")).sha256_text(),"before_ai_sha256":first_payload.ai_text.sha256_text(),"after_ai_sha256":str(after_payload.get("ai_text","")).sha256_text()}
 # Require actual original HOLD reproduction and exact read-only original
 # payload. The ordinary route must stay inactive; no scope override.
 if not ck(not original_composite and not native_route and not controller and after_teardown.is_empty() and payload_exact and scratch_exact and storage_exact,"actual inactive-route canonical guard reproduced; raw model+AI payload and scratch storage exact"):finish();return
 if not await open_real_ordinary("native_reference"):finish();return
 if not ck(NewRoute.ordinary_active() and Versions.controller(candidate,candidate_bot) and Twin.canonical(candidate,candidate_bot)==first_canonical and Twin.scratch(candidate)==first_scratch,"actual second ordinary route restores canonical availability, first actual canonical and scratch unchanged"):finish();return
 var before:=model_guard()
 var adopted:bool=twin.adopt_fresh(candidate,candidate_bot,v.sim,v.bots)
 result["actual_initial_twin"]=twin.initial_record;result["actual_twin_creation_failure"]=twin.failure
 if not ck(model_guard()==before and files()==initial and Twin.canonical(candidate,candidate_bot)==first_canonical and Twin.scratch(candidate)==first_scratch,"actual independent second opening comparison does not mutate either model or storage"):finish();return
 if not ck(adopted and twin.initial_record.get("canonical_exact",false) and twin.initial_record.get("scratch_exact",false),"actual two independent ordinary fresh worlds exact canonical and scratch"):finish();return
 # Genuine independently fresh baseline admitted. Candidate CPU scene
 # owns detached actual model, local-only source geometry from reference.
 if not ck(geometry_ref.open(v,root,twin.model) and not is_same(geometry_ref.view.sim,v.sim),"actual CPU scene uses detached independent model, not shared native authority"):finish();return
 var g0:=model_guard()
 var opening:Dictionary=geometry_ref.compare(v)
 result["actual_opening_cpu_scene"]=opening
 if not ck(opening.get("pass",false) and g0==model_guard(),"actual native/CPU opening current geometry and atlas exact"):finish();return
 if not healthy_route_guard():finish();return
 var state:Dictionary={"title":v.title_active,"paused":v.match_paused,"debrief":v.debrief!=null,"rally":v.rally_mode,"retreat":v.construction_retreat_actor>=0,"forward_depot":v.pending in ["forward_depot","forward_depot_assign"],"staff":v.staff_overview,"expanded_map":v.expanded_map_open(),"normal_difficulty":v.realm_difficulty=="normal","placement_ui":v.placement_ui_active()}
 if not ck(context.configure(state) and v.pending.is_empty() and v.picked_units().is_empty(),"actual original normal current command context"):finish();return
 var bridge=Bridge.new(v,true)
 var cpu_view=geometry_ref.view;var pick=geometry_ref.scene.picker
 # Read only currently observed sites; actual independent native and CPU
 # site rows must independently reproduce the precise allied site case.
 var native_sites:Dictionary={}
 for i:int in v.sim.sites.size():
  var ns:Dictionary=v.sim.sites[i]
  if v.visible_now(ns.pos):
   native_sites[i]={"id":i,"kind":ns.kind,"owner":ns.owner,"team":v.sim.players[ns.owner].team,"done":ns.done,"allied":v.sim.allied(v.seat,ns.owner),"cell":[ns.pos.x,ns.pos.y]}
 var cpu_sites:Dictionary={}
 for i:int in cpu_view.sim.sites.size():
  var cs:Dictionary=cpu_view.sim.sites[i]
  if cpu_view.civic_current(cs.pos):
   cpu_sites[i]={"id":i,"kind":cs.kind,"owner":cs.owner,"team":cpu_view.sim.players[cs.owner].team,"done":cs.done,"allied":cpu_view.sim.allied(cpu_view.seat,cs.owner),"cell":[cs.pos.x,cs.pos.y]}
 result["actual_current_site_scope"]={"native":native_sites,"cpu":cpu_sites,"exact":native_sites==cpu_sites}
 var expected_site:Dictionary={"id":0,"kind":"barracks","owner":1,"team":0,"done":false,"allied":true,"cell":[10,64]}
 if not ck(native_sites==cpu_sites and native_sites=={0:expected_site},"actual original sole visible allied non-own unfinished site independently exact"):bridge.dispose();finish();return
 result["actual_command_comparisons"]=[]
 result["actual_postcommand_pose_checks"]=[]
 # Choose real authorized own worker by independently assembled CPU actor
 # pose and exact projected direct picker, not native selected ID reply.
 var worker:=-1;var screen:=Vector2.ZERO
 for id:int in twin.model.players[0].worker_ids:
  if not cpu_view.actors.has(id):continue
  var p:Vector2=cpu_view.camera.unproject_position(cpu_view.actors[id].position+Vector3.UP*.52)
  if not bridge._inside(v,p) or not bridge._world_point(v,p) or pick.direct_actor(cpu_view,p)!=id:continue
  worker=id;screen=p;break
 if not ck(worker>=0,"actual independent current own worker direct CPU target"):bridge.dispose();finish();return
 var prior:Dictionary=twin.compare(v.sim,v.bots)
 var cpu_reply:Dictionary=context.tap(cpu_view,pick,screen,bridge._world_point(v,screen))
 var native_reply:Dictionary=request(bridge,"world_tap_px",{"at":xy(screen)})
 if not ck(command_zero_refresh(bridge,cpu_view,cpu_reply,native_reply,"select"),"actual independently derived zero-refresh pose exact after raw select"):bridge.dispose();finish();return
 var after:Dictionary=twin.compare(v.sim,v.bots)
 result.actual_command_comparisons.append({"kind":"direct_own_selection","worker":worker,"cpu_reply":cpu_reply,"native_bridge_accepted":native_reply.accepted,"native_selected":v.picked_units().duplicate(),"screen":xy(screen),"actual_model_compare":after})
 if not ck(cpu_reply.accepted and not cpu_reply.hold and cpu_reply.kind=="direct_own_selection" and cpu_reply.selected==worker and native_reply.accepted and v.picked_units()==[worker] and prior.pass and after.pass and prior.source_sha256==after.source_sha256,"actual raw native vs independent CPU selection, model unchanged"):bridge.dispose();finish();return
 var possible:=find_clear_move(bridge,cpu_view,pick,worker)
 if not ck(not possible.is_empty(),"actual independent current clear-ground contextual target exists"):bridge.dispose();finish();return
 screen=possible.screen
 cpu_reply=context.tap(cpu_view,pick,screen,bridge._world_point(v,screen))
 native_reply=request(bridge,"world_tap_px",{"at":xy(screen)})
 if not ck(command_zero_refresh(bridge,cpu_view,cpu_reply,native_reply,"move"),"actual independently derived zero-refresh pose exact after raw move"):bridge.dispose();finish();return
 after=twin.compare(v.sim,v.bots)
 result.actual_command_comparisons.append({"kind":"direct_single_worker_move","worker":worker,"cpu_reply":cpu_reply,"native_bridge_accepted":native_reply.accepted,"native_selected":v.picked_units().duplicate(),"cell":[possible.cell.x,possible.cell.y],"screen":xy(screen),"actual_model_compare":after})
 if not ck(cpu_reply.accepted and not cpu_reply.hold and cpu_reply.kind=="direct_single_worker_move" and native_reply.accepted and after.pass and v.sim.people[worker].mode=="move" and v.sim.people[worker].goal==possible.cell and twin.model.people[worker].goal==possible.cell,"actual raw native vs CPU real direct worker move accepted and exact authority"):bridge.dispose();finish();return
 result["actual_move_ticks"]=[]
 for i:int in 80:
  if v.sim.people[worker].pos==possible.cell and v.sim.people[worker].mode!="move":break
  if not ck(actual_ordinary_tick_scope(),"actual ordinary movement tick scope"):bridge.dispose();finish();return
  v.advance_one();v.refresh(.05)
  if not ck(twin.advance_one(),"actual CPU detached model movement tick"):bridge.dispose();finish();return
  var synced:bool=geometry_ref.sync(v,.05)
  if not synced:result["actual_failed_sync_diagnostic"]=geometry_ref.last_sync
  if not ck(synced,"actual independent current visual sync while moving"):bridge.dispose();finish();return
  after=twin.compare(v.sim,v.bots)
  result.actual_move_ticks.append(after)
  if not ck(after.pass,"actual native/CPU canonical and scratch exact movement tick"):bridge.dispose();finish();return
 if not ck(v.sim.people[worker].pos==possible.cell and twin.model.people[worker].pos==possible.cell and v.sim.people[worker].mode!="move","actual real worker arrived exact current cell in both independent worlds"):bridge.dispose();finish();return
 g0=model_guard()
 var after_move:Dictionary=geometry_ref.compare(v)
 result["actual_postmove_cpu_scene"]=after_move
 if not ck(after_move.get("pass",false) and g0==model_guard(),"actual postmovement current CPU geometry/atlas exact"):bridge.dispose();finish();return
 pick=geometry_ref.scene.picker
 var gather:=find_gather(bridge,cpu_view,pick)
 if not ck(not gather.is_empty(),"actual independent current finite owned stock target exists"):bridge.dispose();finish();return
 screen=gather.screen
 cpu_reply=context.tap(cpu_view,pick,screen,bridge._world_point(v,screen))
 native_reply=request(bridge,"world_tap_px",{"at":xy(screen)})
 if not ck(command_zero_refresh(bridge,cpu_view,cpu_reply,native_reply,"gather"),"actual independently derived zero-refresh pose exact after raw gather"):bridge.dispose();finish();return
 after=twin.compare(v.sim,v.bots)
 result.actual_command_comparisons.append({"kind":"nearest_initial_stock_gather","worker":worker,"stock":gather.id,"cpu_reply":cpu_reply,"native_bridge_accepted":native_reply.accepted,"native_selected":v.picked_units().duplicate(),"screen":xy(screen),"actual_model_compare":after})
 if not ck(cpu_reply.accepted and not cpu_reply.hold and cpu_reply.kind=="nearest_initial_stock_gather" and native_reply.accepted and after.pass and v.sim.people[worker].mode=="gather" and v.sim.people[worker].job==gather.id and twin.model.people[worker].job==gather.id,"actual real raw native vs CPU finite gather order accepted and exact authority"):bridge.dispose();finish();return
 # Same genuine gather command through actual finite iron pickup, carry,
 # return and first worker-specific native deposit signal in BOTH worlds.
 # No new command, no manual resource/bank write, no synthetic event.
 if not ck(gather.id==2 and v.sim.stock[gather.id].kind==2 and v.sim.stock[gather.id].source<0 and v.sim.stock[gather.id].owner==0 and cpu_view.civic_current(v.sim.stock[gather.id].pos),"actual initial finite owned iron stock2 current"):bridge.dispose();finish();return
 var native_events:Array=[];var cpu_events:Array=[]
 v.sim.resource_deposited.connect(func(owner_:int,worker_:int,kind_:int,amount_:int,crop_:int):
  if owner_==0:native_events.append({"tick":v.sim.ticks,"owner":owner_,"worker":worker_,"kind":kind_,"amount":amount_,"crop_origin":crop_}))
 twin.model.resource_deposited.connect(func(owner_:int,worker_:int,kind_:int,amount_:int,crop_:int):
  if owner_==0:cpu_events.append({"tick":twin.model.ticks,"owner":owner_,"worker":worker_,"kind":kind_,"amount":amount_,"crop_origin":crop_}))
 var previous:Dictionary=gather_facts(v.sim,worker,gather.id)
 var initial_gather:Dictionary=previous.duplicate(true)
 if not ck(previous==gather_facts(twin.model,worker,gather.id) and previous.cargo==0 and previous.phase=="seek" and previous.job==gather.id,"actual initial independent iron gather facts exact"):bridge.dispose();finish();return
 result["actual_gather_initial"]=initial_gather;result["actual_gather_ticks"]=[]
 var loaded:Dictionary={};var delivered:Dictionary={}
 var return_path_seen:=false
 result["actual_gather_pose_diagnostic"]={"first_mismatch":{},"mismatch_counts":[],"loaded":{}}
 for i:int in 300:
  if not ck(actual_ordinary_tick_scope(),"actual ordinary iron gather tick scope"):bridge.dispose();finish();return
  var pose_before:Dictionary=current_pose_sample(cpu_view)
  v.advance_one();v.refresh(.05)
  if not ck(twin.advance_one(),"actual detached independent model iron gather tick"):bridge.dispose();finish();return
  var synced:bool=geometry_ref.sync(v,.05)
  if not synced:result["actual_failed_sync_diagnostic"]=geometry_ref.last_sync
  if not ck(synced and cpu_view.sight_sources==v.sight_sources,"actual independent ordered sight, current/explored and visual sync during gather"):bridge.dispose();finish();return
  var poses:Dictionary=pose_difference(cpu_view,pose_before)
  result.actual_gather_pose_diagnostic.mismatch_counts.append({"tick":v.sim.ticks,"count":poses.rows.size()})
  if not poses.rows.is_empty() and result.actual_gather_pose_diagnostic.first_mismatch.is_empty():result.actual_gather_pose_diagnostic.first_mismatch=poses
  after=twin.compare(v.sim,v.bots)
  var now:Dictionary=gather_facts(v.sim,worker,gather.id)
  var twin_now:Dictionary=gather_facts(twin.model,worker,gather.id)
  result.actual_gather_ticks.append({"model":after,"native":now,"cpu":twin_now,"native_owner_deposits":native_events.duplicate(true),"cpu_owner_deposits":cpu_events.duplicate(true),"actual_ordered_sight_sources":cpu_view.sight_sources.size(),"current_mask_exact":cpu_view.sight_now==v.sight_now,"explored_mask_exact":cpu_view.sight_then==v.sight_then})
  if not ck(after.pass and now==twin_now and native_events==cpu_events,"actual native/CPU exact canonical scratch, worker cargo/bank/stock and deposit events"):bridge.dispose();finish();return
  if loaded.is_empty() and previous.cargo==0 and now.cargo>0:
   if not ck(now.material==2 and now.phase=="deliver" and now.job==gather.id and previous.stock_left-now.stock_left==now.cargo and previous.iron_deposited==now.iron_deposited and now.goal==now.home_entry,"actual finite iron loaded and real home-return goal with no deposit yet"):bridge.dispose();finish();return
   loaded=now.duplicate(true);result["actual_positive_cargo"]=loaded
   result.actual_gather_pose_diagnostic.loaded=poses
   g0=model_guard()
   var loaded_scene:Dictionary=geometry_ref.compare(v);result["actual_loaded_cpu_scene"]=loaded_scene
   if not ck(loaded_scene.get("pass",false) and g0==model_guard(),"actual loaded current CPU geometry/atlas exact"):bridge.dispose();finish();return
  if not loaded.is_empty() and now.phase=="deliver" and now.cargo==loaded.cargo and now.cell!=loaded.cell:return_path_seen=true
  var worker_events:Array=native_events.filter(func(e):return e.worker==worker)
  if not worker_events.is_empty():
   var event:Dictionary=worker_events[0]
   if not ck(worker_events.size()==1 and not loaded.is_empty() and return_path_seen and event.kind==2 and event.amount==loaded.cargo and event.crop_origin==-1 and event.tick==now.tick and now.cargo==0 and now.material==-1 and now.cell==now.home_entry and now.iron_deposited-previous.iron_deposited==event.amount and now.bank[2]-previous.bank[2]==event.amount,"actual real returned iron bundle deposits exactly once at home in both independent worlds"):bridge.dispose();finish();return
   delivered={"event":event,"before":previous,"after":now,"real_return_path_seen":return_path_seen}
   result["actual_deposit"]=delivered;break
  previous=now
 if not ck(not delivered.is_empty(),"actual finite worker cargo return/deposit witnessed within bounded 300 ticks"):bridge.dispose();finish();return
 g0=model_guard()
 var deposit_scene:Dictionary=geometry_ref.compare(v);result["actual_deposit_cpu_scene"]=deposit_scene
 if not ck(deposit_scene.get("pass",false) and g0==model_guard(),"actual deposited current CPU geometry/atlas exact"):bridge.dispose();finish();return
 # Continue SAME ordinary native and independent detached world after
 # real worker1 deposit. Actual authorized native menu token is the UI
 # witness, CPU independently arms its own pending barracks context.
 bridge.set("qa_r198_grand_slots",true);bridge.set("qa_r229_barracks_preview",true)
 if not await arm_exact_barracks(bridge,cpu_view):bridge.dispose();finish();return
 if not actual_route_adversarial_negative(cpu_view):bridge.dispose();finish();return
 if not actual_invalid_current_placement(bridge,cpu_view,worker):bridge.dispose();finish();return
 var paid_probe:Dictionary=find_exact_paid_preview(bridge,cpu_view,worker)
 if not ck(not paid_probe.is_empty(),"actual independently chosen current off-pad green barracks preview"):bridge.dispose();finish();return
 var paid_cell:Vector2i=paid_probe.cell;var paid_screen:Vector2=paid_probe.screen
 var native_bank:Array=bank();var count:int=v.sim.sites.size()
 var before_paid:Dictionary=twin.compare(v.sim,v.bots)
 if not ck(before_paid.pass and native_bank==twin.model.bank(0) and count==twin.model.sites.size(),"actual equal prior independent model and bank/site count before payment"):bridge.dispose();finish();return
 cpu_reply=context.tap(cpu_view,geometry_ref.scene.picker,paid_screen,bridge._world_point(v,paid_screen))
 native_reply=request(bridge,"world_tap_px",{"at":xy(paid_screen)})
 if not ck(command_zero_refresh(bridge,cpu_view,cpu_reply,native_reply,"paid_barracks"),"actual independently derived zero-refresh pose exact after real paid barracks"):bridge.dispose();finish();return
 after=twin.compare(v.sim,v.bots)
 var expected_bank:Array=[native_bank[0],native_bank[1]-70,native_bank[2]]
 if not ck(cpu_reply.accepted and not cpu_reply.hold and cpu_reply.kind=="paid_open_barracks" and native_reply.accepted and after.pass and bank()==expected_bank and twin.model.bank(0)==expected_bank and v.sim.sites.size()==count+1 and twin.model.sites.size()==count+1 and v.pending.is_empty() and context.pending.is_empty(),"actual native and independent CPU both paid exactly70W once and created one site"):bridge.dispose();finish();return
 var paid_site:Dictionary=v.sim.sites[count];var twin_site:Dictionary=twin.model.sites[count]
 if not ck(paid_site==twin_site and paid_site.owner==0 and paid_site.kind=="barracks" and paid_site.pos==paid_cell and paid_site.builder==worker and not paid_site.done,"actual exact same paid builder/cell/site in both models"):bridge.dispose();finish();return
 result["actual_paid"]=true;result["actual_readonly_preview"]=true
 result["actual_paid_site"]={"id":count,"worker":worker,"tick":v.sim.ticks,"cell":[paid_cell.x,paid_cell.y],"bank_before":native_bank,"bank_after":bank(),"fee":[0,70,0],"actual_model_compare":after,"cpu_reply":cpu_reply,"native_bridge_accepted":native_reply.accepted}
 g0=model_guard()
 var foundation_scene:Dictionary=geometry_ref.compare(v);result["actual_foundation_cpu_scene"]=foundation_scene
 if not ck(foundation_scene.get("pass",false) and g0==model_guard(),"actual paid foundation current CPU geometry/atlas exact"):bridge.dispose();finish();return
 result["actual_paid_ticks"]=[]
 for construction_tick:int in 360:
  if v.sim.sites[count].done:break
  if not ck(actual_ordinary_tick_scope(),"actual ordinary paid construction tick scope"):bridge.dispose();finish();return
  var paid_pose_before:Dictionary=current_pose_sample(cpu_view)
  v.advance_one();v.refresh(.05)
  if not ck(twin.advance_one(),"actual independent detached paid construction tick"):bridge.dispose();finish();return
  var paid_synced:bool=geometry_ref.sync(v,.05)
  if not paid_synced:result["actual_failed_sync_diagnostic"]=geometry_ref.last_sync
  if not ck(paid_synced and cpu_view.sight_sources==v.sight_sources,"actual ordered native/CPU current/explored visual sync during paid construction"):bridge.dispose();finish();return
  var paid_poses:Dictionary=pose_difference(cpu_view,paid_pose_before)
  after=twin.compare(v.sim,v.bots)
  var ns:Dictionary=v.sim.sites[count];var cs:Dictionary=twin.model.sites[count]
  result.actual_paid_ticks.append({"model":after,"actual_site_exact":ns==cs,"actual_site_done":ns.done,"actor_pose_mismatches":paid_poses.rows.size(),"actual_current_mask_exact":cpu_view.sight_now==v.sight_now,"actual_explored_mask_exact":cpu_view.sight_then==v.sight_then,"actual_ordered_sources":cpu_view.sight_sources.size()})
  if not ck(after.pass and ns==cs and paid_poses.rows.is_empty() and native_events==cpu_events,"actual paid construction canonical/scratch, pose, same site and deposit events exact"):
   result["actual_paid_failed_pose_diagnostic"]=paid_poses;bridge.dispose();finish();return
 if not ck(v.sim.sites[count].done and twin.model.sites[count].done and v.sim.sites[count].hp>0. and v.sim.sites[count].kind=="barracks" and twin.compare(v.sim,v.bots).pass,"actual same paid barracks naturally completed in both independent worlds"):bridge.dispose();finish();return
 g0=model_guard()
 var completed_scene:Dictionary=geometry_ref.compare(v);result["actual_completed_cpu_scene"]=completed_scene
 if not ck(completed_scene.get("pass",false) and g0==model_guard(),"actual completed paid current CPU scene and atlas exact"):bridge.dispose();finish();return
 result["actual_completed_paid_tick"]=v.sim.ticks
 ck(files()==initial and v.camera.cull_mask==1048575 and v._web_render_bridge==null and not is_instance_id_valid(candidate_id) and not is_instance_id_valid(world_id),"actual no saves, old native presentation unchanged and first renderer still absent")
 bridge.dispose();finish()

func clear_context(bridge,cpu,pick,c:Vector2i,screen:Vector2)->bool:
 if not cpu.civic_current(c) or not bridge._inside(v,screen) or not bridge._world_point(v,screen) or cpu.cell_at(cpu.ground_on_screen(screen))!=c:return false
 var at:Vector3=cpu.ground_on_screen(screen);var ray:Vector3=-cpu.camera.global_transform.basis.z
 if pick.stronghold_at(cpu,c,at,ray)>=0 or pick.facility_at(cpu,at,ray)>=0 or pick.direct_actor(cpu,screen)>=0:return false
 if not context._all_visible_flags_clear(cpu,screen,c) or cpu.sim.map.distance(c-cpu.sim.players[0].keep)<=2:return false
 for row:Dictionary in pick.actor_rows:
  if row.seat!=0 and row.alive and row.visible and cpu.camera.unproject_position(row.position+Vector3.UP*.52).distance_to(screen)<22.:return false
 return true
func find_clear_move(bridge,cpu,pick,worker:int)->Dictionary:
 var origin:Vector2i=cpu.sim.people[worker].pos
 var candidates:Array=cpu.sim.map.area(origin,12)
 candidates.sort_custom(func(a,b):
  var da:int=cpu.sim.map.distance(a-origin);var db:int=cpu.sim.map.distance(b-origin)
  return da<db if da!=db else (a.y<b.y if a.y!=b.y else a.x<b.x))
 for c:Vector2i in candidates:
  var distance:int=cpu.sim.map.distance(c-origin)
  if distance<4 or distance>9 or not cpu.civic_current(c) or not cpu.sim._free(c):continue
  if cpu.sim.people.values().any(func(a):return a.hp>0. and a.pos==c and (cpu.sim.allied(0,a.seat) or cpu.civic_current(c))):continue
  var screen:Vector2=cpu.camera.unproject_position(cpu.where(c))
  if not clear_context(bridge,cpu,pick,c,screen):continue
  var stock:Dictionary=context._stock_precedence(cpu,c)
  if stock.hold or not stock.stock.is_empty() or not context._canopy_clear(cpu,c):continue
  return {"cell":c,"screen":screen}
 return {}
func find_gather(bridge,cpu,pick)->Dictionary:
 for kind:int in [2,0,1]:
  for stock:Dictionary in cpu.sim.stock:
   if stock.owner!=0 or not cpu.civic_current(stock.pos) or stock.kind!=kind or stock.left<=0 or stock.source>=0 or stock.has("farm_site") or stock.has("woodlot_site"):continue
   var screen:Vector2=cpu.camera.unproject_position(cpu.where(stock.pos))
   if not clear_context(bridge,cpu,pick,stock.pos,screen):continue
   var target:Dictionary=context._stock_precedence(cpu,stock.pos)
   if not target.hold and not target.stock.is_empty() and target.stock.id==stock.id:return {"id":stock.id,"screen":screen}
 return {}

func gather_facts(g,worker:int,stock_id:int)->Dictionary:
 var a:Dictionary=g.people[worker];var st:Dictionary=g.stock[stock_id];var player:Dictionary=g.players[0]
 return {"tick":g.ticks,"worker":worker,"cell":[a.pos.x,a.pos.y],"goal":[a.goal.x,a.goal.y],"home_entry":[player.entry.x,player.entry.y],"mode":a.mode,"phase":a.phase,"job":a.job,"work":a.work,"cargo":a.cargo,"material":a.material,"stock":stock_id,"stock_left":st.left,"bank":player.bank.duplicate(),"iron_deposited":player.deposited[2]}

func vec3_facts(p:Vector3)->Array:return [p.x,p.y,p.z]
func current_pose_sample(cpu)->Dictionary:
 # Only original current/ally actor rows already authorized in CPU/native
 # presentations. Never inspect or serialize hidden enemy poses.
 var rows:Dictionary={}
 for row:Dictionary in cpu.ordered_actor_rows():
  if not v.units.has(row.id):continue
  var node:Node3D=v.units[row.id]
  if not node.visible:continue
  var body:Dictionary=v.sim.people[row.id]
  if not v.sim.allied(v.seat,body.seat) and not v.visible_now(body.pos):continue
  var target:Vector3=cpu.where(body.pos)
  if body.pos==v.sim.players[body.seat].entry:
   var angle:float=float(body.id%7)*TAU/7.
   target+=Vector3(cos(angle),0.,sin(angle))*.72
  rows[row.id]={"id":row.id,"seat":row.seat,"kind":body.kind,"mode":body.mode,"phase":body.phase,"cargo":body.cargo,"cell":[body.pos.x,body.pos.y],"target":target,"native_position":node.position,"cpu_position":row.position,"native_yaw":node.rotation.y,"cpu_yaw":row.yaw,"native_basis":node.transform.basis,"native_visible":node.visible,"cpu_visible":row.visible}
 return rows
func pose_difference(cpu,before:Dictionary)->Dictionary:
 var current:Dictionary=current_pose_sample(cpu)
 var mismatches:Array=[]
 for row:Dictionary in cpu.ordered_actor_rows():
  if current.has(row.id):continue
  var body:Dictionary=v.sim.people.get(row.id,{})
  if body.is_empty() or (not v.sim.allied(v.seat,body.seat) and not v.visible_now(body.pos)):continue
  # The currently authorized candidate ID is visible, but missing from
  # native visible roots. Record presence only, never hidden root pose.
  mismatches.append({"id":row.id,"current_authorized":true,"native_root_present":v.units.has(row.id),"native_visible":false,"cpu_visible":row.visible})
 for id:Variant in current:
  var a:Dictionary=current[id]
  if a.native_position==a.cpu_position and a.native_yaw==a.cpu_yaw and a.native_visible==a.cpu_visible:continue
  var b:Dictionary=before.get(id,{})
  var direct_native:Dictionary={};var direct_cpu:Dictionary={}
  if not b.is_empty():
   for tag:String in ["native","cpu"]:
    var pos:Vector3=b[tag+"_position"]
    var yaw:float=b[tag+"_yaw"]
    var shift:Vector3=a.target-pos
    var potential_yaw:float=lerp_angle(yaw,atan2(shift.x,shift.z),minf(1.,.05*13.)) if shift.length_squared()>.0001 else yaw
    var facts:Dictionary={"prior_position":vec3_facts(pos),"prior_yaw":yaw,"shift":vec3_facts(shift),"shift_squared":shift.length_squared(),"calc_position":vec3_facts(pos.lerp(a.target,minf(1.,.05*14.))),"calc_yaw_double":potential_yaw,"calc_yaw_float32":Vector3(0.,potential_yaw,0.).y,"prior_mode":b.mode,"prior_phase":b.phase,"prior_cargo":b.cargo}
    if tag=="native":direct_native=facts
    else:direct_cpu=facts
  var basis:Basis=a.native_basis
  mismatches.append({"id":id,"seat":a.seat,"kind":a.kind,"mode":a.mode,"phase":a.phase,"cargo":a.cargo,"cell":a.cell,"target":vec3_facts(a.target),"native_position":vec3_facts(a.native_position),"cpu_position":vec3_facts(a.cpu_position),"position_exact":a.native_position==a.cpu_position,"native_yaw":a.native_yaw,"cpu_yaw":a.cpu_yaw,"yaw_exact":a.native_yaw==a.cpu_yaw,"native_visible":a.native_visible,"cpu_visible":a.cpu_visible,"native_basis":[vec3_facts(basis.x),vec3_facts(basis.y),vec3_facts(basis.z)],"native_step":direct_native,"cpu_step":direct_cpu})
 return {"tick":v.sim.ticks,"actual_authorized_common_actor_count":current.size(),"rows":mismatches}

func command_zero_refresh(bridge,cpu,cpu_reply:Dictionary,native_reply:Dictionary,label:String)->bool:
 # Exact original bridge dispatch presentation callback: after routed raw
 # success, if scope() and not pocket_busy, refresh(0.0). No model tick, no
 # copying actor poses. CPU sync derives authorized positions from its own
 # model, snaps to target at zero delta, leaves precommand yaw unchanged.
 if not cpu_reply.get("accepted",false) or cpu_reply.get("hold",true) or not native_reply.get("accepted",false) or native_reply.get("reason","")!="routed_native_input":return false
 if not bridge.scope() or v.pocket_busy:return false
 var before:Dictionary=twin.compare(v.sim,v.bots)
 var ng:String=model_guard()
 var prior_pose:Dictionary=pose_difference(cpu,{})
 var ok:bool=geometry_ref.sync(v,0.)
 var final_pose:Dictionary=pose_difference(cpu,{})
 var after:Dictionary=twin.compare(v.sim,v.bots)
 var exact:bool=ok and before.get("pass",false) and after.get("pass",false) and before==after and ng==model_guard() and cpu.sight_sources==v.sight_sources and final_pose.rows.is_empty()
 result.actual_postcommand_pose_checks.append({"label":label,"tick":v.sim.ticks,"actual_original_scope":true,"actual_pocket_busy":false,"delta":0.,"before":prior_pose,"after":final_pose,"native_and_cpu_authority_unchanged":before==after and ng==model_guard(),"actual_ordered_sight_exact":cpu.sight_sources==v.sight_sources,"pass":exact})
 return exact

func arm_exact_barracks(bridge,cpu)->bool:
 var seen:Dictionary={};var direction:="previous";var category_tapped:=false
 result["actual_paid_menu_tokens"]=[]
 for i:int in 24:
  var snapshot:Dictionary=bridge.snapshot();var commands:Array=snapshot.hud.commands
  var target:Array=commands.filter(func(x):return x.action=="barracks")
  if target.size()>1:return ck(false,"ambiguous actual barracks token")
  var go:Dictionary={}
  if target.size()==1:go=target[0]
  else:
   var opening:Array=commands.filter(func(x):return x.action=="deck_open" and x.method=="presentation_control")
   var cat:Array=commands.filter(func(x):return x.action=="build" and x.method=="set_deck_category")
   var prev:Array=commands.filter(func(x):return x.action=="deck_prev" and x.method=="presentation_control")
   var next:Array=commands.filter(func(x):return x.action=="deck_next" and x.method=="presentation_control")
   if not opening.is_empty():go=opening[0];direction="previous"
   elif not cat.is_empty() and not category_tapped:go=cat[0];category_tapped=true;direction="previous"
   else:
    if direction=="previous" and prev.is_empty():direction="next"
    var nav:Array=prev if direction=="previous" else next
    if nav.is_empty():return ck(false,"actual current native menu reached end without barracks")
    var page:String=JSON.stringify([direction,category_tapped,commands.map(func(x):return [x.action,x.token])])
    if seen.has(page):return ck(false,"actual current native menu page repeated")
    seen[page]=true;go=nav[0]
  var before:Dictionary=twin.compare(v.sim,v.bots);var guard:String=model_guard()
  var is_arm:bool=go.action=="barracks"
  var cpu_arm:Dictionary={}
  if is_arm:
   if not ck(v.picked_units()==[context.selected] and context.pending.is_empty() and not v.sim._actor(0,context.selected,true).is_empty(),"actual one current worker and current native barracks token"):return false
   cpu_arm=context.arm_barracks(cpu,true)
   if not ck(cpu_arm.accepted and not cpu_arm.hold and context.pending=="barracks","actual independent CPU barracks arm, no model write"):return false
  var rep:Dictionary=request(bridge,"command",{"token":go.token})
  if not ck(rep.accepted and bridge.scope() and not v.pocket_busy and model_guard()==guard and twin.compare(v.sim,v.bots)==before,"actual native current token navigation/arm unchanged model"):return false
  var sync_ok:bool=false
  if is_arm:sync_ok=command_zero_refresh(bridge,cpu,cpu_arm,rep,"arm_barracks")
  else:
   # Original native menu navigation only: no CPU semantic command result
   # is fabricated. Independently derive the identical presentation refresh.
   sync_ok=geometry_ref.sync(v,0.) and cpu.sight_sources==v.sight_sources and pose_difference(cpu,{}).rows.is_empty() and model_guard()==guard and twin.compare(v.sim,v.bots)==before
  result.actual_paid_menu_tokens.append({"action":go.action,"method":go.method,"native_accepted":rep.accepted,"actual_model_unchanged":model_guard()==guard,"actual_independent_zero_refresh":sync_ok,"cpu_arm":cpu_arm})
  if not ck(sync_ok,"actual independent zero-refresh after current native menu token"):return false
  await frames(6)
  if v.pending=="barracks":return ck(is_arm and context.pending=="barracks","actual native and CPU same independently armed barracks")
 return ck(false,"actual barracks arm not reached")
func find_exact_paid_preview(bridge,cpu,worker:int)->Dictionary:
 if v.pending!="barracks" or context.pending!="barracks" or context.selected!=worker:return {}
 var g=cpu.sim
 var origin:Vector2i=g.people[worker].pos
 var candidates:Array=[]
 for c:Vector2i in g.map.area(origin,24):
  var at:Vector2=cpu.camera.unproject_position(cpu.where(c))
  if not bridge._inside(v,at) or not bridge._world_point(v,at) or cpu.cell_at(cpu.ground_on_screen(at))!=c:continue
  var mask:Array=g.site_footprint("barracks",c)
  if mask.size()!=21 or not cpu.full(mask) or c in g.map.seats[0].yards or g.map.distance(c-g.players[0].keep)<12:continue
  if mask.any(func(z):return g.map.artery_cells.has(z) or not g._free(z) or g.live_flag_stock_at(z) or g.people.values().any(func(a):return a.hp>0.0 and a.pos==z)):continue
  candidates.append({"cell":c,"screen":at,"dist":g.map.distance(c-origin)})
 candidates.sort_custom(func(a,b):return a.dist<b.dist if a.dist!=b.dist else (a.cell.y<b.cell.y if a.cell.y!=b.cell.y else a.cell.x<b.cell.x))
 result["actual_paid_preview_probes"]=[]
 var baseline_guard:String=model_guard();var baseline_before:Dictionary=twin.compare(v.sim,v.bots)
 var cpu_baseline:bool=g._preview_barracks_routes_survive(g.players[0].entry,0,{})
 var native_baseline:bool=v.sim._preview_barracks_routes_survive(v.sim.players[0].entry,0,{})
 result["actual_preview_baseline_route_diagnostic"]={"cpu_all_routes_survive_without_new_footprint":cpu_baseline,"native_all_routes_survive_without_new_footprint":native_baseline,"actual_current_geometric_candidates":candidates.size(),"model_unchanged":model_guard()==baseline_guard and twin.compare(v.sim,v.bots)==baseline_before}
 var measured_native:Dictionary=old_and_typed_route_measure(v.sim,0,{})
 var measured_cpu:Dictionary=old_and_typed_route_measure(g,0,{})
 var paid_native:bool=v.sim._open_routes_survive(v.sim.players[0].entry,0)
 var paid_cpu:bool=g._open_routes_survive(g.players[0].entry,0)
 result["actual_postdeposit_typed_route_baseline"]={"old_reference_native":measured_native,"old_reference_cpu":measured_cpu,"actual_new_preview_native":native_baseline,"actual_new_preview_cpu":cpu_baseline,"actual_original_paid_virtual_native":paid_native,"actual_original_paid_virtual_cpu":paid_cpu}
 if not ck(cpu_baseline and native_baseline and paid_native and paid_cpu and measured_native==measured_cpu and not measured_native.old_base_preview and measured_native.typed_paid and measured_native.visible_satellite_centres_solid>0 and measured_native.satellite_perimeters_unreachable==0 and result.actual_preview_baseline_route_diagnostic.model_unchanged,"actual prior base preview deadlock but typed paid/perimeter routes healthy in same real postdeposit model"):return {}
 for i:int in mini(candidates.size(),64):
  var row:Dictionary=candidates[i];var c:Vector2i=row.cell
  var guard:String=model_guard();var before:Dictionary=twin.compare(v.sim,v.bots)
  var legal:bool=g.preview_open_barracks(0,worker,c)
  var mask:Array=g.site_footprint("barracks",c);var wire:Array=[];var extra:Dictionary={}
  for point:Vector2i in mask:wire.append([point.x,point.y]);extra[point]=true
  var reply:Dictionary=request(bridge,"placement_preview",{"at":xy(row.screen)})
  var pp:Dictionary=reply.get("placement_preview",{})
  var unchanged:bool=model_guard()==guard and twin.compare(v.sim,v.bots)==before and context.pending=="barracks" and v.pending=="barracks"
  var exact:bool=reply.accepted and reply.reason=="read_only_current_barracks_preview" and pp.get("schema")=="vc-current-barracks-preview/1" and pp.get("legal")==legal and pp.get("payment")==false and pp.get("model_mutated")==false and pp.get("tick")==g.ticks and pp.get("worker")==worker and pp.get("cell")==[c.x,c.y] and pp.get("footprint")==wire and unchanged
  result.actual_paid_preview_probes.append({"cell":[c.x,c.y],"native":pp,"cpu_legal":legal,"cpu_footprint":wire,"actual_exact":exact,"actual_model_scratch_storage_unchanged":unchanged})
  if not ck(exact,"actual native and independent CPU same read-only current preview and exact21 footprint"):return {}
  if not legal:continue
  var n=v.sim
  var old_n:Dictionary=old_and_typed_route_measure(n,0,extra)
  var old_c:Dictionary=old_and_typed_route_measure(g,0,extra)
  var recover_n:bool=n._satellite_placement_routes_survive(n.players[0].entry,0,extra)
  var recover_c:bool=g._satellite_placement_routes_survive(g.players[0].entry,0,extra)
  var equal:bool=old_n==old_c
  result["actual_recovered_green_authority"]={"native_original_base_preview":old_n.old_base_preview,"cpu_original_base_preview":old_c.old_base_preview,"native_shared_typed_paid_route":recover_n,"cpu_shared_typed_paid_route":recover_c,"actual_old_and_typed_reference":old_n,"actual_independent_obligations_exact":equal,"actual_model_unchanged":guard==model_guard() and twin.compare(v.sim,v.bots)==before}
  if not ck(not old_n.old_base_preview and not old_c.old_base_preview and old_n.typed_paid and old_c.typed_paid and recover_n and recover_c and equal and result.actual_recovered_green_authority.actual_model_unchanged,"actual genuine green via exact typed original paid perimeter rule while old base preview false"):return {}
  return row
 return {}

# Independent exact old base preview versus original typed paid semantics.
# No hidden identity/coordinates emitted; only equal aggregate counts.
func old_and_typed_route_measure(g,seat:int,extra:Dictionary)->Dictionary:
 var origin:Vector2i=g.players[seat].entry
 var seen:Dictionary={origin:true}
 var paths:Array[Vector2i]=[origin]
 var next:int=0;var dirs:Array=Layout.HEX_DIRS if g.map.hex else Layout.SQUARE_DIRS
 while next<paths.size():
  var point:Vector2i=paths[next];next+=1
  for delta:Vector2i in dirs:
   var cell:Vector2i=point+delta
   if seen.has(cell) or not g._free(cell) or extra.has(cell):continue
   seen[cell]=true;paths.append(cell)
 var common:bool=true
 for player:Dictionary in g.players:
  if player.hp>0.0 and not seen.has(player.entry):common=false
 for flag:Dictionary in g.outposts:
  if not seen.has(flag.pos):common=false
 var old_satellite_ok:bool=true;var typed_satellite_ok:bool=true
 var visible_sat:int=0;var solid_sat:int=0;var center_unreachable:int=0;var contact_unreachable:int=0
 for pile:Dictionary in g.stock:
  if pile.left<=0:continue
  if g.satellite_enabled() and g.satellite_fields.has(pile.id):
   if g._visible(seat,pile.pos):
    visible_sat+=1
    if not g.map.can_walk(pile.pos):solid_sat+=1
    if not seen.has(pile.pos):old_satellite_ok=false;center_unreachable+=1
    if not g.satellite_contacts(pile.id).any(func(cell):return g._visible(seat,cell) and seen.has(cell)):typed_satellite_ok=false;contact_unreachable+=1
   continue
  if pile.source>=0:
   if g._visible(seat,pile.pos) and not seen.has(pile.pos):common=false
   continue
  if pile.owner<0 or not g._live(pile.owner):continue
  if g.estate_enabled() and pile.has("farm_site"):
   if g.site_contact("farm",pile.pos).filter(func(cell):return seen.has(cell)).size()<g.farm_capacity():common=false
  elif g.realm_forestry_enabled() and pile.has("woodlot_site"):
   if g.allied(seat,pile.owner) and g._visible(seat,pile.pos) and not g.site_contact("woodlot",pile.pos).any(func(cell):return seen.has(cell)):common=false
  elif not g.map.area(pile.pos,3).any(func(cell):return seen.has(cell)):common=false
 if g.realm_forestry_enabled():
  for site:Dictionary in g.sites:
   if site.kind=="woodlot" and site.hp>0.0 and g.allied(seat,site.owner) and g._visible(seat,site.pos):
    if not g.site_contact("woodlot",site.pos).any(func(cell):return seen.has(cell)):common=false
 return {"old_base_preview":common and old_satellite_ok,"typed_paid":common and typed_satellite_ok,"all_nonsatellite_obligations_pass":common,"visible_satellite_fields":visible_sat,"visible_satellite_centres_solid":solid_sat,"satellite_centres_unreachable":center_unreachable,"satellite_perimeters_unreachable":contact_unreachable}
func healthy_route_guard()->bool:
 var n=v.sim;var g=twin.model
 var guard:String=model_guard();var before:Dictionary=twin.compare(n,v.bots)
 var base_n:bool=n._preview_barracks_routes_survive(n.players[0].entry,0,{})
 var base_c:bool=g._preview_barracks_routes_survive(g.players[0].entry,0,{})
 var paid_n:bool=n._open_routes_survive(n.players[0].entry,0)
 var paid_c:bool=g._open_routes_survive(g.players[0].entry,0)
 var a:Dictionary=old_and_typed_route_measure(n,0,{})
 var b:Dictionary=old_and_typed_route_measure(g,0,{})
 result["actual_healthy_baseline_strict_guard"]={"native_preview":base_n,"cpu_preview":base_c,"actual_native_paid_virtual":paid_n,"actual_cpu_paid_virtual":paid_c,"exact_original_base_and_typed_reference":a,"actual_independent_reference_equal":a==b,"readonly_exact":model_guard()==guard and twin.compare(n,v.bots)==before}
 return ck(base_n and base_c and paid_n and paid_c and a==b and a.old_base_preview and a.typed_paid and result.actual_healthy_baseline_strict_guard.readonly_exact,"actual healthy original base and typed paid route strict unchanged")
func actual_route_adversarial_negative(cpu)->bool:
 var n=v.sim;var g=cpu.sim;var origin:Vector2i=n.players[0].entry
 var extra:Dictionary={}
 for d:Vector2i in (Layout.HEX_DIRS if n.map.hex else Layout.SQUARE_DIRS):
  var c:Vector2i=origin+d
  if n._free(c) and g._free(c) and n._visible(0,c) and g._visible(0,c):extra[c]=true
 if not ck(not extra.is_empty(),"actual current physical choke cells exist"):return false
 var guard:String=model_guard();var before:Dictionary=twin.compare(n,v.bots)
 var a:Dictionary=old_and_typed_route_measure(n,0,extra)
 var b:Dictionary=old_and_typed_route_measure(g,0,extra)
 var deny_n:bool=not n._preview_barracks_routes_survive(origin,0,extra)
 var deny_c:bool=not g._preview_barracks_routes_survive(origin,0,extra)
 var shared_n:bool=not n._satellite_placement_routes_survive(origin,0,extra)
 var shared_c:bool=not g._satellite_placement_routes_survive(origin,0,extra)
 result["actual_route_choke_negative"]={"active_current_cells":extra.size(),"native_and_cpu_reject":deny_n and deny_c and shared_n and shared_c,"actual_independent_obligations_exact":a==b,"actual_reference_nonsatellite_route_broken":not a.all_nonsatellite_obligations_pass,"actual_model_unchanged":guard==model_guard() and twin.compare(n,v.bots)==before,"actual_claimed_constructible_footprint":false}
 return ck(deny_n and deny_c and shared_n and shared_c and a==b and not a.typed_paid and result.actual_route_choke_negative.actual_reference_nonsatellite_route_broken and result.actual_route_choke_negative.actual_model_unchanged,"actual typed preview still rejects real hypothetical broken common route")
func actual_invalid_current_placement(bridge,cpu,worker:int)->bool:
 var g=cpu.sim;var n=v.sim
 var candidates:Array=[]
 for pile:Dictionary in g.stock:
  if pile.owner!=0 or pile.source>=0 or pile.left<=0:continue
  var c:Vector2i=pile.pos
  if c in g.map.seats[0].yards or not cpu.full(g.site_footprint("barracks",c)):continue
  var p:Vector2=cpu.camera.unproject_position(cpu.where(c))
  if not bridge._inside(v,p) or not bridge._world_point(v,p) or cpu.cell_at(cpu.ground_on_screen(p))!=c:continue
  if g.preview_open_barracks(0,worker,c) or n.preview_open_barracks(0,worker,c):continue
  candidates.append({"cell":c,"screen":p})
 if not ck(not candidates.is_empty(),"actual current invalid stock footprint target exists"):return false
 var row:Dictionary=candidates[0]
 var guard:String=model_guard();var before:Dictionary=twin.compare(n,v.bots);var old_bank:Array=bank();var count:int=n.sites.size()
 var preview:Dictionary=request(bridge,"placement_preview",{"at":xy(row.screen)});var p:Dictionary=preview.get("placement_preview",{})
 if not ck(preview.accepted and p.get("legal")==false and not p.get("payment",true) and not p.get("model_mutated",true) and guard==model_guard() and twin.compare(n,v.bots)==before,"actual invalid current footprint remains red no payment"):return false
 var cr:Dictionary=context.tap(cpu,geometry_ref.scene.picker,row.screen,bridge._world_point(v,row.screen))
 var nr:Dictionary=request(bridge,"world_tap_px",{"at":xy(row.screen)})
 var equal:bool=guard==model_guard() and twin.compare(n,v.bots)==before and old_bank==bank() and count==n.sites.size() and context.pending=="barracks" and v.pending=="barracks"
 var sync_ok:bool=geometry_ref.sync(v,0.) and cpu.sight_sources==v.sight_sources and pose_difference(cpu,{}).rows.is_empty() and guard==model_guard() and twin.compare(n,v.bots)==before
 result["actual_invalid_current_build_rejected"]={"cell":[row.cell.x,row.cell.y],"actual_readonly_red":p,"cpu_paid_accepted":cr.accepted,"native_raw_routed":nr.accepted,"actual_no_debit_or_site":equal,"actual_zero_refresh_exact":sync_ok}
 return ck(not cr.accepted and not cr.hold and cr.kind=="paid_open_barracks" and nr.accepted and equal and sync_ok,"actual invalid plot raw attempt cannot debit or create site")

