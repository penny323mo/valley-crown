extends SceneTree
## Actual R190 official PCK, one private optional bridge source overlay, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
const ActualTerrain=preload("res://frontier_v22_current_terrain_authority.gd")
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
 var payload:Dictionary={"schema":"vc-current-829-exact-native-direct-cpu-backing-parity-v1","arm":arm,"checks":checks,"failures":failures,"lineage":lineage,"native_only":true,"webgpu_rendered":false,"actual_paid":result.get("actual_paid",false),"actual_readonly_preview":result.get("actual_readonly_preview",false),"public":false,"result":result,"trace":trace}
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
func arm_barracks(b)->bool:
 var seen:Dictionary={}
 var direction:="previous"
 var category_tapped:=false
 for i:int in 24:
  var q:Dictionary=b.snapshot()
  var commands:Array=q.hud.commands
  var target:Array=commands.filter(func(x):return x.action=="barracks")
  if target.size()>1:return ck(false,"ambiguous actual barracks button")
  var go:Dictionary={}
  if target.size()==1:go=target[0]
  else:
   var opening:Array=commands.filter(func(x):return x.action=="deck_open" and x.method=="presentation_control")
   var cat:Array=commands.filter(func(x):return x.action=="build" and x.method=="set_deck_category")
   var prev:Array=commands.filter(func(x):return x.action=="deck_prev" and x.method=="presentation_control")
   var next:Array=commands.filter(func(x):return x.action=="deck_next" and x.method=="presentation_control")
   if not opening.is_empty():go=opening[0];direction="previous"
   elif not cat.is_empty() and not category_tapped:go=cat[0];category_tapped=true;direction="previous"
   else:
    if direction=="previous" and prev.is_empty():direction="next"
    var nav:Array=prev if direction=="previous" else next
    if nav.is_empty():return ck(false,"actual native exhaustive page ended without barracks")
    var page:String=JSON.stringify([direction,category_tapped,commands.map(func(x):return [x.action,x.token])])
    if seen.has(page):return ck(false,"actual native page identity repeated")
    seen[page]=true;go=nav[0]
  var before:=model_guard()
  var rep:Dictionary=request(b,"command",{"token":go.token})
  if not ck(rep.accepted and model_guard()==before,"actual current visible command navigation/arm no model mutation"):return false
  await frames(6)
  if v.pending=="barracks":return ck(go.action=="barracks","actual selected barracks armed")
 return ck(false,"actual barracks not reached")

func preview(b,at:Vector2,expect_legal:bool,expect_accepted:bool)->Dictionary:
 var before:=model_guard()
 var pick:Array=v.picked_units().duplicate();var pending:String=v.pending;var status:String=v.status
 var reply:Dictionary=request(b,"placement_preview",{"at":xy(at)})
 ck(model_guard()==before and v.picked_units()==pick and v.pending==pending and v.status==status,"preview changes no native model, selection, pending, status, scratch or save")
 ck(reply.accepted==expect_accepted,"actual preview route acceptance")
 var pp:Dictionary=reply.get("placement_preview",{})
 if expect_accepted:
  ck(reply.reason=="read_only_current_barracks_preview" and pp.get("schema")=="vc-current-barracks-preview/1" and pp.get("legal")==expect_legal and pp.get("payment")==false and pp.get("model_mutated")==false and pp.get("tick")==v.sim.ticks and pp.get("worker")==pick[0] and pp.get("footprint",[]).size()==21,"actual current native preview exact bool and unpaid full footprint")
 else:ck(pp.is_empty(),"hidden/optout preview exports no footprint or result")
 return reply

func cpu_compare(label:String)->bool:
 # Real same-tick GL texture reference: never dummy/headless, no motion or
 # model changes between GPU and direct producer backing comparison.
 if DisplayServer.get_name()=="headless":return ck(false,"actual GL display required")
 await process_frame
 await RenderingServer.frame_post_draw
 var guard:String=model_guard()
 var prod=v.product_landscape
 var w:int=v.sim.map.width
 var src:Dictionary=ActualTerrain._cpu_sources(v,w)
 if not ck(src.size()==8,"eight exact mounted producer backing arrays"):return false
 var keys:Array[String]=["civic_atlas","civic_legal","mature_road_atlas","projected_wheel_atlas","paid_court_authority","paid_court_atlas","timber_gate_authority","timber_gate_mask"]
 var widths:Array[int]=[w,w,w*3,w*3,w,w*3,w,w*6]
 var formats:Array[int]=[Image.FORMAT_RGBA8,Image.FORMAT_R8,Image.FORMAT_RGBA8,Image.FORMAT_R8,Image.FORMAT_RG8,Image.FORMAT_RGBA8,Image.FORMAT_R8,Image.FORMAT_RG8]
 var channels:Array[int]=[4,1,4,1,2,4,1,2]
 var arr:Array=[]
 var all_same:bool=true
 for i:int in 8:
  var gpu:PackedByteArray=ActualTerrain._src(prod.material,keys[i],widths[i],formats[i],channels[i])
  var cpu:PackedByteArray=src[keys[i]]
  var exact:bool=gpu.size()==widths[i]*widths[i]*channels[i] and gpu==cpu
  arr.append({"key":keys[i],"bytes":gpu.size(),"exact":exact,"gpu_sha256":bytes_sha(gpu),"cpu_sha256":bytes_sha(cpu)})
  all_same=all_same and exact
 var legacy:Dictionary=ActualTerrain.snapshot(v,4,false)
 var cpu_crop:Dictionary=ActualTerrain.snapshot(v,4,true)
 var exact_crop:bool=legacy.get("eligible",false) and cpu_crop.get("eligible",false) and legacy==cpu_crop
 if not result.has("actual_cpu_comparisons"):result["actual_cpu_comparisons"]=[]
 var row:Dictionary={"label":label,"tick":int(v.sim.ticks),"apron_uploads":prod.apron_uploads,"paid_uploads":prod.uploads,"authority_uploads":prod.authority_uploads,"arrays":arr,"all_eight_exact":all_same,"current_crop_exact":exact_crop,"gpu_crop_sha256":JSON.stringify(legacy).sha256_text(),"cpu_crop_sha256":JSON.stringify(cpu_crop).sha256_text(),"actual_model_unchanged":model_guard()==guard}
 result.actual_cpu_comparisons.append(row)
 return ck(all_same and exact_crop and row.actual_model_unchanged,"exact direct CPU backing and original current crop "+label)
func bytes_sha(b:PackedByteArray)->String:
 var c:=HashingContext.new()
 if c.start(HashingContext.HASH_SHA256)!=OK or c.update(b)!=OK:return ""
 return c.finish().hex_encode()
func run():
 arm=OS.get_environment("VC_R198_ARM");lineage=3
 if arm!="new" or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:Dictionary=files()
 if not ck(initial.is_empty() and ProjectSettings.globalize_path("user://").begins_with(OS.get_environment("XDG_DATA_HOME")+"/"),"actual fresh isolated profile"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter() or not await raw("NewPockets4") or not await raw("CrossroadsNewTimber") or not ck(await wait_for(ready),"actual ordinary Timber4 ready"):finish();return
 v.set_process(false)
 if not ck(not OS.has_feature("web") and v._web_render_bridge==null and v.camera.is_inside_tree() and v.camera.cull_mask==1048575,"actual ordinary native optout camera mask unchanged"):finish();return
 result["actual_native_optout_camera_mask"]=v.camera.cull_mask
 var initial_tick:int=v.sim.ticks
 if not ck(initial_tick in [0,1],"actual initial tick0/1 only"):finish();return
 if initial_tick==0:v.advance_one()
 v.refresh(0.0)
 if not ck(v.sim.ticks==1 and Versions.version(v.bots)==3 and Versions.controller(v.sim,v.bots),"actual frozen common tick1 native lineage"):finish();return
 if not await cpu_compare("actual_opening_tick1"):finish();return
 var g=v.sim;var b=Bridge.new(v,true);b.set("qa_r198_grand_slots",true)
 if arm=="new":b.set("qa_r229_barracks_preview",true)
 var worker:int=select_worker(b)
 if not ck(worker>=0 and v.picked_units()==[worker],"actual raw selected own worker"):b.dispose();finish();return
 await frames(6)
 if not await arm_barracks(b):b.dispose();finish();return
 var before:Array=bank();var count:int=g.sites.size()
 result["worker"]=worker;result["armed_model_guard"]=model_guard()
 if not capture(b,"actual-armed.json"):b.dispose();finish();return
 var cell:Vector2i
 if arm=="new":
  var road_found:=false;var hidden_found:=false
  var origin:Vector2i=g.people[worker].pos
  var candidates:Array=[]
  for c:Vector2i in g.map.area(origin,24):
   var at:Vector2=v.camera.unproject_position(v.where(c))
   if not b._inside(v,at) or not b._world_point(v,at):continue
   var mask:Array=g.site_footprint("barracks",c)
   if mask.size()!=21:continue
   if not mask.all(func(z):return v.visible_now(z) and g._visible(0,z)):
    if not hidden_found:
     var hidden:Dictionary=preview(b,at,false,false)
     if hidden.get("reason")=="preview_not_current":hidden_found=true;result["hidden_negative"]=true
    continue
   if mask.any(func(z):return g.map.artery_cells.has(z)):
    if not road_found:
     var red:Dictionary=preview(b,at,false,true)
     if red.get("placement_preview",{}).get("legal",true)==false:
      road_found=true;result["road_negative"]=red.placement_preview
    continue
   if c in g.map.seats[0].yards or g.map.distance(c-g.players[0].keep)<12:continue
   if mask.any(func(z):return not g._free(z) or g.live_flag_stock_at(z) or g.people.values().any(func(a):return a.hp>0.0 and a.pos==z)):continue
   candidates.append({"cell":c,"at":at,"dist":g.map.distance(c-origin)})
  if not ck(road_found and hidden_found,"actual visible reserve negative and hidden footprint denied without leak"):b.dispose();finish();return
  candidates.sort_custom(func(a,z):return a.dist<z.dist)
  var found:=false
  for i:int in mini(candidates.size(),12):
   var row:Dictionary=candidates[i];var before_probe:=model_guard()
   var rep:Dictionary=request(b,"placement_preview",{"at":xy(row.at)})
   ck(model_guard()==before_probe and rep.accepted and rep.get("placement_preview",{}).get("payment",true)==false,"actual candidate legal probe read-only")
   if rep.get("placement_preview",{}).get("legal",false):
    cell=row.cell;result["positive_preview"]=rep.placement_preview;found=true;break
  if not ck(found,"actual native legal positive"):b.dispose();finish();return
  var accepted:=FileAccess.open(OS.get_environment("VC_R229_ACCEPTED_CELL"),FileAccess.WRITE)
  if accepted==null:b.dispose();finish();return
  accepted.store_string(JSON.stringify({"cell":[cell.x,cell.y],"worker":worker,"actual_tick":g.ticks,"armed_model_guard":model_guard()}));accepted.close()
  result["actual_readonly_preview"]=true
 else:
  var q:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R229_ACCEPTED_CELL")))
  if not ck(q.worker==worker and q.actual_tick==g.ticks and q.armed_model_guard==model_guard(),"actual same frozen model and worker as candidate preview"):b.dispose();finish();return
  cell=Vector2i(q.cell[0],q.cell[1])
  var at_off:Vector2=v.camera.unproject_position(v.where(cell))
  var refused:Dictionary=preview(b,at_off,false,false)
  ck(refused.reason=="unknown_action","old/default preview control absent")
 var at_paid:Vector2=v.camera.unproject_position(v.where(cell))
 var actual:Dictionary=request(b,"world_tap_px",{"at":xy(at_paid)})
 var expected:Array=[before[0],before[1]-70,before[2]]
 if not ck(actual.accepted and g.sites.size()==count+1 and bank()==expected and v.pending.is_empty(),"actual ordinary native paid exactly70W once"):b.dispose();finish();return
 var site:Dictionary=g.sites[count]
 ck(site.owner==0 and site.kind=="barracks" and site.pos==cell and site.builder==worker and not site.done,"actual one new paid barracks exact cell")
 ck(files()==initial,"no save writes from preview or paid command")
 result.merge({"actual_paid":true,"cell":[cell.x,cell.y],"bank_before":before,"bank_after":bank(),"fee":[0,70,0],"site":count,"paid_model_guard":model_guard()},true)
 ck(v.camera.is_inside_tree() and v.camera.cull_mask==result["actual_native_optout_camera_mask"] and v._web_render_bridge==null,"actual native optout original mask retained through real paid touch")
 capture(b,"actual-paid.json")
 if not await cpu_compare("actual_paid_foundation"):b.dispose();finish();return
 # Actual ordinary paid worker/AI progression only; no direct site mutation.
 for i:int in 600:
  if g.sites[count].done:break
  v.advance_one()
  v.refresh(0.0)
 if not ck(g.sites[count].done and g.sites[count].hp>0.0 and g.sites[count].kind=="barracks","actual same paid barracks naturally completed"):b.dispose();finish();return
 v.refresh(0.0)
 if not await cpu_compare("actual_completed_paid_site"):b.dispose();finish();return
 result["actual_completed_paid_tick"]=g.ticks
 var opening:Dictionary=result.actual_cpu_comparisons[0];var final:Dictionary=result.actual_cpu_comparisons.back()
 ck(int(final.paid_uploads)>int(opening.paid_uploads),"actual paid ground changed original native source revision")
 ck(result.actual_cpu_comparisons.any(func(x):return int(x.apron_uploads)>int(opening.apron_uploads)),"actual apron revision changed at one measured current crop")
 b.dispose();finish()
