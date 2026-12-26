extends SceneTree
## Actual R190 official PCK, one private optional bridge source overlay, no game args.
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
 var payload:Dictionary={"schema":"vc-r198-actual-native-grand-wire-v1","arm":arm,"checks":checks,"failures":failures,"lineage":lineage,"native_only":true,"webgpu_rendered":false,"actual_paid":result.get("actual_paid",false),"result":result,"trace":trace}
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
func control_diagnostic(c:Control)->Dictionary:
 var chain:Array=[];var n:Node=c
 while is_instance_valid(n) and n is Control:
  var q:Control=n as Control;var r:Rect2=q.get_global_rect()
  chain.append({"name":String(q.name),"class":q.get_class(),"visible":q.visible,"visible_in_tree":q.is_visible_in_tree(),"rect":[r.position.x,r.position.y,r.size.x,r.size.y]})
  n=q.get_parent()
 var row:Dictionary={"chain":chain}
 if c is Button:
  var btn:Button=c
  row["disabled"]=btn.disabled;row["label"]=btn.text;row["connections"]=[]
  for con:Dictionary in btn.pressed.get_connections():
   var call:Callable=con.get("callable",Callable())
   if not call.is_valid():continue
   row.connections.append({"method":String(call.get_method()),"owner_view":is_same(call.get_object(),v),"args":call.get_bound_arguments().map(func(x):return str(x))})
 return row
func grand_diagnostic()->Dictionary:
 var controls:Variant=v.get("grand_controls")
 var vr:Rect2=v.get_viewport().get_visible_rect()
 var d:Dictionary={"viewport":[vr.position.x,vr.position.y,vr.size.x,vr.size.y],"deck_category":String(v.deck_category),"selected":v.picked_units().duplicate(),"pending":String(v.pending),"tick":v.sim.ticks,"controls_valid":is_instance_valid(controls),"rows":[],"actual_page":{},"actual_console":{}}
 if not is_instance_valid(controls):return d
 d["actions_open"]=controls._actions_open()
 for i:int in controls.buttons.size():
  var b:Button=controls.buttons[i]
  if not is_instance_valid(b):continue
  var detail:Dictionary=control_diagnostic(b);detail["slot"]=i;detail["action"]=String(controls.actions[i]);d.rows.append(detail)
 for name:String in ["NextCommandPage","PreviousCommandPage","ActualCommandPage"]:
  var node:=v.find_child(name,true,false) as Control
  if is_instance_valid(node):d.actual_page[name]=control_diagnostic(node)
 for name:String in ["TacticalCommandRail","WholePageParking","TacticalContextStrip","GrandContextToggle"]:
  var node:=v.find_child(name,true,false) as Control
  if is_instance_valid(node):d.actual_console[name]=control_diagnostic(node)
 return d
func actual_presentation_button(name:String,method:String,arg:Variant)->Button:
 var b:=v.find_child(name,true,false) as Button
 if b==null or not b.is_visible_in_tree() or b.disabled:return null
 var rect:Rect2=b.get_global_rect()
 if not v.get_viewport().get_visible_rect().encloses(rect) or rect.size.x<1. or rect.size.y<1.:return null
 var exact:=false
 for con:Dictionary in b.pressed.get_connections():
  var c:Callable=con.get("callable",Callable())
  if c.is_valid() and is_same(c.get_object(),v) and String(c.get_method())==method and c.get_bound_arguments()==[arg]:exact=true
 return b if exact else null
func actual_page_button()->Button:
 return actual_presentation_button("NextCommandPage","change_console_page",1)
func physical_button(name_:String)->bool:
 var node:=v.find_child(name_,true,false) as Button
 if node==null or not node.is_visible_in_tree() or node.disabled:return ck(false,"actual visible physical GUI button "+name_)
 var tick:int=v.sim.ticks;var before:Array=bank();var picked:Array=v.picked_units().duplicate();var sites:int=v.sim.sites.size()
 var rect:Rect2=node.get_global_rect();var vr:Rect2=v.get_viewport().get_visible_rect()
 if not vr.encloses(rect):return ck(false,"actual physical native button within viewport")
 var actual:bool=await raw(name_)
 trace.append({"type":"physical_native_gui","name":name_,"accepted":actual,"rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"tick_before":tick,"tick_after":v.sim.ticks,"bank_before":before,"bank_after":bank(),"site_count_before":sites,"site_count_after":v.sim.sites.size(),"selected_before":picked,"selected":v.picked_units().duplicate(),"pending":v.pending})
 return ck(actual and tick==v.sim.ticks and before==bank() and sites==v.sim.sites.size() and picked==v.picked_units(),"actual native physical GUI callback presentation/arm only")
func navigate_physical()->bool:
 for i:int in 6:
  if actual_house_button()!=null:return true
  var btn:=actual_presentation_button("CompactGridReopen","compact_grid_manual",true)
  if btn==null:btn=actual_page_button()
  if btn==null:break
  var previous:Dictionary=grand_diagnostic()
  if not await physical_button(String(btn.name)):break
  await frames(6)
  result["physical_after_"+str(i)]=grand_diagnostic()
  if previous==result["physical_after_"+str(i)]:break
 return ck(actual_house_button()!=null,"actual physical GUI route opened visible GrandAction0")
func presentation(b,action:String)->Array:
 return b.snapshot().hud.commands.filter(func(c):return c.method=="presentation_control" and c.action==action)
func wire_presentation(b,action:String)->Dictionary:
 var p:Array=presentation(b,action)
 if not ck(p.size()==1,"actual unique current native "+action+" wire"):return {}
 var row:Dictionary=p[0]
 var nodes:Dictionary={"deck_open":["CompactGridReopen","compact_grid_manual",true],"deck_close":["CompactGridClose","compact_grid_manual",false],"deck_next":["NextCommandPage","change_console_page",1],"deck_prev":["PreviousCommandPage","change_console_page",-1]}
 var spec:Array=nodes[action]
 var button:=actual_presentation_button(spec[0],spec[1],spec[2])
 if not ck(button!=null and row.label==button.text,"actual native presentation wire node and label"):return {}
 var r:Rect2=button.get_global_rect()
 if not ck(row.rect==[r.position.x,r.position.y,r.size.x,r.size.y] and row.token.begins_with("button:"+str(button.get_instance_id())+":presentation:"),"actual exact current native presentation rect and token"):return {}
 var before:Array=bank();var picked:Array=v.picked_units().duplicate();var tick:int=v.sim.ticks;var count:int=v.sim.sites.size();var pending:String=v.pending
 var reply:Dictionary=request(b,"command",{"token":row.token});await frames(6)
 if not ck(reply.accepted and bank()==before and picked==v.picked_units() and v.sim.ticks==tick and count==v.sim.sites.size() and v.pending==pending,"actual exact wire presentation-only "+action):return {}
 return row
func place_actual(b,worker:int,before:Array,count:int)->Dictionary:
 var g=v.sim
 # Read-only current legal candidates from the actual model; no direct
 # mutation, fee transfer or placement action except real raw viewport tap.
 var centers:Array=g.map.seats[0].yards.duplicate()
 for c:Vector2i in g.map.area(g.players[0].keep,17):
  if c not in centers:centers.append(c)
 var placed:int=-1;var attempts:int=0
 for c:Vector2i in centers:
  var mask:Array=g.site_footprint("housing",c)
  if mask.is_empty() or not mask.all(func(q):return v.visible_now(q) and g._visible(0,q)) or not mask.all(func(q):return g._free(q)) or mask.any(func(q):return g.map.artery_cells.has(q)) or g.people.values().any(func(a):return a.hp>0. and a.pos in mask):continue
  var point:Vector2=v.camera.unproject_position(v.where(c))
  if not b._world_point(v,point):continue
  attempts+=1
  var resp:Dictionary=request(b,"world_tap_px",{"at":xy(point)})
  if not ck(resp.accepted,"current legal raw placement routed"):break
  if g.sites.size()==count:
   if not ck(bank()==before and v.pending=="housing","rejected placement no fee"):break
   if attempts>=24:break
   continue
  if not ck(g.sites.size()==count+1 and bank()==[before[0],before[1]-45,before[2]],"one actual paid housing exactly 45 wood"):break
  var site:Dictionary=g.sites[count]
  if ck(site.owner==0 and site.kind=="housing" and site.pos==c and site.builder==worker and not site.done,"one actual owned new paid site"):placed=count
  break
 ck(placed>=0,"actual paid placement")
 return {"placed":placed,"attempts":attempts}
func settle_wire(b,label_:String,pending_:String)->bool:
 # Actual wire response is immediate; the real presentation requires process
 # frames. Capture both raw sample states; do not guess or alter native UI.
 if not capture(b,"actual-wire-"+label_+"-immediate.json"):return false
 await frames(6)
 if not ck(v.pending==pending_ and v.sim.ticks==1,"actual settled wire state "+label_):return false
 var n:=actual_house_button()
 var first:Dictionary=b.snapshot()
 var r:Array=rows(first,"grand_house")
 if not ck(n!=null and r.size()==1 and r[0].label==n.text and r[0].rect==[n.get_global_rect().position.x,n.get_global_rect().position.y,n.get_global_rect().size.x,n.get_global_rect().size.y],"actual settled visible native grand slot "+label_):return false
 if not capture(b,"actual-wire-"+label_+"-settled-a.json"):return false
 await frames(6)
 var second:Dictionary=b.snapshot()
 if not ck(normalized(first)==normalized(second) and first.hud.commands.filter(func(c):return c.method=="grand_slot")==second.hud.commands.filter(func(c):return c.method=="grand_slot"),"actual bounded stable wire HUD/model "+label_):return false
 return capture(b,"actual-wire-"+label_+"-settled-b.json")
func run():
 arm=OS.get_environment("VC_R198_ARM");lineage=3
 if arm not in ["old","new-optout","new"] or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:Dictionary=files()
 var profile:String=ProjectSettings.globalize_path("user://").simplify_path()
 var data_home:String=OS.get_environment("XDG_DATA_HOME").simplify_path()
 if not ck(not data_home.is_empty() and profile.begins_with(data_home+"/") and DirAccess.open("user://")!=null and initial.is_empty(),"fresh isolated user data"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 var tb=Bridge.new(v,true)
 ck(not tb.snapshot().active,"ordinary title denied");tb.dispose()
 if not await raw("NewPockets4") or not await raw("CrossroadsNewTimber") or not ck(await wait_for(ready),"actual ordinary Timber4 ready"):finish();return
 # Freeze process immediately after genuine ordinary opening, then advance
 # only through the original real view model step if it is still at tick0.
 # Never assign model ticks, AI sites, workers or resources manually.
 v.set_process(false)
 var initial_tick:int=v.sim.ticks
 if not ck(initial_tick in [0,1],"actual ordinary match initial tick0/1 only; no rewind"):finish();return
 if initial_tick==0:v.advance_one()
 v.refresh(0.)
 if not ck(v.sim.ticks==1,"actual native original advance_one reaches common tick1"):finish();return
 result["matched_opening"]={"initial_tick":initial_tick,"frozen_tick":v.sim.ticks,"original_native_advance_steps":1-initial_tick,"actual_common_model_clock":true}
 var g=v.sim;var b=Bridge.new(v,true)
 if not ck(Versions.version(v.bots)==3 and Versions.controller(g,v.bots) and v._web_render_bridge==null,"actual unchanged Timber model and no Web host"):b.dispose();finish();return
 var worker:int=select_worker(b)
 if not ck(worker>=0 and v.picked_units()==[worker],"actual world raw selected own worker"):b.dispose();finish();return
 await frames(6)
 var before:Array=bank();var count:int=g.sites.size()
 var off:Dictionary=b.snapshot()
 ck(rows(off,"grand_house").is_empty() and presentation(b,"deck_open").is_empty(),"old/default wire excludes new presentation/grand rows")
 result["initial_actual_visibility"]=grand_diagnostic()
 if not capture(b,"actual-optout-selected.json"):b.dispose();finish();return
 if arm!="new":
  if not await navigate_physical():result["final_actual_visibility"]=grand_diagnostic();b.dispose();finish();return
  if not await physical_button("GrandAction0") or not ck(v.pending=="housing" and bank()==before and g.sites.size()==count,"old physical native arm unpaid"):b.dispose();finish();return
  if not capture(b,"actual-optout-armed.json"):b.dispose();finish();return
  if not await physical_button("GrandAction0") or not ck(v.pending.is_empty() and bank()==before and g.sites.size()==count,"old physical native cancel unpaid"):b.dispose();finish();return
  if not capture(b,"actual-optout-cancelled.json"):b.dispose();finish();return
  if not await physical_button("GrandAction0") or not ck(v.pending=="housing" and bank()==before and g.sites.size()==count,"same physical native rearm unpaid"):b.dispose();finish();return
  var placed_result:Dictionary=place_actual(b,worker,before,count)
  var placed:int=placed_result.placed
  await frames(6)
  if not ck(placed>=0 and bank()==[before[0],before[1]-45,before[2]] and g.sites.size()==count+1 and v.pending.is_empty(),"same optout physical paid once"):b.dispose();finish();return
  if not capture(b,"actual-paid-housing.json"):b.dispose();finish();return
  ck(files()==initial,"same optout physical control did not mutate save");result.merge({"actual_paid":true,"old_optout_raw_arm_cancel":true,"optout_same_physical_paid":true,"worker":worker,"site":placed,"attempts":placed_result.attempts,"fee":[0,45,0],"bank_before":before,"bank_after":bank()},true);b.dispose();finish();return
 # Independently enable native scoped wire while actual initial deck is
 # collapsed. Do not first attempt the legacy bridge GUI push_input route.
 b.set("qa_r198_grand_slots",true)
 var enabled:Dictionary=b.snapshot()
 var stripped:Dictionary=enabled.duplicate(true);stripped.hud.commands=stripped.hud.commands.filter(func(c):return c.method not in ["grand_slot","presentation_control"])
 ck(normalized(stripped)==normalized(off),"opt-in packet adds only exact current grand/presentation controls")
 if not ck(not v.compact_grid_want_open and rows(enabled,"grand_house").is_empty(),"actual initially collapsed, hidden grand slot excluded"):b.dispose();finish();return
 var open_row:Dictionary=await wire_presentation(b,"deck_open")
 if open_row.is_empty() or not ck(v.compact_grid_want_open,"actual wire opens native deck"):result["final_actual_visibility"]=grand_diagnostic();b.dispose();finish();return
 var old_open:Dictionary=request(b,"command",{"token":open_row.token})
 ck(not old_open.accepted and old_open.reason=="button_not_visible_enabled" and bank()==before,"old reopen token denied in current open context")
 var close_row:Dictionary=await wire_presentation(b,"deck_close")
 if close_row.is_empty() or not ck(not v.compact_grid_want_open and rows(b.snapshot(),"grand_house").is_empty(),"actual wire closes native deck and hidden grand excluded"):result["final_actual_visibility"]=grand_diagnostic();b.dispose();finish();return
 var old_close:Dictionary=request(b,"command",{"token":close_row.token})
 ck(not old_close.accepted and old_close.reason=="button_not_visible_enabled" and bank()==before,"old close token denied in collapsed context")
 var reopen_row:Dictionary=await wire_presentation(b,"deck_open")
 if reopen_row.is_empty() or not ck(v.compact_grid_want_open,"actual wire reopens native deck"):result["final_actual_visibility"]=grand_diagnostic();b.dispose();finish();return
 var wire_pages:int=0
 for i:int in 6:
  if actual_house_button()!=null:break
  var page:Dictionary=await wire_presentation(b,"deck_next")
  if page.is_empty():break
  wire_pages+=1
 result["actual_presentation_wire"]={"close":true,"open":true,"next_pages":wire_pages,"hidden_grand_denied":true,"actual_diagnostic":grand_diagnostic()}
 if not ck(actual_house_button()!=null,"actual visible grand action via original native wire reopen/page"):b.dispose();finish();return
 enabled=b.snapshot()
 var arm_rows:Array=rows(enabled,"grand_house")
 if not ck(arm_rows.size()==1,"exact unique grand housing wire"):b.dispose();finish();return
 var token:String=arm_rows[0].token
 var native_button:=actual_house_button()
 var expected_rect:Rect2=native_button.get_global_rect()
 ck(arm_rows[0].label==native_button.text and arm_rows[0].rect==[expected_rect.position.x,expected_rect.position.y,expected_rect.size.x,expected_rect.size.y] and token.begins_with("button:"+str(native_button.get_instance_id())+":grand:"),"exact original native button/label/rect/current token")
 var r:Dictionary=request(b,"command",{"token":token})
 if not ck(r.accepted and v.pending=="housing" and bank()==before and g.sites.size()==count,"actual wire arm exactly unpaid"):b.dispose();finish();return
 if not await settle_wire(b,"armed","housing") or not capture(b,"actual-optout-armed.json"):b.dispose();finish();return
 var arm_id:int=rid
 var cancel_rows:Array=rows(b.snapshot(),"grand_house")
 if not ck(cancel_rows.size()==1 and cancel_rows[0].token!=token and cancel_rows[0].label!=arm_rows[0].label,"same dynamic slot changed semantic token in cancel context"):b.dispose();finish();return
 var cancel_token:String=cancel_rows[0].token
 var replay:Dictionary=request(b,"command",{"token":token},arm_id)
 ck(not replay.accepted and replay.reason=="stale_request" and v.pending=="housing" and bank()==before,"exact request ID replay denied")
 var stale:Dictionary=request(b,"command",{"token":token})
 ck(not stale.accepted and stale.reason=="button_not_visible_enabled" and v.pending=="housing" and bank()==before and g.sites.size()==count,"stale arm token cannot cancel current pending context")
 var cancel:Dictionary=request(b,"command",{"token":cancel_token})
 if not ck(cancel.accepted and v.pending.is_empty() and bank()==before and g.sites.size()==count,"current actual cancel token no fee"):b.dispose();finish();return
 if not await settle_wire(b,"cancelled","") or not capture(b,"actual-optout-cancelled.json"):b.dispose();finish();return
 var rearm_rows:Array=rows(b.snapshot(),"grand_house")
 if not ck(rearm_rows.size()==1 and rearm_rows[0].token!=cancel_token,"current reset arm context token"):b.dispose();finish();return
 var bad_cancel:Dictionary=request(b,"command",{"token":cancel_token})
 ck(not bad_cancel.accepted and bad_cancel.reason=="button_not_visible_enabled" and v.pending.is_empty() and bank()==before,"stale cancel token cannot arm current context")
 var rearm:Dictionary=request(b,"command",{"token":rearm_rows[0].token})
 if not ck(rearm.accepted and v.pending=="housing" and bank()==before and g.sites.size()==count,"current exact wire rearm unpaid"):b.dispose();finish();return
 var placed_result:Dictionary=place_actual(b,worker,before,count)
 var placed:int=placed_result.placed;var attempts:int=placed_result.attempts
 if placed>=0:
  var paid_bank:Array=bank();var initial_count:int=g.sites.size()
  var stale_after:Dictionary=request(b,"command",{"token":cancel_token})
  ck(not stale_after.accepted and bank()==paid_bank and g.sites.size()==initial_count,"stale cancel token cannot charge or duplicate after placement")
  # Subsequent exact original current successful wire token may no longer be
  # visible during construction; do not assert永久 invalid if equivalent context.
  await frames(6)
  capture(b,"actual-paid-housing.json")
 result.merge({"actual_paid":placed>=0,"worker":worker,"site":placed,"attempts":attempts,"fee":[0,45,0],"bank_before":before,"bank_after":bank(),"wire_arm_cancel":true,"old_arm_rejected_in_cancel_context":not stale.accepted,"old_cancel_rejected_in_arm_context":not bad_cancel.accepted,"request_replay_denied":not replay.accepted,"same_context_token_reused":rearm_rows[0].token==token},true)
 ck(files()==initial,"actual paid fixture never wrote saves")
 b.dispose();finish()
