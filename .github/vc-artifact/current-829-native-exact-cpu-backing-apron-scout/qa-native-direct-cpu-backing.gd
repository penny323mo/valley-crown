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
 var payload:Dictionary={"schema":"vc-current-829-exact-native-direct-cpu-apron-scout-parity-v1","arm":arm,"checks":checks,"failures":failures,"lineage":lineage,"native_only":true,"webgpu_rendered":false,"actual_paid":result.get("actual_paid",false),"actual_readonly_preview":result.get("actual_readonly_preview",false),"public":false,"result":result,"trace":trace}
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

var changed_gate_cell:Variant=null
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
 if changed_gate_cell is Vector2i:
  if not legacy.get("eligible",false) or not cpu_crop.get("eligible",false):return ck(false,"actual changed gate current crop unavailable")
  var c:Vector2i=changed_gate_cell
  var origin:=Vector2i(legacy.origin[0],legacy.origin[1]);var size:=Vector2i(legacy.size[0],legacy.size[1]);var q:Vector2i=c-origin
  var within:bool=q.x>=0 and q.y>=0 and q.x<size.x and q.y<size.y
  var authority:PackedByteArray=Marshalls.base64_to_raw(legacy.authority_b64)
  var actual_gate:bool=within and authority.size()==size.x*size.y*4 and authority[(q.y*size.x+q.x)*4+3]==255 and v.visible_now(c) and v.sim._visible(0,c)
  row["actual_changed_gate_cell"]=[c.x,c.y];row["actual_changed_gate_inside_current_crop"]=actual_gate
  exact_crop=exact_crop and actual_gate
 row["gate_count"]=legacy.gate_count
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
 # Separate genuine new-game scout, no paid action; prior R2 actual paid
 # evidence is separately retained. Same ordinary model, no hidden reveal.
 var g=v.sim;var b=Bridge.new(v,true);b.set("qa_r190_count_art",true)
 var prod=v.product_landscape;var opening_revision:int=prod.apron_uploads
 var opening_cells:PackedByteArray=prod.apron_cells.duplicate()
 var opening_gate:PackedByteArray=prod.apron_bytes.duplicate()
 var ids:Array=g.players[0].troop_ids.duplicate();ids.sort()
 if not ck(ids.size()==2,"actual two ordinary own opening troops"):b.dispose();finish();return
 # Exact prior genuine product scout-sector targets, not an asserted result.
 var goals:Array=[[Vector2i(-64,-9),Vector2i(-60,-7),Vector2i(-62,-10)],[Vector2i(-64,9),Vector2i(-60,7),Vector2i(-62,10)]]
 var orders:Array=[]
 for i:int in ids.size():
  var id:int=ids[i];var accepted:bool=false
  if not ck(g.people.has(id) and g.people[id].seat==0 and g.people[id].hp>0.,"actual live own ordinary scout"):b.dispose();finish();return
  for goal:Vector2i in goals[i]:
   var bank_before:Array=bank();var tick_before:int=g.ticks
   var ok:bool=g.order_move(0,id,goal)
   if not ck(g.bank(0)==bank_before and g.ticks==tick_before,"ordinary native scout order no charge or tick mutation"):b.dispose();finish();return
   orders.append({"actor":id,"goal":[goal.x,goal.y],"accepted":ok,"tick":tick_before})
   if ok:accepted=true;break
  if not ck(accepted,"actual ordinary scout order accepted"):b.dispose();finish();return
 result["actual_ordinary_native_scout_orders"]=orders
 for i:int in 900:
  var tick_before:int=g.ticks;v.advance_one();v.refresh(0.)
  if g.ticks!=tick_before+1 or prod!=v.product_landscape:ck(false,"ordinary natural one-tick scouting and current source identity");b.dispose();finish();return
  if prod.apron_uploads<=opening_revision or prod.apron_cells.size()!=opening_cells.size():continue
  # Only currently visible newly-authorized physical gate cells, never
  # expose full private source masks or remembered hidden gate positions.
  for j:int in prod.apron_cells.size():
   if prod.apron_cells[j]!=255 or opening_cells[j]!=0:continue
   var cell:Vector2i=g.map.decode(j)
   if v.visible_now(cell) and g._visible(0,cell):changed_gate_cell=cell;break
  if changed_gate_cell is Vector2i:break
 if not ck(changed_gate_cell is Vector2i and prod.apron_uploads>opening_revision and prod.apron_bytes!=opening_gate,"actual newly current gate cell and genuinely changed original apron texture revision"):b.dispose();finish();return
 var target:Vector2i=changed_gate_cell
 var point:Vector3=v.where(target);var vp:Rect2=v.get_viewport().get_visible_rect();var camera_tick:int=g.ticks
 var pans:Array=[]
 for k:int in 18:
  var d:Vector2=v.camera.unproject_position(point)-vp.get_center()
  if d.length()<2.:break
  d.x=clampf(d.x,-vp.size.x*.9,vp.size.x*.9);d.y=clampf(d.y,-vp.size.y*.9,vp.size.y*.9)
  var reply:Dictionary=request(b,"camera",{"pan":[d.x,d.y],"zoom":1.})
  if not ck(reply.accepted and g.ticks==camera_tick,"actual existing native camera pan with unchanged native tick"):b.dispose();finish();return
  pans.append([d.x,d.y]);await frames(3)
 if not ck(v.camera.unproject_position(point).distance_to(vp.get_center())<2. and v.visible_now(target) and g._visible(0,target) and not v.staff_overview,"actual camera centered on newly-current gate; no reveal override"):b.dispose();finish();return
 result["actual_scout_changed_apron"]={"opening_revision":opening_revision,"revealed_revision":prod.apron_uploads,"tick":camera_tick,"new_current_gate_cell":[target.x,target.y],"original_gate_bytes_sha256":bytes_sha(opening_gate),"actual_changed_gate_bytes_sha256":bytes_sha(prod.apron_bytes),"camera_orders":pans,"actual_no_paid":true}
 if not await cpu_compare("actual_scout_new_current_gate"):b.dispose();finish();return
 ck(files()==initial,"actual scout and CPU comparison did not write saves")
 b.dispose();finish()
