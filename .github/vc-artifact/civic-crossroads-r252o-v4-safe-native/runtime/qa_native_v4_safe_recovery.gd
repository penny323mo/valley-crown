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
 f.store_string(JSON.stringify({"schema":"vc-r252o-native-v4-safe-viewport-recovery-only/1","arm":arm,"stage":stage,"checks":checks,"failures":failures,"facts":facts,"packets":packets,"initial":initial,"final":hashes(),"native_only":true,"actual_live_web_host":false,"actual_webgpu_rendered":false,"public":false},"  ",true));f.close();quit(0 if failures.is_empty() else 1)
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
func run():
 if not OS.get_cmdline_user_args().is_empty() or arm!="candidate" or width!=844 or DisplayServer.get_name()=="headless":quit(2);return
 root.size=Vector2i(844,390);shot_dir=OS.get_environment("VC_FRAME_DIR");await frames(3);initial=hashes()
 if not ck(initial.size()==4 and ProjectSettings.globalize_path("user://").simplify_path().begins_with(OS.get_environment("XDG_DATA_HOME").simplify_path()+"/"),"actual isolated exact four disposable prior native slots"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 for ver:int in [1,2,3,4]:
  stage="lineage_"+str(ver)
  var saved:Dictionary=Versions.slot(ver,4).read_verified()
  if not ck(saved.ok and not saved.text.is_empty(),"actual exact existing strict lineage slot "+str(ver)):finish();return
  if not await choose(ver):finish();return
  var b=Bridge.new(v,true)
  if not ck(not OS.has_feature("web") and v._web_render_bridge==null and v.external_viewport_recovery_snapshot().is_empty() and not root.disable_3d and not b.snapshot().has("native_viewport_recovery") and hashes()==initial,"actual ordinary native optout unchanged "+str(ver)):b.dispose();finish();return
  if ver<4:
   packets[str(ver)]={"native_optout":authority(b.snapshot(true)),"slot_sha":saved.sha}
   b.dispose()
   if not await title_return():finish();return
   continue
  b.qa_riverwood_live=true
  var stable:Dictionary=b.snapshot(true)
  if not ck(stable.active and stable.lineage==4 and stable.tick==479 and stable.paused and not stable.input_allowed and stable.hud.bank==[203,139,104] and stable.riverwood_live.actual_product_scope and stable.sites.any(func(x):return x.kind=="housing" and x.done and x.owner==0) and stable.sites.any(func(x):return x.kind=="barracks" and x.done and x.owner==0),"actual strict paid village Riverwood4 cold state"):b.dispose();finish();return
  var old_world:WeakRef=weakref(v.world)
  # QA-only controlled lease failure after genuine native opt-out state.
  # Actual OS Web/host gate is still unproven and separate browser required.
  v._vp_probe=root;v._vp_prior_disable=root.disable_3d;v._vp_safe_mode=true;v._vp_model_id=v.sim.get_instance_id();v._vp_battle_world=old_world
  root.disable_3d=true
  process_frame.connect(v._vp_probe_tick)
  v._vp_safe_hold("actual_native_qa_controlled_v4_lease_failure")
  await frames(8)
  var held:Dictionary=b.snapshot(true)
  if not ck(held.paused and not held.input_allowed and state_without_animation(held)==state_without_animation(stable) and held.native_viewport_recovery.hold and held.native_viewport_recovery.actual_viewport_disable_3d and root.disable_3d and held.native_viewport_recovery.actual_native_battle_attached and hashes()==initial,"actual controlled native recovery exact prior model/fog/sites/bank/camera no save"):b.dispose();finish();return
  if not ck(held.hud.lifecycle_commands.all(func(x):return x.action!="resume") and v.pause_ui.resume_button.disabled,"actual held Resume unavailable"):b.dispose();finish();return
  v.set_match_paused(false);await frames(4)
  if not ck(v.match_paused and b.snapshot().tick==479,"actual attempted Resume cannot reactivate held game"):b.dispose();finish();return
  if not await raw_lifecycle(b,"request_save","confirm") or not await raw_lifecycle(b,"cancel_save","paused") or not ck(hashes()==initial,"actual Save cancel no raw write"):b.dispose();finish();return
  if not await raw_lifecycle(b,"request_title","confirm") or not await raw_lifecycle(b,"cancel_title","paused") or not ck(hashes()==initial,"actual title cancel no raw write"):b.dispose();finish();return
  packets["4"]={"native_optout":authority(stable),"controlled_held":authority(held),"native_viewport_recovery":held.native_viewport_recovery,"slot_sha":saved.sha}
  if not await raw_lifecycle(b,"request_title","confirm") or not await raw_lifecycle(b,"confirm_title","title"):b.dispose();finish();return
  var old:Variant=old_world.get_ref()
  if not ck((not is_instance_valid(old) or not old.is_inside_tree()) and not root.disable_3d and v._vp_probe==null and v.title_active and hashes()==initial,"actual old battle detached first, viewport restored only title, all four exact raw files retained"):b.dispose();finish();return
  facts["actual_native_internal_controlled_failure_only"]=true;facts["actual_native_held_tick"]=479;facts["actual_title_world_detached"]=true;facts["actual_all_four_raw_unchanged"]=true;facts["actual_web_host_tested"]=false
  b.dispose()
 stage="terminal";ck(hashes()==initial,"all four original raw slots exactly preserved");finish()
