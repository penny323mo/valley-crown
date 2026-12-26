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
 var payload:Dictionary={"schema":"vc-r273-actual-authorized-build-price-v1","arm":arm,"checks":checks,"failures":failures,"lineage":lineage,"native_only":true,"webgpu_rendered":false,"actual_paid":result.get("actual_paid",false),"actual_readonly_preview":result.get("actual_readonly_preview",false),"public":false,"result":result,"trace":trace}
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
func find_command(b,action:String)->Dictionary:
 var found:Array=b.snapshot().hud.commands.filter(func(x):return x.action==action and x.method=="command")
 return found[0] if found.size()==1 else {}
func open_deck(b,action:String)->bool:
 var seen:Dictionary={}
 var direction:="previous"
 var category_tapped:=false
 for i:int in 24:
  var q:Dictionary=b.snapshot()
  var commands:Array=q.hud.commands
  var target:Array=commands.filter(func(x):return x.action==action and x.method=="command")
  if target.size()>1:return ck(false,"ambiguous actual building row")
  if target.size()==1:return true
  var go:Dictionary={}
  var opening:Array=commands.filter(func(x):return x.action=="deck_open" and x.method=="presentation_control")
  var cat:Array=commands.filter(func(x):return x.action=="build" and x.method=="set_deck_category")
  var prev:Array=commands.filter(func(x):return x.action=="deck_prev" and x.method=="presentation_control")
  var next:Array=commands.filter(func(x):return x.action=="deck_next" and x.method=="presentation_control")
  if not opening.is_empty():go=opening[0];direction="previous"
  elif not cat.is_empty() and not category_tapped:go=cat[0];category_tapped=true;direction="previous"
  else:
   if direction=="previous" and prev.is_empty():direction="next"
   var nav:Array=prev if direction=="previous" else next
   if nav.is_empty():return ck(false,"actual native exhaustive page ended")
   var page:String=JSON.stringify([direction,category_tapped,commands.map(func(x):return [x.action,x.token])])
   if seen.has(page):return ck(false,"actual native repeated page")
   seen[page]=true;go=nav[0]
  var before:=model_guard()
  var rep:Dictionary=request(b,"command",{"token":go.token})
  if not ck(rep.accepted and model_guard()==before,"actual presentation control no model mutation"):return false
  await frames(6)
 return false
func stripped(rows_:Array)->Array:
 var out:Array=rows_.duplicate(true)
 for x:Dictionary in out:x.erase("display_cost")
 return out
func costs(rows_:Array)->Dictionary:
 var out:Dictionary={}
 for x:Dictionary in rows_:
  if x.has("display_cost"):out[x.action]=x.display_cost
 return out
func run():
 arm=OS.get_environment("VC_R198_ARM");lineage=3
 if arm not in ["barracks","stable"] or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:Dictionary=files()
 if not ck(initial.is_empty() and ProjectSettings.globalize_path("user://").begins_with(OS.get_environment("XDG_DATA_HOME")+"/"),"actual fresh isolated native profile"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter() or not await raw("NewPockets4") or not await raw("CrossroadsNewTimber") or not ck(await wait_for(ready),"actual ordinary Timber4 ready"):finish();return
 v.set_process(false)
 var initial_tick:int=v.sim.ticks
 if not ck(initial_tick in [0,1],"actual initial tick0/1 only"):finish();return
 if initial_tick==0:v.advance_one()
 v.refresh(0.0)
 var g=v.sim;var b=Bridge.new(v,true);b.set("qa_r198_grand_slots",true)
 if not ck(v.sim.ticks==1 and Versions.version(v.bots)==3 and Versions.controller(v.sim,v.bots),"actual typed Timber4 model"):b.dispose();finish();return
 var worker:int=select_worker(b)
 if not ck(worker>=0 and v.picked_units()==[worker],"actual selected own worker"):b.dispose();finish();return
 await frames(6)
 if not await open_deck(b,arm):b.dispose();finish();return
 var guard:=model_guard()
 var old:Dictionary=b.snapshot()
 if not ck(costs(old.hud.commands).is_empty(),"default old wire no price fields"):b.dispose();finish();return
 b.set("qa_r273_command_prices",true)
 var current:Dictionary=b.snapshot()
 var truth:Dictionary=costs(current.hud.commands)
 var row:Dictionary=find_command(b,arm)
 var expected:Array=[0,70 if arm=="barracks" else 84,0]
 if not ck(stripped(current.hud.commands)==old.hud.commands and model_guard()==guard and truth.get(arm,[])==expected and g._building_spec(arm).cost==expected and truth.keys().all(func(k):return k in ["barracks","stable"]),"actual exact same authorized rows and legitimate model cost only"):b.dispose();finish();return
 for k:String in truth:
  var actual:Dictionary=find_command(b,k)
  var btn:Button=b._authorized_buttons()[actual.token].button
  var price_row:Control=v.command_prices[k].row
  if not ck(price_row.get_parent()==btn and price_row.is_visible_in_tree() and price_row.get_child_count()>0,"actual price label child on exact live authorized button"):b.dispose();finish();return
 if not capture(b,"actual-open-priced.json"):b.dispose();finish();return
 var before:Array=bank();var site_count:int=g.sites.size()
 var armed:Dictionary=request(b,"command",{"token":row.token})
 await frames(6)
 if not ck(armed.accepted and v.pending==arm and bank()==before and g.sites.size()==site_count,"actual arm no payment"):b.dispose();finish();return
 if not ck(not costs(b.snapshot().hud.commands).has(arm),"actual pending/cancel row no price"):b.dispose();finish();return
 var cancel:Dictionary=find_command(b,arm)
 if not ck(not cancel.is_empty() and not cancel.has("display_cost"),"actual visible cancel same action row price absent"):b.dispose();finish();return
 var rep:Dictionary=request(b,"command",{"token":cancel.token})
 await frames(6)
 if not ck(rep.accepted and v.pending.is_empty() and bank()==before and g.sites.size()==site_count,"actual cancellation no payment"):b.dispose();finish();return
 if not await open_deck(b,arm):b.dispose();finish();return
 row=find_command(b,arm)
 if not ck(row.get("display_cost",[])==expected,"actual re-open shows approved price again"):b.dispose();finish();return
 if not request(b,"command",{"token":row.token}).accepted:b.dispose();finish();return
 await frames(6)
 var origin:Vector2i=g.people[worker].pos
 var possible:Array=[]
 for c:Vector2i in g.map.area(origin,24):
  var at:Vector2=v.camera.unproject_position(v.where(c))
  if not b._inside(v,at) or not b._world_point(v,at):continue
  var mask:Array=g.site_footprint(arm,c)
  if mask.is_empty() or not mask.all(func(z):return v.visible_now(z) and g._visible(0,z) and g._free(z) and not g.live_flag_stock_at(z)):continue
  if mask.any(func(z):return g.map.artery_cells.has(z) or g.people.values().any(func(x):return x.hp>0.0 and x.pos==z)):continue
  if c in g.map.seats[0].yards or g.map.distance(c-g.players[0].keep)<12:continue
  possible.append({"cell":c,"at":at,"dist":g.map.distance(c-origin)})
 possible.sort_custom(func(a,z):return a.dist<z.dist)
 var paid:=false
 var paid_cell:=Vector2i.ZERO
 for i:int in mini(possible.size(),24):
  var point:Dictionary=possible[i]
  var trial:Dictionary=request(b,"world_tap_px",{"at":xy(point.at)})
  if g.sites.size()==site_count+1:
   paid=trial.accepted;paid_cell=point.cell;break
  if not ck(bank()==before and g.sites.size()==site_count and v.pending==arm,"unsuccessful real placement has no fee/site"):break
 var after:Array=bank()
 var expected_after:Array=[before[0]-expected[0],before[1]-expected[1],before[2]-expected[2]]
 if not ck(paid and g.sites.size()==site_count+1 and after==expected_after and v.pending.is_empty(),"actual exact paid amount once from visible native displayed quote"):b.dispose();finish();return
 var site:Dictionary=g.sites[site_count]
 ck(site.kind==arm and site.owner==0 and site.builder==worker and site.pos==paid_cell,"actual paid building identity")
 ck(files()==initial,"display and real paid command create no save")
 result.merge({"actual_paid":true,"worker":worker,"fee":expected,"bank_before":before,"bank_after":after,"actual_site":site_count,"actual_current_cell":[paid_cell.x,paid_cell.y],"actual_default_wire_exact":true,"actual_cancel_price_absent":true},true)
 capture(b,"actual-paid.json");b.dispose();finish()
