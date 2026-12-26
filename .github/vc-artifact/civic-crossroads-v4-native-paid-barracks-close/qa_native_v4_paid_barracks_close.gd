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
var packets:Dictionary={}
var trace:Array=[]
var actual_wood_deposits:Array=[]
var rid:=0
var stage:="title"
var initial:Dictionary={}
var shot_dir:=""
var arm:=OS.get_environment("VC_ARM")
var width:=int(OS.get_environment("VC_W"))
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("V4_HOUSE_CLOSE_NATIVE ","PASS " if ok else "HOLD ",msg)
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
 if not await raw("CrossroadsContinueVersion"+str(ver)) or not await wait_clear():return false
 return ck(version_live(ver) and v.match_paused and v.pocket_last_load.get("ok",false) and v.pocket_last_load.version==ver,"actual strict paused restore exact lineage")
func title_return()->bool:
 if not v.match_paused:
  if not await raw("PauseMatch"):return false
 if not await raw("ReturnPocketTitle") or not await raw("ConfirmPocketAction") or not await wait_clear():return false
 return ck(v.title_active,"actual title return")
func norm(s:Dictionary)->Dictionary:
 var x:=s.duplicate(true);x.erase("sequence");x.erase("session")
 return x
func authority(s:Dictionary)->Dictionary:
 if not s.active:return {"active":false}
 return {"active":true,"lineage":s.lineage,"tick":s.tick,"paused":s.paused,"input":s.input_allowed,"bank":s.hud.bank,"age":s.hud.age,"camera":s.view,"terrain":s.terrain,"actors":s.actors,"sites":s.sites,"stocks":s.stocks,"keeps":s.keeps,"flags":s.flags,"riverwood":s.get("riverwood_live",{}),"settlement":s.get("settlement_authority",{}),"stock":s.get("stock_art_current",{})}
func finish():
 var f:=FileAccess.open(OS.get_environment("VC_OUT"),FileAccess.WRITE)
 if f==null:quit(4);return
 f.store_string(JSON.stringify({"schema":"vc-v4-native-real-paid-barracks-close-packet/1","arm":arm,"stage":stage,"checks":checks,"failures":failures,"facts":facts,"packets":packets,"initial":initial,"final":hashes(),"native_only":true,"actual_live_web_host":false,"actual_webgpu_rendered":false,"public":false},"  ",true));f.close();quit(0 if failures.is_empty() else 1)
func raw_lifecycle(b,action:String,expected:String)->bool:
 var before:Dictionary=b.snapshot()
 var rows:Array=before.hud.lifecycle_commands.filter(func(x):return x.action==action)
 if not ck(rows.size()==1 and before.active and before.paused and not before.input_allowed and before.native_viewport_recovery.hold,"actual held native visible lifecycle "+action):return false
 var btn:Button=b._lifecycle_buttons()[rows[0].token].button
 if not ck(is_instance_valid(btn) and btn.is_visible_in_tree() and not btn.disabled,"actual native raw button enabled "+action):return false
 var rect:Rect2=root.get_stretch_transform()*btn.get_global_rect()
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=rect.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 await frames()
 if expected=="title":return ck(await wait_for(func():return v.title_active and not b.snapshot().active),"actual original title reached")
 return ck(await wait_for(func():return _held_state(b,expected)),"actual held native state "+expected)
func _held_state(b,expected:String)->bool:
 var s:Dictionary=b.snapshot()
 return s.active and s.hud.lifecycle_state==expected and s.paused and not s.input_allowed and s.native_viewport_recovery.hold
func state_without_animation(s:Dictionary)->Dictionary:
 var x:=authority(s)
 if x.has("actors"):
  x=x.duplicate(true)
  for a:Dictionary in x.actors:
   if a.has("visual"):a.visual.erase("phase")
 return x
func command(b,q:Dictionary)->Dictionary:
 rid+=1
 var before:Dictionary=b.snapshot(true)
 q["schema"]="vc-crossroads-render/1"
 q["session"]=before.session
 q["request_id"]=rid
 var reply:Dictionary=b.dispatch(JSON.stringify(q))
 if not facts.has("actual_native_routed_requests"):facts["actual_native_routed_requests"]=[]
 facts["actual_native_routed_requests"].append({"request":q.duplicate(true),"accepted":reply.accepted,"reason":reply.reason,"request_id":reply.request_id,"before_view":before.view,"after_view":reply.snapshot.view,"after_tick":reply.snapshot.tick,"after_lifecycle":reply.snapshot.hud.lifecycle_state})
 ck(reply.accepted and reply.request_id==rid and reply.session==before.session and reply.reason=="routed_native_input","actual original native dispatch "+String(q.type))
 await frames(3)
 return reply
func lifecycle(b,action:String,expected:String)->bool:
 var before:Dictionary=b.snapshot(true)
 var rows:Array=before.hud.lifecycle_commands.filter(func(x):return x.action==action)
 if not ck(rows.size()==1 and before.active,"actual visible authorized native lifecycle token "+action):return false
 var reply:Dictionary=await command(b,{"type":"lifecycle","token":rows[0].token})
 if not reply.accepted:return false
 return ck(await wait_for(func():return b.snapshot().hud.lifecycle_state==expected),"actual native lifecycle "+expected)
func barracks_row(s:Dictionary)->Dictionary:
 var rows:Array=s.get("settlement_authority",{}).get("rows",[]).filter(func(x):return x.kind=="barracks" and x.id==4 and x.team==0 and x.complete)
 if rows.size()!=1:return {}
 return rows[0]
func run():
 if not OS.get_cmdline_user_args().is_empty() or arm!="candidate" or width!=844 or DisplayServer.get_name()=="headless":quit(2);return
 root.size=Vector2i(844,390);shot_dir=OS.get_environment("VC_FRAME_DIR");await frames(3);initial=hashes()
 if not ck(initial.size()==4 and ProjectSettings.globalize_path("user://").simplify_path().begins_with(OS.get_environment("XDG_DATA_HOME").simplify_path()+"/") and initial.get("realm-session-civic-crossroads-riverwood-v1-4.json","")=="9333c27a772e7c3b3ba453398f26b8c537396a157dfdcfe35f0f20308ceed3f2","actual isolated four exact native seed slots and exact paid V4 save"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter() or not await choose(4):finish();return
 stage="actual_paid_native_cold"
 var b=Bridge.new(v,true);b.qa_riverwood_live=true
 var stable:Dictionary=b.snapshot(true)
 var row:Dictionary=barracks_row(stable)
 if not ck(stable.active and stable.lineage==4 and stable.tick==479 and stable.paused and not stable.input_allowed and stable.hud.bank==[203,139,104] and stable.riverwood_live.actual_product_scope and not row.is_empty() and row.cells.size()==21 and hashes()==initial and not OS.has_feature("web") and v._web_render_bridge==null and not root.disable_3d,"actual current paid barracks and native optout exact before real close"):b.dispose();finish();return
 var actual_sites:Array=stable.sites.filter(func(x):return x.id==4 and x.kind=="barracks" and x.done and x.owner==0)
 if not ck(actual_sites.size()==1 and absf(float(stable.view.orthographic_size)-35.0)<.001,"actual one completed own paid barracks and original 35m camera"):b.dispose();finish();return
 var actual_site:Dictionary=actual_sites[0]
 facts["actual_paid_original_row"]=row
 facts["actual_original_cold_view"]=stable.view
 facts["actual_native_close_raw_browser_touch"]=false
 if not await lifecycle(b,"resume","battle"):b.dispose();finish();return
 stage="actual_native_close_camera"
 var live:Dictionary=b.snapshot(true)
 if not ck(live.input_allowed and not live.paused and live.lineage==4 and live.session==stable.session,"actual native Resume, same paid session"):b.dispose();finish();return
 var reply:Dictionary=await command(b,{"type":"camera","pan":[0.0,0.0],"zoom":.5})
 if not reply.accepted:b.dispose();finish();return
 var zoom_now:float=float(b.snapshot(true).view.orthographic_size)
 if not ck(zoom_now>=12.0 and zoom_now<=17.5001,"actual first native camera zoom"):b.dispose();finish();return
 if zoom_now>12.0001:
  reply=await command(b,{"type":"camera","pan":[0.0,0.0],"zoom":12.0/zoom_now})
  if not reply.accepted:b.dispose();finish();return
 var before_pan:Dictionary=b.snapshot(true)
 var w:Array=row.pose.world
 var target:=Vector3(float(w[0]),float(w[1]),float(w[2]))
 var screen:Vector2=v.camera.unproject_position(target)
 var vr:Array=before_pan.view.logical_rect
 var center:=Vector2(float(vr[0])+float(vr[2])*.5,float(vr[1])+float(vr[3])*.5)
 var delta:=screen-center
 if not ck(absf(delta.x)<=float(vr[2]) and absf(delta.y)<=float(vr[3]),"actual permitted native camera delta for own completed barracks"):b.dispose();finish();return
 reply=await command(b,{"type":"camera","pan":[delta.x,delta.y],"zoom":1.0})
 if not reply.accepted:b.dispose();finish();return
 var close:Dictionary=b.snapshot(true)
 var projected:Vector2=v.camera.unproject_position(target)
 if not ck(absf(float(close.view.orthographic_size)-12.0)<.001 and projected.distance_to(center)<.05 and close.input_allowed and close.hud.selected==live.hud.selected,"actual current native close 12m barracks center after accepted camera commands"):b.dispose();finish();return
 facts["actual_close_native_projected_logical"]=[projected.x,projected.y]
 facts["actual_close_native_target_logical"]=[center.x,center.y]
 facts["actual_close_native_view"]=close.view
 if not await screenshot("actual-native-current-paid-barracks-close-before-pause"):b.dispose();finish();return
 if not await lifecycle(b,"pause","paused"):b.dispose();finish();return
 stage="actual_frozen_paid_barracks"
 var frozen:Dictionary=b.snapshot(true)
 var fr:Dictionary=barracks_row(frozen)
 if not ck(frozen.active and frozen.lineage==4 and frozen.session==stable.session and frozen.paused and not frozen.input_allowed and frozen.view==close.view and frozen.tick>=close.tick and fr==row and frozen.sites.any(func(x):return x.id==actual_site.id and x.kind=="barracks" and x.done and x.owner==0 and x.footprint==actual_site.footprint and x.world==actual_site.world),"actual native same paid barracks geometry/current camera frozen"):b.dispose();finish();return
 if not ck(frozen.terrain_art_current.eligible and frozen.stock_art_current.schema=="vc-r188-current-stock-art/1" and frozen.terrain.radius==128 and frozen.terrain.width==257 and frozen.riverwood_live.actual_product_scope and hashes()==initial,"actual current native art and old saves unchanged"):b.dispose();finish();return
 var cur:=Marshalls.base64_to_raw(frozen.terrain.current_b64)
 var seen:=Marshalls.base64_to_raw(frozen.terrain.explored_b64)
 var cells_ok:=true
 for c in fr.cells:
  var ix:int=(int(c[1])+128)*257+int(c[0])+128
  if ix<0 or ix>=cur.size() or ix>=seen.size() or cur[ix]<=0 or seen[ix]<=0:cells_ok=false
 if not ck(cells_ok,"actual all twenty-one current/explored paid cells at close"):b.dispose();finish();return
 var fp:=shot_dir.path_join("actual-v4-native-paid-barracks-close-packet.json")
 var f:=FileAccess.open(fp,FileAccess.WRITE)
 if not ck(f!=null,"actual native full packet output"):b.dispose();finish();return
 f.store_string(JSON.stringify(frozen,"",true));f.close()
 facts["actual_native_full_close_packet_sha256"]=FileAccess.get_sha256(fp)
 facts["actual_native_full_close_packet_bytes"]=FileAccess.get_file_as_bytes(fp).size()
 facts["actual_same_frozen_native_camera"]=true
 facts["actual_current_barracks_21_cells"]=true
 facts["actual_authorized_native_camera_commands"]=true
 facts["actual_no_synthetic_view_or_model"]=true
 facts["actual_native_authority_only"]=true
 packets["cold"]=authority(stable)
 packets["frozen"]=authority(frozen)
 b.dispose()
 root.remove_child(h);h.queue_free();await frames(8);h=null;v=null
 stage="terminal"
 ck(hashes()==initial,"actual all four original raw disposable slots unchanged after close")
 finish()
