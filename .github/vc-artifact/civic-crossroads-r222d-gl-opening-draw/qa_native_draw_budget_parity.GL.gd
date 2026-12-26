extends SceneTree
## Run against isolated actual R164 product checkout plus R180 files, no game args.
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
var count:int=0
var arm:String=""
var phase:String="save"
var implementation:String=""
var cold_actual:Dictionary={}
var proof_trace:Array=[]
var draw_trace:Array=[]
var draw_frame_stats:Array=[]
var save_digest:String=""
var initial_mask:int=-1
var final_mask:int=-1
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
 var data={"schema":"vc-r222d-actual-native-gl-opening-draw-v1","checks":checks,"failures":failures,"lineage":lineage,"count":count,"arm":arm,"phase":phase,"implementation":implementation,"actual_cold":cold_actual,"native_only":true,"webgpu_rendered":false,"native_draw_mask_trace":draw_trace,"actual_native_frame_stats":draw_frame_stats,"actual_core_trace":proof_trace,"actual_saved_transport_sha256":save_digest,"initial_mask":initial_mask,"final_mask":final_mask,"actual_display_server":DisplayServer.get_name(),"actual_video_adapter":RenderingServer.get_video_adapter_name(),"actual_gl_opening_scope_only":true,"actual_raw_cold_claim":false,"public":false}
 var dest:=FileAccess.open(OS.get_environment("VC_R185_RECEIPT"),FileAccess.WRITE)
 if dest!=null:
  dest.store_string(JSON.stringify(data));dest.close()
 else:failures.append("actual receipt write failed")
 print("R185_NATIVE_RESULT ",JSON.stringify(data))
 quit(0 if failures.is_empty() else 1)
func canonical(s:Dictionary)->Dictionary:
 var d:Dictionary=s.duplicate(true);d.erase("sequence");d.erase("native_draw_budget")
 if not d.get("active",false):return d
 for a:Dictionary in d.actors:
  if a.has("visual"):a.visual.erase("phase")
 for r:Dictionary in d.hud.commands:r.erase("token")
 for r:Dictionary in d.hud.lifecycle_commands:r.erase("token")
 d.hud.commands.sort_custom(func(a,b):return JSON.stringify(a)<JSON.stringify(b))
 d.hud.lifecycle_commands.sort_custom(func(a,b):return JSON.stringify(a)<JSON.stringify(b))
 return d
func observe(label_:String,b):
 proof_trace.append({"label":label_,"actual_core":canonical(b.snapshot())})
func exact_camera_points(s:Dictionary)->Dictionary:
 var points:Dictionary={}
 for a:Dictionary in s.actors:
  var model:Node3D=v.units[a.id]
  var p:Vector2=v.camera.unproject_position(model.global_position+Vector3.UP*.52)
  points[str(a.id)]={"point":[p.x,p.y],"visible":model.visible,"visible_in_tree":model.is_visible_in_tree(),"world":a.world,"yaw":a.yaw}
 return points
func frame_stats(label_:String):
 await frames(3)
 draw_frame_stats.append({"label":label_,"actual_frame_draw_calls":int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),"actual_frame_primitives":int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),"actual_camera_mask":v.camera.cull_mask,"actual_model_tick":v.sim.ticks})
func draw_step(b,state:String,sid:int,hb:int,now_ms:int,expected_mask:int,label_:String)->bool:
 var r:Dictionary=b.qa_native_draw_reconcile(state,sid,hb,now_ms)
 draw_trace.append({"label":label_,"actual":r,"actual_camera_mask":v.camera.cull_mask})
 await frame_stats(label_)
 return ck(not r.is_empty() and v.camera.cull_mask==expected_mask and r.actual_native_camera_mask==expected_mask,"actual exact camera render-mask "+label_)
func run():
 lineage=3;count=int(OS.get_environment("VC_R222_COUNT"));arm=OS.get_environment("VC_R222_ARM");phase=OS.get_environment("VC_R222_PHASE");implementation=OS.get_environment("VC_R222_IMPL")
 if count not in [2,4,6] or arm!="external" or phase!="save" or implementation!="candidate" or (implementation=="official" and arm!="native") or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:=files()
 var profile:String=ProjectSettings.globalize_path("user://").simplify_path()
 var data_home:String=OS.get_environment("XDG_DATA_HOME").simplify_path()
 if not ck(not data_home.is_empty() and profile.begins_with(data_home+"/") and DirAccess.open("user://")!=null and (initial.is_empty() if phase=="save" else not initial.is_empty()),"correct phase readable isolated saves under dedicated XDG"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 var title_bridge=Bridge.new(v,true)
 ck(not title_bridge.snapshot().active,"title scope denied")
 title_bridge.dispose()
 if not await raw("NewPockets"+str(count)):finish();return
 var mode:String="CrossroadsNewTimber" if lineage==3 else "CrossroadsNewStandard"
 if not await raw(mode) or not ck(await wait_for(ready),"fresh ordinary map ready"):finish();return
 v.set_process(false)
 if not ck(v.sim.ticks in [0,1],"actual opening deterministic tick0/1"):finish();return
 if v.sim.ticks==0:v.advance_one()
 v.refresh(0.)
 if not ck(v.sim.ticks==1,"actual same native opening tick1"):finish();return
 var g=v.sim
 if not ck(Versions.version(v.bots)==lineage and Versions.controller(g,v.bots),"exact live model + AI lineage"):finish();return
 ck(v._web_render_bridge==null,"default native presentation no Web host")
 var b=Bridge.new(v,true)
 b.qa_r190_count_art=true;b.qa_r216_nonwood_art=true
 initial_mask=v.camera.cull_mask
 var actual_before:Dictionary=b.snapshot()
 var projection_before:=exact_camera_points(actual_before)
 await frame_stats("actual original matched native before")
 ck(initial_mask>0 and not actual_before.has("native_draw_budget"),"default native original nonzero camera mask and wire absent")
 if not ck(DisplayServer.get_name()!="headless" and not RenderingServer.get_video_adapter_name().is_empty(),"actual graphical native display and driver, not headless"):finish();return
 var sid:int=b.session();b.qa_r222_draw_budget=true
 var core_before:=canonical(actual_before)
 proof_trace.append({"label":"actual-gl-opening-before","actual_core":core_before,"actual_actor_projection":projection_before})
 if not await draw_step(b,"preload",0,0,1000,0,"actual matched preload mask zero"):finish();return
 var m0:Dictionary=b.snapshot()
 ck(canonical(m0)==core_before and exact_camera_points(m0)==projection_before and v.sim.ticks==1,"actual same native projection, actor model, HUD and current fog while cull zero")
 proof_trace.append({"label":"actual-gl-opening-mask-zero","actual_core":canonical(m0),"actual_actor_projection":exact_camera_points(m0)})
 if not await draw_step(b,"presented",sid,1,1100,0,"actual current external heartbeat mask zero"):finish();return
 if not await draw_step(b,"native",sid,1,1200,initial_mask,"actual explicit native restore original mask"):finish();return
 var restored:Dictionary=b.snapshot()
 ck(canonical(restored)==core_before and exact_camera_points(restored)==projection_before and v.sim.ticks==1,"actual restored native projection/model/fog remains exact")
 proof_trace.append({"label":"actual-gl-opening-restored","actual_core":canonical(restored),"actual_actor_projection":exact_camera_points(restored)})
 var stats:Array=draw_frame_stats
 ck(stats.size()==4 and stats[0].actual_frame_draw_calls>0 and stats[0].actual_frame_primitives>0,"actual original native frame has real draws and primitives")
 if stats.size()==4:
  ck(stats[1].actual_frame_draw_calls<stats[0].actual_frame_draw_calls and stats[2].actual_frame_draw_calls<stats[0].actual_frame_draw_calls and stats[1].actual_frame_primitives<stats[0].actual_frame_primitives and stats[2].actual_frame_primitives<stats[0].actual_frame_primitives,"actual native masked graphics draws AND primitives reduced")
  ck(stats[3].actual_frame_draw_calls>stats[2].actual_frame_draw_calls and stats[3].actual_frame_primitives>stats[2].actual_frame_primitives,"actual restored native graphics submits more draws and primitives")
  ck(stats.all(func(row):return int(row.actual_model_tick)==1),"actual baseline/masked/restored all same original model tick")
 ck(files()==initial,"actual GL presentation-only test writes no save")
 b.dispose();final_mask=v.camera.cull_mask
 ck(final_mask==initial_mask,"actual dispose preserves exact original camera mask")
 finish()
