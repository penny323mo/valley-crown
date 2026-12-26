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
func select_worker(b)->int:
 var g=v.sim
 for id:int in g.players[0].worker_ids:
  if g.people[id].hp<=0. or not v.units.has(id):continue
  var p:Vector2=v.camera.unproject_position(v.units[id].global_position+Vector3.UP*.52)
  if not b._world_point(v,p):continue
  var r:Dictionary=wire(b,"world_tap_px",{"at":xy(p)})
  if r.accepted and v.picked_units()==[id]:return id
 return -1
# Combined actual native-only draw lease regression on the new version4.
# No simulated browser claim: this is the existing R236 exact native QA call,
# actual camera cull bits only, original native draw restored before screenshot.
func exact_draw_authority(b)->bool:
 var baseline:Dictionary=b.snapshot(true);var prior:int=v.camera.cull_mask;var sid:int=b.session()
 var bank:Array=v.sim.bank(0).duplicate();var tick:int=v.sim.ticks;var site_count:int=v.sim.sites.size();var sight:PackedByteArray=v.sight_now.duplicate()
 b.qa_r222_draw_budget=true
 var lease:Dictionary=b.qa_native_draw_reconcile("preload",0,0,100)
 if not ck(prior>0 and lease.suppressed and v.camera.cull_mask==0 and lease.saved_native_camera_mask==prior,"actual v4 native presentation-only preloading draw lease"):return false
 var hidden:Dictionary=b.snapshot(true)
 for field:String in ["lineage","tick","view","terrain","actors","sites","stocks","keeps","flags","settlement_authority","terrain_art_current","stock_art_current","riverwood_live"]:
  if not ck(baseline[field]==hidden[field],"actual v4 exact authority under draw suppression "+field):return false
 var presented:Dictionary=b.qa_native_draw_reconcile("presented",sid,1,200)
 if not ck(presented.suppressed and v.camera.cull_mask==0,"actual v4 native presented heartbeat"):return false
 var expired:Dictionary=b.qa_native_draw_reconcile("presented",sid,1,3201)
 if not ck(not expired.suppressed and v.camera.cull_mask==prior,"actual expired heartbeat restores exact v4 native mask"):return false
 var resumed:Dictionary=b.qa_native_draw_reconcile("presented",sid,2,3300)
 if not ck(resumed.suppressed and v.camera.cull_mask==0,"actual new heartbeat reholds native mask"):return false
 var fallback:Dictionary=b.qa_native_draw_reconcile("failed",sid,2,3400)
 if not ck(not fallback.suppressed and v.camera.cull_mask==prior and v.sim.bank(0)==bank and v.sim.ticks==tick and v.sim.sites.size()==site_count and v.sight_now==sight,"actual explicit fallback restores exact native draw and model"):return false
 b.qa_r222_draw_budget=false
 facts["actual_v4_native_draw_lease_QA"]={"actual_prior_mask":prior,"source_session":sid,"actual_heartbeat_expiration":true,"actual_native_restored":true,"actual_simulation_unchanged":true,"browser_presentation_verified":false}
 return true
func paid_house(b)->bool:
 var g=v.sim;var worker:int=select_worker(b)
 if not ck(worker>=0,"actual bridge raw own worker selected"):return false
 await frames(6)
 # Prior actual R198 proves initial deck may be collapsed; follow only
 # current native published presentation token, never force deck or page state.
 for i:int in 7:
  var rows:Array=b.snapshot().hud.commands
  if rows.any(func(c):return c.action=="grand_house" and c.method=="grand_slot"):break
  var action:String="deck_open" if not v.compact_grid_want_open else "deck_next"
  var pr:Array=rows.filter(func(c):return c.action==action and c.method=="presentation_control")
  if not ck(pr.size()==1,"actual current native "+action+" token"):return false
  var prior_bank:Array=g.bank(0).duplicate();var prior_sites:int=g.sites.size()
  if not ck(wire(b,"command",{"token":pr[0].token}).accepted and g.bank(0)==prior_bank and g.sites.size()==prior_sites,"actual unpaid native presentation "+action):return false
  await frames(6)
 var available:bool=await wait_for(func():return b.snapshot().hud.commands.any(func(c):return c.action=="grand_house" and c.method=="grand_slot"),120)
 if not ck(available,"actual native current enabled housing command"):return false
 var ar:Array=b.snapshot().hud.commands.filter(func(c):return c.action=="grand_house" and c.method=="grand_slot")
 var bank:Array=g.bank(0).duplicate();var count:int=g.sites.size()
 if not ck(ar.size()==1 and wire(b,"command",{"token":ar[0].token}).accepted and v.pending=="housing" and g.bank(0)==bank and g.sites.size()==count,"actual command arms with zero charge"):return false
 var centers:Array=[Vector2i(66,9)]
 for p:Vector2i in g.map.area(g.players[0].keep,17):
  if p not in centers:centers.append(p)
 for c:Vector2i in centers:
  var mask:Array=g.site_footprint("housing",c)
  if mask.is_empty() or not mask.all(func(q):return v.visible_now(q) and g._visible(0,q) and g._free(q)) or mask.any(func(q):return g.map.artery_cells.has(q)) or g.people.values().any(func(a):return a.hp>0. and a.pos in mask):continue
  var p:Vector2=v.camera.unproject_position(v.where(c))
  if not b._world_point(v,p):continue
  var rr:Dictionary=wire(b,"world_tap_px",{"at":xy(p)})
  if not rr.accepted:return ck(false,"actual world command unexpectedly refused")
  if g.sites.size()==count:
   if not ck(g.bank(0)==bank and v.pending=="housing","ordinary rejected placement no fee"):return false
   continue
  if not ck(g.sites.size()==count+1 and g.bank(0)==[bank[0],bank[1]-45,bank[2]] and g.sites[count].kind=="housing" and g.sites[count].owner==0,"actual exact one paid 45W native house"):return false
  for i:int in 350:
   if g.sites[count].done:break
   v.advance_one()
  if not ck(g.sites[count].done and g.sites[count].hp>0.,"actual native ticks complete paid house"):return false
  facts["actual_paid_house"]={"site":count,"worker":worker,"cell":[c.x,c.y],"bank_before":bank,"fee":[0,45,0],"actual_completed_tick":g.ticks}
  return true
 return ck(false,"no legal real housing placement")
func finish():
 var f:=FileAccess.open(OS.get_environment("VC_OUT"),FileAccess.WRITE)
 if f!=null:f.store_string(JSON.stringify({"schema":"vc-r238-on-r236-actual-riverwood-native-combined/1","stage":stage,"checks":checks,"failures":failures,"cold":cold,"width":width,"facts":facts,"trace":trace,"initial":initial,"final":hashes(),"native_only":true,"actual_product_menu":true,"actual_live_web_host":false,"public":false},"  ",true));f.close()
 else:quit(4);return
 print("R238_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"stage":stage}));quit(0 if failures.is_empty() else 1)
func run():
 if not OS.get_cmdline_user_args().is_empty() or width not in [568,844] or DisplayServer.get_name()=="headless":quit(2);return
 root.size=Vector2i(width,320 if width==568 else 390);shot_dir=OS.get_environment("VC_FRAME_DIR")
 await frames(3);initial=hashes()
 var profile:String=ProjectSettings.globalize_path("user://").simplify_path()
 if not ck(profile.begins_with(OS.get_environment("XDG_DATA_HOME").simplify_path()+"/") and shot_dir.is_absolute_path(),"actual isolated disposable profile only"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 for ver:int in [1,2,3]:
  var r:Dictionary=Versions.slot(ver,4).read_verified()
  if not ck(r.ok and not r.text.is_empty() and Versions.envelope_version(r.text)==ver,"genuine prior actual old sibling strict payload "+str(ver)):finish();return
 if not cold:
  for n:int in [2,6]:
   if not await raw("NewPockets"+str(n)):finish();return
   if not ck(not is_instance_valid(v.find_child("CrossroadsNewRiverwood",true,false)) and Versions.inventory(n).rows.size()==3,"old "+str(n)+" player option unchanged"):finish();return
   if not await raw("CrossroadsCancelPicker") or not await wait_for(func():return not is_instance_valid(v.pocket_picker)):finish();return
  if not ck(Versions.slot(4,4).read_slot().text.is_empty(),"fresh new distinct Riverwood slot"):finish();return
  if not await raw("NewPockets4") or not actual_picker_geometry(["CrossroadsNewStandard","CrossroadsNewTimber","CrossroadsNewRiverwood","CrossroadsCancelPicker"]):finish();return
  if not await screenshot("new-riverwood-picker"):finish();return
  if not await raw("CrossroadsNewRiverwood") or not await wait_clear() or not ck(version_live(4),"actual raw optional Riverwood product selection"):finish();return
  v.set_process(false);v.refresh(0.)
  var b=Bridge.new(v,true);b.qa_r198_grand_slots=true
  if not ck(not b.scope(),"default old bridge cannot expose new Riverwood"):b.dispose();finish();return
  b.qa_riverwood_live=true
  if not ck(b.scope() and b.input_allowed(),"explicit native QA new live bridge exact input authority") or not current_packet(b,"actual-riverwood-live-opening"):b.dispose();finish();return
  if not exact_draw_authority(b):b.dispose();finish();return
  stage="actual_paid_house_raw"
  if not await paid_house(b):b.dispose();finish();return
  for j:int in 30:
   if v.bots.next_tick>v.sim.ticks and v.bots.committed.is_empty():break
   v.advance_one()
  if not ck(v.bots.next_tick>v.sim.ticks and v.bots.committed.is_empty(),"actual stable AI save boundary"):b.dispose();finish();return
  v.refresh(0.)
  if not current_packet(b,"actual-riverwood-live-paid") or not await screenshot("actual-paid-live"):b.dispose();finish();return
  b.dispose()
  if not await raw("PauseMatch") or not ck(v.match_paused and Versions.live_view(v),"actual stable paused v4 scope"):finish();return
  var old:=hashes()
  if not await raw("SavePocketMatch") or not await raw("CancelPocketConfirmation") or not ck(hashes()==old,"actual save cancel unchanged bytes"):finish();return
  if not await raw("SavePocketMatch") or not await raw("ConfirmPocketAction") or not await wait_clear() or not ck(v.pocket_last_save.get("ok",false),"actual version4 manual save"):finish();return
  if not ck(old_unchanged(),"all old three raw sibling bytes preserved"):finish();return
  saved=Versions.slot(4,4).read_verified()
  if not ck(saved.ok and not saved.text.is_empty() and Versions.envelope_version(saved.text)==4,"actual typed new raw save strict"):finish();return
  for ver:int in [1,2,3]:
   if not ck(not Versions.view(ver).decode(saved.text).ok and not RiverView.new().decode(Versions.slot(ver,4).read_slot().text).ok,"strict old/new view mutual rejection "+str(ver)):finish();return
  facts["save_sha"]=saved.sha;facts["save_tick"]=v.sim.ticks
  if not await title_return() or not await choose(4):finish();return
  if not ck(v.sim.ticks==facts.save_tick and Versions.slot(4,4).read_verified().sha==saved.sha and old_unchanged(),"actual warm strict exact continue old siblings preserved"):finish();return
 else:
  saved=Versions.slot(4,4).read_verified()
  if not ck(saved.ok and not saved.text.is_empty(),"actual genuine warm version4 bytes in cold profile"):finish();return
  if not await choose(2):finish();return
  if not ck(old_unchanged(),"actual cold old standard still reads exact bytes"):finish();return
  if not await title_return() or not await choose(4):finish();return
  var restored:Dictionary=RiverView.new().decode(saved.text)
  if not ck(restored.ok and v.sim.ticks==restored.model.ticks and v.sight_now==restored.current and v.sight_then==restored.explored,"actual cold new typed view fog/clock exact"):finish();return
  facts["cold_save_sha"]=saved.sha;facts["cold_tick"]=v.sim.ticks
  var start:int=v.sim.ticks
  if not await raw("ResumeMatch"):finish();return
  if not ck(await wait_for(func():return v.sim.ticks>start,600),"actual ordinary cold resume ticks progress"):finish();return
  v.set_process(false);v.refresh(0.)
  var b=Bridge.new(v,true);b.qa_riverwood_live=true;b.qa_r198_grand_slots=true
  if not current_packet(b,"actual-riverwood-cold-resumed"):b.dispose();finish();return
  b.dispose()
  if not ck(hashes()==initial,"cold resume without save rewrites nothing"):finish();return
 ck(old_unchanged(),"every pre-existing old sibling exact at terminal")
 stage="actual_terminal";finish()
