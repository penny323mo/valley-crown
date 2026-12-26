extends SceneTree
## Actual R190 official PCK, one private optional bridge source overlay, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const NativeBridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
const Bridge=preload("res://frontier_r272_logistics_probe_candidate.gd")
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
 var payload:Dictionary={"schema":"vc-r272-live-logistics-native-probe-v1","arm":arm,"checks":checks,"failures":failures,"lineage":lineage,"native_only":true,"webgpu_rendered":false,"actual_paid":result.get("actual_paid",false),"actual_readonly_preview":result.get("actual_readonly_preview",false),"public":false,"result":result,"trace":trace}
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

func model_guard()->String:
 var g=v.sim
 return Marshalls.raw_to_base64(var_to_bytes({"tick":g.ticks,"people":g.people,"sites":g.sites,"stock":g.stock,"players":g.players,"blockers":g.blockers,"bfs_epoch":g._bfs_epoch,"bfs_seen":g._bfs_seen,"bfs_target":g._bfs_target,"bfs_parent":g._bfs_parent,"files":files()})).sha256_text()
func open_actual()->bool:
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter() or not await raw("NewPockets4") or not await raw("CrossroadsNewTimber") or not ck(await wait_for(ready),"actual genuine ordinary Timber4 ready"):return false
 v.set_process(false)
 if not ck(not OS.has_feature("web") and v._web_render_bridge==null and v.camera.cull_mask==1048575 and v.sim.ticks in [0,1],"actual original native default optout"):return false
 if v.sim.ticks==0:v.advance_one()
 v.refresh(0.)
 return ck(v.sim.ticks==1 and Versions.version(v.bots)==3 and Versions.controller(v.sim,v.bots),"actual fresh native tick1 actual model/controller")
func select_worker(b)->int:
 for id:int in v.sim.players[0].worker_ids:
  var a:Dictionary=v.sim.people[id]
  if a.hp<=0. or a.cargo!=0 or not v.visible_now(a.pos) or not v.sim._visible(0,a.pos) or not v.units.has(id):continue
  var p:Vector2=v.camera.unproject_position(v.units[id].global_position+Vector3.UP*.52)
  if not b._inside(v,p) or not b._world_point(v,p):continue
  var r:Dictionary=request(b,"world_tap_px",{"at":xy(p)})
  if r.accepted and v.picked_units()==[id]:return id
 return -1
func run():
 arm=OS.get_environment("VC_R198_ARM");lineage=3
 if arm!="new" or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:Dictionary=files()
 if not ck(initial.is_empty(),"actual isolated native storage empty") or not await open_actual():finish();return
 var old=NativeBridge.new(v,true);var b=Bridge.new(v,true)
 var exact_before:String=model_guard()
 var os:Dictionary=old.snapshot();var cs:Dictionary=b.snapshot()
 # Same actual one model, two read-only bridge snapshots only. Neither
 # bridge installed on the view. No second sim, save, mutation or fake data.
 if not ck(os==cs and not os.has("own_logistics_current") and model_guard()==exact_before,"actual default candidate packet exactly original and no telemetry"):old.dispose();b.dispose();finish();return
 old.qa_r273_command_prices=true;b.qa_r273_command_prices=true
 os=old.snapshot();cs=b.snapshot()
 if not ck(os==cs and not os.has("own_logistics_current") and model_guard()==exact_before,"actual price-enabled current candidate baseline exact, no logistics yet"):old.dispose();b.dispose();finish();return
 old.dispose();b.qa_r272_logistics_probe=true
 var q:Dictionary=b.snapshot()
 if not ck(q.has("own_logistics_current") and q.own_logistics_current.workers.is_empty() and q.own_logistics_current.events.is_empty() and model_guard()==exact_before,"actual explicit private telemetry empty before selection without model change"):b.dispose();finish();return
 var worker:int=select_worker(b)
 if not ck(worker>=0,"actual native raw own selected unloaded worker"):b.dispose();finish();return
 q=b.snapshot()
 if not ck(q.own_logistics_current.workers.size()==1 and q.own_logistics_current.workers[0].worker==worker and q.own_logistics_current.events.is_empty(),"actual selected-only current own telemetry"):b.dispose();finish();return
 var g=v.sim;var chosen:Dictionary={}
 for pile:Dictionary in g.stock:
  if pile.owner!=0 or pile.kind!=2 or pile.source>=0 or pile.left<=0 or not v.visible_now(pile.pos) or not g._visible(0,pile.pos):continue
  var screen:Vector2=v.camera.unproject_position(v.where(pile.pos))
  if not b._inside(v,screen) or not b._world_point(v,screen):continue
  var ray:Vector3=-v.camera.global_transform.basis.z;var ground:Vector3=v.ground_on_screen(screen)
  if v.stronghold_at(pile.pos,ground,ray)>=0 or v.facility_at(ground,ray)>=0:continue
  if g.people.values().any(func(a):return a.hp>0. and v.units.has(a.id) and v.units[a.id].visible and v.camera.unproject_position(v.units[a.id].position+Vector3.UP*.52).distance_to(screen)<22.):continue
  chosen={"stock":pile.id,"cell":pile.pos,"screen":screen};break
 if not ck(not chosen.is_empty(),"actual current finite iron target and original context clear"):b.dispose();finish();return
 var raw_events:Array=[]
 var signal_cb:Callable=func(seat_:int,worker_:int,kind_:int,amount_:int,crop_:int):
  if seat_==0 and worker_==worker:raw_events.append({"tick":g.ticks,"worker":worker_,"kind":kind_,"amount":amount_,"crop_origin":crop_})
 g.resource_deposited.connect(signal_cb)
 var ack:Dictionary=request(b,"world_tap_px",{"at":xy(chosen.screen)})
 if not ck(ack.accepted and g.people[worker].mode=="gather" and g.people[worker].job==chosen.stock,"actual native raw iron gather accepted"):b.dispose();finish();return
 var guard:String=model_guard();q=b.snapshot();var s:Dictionary=q.own_logistics_current
 if not ck(model_guard()==guard and s.workers.size()==1 and s.workers[0].stock==chosen.stock and s.workers[0].phase=="seek","actual exact selected current iron job, no observer mutation"):b.dispose();finish();return
 result["actual_gather_order"]={"worker":worker,"stock":chosen.stock,"native":s,"tick":g.ticks}
 var load:Dictionary={};var event:Dictionary={}
 for i:int in 300:
  v.advance_one();v.refresh(.05)
  guard=model_guard();q=b.snapshot();s=q.own_logistics_current
  if not ck(model_guard()==guard and s.workers.size()==1 and s.workers[0].worker==worker,"actual observer tick read-only selected worker only"):b.dispose();finish();return
  var a:Dictionary=g.people[worker];var row:Dictionary=s.workers[0]
  if not ck(row.cargo==a.cargo and row.material==a.material and row.phase==a.phase and row.entry==[g.players[0].entry.x,g.players[0].entry.y] and row.iron_deposited==g.players[0].deposited[2],"actual selected current worker logistics exact native fields"):b.dispose();finish();return
  if load.is_empty() and a.cargo>0 and a.material==2:
   load={"tick":g.ticks,"worker":worker,"cargo":a.cargo,"stock":a.job,"wire":row}
  if not raw_events.is_empty():
   if not ck(raw_events.size()==1 and not load.is_empty() and s.events.size()==1 and s.events[0].tick==raw_events[0].tick and s.events[0].worker==worker and s.events[0].kind==2 and s.events[0].amount==load.cargo and s.events[0].amount==raw_events[0].amount and s.events[0].stock==chosen.stock and s.events[0].crop_origin==-1 and s.events[0].bank_after==g.bank(0) and s.events[0].entry==row.entry and a.pos==g.players[0].entry,"actual selected-worker original iron deposit signal independently exact"):b.dispose();finish();return
   event=s.events[0];break
 if not ck(not load.is_empty() and not event.is_empty(),"actual selected worker iron deposit observed naturally"):b.dispose();finish();return
 result["actual_positive_cargo"]=load;result["actual_deposit"]=event;result["actual_original_signal"]=raw_events[0]
 g.resource_deposited.disconnect(signal_cb)
 var observer_cb:Callable=b._on_logistics_deposit
 if not ck(g.resource_deposited.is_connected(observer_cb),"actual telemetry observer originally connected"):b.dispose();finish();return
 b.qa_r272_logistics_probe=false;guard=model_guard();q=b.snapshot()
 if not ck(not q.has("own_logistics_current") and not g.resource_deposited.is_connected(observer_cb) and model_guard()==guard,"actual optout exact no telemetry and observer detached"):b.dispose();finish();return
 b.dispose()
 root.remove_child(h);h.queue_free();h=null;v=null;await frames(8)
 if not ck(not NewRoute.ordinary_active() and not g.resource_deposited.is_connected(observer_cb),"actual old ordinary world detached and no listener leak"):finish();return
 if not await open_actual():finish();return
 var fresh=Bridge.new(v,true);fresh.qa_r272_logistics_probe=true;q=fresh.snapshot()
 if not ck(not is_same(g,v.sim) and q.own_logistics_current.workers.is_empty() and q.own_logistics_current.events.is_empty() and files()==initial,"actual fresh independent session no carried telemetry or save"):fresh.dispose();finish();return
 fresh.dispose();finish()
