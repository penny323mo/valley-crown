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
var actual_market_camera_pair:Dictionary={}
var camera_orders:Array=[]
var request_id:int=0
var opening_latch:Dictionary={}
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
 var data={"checks":checks,"failures":failures,"lineage":lineage,"actual_stock_rows":actual_stock_rows,"native_only":true,"webgpu_rendered":false,"paid_facts":paid_facts,"market_facts":market_facts,"advanced_facts":advanced_facts,"native_role_geometry":native_role_geometry,"actual_market_camera_pair":actual_market_camera_pair,"camera_orders":camera_orders,"actual_current_native_paid_market_before_advanced_training":true,"opening_latch":opening_latch,"actual_product_scenario":false}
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
func model_guard()->String:
 var g=v.sim
 return Marshalls.raw_to_base64(var_to_bytes({"tick":g.ticks,"people":g.people,"sites":g.sites,"stock":g.stock,"players":g.players,"blockers":g.blockers,"bfs_epoch":g._bfs_epoch,"bfs_seen":g._bfs_seen,"bfs_target":g._bfs_target,"bfs_parent":g._bfs_parent,"files":files()})).sha256_text()
func camera_order(b,pan:Vector2,zoom:float)->bool:
 request_id+=1
 var before:String=model_guard()
 var r:Dictionary=request(b,"camera",request_id,{"pan":[pan.x,pan.y],"zoom":zoom})
 camera_orders.append({"pan":[pan.x,pan.y],"zoom":zoom,"accepted":r.get("accepted",false),"reason":r.get("reason",""),"actual_camera_size":v.camera.size})
 return ck(r.get("accepted",false) and model_guard()==before,"actual ordinary native camera command/model unchanged")
func capture_market(b,label:String,sz:float,expected_tick:int)->Dictionary:
 v.refresh(0.);await frames(4);v.refresh(0.)
 var s:Dictionary=b.snapshot(true)
 if not ck(s.tick==expected_tick and s.lineage==3 and s.seat==0 and s.active and absf(float(s.view.orthographic_size)-sz)<.0001 and not v.staff_overview,"actual native market camera size/typed ordinary model "+label):return {}
 if not ck(s.actors.all(func(a):return str(a.kind) in ["worker","spear","bow"]) and not s.has("outpost_stock_presentation") and not s.has("native_ridge_art_current") and not s.has("ash_settlement_authority"),"actual original supported role roster and no advanced actor trained"):return {}
 var g=v.sim
 var rows:Array=s.settlement_authority.rows.filter(func(x):return x.kind=="market")
 if not ck(rows.size()==2 and rows[0].key=="site:8" and rows[1].key=="site:9","actual two visible Warden complete market authority rows"):return {}
 for row:Dictionary in rows:
  var site:Dictionary=g.sites[row.id]
  var cells:Array=g.site_footprint(site.kind,site.pos)
  if not ck(row.team==0 and row.complete and site.done and site.hp==185. and cells.size()==21 and row.cells.size()==21,"actual paid market site/mask/current authority "+row.key):return {}
  var seen:Dictionary={}
  for q:Array in row.cells:
   var cell:=Vector2i(q[0],q[1])
   if not ck(cell in cells and not seen.has(cell) and g.blockers.has(cell) and v.visible_now(cell) and g._visible(0,cell),"actual original occupied and current market cell"):return {}
   seen[cell]=true
 var data:String=JSON.stringify(s)
 var dest:String=OS.get_environment("VC_R285_OUT").path_join(label+".json")
 var file:=FileAccess.open(dest,FileAccess.WRITE)
 if not ck(file!=null and data.to_utf8_buffer().size()<2000000,"actual bounded native packet writable"):return {}
 file.store_string(data);file.close()
 if not ck(FileAccess.get_sha256(dest)==data.sha256_text(),"actual native packet SHA "+label):return {}
 actual_market_camera_pair[label]={"bytes":data.to_utf8_buffer().size(),"sha256":FileAccess.get_sha256(dest),"tick":s.tick,"sequence":s.sequence,"session":s.session,"view":s.view,"market_rows":rows,"native_only":true,"no_native_png_headless":true}
 return s
func run():
 lineage=int(OS.get_environment("VC_R185_LINEAGE"))
 if lineage not in [2,3] or not OS.get_cmdline_user_args().is_empty():quit(2);return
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
 # Controlled paid prelude using existing actual ordinary model; headless native packet only, no fake visual.
 var prelude_controller:=Controller.new(g)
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
 if not ck(failures.is_empty() and prelude_controller.advanced_orders.is_empty() and prelude_controller.advanced_units.is_empty(),"all ordinary paid market complete before any advanced role order"):finish();return
 var actual_tick:int=g.ticks
 prelude_controller=null
 v.refresh(0.);await frames(8);v.refresh(0.)
 if not ck(v.facilities.has(8) and v.facilities.has(9) and g.ticks==actual_tick and absf(v.camera.size-29.)<.0001,"actual native completed market source normal camera initial size"):finish();return
 var b=Bridge.new(v,true)
 b.qa_r190_count_art=true;b.qa_r216_nonwood_art=true
 var before:String=model_guard()
 var first:Dictionary=b.snapshot(true)
 var own:Array=first.settlement_authority.rows.filter(func(x):return x.key=="site:8" and x.kind=="market" and x.complete)
 if not ck(own.size()==1 and own[0].cells.size()==21,"actual own completed market current before native pan"):b.dispose();finish();return
 var target:=Vector2i(own[0].cell[0],own[0].cell[1])
 var rect:Rect2=v.get_viewport().get_visible_rect()
 var center:Vector2=rect.get_center()
 for i:int in 12:
  var d:Vector2=v.camera.unproject_position(v.where(target))-center
  if d.length()<2.:break
  d.x=clampf(d.x,-rect.size.x*.9,rect.size.x*.9);d.y=clampf(d.y,-rect.size.y*.9,rect.size.y*.9)
  if not camera_order(b,d,1.):b.dispose();finish();return
  await frames(3)
 if not ck(v.camera.unproject_position(v.where(target)).distance_to(center)<2. and model_guard()==before,"actual normal 29m camera centered on real paid market, model exact"):b.dispose();finish();return
 var normal:Dictionary=await capture_market(b,"normal",29.,actual_tick)
 if normal.is_empty():b.dispose();finish();return
 if not camera_order(b,Vector2.ZERO,.5) or not camera_order(b,Vector2.ZERO,12./float(v.camera.size)):b.dispose();finish();return
 if not ck(v.camera.unproject_position(v.where(target)).distance_to(center)<2. and model_guard()==before,"actual close 12m camera centered on real paid market, model exact"):b.dispose();finish();return
 var close:Dictionary=await capture_market(b,"close",12.,actual_tick)
 if close.is_empty():b.dispose();finish();return
 for k:String in ["tick","session","sites","keeps","stocks","flags","settlement_authority","stock_art_current","nonwood_stock_art_current","terrain"]:
  ck(normal.get(k)==close.get(k),"actual same native paid state/current authority both cameras "+k)
 ck(normal.hud.bank==close.hud.bank and model_guard()==before and files()==initial,"actual no model/resource/save mutation by camera")
 var na:Array=normal.actors.duplicate(true);var ca:Array=close.actors.duplicate(true)
 for x:Dictionary in na:x.erase("visual")
 for x:Dictionary in ca:x.erase("visual")
 ck(na==ca,"actual same actor state both cameras; original visual pose samples may vary")
 b.dispose();h.queue_free();await frames(8)
 finish()
