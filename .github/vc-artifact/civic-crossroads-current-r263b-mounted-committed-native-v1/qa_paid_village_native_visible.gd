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
 var data={"checks":checks,"failures":failures,"lineage":lineage,"actual_stock_rows":actual_stock_rows,"native_only":true,"webgpu_rendered":false,"paid_facts":paid_facts,"market_facts":market_facts,"advanced_facts":advanced_facts,"native_role_geometry":native_role_geometry,"actual_armour_stage":actual_armour_stage,"opening_latch":opening_latch,"actual_close_stages":actual_close_stages,"actual_product_scenario":false,"horse_paid":horse_paid,"horse_stages":horse_stages,"actual_mounted_committed_combat":mounted_combat}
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
var horse_stages:Array=[]
var horse_paid:Dictionary={}
var mounted_combat:Dictionary={}
func capture_horse(g,id:int,stage:String)->bool:
 var tick:int=g.ticks
 var a:Dictionary=g.people[id]
 v.refresh(0.);await frames(5);v.refresh(0.)
 if not ck(g.ticks==tick and v.units.has(id) and v.visible_now(a.pos) and g._visible(0,a.pos),"actual own current paid horse "+stage):return false
 var n:Node3D=v.units[id]
 if not ck(n.has_meta("mount_body") and n.has_meta("mount_rider") and n.has_meta("mount_legs") and n.has_meta("mount_lance") and not n.has_meta("rig_anim"),"actual source native procedural mounted role, never pretend licensed donor or rig animation"):return false
 var body:Node3D=n.get_meta("mount_body")
 if not ck(is_instance_valid(body) and n.is_ancestor_of(body),"actual source native mount body exact actor subtree"):return false
 var tri:int=0
 var whole_tri:int=0
 var core_tri:int=0
 var core_meshes:int=0
 var cloth_count:int=0
 var cloth_tri:int=0
 var presentation_counts:Array=[]
 var cloth_exact:=true
 var presentation_exact:=true
 var actual_mesh_rows:Array=[]
 for node:Node in n.find_children("*","MeshInstance3D",true,false):
  var mi:MeshInstance3D=node
  if mi.mesh==null:continue
  var qtri:int=0
  for k:int in mi.mesh.get_surface_count():
   var ar:Array=mi.mesh.surface_get_arrays(k)
   var ix=ar[Mesh.ARRAY_INDEX]
   qtri+=int(ix.size()/3) if ix is PackedInt32Array and not ix.is_empty() else int(ar[Mesh.ARRAY_VERTEX].size()/3)
  var inside:bool=body.is_ancestor_of(mi)
  whole_tri+=qtri
  if inside:
   tri+=qtri
   if mi.name=="CompactFieldSaddleCloth":
    cloth_count+=1;cloth_tri+=qtri;cloth_exact=cloth_exact and mi.get_parent()==body and mi.mesh is ArrayMesh and qtri==24
   else:core_tri+=qtri;core_meshes+=1
  else:
   presentation_counts.append(qtri);presentation_exact=presentation_exact and mi.get_parent()==n and mi.mesh is TorusMesh
  actual_mesh_rows.append({"path":str(n.get_path_to(mi)),"triangles":qtri,"inside_actual_mount_body":inside,"mesh_class":mi.mesh.get_class(),"mesh_resource_path":mi.mesh.resource_path})
 presentation_counts.sort()
 print("R260_MOUNT_BODY_DIAGNOSTIC ",JSON.stringify({"stage":stage,"actual_body_triangles":tri,"actual_core_triangles":core_tri,"actual_core_meshes":core_meshes,"actual_compact_cloth_count":cloth_count,"actual_compact_cloth_triangles":cloth_tri,"actual_external_triangle_rows":presentation_counts,"actual_whole_actor_triangles":whole_tri,"rows":actual_mesh_rows}))
 if not ck(core_tri==4178 and core_meshes==30 and cloth_count==1 and cloth_tri==24 and cloth_exact and tri==4202 and presentation_exact and presentation_counts==[160,180] and whole_tri==4542,"actual native original source core4178 plus exact legitimate current cloth24 and external selection340, no unknown mesh"):return false
 var b=Bridge.new(v,true)
 b.qa_r190_count_art=true;b.qa_r216_nonwood_art=true
 # Current official bridge may report missing rig_anim for horse; preserve
 # actual model/frame/packet and strict log HOLD, never suppress errors.
 var before:Dictionary=b.snapshot()
 await RenderingServer.frame_post_draw
 var packet:Dictionary=b.snapshot()
 var image:Image=root.get_texture().get_image()
 var rows:Array=packet.actors.filter(func(x):return x.id==id and x.kind=="horse" and x.seat==0 and x.hp==116.)
 if not ck(packet.tick==tick and before.session==packet.session and before.view==packet.view and before.terrain==packet.terrain and before.sites==packet.sites and before.stocks==packet.stocks and rows.size()==1 and image!=null and image.get_size()==Vector2i(844,390),"actual native current authoritative horse wire and genuine frame "+stage):b.dispose();return false
 var path:String=OS.get_environment("VC_ACTUAL_CLOSE_DIR")+"/horse-"+stage
 var f:=FileAccess.open(path+".json",FileAccess.WRITE)
 var raw_packet:String=JSON.stringify(packet)
 if not ck(f!=null,"actual horse wire file"):b.dispose();return false
 f.store_string(raw_packet);f.close()
 if not ck(FileAccess.get_sha256(path+".json")==raw_packet.sha256_text() and image.save_png(path+".png")==OK,"actual current paid horse original image and packet bytes"):b.dispose();return false
 var rider:Node3D=n.get_meta("mount_rider");var legs:Array=n.get_meta("mount_legs")
 var native_legs:Array=[]
 for leg:Dictionary in legs:
  native_legs.append({"hip":[leg.hip.x,leg.hip.y,leg.hip.z],"upper":str(leg.upper.transform),"lower":str(leg.lower.transform),"hoof":str(leg.hoof.transform)})
 horse_stages.append({"stage":stage,"actor":rows[0],"native_model_mode":a.mode,"tick":tick,"native_source_mount_body":str(body.transform),"native_source_mount_rider":str(rider.transform),"native_source_legs":native_legs,"native_source_triangles":core_tri,"actual_native_compact_cloth_triangles":cloth_tri,"actual_native_body_triangles":tri,"native_whole_actor_triangles":whole_tri,"actual_native_mesh_subtree_rows":actual_mesh_rows,"actual_native_genuine_frame":true,"actual_native_current":true,"actual_packet_sha256":FileAccess.get_sha256(path+".json"),"actual_native_png_sha256":FileAccess.get_sha256(path+".png"),"view":packet.view,"actual_private_paid_model_controlled":true,"actual_raw_browser":false,"public":false})
 b.dispose();return true
func exact_move_horses(g,controller:RefCounted,ids:Array)->bool:
 var result:Array=[]
 for seat:int in ids.size():
  var id:int=ids[seat];var a:Dictionary=g.people[id];var start:Vector2i=a.pos
  var choices:Array=g.map.area(g.players[seat].entry,6).filter(func(c):return c!=start and g.map.distance(c-start)>=5 and g._free(c) and g._visible(seat,c))
  choices.sort_custom(func(a,b):
   var da:int=g.map.distance(a-g.players[seat].entry);var db:int=g.map.distance(b-g.players[seat].entry)
   return da<db or (da==db and (a.y<b.y or (a.y==b.y and a.x<b.x))))
  var ok:=false
  for c:Vector2i in choices:
   var before:Array=g.bank(seat).duplicate();var tick:int=g.ticks
   if not g.order_move(seat,id,c):continue
   if not ck(g.bank(seat)==before and g.ticks==tick,"actual ordinary horse move no charge or tick injection"):return false
   result.append({"seat":seat,"actor":id,"start":[start.x,start.y],"goal":[c.x,c.y],"order_tick":tick});ok=true;break
  if not ck(ok,"actual current legal ordinary horse movement"):return false
 var own:Dictionary=result[0];var moved:=false
 for i:int in 120:
  if not controller.adv_tick():return false
  var a:Dictionary=g.people[ids[0]]
  if a.pos!=Vector2i(own.start[0],own.start[1]) and a.mode=="move":
   moved=true;break
 if not ck(moved,"actual paid horse changed native cell with move order still active"):return false
 if not await capture_horse(g,ids[0],"moving"):return false
 while not result.all(func(o):return g.people[o.actor].pos==Vector2i(o.goal[0],o.goal[1])):
  if not controller.adv_tick():return false
 for o:Dictionary in result:
  o["end_tick"]=g.ticks;o["actual_end"]=[g.people[o.actor].pos.x,g.people[o.actor].pos.y]
 horse_paid["movement"]=result
 return ck(result.size()==4 and result.all(func(o):return o.actual_end==o.goal),"all four actual paid horse move orders fulfilled")
# Separate actual legal combat witness. No native model mutation, no AI,
# no free spawn, no target/HP/cooldown/tick injection, no synthetic event.
func prove_mounted_committed_hit(g,controller:RefCounted,ids:Array)->bool:
 var own_id:int=ids[0];var foe_id:int=ids[2]
 var own:Dictionary=g.people[own_id];var foe:Dictionary=g.people[foe_id]
 if not ck(own.kind=="horse" and foe.kind=="horse" and not g.allied(own.seat,foe.seat) and own.hp==116. and foe.hp==116.,"actual original paid opposing cavalry actors"):return false
 var choices:Array=g.map.area(Vector2i.ZERO,12).filter(func(c):return c.x>0 and g.map.distance(c-(-c)) in [6,7,8] and g._free(c) and g._free(-c))
 choices.sort_custom(func(a,b):
  var da:int=g.map.distance(a-Vector2i(3,0));var db:int=g.map.distance(b-Vector2i(3,0))
  return da<db or (da==db and (a.y<b.y or (a.y==b.y and a.x<b.x))))
 if not ck(not choices.is_empty(),"actual neutral legal opposite approach cells"):return false
 var p:Vector2i=choices[0];var q:Vector2i=-p
 var order_tick:int=g.ticks;var start_bank:Array=[g.bank(0).duplicate(),g.bank(2).duplicate()]
 if not ck(g.order_move(0,own_id,p) and g.order_move(2,foe_id,q) and g.ticks==order_tick and g.bank(0)==start_bank[0] and g.bank(2)==start_bank[1],"actual legal ordinary scouting convergence, no charge or injected tick"):return false
 var arrived:=false
 for i:int in 1000:
  if not controller.adv_tick():return false
  if g.people[own_id].pos==p and g.people[foe_id].pos==q:
   arrived=true;break
 if not ck(arrived,"actual controlled ordinary cavalry convergence within bounded ticks"):return false
 own=g.people[own_id];foe=g.people[foe_id];v.refresh(0.);await frames(5);v.refresh(0.)
 if not ck(g._visible(0,foe.pos) and v.visible_now(foe.pos) and own.hp==116. and foe.hp==116. and own.cool<=.00001 and g.map.distance(own.pos-foe.pos) in [6,7,8],"exact actual currently visible opposing native target before attack order"):return false
 var before_hp:float=foe.hp;var before_tick:int=g.ticks;var before_pos:Vector2i=own.pos;var before_bank:Array=g.bank(0).duplicate()
 if not ck(g.attack(0,own_id,"unit",foe_id) and own.mode=="attack" and foe.hp==before_hp and g.ticks==before_tick and g.bank(0)==before_bank,"actual accepted attack mode alone is NOT committed hit, exact model/state unchanged"):return false
 if not await capture_horse(g,own_id,"combat-order-no-hit"):return false
 var walk_before_hit:=false;var committed:=false;var walked_tick:=0;var event_tick:=0;var ticks:Array=[];var old_hp:float=before_hp;var final_hp:float=before_hp;var cooldown:float=0.
 for i:int in 150:
  var prior:float=foe.hp;var prior_tick:int=g.ticks
  if not controller.adv_tick():return false
  own=g.people[own_id];foe=g.people[foe_id]
  if not ck(g.ticks==prior_tick+1,"actual combat witness native one-tick advance"):return false
  ticks.append({"tick":g.ticks,"actor_cell":[own.pos.x,own.pos.y],"mode":own.mode,"target_hp":foe.hp,"actor_cool":own.cool})
  if foe.hp==prior and own.mode=="attack" and own.pos!=before_pos and not walk_before_hit:
   walk_before_hit=true;walked_tick=g.ticks
   if not await capture_horse(g,own_id,"combat-walk-no-hit"):return false
  if foe.hp<prior:
   committed=true;event_tick=g.ticks;old_hp=prior;final_hp=foe.hp;cooldown=own.cool;break
 if not ck(walk_before_hit and committed and event_tick>walked_tick and final_hp<old_hp and old_hp==before_hp and cooldown>0. and own.mode=="attack","actual committed native combat hit after visible walking attack-mode, cooldown reset observed"):return false
 if not ck(g._visible(0,foe.pos) and own.hp==116. and foe.hp>0.,"actual current living visible opponent/hit actor"):return false
 if not await capture_horse(g,own_id,"combat-committed-hit"):return false
 mounted_combat={"actual_native_controlled_model":true,"actual_actor_id":own_id,"actual_visible_enemy_id_private_QA":foe_id,"actual_approach_cells":[[p.x,p.y],[q.x,q.y]],"actual_approach_order_tick":order_tick,"actual_attack_order_tick":before_tick,"actual_attack_mode_before_hit":true,"actual_walk_tick_before_hit":walked_tick,"actual_committed_hit_tick":event_tick,"actual_target_hp_before":old_hp,"actual_target_hp_after":final_hp,"actual_cooldown_reset":cooldown,"actual_native_ticks":ticks,"actual_gameplay_mutated_by_fixture":false,"actual_mounted_visual_event_source_not_added":true,"actual_new_renderer":false,"public":false}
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
 var starts:Array=[]
 for p:Dictionary in g.players:starts.append({"bank":p.bank.duplicate(),"deposit":p.deposited.duplicate(),"workers":p.worker_ids.duplicate(),"troops":p.troop_ids.duplicate()})
 if not ck(prelude_controller.adv_place("stable",[0,84,0],Vector2i(8,8)),"actual legal four-seat stable construction paid 84 wood"):finish();return
 if not ck(g.sites.size()==12,"actual four new stable sites and no extras"):finish();return
 for i:int in range(8,12):
  var site:Dictionary=g.sites[i]
  if not ck(site.kind=="stable" and site.owner==i-8 and site.done and site.hp==190.0 and g.site_footprint(site.kind,site.pos).all(func(c):return g.blockers.has(c)),"actual paid stable exact whole physical footprint/health"):finish();return
 if not ck(prelude_controller.advance_train("horse",[43,12,15],"stable"),"actual legal four-seat horse paid 43 food,12 wood,15 iron"):finish();return
 var horse_ids:Array=prelude_controller.advanced_units.get("horse",[])
 if not ck(horse_ids.size()==4,"actual one newly trained horse per seat"):finish();return
 var accounting:Array=[]
 for p:Dictionary in g.players:
  var a:Dictionary=g.people[horse_ids[p.seat]];var st:Dictionary=starts[p.seat];var fee:Array=[43,96,15];var expected:Array=[]
  for k:int in 3:expected.append(st.bank[k]+p.deposited[k]-st.deposit[k]-fee[k])
  accounting.append({"seat":p.seat,"bank":p.bank.duplicate(),"expected":expected,"deposit":p.deposited.duplicate()})
  if not ck(a.kind=="horse" and a.seat==p.seat and a.hp==116. and p.bank==expected and p.worker_ids==st.workers and p.troop_ids.size()==st.troops.size()+1,"actual trained model role/HP/owner and exact bank/deposit accounting"):finish();return
 horse_paid={"stable_and_training_orders":prelude_controller.advanced_orders,"horse_ids":horse_ids,"paid_accounting":accounting,"native_tick_at_training":g.ticks,"fee":[43,96,15],"actual_no_ai_in_controlled_research":true}
 if not await capture_horse(g,horse_ids[0],"idle"):finish();return
 if not await exact_move_horses(g,prelude_controller,horse_ids):finish();return
 if not await capture_horse(g,horse_ids[0],"arrived"):finish();return
 if not await prove_mounted_committed_hit(g,prelude_controller,horse_ids):finish();return
 ck(files()==initial,"actual paid cavalry no save writes")
 prelude_controller=null
 var view_id:int=v.get_instance_id();var host_id:int=h.get_instance_id()
 g=null;v=null;h.queue_free();h=null
 await frames(8)
 ck(not is_instance_id_valid(view_id) and not is_instance_id_valid(host_id),"actual native scene cleanup before deferred finish")
 ck(files()==initial,"actual native clean no save writes")
 finish.call_deferred()
