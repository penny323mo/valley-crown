extends SceneTree
## Run against isolated actual R164 product checkout plus R180 files, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const RiverOpen=preload("res://frontier_v23_crossroads_riverwood_initial.gd")
const RiverAI=preload("res://frontier_v23_crossroads_riverwood_ai.gd")
const Bridge=preload("res://frontier_v23_riverwood_native_capture_bridge.gd")
var failures:Array=[]
var checks:=0
var h
var v
var records:Array=[]
var scout_receipts:Array=[]
var paid_receipts:Array=[]
var actual_deposits:Array=[]
var stage:="title"
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("R219_NATIVE ", "PASS " if ok else "HOLD ",msg)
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
 var d:Dictionary={"schema":"vc-r219-native-riverwood-current-view/1","stage":stage,"checks":checks,"failures":failures,"frames":records,"scout_orders":scout_receipts,"paid_orders":paid_receipts,"actual_wood_deposits":actual_deposits,"public":false,"native_only":true,"actual_product_menu":false,"actual_product_save":false,"actual_bridge_host_input":false}
 var f:=FileAccess.open(OS.get_environment("VC_OUT"),FileAccess.WRITE)
 if f!=null:f.store_string(JSON.stringify(d,"  ",true));f.close()
 else:quit(4);return
 print("R219_RESULT ",JSON.stringify({"stage":stage,"checks":checks,"failures":failures}));quit(0 if failures.is_empty() else 1)
func xy(c:Vector2i)->Array:return [c.x,c.y]
func capture(b,label:String,out:String)->bool:
 var g=v.sim;var s:Dictionary=b.snapshot(true)
 if not ck(s.get("active",false) and s.lineage==Versions.RIVERWOOD and s.tick==g.ticks and not s.input_allowed,"actual native view exact private Riverwood current packet "+label):return false
 var current:=Marshalls.base64_to_raw(s.terrain.current_b64);var explored:=Marshalls.base64_to_raw(s.terrain.explored_b64);var known:=Marshalls.base64_to_raw(s.terrain.known_terrain_b64)
 if not ck(current==v.sight_now and explored==v.sight_then and current.size()==g.map.width*g.map.width and known.size()==current.size(),"actual native fog bytes preserved "+label):return false
 var counts:=[0,0,0,0];var mismatch:=0;var leak:=0
 for i:int in current.size():
  var c:Vector2i=g.map.decode(i);var allowed:int=g.riverwood_current_terrain_kind(0,c)
  if current[i]>0:
   if explored[i]==0 or not v.visible_now(c) or allowed==0 or known[i]!=allowed:mismatch+=1
   else:counts[allowed]+=1
  elif explored[i]==0 and known[i] not in [0,255]:leak+=1
 if not ck(mismatch==0 and leak==0,"no hidden/unqualified native current terrain codes "+label):return false
 for row:Dictionary in s.stocks:
  var c:=Vector2i(row.cell[0],row.cell[1]);var original:Dictionary=g.stock[row.id]
  ck(v.visible_now(c) and g._visible(0,c) and original.left==row.left and original.pos==c and row.left>0,"actual current finite stock packet row")
 for row:Dictionary in s.stock_art_current.rows:
  var original:Dictionary=g.stock[row.id];var actual:Array=g.map.stock_mask[original.pos]
  ck(row.cells.size()==actual.size() and row.cells.all(func(x):return Vector2i(x[0],x[1]) in actual and g.riverwood_current_terrain_kind(0,Vector2i(x[0],x[1]))!=0),"actual fully-current finite timber art mask")
 var camera_counts:=[0,0,0,0]
 var rect:Rect2=root.get_visible_rect()
 for i:int in current.size():
  if current[i]==0 or known[i]<2 or known[i]>3:continue
  var c:Vector2i=g.map.decode(i);var screen:Vector2=v.camera.unproject_position(v.where(c))
  if rect.has_point(screen):camera_counts[known[i]]+=1
 var atlas_hash:String=v.product_landscape.material.shader.code.sha256_text() if v.product_landscape!=null and is_instance_valid(v.product_landscape.material) and v.product_landscape.material.shader!=null else ""
 if not ck(s.terrain_art_current.get("eligible",false),"exact current native atlas "+label+" / reason="+str(s.terrain_art_current.get("reason",""))+" / view="+str([v.product_landscape!=null,v.product_landscape_attempted,v.console_active,v.console_plan.size(),v.terrain_art.paid_court_enabled])+" / actual shader="+atlas_hash):return false
 var packet_path:String=out+"/"+label+"-packet.json";var png_path:String=out+"/"+label+"-native.png"
 var f:=FileAccess.open(packet_path,FileAccess.WRITE)
 if not ck(f!=null,"actual packet write"):return false
 f.store_string(JSON.stringify(s));f.close()
 await RenderingServer.frame_post_draw
 var image:Image=root.get_texture().get_image()
 if not ck(image!=null and image.get_size()==Vector2i(844,390) and image.save_png(png_path)==OK,"actual native viewport original PNG "+label):return false
 records.append({"label":label,"tick":g.ticks,"session":s.session,"sequence":s.sequence,"current_counts":counts,"camera_current_counts":camera_counts,"packet_sha256":FileAccess.get_sha256(packet_path),"png_sha256":FileAccess.get_sha256(png_path),"current_timber_rows":s.stock_art_current.rows.size(),"terrain_atlas_eligible":s.terrain_art_current.get("eligible",false),"terrain_atlas_reason":s.terrain_art_current.get("reason",""),"no_hidden_leak":true})
 return true
func advance_actual()->bool:
 var g=v.sim;var tick:int=g.ticks
 if tick>=1800 or g.winner>=0:return false
 v.bots.update();g.advance_ticks(1)
 return g.ticks==tick+1
func paid_candidate(kind:String,center:Vector2i,worker:int)->bool:
 var g=v.sim
 var actor:Dictionary=g.people[worker]
 if actor.hp<=0. or actor.cargo>0 or actor.mode=="build" or not g.home_survey[0].has(center):return false
 var footprint:Array=g.site_footprint(kind,center)
 if footprint.is_empty() or not footprint.all(func(c):return g.home_survey[0].has(c) and g._visible(0,c) and g._free(c) and not g.map.artery_cells.has(c) and not g.live_flag_stock_at(c)):return false
 for a:Dictionary in g.people.values():
  if a.hp>0. and a.pos in footprint:return false
 return true
func paid_order(kind:String,worker:int,at:Vector2i,fee:int)->bool:
 var g=v.sim;var before:Array=g.bank(0).duplicate();var previous:int=g.sites.size();var tick:int=g.ticks;var deposited:Array=g.players[0].deposited.duplicate()
 if not g.build_open(0,worker,kind,at):
  ck(g.bank(0)==before and g.sites.size()==previous and g.ticks==tick and g.players[0].deposited==deposited,"ordinary rejected placement changed no fee/site/tick/deposit")
  return false
 var after:Array=g.bank(0).duplicate()
 var exact:bool=after==[before[0],before[1]-fee,before[2]] and g.sites.size()==previous+1 and g.ticks==tick and g.players[0].deposited==deposited
 if not ck(exact,"actual ordinary paid site exact fee "+kind):return false
 paid_receipts.append({"kind":kind,"site":previous,"worker":worker,"cell":xy(at),"tick":tick,"before":before,"after":after,"deposited":deposited,"fee":fee})
 return true
func wait_paid_done(id:int)->bool:
 var g=v.sim
 for j:int in 700:
  if g.sites[id].done and g.sites[id].hp>0.:
   for row:Dictionary in paid_receipts:
    if row.site==id:row["completion"]=g.ticks
   return true
  if not advance_actual():break
 return false
func village()->bool:
 var g=v.sim;var p:Dictionary=g.players[0];var worker:int=p.worker_ids[6];var deposit:Callable=func(seat:int,w:int,k:int,amt:int,origin:int):
  if seat==0 and k==1 and amt>0:
   # The fifth official signal field is crop origin only, never wood ID.
   # Ordinary timber carrier retains its actual gather job at deposit.
   var job:int=g.people[w].job
   actual_deposits.append({"worker":w,"amount":amt,"crop_origin":origin,"actual_gather_job":job,"tick":g.ticks,"finite_source":job>=0 and job<g.stock.size() and g.stock[job].kind==1 and not g.stock[job].has("woodlot_site")})
 g.resource_deposited.connect(deposit)
 var house:=Vector2i(66,9)
 if not ck(paid_order("housing",worker,house,45),"actual R211d proven seat0 paid housing"):g.resource_deposited.disconnect(deposit);return false
 var house_id:int=paid_receipts[-1].site
 if not ck(wait_paid_done(house_id),"actual normal ticks complete own house"):g.resource_deposited.disconnect(deposit);return false
 var timer:=0
 while (g.bank(0)[1]<70 or actual_deposits.is_empty()) and timer<700:
  if not advance_actual():break
  timer+=1
 if not ck(g.bank(0)[1]>=70 and not actual_deposits.is_empty() and actual_deposits.all(func(x):return x.amount>0 and x.finite_source),"actual finite wood delivery funds ordinary barracks"):g.resource_deposited.disconnect(deposit);return false
 var chosen:=false
 # Actual legal visible home shoulders, preserve width-3 authority route.
 var candidates:Array[Vector2i]=[]
 for z:int in range(-15,16):
  for x:int in range(55,81):candidates.append(Vector2i(x,z))
 var preferred:=Vector2i(62,-8)
 candidates.sort_custom(func(a,b):
  var da:int=g.map.distance(a-preferred);var db:int=g.map.distance(b-preferred)
  return da<db or (da==db and (a.x<b.x or (a.x==b.x and a.y<b.y))))
 for id:int in p.worker_ids:
  for c:Vector2i in candidates:
   if not paid_candidate("barracks",c,id):continue
   if paid_order("barracks",id,c,70):chosen=true;break
   if not failures.is_empty():break
  if chosen or not failures.is_empty():break
 if not ck(chosen,"actual legal paid home barracks with no hidden foundation"):g.resource_deposited.disconnect(deposit);return false
 if not ck(wait_paid_done(paid_receipts[-1].site),"actual normal ticks complete own barracks"):g.resource_deposited.disconnect(deposit);return false
 g.resource_deposited.disconnect(deposit)
 return ck(paid_receipts.size()==2 and paid_receipts[0].site!=paid_receipts[1].site and g.sites[house_id].owner==0 and g.sites[house_id].kind=="housing" and g.sites[house_id].done and g.sites[house_id].hp>0. and g.sites[paid_receipts[-1].site].owner==0 and g.sites[paid_receipts[-1].site].kind=="barracks" and g.sites[paid_receipts[-1].site].done and g.sites[paid_receipts[-1].site].hp>0.,"exact distinct actual paid house and barracks survive completed")
func legal_contact(actor:int,wanted:Vector2i,used:Array)->Dictionary:
 var g=v.sim;var candidates:Array=g.map.area(wanted,4).filter(func(c):return g._free(c) and not c in used)
 candidates.sort_custom(func(a,b):
  var da:int=g.map.distance(a-wanted);var db:int=g.map.distance(b-wanted);return da<db or (da==db and (a.x<b.x or (a.x==b.x and a.y<b.y))))
 for c:Vector2i in candidates:
  if g.order_move(0,actor,c):return {"id":actor,"contact":c,"target":wanted,"from":g.people[actor].pos}
 return {}
func reveal_corridor()->bool:
 var g=v.sim;var p:Dictionary=g.players[0];var ids:Array=p.troop_ids.filter(func(id):return g.people[id].hp>0.).slice(0,2)
 # Five workers stay available to the actual economy; use exactly two own workers
 # for a scout corridor, leaving five at home. Never set fog or teleport.
 var workers:Array=[]
 for j:int in 100:
  workers=p.worker_ids.filter(func(id):return g.people[id].hp>0. and g.people[id].mode!="build" and g.people[id].cargo==0)
  if workers.size()>=2:break
  if not advance_actual():break
 if not ck(ids.size()==2 and workers.size()>=2,"actual living two troops and two cargo-free scout workers"):return false
 ids.append(workers[0]);ids.append(workers[1])
 var targets:Array[Vector2i]=[Vector2i(27,-8),Vector2i(26,-16),Vector2i(43,-7),Vector2i(55,-3)]
 var orders:Array=[];var used:Array=[];var issued:int=g.ticks
 for j:int in ids.size():
  var e:Dictionary=legal_contact(ids[j],targets[j],used)
  if not ck(not e.is_empty(),"actual legal ordinary corridor movement "+str(j)):return false
  used.append(e.contact);orders.append(e)
 var arrived:=false
 for j:int in 900:
  if orders.all(func(e):return g.people[e.id].hp>0. and g.people[e.id].pos==e.contact):
   arrived=true;break
  if not advance_actual():break
 if not ck(arrived,"actual all four own scouts arrive through normal path and AI ticks"):return false
 v.refresh(0.)
 # Midpoint of actual home and actual nearest scout river, private camera only.
 var midpoint:Vector3=v.where(p.keep).lerp(v.where(orders[0].contact),.5)
 v.camera.size=35.;v.pan(midpoint-v.focus);v.refresh(0.);await frames(6);v.refresh(0.)
 var rect:Rect2=root.get_visible_rect();var count:=0
 for c:Vector2i in g.map.pond_cells:
  if g.riverwood_current_terrain_kind(0,c)==2 and rect.has_point(v.camera.unproject_position(v.where(c))):count+=1
 var visible_sites:=0
 for row:Dictionary in paid_receipts:
  var st:Dictionary=g.sites[row.site]
  if st.done and st.hp>0. and rect.has_point(v.camera.unproject_position(v.where(st.pos))) and g.site_footprint(st.kind,st.pos).all(func(c):return g._visible(0,c) and v.visible_now(c)):visible_sites+=1
 var genuine_corridor:=0
 for q:int in range(28,67):
  if g.map.area(Vector2i(q,-5),3).any(func(c):return g._visible(0,c) and v.visible_now(c)):genuine_corridor+=1
 scout_receipts.append({"actual_order_tick":issued,"actual_arrival_tick":g.ticks,"actual_camera_size":v.camera.size,"actual_current_water_on_camera":count,"actual_paid_sites_on_camera":visible_sites,"actual_corridor_columns_current":genuine_corridor,"actual_orders":orders.map(func(e):return {"actor":e.id,"contact":xy(e.contact),"wanted":xy(e.target),"from":xy(e["from"])}),"actual_legal_orders_only":true})
 return ck(count>=25 and visible_sites==2 and genuine_corridor>=34 and rect.has_point(v.camera.unproject_position(v.where(p.keep))),"actual current river, paid village and real continuous scout corridor same camera")
func run():
 if not OS.get_cmdline_user_args().is_empty() or DisplayServer.get_name()=="headless":quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var out:String=OS.get_environment("VC_FRAME_DIR");var initial:=files();var profile:String=ProjectSettings.globalize_path("user://").simplify_path();var data_home:String=OS.get_environment("XDG_DATA_HOME").simplify_path()
 if not ck(out.is_absolute_path() and profile.begins_with(data_home+"/") and initial.is_empty(),"fresh isolated profile, no user save"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 stage="explicit_private_riverwood_model_view"
 # Private direct explicit Riverwood model initialization. Does not expose a
 # game menu label, not a raw New button or pretense old Timber is Riverwood.
 var next=RiverOpen.fresh(4)
 if not ck(next!=null and next.riverwood_enabled(),"exact actual qualified standalone model constructed"):finish();return
 v.set_process(false);v.release_pocket_title_art()
 if v.sim!=null and v.sim.watchtower_fired.is_connected(v.on_tower_fired):v.sim.watchtower_fired.disconnect(v.on_tower_fired)
 v.sim=next;v.realm_difficulty="normal";v.lab_count=4;v.lab_wide=true;v.lab_ready=true;v.lab_error="";v.enable_bots=false
 var built:bool=v.rebuild_map_view("grand_estates_realm","stronghold")
 if not ck(built,"actual original native scene rebuild for explicit Riverwood: "+v.lab_error+" / ridge="+v.crossroads_ridge.reason+" / source_counts="+str([next.map.crossroads_ridges.size(),next.map.highland_cells.size()])):finish();return
 v.bots=RiverAI.new(v.sim,0,5);v.enable_bots=true;v.set_process(false);await frames(8);v.refresh(0.)
 if not ck(v.sim==next and v.sim.ticks==0 and v._lab_scope() and Versions.controller(v.sim,v.bots) and v.bots._selected(1) and not is_instance_valid(v.pause_ui.save_button),"actual distinct new model/controller/view, old save UI absent"):finish();return
 var b=Bridge.new(v,true)
 if not await capture(b,"opening",out):b.dispose();finish();return
 stage="actual_ordinary_paid_village"
 if not village():b.dispose();finish();return
 v.refresh(0.);await frames(6);v.refresh(0.)
 if not await capture(b,"paid-home",out):b.dispose();finish();return
 stage="actual_genuine_scout_corridor"
 if not await reveal_corridor():b.dispose();finish();return
 if not await capture(b,"village-river-corridor",out):b.dispose();finish();return
 ck(records[-1].camera_current_counts[2]>=25,"actual real river visible in coherent paid village camera")
 ck(files()==initial,"no original or disposable game save bytes changed")
 b.dispose();stage="actual_terminal";finish()
