extends SceneTree
## Actual R190 official PCK, one private optional bridge source overlay, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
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
 var payload:Dictionary={"schema":"vc-r29-actual-native-recovery-sample-fixture-v1","arm":arm,"checks":checks,"failures":failures,"lineage":lineage,"native_only":true,"webgpu_rendered":false,"actual_paid":result.get("actual_paid",false),"actual_readonly_preview":result.get("actual_readonly_preview",false),"public":false,"result":result,"trace":trace}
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
func hold_snapshot(b)->Dictionary:
 return b.snapshot()

func raw_lifecycle(b,action:String,expected:String)->bool:
 var before:Dictionary=b.snapshot()
 var rows:Array=before.hud.lifecycle_commands.filter(func(x):return x.action==action)
 if not ck(rows.size()==1 and before.active and before.paused and not before.input_allowed and before.native_viewport_recovery.hold,"actual held native visible lifecycle "+action):return false
 var btn:Button=b._lifecycle_buttons()[rows[0].token].button
 if not ck(is_instance_valid(btn) and btn.is_visible_in_tree() and not btn.disabled,"actual native raw button enabled "+action):return false
 var rect:Rect2=root.get_stretch_transform()*btn.get_global_rect()
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=rect.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 await frames()
 if expected=="title":return ck(await wait_for(func():return v.title_active and not b.snapshot().active),"actual original title reached")
 return ck(await wait_for(func():return _held_state(b,expected)),"actual held native state "+expected)

func _held_state(b,expected:String)->bool:
 var s:Dictionary=b.snapshot()
 return s.active and s.hud.lifecycle_state==expected and s.paused and not s.input_allowed and s.native_viewport_recovery.hold


func sample(b,hb:int)->Dictionary:
 var s:Dictionary=b.snapshot()
 var n:Dictionary=s.native_viewport_recovery
 return {"profile":"r29-viewport-safe-resume-v1","state":"presented","sid":s.session,"hb":hb,"recovery":{"generation":n.generation,"session":s.session,"model_identity":n.actual_model_identity,"tick":s.tick,"sequence":s.sequence,"heartbeat":hb}}

func resume_rows(b)->Array:
 return b.snapshot().hud.lifecycle_commands.filter(func(x):return x.action=="resume_external_renderer")

func run():
 arm="new";lineage=3
 root.size=Vector2i(844,390);await frames(3)
 var initial:Dictionary=files()
 if not ck(initial.is_empty(),"fresh isolated native profile"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter() or not await raw("NewPockets4") or not await raw("CrossroadsNewTimber") or not ck(await wait_for(ready),"actual ordinary Timber4 ready"):finish();return
 v.set_process(false)
 var b=Bridge.new(v,true)
 if not ck(not OS.has_feature("web") and v._web_render_bridge==null and v.external_viewport_recovery_snapshot().is_empty() and not root.disable_3d,"native no-Web optout before controlled sample fixture"):b.dispose();finish();return
 if v.sim.ticks==0:v.advance_one()
 v.refresh(0.0)
 var original:Dictionary=b.snapshot();var held_tick:int=original.tick;var held_sid:int=original.session;var model:int=v.sim.get_instance_id()
 var old_world:WeakRef=weakref(v.world)
 # Controlled test-only setup of actual native viewport hold; no actual GPU.
 v._web_render_bridge=b
 v._vp_probe=root;v._vp_prior_disable=root.disable_3d;v._vp_safe_mode=true;v._vp_safe_profile="r29-viewport-safe-resume-v1";v._vp_model_id=model;v._vp_battle_world=old_world
 v._vp_hb=41;v._vp_hb_at=100;v._vp_presented=true
 root.disable_3d=true
 v._vp_safe_hold("native_fixture_mock_renderer_failure")
 var held:Dictionary=b.snapshot();var frozen:=model_guard()
 if not ck(held.paused and not held.input_allowed and held.tick==held_tick and held.session==held_sid and root.disable_3d and held.native_viewport_recovery.hold and held.native_viewport_recovery.actual_native_battle_attached,"actual native pause / identity / viewport frozen"):b.dispose();finish();return
 ck(resume_rows(b).is_empty() and v.pause_ui.resume_button.disabled,"resume absent before renderer candidate")
 v.set_match_paused(false)
 ck(v.match_paused and model_guard()==frozen,"ordinary set_match_paused(false) rejected; frozen guard unchanged")
 var good:=sample(b,42)
 var tests:Array=[["generation",0],["session",held_sid+1],["model_identity","wrong-model"],["tick",held_tick+1],["sequence",held.native_viewport_recovery.challenge_sequence-1],["sequence",1000000000],["heartbeat",41]]
 for item:Array in tests:
  var bad:Dictionary=good.duplicate(true);bad.recovery[item[0]]=item[1]
  ck(not v._vp_recovery_candidate(bad,1000),"reject mismatched frame "+str(item))
 var old:=sample(b,41)
 ck(not v._vp_recovery_candidate(old,1000),"reject coherent but old heartbeat")
 var no_frame:Dictionary=good.duplicate(true);no_frame.erase("recovery")
 ck(not v._vp_recovery_candidate(no_frame,1000),"reject absent completed frame")
 var wrong_scope:Dictionary=good.duplicate(true);wrong_scope.state="preload"
 ck(not v._vp_recovery_candidate(wrong_scope,1000),"reject preload rather than presented")
 ck(not v.external_viewport_resume_from_bridge(),"public wrapper rejects absent real JS host")
 ck(v.match_paused and model_guard()==frozen,"negative attempts no native model mutation")
 # Actual readiness function, explicit synthetic frame sample (NOT a GPU).
 v._vp_recovery_refresh_with_sample(good,1000)
 ck(v.external_viewport_resume_ready() and v.match_paused and model_guard()==frozen,"mock-valid sample changes readiness only, actual hold remains")
 var rows:=resume_rows(b)
 if not ck(rows.size()==1 and not v.pause_ui.resume_button.disabled,"current actual native recovery action exposed"):b.dispose();finish();return
 var token:String=rows[0].token
 ck(token.ends_with(":generation:"+str(v._vp_recovery_generation)),"native token bound to hold generation")
 v.set_match_paused(false)
 ck(v.match_paused and model_guard()==frozen,"ordinary unpause still denied while ready")
 # Even routed current token cannot resume on native-only host: production wrapper reads real host.
 var denied:Dictionary=request(b,"lifecycle",{"token":token})
 ck(not denied.accepted and denied.reason=="native_renderer_resume_rejected" and v.match_paused,"current token plus absent host rejected by real bridge")
 ck(v._vp_recovery_generation>held.native_viewport_recovery.generation,"failed current readiness revoked to new challenge")
 var next:=sample(b,43);v._vp_recovery_refresh_with_sample(next,2000)
 ck(v.external_viewport_resume_ready(),"new challenge valid mock frame ready")
 var stale:Dictionary=request(b,"lifecycle",{"token":token})
 ck(not stale.accepted and stale.reason=="lifecycle_button_not_visible_enabled","prior generation token rejected")
 var late:=sample(b,44);v._vp_recovery_refresh_with_sample(late,5001)
 ck(not v.external_viewport_resume_ready() and v.match_paused,"late heartbeat >3000 ms cannot renew ready lease")
 var current:=sample(b,45);v._vp_recovery_refresh_with_sample(current,5002)
 ck(v.external_viewport_resume_ready() and v.match_paused and model_guard()==frozen,"fresh new challenge stays held before explicit release")
 # Test sole internal release transaction using fixture sample; production route still requires actual JS host.
 ck(v._vp_recovery_release_sample(current,5003),"explicit private native release with MOCK candidate succeeds")
 var after:Dictionary=b.snapshot()
 ck(not after.paused and after.input_allowed and after.tick==held_tick and after.session==held_sid and v.sim.get_instance_id()==model and is_same(old_world.get_ref(),v.world),"actual native same model/world/session released at exact tick")
 ck(not after.native_viewport_recovery.hold and root.disable_3d and files()==initial and model_guard()==frozen,"no fallback, model guard or storage mutation")
 ck(not v._vp_recovery_release_sample(current,5004),"old release cannot replay after hold cleared")
 v.set_process(true)
 ck(await wait_for(func():return int(v.sim.ticks)>held_tick,180),"actual normal native game tick advances after mock-authorized release")
 var advanced:int=v.sim.ticks;v.set_process(false)
 v._vp_safe_hold("native_fixture_second_failure")
 var second:Dictionary=b.snapshot()
 ck(second.paused and not second.input_allowed and second.tick==advanced and second.session==held_sid and second.native_viewport_recovery.hold and second.native_viewport_recovery.generation>held.native_viewport_recovery.generation and root.disable_3d,"second failure re-holds native model with new generation and no old view")
 result.merge({"actual_native_model_identity":str(model),"actual_native_session":held_sid,"actual_native_hold_tick":held_tick,"actual_native_post_resume_tick":advanced,"actual_native_same_session":true,"real_browser":false,"mock_host_frame_only":true,"actual_storage_unchanged":files()==initial},true)
 v._web_render_bridge=null;b.dispose();finish()
