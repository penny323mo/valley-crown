extends SceneTree
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
const RiverView=preload("res://frontier_v23_crossroads_riverwood_product_view_checkpoint.gd")
const RiverSession=preload("res://frontier_v23_crossroads_riverwood_session.gd")
var h
var v
var checks:=0
var failures:Array=[]
var facts:Dictionary={}
var trace:Array=[]
var actual_wood_deposits:Array=[]
var rid:=0
var stage:="title"
var initial:Dictionary={}
var saved:Dictionary={}
var shot_dir:=""
var cold:=OS.get_environment("VC_PHASE")=="cold"
var width:=int(OS.get_environment("VC_W"))
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("R238_NATIVE ","PASS " if ok else "HOLD ",msg)
 if not ok:failures.append(msg)
 return ok
func frames(n:int=4):
 for i:int in n:await process_frame
func wait_for(p:Callable,n:int=1000)->bool:
 for i:int in n:
  if p.call():return true
  await process_frame
 return false
func hashes()->Dictionary:
 var d:Dictionary={};var a:=DirAccess.open("user://")
 if a==null:return {"PROFILE_UNREADABLE":true}
 for fn:String in a.get_files():
  if fn.ends_with(".json") or fn.ends_with(".tmp"):d[fn]=FileAccess.get_sha256("user://"+fn)
 return d
func old_unchanged()->bool:
 var after:=hashes()
 for name:String in initial:
  if name.begins_with("realm-session-civic-crossroads-riverwood-v1-"):continue
  if after.get(name,"")!=initial[name]:return false
 return true
func raw(name_:String)->bool:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled,"actual raw enabled "+name_):return false
 var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=r.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 await frames()
 return true
func actual_picker_geometry(names:Array)->bool:
 var rects:Array=[]
 for n:String in names:
  var b:=v.find_child(n,true,false) as Button
  if not ck(is_instance_valid(b) and b.is_visible_in_tree(),"actual visible picker "+n):return false
  var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
  if not ck(r.size.x>=44 and r.size.y>=44 and Rect2(Vector2.ZERO,Vector2(root.size)).encloses(r),"actual picker target ≥44 screen px "+n):return false
  var f:Font=b.get_theme_font("font")
  for ch:String in b.text:
   if ch!=" " and not ck(f!=null and f.has_char(ch.unicode_at(0)),"actual picker glyph "+ch):return false
  for q:Rect2 in rects:
   if not ck(not r.intersects(q),"actual non-overlap "+n):return false
  rects.append(r)
 return true
func screenshot(label:String):
 await RenderingServer.frame_post_draw
 var im:Image=root.get_texture().get_image()
 var p:=shot_dir.path_join(label+".png")
 return ck(im!=null and im.get_size()==root.size and im.save_png(p)==OK,"actual native viewport PNG "+label)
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
 return ck(v.title_active and NewRoute.ordinary_active_for(v) and not OldRoute.ordinary_active(),"actual intended title route")
func version_live(ver:int)->bool:
 return not v.title_active and v.sim!=null and v.bots!=null and Versions.version(v.bots)==ver and Versions.controller(v.sim,v.bots) and v.sim.players.size()==4
func wait_clear()->bool:
 return await wait_for(func():return not v.pocket_busy and not v.transition_pending and v.hero_route_pending.is_empty() and not v.opening_frame_pending)
func choose(ver:int)->bool:
 if not await raw("ContinuePockets4"):return false
 if not ck(is_instance_valid(v.pocket_picker),"actual same-count four-lineage picker"):return false
 if not actual_picker_geometry(["CrossroadsContinueVersion1","CrossroadsContinueVersion2","CrossroadsContinueVersion3","CrossroadsContinueVersion4","CrossroadsCancelPicker"]):return false
 if not await screenshot("continue-picker-"+str(ver)):return false
 if not await raw("CrossroadsContinueVersion"+str(ver)) or not await wait_clear():return false
 return ck(version_live(ver) and v.match_paused and v.pocket_last_load.get("ok",false) and v.pocket_last_load.version==ver,"actual strict paused restore exact lineage")
func title_return()->bool:
 if not v.match_paused:
  if not await raw("PauseMatch"):return false
 if not await raw("ReturnPocketTitle") or not await raw("ConfirmPocketAction") or not await wait_clear():return false
 return ck(v.title_active,"actual title return")
func xy(p:Vector2)->Array:return [p.x,p.y]
func wire(b,typ:String,extra:Dictionary={},override_id:int=-1)->Dictionary:
 if override_id<0:rid+=1
 var id:int=rid if override_id<0 else override_id
 var q:Dictionary={"schema":Bridge.PROTOCOL,"type":typ,"session":b.session(),"request_id":id};q.merge(extra,true)
 var tick:int=v.sim.ticks;var before:Array=v.sim.bank(0).duplicate();var count:int=v.sim.sites.size()
 var r:Dictionary=b.dispatch(JSON.stringify(q))
 trace.append({"type":typ,"accepted":r.get("accepted",false),"reason":r.get("reason",""),"request":q,"tick":tick,"bank_before":before,"bank_after":v.sim.bank(0),"sites_before":count,"sites_after":v.sim.sites.size(),"selected":v.picked_units().duplicate(),"pending":v.pending})
 ck(v.sim.ticks==tick,"actual wire no direct tick advance")
 return r
func current_packet(b,label:String)->bool:
 var g=v.sim;var s:Dictionary=b.snapshot(true)
 if not ck(s.active and s.lineage==4 and s.riverwood_live.schema=="vc-riverwood-live-authority/1" and s.riverwood_live.actual_product_scope and not s.has("riverwood_current") and s.tick==g.ticks,"actual distinct live packet "+label):return false
 var cur:=Marshalls.base64_to_raw(s.terrain.current_b64);var seen:=Marshalls.base64_to_raw(s.terrain.explored_b64);var code:=Marshalls.base64_to_raw(s.terrain.known_terrain_b64)
 if not ck(cur==v.sight_now and seen==v.sight_then and cur.size()==code.size(),"actual native current fog bytes"):return false
 var counts:=[0,0,0,0];var leak:=0
 for i:int in cur.size():
  if cur[i]>0:
   var c:Vector2i=g.map.decode(i);var k:int=g.riverwood_current_terrain_kind(0,c)
   if not v.visible_now(c) or k not in [1,2,3] or code[i]!=k or seen[i]==0:leak+=1
   else:counts[k]+=1
  elif seen[i]==0 and code[i] not in [0,255]:leak+=1
 if not ck(leak==0 and s.terrain_art_current.eligible and s.settlement_authority.eligible,"exact actual current art and no hidden leak "+label):return false
 for row:Dictionary in s.stock_art_current.rows:
  var p:Dictionary=g.stock[row.id]
  if not ck(p.left==row.left and row.cells.size()==g.map.stock_mask[p.pos].size() and row.cells.all(func(x):return g.riverwood_current_terrain_kind(0,Vector2i(x[0],x[1]))!=0),"actual full current finite timber mask"):return false
 var path:=shot_dir.path_join(label+"-packet.json");var f:=FileAccess.open(path,FileAccess.WRITE)
 if f==null:return ck(false,"actual packet write")
 f.store_string(JSON.stringify(s));f.close()
 facts[label]={"tick":g.ticks,"session":s.session,"input_allowed":s.input_allowed,"current_counts":counts,"packet_sha":FileAccess.get_sha256(path)}
 return true
# Broader true ordinary product flow. QA reads actual state to target the
# same current visible native controls, never directly orders a model/unit,
# creates a site, teleports a unit, edits bank/fog or injects a winner.
func raw_camera_to(b,world_point:Vector3,desired_size:float)->bool:
 var rr:Rect2=root.get_visible_rect()
 var zoom:float=clampf(desired_size/v.camera.size,.5,2.)
 if not is_equal_approx(zoom,1.):
  if not ck(wire(b,"camera",{"pan":[0.,0.],"zoom":zoom}).accepted,"native raw camera zoom"):return false
  await frames(4)
 for step:int in 8:
  var d:Vector2=v.camera.unproject_position(world_point)-rr.get_center()
  if d.length()<3.:return true
  var bounded:=Vector2(clampf(d.x,-rr.size.x*.72,rr.size.x*.72),clampf(d.y,-rr.size.y*.72,rr.size.y*.72))
  if not ck(wire(b,"camera",{"pan":xy(bounded),"zoom":1.}).accepted,"native raw camera pan"):return false
  await frames(4)
 return ck(v.camera.unproject_position(world_point).distance_to(rr.get_center())<5.,"actual raw camera centers genuine cell without transform mutation")
func raw_select_actor(b,id:int)->bool:
 var g=v.sim
 if not g.people.has(id) or g.people[id].hp<=0. or not v.units.has(id):return false
 if not await raw_camera_to(b,v.units[id].global_position,31.):return false
 var p:Vector2=v.camera.unproject_position(v.units[id].global_position+Vector3.UP*.52)
 if not b._world_point(v,p):return ck(false,"actual known owned actor not on unobstructed native camera target")
 var r:Dictionary=wire(b,"world_tap_px",{"at":xy(p)})
 await frames(4)
 return ck(r.accepted and v.picked_units()==[id],"actual raw selected own actor "+str(id))
func actual_command_token(b,action:String)->Dictionary:
 for i:int in 8:
  var rows:Array=b.snapshot().hud.commands
  var wanted:Array=rows.filter(func(c):return c.action==action and c.method=="command")
  if wanted.size()==1:return wanted[0]
  if wanted.size()>1:return {}
  var next:String="deck_open" if not v.compact_grid_want_open else "deck_next"
  var pr:Array=[]
  if v.compact_grid_want_open and v.deck_category!="build":
   pr=rows.filter(func(c):return c.action=="build" and c.method=="set_deck_category")
   if pr.size()==1:next="build"
  if pr.is_empty():pr=rows.filter(func(c):return c.action==next and c.method=="presentation_control")
  if pr.size()!=1:return {}
  var bank:Array=v.sim.bank(0).duplicate();var sites:int=v.sim.sites.size()
  if not ck(wire(b,"command",{"token":pr[0].token}).accepted and v.sim.bank(0)==bank and v.sim.sites.size()==sites,"actual raw unpaid presentation "+next):return {}
  await frames(6)
 return {}
func paid_barracks(b)->bool:
 var g=v.sim
 if not ck(g.bank(0)[1]>=70 and not actual_wood_deposits.is_empty() and actual_wood_deposits.all(func(x):return x.amount>0 and x.finite_source),"actual finite wood deposits fund normal barracks after house"):return false
 var worker:int=-1
 for id:int in g.players[0].worker_ids:
  if g.people[id].hp>0. and g.people[id].cargo==0 and g.people[id].mode!="build":
   worker=id;break
 if not ck(worker>=0,"actual owned available builder") or not await raw_select_actor(b,worker):return false
 var row:Dictionary=await actual_command_token(b,"barracks")
 var bank:Array=g.bank(0).duplicate();var count:int=g.sites.size()
 if not ck(not row.is_empty(),"actual enabled barracks native command"):return false
 if not ck(wire(b,"command",{"token":row.token}).accepted and v.pending=="barracks" and g.bank(0)==bank and g.sites.size()==count,"actual barracks arming no fee"):return false
 var candidates:Array=[Vector2i(62,-8)]
 for c:Vector2i in g.map.area(Vector2i(62,-8),12):
  if c not in candidates:candidates.append(c)
 for c:Vector2i in candidates:
  var mask:Array=g.site_footprint("barracks",c)
  if mask.is_empty() or not mask.all(func(q):return v.visible_now(q) and g._visible(0,q) and g._free(q)) or mask.any(func(q):return g.map.artery_cells.has(q)) or g.people.values().any(func(a):return a.hp>0. and a.pos in mask):continue
  if not await raw_camera_to(b,v.where(c),31.):return false
  var p:Vector2=v.camera.unproject_position(v.where(c))
  if not b._world_point(v,p):continue
  var rr:Dictionary=wire(b,"world_tap_px",{"at":xy(p)})
  if not rr.accepted:return ck(false,"actual barracks native world command unexpectedly refused")
  if g.sites.size()==count:
   if not ck(g.bank(0)==bank and v.pending=="barracks","ordinary rejected barracks placement no fee"):return false
   continue
  if not ck(g.sites.size()==count+1 and g.bank(0)==[bank[0],bank[1]-70,bank[2]] and g.sites[count].kind=="barracks" and g.sites[count].owner==0,"actual exact one paid 70W native barracks"):return false
  var start:int=g.ticks
  for i:int in 450:
   if g.sites[count].done:break
   v.advance_one()
  if not ck(g.sites[count].done and g.sites[count].hp>0.,"actual native ticks complete paid barracks"):return false
  facts["actual_paid_barracks"]={"site":count,"worker":worker,"cell":[c.x,c.y],"bank_before":bank,"fee":[0,70,0],"actual_order_tick":start,"actual_completed_tick":g.ticks}
  return true
 return ck(false,"no legal currently visible native barracks placement")
func actual_raw_scout_corridor(b)->bool:
 var g=v.sim;var p:Dictionary=g.players[0];var ids:Array=p.troop_ids.filter(func(id):return g.people[id].hp>0.).slice(0,2)
 var workers:Array=[]
 for j:int in 100:
  workers=p.worker_ids.filter(func(id):return g.people[id].hp>0. and g.people[id].mode!="build" and g.people[id].cargo==0)
  if workers.size()>=2:break
  v.advance_one()
 if not ck(ids.size()==2 and workers.size()>=2,"actual two living troops and two available scout workers"):return false
 ids.append(workers[0]);ids.append(workers[1])
 # These fixed contacts are the exact previous real R232 ordinary traversable
 # target cells, not a search of hidden data to guarantee route selection.
 var targets:Array[Vector2i]=[Vector2i(27,-8),Vector2i(26,-16),Vector2i(43,-7),Vector2i(55,-3)]
 var orders:Array=[];var issued:int=g.ticks
 for i:int in ids.size():
  var id:int=ids[i];var dst:Vector2i=targets[i]
  if not await raw_select_actor(b,id) or not await raw_camera_to(b,v.where(dst),31.):return false
  var pt:Vector2=v.camera.unproject_position(v.where(dst))
  if not ck(b._world_point(v,pt),"actual target inside native world input"):return false
  var before:Vector2i=g.people[id].pos
  var rr:Dictionary=wire(b,"world_tap_px",{"at":xy(pt)})
  if not ck(rr.accepted and g.people[id].pos==before,"actual ordinary raw move without teleport"):return false
  orders.append({"id":id,"contact":dst,"from":before})
 var arrived:=false
 for j:int in 900:
  if orders.all(func(e):return g.people[e.id].hp>0. and g.people[e.id].pos==e.contact):arrived=true;break
  v.advance_one()
 if not ck(arrived,"actual four own raw ordered scouts arrive through normal path and AI ticks"):return false
 v.refresh(0.)
 var midpoint:Vector3=v.where(p.keep).lerp(v.where(targets[0]),.5)
 if not await raw_camera_to(b,midpoint,35.):return false
 var rect:Rect2=root.get_visible_rect();var count:=0;var columns:=0;var visible_paid:=0
 for c:Vector2i in g.map.pond_cells:
  if g.riverwood_current_terrain_kind(0,c)==2 and rect.has_point(v.camera.unproject_position(v.where(c))):count+=1
 for q:int in range(28,67):
  if g.map.area(Vector2i(q,-5),3).any(func(c):return g._visible(0,c) and v.visible_now(c)):columns+=1
 for name_:String in ["actual_paid_house","actual_paid_barracks"]:
  var st:Dictionary=g.sites[facts[name_].site]
  if st.done and st.hp>0. and rect.has_point(v.camera.unproject_position(v.where(st.pos))) and g.site_footprint(st.kind,st.pos).all(func(c):return g._visible(0,c) and v.visible_now(c)):visible_paid+=1
 facts["actual_raw_scout_corridor"]={"actual_order_tick":issued,"actual_arrival_tick":g.ticks,"actual_camera_size":v.camera.size,"actual_current_water_on_camera":count,"actual_corridor_columns_current":columns,"actual_paid_sites_on_camera":visible_paid,"orders":orders.map(func(e):return {"id":e.id,"from":[e["from"].x,e["from"].y],"contact":[e.contact.x,e.contact.y]})}
 return ck(count>=25 and columns>=34 and visible_paid==2 and rect.has_point(v.camera.unproject_position(v.where(p.keep))),"actual current river and both paid village sites in same raw camera")
func finish():
 var f:=FileAccess.open(OS.get_environment("VC_OUT"),FileAccess.WRITE)
 if f!=null:f.store_string(JSON.stringify({"schema":"vc-r252b-actual-riverwood-native-raw-paid-village-corridor/1","stage":stage,"checks":checks,"failures":failures,"cold":cold,"width":width,"facts":facts,"trace":trace,"initial":initial,"final":hashes(),"native_only":true,"actual_product_menu":true,"actual_live_web_host":false,"public":false},"  ",true));f.close()
 else:quit(4);return
 print("R238_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"stage":stage}));quit(0 if failures.is_empty() else 1)
func run():
 if not OS.get_cmdline_user_args().is_empty() or width!=844 or DisplayServer.get_name()=="headless":quit(2);return
 root.size=Vector2i(844,390);shot_dir=OS.get_environment("VC_FRAME_DIR")
 await frames(3);initial=hashes()
 var profile:String=ProjectSettings.globalize_path("user://").simplify_path()
 if not ck(profile.begins_with(OS.get_environment("XDG_DATA_HOME").simplify_path()+"/") and shot_dir.is_absolute_path(),"actual isolated disposable prior R252 profile only"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 saved=Versions.slot(4,4).read_verified()
 if not ck(saved.ok and not saved.text.is_empty(),"actual genuine prior R252 v4 bytes in separate product profile"):finish();return
 var restored:Dictionary=RiverView.new().decode(saved.text)
 if not ck(restored.ok,"actual strict prior v4 decoder"):finish();return
 if not await choose(4):finish();return
 if not ck(v.sim.ticks==restored.model.ticks and v.sight_now==restored.current and v.sight_then==restored.explored and old_unchanged(),"actual exact raw loaded v4 fog/clock and all old siblings"):finish();return
 var existing:Array=v.sim.sites.filter(func(x):return x.owner==0 and x.kind=="housing" and x.done and x.hp>0.)
 if not ck(existing.size()==1,"actual previously paid owner house still complete"):finish();return
 var house:Dictionary=existing[0]
 facts["actual_paid_house"]={"site":v.sim.sites.find(house),"cell":[house.pos.x,house.pos.y],"fee":[0,45,0],"actual_prior_R252_paid_house_not_recreated":true}
 var start:int=v.sim.ticks
 facts["actual_seed_save_sha"]=saved.sha;facts["actual_seed_tick"]=start
 if not await raw("ResumeMatch"):finish();return
 if not ck(await wait_for(func():return v.sim.ticks>start,600),"actual resumed prior saved v4 native ticks progress"):finish();return
 v.set_process(false);v.refresh(0.)
 var b=Bridge.new(v,true);b.qa_riverwood_live=true;b.qa_r198_grand_slots=true
 if not ck(b.scope() and b.input_allowed(),"actual new native live v4 input") or not current_packet(b,"actual-riverwood-live-prior-paid-home"):b.dispose();finish();return
 if cold:
  var military:Array=v.sim.sites.filter(func(x):return x.owner==0 and x.kind=="barracks" and x.done and x.hp>0.)
  if not ck(military.size()==1 and hashes()==initial,"actual cold larger v4 both genuine paid sites complete, resume no rewrite"):b.dispose();finish();return
  facts["actual_cold_barracks"]={"site":v.sim.sites.find(military[0]),"cell":[military[0].pos.x,military[0].pos.y]}
  if not current_packet(b,"actual-riverwood-live-cold-corridor-resumed"):b.dispose();finish();return
  b.dispose()
 else:
  if not ck(start==139 and saved.sha=="a8237bbf4ab22828beee460e0198fbf4c30c4876a1144104c4b607115852ddf3" and house.pos==Vector2i(66,9),"actual immutable prior R252 568 house-paid slot used at true 844 viewport"):b.dispose();finish();return
  stage="actual_paid_barracks_raw"
  var g=v.sim
  var deposit:Callable=func(seat:int,w:int,k:int,amt:int,origin:int):
   if seat==0 and k==1 and amt>0:
    var job:int=g.people[w].job
    actual_wood_deposits.append({"worker":w,"amount":amt,"crop_origin":origin,"actual_gather_job":job,"tick":g.ticks,"finite_source":job>=0 and job<g.stock.size() and g.stock[job].kind==1 and not g.stock[job].has("woodlot_site")})
  g.resource_deposited.connect(deposit)
  for i:int in 250:
   if g.bank(0)[1]>=70 and not actual_wood_deposits.is_empty():break
   v.advance_one()
  if not await paid_barracks(b):g.resource_deposited.disconnect(deposit);b.dispose();finish();return
  g.resource_deposited.disconnect(deposit)
  facts["actual_wood_deposits"]=actual_wood_deposits
  v.refresh(0.)
  if not current_packet(b,"actual-riverwood-live-paid-village") or not await screenshot("actual-paid-village-live"):b.dispose();finish();return
  stage="actual_raw_scout_corridor"
  if not await actual_raw_scout_corridor(b):b.dispose();finish();return
  if not current_packet(b,"actual-riverwood-live-village-river-corridor") or not await screenshot("actual-village-river-corridor-live"):b.dispose();finish();return
  for j:int in 30:
   if v.bots.next_tick>v.sim.ticks and v.bots.committed.is_empty():break
   v.advance_one()
  if not ck(v.bots.next_tick>v.sim.ticks and v.bots.committed.is_empty(),"actual stable AI save boundary"):b.dispose();finish();return
  v.refresh(0.);b.dispose()
  if not await raw("PauseMatch") or not ck(v.match_paused and Versions.live_view(v),"actual stable paused v4 scope"):finish();return
  var old:=hashes()
  if not await raw("SavePocketMatch") or not await raw("CancelPocketConfirmation") or not ck(hashes()==old,"actual existing v4 save cancel unchanged bytes"):finish();return
  if not await raw("SavePocketMatch") or not await raw("ConfirmPocketAction") or not await wait_clear() or not ck(v.pocket_last_save.get("ok",false),"actual version4 larger village manual overwrite save"):finish();return
  if not ck(old_unchanged(),"all old three raw sibling bytes preserved"):finish();return
  var after:Dictionary=Versions.slot(4,4).read_verified()
  if not ck(after.ok and after.sha!=saved.sha and Versions.envelope_version(after.text)==4,"actual new v4 village save replaces only own slot"):finish();return
  facts["save_sha"]=after.sha;facts["save_tick"]=v.sim.ticks
 ck(old_unchanged(),"every pre-existing old sibling exact at terminal")
 stage="actual_terminal";finish()
