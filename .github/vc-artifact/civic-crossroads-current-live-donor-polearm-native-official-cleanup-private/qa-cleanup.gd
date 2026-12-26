extends SceneTree
## Run against isolated actual R164 product checkout plus R180 files, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Controller=preload("res://frontier_paid_village_opening.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
var failures:Array=[]
var checks:=0
var h
var v
var lineage:int=0
var actual_stock_rows:int=0
var paid_facts:Dictionary={}
var market_facts:Dictionary={}
var advanced_facts:Dictionary={}
var native_role_geometry:Array=[]
var actual_armour_stage:Dictionary={}
var opening_latch:Dictionary={}
var actual_close_stages:Array=[]
var actual_native_identity:Array=[]
var actual_role_moves:Array=[]
# QA owns the paid research observer until explicit orderly shutdown.
var cleanup_controller
var cleanup_scheduled:=false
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
func raw(name_:String,settle:bool=true)->bool:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled,"actual raw enabled "+name_):return false
 var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=r.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 if settle:await frames()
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
 if cleanup_scheduled:return
 cleanup_scheduled=true
 _finish_after_fixture_cleanup.call_deferred()
func _finish_after_fixture_cleanup():
 # Original controller stops after armour before its later ram/farm cleanup.
 # Disconnect ONLY its own actual deposit observation callable, not gameplay.
 var disconnected:=false
 if is_instance_valid(cleanup_controller):
  var held_model=cleanup_controller.g
  var held_callback:Callable=cleanup_controller.deposit_callback
  if is_instance_valid(held_model) and held_callback.is_valid() and held_model.resource_deposited.is_connected(held_callback):
   held_model.resource_deposited.disconnect(held_callback);disconnected=true
  cleanup_controller.deposit_callback=Callable()
  cleanup_controller.g=null
  held_callback=Callable();held_model=null;cleanup_controller=null
 if is_instance_valid(h):h.queue_free()
 h=null;v=null
 # Release the ended run coroutine locals and deferred scene deletion before
 # quitting. No simulation tick or source animation advances the game.
 await process_frame
 await process_frame
 var data={"checks":checks,"failures":failures,"lineage":lineage,"actual_stock_rows":actual_stock_rows,"native_only":true,"webgpu_rendered":false,"paid_facts":paid_facts,"market_facts":market_facts,"advanced_facts":advanced_facts,"native_role_geometry":native_role_geometry,"actual_armour_stage":actual_armour_stage,"opening_latch":opening_latch,"actual_close_stages":actual_close_stages,"actual_native_identity":actual_native_identity,"actual_role_moves":actual_role_moves,"actual_probe_deposit_observer_disconnected":disconnected,"actual_fixture_orderly_shutdown":true,"actual_product_scenario":false}
 var dest:=FileAccess.open(OS.get_environment("VC_R185_RECEIPT"),FileAccess.WRITE)
 if dest!=null:
  dest.store_string(JSON.stringify(data));dest.close()
 else:failures.append("actual receipt write failed")
 print("R185_NATIVE_RESULT ",JSON.stringify(data))
 quit(0 if failures.is_empty() else 1)
func request(b,typ:String,id:int,extra:Dictionary={})->Dictionary:
 var q={"schema":Bridge.PROTOCOL,"type":typ,"session":b.session(),"request_id":id}
 q.merge(extra,true)
 return b.dispatch(JSON.stringify(q))
func token(s:Dictionary,action:String)->String:
 for c:Dictionary in s.hud.lifecycle_commands:
  if c.action==action:return c.token
 return ""
func life(b,action:String,id:int)->Dictionary:
 var snap:Dictionary=b.snapshot();var t:=token(snap,action)
 if not ck(not t.is_empty(),"actual currently visible lifecycle "+action):return {}
 var r:Dictionary=request(b,"lifecycle",id,{"token":t})
 ck(r.accepted,"actual native button callback "+action)
 return r
func _without_source(p:Dictionary)->Dictionary:
 var q:Dictionary=p.duplicate(true);q.erase("sequence")
 for row:Dictionary in q.actors:row.erase("actual_armour_source")
 return q
func capture_current_identity(g,b,label:String)->Dictionary:
 # No await between off/on same-frame snapshots. All other fields exact.
 b.qa_actual_current_armour_source=false
 var old:Dictionary=b.snapshot()
 b.qa_actual_current_armour_source=true
 var new:Dictionary=b.snapshot()
 if not ck(old.active and new.active and old.tick==new.tick and _without_source(old)==_without_source(new),"same exact native packet default-off/on except source field and sequence "+label):return {}
 var found:Array=[]
 for row:Dictionary in new.actors:
  if row.kind!="armour":
   if row.has("actual_armour_source"):ck(false,"non-armour source leaked");return {}
   continue
  var actor:Dictionary=g.people[row.id]
  var visible:bool=v.visible_now(actor.pos) and g._visible(v.seat,actor.pos)
  if not visible:
   if row.has("actual_armour_source"):ck(false,"noncurrent licensed source leaked");return {}
   continue
  var source:Dictionary=row.get("actual_armour_source",{})
  if not ck(not source.is_empty() and source.id==row.id and source.team==row.team and source.triangles==6199 and source.skin_binds==17 and source.actual_source_path=="res://art/frontier_donor/man-at-arms.glb" and source.clip==row.visual.clip and source.texture_variant==("warden-atlas" if row.team==0 else "original-atlas"),"actual visible licensed source identity and same native pose "+label):return {}
  if row.team==1 and not g.allied(v.seat,row.seat):
   if not ck(not row.has("hp") and not row.has("mode") and not row.has("cargo_amount"),"actual enemy private model fields not leaked"):return {}
  found.append(row)
 var seen_ids:Array=found.map(func(r):return r.id)
 for a:Dictionary in g.people.values():
  if a.kind!="armour" or a.hp<=0.0:continue
  if v.visible_now(a.pos) and g._visible(v.seat,a.pos):
   if not ck(a.id in seen_ids,"every exact current paid actor receives real source row"):return {}
  else:
   if not ck(a.id not in seen_ids,"no noncurrent paid actor source row"):return {}
 var disk_path:String=OS.get_environment("VC_ROLE_NATIVE_IDENTITY_DIR").path_join(label+".json")
 var f:=FileAccess.open(disk_path,FileAccess.WRITE)
 if not ck(f!=null,"actual scoped native packet output "+label):return {}
 f.store_string(JSON.stringify(new));f.close()
 actual_native_identity.append({"label":label,"tick":new.tick,"sequence":new.sequence,"session":new.session,"source_rows":found,"actual_same_default_off_authority":true,"packet_sha256":FileAccess.get_sha256(disk_path)})
 return {"rows":found,"packet":new}
func _candidate_goal_less(x:Vector2i,y:Vector2i)->bool:
 var dx:int=v.sim.map.distance(x-v.sim.players[0].entry)
 var dy:int=v.sim.map.distance(y-v.sim.players[0].entry)
 if dx!=dy:return dx<dy
 if x.x!=y.x:return x.x<y.x
 return x.y<y.y
func capture_two_variants(g,ids:Array)->bool:
 if not ck(ids.size()==4 and ids.all(func(id):return g.people.has(id) and g.people[id].kind=="armour" and g.people[id].hp==145.),"actual paid original four armour"):return false
 v.refresh(0.);await frames(8);v.refresh(0.)
 var b=Bridge.new(v,true)
 var first:Dictionary=capture_current_identity(g,b,"paid-before-contact")
 if first.is_empty():b.dispose();return false
 if not ck(first.rows.any(func(r):return r.team==0 and r.id==ids[0]) and not first.rows.any(func(r):return r.team==1),"genuine starting own current source and enemy hidden negative"):b.dispose();return false
 var own:int=ids[0]
 var enemy:int=ids[2]
 if not ck(g.players[g.people[own].seat].team==0 and g.players[g.people[enemy].seat].team==1,"actual roster own/opposing factions"):b.dispose();return false
 var centre:Vector2i=g.outposts[0].pos
 var candidates:Array=g.map.area(centre,6).filter(func(c):return g._free(c))
 candidates.sort_custom(_candidate_goal_less)
 var own_goal:=Vector2i(99999,99999)
 for goal:Vector2i in candidates:
  if g.order_move(0,own,goal):
   own_goal=goal;actual_role_moves.append({"actor":own,"seat":0,"goal":[goal.x,goal.y],"tick":g.ticks,"accepted":true});break
 if not ck(own_goal!=Vector2i(99999,99999),"actual ordinary own movement to central candidate"):b.dispose();return false
 var enemy_goal:=Vector2i(99999,99999)
 for goal:Vector2i in candidates:
  var distance:int=g.map.distance(goal-own_goal)
  if distance<4 or distance>6 or not g._free(goal):continue
  if g.order_move(g.people[enemy].seat,enemy,goal):
   enemy_goal=goal;actual_role_moves.append({"actor":enemy,"seat":int(g.people[enemy].seat),"goal":[goal.x,goal.y],"tick":g.ticks,"accepted":true});break
 if not ck(enemy_goal!=Vector2i(99999,99999),"actual ordinary opposing movement no duplicated accepted action"):b.dispose();return false
 var start:int=g.ticks;var found:=false
 for i:int in 2400:
  if g.winner>=0 or g.people[own].hp<=0.0 or g.people[enemy].hp<=0.0:break
  g.advance_ticks(1)
  if i%10!=0 and i!=2399:continue
  v.refresh(0.)
  if not (v.visible_now(g.people[enemy].pos) and g._visible(0,g.people[enemy].pos)):continue
  var contact:Dictionary=capture_current_identity(g,b,"current-contact-both-factions")
  if contact.is_empty():b.dispose();return false
  found=contact.rows.any(func(r):return r.id==own and r.team==0) and contact.rows.any(func(r):return r.id==enemy and r.team==1)
  break
 if not ck(found and g.ticks>start,"actual ordinary movement reveals both native source variants, no artificial sight"):b.dispose();return false
 # Actual both visible current source rows, opposite faction private fields still absent.
 b.dispose();return true
func run():
 lineage=int(OS.get_environment("VC_R185_LINEAGE"))
 if lineage!=3 or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:=files()
 var profile:String=ProjectSettings.globalize_path("user://").simplify_path()
 var data_home:String=OS.get_environment("XDG_DATA_HOME").simplify_path()
 if not ck(not data_home.is_empty() and profile.begins_with(data_home+"/") and DirAccess.open("user://")!=null and initial.is_empty(),"fresh readable isolated saves under dedicated XDG"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 var title_bridge=Bridge.new(v,true)
 ck(not title_bridge.snapshot().active,"title scope denied")
 title_bridge.dispose()
 if not await raw("NewPockets4"):finish();return
 var mode:String="CrossroadsNewTimber" if lineage==3 else "CrossroadsNewStandard"
 # Raw final variant tap, no extra four settling frames. The actual
 # product explicitly owns an opening-frame latch with processing off.
 if not await raw(mode,false):finish();return
 var caught:=false
 for i:int in 1200:
  if v.opening_frame_pending:
   caught=true;break
  if ready():break
  await process_frame
 opening_latch={"caught_actual_opening_pending":caught,"tick_at_latch":int(v.sim.ticks) if not v.title_active else -1,"view_processing_at_latch":v.is_processing(),"scene_paused_before":paused}
 if not ck(caught and not v.title_active and v.sim.ticks==0 and not v.is_processing() and not paused,"actual opening-frame latch before first model tick"):finish();return
 # Pause scene processing, not simulation state; the product's two-frame
 # projection coroutine still finishes on process_frame signals. Never
 # change tick/clock/model or call private start/advance to manufacture.
 paused=true
 var settled:bool=await wait_for(ready)
 opening_latch["settled_while_paused"]=settled;opening_latch["tick_after_settle"]=v.sim.ticks;opening_latch["view_processing_after_settle"]=v.is_processing()
 v.set_process(false);paused=false
 if not ck(settled and v.sim.ticks==0 and not v.is_processing(),"genuine ordinary opening settled, no model tick started"):finish();return
 v.refresh(0.)
 var g=v.sim
 if not ck(Versions.version(v.bots)==lineage and Versions.controller(g,v.bots),"exact live model + AI lineage"):finish();return
 ck(v._web_render_bridge==null,"default native presentation no Web host")
 if not ck(g.ticks==0 and g.sites.is_empty(),"pristine same exact ordinary actual Timber product opening"):finish();return
 # Real before screenshot (tick0), then actual controlled paid prelude.
 await RenderingServer.frame_post_draw
 var initial_img:Image=root.get_texture().get_image()
 if not ck(initial_img!=null and initial_img.get_size()==Vector2i(844,390) and initial_img.save_png(OS.get_environment("VC_R210_PRELUDE_PNG"))==OK,"actual native before paid prelude screenshot"):finish();return
 var prelude_controller:=Controller.new(g)
 cleanup_controller=prelude_controller
 var paid_ok:=prelude_controller.run()
 paid_facts={"orders":prelude_controller.orders,"completion":prelude_controller.completion,"deposits":prelude_controller.used_stock_deposit,"failure":prelude_controller.failures,"ticks":g.ticks,"bank":g.bank(0),"centers":prelude_controller.centers,"actual_no_AI_before_opening":true}
 if not ck(paid_ok and g.ticks==350 and g.sites.size()==8 and g.bank(0)==[219,115,64] and prelude_controller.failures.is_empty(),"actual paid four-seat opening exact qualified tick350, real8 sites and earned bank"):finish();return
 var known:Array=[[219,115,64],[104,120,40]]
 for p:Dictionary in g.players:
  var seat:int=p.seat
  ck(p.bank==known[0] and p.deposited==known[1] and p.worker_ids.size()==7 and p.troop_ids.size()==2,"actual equal paid opening per-seat bank/deposit and original roster")
 for id:int in g.sites.size():
  var site:Dictionary=g.sites[id]
  ck(site.done and site.hp==(180.0 if site.kind=="housing" else 220.0) and g.site_footprint(site.kind,site.pos).all(func(c):return g.blockers.has(c)),"real completed paid site and authoritative blocker cells")
 var market_ok:bool=prelude_controller.run_market_after_paid()
 market_facts={"age_orders":prelude_controller.age_orders,"orders":prelude_controller.orders.filter(func(o):return o.kind=="market"),"completion":prelude_controller.completion,"deposits":prelude_controller.used_stock_deposit,"final_accounting":prelude_controller.market_final_accounting,"failure":prelude_controller.failures,"ticks":g.ticks,"actual_no_AI_before_opening":true}
 if not ck(market_ok and g.sites.size()==12 and prelude_controller.failures.is_empty() and prelude_controller.age_orders.size()==4 and prelude_controller.market_final_accounting.size()==4,"genuine ordinary paid market and AgeII four-seat completion"):finish();return
 for p:Dictionary in g.players:ck(p.age==2 and g.market_count(p.seat)==1,"actual one legal completed market after earned AgeII")
 for id:int in range(8,12):
  var site:Dictionary=g.sites[id]
  ck(site.kind=="market" and site.owner==id-8 and site.done and site.hp==185.0 and g.site_footprint(site.kind,site.pos).size()==21 and g.site_footprint(site.kind,site.pos).all(func(c):return g.blockers.has(c)),"actual paid market exact full occupied blockers")
 var armour_ok:bool=prelude_controller.run_advanced_armour_after_market()
 if not ck(armour_ok and prelude_controller.advanced_units.get("armour",[]).size()==4 and g.ticks==866,"actual exact ordinary paid four armour completed at866"):finish();return
 advanced_facts={"actual_armour_train_and_complete":prelude_controller.advanced_orders.duplicate(true),"actual_armour_ids":prelude_controller.advanced_units["armour"].duplicate(),"actual_tick":g.ticks}
 var fees:Array=prelude_controller.advanced_orders.filter(func(o):return o.kind=="train_armour")
 if not ck(fees.size()==4 and fees.all(func(o):return o.accepted and o.post_bank==[o.pre_bank[0]-55,o.pre_bank[1]-18,o.pre_bank[2]-32]),"four actual original paid armour costs exact"):finish();return
 if not await capture_two_variants(g,prelude_controller.advanced_units["armour"]):finish();return
 ck(files()==initial,"actual source opt-in and ordinary movement preserve storage")
 finish()
