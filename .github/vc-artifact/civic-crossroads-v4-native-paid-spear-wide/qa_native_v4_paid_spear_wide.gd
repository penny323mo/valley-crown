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
 checks+=1;print("V4_SPEAR_WIDE_NATIVE ","PASS " if ok else "HOLD ",msg)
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
 f.store_string(JSON.stringify({"schema":"vc-v4-native-real-paid-spear-wide-packet/1","arm":arm,"stage":stage,"checks":checks,"failures":failures,"facts":facts,"packets":packets,"initial":initial,"final":hashes(),"native_only":true,"actual_live_web_host":false,"actual_webgpu_rendered":false,"public":false},"  ",true));f.close();quit(0 if failures.is_empty() else 1)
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
 facts["actual_native_routed_requests"].append({"request":q.duplicate(true),"accepted":reply.accepted,"reason":reply.reason,"request_id":reply.request_id,"before_view":before.view,"before_tick":before.tick,"before_bank":before.hud.bank,"after_bank":reply.snapshot.hud.bank,"after_view":reply.snapshot.view,"after_tick":reply.snapshot.tick,"after_lifecycle":reply.snapshot.hud.lifecycle_state})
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
 var b=Bridge.new(v,true);b.qa_riverwood_live=true;b.qa_r198_grand_slots=true
 var stable:Dictionary=b.snapshot(true)
 var row:Dictionary=barracks_row(stable)
 if not ck(stable.active and stable.lineage==4 and stable.tick==479 and stable.paused and not stable.input_allowed and stable.hud.bank==[203,139,104] and stable.riverwood_live.actual_product_scope and not row.is_empty() and row.cells.size()==21 and hashes()==initial and not OS.has_feature("web") and v._web_render_bridge==null and not root.disable_3d,"actual current paid barracks and native optout exact before real close"):b.dispose();finish();return
 var actual_sites:Array=stable.sites.filter(func(x):return x.id==4 and x.kind=="barracks" and x.done and x.owner==0)
 if not ck(actual_sites.size()==1 and absf(float(stable.view.orthographic_size)-35.0)<.001,"actual one completed own paid barracks and original 35m camera"):b.dispose();finish();return
 var actual_site:Dictionary=actual_sites[0]
 facts["actual_paid_original_row"]=row
 facts["actual_original_cold_view"]=stable.view
 facts["actual_native_wide_raw_browser_touch"]=false
 if not await lifecycle(b,"resume","battle"):b.dispose();finish();return
 stage="actual_native_paid_spear"
 var live:Dictionary=b.snapshot(true)
 if not ck(live.input_allowed and not live.paused and live.lineage==4 and live.session==stable.session,"actual native Resume, same paid session"):b.dispose();finish();return
 var w:Array=row.pose.world
 var site_world:=Vector3(float(w[0]),float(w[1]),float(w[2]))
 var vr:Array=live.view.logical_rect
 var center:=Vector2(float(vr[0])+float(vr[2])*.5,float(vr[1])+float(vr[3])*.5)
 var delta:Vector2=v.camera.unproject_position(site_world)-center
 if not ck(absf(delta.x)<=float(vr[2]) and absf(delta.y)<=float(vr[3]),"actual owned completed barracks within native pan bounds"):b.dispose();finish();return
 var reply:Dictionary=await command(b,{"type":"camera","pan":[delta.x,delta.y],"zoom":1.0})
 if not reply.accepted:b.dispose();finish();return
 var hit:Vector2=v.camera.unproject_position(site_world)
 if not ck(hit.distance_to(center)<.05,"actual native barracks projected to center"):b.dispose();finish();return
 reply=await command(b,{"type":"world_tap_px","at":[hit.x,hit.y]})
 if not ck(reply.accepted and reply.snapshot.hud.facility==4 and reply.snapshot.hud.selected.is_empty(),"actual current native owned barracks selected through world input"):b.dispose();finish();return
 var p:Dictionary=b.snapshot(true)
 var train_rows:Array=p.hud.commands.filter(func(x):return x.action=="spear")
 if train_rows.size()!=1:
  var deck_rows:Array=p.hud.commands.filter(func(x):return x.action=="train" and x.method=="set_deck_category")
  if not ck(deck_rows.size()==1,"actual visible native training deck if not already open"):b.dispose();finish();return
  reply=await command(b,{"type":"command","token":deck_rows[0].token})
  if not reply.accepted:b.dispose();finish();return
  p=b.snapshot(true);train_rows=p.hud.commands.filter(func(x):return x.action=="spear")
 if not ck(train_rows.size()==1 and p.hud.facility==4 and p.input_allowed and v.sim.sites[4].queue.is_empty(),"actual enabled native spear training button, exact site4 queue empty"):b.dispose();finish();return
 var spec:Dictionary=v.sim.unit_spec("spear")
 var fee:Array=spec.cost.duplicate()
 var bank:Array=p.hud.bank.duplicate()
 var ids:Array=v.sim.players[0].troop_ids.duplicate()
 if not ck(spec.facility=="barracks" and fee==[30,20,0] and bank[0]>=fee[0] and bank[1]>=fee[1] and bank[2]>=fee[2] and ids.has(8),"actual loaded own native spear spec and sufficient real bank; initial spear8 excluded"):b.dispose();finish();return
 facts["actual_paid_training_button"]=train_rows[0]
 facts["actual_paid_fee"]=fee
 facts["actual_prepaid_bank"]=bank
 facts["actual_original_own_troop_ids"]=ids
 reply=await command(b,{"type":"command","token":train_rows[0].token})
 var expected:Array=[bank[0]-fee[0],bank[1]-fee[1],bank[2]-fee[2]]
 var q:Array=v.sim.sites[4].queue.duplicate(true)
 if not ck(reply.accepted and reply.snapshot.hud.bank==expected and q.size()==1 and q[0].kind=="spear" and float(q[0].left)>0.0,"actual native one exact paid spear deduction and one real queued job"):b.dispose();finish();return
 facts["actual_postpaid_bank"]=reply.snapshot.hud.bank
 facts["actual_postpaid_queue"]=q
 facts["actual_paid_order_tick"]=reply.snapshot.tick
 var own_new:Array=[]
 var born:bool=await wait_for(func():return v.sim.players[0].troop_ids.any(func(i):return not ids.has(i)),1800)
 if born:own_new=v.sim.players[0].troop_ids.filter(func(i):return not ids.has(i))
 if not ck(born and own_new.size()==1 and int(own_new[0])!=8 and v.sim.sites[4].queue.is_empty(),"actual exactly one newly trained own spear after native queue completes"):b.dispose();finish();return
 var aid:int=own_new[0]
 if not ck(v.sim.people.has(aid) and v.sim.people[aid].kind=="spear" and v.sim.people[aid].seat==0 and float(v.sim.people[aid].hp)==float(spec.hp),"actual new spear native actor role/owner/full health"):b.dispose();finish();return
 var idle:bool=await wait_for(func():return v.sim.people.has(aid) and v.sim.people[aid].mode=="idle" and v.visible_now(v.sim.people[aid].pos),1200)
 if not ck(idle,"actual newly trained spear naturally idle and current"):b.dispose();finish();return
 var newborn:Dictionary=b.snapshot(true)
 var actors:Array=newborn.actors.filter(func(x):return x.id==aid and x.kind=="spear" and x.seat==0 and x.team==0 and x.mode=="idle" and x.visual.clip=="idle")
 if not ck(actors.size()==1,"actual exact visible new Warden spear native idle animation"):b.dispose();finish();return
 facts["actual_new_paid_spear_id"]=aid
 facts["actual_new_paid_spear_native_birth_tick"]=newborn.tick
 facts["actual_new_paid_spear_birth_row"]=actors[0]
 stage="actual_native_spear_wide_camera"
 var before_wide:Dictionary=b.snapshot(true)
 if not ck(absf(float(before_wide.view.orthographic_size)-35.0)<.001,"actual original 35m native camera before wide preset"):b.dispose();finish();return
 reply=await command(b,{"type":"camera","pan":[0.0,0.0],"zoom":29.0/float(before_wide.view.orthographic_size)})
 if not reply.accepted:b.dispose();finish();return
 if not ck(absf(float(b.snapshot(true).view.orthographic_size)-29.0)<.001,"actual authorized native 29m wide camera"):b.dispose();finish();return
 var before_pan:Dictionary=b.snapshot(true)
 actors=before_pan.actors.filter(func(x):return x.id==aid and x.kind=="spear" and x.seat==0 and x.team==0 and x.mode=="idle" and x.visual.clip=="idle")
 if not ck(actors.size()==1,"actual newly trained current idle spear before close pan"):b.dispose();finish();return
 w=actors[0].world
 var target:=Vector3(float(w[0]),float(w[1]),float(w[2]))
 delta=v.camera.unproject_position(target)-center
 if not ck(absf(delta.x)<=float(vr[2]) and absf(delta.y)<=float(vr[3]),"actual own new spear native camera pan in bounds"):b.dispose();finish();return
 reply=await command(b,{"type":"camera","pan":[delta.x,delta.y],"zoom":1.0})
 if not reply.accepted:b.dispose();finish();return
 var close:Dictionary=b.snapshot(true)
 var projected:Vector2=v.camera.unproject_position(target)
 var at_close:Array=close.actors.filter(func(x):return x.id==aid and x.kind=="spear" and x.mode=="idle" and x.world==w and x.visual.clip=="idle")
 if not ck(absf(float(close.view.orthographic_size)-29.0)<.001 and projected.distance_to(center)<.05 and close.input_allowed and at_close.size()==1,"actual native 29m wide centered on new current paid idle spear"):b.dispose();finish();return
 facts["actual_wide_native_projected_logical"]=[projected.x,projected.y]
 facts["actual_wide_native_target_logical"]=[center.x,center.y]
 facts["actual_wide_native_view"]=close.view
 if not await screenshot("actual-native-current-paid-spear-wide-before-pause"):b.dispose();finish();return
 if not await lifecycle(b,"pause","paused"):b.dispose();finish();return
 stage="actual_frozen_paid_spear"
 var frozen:Dictionary=b.snapshot(true)
 var fr:Array=frozen.actors.filter(func(x):return x.id==aid and x.kind=="spear" and x.seat==0 and x.team==0 and x.mode=="idle" and x.world==w and x.visual.clip=="idle")
 if not ck(frozen.active and frozen.lineage==4 and frozen.session==stable.session and frozen.paused and not frozen.input_allowed and frozen.view==close.view and frozen.tick>=close.tick and fr.size()==1 and fr[0].cell==at_close[0].cell and fr[0].yaw==at_close[0].yaw and fr[0].visual.phase>=0.0,"actual same native paid idle spear world/cell/yaw/clip and exact current 29m frozen view"):b.dispose();finish();return
 if not ck(frozen.terrain_art_current.eligible and frozen.stock_art_current.schema=="vc-r188-current-stock-art/1" and frozen.terrain.radius==128 and frozen.terrain.width==257 and frozen.riverwood_live.actual_product_scope and hashes()==initial,"actual current native art and raw four seed saves unchanged"):b.dispose();finish();return
 var cur:=Marshalls.base64_to_raw(frozen.terrain.current_b64)
 var seen:=Marshalls.base64_to_raw(frozen.terrain.explored_b64)
 var c:Array=fr[0].cell
 var ix:int=(int(c[1])+128)*257+int(c[0])+128
 if not ck(ix>=0 and ix<cur.size() and ix<seen.size() and cur[ix]>0 and seen[ix]>0,"actual new paid spear tile current and explored"):b.dispose();finish();return
 var fp:=shot_dir.path_join("actual-v4-native-paid-spear-wide-packet.json")
 var f:=FileAccess.open(fp,FileAccess.WRITE)
 if not ck(f!=null,"actual native full spear packet output"):b.dispose();finish();return
 f.store_string(JSON.stringify(frozen,"",true));f.close()
 facts["actual_native_full_close_packet_sha256"]=FileAccess.get_sha256(fp)
 facts["actual_native_full_close_packet_bytes"]=FileAccess.get_file_as_bytes(fp).size()
 facts["actual_same_frozen_native_camera"]=true
 facts["actual_current_paid_spear_row"]=fr[0]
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
