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
 var data={"checks":checks,"failures":failures,"lineage":lineage,"actual_stock_rows":actual_stock_rows,"native_only":true,"webgpu_rendered":false,"paid_facts":paid_facts,"market_facts":market_facts,"advanced_facts":advanced_facts,"native_role_geometry":native_role_geometry,"actual_armour_stage":actual_armour_stage,"opening_latch":opening_latch,"actual_close_stages":actual_close_stages,"actual_native_identity":actual_native_identity,"actual_role_moves":actual_role_moves,"actual_product_scenario":false}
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
func _close_model_authority(p:Dictionary)->Dictionary:
 var c:Dictionary={}
 # Camera-cropped terrain art and ridge packets may legitimately differ.
 for key:String in ["active","input_allowed","lineage","paused","schema","seat","sites","stocks","terrain","tick","winner","keeps","flags"]:
  c[key]=p[key]
 for key:String in ["settlement_authority","stock_art_current","nonwood_stock_art_current","outpost_stock_presentation","ash_settlement_authority"]:
  if p.has(key):c[key]=p[key]
 var rows:Array=p.actors.duplicate(true)
 for row:Dictionary in rows:
  row.erase("visual");row.erase("actual_armour_source")
 c["actors"]=rows;c["bank"]=p.hud.bank;c["selected"]=p.hud.selected
 return c
func capture_current_contact_close(g,b,own:int,enemy:int)->bool:
 # Actual contact is already established via ordinary paid native training and
 # movement, no extra simulation advancement, no artificial revealed cell.
 b.qa_r190_count_art=true;b.qa_r216_nonwood_art=true
 b.qa_r280_ash_settlement_art=true;b.qa_r281_outpost_stock_presentation=true;b.qa_current_ridge_art=true
 b.qa_construction_source_art_v2=true;b.qa_construction_progress_art_v3=true
 b.qa_actual_current_armour_source=true
 var initial:Dictionary=b.snapshot(true);var authority:Dictionary=_close_model_authority(initial)
 var centre:Vector3=(v.where(g.people[own].pos)+v.where(g.people[enemy].pos))*.5
 var rq:=0;var actions:Array=[]
 for step:int in 2:
  if v.camera.size<=12.001:break
  var zoom:float=clampf(12.0/v.camera.size,.5,1.);rq+=1
  var rr:Dictionary=request(b,"camera",rq,{"pan":[0.,0.],"zoom":zoom})
  if not ck(rr.accepted and rr.reason=="routed_native_input" and rr.snapshot.tick==initial.tick,"actual native camera zoom at true current contact"):return false
  actions.append({"request_id":rq,"pan":[0.,0.],"zoom":zoom,"accepted":true,"view":rr.snapshot.view})
 for step:int in 4:
  var rect:Rect2=v.get_viewport().get_visible_rect()
  var delta:Vector2=v.camera.unproject_position(centre)-rect.get_center()
  if delta.length()<1.:break
  delta.x=clampf(delta.x,-rect.size.x*.85,rect.size.x*.85)
  delta.y=clampf(delta.y,-rect.size.y*.85,rect.size.y*.85);rq+=1
  var rr:Dictionary=request(b,"camera",rq,{"pan":[delta.x,delta.y],"zoom":1.})
  if not ck(rr.accepted and rr.reason=="routed_native_input" and rr.snapshot.tick==initial.tick,"actual native camera pan at true current contact"):return false
  actions.append({"request_id":rq,"pan":[delta.x,delta.y],"zoom":1.,"accepted":true,"view":rr.snapshot.view})
 await frames(4);await RenderingServer.frame_post_draw
 var p:Dictionary=b.snapshot(true);var img:Image=root.get_texture().get_image()
 var rect:Rect2=v.get_viewport().get_visible_rect()
 var observed_after:Dictionary=_close_model_authority(p)
 var changed:Dictionary={}
 for key:String in authority:
  if not observed_after.has(key) or observed_after[key]!=authority[key]:
   changed[key]={"before_sha256":JSON.stringify(authority[key]).sha256_text(),"after_sha256":JSON.stringify(observed_after.get(key,null)).sha256_text()}
 for key:String in observed_after:
  if not authority.has(key):changed[key]={"before_absent":true,"after_sha256":JSON.stringify(observed_after[key]).sha256_text()}
 var actor_diffs:Array=[]
 var a0:Dictionary={};var a1:Dictionary={}
 for aa:Dictionary in authority.actors:a0[aa.id]=aa
 for aa:Dictionary in observed_after.actors:a1[aa.id]=aa
 for id:int in a0:
  if not a1.has(id):actor_diffs.append({"id":id,"absent_after":true});continue
  var fields:Array=[]
  for key:String in a0[id]:
   if not a1[id].has(key) or a0[id][key]!=a1[id][key]:fields.append({"key":key,"before":a0[id][key],"after":a1[id].get(key,null)})
  for key:String in a1[id]:
   if not a0[id].has(key):fields.append({"key":key,"before_absent":true,"after":a1[id][key]})
  if not fields.is_empty():actor_diffs.append({"id":id,"fields":fields})
 for id:int in a1:
  if not a0.has(id):actor_diffs.append({"id":id,"absent_before":true})
 var observed_center:Vector2=v.camera.unproject_position(centre)
 var observed_rect:Rect2=v.get_viewport().get_visible_rect()
 var observation:Dictionary={"schema":"vc-native-current-armour-contact-close-observer/1","actual_initial_tick":initial.tick,"actual_final_tick":p.tick,"actual_initial_session":initial.session,"actual_final_session":p.session,"actual_model_authority_equal":observed_after==authority,"actual_authority_changed_keys":changed,"actual_actor_model_diffs":actor_diffs,"actual_native_initial_view":initial.view,"actual_native_final_view":p.view,"actual_target_world":[centre.x,centre.y,centre.z],"actual_projected_center":[observed_center.x,observed_center.y],"actual_viewport_rect":[observed_rect.position.x,observed_rect.position.y,observed_rect.size.x,observed_rect.size.y],"actual_center_error":observed_center.distance_to(observed_rect.get_center()),"actual_camera_size":p.view.orthographic_size,"actual_authorized_camera_actions":actions,"actual_current_role_rows":p.actors.filter(func(a):return int(a.id) in [own,enemy]),"actual_original_gate_pending":true,"public":false}
 var output:String=OS.get_environment("VC_ROLE_NATIVE_IDENTITY_DIR")
 for entry:Dictionary in [{"file":"contact-camera-observed-before.json","packet":initial},{"file":"contact-camera-observed-after.json","packet":p}]:
  var path:String=output.path_join(entry.file)
  var ff:=FileAccess.open(path,FileAccess.WRITE)
  if not ck(ff!=null,"actual unchanged original observer packet writable"):return false
  ff.store_string(JSON.stringify(entry.packet));ff.close()
  observation[entry.file+"_sha256"]=FileAccess.get_sha256(path)
 if img!=null and img.get_size()==Vector2i(844,390) and img.save_png(output.path_join("contact-camera-observed-after.png"))==OK:
  observation["actual_observed_png_sha256"]=FileAccess.get_sha256(output.path_join("contact-camera-observed-after.png"))
 var ff:=FileAccess.open(output.path_join("contact-camera-observer.json"),FileAccess.WRITE)
 if ff==null:return false
 ff.store_string(JSON.stringify(observation));ff.close()
 print("ACTUAL_CONTACT_CAMERA_OBSERVER ",JSON.stringify(observation))
 if not ck(_close_model_authority(p)==authority and p.tick==initial.tick and p.session==initial.session and p.view.orthographic_size==12.0 and v.camera.unproject_position(centre).distance_to(rect.get_center())<=2.,"actual unchanged native current model/fog, true native close camera"):return false
 var roles:Array=[]
 for id:int in [own,enemy]:
  var row:Array=p.actors.filter(func(a):return int(a.id)==id and a.kind=="armour" and a.has("actual_armour_source"))
  if not ck(row.size()==1 and v.visible_now(g.people[id].pos) and g._visible(v.seat,g.people[id].pos),"actual current both paid source rows in close packet"):return false
  var lp:Vector2=v.camera.unproject_position(v.where(g.people[id].pos));var top:Vector2=v.camera.unproject_position(v.where(g.people[id].pos)+Vector3.UP*1.487)
  if not ck(rect.has_point(lp) and rect.has_point(top) and (lp-top).length()*390./rect.size.y>=30.,"actual two source role screen footprints at real close camera"):return false
  roles.append({"id":id,"logical":[lp.x,lp.y],"actual_css_height":(lp-top).length()*390./rect.size.y,"source":row[0].actual_armour_source,"visual":row[0].visual})
 for field:String in ["settlement_authority","stock_art_current","nonwood_stock_art_current","terrain_art_current","outpost_stock_presentation","native_ridge_art_current"]:
  if not ck(p.has(field),"actual current native full scene field "+field):return false
 var path:String=OS.get_environment("VC_ROLE_NATIVE_IDENTITY_DIR").path_join("current-contact-real-close")
 var f:=FileAccess.open(path+".json",FileAccess.WRITE)
 if not ck(f!=null and img!=null and img.get_size()==Vector2i(844,390),"actual current both role original close frame"):return false
 var raw_packet:String=JSON.stringify(p);f.store_string(raw_packet);f.close()
 if not ck(FileAccess.get_sha256(path+".json")==raw_packet.sha256_text() and img.save_png(path+".png")==OK,"actual current full packet and source close original framebuffer"):return false
 actual_close_stages.append({"name":"current-contact-real-close","actual_model_tick":p.tick,"actual_session":p.session,"actual_sequence":p.sequence,"actual_same_authority":true,"actual_authorized_camera_actions":actions,"view":p.view,"roles":roles,"packet_sha256":FileAccess.get_sha256(path+".json"),"original_native_png_sha256":FileAccess.get_sha256(path+".png"),"actual_native_frame":true,"raw_browser_input":false,"public":false})
 return true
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
 if not await capture_current_contact_close(g,b,own,enemy):b.dispose();return false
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
