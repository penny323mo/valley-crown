extends SceneTree
## Actual R190 official PCK, one private optional bridge source overlay, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
const CameraCPU=preload("res://frontier_r271_cpu_camera.gd")
var cpu=CameraCPU.new()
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
 var payload:Dictionary={"schema":"vc-r271c-actual-preoversample-window-ray-geometry-v1","arm":arm,"checks":checks,"failures":failures,"lineage":lineage,"native_only":true,"webgpu_rendered":false,"actual_paid":result.get("actual_paid",false),"actual_readonly_preview":result.get("actual_readonly_preview",false),"public":false,"result":result,"trace":trace}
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
func rows(s:Dictionary,action:String)->Array:
 return s.hud.commands.filter(func(c):return c.action==action and c.method=="grand_slot")
func capture(b,path:String)->bool:
 var s:Dictionary=b.snapshot()
 var f:=FileAccess.open(OS.get_environment("VC_R198_OUT").path_join(path),FileAccess.WRITE)
 if f==null:return ck(false,"actual snapshot write "+path)
 f.store_string(JSON.stringify(s));f.close();return true
func normalized(s:Dictionary)->Dictionary:
 var x:Dictionary=s.duplicate(true);x.erase("sequence")
 for a:Dictionary in x.actors:
  if a.has("visual"):a.visual.erase("phase")
 for row:Dictionary in x.hud.commands:row.erase("token")
 for row:Dictionary in x.hud.lifecycle_commands:row.erase("token")
 x.hud.commands.sort_custom(func(a,b):return JSON.stringify(a)<JSON.stringify(b))
 x.hud.lifecycle_commands.sort_custom(func(a,b):return JSON.stringify(a)<JSON.stringify(b))
 return x
func actual_house_button()->Button:
 var node:=v.find_child("GrandAction0",true,false) as Button
 if node==null or not node.is_visible_in_tree() or node.disabled:return null
 var controls:Variant=v.get("grand_controls")
 if not is_instance_valid(controls) or not is_same(controls.buttons[0],node) or controls.actions[0]!="grand_house" or not controls._actions_open():return null
 return node
func select_worker(b)->int:
 var g=v.sim
 var ids:Array=g.players[0].worker_ids.duplicate();ids.sort()
 for id:int in ids:
  var a:Dictionary=g.people[id]
  if a.hp<=0. or not v.visible_now(a.pos) or not g._visible(0,a.pos) or not v.units.has(id):continue
  var p:Vector2=v.camera.unproject_position(v.units[id].global_position+Vector3.UP*.52)
  if not b._world_point(v,p):continue
  var r:Dictionary=request(b,"world_tap_px",{"at":xy(p)})
  if r.accepted and v.picked_units()==[id]:return id
 return -1

func model_guard()->String:
 var g=v.sim
 return Marshalls.raw_to_base64(var_to_bytes({"tick":g.ticks,"people":g.people,"sites":g.sites,"stock":g.stock,"players":g.players,"blockers":g.blockers,"bfs_epoch":g._bfs_epoch,"bfs_seen":g._bfs_seen,"bfs_target":g._bfs_target,"bfs_parent":g._bfs_parent,"files":files()})).sha256_text()

func comparison(label:String)->Dictionary:
 var a:Dictionary=cpu.facts()
 var native:Dictionary={"pose":v.camera.global_transform,"size":v.camera.size,"focus":v.focus,"offset":v.match_camera_offset,"physical_viewport_rect":v.get_viewport().get_visible_rect()}
 var facts_exact:bool=a==native
 var source_viewport:Viewport=v.get_viewport()
 var native_window:Window=source_viewport as Window
 var native_camera_rect:Vector2i=native_window.size if native_window!=null else Vector2i.ZERO
 var properties:Dictionary={"actual_native_window_rect":str(native_camera_rect),"actual_cpu_camera_rect":str(cpu.viewport.size),"actual_native_texture_size":str(source_viewport.get_texture().get_size()),"actual_cpu_texture_size":str(cpu.viewport.get_texture().get_size()),"native_stretch":str(source_viewport.get_stretch_transform()),"cpu_stretch":str(cpu.viewport.get_stretch_transform()),"native_canvas":str(source_viewport.global_canvas_transform),"cpu_canvas":str(cpu.viewport.global_canvas_transform),"native_projection":str(v.camera.get_camera_projection()),"cpu_projection":str(cpu.camera.get_camera_projection()),"native_near":v.camera.near,"cpu_near":cpu.camera.near,"native_far":v.camera.far,"cpu_far":cpu.camera.far,"native_aspect":v.camera.keep_aspect,"cpu_aspect":cpu.camera.keep_aspect,"native_offset":[v.camera.h_offset,v.camera.v_offset],"cpu_offset":[cpu.camera.h_offset,cpu.camera.v_offset]}
 var physical_geometry_exact:bool=native_window!=null and native_camera_rect==cpu.viewport.size and source_viewport.get_stretch_transform()==cpu.viewport.get_stretch_transform() and source_viewport.global_canvas_transform==cpu.viewport.global_canvas_transform and v.camera.get_camera_projection()==cpu.camera.get_camera_projection() and v.camera.get_camera_transform()==cpu.camera.get_camera_transform() and v.camera.near==cpu.camera.near and v.camera.far==cpu.camera.far and v.camera.keep_aspect==cpu.camera.keep_aspect and v.camera.h_offset==cpu.camera.h_offset and v.camera.v_offset==cpu.camera.v_offset
 var basis_exact:bool=a.pose.basis==native.pose.basis
 var project_exact:=true;var rows:Array=[]
 for p:Vector2 in [Vector2.ZERO,native.physical_viewport_rect.get_center(),Vector2(100.,100.),native.physical_viewport_rect.end,Vector2(327.,219.)]:
  var q:Vector3=v.ground_on_screen(p);var z:Vector3=cpu.ground_on_screen(p)
  var r:Vector3=v.camera.project_ray_origin(p);var t:Vector3=cpu.camera.project_ray_origin(p)
  var vn:Vector3=v.camera.project_ray_normal(p);var cn:Vector3=cpu.camera.project_ray_normal(p)
  project_exact=project_exact and q==z and r==t and vn==cn and v.camera.unproject_position(q)==cpu.camera.unproject_position(q)
  rows.append({"screen":str(p),"ground_exact":q==z,"ray_origin_exact":r==t,"ray_normal_exact":vn==cn,"screen_projection_exact":v.camera.unproject_position(q)==cpu.camera.unproject_position(q),"native_ground":str(q),"cpu_ground":str(z),"native_ray_origin":[r.x,r.y,r.z],"cpu_ray_origin":[t.x,t.y,t.z],"origin_delta":[r.x-t.x,r.y-t.y,r.z-t.z]})
 return {"label":label,"actual_tick":v.sim.ticks,"pass":facts_exact and project_exact and physical_geometry_exact,"physical_geometry_exact":physical_geometry_exact,"physical_geometry":properties,"actual_basis_exact":basis_exact,"actual_facts_exact":facts_exact,"actual_projection_exact":project_exact,"native_pose":str(native.pose),"cpu_pose":str(a.pose),"native_size":native.size,"cpu_size":a.size,"native_focus":str(native.focus),"cpu_focus":str(a.focus),"native_offset":str(native.offset),"cpu_offset":str(a.offset),"samples":rows}
func run():
 arm=OS.get_environment("VC_R198_ARM");lineage=3
 if arm!="new" or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:Dictionary=files()
 if not ck(initial.is_empty(),"actual fresh isolated profile"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter() or not await raw("NewPockets4") or not await raw("CrossroadsNewTimber") or not ck(await wait_for(ready),"actual ordinary Timber4 ready"):finish();return
 v.set_process(false)
 if not ck(not OS.has_feature("web") and v._web_render_bridge==null and v.camera.cull_mask==1048575 and v.sim.ticks in [0,1],"actual default native optout and frozen opening"):finish();return
 if v.sim.ticks==0:v.advance_one()
 v.refresh(0.)
 var guard:=model_guard()
 var logical:=Vector2i(v.get_viewport().get_visible_rect().size)
 if not ck(cpu.open(root,v.sim,logical,v.focus,v.camera.size),"CPU camera seeded only with actual opening solver focus/size, independent source basis and offset"):finish();return
 result["actual_opening_seed_not_independently_rederived"]=true
 result["actual_camera_comparisons"]=[]
 var prior:=comparison("original_unstretched_hold")
 result["actual_original_geometry_diagnostic"]=prior
 if not ck(prior.actual_basis_exact and prior.actual_facts_exact and not prior.actual_projection_exact and prior.samples.filter(func(x):return not x.ray_origin_exact).size()==4 and prior.samples.all(func(x):return x.ground_exact and x.ray_normal_exact and x.screen_projection_exact),"actual original four off-center ray origin mismatch reproduced without weakening"):finish();return
 var pv:Viewport=v.get_viewport()
 var texture:=Vector2i(pv.get_texture().get_size())
 if not ck(cpu.bind_actual_viewport_geometry(texture,logical,pv.global_canvas_transform),"actual original texture-based geometry diagnostic bound"):finish();return
 var wrong_texture:=comparison("actual_previous_texture_geometry_hold")
 result["actual_previous_texture_geometry_diagnostic"]=wrong_texture
 if not ck(wrong_texture.actual_basis_exact and wrong_texture.actual_facts_exact and not wrong_texture.actual_projection_exact and not wrong_texture.physical_geometry_exact and wrong_texture.samples.filter(func(x):return not x.ray_origin_exact).size()==4,"actual previous oversampled texture HOLD reproduced"):finish();return
 var w:Window=pv as Window
 if not ck(w!=null and w.size==root.size and w.size!=texture,"actual native Window camera dimensions distinct from oversampled texture"):finish();return
 var physical:Vector2i=w.size
 var scale:Vector2=Vector2(physical)/Vector2(logical)
 var exact_stretch:=Transform2D(Vector2(scale.x,0.),Vector2(0.,scale.y),Vector2.ZERO)
 var actual_stretch:Transform2D=pv.get_stretch_transform()
 result["actual_preoversample_geometry"]={"native_window_size":[physical.x,physical.y],"native_texture_size":[texture.x,texture.y],"native_visible_logical":[logical.x,logical.y],"actual_stretch_x":[actual_stretch.x.x,actual_stretch.x.y],"actual_stretch_y":[actual_stretch.y.x,actual_stretch.y.y],"actual_stretch_origin":[actual_stretch.origin.x,actual_stretch.origin.y],"native_stretch_matches_integer_window":actual_stretch==exact_stretch,"stretch_times_logical_exact":actual_stretch*Vector2(logical)==Vector2(physical)}
 if not ck(actual_stretch==exact_stretch and actual_stretch*Vector2(logical)==Vector2(physical),"actual exact native stretch×logical camera-rect integer dimensions"):finish();return
 if not ck(cpu.bind_actual_viewport_geometry(physical,logical,pv.global_canvas_transform),"actual native preoversample Window/logical canvas geometry bound"):finish();return
 var row:=comparison("opening")
 result.actual_camera_comparisons.append(row)
 if not ck(row.pass and guard==model_guard(),"actual exact independent initial source pose/projection with native stretch"):finish();return
 var b=Bridge.new(v,true)
 var commands:Array=[
  {"pan":Vector2(8.,0.),"zoom":1.06},
  {"pan":Vector2(-28.,18.),"zoom":.5},
  {"pan":Vector2(11.,-6.),"zoom":.5},
  {"pan":Vector2(0.,-37.),"zoom":2.},
  {"pan":Vector2(1.,1.),"zoom":2.},
  {"pan":Vector2(logical.x,logical.y),"zoom":2.},
  {"pan":Vector2(logical.x,logical.y),"zoom":2.},
  {"pan":Vector2(-logical.x,-logical.y),"zoom":1.},
  {"pan":Vector2(logical.x+1.,0.),"zoom":1.},
  {"pan":Vector2.ZERO,"zoom":.25}]
 for i:int in commands.size():
  var item:Dictionary=commands[i]
  var cpu_before:Dictionary=cpu.facts()
  var accepted:bool=cpu.apply(item.pan,item.zoom)
  var rep:Dictionary=request(b,"camera",{"pan":xy(item.pan),"zoom":item.zoom})
  row=comparison("actual_camera_command_"+str(i))
  row["native_accepted"]=rep.accepted;row["cpu_accepted"]=accepted;row["model_unchanged"]=guard==model_guard()
  row["rejected_cpu_unchanged"]=accepted or cpu_before==cpu.facts()
  result.actual_camera_comparisons.append(row)
  if not ck(row.pass and row.model_unchanged and rep.accepted==accepted and row.rejected_cpu_unchanged,"actual independent camera command "+str(i)):b.dispose();finish();return
 ck(files()==initial and v.camera.cull_mask==1048575 and cpu.viewport.disable_3d and cpu.viewport.get_child_count()==1,"actual original optout and save state unchanged, CPU camera-only viewport")
 b.dispose();cpu.close();finish()
