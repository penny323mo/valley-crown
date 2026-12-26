extends SceneTree
## Actual R190 official PCK, one private optional bridge source overlay, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const Layout=preload("res://frontier_map_layout.gd")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
const Twin=preload("res://frontier_r272_typed_twin.gd")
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
 var payload:Dictionary={"schema":"vc-current-native-construction-stage-transport/1","arm":arm,"checks":checks,"failures":failures,"lineage":lineage,"native_only":true,"webgpu_rendered":false,"actual_paid":result.get("actual_paid",false),"actual_readonly_preview":result.get("actual_readonly_preview",false),"public":false,"result":result,"trace":trace}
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

func actual_ordinary_tick_scope()->bool:
 return not v.orientation_suspended and not v.title_active and not v.match_paused and v.debrief==null and not v.match_menu_open() and not v.compact_v9_slot_active() and not v.compact_v8_slot_active() and not v.compact_v7_slot_active() and not v.compact_v6_slot_active()
func open_real_ordinary(label:String)->bool:
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter() or not await raw("NewPockets4") or not await raw("CrossroadsNewTimber") or not ck(await wait_for(ready),"actual ordinary Timber4 ready "+label):return false
 v.set_process(false)
 if not ck(not OS.has_feature("web") and v._web_render_bridge==null and v.camera.cull_mask==1048575 and v.sim.ticks in [0,1],"actual default native optout and frozen opening "+label):return false
 var before:int=v.sim.ticks
 if v.sim.ticks==0:v.advance_one()
 v.refresh(0.)
 if not ck(v.sim.ticks==1 and Versions.version(v.bots)==3 and Versions.controller(v.sim,v.bots) and actual_ordinary_tick_scope(),"actual original ordinary tick1 model/AI scope "+label):return false
 if not result.has("actual_two_openings"):result.actual_two_openings=[]
 result.actual_two_openings.append({"label":label,"initial_tick_before_manual":before,"tick":v.sim.ticks,"actual_model_id":str(v.sim.get_instance_id()),"actual_bot_id":str(v.bots.get_instance_id()),"actual_view_id":str(v.get_instance_id()),"actual_native_optout":true})
 return true
func gather_facts(g,worker:int,stock_id:int)->Dictionary:
 var a:Dictionary=g.people[worker];var st:Dictionary=g.stock[stock_id];var player:Dictionary=g.players[0]
 return {"tick":g.ticks,"worker":worker,"cell":[a.pos.x,a.pos.y],"goal":[a.goal.x,a.goal.y],"home_entry":[player.entry.x,player.entry.y],"mode":a.mode,"phase":a.phase,"job":a.job,"work":a.work,"cargo":a.cargo,"material":a.material,"stock":stock_id,"stock_left":st.left,"bank":player.bank.duplicate(),"iron_deposited":player.deposited[2]}

func old_and_typed_route_measure(g,seat:int,extra:Dictionary)->Dictionary:
 var origin:Vector2i=g.players[seat].entry
 var seen:Dictionary={origin:true}
 var paths:Array[Vector2i]=[origin]
 var next:int=0;var dirs:Array=Layout.HEX_DIRS if g.map.hex else Layout.SQUARE_DIRS
 while next<paths.size():
  var point:Vector2i=paths[next];next+=1
  for delta:Vector2i in dirs:
   var cell:Vector2i=point+delta
   if seen.has(cell) or not g._free(cell) or extra.has(cell):continue
   seen[cell]=true;paths.append(cell)
 var common:bool=true
 for player:Dictionary in g.players:
  if player.hp>0.0 and not seen.has(player.entry):common=false
 for flag:Dictionary in g.outposts:
  if not seen.has(flag.pos):common=false
 var old_satellite_ok:bool=true;var typed_satellite_ok:bool=true
 var visible_sat:int=0;var solid_sat:int=0;var center_unreachable:int=0;var contact_unreachable:int=0
 for pile:Dictionary in g.stock:
  if pile.left<=0:continue
  if g.satellite_enabled() and g.satellite_fields.has(pile.id):
   if g._visible(seat,pile.pos):
    visible_sat+=1
    if not g.map.can_walk(pile.pos):solid_sat+=1
    if not seen.has(pile.pos):old_satellite_ok=false;center_unreachable+=1
    if not g.satellite_contacts(pile.id).any(func(cell):return g._visible(seat,cell) and seen.has(cell)):typed_satellite_ok=false;contact_unreachable+=1
   continue
  if pile.source>=0:
   if g._visible(seat,pile.pos) and not seen.has(pile.pos):common=false
   continue
  if pile.owner<0 or not g._live(pile.owner):continue
  if g.estate_enabled() and pile.has("farm_site"):
   if g.site_contact("farm",pile.pos).filter(func(cell):return seen.has(cell)).size()<g.farm_capacity():common=false
  elif g.realm_forestry_enabled() and pile.has("woodlot_site"):
   if g.allied(seat,pile.owner) and g._visible(seat,pile.pos) and not g.site_contact("woodlot",pile.pos).any(func(cell):return seen.has(cell)):common=false
  elif not g.map.area(pile.pos,3).any(func(cell):return seen.has(cell)):common=false
 if g.realm_forestry_enabled():
  for site:Dictionary in g.sites:
   if site.kind=="woodlot" and site.hp>0.0 and g.allied(seat,site.owner) and g._visible(seat,site.pos):
    if not g.site_contact("woodlot",site.pos).any(func(cell):return seen.has(cell)):common=false
 return {"old_base_preview":common and old_satellite_ok,"typed_paid":common and typed_satellite_ok,"all_nonsatellite_obligations_pass":common,"visible_satellite_fields":visible_sat,"visible_satellite_centres_solid":solid_sat,"satellite_centres_unreachable":center_unreachable,"satellite_perimeters_unreachable":contact_unreachable}
func arm_exact_barracks(bridge)->bool:
 var seen:Dictionary={};var direction:="previous";var category_tapped:=false
 result["actual_paid_menu_tokens"]=[]
 for i:int in 24:
  var snapshot:Dictionary=bridge.snapshot();var commands:Array=snapshot.hud.commands
  var target:Array=commands.filter(func(x):return x.action=="barracks")
  if target.size()>1:return ck(false,"ambiguous actual barracks token")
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
    if nav.is_empty():return ck(false,"actual current native menu reached end without barracks")
    var page:String=JSON.stringify([direction,category_tapped,commands.map(func(x):return [x.action,x.token])])
    if seen.has(page):return ck(false,"actual current native menu page repeated")
    seen[page]=true;go=nav[0]
  var guard:String=stable_guard()
  var rep:Dictionary=request(bridge,"command",{"token":go.token})
  if not ck(rep.accepted and bridge.scope() and not v.pocket_busy and stable_guard()==guard,"actual current token no model write"):return false
  result.actual_paid_menu_tokens.append({"action":go.action,"method":go.method,"accepted":rep.accepted,"model_unchanged":true})
  await frames(6)
  if v.pending=="barracks":return ck(go.action=="barracks" and v.picked_units()==[1],"actual current native barracks pending worker1")
 return ck(false,"actual barracks arm not reached")
func stable_guard()->String:
 return Marshalls.raw_to_base64(var_to_bytes([model_guard(),Twin.canonical(v.sim,v.bots),Twin.scratch(v.sim)])).sha256_text()
func projected(b,c:Vector2i)->Vector2:
 var p:Vector2=v.camera.unproject_position(v.where(c))
 return p if b._inside(v,p) and b._world_point(v,p) and v.cell_at(v.ground_on_screen(p))==c and v.visible_now(c) and v.sim._visible(0,c) else Vector2(-1,-1)
func actual_advance()->bool:
 if not actual_ordinary_tick_scope():return false
 var t:int=v.sim.ticks
 v.advance_one();v.refresh(.05)
 return v.sim.ticks==t+1
func full_current(g,mask:Array)->bool:
 return mask.size()==21 and mask.all(func(c):return v.visible_now(c) and g._visible(0,c))
func route_negative(g)->bool:
 var entry:Vector2i=g.players[0].entry;var extra:Dictionary={}
 for d:Vector2i in (Layout.HEX_DIRS if g.map.hex else Layout.SQUARE_DIRS):
  var c:Vector2i=entry+d
  if g._free(c) and g._visible(0,c):extra[c]=true
 var guard:String=stable_guard();var measured:Dictionary=old_and_typed_route_measure(g,0,extra)
 var denied:bool=not extra.is_empty() and not measured.typed_paid and not measured.all_nonsatellite_obligations_pass and not g._preview_barracks_routes_survive(entry,0,extra) and not g._satellite_placement_routes_survive(entry,0,extra) and guard==stable_guard()
 result['choke']={'cells':extra.size(),'reference':measured,'actual_denied':denied,'actual_constructible_claim':false}
 return ck(denied,'actual hypothetical current route choke rejected read-only')
func invalid_current(b,g,worker:int)->bool:
 for pile:Dictionary in g.stock:
  if pile.owner!=0 or pile.source>=0 or pile.left<=0 or pile.pos in g.map.seats[0].yards:continue
  var c:Vector2i=pile.pos;var p:Vector2=projected(b,c)
  if p.x<0 or not full_current(g,g.site_footprint('barracks',c)) or g.preview_open_barracks(0,worker,c):continue
  var guard:String=stable_guard();var old_bank:Array=bank();var sites:int=g.sites.size()
  var r:Dictionary=request(b,'placement_preview',{'at':xy(p)});var q:Dictionary=r.get('placement_preview',{})
  if not ck(r.accepted and q.get('legal',true)==false and q.get('payment',true)==false and q.get('model_mutated',true)==false and stable_guard()==guard,'actual current red preview no model write'):return false
  r=request(b,'world_tap_px',{'at':xy(p)})
  var exact:bool=r.accepted and old_bank==bank() and sites==g.sites.size() and v.pending=='barracks' and stable_guard()==guard
  result['invalid']={'cell':[c.x,c.y],'preview':q,'actual_raw_accepted_transport':r.accepted,'actual_no_debit_or_site':exact}
  return ck(exact,'actual red raw attempt no debit/site')
 return ck(false,'actual current invalid target absent')
func find_green(b,g,worker:int)->Dictionary:
 var origin:Vector2i=g.people[worker].pos;var cells:Array=g.map.area(origin,24)
 cells.sort_custom(func(a,b):return g.map.distance(a-origin)<g.map.distance(b-origin) if g.map.distance(a-origin)!=g.map.distance(b-origin) else (a.y<b.y if a.y!=b.y else a.x<b.x))
 result['probes']=[]
 for c:Vector2i in cells:
  var p:Vector2=projected(b,c);var mask:Array=g.site_footprint('barracks',c)
  if p.x<0 or not full_current(g,mask) or c in g.map.seats[0].yards or g.map.distance(c-g.players[0].keep)<12:continue
  if mask.any(func(z):return g.map.artery_cells.has(z) or not g._free(z) or g.live_flag_stock_at(z) or g.people.values().any(func(a):return a.hp>0.0 and a.pos==z)):continue
  if result.probes.size()>=64:break
  var guard:String=stable_guard();var legal:bool=g.preview_open_barracks(0,worker,c);var wire:Array=[];var extra:Dictionary={}
  for point:Vector2i in mask:wire.append([point.x,point.y]);extra[point]=true
  var r:Dictionary=request(b,'placement_preview',{'at':xy(p)});var q:Dictionary=r.get('placement_preview',{})
  var exact:bool=r.accepted and r.reason=='read_only_current_barracks_preview' and q.get('schema')=='vc-current-barracks-preview/1' and q.get('legal')==legal and q.get('payment')==false and q.get('model_mutated')==false and q.get('tick')==g.ticks and q.get('worker')==worker and q.get('cell')==[c.x,c.y] and q.get('footprint')==wire and stable_guard()==guard
  result.probes.append({'preview':q,'wire':wire,'actual_exact':exact})
  if not ck(exact,'actual exact native current read-only preview'):return {}
  if not legal:continue
  var reference:Dictionary=old_and_typed_route_measure(g,0,extra)
  var restored:bool=not reference.old_base_preview and reference.typed_paid and g._satellite_placement_routes_survive(g.players[0].entry,0,extra) and stable_guard()==guard
  result['green']={'cell':[c.x,c.y],'reference':reference,'actual_green':restored}
  if not ck(restored,'actual green using original typed paid perimeter while old reference false'):return {}
  return {'cell':c,'screen':p,'footprint':wire}
 return {}
func run():
 arm=OS.get_environment('VC_R198_ARM');lineage=3
 if arm!='new' or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:Dictionary=files()
 if not ck(initial.is_empty(),'fresh isolated storage') or not await open_real_ordinary('single_native'):finish();return
 var g=v.sim;var b=Bridge.new(v,true);b.set('qa_r198_grand_slots',true);b.set('qa_r229_barracks_preview',true)
 if not ck(not Twin.canonical(g,v.bots).is_empty() and not Twin.scratch(g).is_empty() and actual_ordinary_tick_scope(),'actual nonempty native state and scratch guard'):b.dispose();finish();return
 var guard:String=stable_guard();var base:Dictionary=old_and_typed_route_measure(g,0,{})
 base['actual_new_preview_native']=g._preview_barracks_routes_survive(g.players[0].entry,0,{})
 base['actual_original_paid_virtual_native']=g._open_routes_survive(g.players[0].entry,0)
 result['healthy_opening']=base
 if not ck(base.old_base_preview and base.typed_paid and base.actual_new_preview_native and base.actual_original_paid_virtual_native and stable_guard()==guard,'healthy opening routes read-only'):b.dispose();finish();return
 var worker:int=1;var a:Dictionary=g.people[worker];var p:Vector2=v.camera.unproject_position(v.units[worker].global_position+Vector3.UP*.52)
 var rep:Dictionary={}
 if not ck(a.seat==0 and a.kind=='worker' and a.hp>0 and v.visible_now(a.pos) and b._inside(v,p) and b._world_point(v,p) and v.preview_worker_tap_direct_id(p)==worker and v.preview_worker_tap_clear_ground(p),'actual direct current worker1'):b.dispose();finish();return
 rep=request(b,'world_tap_px',{'at':xy(p)})
 if not ck(rep.accepted and v.picked_units()==[worker] and stable_guard()==guard,'actual native raw worker1 selected; model unchanged'):b.dispose();finish();return
 var move_cell:=Vector2i(61,-7);p=projected(b,move_cell)
 if not ck(p.x>=0 and g._free(move_cell) and v.preview_worker_tap_clear_ground(p) and v.preview_worker_tap_direct_id(p)<0,'actual known current clear move target'):b.dispose();finish();return
 rep=request(b,'world_tap_px',{'at':xy(p)})
 if not ck(rep.accepted and a.mode=='move' and a.goal==move_cell,'actual raw native move order'):b.dispose();finish();return
 for i:int in 80:
  if a.pos==move_cell and a.mode!='move':break
  if not ck(actual_advance(),'actual ordinary movement tick'):b.dispose();finish();return
 if not ck(a.pos==move_cell and a.mode!='move' and g.ticks==11,'actual arrived prior witness tick11'):b.dispose();finish();return
 var pile:Dictionary=g.stock[2];p=projected(b,pile.pos)
 if not ck(p.x>=0 and pile.id==2 and pile.kind==2 and pile.owner==0 and pile.source<0 and pile.left>0 and v.preview_worker_tap_clear_ground(p) and v.preview_worker_tap_direct_id(p)<0,'actual current finite iron2'):b.dispose();finish();return
 rep=request(b,'world_tap_px',{'at':xy(p)})
 if not ck(rep.accepted and a.mode=='gather' and a.job==2 and a.cargo==0,'actual native raw iron gather'):b.dispose();finish();return
 var events:Array=[];var observe:Callable=func(s:int,w:int,k:int,amt:int,origin:int):
  if s==0 and w==worker:events.append({'tick':g.ticks,'owner':s,'worker':w,'kind':k,'amount':amt,'crop_origin':origin})
 g.resource_deposited.connect(observe)
 var prev:Dictionary=gather_facts(g,worker,2);var load_row:Dictionary={};var deposit:Dictionary={};var returned:bool=false
 for i:int in 300:
  if not ck(actual_advance(),'actual ordinary gather tick'):b.dispose();finish();return
  var now:Dictionary=gather_facts(g,worker,2)
  if load_row.is_empty() and prev.cargo==0 and now.cargo>0:
   if not ck(now.material==2 and now.phase=='deliver' and prev.stock_left-now.stock_left==now.cargo and now.goal==now.home_entry,'actual finite iron loaded'):b.dispose();finish();return
   load_row=now;result['positive_cargo']=now
  if not load_row.is_empty() and now.phase=='deliver' and now.cargo==load_row.cargo and now.cell!=load_row.cell:returned=true
  if not events.is_empty():
   var e:Dictionary=events[0]
   if not ck(events.size()==1 and returned and e.kind==2 and e.amount==load_row.cargo and e.crop_origin==-1 and e.tick==now.tick and now.cargo==0 and now.material==-1 and now.cell==now.home_entry and now.bank[2]-prev.bank[2]==e.amount and now.iron_deposited-prev.iron_deposited==e.amount,'actual selected worker exact home deposit'):b.dispose();finish();return
   deposit={'before':prev,'after':now,'event':e};break
  prev=now
 g.resource_deposited.disconnect(observe);result['deposit']=deposit
 if not ck(not deposit.is_empty() and deposit.event.tick==56 and deposit.event.amount==8 and v.picked_units()==[worker],'actual exact prior deposit56 and still selected'):b.dispose();finish();return
 guard=stable_guard();var after:Dictionary=old_and_typed_route_measure(g,0,{})
 after['actual_new_preview_native']=g._preview_barracks_routes_survive(g.players[0].entry,0,{})
 after['actual_original_paid_virtual_native']=g._open_routes_survive(g.players[0].entry,0)
 result['postdeposit_routes']=after
 if not ck(not after.old_base_preview and after.typed_paid and after.visible_satellite_centres_solid==2 and after.satellite_perimeters_unreachable==0 and after.actual_new_preview_native and after.actual_original_paid_virtual_native and stable_guard()==guard,'old false, typed preview and paid baseline true, no writes'):b.dispose();finish();return
 if not await arm_exact_barracks(b) or not route_negative(g) or not invalid_current(b,g,worker):b.dispose();finish();return
 var green:Dictionary=find_green(b,g,worker)
 if not ck(not green.is_empty(),'actual current legal green plot found'):b.dispose();finish();return
 b.set('qa_r190_count_art',true);b.set('qa_r216_nonwood_art',true);b.set('qa_r272_logistics_probe',true);b.set('qa_r273_command_prices',true)
 var preguard:String=stable_guard();var prepacket:Dictionary=b.snapshot(true)
 if not ck(preguard==stable_guard() and prepacket.has('settlement_authority') and prepacket.has('stock_art_current') and prepacket.has('nonwood_stock_art_current'),'actual before-paid current art packet read-only'):b.dispose();finish();return
 var pp:=FileAccess.open(OS.get_environment('VC_R198_OUT').path_join('actual-before-paid-packet.json'),FileAccess.WRITE)
 if not ck(pp!=null,'actual before packet archive'):b.dispose();finish();return
 pp.store_string(JSON.stringify(prepacket));pp.close()
 var before_bank:Array=bank();var sites:int=g.sites.size();var tick:int=g.ticks
 rep=request(b,'world_tap_px',{'at':xy(green.screen)})
 if not ck(rep.accepted and bank()==[before_bank[0],before_bank[1]-70,before_bank[2]] and g.sites.size()==sites+1 and g.ticks==tick and v.pending.is_empty(),'actual raw paid one site and exact70W'):b.dispose();finish();return
 var site:Dictionary=g.sites[sites]
 if not ck(site.owner==0 and site.kind=='barracks' and site.pos==green.cell and site.builder==worker and not site.done and site.hp>0,'actual paid foundation of same cell/worker'):b.dispose();finish();return
 result['actual_paid']=true;result['actual_readonly_preview']=true
 result['paid']={'id':sites,'tick':tick,'worker':worker,'bank_before':before_bank,'bank_after':bank(),'cell':[site.pos.x,site.pos.y],'footprint':green.footprint,'native_raw_accepted':rep.accepted}
 var checkpoint:=FileAccess.open(OS.get_environment('VC_R198_OUT').path_join('actual-paid-checkpoint.json'),FileAccess.WRITE)
 if not ck(checkpoint!=null,'actual paid checkpoint writable'):b.dispose();finish();return
 checkpoint.store_string(JSON.stringify({'result':result,'trace':trace}));checkpoint.close()
 if not ck(OS.get_environment('VC_BOX_ARM')=='candidate' and not site.get('legacy_pad',true) and v.facilities.has(sites) and v.facilities[sites].model==null,'actual open-ground unfinished current facility source'):b.dispose();finish();return
 var guard2:String=stable_guard();var snap:Dictionary=b.snapshot(true)
 var packet:=FileAccess.open(OS.get_environment('VC_R198_OUT').path_join('actual-paid-packet.json'),FileAccess.WRITE)
 if not ck(packet!=null,'actual current paid packet archive before appearance diagnosis'):b.dispose();finish();return
 packet.store_string(JSON.stringify(snap));packet.close()
 var rows:Array=snap.sites.filter(func(x):return x.id==sites)
 if not ck(guard2==stable_guard() and rows.size()==1 and rows[0].owner==0 and rows[0].team==0 and not rows[0].done and rows[0].footprint==green.footprint and site.builder==worker and g.people[worker].mode=='build' and g.people[worker].job==sites,'actual same paid current site, actual builder, full footprint and model unchanged'):b.dispose();finish();return
 var row:Dictionary=rows[0]
 var f:MeshInstance3D=v.facilities[sites].foundation as MeshInstance3D
 if not ck(is_instance_valid(f) and f.is_visible_in_tree(),'actual native visible foundation node (mesh class diagnostic only)'):b.dispose();finish();return
 var nodes:Array=[]
 actual_stage_nodes(f,f,nodes)
 var tree:Dictionary={'schema':'vc-current-native-construction-stage-tree/1','site_id':sites,'tick':g.ticks,'site_wire':row,'profile':g.economy_profile,'settlement_profile':g.settlement_profile,'production_halls_enabled':g.production_halls_enabled(),'enable_construction_stage_art':v.enable_construction_stage_art,'stronghold_dev':v.stronghold_dev,'construction_exists':v.facilities[sites].has('construction'),'foundation_mesh_class':f.mesh.get_class() if f.mesh!=null else 'null','foundation_visible':f.is_visible_in_tree(),'facility_model_null':v.facilities[sites].model==null,'own':site.owner==v.seat,'legacy':site.get('legacy_pad',true),'builder':site.builder,'builder_goal':[g.people[worker].goal.x,g.people[worker].goal.y],'remaining':site.remaining,'node_rows':nodes}
 var tf:=FileAccess.open(OS.get_environment('VC_R198_OUT').path_join('actual-native-construction-stage-tree.json'),FileAccess.WRITE)
 if not ck(tf!=null,'actual construction geometry tree archive'):b.dispose();finish();return
 tf.store_string(JSON.stringify(tree));tf.close()
 var drawn:Array=nodes.filter(func(n):return n.get('render_visible_mesh',false))
 result['foundation_diagnostic']={'actual_site_wire':row,'actual_native_foundation_mesh_class':tree.foundation_mesh_class,'actual_native_drawn_mesh_paths':drawn.map(func(n):return n.path),'actual_native_stage_tree_nodes':nodes.size(),'actual_builder':site.builder,'actual_builder_goal':tree.builder_goal,'actual_remaining':site.remaining,'actual_paid_model_guard':guard2,'actual_native_storage_unchanged':files()==initial}
 var stage:Dictionary=row.get('construction_stage',{})
 if not ck(not row.has('yaw') and not row.has('construction_box') and stage.get('schema','')=='vc-current-native-barracks-stage/1' and stage.get('source_factory_git_blob','')=='e33037c8eeeb2a118b55edbd38b82c8418884d0d' and not stage.get('halted',true) and stage.get('layers',[]).size()==3 and drawn.size()==3,'actual typed source stage exported, no guessed root yaw'):b.dispose();finish();return
 var words:PackedStringArray=[]
 for i:int in stage.layers.size():
  var l:Dictionary=stage.layers[i];var n:Dictionary=drawn[i]
  if not ck(l.name==n.name and l.triangles==n.triangles and l.origin==n.global_transform.origin and l.basis==n.global_transform.basis and not l.shadow and n.surface_count==1 and l.slots.size()==n.surfaces[0].array_slots.size(),'actual measured visible stage layer identity'):b.dispose();finish();return
  var mat:Dictionary=n.surfaces[0].material
  if i==0:
   if not ck(l.material.family=='soil' and l.material.source_texture==mat.shader_parameters.earth_albedo.path and l.material.shader_sha256==mat.shader_code_sha256 and l.material.halted==mat.shader_parameters.halted,'actual native soil material and shader identity'):b.dispose();finish();return
  else:
   if not ck(l.material.family==('boards' if i==1 else 'ashlar') and l.material.source_texture==mat.albedo_texture.path and l.material.srgb==mat.albedo_color and l.material.roughness==mat.roughness and l.material.metallic_specular==mat.metallic_specular,'actual native timber/stone material and specular identity'):b.dispose();finish();return
  for j:int in l.slots.size():
   var q:Dictionary=l.slots[j];var u:Dictionary=n.surfaces[0].array_slots[j];var raw:PackedByteArray=Marshalls.base64_to_raw(u.variant_base64).slice(8)
   var h:=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(raw)
   if not ck(q.slot==u.slot and q.bytes==raw.size() and Marshalls.base64_to_raw(q.b64)==raw and q.sha256==h.finish().hex_encode(),'actual render surface byte exact typed transport'):b.dispose();finish();return
   words.append(l.name+':'+str(q.slot)+':'+q.sha256)
 if not ck(stage.geometry_sha256==('|'.join(words)).sha256_text(),'actual full stage digest exact'):b.dispose();finish();return
 result['foundation_diagnostic']['actual_stage_transport_exact']=true;result['foundation_diagnostic']['actual_stage_geometry_sha256']=stage.geometry_sha256
 ck(not drawn.is_empty() and drawn.all(func(n):return n.get('actual_geometry_complete',false)),'actual visible source geometry complete for each bounded visible mesh')
 ck(guard2==stable_guard() and files()==initial and v.camera.cull_mask==1048575 and v._web_render_bridge==null,'actual native optout/model/storage untouched by appearance diagnosis');b.dispose();finish()
func stage_v3(vv:Vector3)->Array:return [vv.x,vv.y,vv.z]
func stage_xf(t:Transform3D)->Dictionary:return {'basis':[stage_v3(t.basis.x),stage_v3(t.basis.y),stage_v3(t.basis.z)],'origin':stage_v3(t.origin)}
func stage_aabb(a:AABB)->Dictionary:return {'position':stage_v3(a.position),'size':stage_v3(a.size)}
func stage_value(x:Variant)->Variant:
 if x==null or typeof(x) in [TYPE_BOOL,TYPE_INT,TYPE_FLOAT,TYPE_STRING,TYPE_STRING_NAME]:return x
 if x is Vector2:return [x.x,x.y]
 if x is Vector3:return stage_v3(x)
 if x is Vector4:return [x.x,x.y,x.z,x.w]
 if x is Color:return [x.r,x.g,x.b,x.a]
 if x is Resource:return {'class':x.get_class(),'path':x.resource_path}
 return {'variant':type_string(typeof(x)),'value':str(x)}
func stage_material(m:Material)->Dictionary:
 if m==null:return {'class':'null'}
 var out:Dictionary={'class':m.get_class(),'path':m.resource_path}
 if m is StandardMaterial3D:
  var sm:StandardMaterial3D=m as StandardMaterial3D
  for k:String in ['albedo_color','albedo_texture','roughness','roughness_texture','metallic','metallic_specular','metallic_texture','normal_enabled','normal_texture','normal_scale','ao_enabled','ao_texture','uv1_scale','uv1_offset','uv1_triplanar','uv1_world_triplanar','transparency','shading_mode','cull_mode','vertex_color_use_as_albedo','texture_filter']:
   out[k]=stage_value(sm.get(k))
 elif m is ShaderMaterial:
  var sh:ShaderMaterial=m as ShaderMaterial
  out['shader_path']=sh.shader.resource_path if sh.shader!=null else ''
  if sh.shader!=null:
   out['shader_code_sha256']=sh.shader.code.sha256_text()
   var params:Dictionary={}
   for uniform:Dictionary in sh.shader.get_shader_uniform_list():
    var k:String=str(uniform.name)
    params[k]=stage_value(sh.get_shader_parameter(k))
   out['shader_parameters']=params
 return out
func actual_stage_nodes(anchor:Node,node:Node,rows:Array)->void:
 var row:Dictionary={'path':str(anchor.get_path_to(node)),'name':str(node.name),'class':node.get_class(),'child_count':node.get_child_count(),'render_visible_mesh':false}
 if node is Node3D:
  var n:Node3D=node as Node3D
  row.merge({'local_transform':stage_xf(n.transform),'global_transform':stage_xf(n.global_transform),'visible':n.visible,'visible_in_tree':n.is_visible_in_tree()})
 if node is MeshInstance3D:
  var mi:MeshInstance3D=node as MeshInstance3D
  var m:Mesh=mi.mesh
  row['mesh_class']=m.get_class() if m!=null else 'null'
  row['shadow_casting_setting']=mi.cast_shadow
  row['material_override']=stage_material(mi.material_override)
  if m!=null:
   row['mesh_resource_path']=m.resource_path
   row['local_aabb']=stage_aabb(m.get_aabb())
   row['global_aabb']=stage_aabb(mi.global_transform*m.get_aabb())
   row['surface_count']=m.get_surface_count()
   row['render_visible_mesh']=mi.is_visible_in_tree()
   if mi.is_visible_in_tree():
    var faces:PackedVector3Array=m.get_faces()
    var complete:bool=faces.size()>0 and faces.size()%3==0 and faces.size()<=120000 and m.get_surface_count()>0 and m.get_surface_count()<=64
    row['face_vertex_count']=faces.size()
    row['triangles']=faces.size()/3
    if complete:row['local_face_vertices_variant_base64']=Marshalls.raw_to_base64(var_to_bytes(faces))
    var surfaces:Array=[]
    for i:int in m.get_surface_count():
     var ar:Array=m.surface_get_arrays(i)
     var surface:Dictionary={'surface':i,'material':stage_material(mi.get_active_material(i)),'array_slots':[]}
     if m is ArrayMesh:surface['primitive']=int((m as ArrayMesh).surface_get_primitive_type(i))
     if ar.size()!=Mesh.ARRAY_MAX:complete=false
     else:
      for k:int in ar.size():
       var x:Variant=ar[k]
       if x==null:continue
       var raw:PackedByteArray=var_to_bytes(x)
       if raw.size()>8000000:complete=false;continue
       surface.array_slots.append({'slot':k,'variant':type_string(typeof(x)),'variant_bytes':raw.size(),'variant_base64':Marshalls.raw_to_base64(raw)})
     surfaces.append(surface)
    row['surfaces']=surfaces
    row['actual_geometry_complete']=complete
 rows.append(row)
 for ch:Node in node.get_children():actual_stage_nodes(anchor,ch,rows)
