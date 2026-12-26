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
 var data={"checks":checks,"failures":failures,"lineage":lineage,"actual_stock_rows":actual_stock_rows,"native_only":true,"webgpu_rendered":false,"paid_facts":paid_facts,"market_facts":market_facts,"advanced_facts":advanced_facts,"native_role_geometry":native_role_geometry,"actual_armour_stage":actual_armour_stage,"opening_latch":opening_latch,"actual_close_stages":actual_close_stages,"actual_product_scenario":false,"horse_paid":horse_paid,"horse_stages":horse_stages,"actual_close_camera_actions":actual_close_camera_actions,"actual_close_settle_samples":actual_close_settle_samples,"actual_close_world_delta_max_m":actual_close_world_delta_max}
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
var actual_close_camera_actions:Array=[]
var actual_close_settle_samples:Array=[]
var actual_close_world_delta_max:float=0.
func exact_actor_authority_without_visual_clock(a:Array,b:Array,max_drift:float=.005)->bool:
 if a.size()!=b.size():return false
 for i:int in a.size():
  var aa:Dictionary=a[i].duplicate(true)
  var bb:Dictionary=b[i].duplicate(true)
  # Native bridge source exports model.global_position (actual visual
  # interpolation), distinct from exact logical cell. Allow only <=5mm
  # visual settling drift after bounded no-tick wait; retain measured max.
  var aw:Array=aa.world;var bw:Array=bb.world
  var drift:float=Vector3(float(aw[0]),float(aw[1]),float(aw[2])).distance_to(Vector3(float(bw[0]),float(bw[1]),float(bw[2])))
  actual_close_world_delta_max=maxf(actual_close_world_delta_max,drift)
  if max_drift>=0. and drift>max_drift:return false
  aa.erase("world");bb.erase("world")
  if aa.has("visual") and bb.has("visual"):
   var va:Dictionary=aa.visual
   var vb:Dictionary=bb.visual
   if va.has("phase") and vb.has("phase"):
    if typeof(va.phase)!=TYPE_FLOAT and typeof(va.phase)!=TYPE_INT:return false
    if typeof(vb.phase)!=TYPE_FLOAT and typeof(vb.phase)!=TYPE_INT:return false
    va.erase("phase");vb.erase("phase")
  if aa!=bb:return false
 return true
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
# Additive actual native camera witness after all prior real paid packets.
# No camera property mutation in this fixture. Only existing authorized
# bridge camera commands, exact current actor position and rendered frame.
func capture_actual_horse_close(g,id:int)->bool:
 var b=Bridge.new(v,true)
 b.qa_r190_count_art=true;b.qa_r216_nonwood_art=true
 var before:Dictionary=b.snapshot()
 var tick:int=g.ticks
 var target:Dictionary=g.people[id]
 var settled:bool=false
 # Exact existing native draw/view refresh can continue interpolation
 # after the final model tick. Let the actual visual pose settle, with
 # bounded 32 frames and exact no-tick/no-fog/no-model mutation.
 for i:int in 16:
  await frames(2)
  var next:Dictionary=b.snapshot()
  var now:Array=next.actors.filter(func(x):return x.id==id)
  var prev:Array=before.actors.filter(func(x):return x.id==id)
  if now.size()!=1 or prev.size()!=1 or g.ticks!=tick or next.terrain!=before.terrain or next.sites!=before.sites:b.dispose();return ck(false,"actual camera visual settle no model mutation")
  var d:float=Vector3(float(now[0].world[0]),float(now[0].world[1]),float(now[0].world[2])).distance_to(Vector3(float(prev[0].world[0]),float(prev[0].world[1]),float(prev[0].world[2])))
  actual_close_settle_samples.append({"iteration":i,"actual_tick":g.ticks,"actual_horse_world":now[0].world,"actual_visual_drift_m":d})
  if not ck(exact_actor_authority_without_visual_clock(next.actors,before.actors,-1.),"actual visual settle exact logical actors no model mutation"):b.dispose();return false
  var same_model:bool=exact_actor_authority_without_visual_clock(next.actors,before.actors)
  before=next
  if d<=.001 and same_model:
   settled=true
   break
 if not ck(settled,"actual bounded visual interpolation settled before native camera"):b.dispose();return false
 actual_close_world_delta_max=0.

 if not ck(v.visible_now(target.pos) and g._visible(0,target.pos) and before.view.orthographic_size==29.0,"actual close starting native current horse and original view"):b.dispose();return false
 for i:int in 2:
  var reply:Dictionary=request(b,"camera",910+i,{"pan":[0.0,0.0],"zoom":0.5})
  if not ck(reply.accepted,"actual authorized native camera zoom "+str(i)):b.dispose();return false
  await frames(4)
  actual_close_camera_actions.append({"type":"native_bridge_camera_zoom","request_id":910+i,"accepted":reply.accepted,"actual_view":b.snapshot().view,"actual_tick":g.ticks})
 var mid:Dictionary=b.snapshot()
 if not ck(mid.view.orthographic_size==12.0 and g.ticks==tick and mid.terrain==before.terrain and exact_actor_authority_without_visual_clock(mid.actors,before.actors) and mid.sites==before.sites,"actual native minimum 12m camera only, authority unchanged"):b.dispose();return false
 var visible_target:Array=mid.actors.filter(func(x):return x.id==id and x.kind=="horse")
 if not ck(visible_target.size()==1,"actual current horse exact projected world pose"):b.dispose();return false
 var source_world:Array=visible_target[0].world
 var actual_world:=Vector3(float(source_world[0]),float(source_world[1]),float(source_world[2]))
 var screen:Vector2=v.camera.unproject_position(actual_world)
 var center:Vector2=v.get_viewport().get_visible_rect().get_center()
 var delta:Vector2=screen-center
 var pan_reply:Dictionary=request(b,"camera",912,{"pan":[delta.x,delta.y],"zoom":1.0})
 if not ck(pan_reply.accepted,"actual authorized native camera pan to current paid horse"):b.dispose();return false
 await frames(4)
 var after:Dictionary=b.snapshot()
 actual_close_camera_actions.append({"type":"native_bridge_camera_pan","request_id":912,"accepted":pan_reply.accepted,"actual_view":after.view,"actual_tick":g.ticks,"actual_native_actor_id":id,"actual_source_actor_target":after.actors.filter(func(x):return x.id==id)})
 var final_target:Array=after.actors.filter(func(x):return x.id==id)
 if not ck(final_target.size()==1,"actual camera final same trained actor world pose"):b.dispose();return false
 var final_world:Array=final_target[0].world
 var projected:Vector2=v.camera.unproject_position(Vector3(float(final_world[0]),float(final_world[1]),float(final_world[2])))
 if not ck(after.view.orthographic_size==12.0 and projected.distance_to(center)<2.0 and g.ticks==tick and after.terrain==before.terrain and after.sites==before.sites and exact_actor_authority_without_visual_clock(after.actors,before.actors) and after.stocks==before.stocks,"actual native camera centered exact current actor, no gameplay/fog mutation"):b.dispose();return false
 b.dispose()
 return await capture_horse(g,id,"close-arrived")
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
 if not await capture_actual_horse_close(g,horse_ids[0]):finish();return
 ck(files()==initial,"actual paid cavalry no save writes")
 prelude_controller=null
 var view_id:int=v.get_instance_id();var host_id:int=h.get_instance_id()
 g=null;v=null;h.queue_free();h=null
 await frames(8)
 ck(not is_instance_id_valid(view_id) and not is_instance_id_valid(host_id),"actual native scene cleanup before deferred finish")
 ck(files()==initial,"actual native clean no save writes")
 finish.call_deferred()
