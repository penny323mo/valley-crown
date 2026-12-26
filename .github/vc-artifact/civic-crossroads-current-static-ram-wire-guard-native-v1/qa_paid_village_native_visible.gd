extends SceneTree
## Run against isolated actual R164 product checkout plus R180 files, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Controller=preload("res://frontier_paid_village_opening.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
var failures:Array=[]
var checks:=0
var h
var v
var lineage:int=0
var actual_stock_rows:int=0
var paid_facts:Dictionary={}
var market_facts:Dictionary={}
var advanced_facts:Dictionary={}
var native_role_geometry:Array=[]
var actual_armour_stage:Dictionary={}
var opening_latch:Dictionary={}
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
 var data={"checks":checks,"failures":failures,"lineage":lineage,"actual_stock_rows":actual_stock_rows,"native_only":true,"webgpu_rendered":false,"paid_facts":paid_facts,"market_facts":market_facts,"advanced_facts":advanced_facts,"native_role_geometry":native_role_geometry,"actual_armour_stage":actual_armour_stage,"opening_latch":opening_latch,"actual_product_scenario":false}
 var dest:=FileAccess.open(OS.get_environment("VC_R185_RECEIPT"),FileAccess.WRITE)
 if dest!=null:
  dest.store_string(JSON.stringify(data));dest.close()
 else:failures.append("actual receipt write failed")
 print("R185_NATIVE_RESULT ",JSON.stringify(data))
 quit(0 if failures.is_empty() else 1)
func request(b,typ:String,id:int,extra:Dictionary={})->Dictionary:
 var q={"schema":Bridge.PROTOCOL,"type":typ,"session":b.session(),"request_id":id}
 q.merge(extra,true)
 return b.dispatch(JSON.stringify(q))
func token(s:Dictionary,action:String)->String:
 for c:Dictionary in s.hud.lifecycle_commands:
  if c.action==action:return c.token
 return ""
func life(b,action:String,id:int)->Dictionary:
 var snap:Dictionary=b.snapshot();var t:=token(snap,action)
 if not ck(not t.is_empty(),"actual currently visible lifecycle "+action):return {}
 var r:Dictionary=request(b,"lifecycle",id,{"token":t})
 ck(r.accepted,"actual native button callback "+action)
 return r
func capture_paid_armour_stage(g,ids:Array)->bool:
 # Exact current paid actor from ordinary native production, before the
 # independent farm/guild/crew continuation. No model advancement.
 var current_tick:int=g.ticks
 var id:int=ids[0]
 var a:Dictionary=g.people[id]
 v.refresh(0.);await frames(8);v.refresh(0.)
 if not ck(g.ticks==current_tick and v.units.has(id) and v.visible_now(a.pos) and g._visible(0,a.pos),"actual post-paid own armour native model current"):return false
 var n:Node3D=v.units[id]
 var triangles:int=0
 var skins:int=0
 for child:Node in n.find_children("*","MeshInstance3D",true,false):
  var mi:MeshInstance3D=child
  if mi.mesh==null or mi.mesh is TorusMesh:continue
  if mi.skin!=null:skins+=1
  for q:int in mi.mesh.get_surface_count():
   var ar:Array=mi.mesh.surface_get_arrays(q)
   var ix=ar[Mesh.ARRAY_INDEX]
   triangles+=int(ix.size()/3) if ix is PackedInt32Array and not ix.is_empty() else int(ar[Mesh.ARRAY_VERTEX].size()/3)
 var rig:AnimationPlayer=n.get_meta("rig_anim",null)
 var clips:Array=Array(rig.get_animation_list()) if is_instance_valid(rig) else []
 if not ck(n.get_meta("donor_polearm",false) and triangles==6199 and skins>0 and "Idle" in clips and "Walk" in clips and "Attack" in clips,"actual native paid licensed armour mesh/skin/source clips"):return false
 var b=Bridge.new(v,true)
 b.qa_r190_count_art=true;b.qa_r216_nonwood_art=true
 var initial:Dictionary=b.snapshot()
 await RenderingServer.frame_post_draw
 var pkt:Dictionary=b.snapshot()
 var img:Image=root.get_texture().get_image()
 var rows:Array=pkt.actors.filter(func(x):return x.id==id and x.kind=="armour" and x.seat==0 and x.hp==145.)
 var same:bool=pkt.tick==current_tick and initial.session==pkt.session and initial.view==pkt.view and initial.terrain==pkt.terrain and initial.sites==pkt.sites and initial.stocks==pkt.stocks and initial.keeps==pkt.keeps and initial.flags==pkt.flags
 var ia:Array=initial.actors.duplicate(true);var ib:Array=pkt.actors.duplicate(true)
 for x:Dictionary in ia:x.erase("visual")
 for x:Dictionary in ib:x.erase("visual")
 if not ck(same and ia==ib and rows.size()==1 and img!=null and img.get_size()==Vector2i(844,390),"actual armour exact current native rendered authority and packet"):b.dispose();return false
 var pkt_path:String=OS.get_environment("VC_ADV_ARMOUR_PACKET")
 var img_path:String=OS.get_environment("VC_ADV_ARMOUR_PNG")
 var receipt_path:String=OS.get_environment("VC_ADV_ARMOUR_RECEIPT")
 var f:=FileAccess.open(pkt_path,FileAccess.WRITE)
 if not ck(f!=null,"actual armour stage native packet writable"):b.dispose();return false
 var payload:String=JSON.stringify(pkt);f.store_string(payload);f.close()
 if not ck(FileAccess.get_sha256(pkt_path)==payload.sha256_text() and img.save_png(img_path)==OK,"actual armour packet/original PNG saved"):b.dispose();return false
 actual_armour_stage={"schema":"vc-actual-paid-armour-native-stage/1","tick":current_tick,"actor":rows[0],"actor_ids":ids,"actual_source_native_donor":true,"triangles":triangles,"skins":skins,"source_clips":clips,"packet_sha256":FileAccess.get_sha256(pkt_path),"original_png_sha256":FileAccess.get_sha256(img_path),"actual_native_current":true,"actual_paid_ordinary_model":true,"raw_browser_play":false,"public":false}
 var r:=FileAccess.open(receipt_path,FileAccess.WRITE)
 if not ck(r!=null,"actual independent armour receipt writable"):b.dispose();return false
 r.store_string(JSON.stringify(actual_armour_stage));r.close();b.dispose()
 return true
func run():
 lineage=int(OS.get_environment("VC_R185_LINEAGE"))
 if lineage not in [2,3] or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:=files()
 var profile:String=ProjectSettings.globalize_path("user://").simplify_path()
 var data_home:String=OS.get_environment("XDG_DATA_HOME").simplify_path()
 if not ck(not data_home.is_empty() and profile.begins_with(data_home+"/") and DirAccess.open("user://")!=null and initial.is_empty(),"fresh readable isolated saves under dedicated XDG"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 var title_bridge=Bridge.new(v,true)
 ck(not title_bridge.snapshot().active,"title scope denied")
 title_bridge.dispose()
 if not await raw("NewPockets4"):finish();return
 var mode:String="CrossroadsNewTimber" if lineage==3 else "CrossroadsNewStandard"
 # Raw final variant tap, no extra four settling frames. The actual
 # product explicitly owns an opening-frame latch with processing off.
 if not await raw(mode,false):finish();return
 var caught:=false
 for i:int in 1200:
  if v.opening_frame_pending:
   caught=true;break
  if ready():break
  await process_frame
 opening_latch={"caught_actual_opening_pending":caught,"tick_at_latch":int(v.sim.ticks) if not v.title_active else -1,"view_processing_at_latch":v.is_processing(),"scene_paused_before":paused}
 if not ck(caught and not v.title_active and v.sim.ticks==0 and not v.is_processing() and not paused,"actual opening-frame latch before first model tick"):finish();return
 # Pause scene processing, not simulation state; the product's two-frame
 # projection coroutine still finishes on process_frame signals. Never
 # change tick/clock/model or call private start/advance to manufacture.
 paused=true
 var settled:bool=await wait_for(ready)
 opening_latch["settled_while_paused"]=settled;opening_latch["tick_after_settle"]=v.sim.ticks;opening_latch["view_processing_after_settle"]=v.is_processing()
 v.set_process(false);paused=false
 if not ck(settled and v.sim.ticks==0 and not v.is_processing(),"genuine ordinary opening settled, no model tick started"):finish();return
 v.refresh(0.)
 var g=v.sim
 if not ck(Versions.version(v.bots)==lineage and Versions.controller(g,v.bots),"exact live model + AI lineage"):finish();return
 ck(v._web_render_bridge==null,"default native presentation no Web host")
 if not ck(g.ticks==0 and g.sites.is_empty(),"pristine same exact ordinary actual Timber product opening"):finish();return
 # Real before screenshot (tick0), then actual controlled paid prelude.
 await RenderingServer.frame_post_draw
 var initial_img:Image=root.get_texture().get_image()
 if not ck(initial_img!=null and initial_img.get_size()==Vector2i(844,390) and initial_img.save_png(OS.get_environment("VC_R210_PRELUDE_PNG"))==OK,"actual native before paid prelude screenshot"):finish();return
 var prelude_controller:=Controller.new(g)
 var paid_ok:=prelude_controller.run()
 paid_facts={"orders":prelude_controller.orders,"completion":prelude_controller.completion,"deposits":prelude_controller.used_stock_deposit,"failure":prelude_controller.failures,"ticks":g.ticks,"bank":g.bank(0),"centers":prelude_controller.centers,"actual_no_AI_before_opening":true}
 if not ck(paid_ok and g.ticks==350 and g.sites.size()==8 and g.bank(0)==[219,115,64] and prelude_controller.failures.is_empty(),"actual paid four-seat opening exact qualified tick350, real8 sites and earned bank"):finish();return
 var known:Array=[[219,115,64],[104,120,40]]
 for p:Dictionary in g.players:
  var seat:int=p.seat
  ck(p.bank==known[0] and p.deposited==known[1] and p.worker_ids.size()==7 and p.troop_ids.size()==2,"actual equal paid opening per-seat bank/deposit and original roster")
 for id:int in g.sites.size():
  var site:Dictionary=g.sites[id]
  ck(site.done and site.hp==(180.0 if site.kind=="housing" else 220.0) and g.site_footprint(site.kind,site.pos).all(func(c):return g.blockers.has(c)),"real completed paid site and authoritative blocker cells")
 var market_ok:bool=prelude_controller.run_market_after_paid()
 market_facts={"age_orders":prelude_controller.age_orders,"orders":prelude_controller.orders.filter(func(o):return o.kind=="market"),"completion":prelude_controller.completion,"deposits":prelude_controller.used_stock_deposit,"final_accounting":prelude_controller.market_final_accounting,"failure":prelude_controller.failures,"ticks":g.ticks,"actual_no_AI_before_opening":true}
 if not ck(market_ok and g.sites.size()==12 and prelude_controller.failures.is_empty() and prelude_controller.age_orders.size()==4 and prelude_controller.market_final_accounting.size()==4,"genuine ordinary paid market and AgeII four-seat completion"):finish();return
 for p:Dictionary in g.players:ck(p.age==2 and g.market_count(p.seat)==1,"actual one legal completed market after earned AgeII")
 for id:int in range(8,12):
  var site:Dictionary=g.sites[id]
  ck(site.kind=="market" and site.owner==id-8 and site.done and site.hp==185.0 and g.site_footprint(site.kind,site.pos).size()==21 and g.site_footprint(site.kind,site.pos).all(func(c):return g.blockers.has(c)),"actual paid market exact full occupied blockers")
 var armour_ok:bool=prelude_controller.run_advanced_armour_after_market()
 if not ck(armour_ok and prelude_controller.advanced_units.get("armour",[]).size()==4 and g.ticks==866,"actual exact ordinary paid four armour completed at866"):finish();return
 if not await capture_paid_armour_stage(g,prelude_controller.advanced_units["armour"]):finish();return
 var advanced_ok:bool=prelude_controller.run_advanced_roles_after_armour()
 advanced_facts={"actual_ordinary_model_controlled":true,"not_raw_browser_play":true,"orders":prelude_controller.advanced_orders,"units":prelude_controller.advanced_units,"crops":prelude_controller.advanced_crops,"deposits":prelude_controller.advanced_deposits,"movement":prelude_controller.advanced_movement,"final_accounting":prelude_controller.advanced_final_accounting,"failure":prelude_controller.failures,"ticks":g.ticks,"actual_terminal_state":prelude_controller.advanced_state()}
 if not ck(advanced_ok and g.sites.size()==20 and prelude_controller.failures.is_empty() and prelude_controller.advanced_units.get("armour",[]).size()==4 and prelude_controller.advanced_units.get("siege_crew",[]).size()==4 and prelude_controller.advanced_movement.size()==8,"actual paid armour and siege role training, real farm harvest/guild and ordinary move completed"):finish();return
 for p:Dictionary in g.players:ck(p.age==3 and p.crop_delivered>=24 and p.troop_ids.size()==4,"actual native paid roster, actual crop and AgeIII")
 var actual_tick:int=g.ticks
 prelude_controller=null
 # Actual normal view refresh derives current real site nodes and fog.
 # Advance no model tick after the completed prelude, wait draw frame.
 v.refresh(0.);await frames(8);v.refresh(0.)
 if not ck(g.ticks==actual_tick and v.facilities.has(0) and v.facilities.has(4) and v.facilities.has(8),"actual native materialized own paid housing and barracks at unchanged tick"):finish();return
 for kind:String in ["armour","siege_crew"]:
  var id:int=advanced_facts.units[kind][0]
  var actor:Dictionary=g.people[id]
  if not ck(v.units.has(id) and v.visible_now(actor.pos) and g._visible(0,actor.pos),"actual own trained role currently materialized and visible "+kind):finish();return
  var node:Node3D=v.units[id]
  var tris:int=0
  var skins:int=0
  var meshes:int=0
  for m:Node in node.find_children("*","MeshInstance3D",true,false):
   var mi:MeshInstance3D=m
   if mi.mesh==null or mi.mesh is TorusMesh:continue
   meshes+=1
   if mi.skin!=null:skins+=1
   for q:int in mi.mesh.get_surface_count():
    var a:Array=mi.mesh.surface_get_arrays(q)
    var ix=a[Mesh.ARRAY_INDEX]
    tris+=int(ix.size()/3) if ix is PackedInt32Array and not ix.is_empty() else int(a[Mesh.ARRAY_VERTEX].size()/3)
  var rig:AnimationPlayer=null
  if node.has_meta("rig_anim"):rig=node.get_meta("rig_anim") as AnimationPlayer
  var clips:Array=[]
  if is_instance_valid(rig):clips=Array(rig.get_animation_list())
  var actual_native_origin:bool=node.get_meta("donor_polearm",false) if kind=="armour" else node.name=="LicensedCastleSiegeGameArt"
  native_role_geometry.append({"id":id,"kind":kind,"source_native_role":actual_native_origin,"triangles":tris,"meshes":meshes,"skins":skins,"clips":clips,"actual_cell":[actor.pos.x,actor.pos.y]})
  if not ck(actual_native_origin and ((tris==6199 and skins>0 and "Idle" in clips and "Walk" in clips and "Attack" in clips) if kind=="armour" else (tris==7304 and skins==0 and clips.is_empty())),"actual native role asset geometry/real animation source "+kind):finish();return
 var b=Bridge.new(v,true)
 var base:Dictionary=b.snapshot()
 for kind:String in ["armour","siege_crew"]:
  var id:int=advanced_facts.units[kind][0]
  var rows:Array=base.actors.filter(func(a):return a.id==id and a.kind==kind and a.seat==0)
  if not ck(rows.size()==1 and rows[0].hp==g.people[id].hp and (not rows[0].has("visual") if kind=="siege_crew" else rows[0].get("visual",{}).get("clip","") in ["Idle","Walk","Run","Attack"]),"exact native bridge own paid advanced role and intentional static/animated wire "+kind):b.dispose();finish();return
 b.qa_r186_art=true
 var prior_art:Dictionary=b.snapshot()
 b.qa_r186_art=false
 b.qa_r188_stock_art=true
 var art:Dictionary=b.snapshot()
 var prior_common:Dictionary=prior_art.duplicate(true);var current_common:Dictionary=art.duplicate(true)
 prior_common.erase("sequence");current_common.erase("sequence");current_common.erase("stock_art_current")
 ck(prior_common==current_common,"exact old R186 profile unchanged by stock-only opt-in")
 # Explicit count+nonwood actual current wire on R220. Never paste a
 # prior benchmark native packet into the paid market view.
 b.qa_r188_stock_art=false
 b.qa_r190_count_art=true
 var count_art:Dictionary=b.snapshot()
 b.qa_r216_nonwood_art=true
 art=b.snapshot()
 var count_common:Dictionary=count_art.duplicate(true);var nonwood_common:Dictionary=art.duplicate(true)
 count_common.erase("sequence");nonwood_common.erase("sequence");nonwood_common.erase("nonwood_stock_art_current")
 ck(count_common==nonwood_common and art.get("nonwood_stock_art_current",{}).get("schema","")=="vc-r210-current-nonwood-stock-art/1","actual explicit same-authority nonwood wire on paid market snapshot")
 var settlement:Dictionary=art.get("settlement_authority",{})
 var crop:Dictionary=art.get("terrain_art_current",{})
 var old:Dictionary=base.duplicate(true);var now:Dictionary=art.duplicate(true)
 old.erase("sequence");now.erase("sequence");now.erase("settlement_authority");now.erase("terrain_art_current");now.erase("stock_art_current");now.erase("nonwood_stock_art_current")
 ck(old==now,"same exact actual authority and pose with art opt-in")
 ck(settlement.get("eligible",false) and crop.get("eligible",false),"actual settlement and terrain eligible: "+str(crop.get("reason","")))
 if not failures.is_empty():finish();return
 var own_keep:=false;var own_house:=false;var own_barracks:=false;var own_market:=false
 for row:Dictionary in settlement.rows:
  var cs:Array=g.civic_keep_footprint(row.id) if row.kind=="town_center" else g.site_footprint(row.kind,g.sites[row.id].pos)
  ck(cs.size()==row.cells.size(),"actual occupied count")
  for q:Array in row.cells:
   var c:=Vector2i(q[0],q[1]);ck(c in cs and v.visible_now(c) and g._visible(v.seat,c),"actual occupied current cell")
  if row.key=="keep:0":own_keep=true
  if row.key=="site:0" and row.kind=="housing":own_house=true
  if row.key=="site:4" and row.kind=="barracks":own_barracks=true
  if row.key=="site:8" and row.kind=="market" and row.cells.size()==21:own_market=true
 ck(own_keep and own_house and own_barracks and own_market,"actual own keep and both complete paid physical sites fully current") 
 var stock_art:Dictionary=art.get("stock_art_current",{})
 ck(stock_art.get("schema","")=="vc-r188-current-stock-art/1" and stock_art.get("rows",[]) is Array,"actual stock mask schema")
 var seen_stock:Dictionary={}
 for row:Dictionary in stock_art.get("rows",[]):
  var native:Dictionary={}
  for old_row:Dictionary in art.stocks:
   if int(old_row.id)==int(row.id):native=old_row;break
  ck(not native.is_empty() and not seen_stock.has(row.id) and row.kind==1 and row.left>0 and row.owner==native.get("owner",-999) and row.left==native.get("left",-1) and row.cell==native.get("cell",[]) and row.world==native.get("world",[]),"actual positive current native wood identity")
  seen_stock[row.id]=true
  var c:=Vector2i(row.cell[0],row.cell[1])
  var mask:Array=g.map.stock_mask.get(c,[])
  var cell_seen:Dictionary={}
  ck(mask.size()==25 and row.cells.size()==25,"actual physical 25-cell wood mask")
  for xy:Array in row.cells:
   var p:=Vector2i(xy[0],xy[1])
   ck(p in mask and not cell_seen.has(p) and v.visible_now(p) and g._visible(v.seat,p),"native positive stock occupied cell actual current")
   cell_seen[p]=true
  ck(c in cell_seen,"actual stock anchor in mask")
 actual_stock_rows=seen_stock.size()
 ck(actual_stock_rows>0,"actual current positive timber masks after earned deposits")

 var w:int=crop.size[0];var hh:int=crop.size[1]
 var a:=Marshalls.base64_to_raw(crop.authority_b64);var d:=Marshalls.base64_to_raw(crop.design_b64);var r:=Marshalls.base64_to_raw(crop.road_b64);var p:=Marshalls.base64_to_raw(crop.court_b64)
 ck(w*hh*80<=1000000 and a.size()==w*hh*4 and d.size()==a.size() and r.size()==w*hh*36 and p.size()==r.size(),"exact bounded actual crop bytes")
 var current_count:=0;var reserved_count:=0;var paid_count:=0;var gate_count:=0;var exact:=true;var noncurrent:=0
 for z:int in hh:
  for x:int in w:
   var c:=Vector2i(crop.origin[0]+x,crop.origin[1]+z);var k:int=(z*w+x)*4
   var visible:bool=v.visible_now(c) and g._visible(v.seat,c)
   exact=exact and (a[k]==255)==visible
   if visible:current_count+=1
   else:
    noncurrent+=1
    for j:int in 4:exact=exact and a[k+j]==0 and d[k+j]==0
   if a[k+1]==255:reserved_count+=1;exact=exact and g.map.artery_cells.has(c)
   if a[k+2]==255:paid_count+=1
   if a[k+3]==255:gate_count+=1
   for dz:int in 3:
    for dx:int in 3:
     var i:int=((z*3+dz)*w*3+x*3+dx)*4
     if a[k+1]==0:
      for j:int in 4:exact=exact and r[i+j]==0
     if a[k+2]==0:exact=exact and p[i]==0 and p[i+1]==0
     if a[k+3]==0:exact=exact and p[i+2]==0 and p[i+3]==0
 ck(exact and noncurrent>0 and current_count==crop.current_count and reserved_count==crop.reserved_count and paid_count==crop.paid_count and gate_count==crop.gate_count,"current/unknown actual atlas authority and zero detail exact")
 print("R186_ART_ACTUAL ",JSON.stringify({"rows":settlement.rows,"crop":crop.size,"current":current_count,"noncurrent":noncurrent,"reserved":reserved_count,"paid":paid_count,"gate":gate_count,"packet_bytes":JSON.stringify(art).to_utf8_buffer().size()}))
 ck(JSON.stringify(art).to_utf8_buffer().size()<2000000,"actual bounded bridge packet")
 ck(files()==initial,"fresh no old or new save writes")
 if not failures.is_empty():b.dispose();finish();return
 # Independently actual current native draw, frozen simulation tick only.
 # Wait for renderer completion without advancing the model. Capture fresh
 # actual bridge packet at that real render frame, including current rig pose.
 await RenderingServer.frame_post_draw
 var drawn:Dictionary=b.snapshot()
 var same_authority:bool=drawn.tick==art.tick and drawn.session==art.session and drawn.view==art.view and drawn.terrain==art.terrain and drawn.hud==art.hud and drawn.sites==art.sites and drawn.stocks==art.stocks and drawn.keeps==art.keeps and drawn.flags==art.flags and drawn.settlement_authority==art.settlement_authority and drawn.terrain_art_current==art.terrain_art_current and drawn.stock_art_current==art.stock_art_current and drawn.nonwood_stock_art_current==art.nonwood_stock_art_current
 var a0:Array=art.actors.duplicate(true);var a1:Array=drawn.actors.duplicate(true)
 for row:Dictionary in a0:row.erase("visual")
 for row:Dictionary in a1:row.erase("visual")
 ck(same_authority and a0==a1,"actual same frozen tick/camera/model/fog/terrain art after real native frame")
 var img:Image=root.get_texture().get_image()
 ck(img!=null and img.get_size()==Vector2i(844,390),"actual native rendered viewport 844x390 (no resize)")
 if not failures.is_empty():b.dispose();finish();return
 var snap_path:String=OS.get_environment("VC_R191_ACTUAL_SNAPSHOT")
 var img_path:String=OS.get_environment("VC_R191_ACTUAL_NATIVE_PNG")
 var packet:String=JSON.stringify(drawn)
 var f:=FileAccess.open(snap_path,FileAccess.WRITE)
 if not ck(f!=null and packet.to_utf8_buffer().size()<2000000,"actual bounded bridge packet capture writable"):b.dispose();finish();return
 f.store_string(packet);f.close()
 ck(FileAccess.get_sha256(snap_path)==packet.sha256_text(),"actual exact native packet SHA")
 ck(img.save_png(img_path)==OK and FileAccess.file_exists(img_path),"actual native same-state PNG saved unchanged")
 ck(files()==initial,"actual screenshot/packet external to isolated save directory")
 print("R191_NATIVE_SNAPSHOT_ACTUAL ",JSON.stringify({"session":drawn.session,"sequence":drawn.sequence,"tick":drawn.tick,"packet_sha256":FileAccess.get_sha256(snap_path),"packet_bytes":packet.to_utf8_buffer().size(),"native_png_sha256":FileAccess.get_sha256(img_path),"native_actual":true,"live_browser":false}))
 b.dispose();finish()
