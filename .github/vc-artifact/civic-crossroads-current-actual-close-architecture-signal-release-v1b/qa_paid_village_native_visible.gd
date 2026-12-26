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
 var data={"checks":checks,"failures":failures,"lineage":lineage,"actual_stock_rows":actual_stock_rows,"native_only":true,"webgpu_rendered":false,"paid_facts":paid_facts,"market_facts":market_facts,"advanced_facts":advanced_facts,"native_role_geometry":native_role_geometry,"actual_armour_stage":actual_armour_stage,"opening_latch":opening_latch,"actual_close_stages":actual_close_stages,"actual_product_scenario":false}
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
func capture_paid_armour_stage(g,ids:Array)->bool:
 # Exact current paid actor from ordinary native production, before the
 # independent farm/guild/crew continuation. No model advancement.
 var current_tick:int=g.ticks
 var id:int=ids[0]
 var a:Dictionary=g.people[id]
 v.refresh(0.);await frames(8);v.refresh(0.)
 if not ck(g.ticks==current_tick and v.units.has(id) and v.visible_now(a.pos) and g._visible(0,a.pos),"actual post-paid own armour native model current"):return false
 var n:Node3D=v.units[id]
 var triangles:int=0
 var skins:int=0
 for child:Node in n.find_children("*","MeshInstance3D",true,false):
  var mi:MeshInstance3D=child
  if mi.mesh==null or mi.mesh is TorusMesh:continue
  if mi.skin!=null:skins+=1
  for q:int in mi.mesh.get_surface_count():
   var ar:Array=mi.mesh.surface_get_arrays(q)
   var ix=ar[Mesh.ARRAY_INDEX]
   triangles+=int(ix.size()/3) if ix is PackedInt32Array and not ix.is_empty() else int(ar[Mesh.ARRAY_VERTEX].size()/3)
 var rig:AnimationPlayer=n.get_meta("rig_anim",null)
 var clips:Array=Array(rig.get_animation_list()) if is_instance_valid(rig) else []
 if not ck(n.get_meta("donor_polearm",false) and triangles==6199 and skins>0 and "Idle" in clips and "Walk" in clips and "Attack" in clips,"actual native paid licensed armour mesh/skin/source clips"):return false
 var b=Bridge.new(v,true)
 b.qa_r190_count_art=true;b.qa_r216_nonwood_art=true
 var initial:Dictionary=b.snapshot()
 await RenderingServer.frame_post_draw
 var pkt:Dictionary=b.snapshot()
 var img:Image=root.get_texture().get_image()
 var rows:Array=pkt.actors.filter(func(x):return x.id==id and x.kind=="armour" and x.seat==0 and x.hp==145.)
 var same:bool=pkt.tick==current_tick and initial.session==pkt.session and initial.view==pkt.view and initial.terrain==pkt.terrain and initial.sites==pkt.sites and initial.stocks==pkt.stocks and initial.keeps==pkt.keeps and initial.flags==pkt.flags
 var ia:Array=initial.actors.duplicate(true);var ib:Array=pkt.actors.duplicate(true)
 for x:Dictionary in ia:x.erase("visual")
 for x:Dictionary in ib:x.erase("visual")
 if not ck(same and ia==ib and rows.size()==1 and img!=null and img.get_size()==Vector2i(844,390),"actual armour exact current native rendered authority and packet"):b.dispose();return false
 var pkt_path:String=OS.get_environment("VC_ADV_ARMOUR_PACKET")
 var img_path:String=OS.get_environment("VC_ADV_ARMOUR_PNG")
 var receipt_path:String=OS.get_environment("VC_ADV_ARMOUR_RECEIPT")
 var f:=FileAccess.open(pkt_path,FileAccess.WRITE)
 if not ck(f!=null,"actual armour stage native packet writable"):b.dispose();return false
 var payload:String=JSON.stringify(pkt);f.store_string(payload);f.close()
 if not ck(FileAccess.get_sha256(pkt_path)==payload.sha256_text() and img.save_png(img_path)==OK,"actual armour packet/original PNG saved"):b.dispose();return false
 actual_armour_stage={"schema":"vc-actual-paid-armour-native-stage/1","tick":current_tick,"actor":rows[0],"actor_ids":ids,"actual_source_native_donor":true,"triangles":triangles,"skins":skins,"source_clips":clips,"packet_sha256":FileAccess.get_sha256(pkt_path),"original_png_sha256":FileAccess.get_sha256(img_path),"actual_native_current":true,"actual_paid_ordinary_model":true,"raw_browser_play":false,"public":false}
 var r:=FileAccess.open(receipt_path,FileAccess.WRITE)
 if not ck(r!=null,"actual independent armour receipt writable"):b.dispose();return false
 r.store_string(JSON.stringify(actual_armour_stage));r.close();b.dispose()
 return true
func noncamera_authority(p:Dictionary)->Dictionary:
 # Exact model/fog/stock/site/keep/flag authority. Camera-dependent texture
 # baking and opaque UI wire tokens are separately checked by the renderer.
 var c:Dictionary={}
 for key:String in ["active","input_allowed","lineage","nonwood_stock_art_current","paused","schema","seat","settlement_authority","sites","stock_art_current","stocks","terrain","tick","winner","keeps","flags"]:
  c[key]=p[key]
 var rows:Array=p.actors.duplicate(true)
 for row:Dictionary in rows:row.erase("visual")
 c["actors"]=rows
 return c
func capture_current_close_stages(g,id:int)->bool:
 var b=Bridge.new(v,true)
 b.qa_r190_count_art=true;b.qa_r216_nonwood_art=true
 var initial:Dictionary=b.snapshot()
 var authority:Dictionary=noncamera_authority(initial)
 var rq:=0
 var targets:Array=[{"name":"paid-armour","id":id,"kind":"armour","world":v.where(g.people[id].pos)},{"name":"paid-market","id":8,"kind":"market","world":v.where(g.sites[8].pos)},{"name":"paid-house","id":0,"kind":"housing","world":v.where(g.sites[0].pos)},{"name":"paid-barracks","id":4,"kind":"barracks","world":v.where(g.sites[4].pos)}]
 for t:Dictionary in targets:
  var world:Vector3=t.world
  var actions:Array=[]
  # Use production bridge camera dispatch; no setting camera or focus directly.
  # Zoom is bounded to game's current minimum (12), pan through native route.
  for step:int in 2:
   if v.camera.size<=12.001:break
   var zoom:=clampf(12.0/v.camera.size,.5,1.)
   rq+=1
   var r:Dictionary=request(b,"camera",rq,{"pan":[0.,0.],"zoom":zoom})
   if not ck(r.accepted and r.reason=="routed_native_input" and r.snapshot.tick==initial.tick,"actual production camera zoom accepted "+t.name):b.dispose();return false
   actions.append({"request_id":rq,"pan":[0.,0.],"zoom":zoom,"accepted":true,"view":r.snapshot.view})
  # At true zoom, measure actual camera projected logical pixel offset to
  # viewport center. Bounded native pan; no arbitrary image crop.
  for step:int in 4:
   var rect:Rect2=v.get_viewport().get_visible_rect()
   var delta:Vector2=v.camera.unproject_position(world)-rect.get_center()
   if delta.length()<1.:break
   delta.x=clampf(delta.x,-rect.size.x*.85,rect.size.x*.85)
   delta.y=clampf(delta.y,-rect.size.y*.85,rect.size.y*.85)
   rq+=1
   var r:Dictionary=request(b,"camera",rq,{"pan":[delta.x,delta.y],"zoom":1.})
   if not ck(r.accepted and r.reason=="routed_native_input" and r.snapshot.tick==initial.tick,"actual production camera pan accepted "+t.name):b.dispose();return false
   actions.append({"request_id":rq,"pan":[delta.x,delta.y],"zoom":1.,"accepted":true,"view":r.snapshot.view})
  await frames(4);await RenderingServer.frame_post_draw
  var p:Dictionary=b.snapshot()
  var image:Image=root.get_texture().get_image()
  var logical:Vector2=v.camera.unproject_position(world)
  var rect:Rect2=v.get_viewport().get_visible_rect()
  var aabb_px:float=0.
  if t.kind=="armour":
   var upper:Vector2=v.camera.unproject_position(world+Vector3.UP*1.487)
   aabb_px=(logical-upper).length()*390./rect.size.y
  if not ck(noncamera_authority(p)==authority and p.tick==866 and p.session==initial.session and p.view.orthographic_size==12.0 and p.view.basis[0].size()==3 and logical.distance_to(rect.get_center())<=2.0,"actual frozen model/fog exact, true camera 12m and target centered "+t.name):b.dispose();return false
  if not ck(t.kind!="armour" or aabb_px>=30.,"actual native projected armour height >=30 CSS pixels from actual geometry"):b.dispose();return false
  var path:String=OS.get_environment("VC_ACTUAL_CLOSE_DIR")+"/"+t.name
  var f:=FileAccess.open(path+".json",FileAccess.WRITE)
  if not ck(f!=null and image!=null and image.get_size()==Vector2i(844,390),"actual close original packet and native framebuffer "+t.name):b.dispose();return false
  var raw_packet:=JSON.stringify(p);f.store_string(raw_packet);f.close()
  if not ck(FileAccess.get_sha256(path+".json")==raw_packet.sha256_text() and image.save_png(path+".png")==OK,"actual close packet/frame bytes saved "+t.name):b.dispose();return false
  actual_close_stages.append({"name":t.name,"kind":t.kind,"id":t.id,"actual_model_tick":p.tick,"actual_session":p.session,"actual_authorized_camera_actions":actions,"actual_same_authority":true,"view":p.view,"target_projected_logical":[logical.x,logical.y],"target_projected_armour_height_css":aabb_px,"packet_sha256":FileAccess.get_sha256(path+".json"),"original_native_png_sha256":FileAccess.get_sha256(path+".png"),"actual_native_frame":true,"raw_browser_input":false,"public":false})
 b.dispose()
 return true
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
 market_facts={"age_orders":prelude_controller.age_orders,"orders":prelude_controller.orders.filter(func(o):return o.kind=="market"),"completion":prelude_controller.completion,"deposits":prelude_controller.used_stock_deposit,"final_accounting":prelude_controller.market_final_accounting,"failure":prelude_controller.failures,"ticks":g.ticks,"actual_no_AI_before_opening":true}
 if not ck(market_ok and g.sites.size()==12 and prelude_controller.failures.is_empty() and prelude_controller.age_orders.size()==4 and prelude_controller.market_final_accounting.size()==4,"genuine ordinary paid market and AgeII four-seat completion"):finish();return
 for p:Dictionary in g.players:ck(p.age==2 and g.market_count(p.seat)==1,"actual one legal completed market after earned AgeII")
 for id:int in range(8,12):
  var site:Dictionary=g.sites[id]
  ck(site.kind=="market" and site.owner==id-8 and site.done and site.hp==185.0 and g.site_footprint(site.kind,site.pos).size()==21 and g.site_footprint(site.kind,site.pos).all(func(c):return g.blockers.has(c)),"actual paid market exact full occupied blockers")
 var armour_ok:bool=prelude_controller.run_advanced_armour_after_market()
 if not ck(armour_ok and prelude_controller.advanced_units.get("armour",[]).size()==4 and g.ticks==866,"actual exact ordinary paid four armour completed at866"):finish();return
 if not await capture_paid_armour_stage(g,prelude_controller.advanced_units["armour"]):finish();return
 var close_actor_id:int=prelude_controller.advanced_units["armour"][0]
 # Original benchmark normally disconnects this observer only after the
 # later AgeIII siege continuation. We stop at the genuine paid armour
 # stage, so explicitly release the existing research-only observer. No
 # simulation state/actor/site/camera mutation or new signals.
 var early_observer:Callable=prelude_controller.deposit_callback
 if not ck(early_observer.is_valid() and g.resource_deposited.is_connected(early_observer),"actual early-stage research deposit observer connected"):finish();return
 g.resource_deposited.disconnect(early_observer)
 if not ck(not g.resource_deposited.is_connected(early_observer),"actual early-stage research deposit observer disconnected"):finish();return
 prelude_controller.deposit_callback=Callable()
 early_observer=Callable()
 prelude_controller=null
 if not await capture_current_close_stages(g,close_actor_id):finish();return
 ck(files()==initial,"actual camera detail proof no save changes")
 # Prior 4 actual captures are immutable. Explicitly release genuine scene
 # ownership/model references and finish only from deferred callback after
 # the async caller stack returned; log actual object/resource cleanup.
 var view_id:int=v.get_instance_id()
 var host_id:int=h.get_instance_id()
 g=null
 v=null
 h.queue_free()
 h=null
 await frames(8)
 ck(not is_instance_id_valid(view_id) and not is_instance_id_valid(host_id),"actual scene host and view freed before deferred fixture finish")
 ck(files()==initial,"actual scene cleanup no isolated save changes")
 finish.call_deferred()

