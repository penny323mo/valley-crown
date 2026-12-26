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
 var data={"checks":checks,"failures":failures,"lineage":lineage,"actual_stock_rows":actual_stock_rows,"native_only":true,"webgpu_rendered":false,"paid_facts":paid_facts,"market_facts":market_facts,"advanced_facts":advanced_facts,"native_role_geometry":native_role_geometry,"actual_armour_stage":actual_armour_stage,"opening_latch":opening_latch,"actual_close_stages":actual_close_stages,"actual_product_scenario":false,"actual_ash_source_matrix":ash_source_matrix,"actual_ash_captured":captured,"actual_ordinary_scout_orders":scout_orders,"actual_wire_samples":wire_samples,"actual_retreat_orders":retreat_orders,"actual_partial_key":partial_key}
 var dest:=FileAccess.open(OS.get_environment("VC_R185_RECEIPT"),FileAccess.WRITE)
 if dest!=null:
  dest.store_string(JSON.stringify(data));dest.close()
 else:failures.append("actual receipt write failed")
 print("R185_NATIVE_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"actual_ash_captured_roles":captured.keys(),"public":false}))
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
var ash_source_matrix:Dictionary={}
var source_capture
var authority
var captured:Dictionary={}
var scout_orders:Array=[]
var wire_bridge
var wire_request_id:int=900
var wire_samples:Array=[]
var retreat_orders:Array=[]
var partial_key:String=""
var close_camera:bool=true
func wire_normalized(s:Dictionary)->Dictionary:
 var q:Dictionary=s.duplicate(true)
 q.erase("sequence");q.erase("ash_settlement_authority")
 if q.has("actors"):q.actors=comparable_actors(q.actors)
 return q
func wire_probe(g,tag:String,out:String,expect_key:String="",absent_key:String="")->bool:
 wire_bridge.qa_r280_ash_settlement_art=false
 var off:Dictionary=wire_bridge.snapshot()
 wire_bridge.qa_r280_ash_settlement_art=true
 var on:Dictionary=wire_bridge.snapshot()
 if not ck(not off.has("ash_settlement_authority") and on.has("ash_settlement_authority") and on.active and off.active and on.sequence==off.sequence+1 and on.session==off.session and on.tick==g.ticks and wire_normalized(off)==wire_normalized(on),"actual same native current wire default-off exact packet parity "+tag):return false
 var expected:Dictionary=authority.capture(v)
 var a:Dictionary=on.ash_settlement_authority
 if not ck(a==expected and a.eligible and a.actual_full_current_only and not a.public,"actual wire exact same current native helper "+tag):return false
 for site:Dictionary in on.sites:
  if site.done and not ck(not site.has("construction_art_pose"),"actual merged V3 no graphical build work for completed site"):return false
 var keys:Array=[]
 for r:Dictionary in a.rows:
  keys.append(r.key)
  var cells:Array=[]
  for c:Array in r.cells:cells.append(Vector2i(c[0],c[1]))
  var wire_row:Dictionary={}
  for x:Dictionary in (on.keeps if r.kind=="town_center" else on.sites):
   if x.id==r.id:wire_row=x;break
  if not ck(r.team==1 and r.complete and not wire_row.is_empty() and wire_row.team==1 and wire_row.world==r.pose.world and absf(float(wire_row.yaw)-float(r.pose.yaw))<.00001 and cells.all(func(c):return g._visible(0,c) and v.visible_now(c)),"wire actual only opaque source-complete full current cell mask "+r.key):return false
 if not expect_key.is_empty() and not ck(keys.has(expect_key),"actual source selected wire admission "+expect_key):return false
 if not absent_key.is_empty() and not ck(not keys.has(absent_key),"actual no partial source wire leak "+absent_key):return false
 if tag in ["home-before-scout","home-after-retreat"] and not ck(keys.is_empty(),"actual no hidden enemy source wire "+tag):return false
 var pre:String="wire-"+tag
 if not ck(write_json(out.path_join(pre+"-off.json"),off) and write_json(out.path_join(pre+"-on.json"),on),"actual raw off/on wire frame preservation "+tag):return false
 wire_samples.append({"tag":tag,"tick":g.ticks,"session":on.session,"off_sequence":off.sequence,"on_sequence":on.sequence,"keys":keys,"expected_key":expect_key,"absent_key":absent_key,"off_sha256":FileAccess.get_sha256(out.path_join(pre+"-off.json")),"on_sha256":FileAccess.get_sha256(out.path_join(pre+"-on.json"))})
 return true
func retreat_current(g,controller,ids:Array,opponent:int,out:String)->bool:
 var used:Dictionary={}
 var home:Vector2i=g.players[0].entry
 var choices:Array=g.map.area(home,7).filter(func(c):return g._free(c))
 choices.sort_custom(func(a,b):return g.map.distance(a-home)<g.map.distance(b-home) or (g.map.distance(a-home)==g.map.distance(b-home) and (a.y<b.y or (a.y==b.y and a.x<b.x))))
 for id:int in ids:
  if not g.people.has(id) or g.people[id].hp<=0.:continue
  var ok:bool=false;var attempts:int=0
  for d:Vector2i in choices:
   if used.has(d):continue
   attempts+=1
   if attempts>12:break
   var bank:Array=g.bank(0).duplicate();var tick:int=g.ticks
   ok=g.order_move(0,id,d)
   if not ck(g.bank(0)==bank and g.ticks==tick,"actual ordinary retreat no debit/tick injection"):return false
   if not ok:continue
   used[d]=true;retreat_orders.append({"actor":id,"destination":[d.x,d.y],"tick":tick,"accepted":true});break
  if not ck(ok,"actual ordinary live scout returns home"):return false
 if not ck(not retreat_orders.is_empty(),"actual bounded retreat roster"):return false
 var targets:Array=ash_targets(g,opponent)
 for i:int in 1200:
  if partial_key.is_empty():
   for q:Dictionary in targets:
    if g._visible(0,q.center) and not ash_full(g,q.cells):
     v.refresh(0.);await frames(3);v.refresh(0.)
     if not v.visible_now(q.center):continue
     if not await wire_probe(g,"partial-centre-current",out,"",q.key):return false
     partial_key=q.key;break
  if targets.all(func(q):return not ash_full(g,q.cells)) and authority.capture(v).rows.is_empty():
   v.refresh(0.);await frames(3);v.refresh(0.)
   if authority.capture(v).rows.is_empty() and not partial_key.is_empty():
    return await wire_probe(g,"home-after-retreat",out)
  if not controller.adv_tick():return false
 return ck(false,"actual full-current retreat and centre-visible partial negative not both naturally witnessed")
func ash_full(g,cells:Array)->bool:
 return cells.all(func(c):return g._visible(0,c))
func ash_targets(g,opponent:int)->Array:
 var rows:Array=[{"key":"keep:"+str(opponent),"id":opponent,"kind":"town_center","center":g.players[opponent].keep,"cells":g.civic_keep_footprint(opponent)}]
 for i:int in g.sites.size():
  var s:Dictionary=g.sites[i]
  if s.owner==opponent and s.done and s.hp>0.0 and s.kind in ["housing","barracks","market"] and not s.get("legacy_pad",false):
   rows.append({"key":"site:"+str(i),"id":i,"kind":s.kind,"center":s.pos,"cells":g.site_footprint(s.kind,s.pos)})
 return rows
func write_json(path_:String,q:Dictionary)->bool:
 if FileAccess.file_exists(path_):return false
 var f:=FileAccess.open(path_,FileAccess.WRITE)
 if f==null:return false
 f.store_string(JSON.stringify(q));f.close()
 return true
func comparable_actors(rows:Array)->Array:
 var result:Array=rows.duplicate(true)
 for a:Dictionary in result:
  if a.has("visual") and a.visual is Dictionary:a.visual.erase("phase")
 return result
func source_row(g,target:Dictionary,out:String)->bool:
 v.refresh(0.);await frames(4);v.refresh(0.)
 var actual_tick:int=g.ticks
 var before:Dictionary=authority.capture(v)
 var rows:Array=before.rows.filter(func(r):return r.key==target.key)
 if not ck(rows.size()==1 and rows[0].team==1 and rows[0].complete and rows[0].cells.size()==target.cells.size(),"actual full-current enemy source row after honest sight "+target.key):return false
 var row:Dictionary=rows[0]
 var b=wire_bridge
 var snap0:Dictionary=b.snapshot()
 var zoom_orders:Array=[]
 if close_camera:
  for k:int in 4:
   if absf(v.camera.size-12.)<.0001:break
   var old_size:float=v.camera.size
   wire_request_id+=1
   var zoom_reply:Dictionary=request(b,"camera",wire_request_id,{"pan":[0.,0.],"zoom":.5})
   if not ck(zoom_reply.accepted and g.ticks==actual_tick and absf(v.camera.size-maxf(12.,old_size*.5))<.0001,"actual native bounded camera zoom to true 12m"):return false
   zoom_orders.append({"request_id":wire_request_id,"before":old_size,"after":v.camera.size,"accepted":true,"tick":g.ticks})
   await frames(3)
  if not ck(absf(v.camera.size-12.)<.0001,"actual true 12m native camera source witness"):return false
 var point:=Vector3(float(row.pose.world[0]),float(row.pose.world[1]),float(row.pose.world[2]))
 var vp:Rect2=v.get_viewport().get_visible_rect()
 var camera_orders:Array=[]
 for k:int in 14:
  var d:Vector2=v.camera.unproject_position(point)-vp.get_center()
  if d.length()<2.:break
  d.x=clampf(d.x,-vp.size.x*.9,vp.size.x*.9);d.y=clampf(d.y,-vp.size.y*.9,vp.size.y*.9)
  wire_request_id+=1
  var reply:Dictionary=request(b,"camera",wire_request_id,{"pan":[d.x,d.y],"zoom":1.})
  if not ck(reply.accepted,"actual native camera pan to revealed Ash source"):return false
  camera_orders.append({"pan":[d.x,d.y],"accepted":true,"tick":g.ticks})
  await frames(3)
 var packet:Dictionary=b.snapshot()
 if not ck(v.camera.unproject_position(point).distance_to(vp.get_center())<2. and g.ticks==actual_tick and packet.terrain==snap0.terrain and packet.sites==snap0.sites and packet.ash_settlement_authority==before and comparable_actors(packet.actors)==comparable_actors(snap0.actors) and packet.keeps==snap0.keeps and packet.hud.bank==snap0.hud.bank and authority.capture(v)==before and not v.staff_overview,"actual native current source and camera no model/fog edits"):return false
 var prefix:String="ash-"+str(row.kind)+"-"+str(row.id)
 await RenderingServer.frame_post_draw
 var img:Image=root.get_texture().get_image()
 if not ck(img!=null and img.get_size()==Vector2i(844,390) and img.save_png(out.path_join(prefix+"-native.png"))==OK,"actual native original frame"):return false
 if not ck(write_json(out.path_join(prefix+"-native-packet.json"),packet) and write_json(out.path_join(prefix+"-native-authority.json"),before),"separate genuine native packet and read-only authority observation"):return false
 if not source_capture.capture(v,packet,row,out):return ck(false,"actual source geometry/material carrier capture HOLD "+row.key)
 var after:Dictionary=b.snapshot()
 var p0:Dictionary=packet.duplicate(true);p0.erase("sequence");p0.actors=comparable_actors(p0.actors)
 var p1:Dictionary=after.duplicate(true);p1.erase("sequence");p1.actors=comparable_actors(p1.actors)
 if not ck(p0==p1 and authority.capture(v)==before and g.ticks==actual_tick,"actual source capture pure native view/model/fog"):return false
 captured[row.key]={"kind":row.kind,"id":row.id,"tick":actual_tick,"actual_packet_sha256":FileAccess.get_sha256(out.path_join(prefix+"-native-packet.json")),"actual_authority_sha256":FileAccess.get_sha256(out.path_join(prefix+"-native-authority.json")),"actual_native_png_sha256":FileAccess.get_sha256(out.path_join(prefix+"-native.png")),"actual_camera_orders":camera_orders,"actual_native_zoom_orders":zoom_orders,"actual_native_close":close_camera,"actual_actor_animation_phase_not_static_source_claim":true}
 return await wire_probe(g,"current-"+row.kind,out,row.key)
func scout_target(g,controller,ids:Array,target:Dictionary)->bool:
 if ash_full(g,target.cells):return true
 var uncovered:Array=target.cells.duplicate()
 var choices:Array=g.map.area(target.center,7).filter(func(c):return g._free(c))
 var used:Dictionary={};var issued:int=0
 for id:int in ids:
  if uncovered.is_empty():break
  if not g.people.has(id):continue
  var a:Dictionary=g.people[id]
  if a.seat!=0 or a.hp<=0.0:continue
  var start:Vector2i=a.pos
  choices.sort_custom(func(x,y):
   var cx:int=uncovered.filter(func(c):return g.map.distance(c-x)<=8).size()
   var cy:int=uncovered.filter(func(c):return g.map.distance(c-y)<=8).size()
   if cx!=cy:return cx>cy
   var dx:int=g.map.distance(x-start);var dy:int=g.map.distance(y-start)
   return dx<dy or (dx==dy and (x.y<y.y or (x.y==y.y and x.x<y.x))))
  var attempts:int=0
  for c:Vector2i in choices:
   if used.has(c) or uncovered.all(func(q):return g.map.distance(c-q)>8):continue
   attempts+=1
   if attempts>12:break
   var bank:Array=g.bank(0).duplicate();var tick:int=g.ticks
   var ok:bool=g.order_move(0,id,c)
   if not ck(g.bank(0)==bank and g.ticks==tick,"ordinary scout order no debit/tick injection"):return false
   if not ok:continue
   used[c]=true;issued+=1
   scout_orders.append({"actor":id,"tick":tick,"destination":[c.x,c.y],"accepted":true,"source_target_key":target.key,"rejected_before":attempts-1})
   uncovered=uncovered.filter(func(q):return g.map.distance(c-q)>8)
   break
 if not ck(issued>0,"actual ordinary scout move accepted"):return false
 for i:int in 1200:
  if ash_full(g,target.cells):
   v.refresh(0.);await frames(3);v.refresh(0.)
   if target.cells.all(func(c):return v.visible_now(c) and g._visible(0,c)):return true
  if not controller.adv_tick():return false
 return ck(false,"actual whole enemy paid mask did not become current by real bounded scout path "+target.key)
func run_source(g,controller,horse:int,opponent:int,out:String)->bool:
 var ids:Array=[horse]
 for id:int in g.players[0].troop_ids:
  if id!=horse and g.people.has(id) and g.people[id].hp>0.0:ids.append(id)
 if not ck(ids.size()>=2,"actual own ordinary paid/live scout roster"):return false
 wire_bridge=Bridge.new(v,true)
 wire_bridge.qa_r190_count_art=true;wire_bridge.qa_r216_nonwood_art=true
 wire_bridge.qa_r273_command_prices=true;wire_bridge.qa_r272_logistics_probe=true
 wire_bridge.qa_construction_source_art_v2=true
 wire_bridge.qa_construction_progress_art_v3=true
 if not ck(wire_bridge._construction_progress_art_v3_enabled(),"actual merged V3 and Ash simultaneous native opt-ins"):return false
 wire_bridge.qa_r198_grand_slots=true
 v.refresh(0.);await frames(3);v.refresh(0.)
 if not await wire_probe(g,"home-before-scout",out):return false
 var targets:Array=ash_targets(g,opponent)
 if not ck(targets.size()==4 and targets.map(func(x):return x.kind).has("town_center") and targets.map(func(x):return x.kind).has("housing") and targets.map(func(x):return x.kind).has("barracks") and targets.map(func(x):return x.kind).has("market"),"actual complete Ash four-role sources after lawful market"):return false
 while captured.size()<4:
  var remain:Array=targets.filter(func(q):return not captured.has(q.key))
  var actor_pos:Vector2i=g.people[horse].pos if g.people.has(horse) else g.players[0].entry
  remain.sort_custom(func(a,b):return g.map.distance(a.center-actor_pos)<g.map.distance(b.center-actor_pos))
  var target:Dictionary=remain[0]
  if not await scout_target(g,controller,ids,target):return false
  # Capture every genuinely fully-current target. Never reveal or flip seat.
  for q:Dictionary in remain:
   if not ash_full(g,q.cells):continue
   if not await source_row(g,q,out):return false
  if not captured.has(target.key):return ck(false,"target lost full current before authentic capture")
 if not await retreat_current(g,controller,ids,opponent,out):return false
 ash_source_matrix=source_capture.finish()
 ash_source_matrix.merge({"native_target_seat":opponent,"actual_captured":captured,"actual_scout_orders":scout_orders,"actual_market_paid_current":true,"actual_controlled_native_not_live_browser":true,"actual_wire_samples":wire_samples,"actual_retreat_orders":retreat_orders,"actual_partial_key":partial_key,"actual_native_close":close_camera,"actual_merged_v3_explicit":wire_bridge._construction_progress_art_v3_enabled()})
 if not ck(write_json(out.path_join("actual-ash-source-matrix.json"),ash_source_matrix),"actual source matrix written"):return false
 return true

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
 title_bridge.qa_r280_ash_settlement_art=true
 var title_wire:Dictionary=title_bridge.snapshot()
 ck(not title_wire.active and not title_wire.has("ash_settlement_authority"),"title scope denied and no Ash source wire")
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
 market_facts={"age_orders":prelude_controller.age_orders,"orders":prelude_controller.orders,"completion":prelude_controller.completion,"deposits":prelude_controller.used_stock_deposit,"accounting":prelude_controller.market_final_accounting,"failure":prelude_controller.failures,"tick":g.ticks}
 if not ck(market_ok and g.sites.size()==12 and g.ticks==751 and g.players.all(func(p):return p.age==2 and g.market_count(p.seat)==1),"actual four real paid complete markets after earned AgeII"):finish();return
 var starts:Array=[]
 for p:Dictionary in g.players:starts.append({"bank":p.bank.duplicate(),"deposit":p.deposited.duplicate(),"workers":p.worker_ids.duplicate(),"troops":p.troop_ids.duplicate()})
 if not ck(prelude_controller.adv_place("stable",[0,84,0],Vector2i(8,8)),"actual paid stable after genuine earned market"):finish();return
 if not ck(prelude_controller.advance_train("horse",[43,12,15],"stable"),"actual paid ordinary horse scout"):finish();return
 var horse_ids:Array=prelude_controller.advanced_units.get("horse",[])
 if not ck(horse_ids.size()==4,"actual one trained paid scout per seat"):finish();return
 var accounting:Array=[]
 for p:Dictionary in g.players:
  var st:Dictionary=starts[p.seat];var fee:Array=[43,96,15];var expected:Array=[]
  for k:int in 3:expected.append(st.bank[k]+p.deposited[k]-st.deposit[k]-fee[k])
  var a:Dictionary=g.people[horse_ids[p.seat]]
  accounting.append({"seat":p.seat,"expected":expected,"actual":p.bank.duplicate(),"actual_actor":a.id})
  if not ck(p.bank==expected and p.worker_ids==st.workers and p.troop_ids.size()==st.troops.size()+1 and a.kind=="horse" and a.seat==p.seat and a.hp>0.0,"actual legal scout paid resources/roster"):finish();return
 advanced_facts={"actual_orders":prelude_controller.advanced_orders,"actual_accounting":accounting,"actual_horse_ids":horse_ids}
 var opponent:int=int(OS.get_environment("VC_ASH_TARGET_SEAT"))
 var out:String=OS.get_environment("VC_ACTUAL_CLOSE_DIR")
 if not ck(opponent in [2,3] and g.players[opponent].team==1 and out.is_absolute_path() and DirAccess.dir_exists_absolute(out),"actual isolated Ash source seat and output"):finish();return
 var a_script:Script=load(OS.get_environment("VC_ASH_AUTH_HELPER"))
 var c_script:Script=load(OS.get_environment("VC_ASH_CAPTURE_HELPER"))
 if not ck(a_script!=null and c_script!=null and a_script.can_instantiate() and c_script.can_instantiate(),"actual parsed source-only Ash observation/capture modules"):finish();return
 authority=a_script
 source_capture=c_script.new()
 close_camera=OS.get_environment("VC_ASH_CLOSE")=="1"
 var ok:bool=await run_source(g,prelude_controller,horse_ids[0],opponent,out)
 if not ok:
  ash_source_matrix=source_capture.finish()
  ash_source_matrix.merge({"actual_captured":captured,"actual_scout_orders":scout_orders,"full_role_source_capture":false})
  write_json(out.path_join("actual-ash-source-partial-HOLD.json"),ash_source_matrix)
  ck(false,"actual four-role source capture not complete")
 ck(files()==initial,"actual no save bytes changed")
 if wire_bridge!=null:wire_bridge.dispose();wire_bridge=null
 prelude_controller=null;source_capture=null;authority=null
 var view_id:int=v.get_instance_id();var host_id:int=h.get_instance_id()
 g=null;v=null;h.queue_free();h=null
 await frames(8)
 ck(not is_instance_id_valid(view_id) and not is_instance_id_valid(host_id),"actual native cleanup before deferred finish")
 ck(files()==initial,"actual native clean no save writes")
 finish.call_deferred()
