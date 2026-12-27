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
 var payload:Dictionary={"schema":"vc-current-829-exact-native-direct-cpu-apron-close-perimeter-diagnostic-v1","arm":arm,"checks":checks,"failures":failures,"lineage":lineage,"native_only":true,"webgpu_rendered":false,"actual_paid":result.get("actual_paid",false),"actual_readonly_preview":result.get("actual_readonly_preview",false),"public":false,"result":result,"trace":trace}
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
 # New bounded route planning from exact static native keep footprint and
 # actual native ordinary sight radius8, not previously failed far sectors.
 var enemy:int=-1
 for player:Dictionary in g.players:
  if not g.allied(0,player.seat):
   if enemy<0 or g.map.distance(player.keep-g.players[0].entry)<g.map.distance(g.players[enemy].keep-g.players[0].entry):enemy=int(player.seat)
 if not ck(enemy>=0,"actual static opposing keep seat for native diagnostic"):b.dispose();finish();return
 var home:Dictionary=g.players[enemy]
 var need:Array=g.civic_keep_footprint(enemy)
 if not ck(need.size()==81,"exact actual 81-cell keep footprint"):b.dispose();finish();return
 var full_keep:Dictionary={}
 for c:Vector2i in need:full_keep[c]=true
 for c:Vector2i in g.map.area(home.entry,1):
  if not need.has(c):need.append(c)
 var candidates:Array=[]
 for c:Vector2i in g.map.area(home.keep,int(g.map.keep_radius)+4):
  if full_keep.has(c) or not g.map.can_walk(c):continue
  var supports:Array=[]
  for p:Vector2i in need:
   if g.map.distance(p-c)<=8:supports.append(p)
  if not supports.is_empty():candidates.append({"cell":c,"supports":supports})
 var roster:Array=ids.duplicate()
 for id:int in g.players[0].worker_ids:
  if g.people.has(id) and g.people[id].seat==0 and g.people[id].hp>0. and int(g.people[id].cargo)==0:roster.append(id)
 var remaining:Dictionary={}
 for c:Vector2i in need:remaining[c]=true
 var orders:Array=[];var used:Dictionary={};var assignments:Array=[]
 for id:int in roster:
  if remaining.is_empty() or assignments.size()>=6:break
  candidates.sort_custom(func(a,b):
   var aa:int=a.supports.filter(func(c):return remaining.has(c)).size()
   var bb:int=b.supports.filter(func(c):return remaining.has(c)).size()
   if aa!=bb:return aa>bb
   var da:int=g.map.distance(a.cell-home.entry);var db:int=g.map.distance(b.cell-home.entry)
   if da!=db:return da<db
   return a.cell.x<b.cell.x if a.cell.x!=b.cell.x else a.cell.y<b.cell.y)
  var tries:int=0
  for row:Dictionary in candidates:
   if used.has(row.cell) or row.supports.filter(func(c):return remaining.has(c)).is_empty():continue
   if tries>=16:break
   tries+=1
   var goal:Vector2i=row.cell;var before_bank:Array=bank();var tick_before:int=g.ticks
   var ok:bool=g.order_move(0,id,goal)
   if not ck(g.bank(0)==before_bank and g.ticks==tick_before,"actual ordinary scout order did not charge or advance"):b.dispose();finish();return
   orders.append({"actor":id,"goal":[goal.x,goal.y],"accepted":ok,"tick":tick_before})
   if not ok:continue
   used[goal]=true;assignments.append({"actor":id,"goal":goal})
   for c:Vector2i in row.supports:remaining.erase(c)
   break
 result["actual_ordinary_native_scout_orders"]=orders
 result["prospective_static_native_sight_planner"]={"exact_keep_cells":81,"goal_count":assignments.size(),"targeted_static_cells":need.size(),"prospective_uncovered_cells":remaining.size(),"not_actual_visibility":true,"actual_sight_radius":8}
 if not ck(assignments.size()>=2 and remaining.is_empty(),"actual ordinary accepted close perimeter orders with prospective radius8 coverage"):b.dispose();finish();return
 result["actual_gate_reveal_observations"]=[]
 var max_current:int=-1
 for i:int in 1100:
  var tick_before:int=g.ticks;v.advance_one();v.refresh(0.)
  if g.ticks!=tick_before+1 or prod!=v.product_landscape:ck(false,"ordinary natural one-tick scouting and current source identity");b.dispose();finish();return
  if i%20==0 or i==1099 or prod.apron_uploads>opening_revision:
   var current_count:int=0
   for c:Vector2i in full_keep:
    if v.visible_now(c) and g._visible(0,c):current_count+=1
   var actual_rows:Array=[]
   var live_count:int=0;var arrived:int=0
   for assignment:Dictionary in assignments:
    var actor:Dictionary=g.people.get(assignment.actor,{})
    var alive:bool=not actor.is_empty() and float(actor.hp)>0.0
    if alive:live_count+=1
    var at_goal:bool=alive and actor.pos==assignment.goal
    if at_goal:arrived+=1
    actual_rows.append({"actor":assignment.actor,"alive":alive,"cell":[actor.pos.x,actor.pos.y] if alive else [],"goal":[assignment.goal.x,assignment.goal.y],"mode":str(actor.mode) if alive else "absent_or_dead","actual_at_goal":at_goal})
   var center_current:bool=v.visible_now(home.keep) and g._visible(0,home.keep)
   var native_holder_visible:bool=false;var actual_plan:Dictionary={};var predicates:Dictionary={}
   if center_current and current_count==81:
    var holder:Node3D=v.keep_views.get(enemy) as Node3D
    var real:Node3D=holder.get_node_or_null("LicensedCompleteCastle") as Node3D if is_instance_valid(holder) else null
    native_holder_visible=is_instance_valid(real) and real.is_visible_in_tree()
    actual_plan=prod._plan(v,enemy)
    if native_holder_visible:predicates=actual_original_gate_predicates(prod,enemy,home,full_keep,real)
   if current_count>max_current:max_current=current_count
   var diag:Dictionary={"tick":g.ticks,"actual_keep_current_cells":current_count,"actual_keep_center_current":center_current,"actual_gate_entry_current":v.visible_now(home.entry) and g._visible(0,home.entry),"actual_full_keep_81":current_count==81,"actual_native_holder_visible_if_full":native_holder_visible,"actual_original_gate_plan_valid":not actual_plan.is_empty(),"actual_original_gate_predicates_if_full":predicates,"actual_gate_centerline_cells_if_valid":actual_plan.get("centerline",[]).size(),"actual_apron_uploads":prod.apron_uploads,"actual_current_gate_plan_count":prod.apron_plans.size(),"actual_own_scout_live_count":live_count,"actual_own_scout_arrived_count":arrived,"actual_own_rows":actual_rows}
   result.actual_gate_reveal_observations.append(diag)
   result["actual_max_keep_current_cells"]=max_current
   if live_count==0:break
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

func actual_original_gate_predicates(prod,seat:int,home:Dictionary,mask:Dictionary,real:Node3D)->Dictionary:
 # Read-only exact original _plan predicates on a fully current source.
 var world:Vector3=real.to_global(Vector3(0.,0.,2.04 if home.team==1 else 1.99))
 var target:Vector3=v.where(home.entry)
 var start:=Vector2(world.x,world.z);var end:=Vector2(target.x,target.z)
 var length:float=start.distance_to(end)
 var artery:bool=not prod.layout.artery_paths[seat].is_empty() and not prod.layout.artery_paths[seat][0].is_empty() and prod.layout.artery_paths[seat][0][0]==home.entry
 var forward:Vector3=real.global_transform.basis.z.normalized()
 var dot:float=Vector2(forward.x,forward.z).dot((end-start).normalized())
 var cells:Array=[];var denied:int=0;var outside:int=0;var preceding_keep:bool=true;var wrong_reentry:bool=false
 for i:int in 65:
  var c:Vector2i=prod._cell(start.lerp(end,float(i)/64.))
  if not prod._allowed(v,seat,c,mask):denied+=1
  if mask.has(c) and not preceding_keep:wrong_reentry=true
  if not cells.has(c):
   cells.append(c)
   if not mask.has(c):outside+=1;preceding_keep=false
 return {"actual_alive_keep":home.hp>0.,"door_span_m":length,"span_qualified":length>=.9 and length<=4.2,"entry_is_first_artery_cell":artery,"native_forward_dot":dot,"forward_qualified":dot>=.96,"denied_current_centerline_samples":denied,"unique_centerline_cells":cells.size(),"outside_keep_cells":outside,"breaks_keep_precedence":wrong_reentry,"last_cell_is_entry":not cells.is_empty() and cells[-1]==home.entry}
