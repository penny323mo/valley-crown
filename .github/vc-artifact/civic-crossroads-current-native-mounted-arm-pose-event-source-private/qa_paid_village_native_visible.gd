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
 var data={"actual_mixed_formation":mixed,"checks":checks,"failures":failures,"lineage":lineage,"actual_stock_rows":actual_stock_rows,"native_only":true,"webgpu_rendered":false,"paid_facts":paid_facts,"market_facts":market_facts,"advanced_facts":advanced_facts,"native_role_geometry":native_role_geometry,"actual_armour_stage":actual_armour_stage,"opening_latch":opening_latch,"actual_close_stages":actual_close_stages,"actual_native_identity":actual_native_identity,"actual_role_moves":actual_role_moves,"actual_probe_deposit_observer_disconnected":disconnected,"actual_fixture_orderly_shutdown":true,"actual_product_scenario":false}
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
 if not await mixed_run(g,prelude_controller):finish();return
 ck(files()==initial,"actual mixed native no save writes")
 finish()

# Exact isolated QA only: real paid mixed formation, then normal native AI.
# Model-only observed target HP never enters the captured public-authority packet.
var mixed:Dictionary={"schema":"vc-native-real-mixed-paid-formation-combat/1","public":false,"actual_ai_enabled_after_paid_prelude":false,"actual_no_opponent_orders":true,"actual_no_model_injection":true,"raw":[],"packets":[],"contacts":[],"strikes":[],"clips":{},"moves":[]}
var mixed_request_id:int=0
func mixed_xy(p:Vector2)->Array:
 return [p.x,p.y]
func mixed_q(b,kind:String,args:Dictionary)->Dictionary:
 mixed_request_id+=1
 var r:Dictionary=request(b,kind,mixed_request_id,args)
 mixed.raw.append({"id":mixed_request_id,"type":kind,"args":args,"accepted":r.get("accepted",false),"reason":r.get("reason",""),"tick":r.get("snapshot",{}).get("tick",-1),"selected":r.get("snapshot",{}).get("hud",{}).get("selected",[]),"status":r.get("snapshot",{}).get("hud",{}).get("status","")})
 return r
func mixed_current(g,cell:Vector2i)->bool:
 return v.visible_now(cell) and g._visible(0,cell)
func mixed_alive(g,id:int)->bool:
 return g.people.has(id) and g.people[id].hp>0.
func mixed_proj(id:int)->Vector2:
 var model:Node3D=v.units[id]
 return v.camera.unproject_position(model.position+Vector3.UP*.52)
func mixed_visible_actor(g,id:int)->bool:
 if not mixed_alive(g,id) or not mixed_current(g,g.people[id].pos) or not v.units.has(id):return false
 var model:Node3D=v.units[id]
 return is_instance_valid(model) and model.is_visible_in_tree() and not v.camera.is_position_behind(model.position+Vector3.UP*.52)
func mixed_avg(g,ids:Array)->Vector3:
 var sum:=Vector3.ZERO
 var n:=0
 for id:int in ids:
  if mixed_alive(g,id) and mixed_current(g,g.people[id].pos):
   sum+=v.where(g.people[id].pos);n+=1
 return sum/float(n) if n>0 else Vector3.ZERO
func mixed_camera(g,b,ids:Array,size:float)->bool:
 var initial:int=g.ticks
 var center:Vector3=mixed_avg(g,ids)
 if center==Vector3.ZERO:return false
 for step:int in 4:
  var zoom:float=clampf(size/v.camera.size,.5,2.)
  if absf(zoom-1.)<.005:break
  var rr:Dictionary=mixed_q(b,"camera",{"pan":[0.,0.],"zoom":zoom})
  if not rr.get("accepted",false) or g.ticks!=initial:return false
 for step:int in 5:
  var r:Rect2=v.get_viewport().get_visible_rect()
  var delta:Vector2=v.camera.unproject_position(center)-r.get_center()
  if delta.length()<2.:break
  delta.x=clampf(delta.x,-r.size.x*.75,r.size.x*.75)
  delta.y=clampf(delta.y,-r.size.y*.75,r.size.y*.75)
  var rr:Dictionary=mixed_q(b,"camera",{"pan":mixed_xy(delta),"zoom":1.})
  if not rr.get("accepted",false) or g.ticks!=initial:return false
 return v.camera.unproject_position(center).distance_to(v.get_viewport().get_visible_rect().get_center())<=4.

func mixed_transform(n:Node3D)->Array:
 var t:Transform3D=n.transform
 return [[t.basis.x.x,t.basis.x.y,t.basis.x.z],[t.basis.y.x,t.basis.y.y,t.basis.y.z],[t.basis.z.x,t.basis.z.y,t.basis.z.z],[t.origin.x,t.origin.y,t.origin.z]]
func mixed_mount_pose(g,id:int)->Dictionary:
 if not mixed_alive(g,id) or not mixed_current(g,g.people[id].pos) or not v.units.has(id) or g.people[id].kind!="horse":return {}
 var model:Node3D=v.units[id]
 if not is_instance_valid(model) or not model.is_visible_in_tree():return {}
 if model.has_meta("rig_anim") or not model.has_meta("mount_body") or not model.has_meta("mount_rider") or not model.has_meta("mount_lance") or not model.has_meta("mount_legs"):return {}
 var body:Node3D=model.get_meta("mount_body") as Node3D
 var rider:Node3D=model.get_meta("mount_rider") as Node3D
 var lance:Node3D=model.get_meta("mount_lance") as Node3D
 if not is_instance_valid(lance):return {}
 var grip:Node3D=model.get_meta("mount_grip",null) as Node3D
 var arm:Node3D=model.get_meta("mount_arm",null) as Node3D
 var forearm:Node3D=model.get_meta("mount_forearm",null) as Node3D
 var shoulder:Variant=model.get_meta("mount_shoulder",null)
 if not is_instance_valid(grip) or not is_instance_valid(arm) or not is_instance_valid(forearm) or not shoulder is Vector3 or lance.get_parent()!=grip or grip.get_parent()!=rider or arm.get_parent()!=rider or forearm.get_parent()!=rider:return {}
 var legs:Array=model.get_meta("mount_legs")
 if not is_instance_valid(body) or not is_instance_valid(rider) or not is_instance_valid(lance) or not model.is_ancestor_of(body) or not model.is_ancestor_of(rider) or not model.is_ancestor_of(lance) or legs.size()!=4:return {}
 var limb:Array=[]
 for q:Dictionary in legs:
  var a:Node3D=q.upper as Node3D;var b:Node3D=q.lower as Node3D;var c:Node3D=q.hoof as Node3D
  if not is_instance_valid(a) or not is_instance_valid(b) or not is_instance_valid(c) or not model.is_ancestor_of(a) or not model.is_ancestor_of(b) or not model.is_ancestor_of(c):return {}
  limb.append({"upper":mixed_transform(a),"lower":mixed_transform(b),"hoof":mixed_transform(c)})
 return {"id":id,"tick":g.ticks,"actual_native_procedural_no_rig_anim":true,"body":mixed_transform(body),"rider":mixed_transform(rider),"grip":mixed_transform(grip),"lance":mixed_transform(lance),"shoulder":[shoulder.x,shoulder.y,shoulder.z],"arm":mixed_transform(arm),"forearm":mixed_transform(forearm),"legs":limb}
func mixed_pose_key(p:Dictionary)->String:
 return JSON.stringify([p.body,p.rider,p.grip,p.lance,p.shoulder,p.arm,p.forearm,p.legs]) if not p.is_empty() else ""
func mixed_mounted_geometry(g,id:int)->bool:
 if not mixed.has("actual_mounted_geometry"):mixed["actual_mounted_geometry"]={}
 if mixed.actual_mounted_geometry.has(str(id)):return true
 var root_node:Node3D=v.units[id]
 var body:Node3D=root_node.get_meta("mount_body") as Node3D
 if not is_instance_valid(body) or not root_node.is_ancestor_of(body):return false
 var core_tris:=0;var core_meshes:=0;var cloth_tris:=0;var cloth_count:=0
 for node:Node in body.find_children("*","MeshInstance3D",true,false):
  var mesh:MeshInstance3D=node
  if mesh.mesh==null:continue
  var tr:=0
  for k:int in mesh.mesh.get_surface_count():
   var ar:Array=mesh.mesh.surface_get_arrays(k)
   var ix:Variant=ar[Mesh.ARRAY_INDEX]
   tr+=int(ix.size()/3) if ix is PackedInt32Array and not ix.is_empty() else int(ar[Mesh.ARRAY_VERTEX].size()/3)
  if mesh.name=="CompactFieldSaddleCloth" and mesh.get_parent()==body:
   cloth_count+=1;cloth_tris+=tr
  else:core_meshes+=1;core_tris+=tr
 mixed.actual_mounted_geometry[str(id)]={"core_tris":core_tris,"core_meshes":core_meshes,"cloth_count":cloth_count,"cloth_tris":cloth_tris,"actual_current_source":true}
 return core_tris==4178 and core_meshes==30 and cloth_count==1 and cloth_tris==24
func mixed_strip_mounted(p:Dictionary)->Dictionary:
 var q:Dictionary=p.duplicate(true);q.erase("sequence")
 for row:Dictionary in q.actors:
  row.erase("mounted_visual_pose");row.erase("mounted_visual_event")
 return q
func mixed_configure_source(b,enabled:bool):
 b.qa_r190_count_art=true;b.qa_r216_nonwood_art=true
 b.qa_r280_ash_settlement_art=true;b.qa_r281_outpost_stock_presentation=true;b.qa_current_ridge_art=true
 b.qa_construction_source_art_v2=true;b.qa_construction_progress_art_v3=true;b.qa_actual_current_armour_source=true
 b.qa_mounted_visual_current_source=enabled
func mixed_check_current_wire(g,p:Dictionary,label:String)->bool:
 # Independent observer on the identical actual native frame, no new tick
 # or frame and no resetting the running candidate event observer.
 var off=Bridge.new(v,true);mixed_configure_source(off,false)
 var baseline:Dictionary=off.snapshot(true);off.dispose()
 if not ck(p.active and baseline.active and p.tick==baseline.tick and mixed_strip_mounted(p)==mixed_strip_mounted(baseline),"exact all old current model/fog/visual/hud fields with mounted opt-out "+label):return false
 var rows:Array=[];var denied:Array=[]
 for row:Dictionary in p.actors:
  var id:int=int(row.id)
  if row.kind!="horse":
   if row.has("mounted_visual_pose") or row.has("mounted_visual_event"):return ck(false,"non-mounted source row leaked")
   continue
  var current:bool=mixed_alive(g,id) and mixed_current(g,g.people[id].pos) and v.units.has(id) and is_instance_valid(v.units[id]) and v.units[id].is_visible_in_tree()
  if not current:
   if row.has("mounted_visual_pose") or row.has("mounted_visual_event"):return ck(false,"noncurrent mounted source leaked")
   denied.append(id);continue
  if not ck(mixed_mounted_geometry(g,id),"actual original current mounted geometry core4178 and native cloth24 "+str(id)):return false
  var pose:Dictionary=mixed_mount_pose(g,id)
  var actual:Dictionary=row.get("mounted_visual_pose",{})
  var expected:Dictionary={"schema":"vc-current-native-mounted-procedural-pose-v1","id":id,"team":int(row.team),"source_tick":int(g.ticks),"source":"original-native-procedural-mount","body":pose.get("body",[]),"rider":pose.get("rider",[]),"grip":pose.get("grip",[]),"lance":pose.get("lance",[]),"shoulder":pose.get("shoulder",[]),"arm":pose.get("arm",[]),"forearm":pose.get("forearm",[])}
  if not ck(not pose.is_empty() and actual==expected and not row.has("visual"),"actual visible native procedural mounted source local matrices exact "+str(id)):return false
  if row.team==1:
   if not ck(not row.has("hp") and not row.has("mode") and not row.has("cargo_amount") and not row.has("attack"),"actual opposing current mounted visual only; no enemy private model fields"):return false
  if id==int(mixed.actual_own_paid_ids[2]):
   var expected_tick:int=int(mixed.get("actual_mounted_expected_event_tick",-1))
   var event:Dictionary=row.get("mounted_visual_event",{})
   if expected_tick<0 and not ck(event.is_empty(),"actual no committed mounted event before real hit"):return false
   if expected_tick==g.ticks and not ck(event=={"kind":"committed","tick":expected_tick},"actual committed horse source event at exact real damage tick"):return false
   if not event.is_empty() and not ck(event=={"kind":"committed","tick":expected_tick},"no invented/relabelled later horse event"):return false
  rows.append(row)
 mixed["actual_mounted_wire_proofs"]=mixed.get("actual_mounted_wire_proofs",[])
 mixed.actual_mounted_wire_proofs.append({"label":label,"tick":g.ticks,"rows":rows,"actual_noncurrent_mounted_rows_denied":denied,"actual_default_off_all_other_fields_exact":true})
 return true
func mixed_capture(g,b,label:String,ids:Array,target:int=-1)->bool:
 v.refresh(0.)
 await process_frame
 await RenderingServer.frame_post_draw
 var p:Dictionary=b.snapshot(true)
 var before:int=g.ticks
 if p.tick!=before or not p.active or p.seat!=0 or p.lineage!=3:return ck(false,"actual current native full packet "+label)
 if not mixed_check_current_wire(g,p,label):return false
 var rows:Array=[]
 var mounts:Array=[]
 for id:int in ids:
  if not p.actors.any(func(r):return int(r.id)==id) or not mixed_visible_actor(g,id):return ck(false,"actual paid current role missing from native packet "+label)
 for row:Dictionary in p.actors:
  if int(row.id) not in ids and int(row.id)!=target:continue
  var id:int=int(row.id)
  if not mixed_alive(g,id) or not mixed_current(g,g.people[id].pos):return ck(false,"native current actor row did not match both sight scopes")
  if g.people[id].seat!=0 and not g.allied(0,g.people[id].seat):
   if row.has("hp") or row.has("mode") or row.has("cargo_amount") or row.has("attack"):return ck(false,"opposing private state leaked")
  rows.append(row)
  if row.kind=="horse":
   var pose:Dictionary=mixed_mount_pose(g,id)
   if pose.is_empty():return ck(false,"actual native procedural mounted current source unavailable "+label)
   pose["actual_wire_visual_absent"]=not row.has("visual")
   if g.people[id].seat==0:pose["own_native_model_mode_private_QA"]=String(g.people[id].mode)
   mounts.append(pose)
 var output:String=OS.get_environment("VC_ROLE_NATIVE_IDENTITY_DIR")
 var f:=FileAccess.open(output.path_join(label+".json"),FileAccess.WRITE)
 if f==null:return ck(false,"actual native packet writable")
 f.store_string(JSON.stringify(p));f.close()
 var img:Image=root.get_texture().get_image()
 if img==null or img.get_size()!=Vector2i(844,390) or img.save_png(output.path_join(label+".png"))!=OK or g.ticks!=before:return ck(false,"actual rendered native camera frame "+label)
 mixed.packets.append({"label":label,"tick":before,"sequence":p.sequence,"session":p.session,"view":p.view,"rows":rows,"packet_sha256":FileAccess.get_sha256(output.path_join(label+".json")),"png_sha256":FileAccess.get_sha256(output.path_join(label+".png")),"actual_same_native_model_tick":true,"actual_native_procedural_mount_pose_private_QA":mounts})
 return true
func mixed_tick(g)->bool:
 var before:int=g.ticks
 # Same actual product function as normal view process: authoritative model,
 # Timber handoff, defense and ordinary AI. No forced opposing move or attack.
 v.advance_one()
 if g.ticks!=before+1:return false
 v.refresh(g.DT)
 await process_frame
 return true
func mixed_select(g,b,ids:Array)->bool:
 var lo:=Vector2(INF,INF);var hi:=Vector2(-INF,-INF)
 for id:int in ids:
  if not mixed_visible_actor(g,id):return false
  var p:Vector2=mixed_proj(id)
  lo=lo.min(p);hi=hi.max(p)
 var box:=Rect2(lo-Vector2(10,10),hi-lo+Vector2(20,20))
 if box.size.x<20. or box.size.y<20. or not b._world_point(v,box.position) or not b._world_point(v,box.end):return false
 for row:Dictionary in b.snapshot().actors:
  if row.seat==0 and row.kind=="worker" and mixed_visible_actor(g,int(row.id)) and box.has_point(mixed_proj(int(row.id))):return false
 var r:Dictionary=mixed_q(b,"world_box_px",{"a":mixed_xy(box.position),"b":mixed_xy(box.end)})
 if not r.get("accepted",false):return false
 var chosen:Array=r.snapshot.hud.selected
 return ids.all(func(id):return id in chosen) and chosen.all(func(id):return mixed_alive(g,id) and g.people[id].seat==0 and g.people[id].kind!="worker")
func mixed_target(g,b,ids:Array,used:Array)->Dictionary:
 # Visible authoritative rows only: no hidden enemy scan for a decision.
 var packet:Dictionary=b.snapshot()
 var center:Vector3=mixed_avg(g,ids)
 var candidates:Array=[]
 for row:Dictionary in packet.actors:
  if row.team==0 or row.kind not in ["spear","bow","horse","armour"] or int(row.id) in used:continue
  var id:int=int(row.id)
  if not mixed_visible_actor(g,id):continue
  var p:Vector2=mixed_proj(id)
  if not b._world_point(v,p):continue
  # Native context prioritizes nearest projected actor; reject ambiguous points.
  var distinct:=true
  for o:Dictionary in packet.actors:
   if int(o.id)!=id and mixed_visible_actor(g,int(o.id)) and mixed_proj(int(o.id)).distance_to(p)<4.:
    distinct=false;break
  if distinct:candidates.append({"id":id,"p":mixed_xy(p),"distance":v.where(g.people[id].pos).distance_squared_to(center),"kind":row.kind,"cell":row.cell})
 candidates.sort_custom(func(a,b):return float(a.distance)<float(b.distance) or (a.distance==b.distance and int(a.id)<int(b.id)))
 return candidates[0] if not candidates.is_empty() else {}
func mixed_move_toward(g,b,ids:Array,used:Array)->bool:
 var p:Vector3=mixed_avg(g,ids)
 var cell:Vector2i=v.cell_at(p)
 var destination:Vector2i=g.outposts[0].pos
 var choices:Array=g.map.area(cell,13)
 var current_packet:Dictionary=b.snapshot()
 choices.sort_custom(func(a,b):return g.map.distance(a-destination)<g.map.distance(b-destination))
 for c:Vector2i in choices:
  if c in used or g.map.distance(c-cell)<6 or g.map.distance(c-destination)>=g.map.distance(cell-destination) or not mixed_current(g,c) or not g._free(c):continue
  var s:Vector2=v.camera.unproject_position(v.where(c))
  if not b._world_point(v,s):continue
  var distinct:=true
  for a:Dictionary in current_packet.actors:
   if mixed_visible_actor(g,int(a.id)) and mixed_proj(int(a.id)).distance_to(s)<23.:
    distinct=false;break
  if not distinct:continue
  var r:Dictionary=mixed_q(b,"world_tap_px",{"at":mixed_xy(s)})
  # One dispatch only; never replay an uncertain or different accepted action.
  if not r.get("accepted",false) or r.snapshot.hud.status!="已落移動指令。":
   ck(false,"native raw ground command did not elicit exact ordinary group move")
   return false
  used.append(c)
  mixed.moves.append({"cell":[c.x,c.y],"tick":g.ticks,"selected":r.snapshot.hud.selected,"actual_raw_move":true})
  return true
 return false
func mixed_run(g,ctrl)->bool:
 var starts:Array=[]
 for p:Dictionary in g.players:starts.append({"bank":p.bank.duplicate(),"deposit":p.deposited.duplicate(),"troops":p.troop_ids.duplicate()})
 # Exact genuine model paid APIs used by earlier independent native fixture,
 # not billed as physical browser payment. No AI during controlled prelude.
 if not ck(ctrl.adv_place("stable",[0,84,0],Vector2i(8,8)) and ctrl.advance_train("spear",[30,20,0],"barracks") and ctrl.advance_train("bow",[20,38,0],"barracks") and ctrl.advance_train("horse",[43,12,15],"stable"),"real paid mixed formation completed all four seats"):return false
 var ids:Array=[ctrl.advanced_units["spear"][0],ctrl.advanced_units["bow"][0],ctrl.advanced_units["horse"][0]]
 mixed["actual_paid_role_orders"]=ctrl.advanced_orders.duplicate(true)
 mixed["actual_own_paid_ids"]=ids
 mixed["actual_prelude_tick"]=g.ticks
 var fees:Array=[93,154,15]
 for p:Dictionary in g.players:
  var st:Dictionary=starts[p.seat]
  var expected:Array=[]
  for k:int in 3:expected.append(st.bank[k]+p.deposited[k]-st.deposit[k]-fees[k])
  if not ck(p.bank==expected and p.troop_ids.size()==st.troops.size()+3,"actual real mixed paid deposit/debit per seat"):return false
 # Real own-only native order to form a readable local staging cluster.
 # Opposing actors are never assigned movement, attack, sight, HP or state.
 v.refresh(0.)
 var used_rally:Array=[]
 var entry:Vector2i=g.players[0].entry
 var choice:Array=g.map.area(entry,12)
 choice.sort_custom(func(a,b):return g.map.distance(a-g.outposts[0].pos)<g.map.distance(b-g.outposts[0].pos))
 for id:int in ids:
  var ok:=false
  for c:Vector2i in choice:
   if c in used_rally or not g._free(c) or not mixed_current(g,c):continue
   if g.people.values().any(func(a):return a.hp>0. and int(a.id) not in ids and g.map.distance(a.pos-c)<4):continue
   if not used_rally.is_empty() and g.map.distance(c-used_rally[0])>5:continue
   if g.order_move(0,id,c):
    used_rally.append(c);mixed.moves.append({"actor":id,"cell":[c.x,c.y],"tick":g.ticks,"actual_ordinary_own_staging":true});ok=true;break
  if not ck(ok,"actual legal own staging move"):return false
 mixed.actual_ai_enabled_after_paid_prelude=true
 for step:int in 260:
  if ids.all(func(id):return mixed_alive(g,id) and g.people[id].mode=="idle"):break
  if not await mixed_tick(g):return ck(false,"actual normal simulation+AI staging tick")
 if not ck(ids.all(func(id):return mixed_alive(g,id) and g.people[id].mode=="idle"),"actual paid mixed formation staging arrival"):return false
 var b=Bridge.new(v,true)
 mixed_configure_source(b,true)
 if not mixed_camera(g,b,ids,29.) or not mixed_select(g,b,ids):
  b.dispose();return ck(false,"actual current native raw box selected paid mixed formation")
 if not await mixed_capture(g,b,"mixed-paid-selected",ids):
  b.dispose();return false
 var targets:Array=[]
 var moves:Array=[]
 var observed:Dictionary={}
 var hit_roles:Dictionary={}
 var last_capture_tick:int=-1000
 var current_target:int=-1
 var baseline_mount:Dictionary=mixed_mount_pose(g,int(ids[2]))
 if not ck(not baseline_mount.is_empty(),"actual native paid mounted baseline pose"):b.dispose();return false
 var sampled_mount_attack:=false
 var sampled_mount_impact:=false
 var actual_mount_pose_changed:=false
 mixed["actual_native_mount_baseline_private_QA"]=baseline_mount
 mixed["actual_native_mount_attack_samples_private_QA"]=[]
 var initial_tick:int=g.ticks
 for step:int in 1600:
  if g.winner>=0 or ids.any(func(id):return not mixed_alive(g,id)):break
  # Current target HP is QA model-only, and only tracked while actually
  # visible to seat0; never added to native wire.
  var before_hp:float=-1.
  var cool:Dictionary={}
  if current_target>=0 and mixed_visible_actor(g,current_target):
   before_hp=float(g.people[current_target].hp)
   for id:int in ids:cool[id]=float(g.people[id].cool)
  if not await mixed_tick(g):break
  var packet:Dictionary=b.snapshot()
  for row:Dictionary in packet.actors:
   if int(row.id) not in ids:continue
   var k:String=String(row.kind);var clip:String=String(row.get("visual",{}).get("clip",""))
   if not observed.has(k):observed[k]=[]
   if not clip.is_empty() and clip not in observed[k]:
    observed[k].append(clip)
    if clip.to_lower()=="attack":
     if not await mixed_capture(g,b,"mixed-actual-attack-"+k+"-"+str(g.ticks),ids,current_target):
      b.dispose();return false
  mixed.clips=observed
  if mixed_visible_actor(g,int(ids[2])) and g.people[ids[2]].mode=="attack" and (not sampled_mount_attack or step%8==0):
   var pose:Dictionary=mixed_mount_pose(g,int(ids[2]))
   if not pose.is_empty():
    mixed.actual_native_mount_attack_samples_private_QA.append(pose)
    actual_mount_pose_changed=actual_mount_pose_changed or mixed_pose_key(pose)!=mixed_pose_key(baseline_mount)
    if not sampled_mount_attack:
     sampled_mount_attack=true
     if not await mixed_capture(g,b,"mixed-actual-mounted-approach-"+str(g.ticks),ids,current_target):b.dispose();return false
  if before_hp>=0. and g.people.has(current_target) and mixed_current(g,g.people[current_target].pos):
   var hp:float=float(g.people[current_target].hp)
   if hp<before_hp:
    var actual_strikers:Array=[]
    for id:int in ids:
     var a:Dictionary=g.people[id]
     if a.mode=="attack" and a.attack.get("id",-1)==current_target and float(a.cool)>float(cool.get(id,INF))+.001:
      hit_roles[a.kind]=true;actual_strikers.append({"id":id,"kind":a.kind})
      if a.kind=="horse":
       var pose:Dictionary=mixed_mount_pose(g,id)
       if not pose.is_empty():
        sampled_mount_impact=true;mixed.actual_native_mount_attack_samples_private_QA.append(pose)
        mixed["actual_mounted_expected_event_tick"]=g.ticks
        actual_mount_pose_changed=actual_mount_pose_changed or mixed_pose_key(pose)!=mixed_pose_key(baseline_mount)
    mixed.strikes.append({"tick":g.ticks,"actual_current_target_id":current_target,"hp_before_model_only":before_hp,"hp_after_model_only":hp,"actual_native_cooldown_resets":actual_strikers})
    if actual_strikers.any(func(r):return r.kind=="horse"):
     if not await mixed_capture(g,b,"mixed-actual-native-mounted-commit-"+str(g.ticks),ids,current_target):b.dispose();return false
     last_capture_tick=g.ticks
    elif not actual_strikers.is_empty() and g.ticks-last_capture_tick>=5:
     if not await mixed_capture(g,b,"mixed-impact-"+str(g.ticks),ids,current_target):
      b.dispose();return false
     last_capture_tick=g.ticks
  if ["spear","bow","horse"].all(func(k):return hit_roles.has(k)) and ["spear","bow"].all(func(k):return observed.get(k,[]).any(func(c):return String(c).to_lower()=="attack")) and sampled_mount_attack and sampled_mount_impact:
   mixed["actual_all_paid_roles_hit_and_native_pose_observed"]=true
   break
  if current_target>=0 and mixed_alive(g,current_target) and mixed_current(g,g.people[current_target].pos) and ids.any(func(id):return g.people[id].mode=="attack" and g.people[id].attack.get("id",-1)==current_target):continue
  if step%8!=0:continue
  if not mixed_camera(g,b,ids,29.):continue
  var target:Dictionary=mixed_target(g,b,ids,targets)
  if not target.is_empty() and targets.size()<4:
   current_target=int(target.id);targets.append(current_target)
   if not await mixed_capture(g,b,"mixed-contact-"+str(current_target),ids,current_target):
    b.dispose();return false
   # Capture adds no game tick; still exact same real native projected target.
   var refreshed:Dictionary=mixed_target(g,b,ids,targets.filter(func(x):return x!=current_target))
   if refreshed.get("id",-1)!=current_target:
    ck(false,"actual target changed during camera/readout no duplicate dispatch");break
   var r:Dictionary=mixed_q(b,"world_tap_px",{"at":refreshed.p})
   if not r.get("accepted",false) or r.snapshot.hud.status!="部隊已出發迎敵。":
    ck(false,"actual direct native opposing context attack denied");break
   mixed.contacts.append({"id":current_target,"kind":target.kind,"tick":g.ticks,"actual_raw_context_attack":true,"actual_current_native_status":r.snapshot.hud.status})
   continue
  if current_target<0 or not mixed_alive(g,current_target) or not mixed_current(g,g.people[current_target].pos):
   if moves.size()<6 and ids.all(func(id):return g.people[id].mode=="idle"):
    if mixed_move_toward(g,b,ids,moves):current_target=-1
 var complete:bool=bool(mixed.get("actual_all_paid_roles_hit_and_native_pose_observed",false))
 mixed["actual_native_mount_attack_pose_sampled"]=sampled_mount_attack
 mixed["actual_native_mount_committed_impact_pose_sampled"]=sampled_mount_impact
 mixed["actual_native_mount_local_pose_differs_from_baseline"]=actual_mount_pose_changed
 mixed["actual_native_mount_wire_clip_not_inferred"]=true
 mixed["actual_encounter_elapsed_ticks"]=g.ticks-initial_tick
 mixed["actual_hit_roles"]=hit_roles
 mixed["actual_target_count"]=targets.size()
 if complete:
  var keep:Dictionary=b.snapshot(true)
  b.qa_mounted_visual_current_source=false
  var disabled:Dictionary=b.snapshot(true)
  b.qa_mounted_visual_current_source=true
  var enabled:Dictionary=b.snapshot(true)
  var reset_rows:Array=enabled.actors.filter(func(r):return int(r.id)==int(ids[2]))
  var no_old_event:bool=reset_rows.size()==1 and reset_rows[0].has("mounted_visual_pose") and not reset_rows[0].has("mounted_visual_event")
  var same:bool=mixed_strip_mounted(keep)==mixed_strip_mounted(disabled) and mixed_strip_mounted(disabled)==mixed_strip_mounted(enabled)
  mixed["actual_mounted_wire_same_frame_optout_reset_no_event_replay"]=no_old_event and same
  if not ck(no_old_event and same,"actual same-frame default off/on no previous committed event replay"):b.dispose();return false
 b.dispose()
 return ck(complete,"all genuine paid mixed role strike cooldown resets, exact spear/bow current native attack clip and actual horse procedural source pose; no fictitious mounted clip")
