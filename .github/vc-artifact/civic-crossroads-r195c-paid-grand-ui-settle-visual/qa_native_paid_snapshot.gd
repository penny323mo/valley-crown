extends SceneTree
## Run against isolated actual R164 product checkout plus R180 files, no game args.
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
var paid_result:Dictionary={}
var paid_house:Dictionary={}
var paid_trace:Array=[]
var paid_failures:Array=[]
var capture_rows:Array=[]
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
 var data={"checks":checks,"failures":failures,"lineage":lineage,"native_only":true,"webgpu_rendered":false,"paid_result":paid_result,"paid_house":paid_house,"paid_trace":paid_trace,"paid_failures":paid_failures,"capture_rows":capture_rows,"actual_full_paid_settlement":paid_result.get("actual_paid_and_done",false)}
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
 if not await raw(mode) or not ck(await wait_for(ready),"fresh ordinary map ready"):finish();return
 v.set_process(false);v.refresh(0.)
 var g=v.sim
 if not ck(Versions.version(v.bots)==lineage and Versions.controller(g,v.bots),"exact live model + AI lineage"):finish();return
 ck(v._web_render_bridge==null,"default native presentation no Web host")
 var b=Bridge.new(v,true)
 var helper_script:=load(OS.get_environment("VC_R195_PAID_HELPER")) as GDScript
 if not ck(helper_script!=null and helper_script.can_instantiate(),"actual paid raw fixture helper compiled"):b.dispose();finish();return
 var q=helper_script.new(v,b)
 paid_house=await q.run_house()
 paid_trace=q.trace.duplicate(true);paid_failures=q.failures.duplicate(true)
 if not ck(not paid_house.is_empty() and paid_house.get("actual_paid_and_done",false),"actual completed paid housing raw trace"):b.dispose();finish();return
 if not await capture_phase(b,g,initial,"house"):b.dispose();finish();return
 b.qa_r186_art=false
 paid_result=await q.run_after_house(paid_house)
 paid_trace=q.trace.duplicate(true);paid_failures=q.failures.duplicate(true)
 print("R195_PAID_RAW_RESULT ",JSON.stringify({"paid_house":paid_house,"paid_result":paid_result,"paid_failures":paid_failures,"paid_trace":paid_trace}))
 if not ck(files()==initial,"native paid trace did not save"):b.dispose();finish();return
 if not await capture_phase(b,g,initial,"final"):b.dispose();finish();return
 b.dispose();finish()
func capture_phase(b,g,initial:Dictionary,phase:String)->bool:
 b.qa_r186_art=false
 var base:Dictionary=b.snapshot()
 b.qa_r186_art=true
 var art:Dictionary=b.snapshot()
 var settlement:Dictionary=art.get("settlement_authority",{})
 var crop:Dictionary=art.get("terrain_art_current",{})
 var old:Dictionary=base.duplicate(true);var now:Dictionary=art.duplicate(true)
 old.erase("sequence");now.erase("sequence");now.erase("settlement_authority");now.erase("terrain_art_current")
 ck(old==now,"same exact actual authority and pose with art opt-in")
 ck(settlement.get("eligible",false) and crop.get("eligible",false),"actual settlement and terrain eligible: "+str(crop.get("reason","")))
 if not failures.is_empty():return false
 var own_keep:=false
 for row:Dictionary in settlement.rows:
  var cs:Array=g.civic_keep_footprint(row.id) if row.kind=="town_center" else g.site_footprint(row.kind,g.sites[row.id].pos)
  ck(cs.size()==row.cells.size(),"actual occupied count")
  for q:Array in row.cells:
   var c:=Vector2i(q[0],q[1]);ck(c in cs and v.visible_now(c) and g._visible(v.seat,c),"actual occupied current cell")
  if row.key=="keep:0":own_keep=true
 ck(own_keep,"actual own keep full physical footprint admitted")
 ck(settlement.rows.any(func(row):return row.kind=="housing" and row.id==paid_house.id),"actual paid own housing full current mesh admitted")
 if phase=="final" and paid_result.get("actual_paid_and_done",false):
  ck(settlement.rows.any(func(row):return row.kind=="market" and row.id==paid_result.market.id),"actual paid own market full current mesh admitted")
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
 if not failures.is_empty():return false
 # Independently actual current native draw, frozen simulation tick only.
 # Wait for renderer completion without advancing the model. Capture fresh
 # actual bridge packet at that real render frame, including current rig pose.
 await RenderingServer.frame_post_draw
 var drawn:Dictionary=b.snapshot()
 var same_authority:bool=drawn.tick==art.tick and drawn.session==art.session and drawn.view==art.view and drawn.terrain==art.terrain and drawn.hud==art.hud and drawn.sites==art.sites and drawn.stocks==art.stocks and drawn.keeps==art.keeps and drawn.flags==art.flags and drawn.settlement_authority==art.settlement_authority and drawn.terrain_art_current==art.terrain_art_current
 var a0:Array=art.actors.duplicate(true);var a1:Array=drawn.actors.duplicate(true)
 for row:Dictionary in a0:row.erase("visual")
 for row:Dictionary in a1:row.erase("visual")
 ck(same_authority and a0==a1,"actual same frozen tick/camera/model/fog/terrain art after real native frame")
 var img:Image=root.get_texture().get_image()
 ck(img!=null and img.get_size()==Vector2i(844,390),"actual native rendered viewport 844x390 (no resize)")
 if not failures.is_empty():return false
 var dest_dir:String=OS.get_environment("VC_R195_PHASE_DIR")+"/"+phase
 var snap_path:String=dest_dir+"/actual-native-packet.json"
 var img_path:String=dest_dir+"/actual-native-same-state.png"
 if not ck(DirAccess.dir_exists_absolute(dest_dir),"actual isolated phase output directory"):return false
 var packet:String=JSON.stringify(drawn)
 var f:=FileAccess.open(snap_path,FileAccess.WRITE)
 if not ck(f!=null and packet.to_utf8_buffer().size()<2000000,"actual bounded bridge packet capture writable"):return false
 f.store_string(packet);f.close()
 ck(FileAccess.get_sha256(snap_path)==packet.sha256_text(),"actual exact native packet SHA")
 ck(img.save_png(img_path)==OK and FileAccess.file_exists(img_path),"actual native same-state PNG saved unchanged")
 ck(files()==initial,"actual screenshot/packet external to isolated save directory")
 print("R191_NATIVE_SNAPSHOT_ACTUAL ",JSON.stringify({"session":drawn.session,"sequence":drawn.sequence,"tick":drawn.tick,"packet_sha256":FileAccess.get_sha256(snap_path),"packet_bytes":packet.to_utf8_buffer().size(),"native_png_sha256":FileAccess.get_sha256(img_path),"native_actual":true,"live_browser":false}))
 capture_rows.append({"phase":phase,"tick":drawn.tick,"session":drawn.session,"sequence":drawn.sequence,"packet_sha256":FileAccess.get_sha256(snap_path),"native_png_sha256":FileAccess.get_sha256(img_path),"settlement_rows":drawn.settlement_authority.rows,"site_count":g.sites.size(),"bank":g.bank(0),"age":g.players[0].age})
 return failures.is_empty()
